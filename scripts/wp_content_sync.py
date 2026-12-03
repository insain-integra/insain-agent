#!/usr/bin/env python3
"""Пакетная синхронизация контента и SEO-меты insain.ru за один SSH-вызов.

Примеры:
  python scripts/wp_content_sync.py push --post-id 2586923 --file site/pages/faq.html
  python scripts/wp_content_sync.py replace --post-id 5502 --pair "18 лет::18 лет"
  python scripts/wp_content_sync.py term --taxonomy product_cat --term-id 45 --file desc.html
  python scripts/wp_content_sync.py batch --manifest manifest.json [--apply]
  python scripts/wp_content_sync.py restore --backup /tmp/wp-content-tag-20261203-1200.json [--apply]

По умолчанию работает в режиме dry-run (без записи в БД). Запись — только с --apply.
"""

from __future__ import annotations

import argparse
import base64
import json
import re
import shlex
import subprocess
import sys
from pathlib import Path
from typing import Any, Sequence

ROOT = Path(__file__).resolve().parents[1]
PHP_APPLY_PATH = ROOT / "scripts" / "wp_content_apply.php"
DEFAULT_SSH_HOST = "insain-prod"
WP_PATH = "/var/www/insain.ru"
YOAST_META_KEYS = ("_yoast_wpseo_title", "_yoast_wpseo_metadesc", "_yoast_wpseo_focuskw")
PRODUCT_PRICE_META_KEYS = ("_insain_price_from", "_insain_price_to", "_insain_offer_count")

SHORTCODE_START_RE = re.compile(r"\[(/?)((?:vc|porto)_[a-z0-9_]+)\b", re.IGNORECASE)
SUPPLIER_SKU_RE = re.compile(r"^(?:prg|dbp)", re.IGNORECASE)
PRICE_VALUE_RE = re.compile(r"^\d+(?:\.\d+)?$")


def _stdout_utf8() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except (OSError, ValueError):
            pass


def is_supplier_sku(sku: str | None) -> bool:
    """Проверить, относится ли SKU к каталогу поставщиков (prg… / dbp…)."""
    if not sku:
        return False
    return SUPPLIER_SKU_RE.match(sku.strip()) is not None


def _scan_shortcode_tokens(text: str) -> tuple[list[tuple[str, str]], str | None]:
    """Разобрать последовательность тегов [vc_…]/[/vc_…]/[porto_…]/[/porto_…].

    Возвращает (список_токенов, причина_ошибки_синтаксиса_или_None).
    """
    tokens: list[tuple[str, str]] = []
    pos = 0
    n = len(text)
    while pos < n:
        m = SHORTCODE_START_RE.search(text, pos)
        if not m:
            break
        is_close = bool(m.group(1))
        tag = m.group(2).lower()
        cursor = m.end()
        if is_close:
            while cursor < n and text[cursor].isspace():
                cursor += 1
            if cursor >= n or text[cursor] != "]":
                return tokens, f"незакрытый закрывающий шорткод [/{tag}]"
            tokens.append(("close", tag))
            pos = cursor + 1
            continue

        in_quote: str | None = None
        closed = False
        while cursor < n:
            ch = text[cursor]
            if ch == "]" and in_quote is not None:
                return tokens, f"незакрытая кавычка внутри шорткода [{tag}]"
            if ch == "]":
                closed = True
                break
            if ch in ('"', "'"):
                if in_quote is None:
                    in_quote = ch
                elif in_quote == ch:
                    in_quote = None
            elif ch == "[" and in_quote is None:
                return tokens, f"незакрытый шорткод [{tag}] перед '['"
            cursor += 1
        if not closed:
            return tokens, f"незакрытый шорткод [{tag}]"
        if in_quote is not None:
            return tokens, f"незакрытая кавычка в шорткоде [{tag}]"
        tokens.append(("open", tag))
        pos = cursor + 1
    return tokens, None


def check_shortcode_balance(before: str, after: str) -> tuple[bool, str]:
    """Проверить, что шорткоды [vc_…] и [porto_…] не сломаны и баланс/порядок не изменился."""
    tokens_before, err_before = _scan_shortcode_tokens(before)
    tokens_after, err_after = _scan_shortcode_tokens(after)
    if err_after is not None:
        return False, err_after
    if err_before is not None and tokens_before != tokens_after:
        return False, "изменилась структура шорткодов [vc_…]/[porto_…]"
    if tokens_before != tokens_after:
        return False, (
            f"нарушен баланс шорткодов [vc_…]/[porto_…]: "
            f"было {len(tokens_before)}, стало {len(tokens_after)}"
        )
    return True, "ok"


def parse_pair(raw: str) -> tuple[str, str]:
    """Разобрать строку 'old::new' для точечной замены."""
    if "::" not in raw:
        raise ValueError(f"пара замены должна быть в формате 'old::new', получено: {raw!r}")
    old, new = raw.split("::", 1)
    if not old:
        raise ValueError("левая часть пары замены (old) не может быть пустой")
    return old, new


def apply_replacements(content: str, pairs: Sequence[tuple[str, str]]) -> str:
    """Выполнить точечные замены: ровно 1 вхождение каждого old и сохранение баланса шорткодов."""
    if not pairs:
        raise ValueError("список замен pairs пуст")
    current = content
    for old, new in pairs:
        if not old:
            raise ValueError("пустая искомая строка в replace")
        count = current.count(old)
        if count != 1:
            raise ValueError(
                f"для замены {old!r} найдено {count} вхождений (ожидалось ровно 1)"
            )
        current = current.replace(old, new, 1)

    ok, reason = check_shortcode_balance(content, current)
    if not ok:
        raise ValueError(reason)
    return current


def _read_text_file(path: Path) -> str:
    if not path.is_file():
        raise FileNotFoundError(f"файл не найден: {path}")
    return path.read_text(encoding="utf-8")


def _resolve_manifest_file(raw_path: str, base_dir: Path | None) -> Path:
    p = Path(raw_path)
    if p.is_absolute():
        return p
    if base_dir is not None:
        candidate = (base_dir / p).resolve()
        if candidate.is_file():
            return candidate
    return (ROOT / p).resolve()


def _normalize_price_value(raw: Any, field: str) -> str:
    if isinstance(raw, bool):
        raise ValueError(f"поле {field!r} должно быть положительным числом, получено: {raw!r}")
    text = re.sub(r"\s+", "", str(raw)).replace(",", ".")
    if not PRICE_VALUE_RE.match(text):
        raise ValueError(f"поле {field!r} должно быть положительным числом, получено: {raw!r}")
    val = float(text)
    if val <= 0:
        raise ValueError(f"поле {field!r} должно быть больше 0, получено: {raw!r}")
    formatted = f"{val:.2f}".rstrip("0").rstrip(".")
    return formatted


def _normalize_meta_fields(src: dict[str, Any]) -> dict[str, str]:
    meta: dict[str, str] = {}
    yoast_mapping = (
        ("title", "_yoast_wpseo_title"),
        ("_yoast_wpseo_title", "_yoast_wpseo_title"),
        ("metadesc", "_yoast_wpseo_metadesc"),
        ("_yoast_wpseo_metadesc", "_yoast_wpseo_metadesc"),
        ("focuskw", "_yoast_wpseo_focuskw"),
        ("_yoast_wpseo_focuskw", "_yoast_wpseo_focuskw"),
    )
    for src_key, meta_key in yoast_mapping:
        if src.get(src_key) is not None:
            meta[meta_key] = str(src[src_key])

    price_mapping = (
        ("price_from", "_insain_price_from"),
        ("_insain_price_from", "_insain_price_from"),
        ("price_to", "_insain_price_to"),
        ("_insain_price_to", "_insain_price_to"),
    )
    for src_key, meta_key in price_mapping:
        if src.get(src_key) is not None:
            meta[meta_key] = _normalize_price_value(src[src_key], src_key)

    for src_key in ("offer_count", "_insain_offer_count"):
        if src.get(src_key) is not None:
            meta["_insain_offer_count"] = str(_require_positive_int(src[src_key], src_key))

    if "_insain_price_to" in meta:
        if "_insain_price_from" not in meta:
            raise ValueError("price_to нельзя указывать без price_from")
        if float(meta["_insain_price_to"]) <= float(meta["_insain_price_from"]):
            raise ValueError("price_to должен быть больше price_from")
    if "_insain_offer_count" in meta and "_insain_price_to" not in meta:
        raise ValueError("offer_count используется только вместе с price_from и price_to")

    return meta


def _require_positive_int(value: Any, field: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        if isinstance(value, str) and value.isdigit() and int(value) > 0:
            return int(value)
        raise ValueError(f"поле {field!r} должно быть положительным целым, получено: {value!r}")
    return value


def _normalize_pair_item(item: Any) -> list[str]:
    if isinstance(item, str):
        old, new = parse_pair(item)
        return [old, new]
    if isinstance(item, (list, tuple)) and len(item) == 2:
        old, new = str(item[0]), str(item[1])
        if not old:
            raise ValueError("пустая левая часть пары замены")
        return [old, new]
    if isinstance(item, dict) and "old" in item and "new" in item:
        old, new = str(item["old"]), str(item["new"])
        if not old:
            raise ValueError("пустая левая часть пары замены")
        return [old, new]
    raise ValueError(f"некорректный элемент pairs: {item!r}")


def _sanitize_tag(tag: str | None) -> str:
    raw = (tag or "sync").strip()
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", raw).strip("-")
    return cleaned or "sync"


def validate_manifest(
    manifest: dict[str, Any],
    *,
    base_dir: Path | None = None,
) -> list[dict[str, Any]]:
    """Провалидировать и нормализовать список операций из batch-манифеста."""
    if not isinstance(manifest, dict):
        raise ValueError("манифест должен быть JSON-объектом")
    raw_ops = manifest.get("operations")
    if not isinstance(raw_ops, list) or not raw_ops:
        raise ValueError("в манифесте отсутствует непустой список 'operations'")

    normalized: list[dict[str, Any]] = []
    for idx, raw_op in enumerate(raw_ops):
        if not isinstance(raw_op, dict):
            raise ValueError(f"операция #{idx} должна быть объектом")
        op_type = str(raw_op.get("op", "")).strip()
        if op_type == "push":
            post_id = _require_positive_int(raw_op.get("post_id"), "post_id")
            out_op: dict[str, Any] = {"op": "push", "post_id": post_id}
            file_key = next((k for k in ("content_file", "file") if raw_op.get(k)), None)
            if raw_op.get("content") is not None:
                out_op["content"] = str(raw_op["content"])
            elif file_key:
                out_op["content"] = _read_text_file(
                    _resolve_manifest_file(str(raw_op[file_key]), base_dir)
                )
            if raw_op.get("excerpt") is not None:
                out_op["excerpt"] = str(raw_op["excerpt"])
            elif raw_op.get("excerpt_file"):
                out_op["excerpt"] = _read_text_file(
                    _resolve_manifest_file(str(raw_op["excerpt_file"]), base_dir)
                )
            if raw_op.get("post_title") is not None:
                out_op["post_title"] = str(raw_op["post_title"])
            meta = _normalize_meta_fields(raw_op)
            if meta:
                out_op["meta"] = meta
            if not any(k in out_op for k in ("content", "excerpt", "post_title", "meta")):
                raise ValueError(f"операция push #{idx} (post_id={post_id}) ничего не меняет")
            normalized.append(out_op)

        elif op_type == "replace":
            post_id = _require_positive_int(raw_op.get("post_id"), "post_id")
            raw_pairs = raw_op.get("pairs")
            if not isinstance(raw_pairs, list) or not raw_pairs:
                raise ValueError(f"операция replace #{idx} (post_id={post_id}) требует непустой 'pairs'")
            pairs = [_normalize_pair_item(p) for p in raw_pairs]
            out_op = {"op": "replace", "post_id": post_id, "pairs": pairs}
            meta = _normalize_meta_fields(raw_op)
            if meta:
                out_op["meta"] = meta
            normalized.append(out_op)

        elif op_type == "term":
            taxonomy = str(raw_op.get("taxonomy", "product_cat")).strip()
            if not taxonomy:
                raise ValueError(f"операция term #{idx}: пустая taxonomy")
            term_id = _require_positive_int(raw_op.get("term_id"), "term_id")
            desc_file = next((k for k in ("description_file", "file") if raw_op.get(k)), None)
            if raw_op.get("description") is not None:
                description = str(raw_op["description"])
            elif desc_file:
                description = _read_text_file(
                    _resolve_manifest_file(str(raw_op[desc_file]), base_dir)
                )
            else:
                raise ValueError(
                    f"операция term #{idx} (term_id={term_id}) требует description или file"
                )
            normalized.append(
                {
                    "op": "term",
                    "taxonomy": taxonomy,
                    "term_id": term_id,
                    "description": description,
                }
            )
        else:
            raise ValueError(f"неподдерживаемый тип операции #{idx}: {op_type!r}")

    return normalized


def build_push_package(
    *,
    post_id: int,
    content: str | None = None,
    excerpt: str | None = None,
    post_title: str | None = None,
    title: str | None = None,
    metadesc: str | None = None,
    focuskw: str | None = None,
    price_from: str | float | int | None = None,
    price_to: str | float | int | None = None,
    offer_count: int | None = None,
    apply: bool = False,
    allow_supplier: bool = False,
    tag: str | None = None,
) -> dict[str, Any]:
    op: dict[str, Any] = {"op": "push", "post_id": _require_positive_int(post_id, "post_id")}
    if content is not None:
        op["content"] = content
    if excerpt is not None:
        op["excerpt"] = excerpt
    if post_title is not None:
        op["post_title"] = post_title
    meta = _normalize_meta_fields(
        {
            "title": title,
            "metadesc": metadesc,
            "focuskw": focuskw,
            "price_from": price_from,
            "price_to": price_to,
            "offer_count": offer_count,
        }
    )
    if meta:
        op["meta"] = meta
    if not any(k in op for k in ("content", "excerpt", "post_title", "meta")):
        raise ValueError("нужно указать хотя бы одно поле для обновления (--file, --excerpt-file, --title, --metadesc, --focuskw, --price-from, --post-title)")
    return {
        "schema_version": 1,
        "action": "apply_ops",
        "apply": bool(apply),
        "allow_supplier": bool(allow_supplier),
        "tag": _sanitize_tag(tag or f"post-{post_id}"),
        "operations": [op],
    }


def build_replace_package(
    *,
    post_id: int,
    pairs: Sequence[tuple[str, str]],
    title: str | None = None,
    metadesc: str | None = None,
    focuskw: str | None = None,
    price_from: str | float | int | None = None,
    price_to: str | float | int | None = None,
    offer_count: int | None = None,
    apply: bool = False,
    allow_supplier: bool = False,
    tag: str | None = None,
) -> dict[str, Any]:
    if not pairs:
        raise ValueError("нужна хотя бы одна пара --pair old::new")
    norm_pairs = [[old, new] for old, new in pairs]
    for old, _new in norm_pairs:
        if not old:
            raise ValueError("левая часть пары замены (old) не может быть пустой")
    op: dict[str, Any] = {
        "op": "replace",
        "post_id": _require_positive_int(post_id, "post_id"),
        "pairs": norm_pairs,
    }
    meta = _normalize_meta_fields(
        {
            "title": title,
            "metadesc": metadesc,
            "focuskw": focuskw,
            "price_from": price_from,
            "price_to": price_to,
            "offer_count": offer_count,
        }
    )
    if meta:
        op["meta"] = meta
    return {
        "schema_version": 1,
        "action": "apply_ops",
        "apply": bool(apply),
        "allow_supplier": bool(allow_supplier),
        "tag": _sanitize_tag(tag or f"replace-{post_id}"),
        "operations": [op],
    }


def build_term_package(
    *,
    taxonomy: str,
    term_id: int,
    description: str,
    apply: bool = False,
    tag: str | None = None,
) -> dict[str, Any]:
    if not taxonomy.strip():
        raise ValueError("не указана таксономия")
    return {
        "schema_version": 1,
        "action": "apply_ops",
        "apply": bool(apply),
        "allow_supplier": False,
        "tag": _sanitize_tag(tag or f"term-{term_id}"),
        "operations": [
            {
                "op": "term",
                "taxonomy": taxonomy.strip(),
                "term_id": _require_positive_int(term_id, "term_id"),
                "description": description,
            }
        ],
    }


def build_batch_package(
    manifest: dict[str, Any],
    *,
    base_dir: Path | None = None,
    apply: bool = False,
    allow_supplier: bool = False,
    tag: str | None = None,
) -> dict[str, Any]:
    operations = validate_manifest(manifest, base_dir=base_dir)
    effective_allow = bool(allow_supplier or manifest.get("allow_supplier", False))
    effective_tag = _sanitize_tag(tag or str(manifest.get("tag") or "batch"))
    return {
        "schema_version": 1,
        "action": "apply_ops",
        "apply": bool(apply),
        "allow_supplier": effective_allow,
        "tag": effective_tag,
        "operations": operations,
    }


def build_restore_package(*, backup_path: str, apply: bool = False) -> dict[str, Any]:
    cleaned = backup_path.strip()
    if not cleaned:
        raise ValueError("не указан путь к файлу бэкапа --backup")
    return {
        "schema_version": 1,
        "action": "restore",
        "apply": bool(apply),
        "backup_path": cleaned,
    }


def package_has_yoast(package: dict[str, Any]) -> bool:
    """Проверить, меняет ли пакет хотя бы один ключ Yoast SEO."""
    for op in package.get("operations") or []:
        meta = op.get("meta") or {}
        if any(k in meta for k in YOAST_META_KEYS):
            return True
    return False


def build_ssh_invocation(
    package: dict[str, Any],
    php_script: str,
    *,
    ssh_host: str = DEFAULT_SSH_HOST,
    wp_path: str = WP_PATH,
) -> tuple[list[str], bytes]:
    """Сформировать одну SSH-команду и stdin (php + JSON-манифест в base64)."""
    apply = bool(package.get("apply"))
    is_restore = package.get("action") == "restore"
    has_yoast = package_has_yoast(package)

    wp_quoted = shlex.quote(wp_path)
    eval_cmd = f'sudo -u www-data wp eval-file "$p" "$m" --path={wp_quoted}'
    yoast_cmd = f"sudo -u www-data wp yoast index --path={wp_quoted}"
    flush_cmd = f"sudo -u www-data wp cache flush --path={wp_quoted}"

    if apply and is_restore:
        after_eval = (
            f'if out=$({eval_cmd}); then '
            f'printf "%s\\n" "$out"; '
            f'if printf "%s\\n" "$out" | grep -q "yoast_changed=1"; then {yoast_cmd}; fi; '
            f'{flush_cmd}; '
            f'else rc=$?; printf "%s\\n" "$out"; exit $rc; fi'
        )
    elif apply:
        steps = [eval_cmd]
        if has_yoast:
            steps.append(yoast_cmd)
        steps.append(flush_cmd)
        after_eval = " && ".join(steps)
    else:
        after_eval = eval_cmd

    remote_script = (
        "umask 022 && "
        "p=/tmp/wp_content_apply_$$.php && "
        "m=/tmp/wp_content_manifest_$$.json && "
        "trap 'rm -f \"$p\" \"$m\"' EXIT && "
        "IFS= read -r a && printf '%s' \"$a\" | base64 -d > \"$p\" && "
        "IFS= read -r b && printf '%s' \"$b\" | base64 -d > \"$m\" && "
        f"{after_eval}"
    )

    php_b64 = base64.b64encode(php_script.encode("utf-8")).decode("ascii")
    pkg_json = json.dumps(package, ensure_ascii=False).encode("utf-8")
    pkg_b64 = base64.b64encode(pkg_json).decode("ascii")
    stdin_bytes = f"{php_b64}\n{pkg_b64}\n".encode("ascii")

    return ["ssh", ssh_host, remote_script], stdin_bytes


def execute_package(
    package: dict[str, Any],
    *,
    ssh_host: str = DEFAULT_SSH_HOST,
    php_path: Path = PHP_APPLY_PATH,
) -> int:
    php_script = _read_text_file(php_path)
    cmd, stdin_bytes = build_ssh_invocation(package, php_script, ssh_host=ssh_host)
    proc = subprocess.run(cmd, input=stdin_bytes, capture_output=True)
    if proc.stdout:
        sys.stdout.write(proc.stdout.decode("utf-8", errors="replace"))
    if proc.stderr:
        sys.stderr.write(proc.stderr.decode("utf-8", errors="replace"))
    return int(proc.returncode)


def _add_common_flags(sub: argparse.ArgumentParser) -> None:
    mode = sub.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true", help="применить изменения в БД (без флага — только dry-run)")
    mode.add_argument("--dry-run", action="store_true", help="режим проверки без записи (по умолчанию)")
    sub.add_argument("--host", default=DEFAULT_SSH_HOST, help=f"SSH-хост (по умолчанию {DEFAULT_SSH_HOST})")


def main(argv: list[str] | None = None) -> int:
    _stdout_utf8()
    parser = argparse.ArgumentParser(
        description="Пакетная синхронизация контента и SEO-меты insain.ru за 1 SSH-вызов"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_push = subparsers.add_parser("push", help="обновить post_content / post_excerpt / Yoast-мету записи")
    p_push.add_argument("--post-id", type=int, required=True, help="ID записи/товара")
    p_push.add_argument("--file", type=Path, default=None, help="HTML-файл для post_content")
    p_push.add_argument("--excerpt-file", type=Path, default=None, help="файл для post_excerpt")
    p_push.add_argument("--post-title", default=None, help="новый post_title")
    p_push.add_argument("--title", default=None, help="новый _yoast_wpseo_title")
    p_push.add_argument("--metadesc", default=None, help="новый _yoast_wpseo_metadesc")
    p_push.add_argument("--focuskw", default=None, help="новый _yoast_wpseo_focuskw")
    p_push.add_argument("--price-from", default=None, help="ориентир цены «от» (_insain_price_from, RUB)")
    p_push.add_argument("--price-to", default=None, help="верхний ориентир цены (_insain_price_to, RUB)")
    p_push.add_argument("--offer-count", type=int, default=None, help="число вариантов для AggregateOffer")
    p_push.add_argument("--allow-supplier", action="store_true", help="разрешить правку товаров с SKU prg/dbp")
    p_push.add_argument("--tag", default=None, help="метка имени бэкапа")
    _add_common_flags(p_push)

    p_repl = subparsers.add_parser("replace", help="точечные текстовые замены (в т. ч. WPBakery/Porto)")
    p_repl.add_argument("--post-id", type=int, required=True, help="ID записи/шаблона")
    p_repl.add_argument("--pair", action="append", default=[], required=True, help="пара замены old::new")
    p_repl.add_argument("--title", default=None, help="новый _yoast_wpseo_title")
    p_repl.add_argument("--metadesc", default=None, help="новый _yoast_wpseo_metadesc")
    p_repl.add_argument("--focuskw", default=None, help="новый _yoast_wpseo_focuskw")
    p_repl.add_argument("--price-from", default=None, help="ориентир цены «от» (_insain_price_from, RUB)")
    p_repl.add_argument("--price-to", default=None, help="верхний ориентир цены (_insain_price_to, RUB)")
    p_repl.add_argument("--offer-count", type=int, default=None, help="число вариантов для AggregateOffer")
    p_repl.add_argument("--allow-supplier", action="store_true", help="разрешить правку товаров с SKU prg/dbp")
    p_repl.add_argument("--tag", default=None, help="метка имени бэкапа")
    _add_common_flags(p_repl)

    p_term = subparsers.add_parser("term", help="обновить description рубрики (со снятием wp_filter_kses)")
    p_term.add_argument("--taxonomy", default="product_cat", help="таксономия (по умолчанию product_cat)")
    p_term.add_argument("--term-id", type=int, required=True, help="ID терма")
    p_term.add_argument("--file", type=Path, required=True, help="HTML-файл описания рубрики")
    p_term.add_argument("--tag", default=None, help="метка имени бэкапа")
    _add_common_flags(p_term)

    p_batch = subparsers.add_parser("batch", help="пакетное применение операций из JSON-манифеста")
    p_batch.add_argument("--manifest", type=Path, required=True, help="путь к JSON-манифесту")
    p_batch.add_argument("--allow-supplier", action="store_true", help="разрешить правку товаров с SKU prg/dbp")
    p_batch.add_argument("--tag", default=None, help="метка имени бэкапа")
    _add_common_flags(p_batch)

    p_restore = subparsers.add_parser("restore", help="откат объектов из JSON-бэкапа на сервере")
    p_restore.add_argument("--backup", required=True, help="путь к JSON-бэкапу на сервере (/tmp/wp-content-*.json)")
    _add_common_flags(p_restore)

    args = parser.parse_args(argv)
    try:
        if args.command == "push":
            content = _read_text_file(args.file) if args.file is not None else None
            excerpt = _read_text_file(args.excerpt_file) if args.excerpt_file is not None else None
            package = build_push_package(
                post_id=args.post_id,
                content=content,
                excerpt=excerpt,
                post_title=args.post_title,
                title=args.title,
                metadesc=args.metadesc,
                focuskw=args.focuskw,
                price_from=args.price_from,
                price_to=args.price_to,
                offer_count=args.offer_count,
                apply=bool(args.apply),
                allow_supplier=bool(args.allow_supplier),
                tag=args.tag,
            )
        elif args.command == "replace":
            pairs = [parse_pair(item) for item in args.pair]
            package = build_replace_package(
                post_id=args.post_id,
                pairs=pairs,
                title=args.title,
                metadesc=args.metadesc,
                focuskw=args.focuskw,
                price_from=args.price_from,
                price_to=args.price_to,
                offer_count=args.offer_count,
                apply=bool(args.apply),
                allow_supplier=bool(args.allow_supplier),
                tag=args.tag,
            )
        elif args.command == "term":
            description = _read_text_file(args.file)
            package = build_term_package(
                taxonomy=args.taxonomy,
                term_id=args.term_id,
                description=description,
                apply=bool(args.apply),
                tag=args.tag,
            )
        elif args.command == "batch":
            manifest_path = args.manifest
            manifest = json.loads(_read_text_file(manifest_path))
            package = build_batch_package(
                manifest,
                base_dir=manifest_path.resolve().parent,
                apply=bool(args.apply),
                allow_supplier=bool(args.allow_supplier),
                tag=args.tag,
            )
        else:
            package = build_restore_package(backup_path=args.backup, apply=bool(args.apply))
    except (ValueError, FileNotFoundError, json.JSONDecodeError) as exc:
        print(f"стоп: {exc}", file=sys.stderr)
        return 1

    return execute_package(package, ssh_host=args.host)


if __name__ == "__main__":
    sys.exit(main())
