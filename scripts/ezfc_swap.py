#!/usr/bin/env python3
"""Пакетный swap ezfc_form_id между боевыми формами ezFC (старый JS) и копиями (API).

Примеры:
  python scripts/ezfc_swap.py check --batch 1
  python scripts/ezfc_swap.py apply --batch 1 [--allow-drift]
  python scripts/ezfc_swap.py smoke --batch 1
  python scripts/ezfc_swap.py restore --backup /tmp/ezfc-swap-batch-1-....json [--apply]
  python scripts/ezfc_swap.py check --manifest path/to/manifest.json

smoke после проверки calcApi запрашивает страницу от пользователя с правом
read_material. Логин: INSAIN_SMOKE_USER (окружение или локальный .env, в git и
в вывод не попадает). Пароль INSAIN_SMOKE_PASSWORD для smoke не нужен: короткая
сессия WordPress выпускается через wp-cli по SSH, без формы wp-login.php.

Старые боевые формы не удаляются и не меняются: они переезжают на черновики товаров
для прямого сравнения, а откат любого пакета — одна команда restore.
"""

from __future__ import annotations

import argparse
import base64
import gzip
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Sequence

ROOT = Path(__file__).resolve().parents[1]
PHP_APPLY_PATH = ROOT / "scripts" / "ezfc_swap_apply.php"
DEFAULT_SSH_HOST = "insain-prod"
WP_PATH = "/var/www/insain.ru"
SITE_BASE = "https://insain.ru"
SMOKE_SESSION_TTL = 600
_B64_RE = re.compile(r"^[A-Za-z0-9+/]+={0,2}$")

# PHP без пользовательских строк: логин, token и id подставляются как JSON в base64.
_PHP_SMOKE_SESSION_CREATE = r"""<?php
$raw = "__PAYLOAD_B64__";
$in = json_decode(base64_decode(trim((string) $raw), true), true);
if (!is_array($in) || empty($in["login"]) || !is_string($in["login"])) {
    echo json_encode(array("ok" => false, "error" => "bad_payload"));
    return;
}
$login = $in["login"];
$ttl = isset($in["ttl"]) ? (int) $in["ttl"] : 600;
if ($ttl < 60) {
    $ttl = 60;
}
if ($ttl > 3600) {
    $ttl = 3600;
}
$user = get_user_by("login", $login);
if (!$user) {
    echo json_encode(array("ok" => false, "error" => "user_not_found"));
    return;
}
if (!user_can($user, "read_material")) {
    echo json_encode(array("ok" => false, "error" => "no_read_material"));
    return;
}
$expiration = time() + $ttl;
$manager = WP_Session_Tokens::get_instance($user->ID);
$token = $manager->create($expiration);
if (!is_string($token) || $token === "") {
    echo json_encode(array("ok" => false, "error" => "token_create_failed"));
    return;
}
$cookie = wp_generate_auth_cookie($user->ID, $expiration, "logged_in", $token);
if (!is_string($cookie) || $cookie === "") {
    $manager->destroy($token);
    echo json_encode(array("ok" => false, "error" => "cookie_failed"));
    return;
}
echo json_encode(array(
    "ok" => true,
    "user_id" => (int) $user->ID,
    "cookie_name" => LOGGED_IN_COOKIE,
    "cookie" => $cookie,
    "token" => $token,
    "expiration" => $expiration,
));
"""

_PHP_SMOKE_SESSION_DESTROY = r"""<?php
$raw = "__PAYLOAD_B64__";
$in = json_decode(base64_decode(trim((string) $raw), true), true);
if (!is_array($in)) {
    echo json_encode(array("ok" => false, "error" => "bad_payload"));
    return;
}
$user_id = isset($in["user_id"]) ? (int) $in["user_id"] : 0;
$token = isset($in["token"]) ? (string) $in["token"] : "";
if ($user_id <= 0 || $token === "") {
    echo json_encode(array("ok" => false, "error" => "bad_payload"));
    return;
}
WP_Session_Tokens::get_instance($user_id)->destroy($token);
echo json_encode(array("ok" => true));
"""

_SMOKE_SESSION_ERRORS = {
    "bad_payload": "некорректные данные для сессии smoke",
    "user_not_found": "пользователь smoke не найден",
    "no_read_material": "у пользователя smoke нет права read_material",
    "token_create_failed": "не удалось создать сессию smoke",
    "cookie_failed": "не удалось выпустить cookie сессии smoke",
}

# Пакет 1: 14 форм из todo/forms-batch-switch.md (проверены на копиях и приняты).
BATCH_1_PAIRS: list[dict[str, Any]] = [
    {"slug": "plaque", "live_form": 69, "copy_form": 86, "draft_product": 2586879, "url": "/catalog/kalkulyator-nagradnyh-plaketok/"},
    {"slug": "uv_print", "live_form": 26, "copy_form": 87, "draft_product": 2586881, "url": "/catalog/uf-pechat-na-suveniry/"},
    {"slug": "mug", "live_form": 41, "copy_form": 88, "draft_product": 2586882, "url": "/catalog/kalkulyator-sublimaczionnoj-pechati-na-kruzhki/"},
    {"slug": "embossing", "live_form": 85, "copy_form": 89, "draft_product": 2586883, "url": "/catalog/kalkulyator-tisneniya/"},
    {"slug": "acrylic_prizes", "live_form": 78, "copy_form": 91, "draft_product": 2586884, "url": "/catalog/kalkulyator-akrilovyh-prizov/"},
    {"slug": "presswall", "live_form": 46, "copy_form": 92, "draft_product": 2586885, "url": "/catalog/kalkulyator-pressvolov/"},
    {"slug": "rollup", "live_form": 49, "copy_form": 93, "draft_product": 2586886, "url": "/catalog/kalkulyator-rollapov/"},
    {"slug": "pennant", "live_form": 73, "copy_form": 94, "draft_product": 2586887, "url": "/catalog/kalkulyator-vympelov-bumazhnyh/"},
    {"slug": "flag", "live_form": 55, "copy_form": 95, "draft_product": 2586888, "url": "/catalog/kalkulyator-flazhkov-bumazhnyh/"},
    {"slug": "print_sheet", "live_form": 6, "copy_form": 96, "draft_product": 2586890, "url": "/catalog/listovki-pod-zakaz/"},
    {"slug": "sticker", "live_form": 22, "copy_form": 97, "draft_product": 2586891, "url": "/catalog/plotternaya-rezka/"},
    {"slug": "laser", "live_form": 28, "copy_form": 98, "draft_product": 2586892, "url": "/catalog/lazernaya-gravirovka-i-rezka/"},
    {"slug": "print_roll", "live_form": 23, "copy_form": 99, "draft_product": 2586893, "url": "/catalog/shirokoformatnaya-pechat-na-zakaz/"},
    {"slug": "print_offset", "live_form": 82, "copy_form": 100, "draft_product": 2586895, "url": "/catalog/listovki-po-akczii/"},
]

# Пакет 2: 10 форм из todo/forms-batch-switch-2.md (хвост slug + пачка 4).
BATCH_2_PAIRS: list[dict[str, Any]] = [
    {"slug": "print_sheet", "live_form": 19, "copy_form": 107, "draft_product": 2586903, "url": "/catalog/vizitki/"},
    {"slug": "print_offset", "live_form": 83, "copy_form": 109, "draft_product": 2586905, "url": "/catalog/vizitki-po-akczii/"},
    {"slug": "sticker", "live_form": 29, "copy_form": 108, "draft_product": 2586904, "url": "/catalog/stikerpak/"},
    {"slug": "poly_sticker", "live_form": 30, "copy_form": 106, "draft_product": 2586902, "url": "/catalog/naklejki-s-polimernoj-zalivkoj/"},
    {"slug": "poly_sticker_pack", "live_form": 70, "copy_form": 112, "draft_product": 2586908, "url": "/catalog/stikerpaki-s-polimernoj-zalivkoj/"},
    {"slug": "notebook", "live_form": 45, "copy_form": 102, "draft_product": 2586897, "url": "/catalog/kalkulyator-bloknotov/"},
    {"slug": "milling", "live_form": 35, "copy_form": 111, "draft_product": 2586907, "url": "/catalog/frezerovka-listovyh-materialov/"},
    {"slug": "pad_print", "live_form": 38, "copy_form": 110, "draft_product": 2586906, "url": "/catalog/tampopechat/"},
    {"slug": "heat_press", "live_form": 40, "copy_form": 105, "draft_product": 2586901, "url": "/catalog/kalkulyator-naneseniya-na-odezhdu/"},
    {"slug": "canvas", "live_form": 80, "copy_form": 103, "draft_product": 2586898, "url": "/catalog/canvas/"},
]

# Пакет 3: 7 форм пачки 5 из todo/forms-batch-switch-3.md (10 опубликованных страниц).
BATCH_3_PAIRS: list[dict[str, Any]] = [
    {"slug": "button_pins", "live_form": 12, "copy_form": 101, "draft_product": 2586896, "url": "/catalog/znachki-zakatnye-kruglye/"},
    {"slug": "metal_pins", "live_form": 34, "copy_form": 113, "draft_product": 2586909, "url": "/catalog/znachki-metallicheskie-s-emalyami/"},
    {
        "slug": "badge",
        "live_form": 64,
        "copy_form": 114,
        "draft_product": 2586910,
        "url": "/catalog/bejdzhi-s-uf-pechatyu/",
        "extra_urls": ["/catalog/bejdzhi-s-lazernoj-gravirovkoj/"],
    },
    {"slug": "badge", "live_form": 31, "copy_form": 123, "draft_product": 2586920, "url": "/catalog/bejdzhi-s-polimernoj-zalivkoj/"},
    {"slug": "badge", "live_form": 60, "copy_form": 124, "draft_product": 2586929, "url": "/catalog/znachki-polimernye/"},
    {
        "slug": "badge",
        "live_form": 61,
        "copy_form": 125,
        "draft_product": 2586930,
        "url": "/catalog/znachki-plastikovye-s-gravirovkoj/",
        "extra_urls": [
            "/catalog/znachki-plastikovye-s-uf-pechatyu/",
            "/catalog/znachki-derevyannye/",
        ],
    },
    {"slug": "badge", "live_form": 84, "copy_form": 126, "draft_product": 2586931, "url": "/catalog/bejdzhi-laminirovannye/"},
]

BATCHES: dict[str, dict[str, Any]] = {
    "1": {"batch": "batch-1", "pairs": BATCH_1_PAIRS},
    "2": {"batch": "batch-2", "pairs": BATCH_2_PAIRS},
    "3": {"batch": "batch-3", "pairs": BATCH_3_PAIRS},
}


def _stdout_utf8() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except (OSError, ValueError):
            pass


def _clean_extra_urls(raw: Any, slug: str) -> list[str]:
    """Нормализовать опциональное поле extra_urls: список непустых уникальных строк."""
    if raw is None:
        return []
    if not isinstance(raw, list):
        raise ValueError(f"пара {slug}: extra_urls должен быть списком")
    cleaned: list[str] = []
    seen: set[str] = set()
    for idx, item in enumerate(raw, 1):
        if not isinstance(item, str):
            raise ValueError(f"пара {slug}: extra_urls[{idx}] должен быть строкой")
        url = item.strip()
        if not url:
            raise ValueError(f"пара {slug}: пустой extra_urls[{idx}]")
        if url in seen:
            raise ValueError(f"пара {slug}: дубль extra_urls={url}")
        seen.add(url)
        cleaned.append(url)
    return cleaned


def pair_smoke_urls(pair: dict[str, Any]) -> list[str]:
    """Все URL пары для smoke: основной url и опциональные extra_urls."""
    urls: list[str] = []
    primary = str(pair.get("url") or "").strip()
    if primary:
        urls.append(primary)
    extra = pair.get("extra_urls") or []
    if isinstance(extra, list):
        for item in extra:
            url = str(item).strip()
            if url and url not in urls:
                urls.append(url)
    return urls


def validate_manifest(manifest: dict[str, Any]) -> dict[str, Any]:
    """Проверить структуру манифеста swap: уникальность ID, валидность пар."""
    if not isinstance(manifest, dict):
        raise ValueError("манифест должен быть JSON-объектом")
    pairs = manifest.get("pairs")
    if not isinstance(pairs, list) or not pairs:
        raise ValueError("в манифесте должен быть непустой список pairs")

    seen_live: set[int] = set()
    seen_copy: set[int] = set()
    seen_draft: set[int] = set()
    seen_urls: set[str] = set()
    cleaned: list[dict[str, Any]] = []

    for idx, pair in enumerate(pairs, 1):
        if not isinstance(pair, dict):
            raise ValueError(f"пара #{idx}: ожидается объект")
        slug = str(pair.get("slug", "")).strip()
        live = pair.get("live_form")
        copy = pair.get("copy_form")
        draft = pair.get("draft_product", 0)
        url = str(pair.get("url", "")).strip()
        extra_urls = _clean_extra_urls(pair.get("extra_urls"), slug)

        if not slug:
            raise ValueError(f"пара #{idx}: пустой slug")
        if not isinstance(live, int) or isinstance(live, bool) or live <= 0:
            raise ValueError(f"пара {slug}: некорректный live_form={live!r}")
        if not isinstance(copy, int) or isinstance(copy, bool) or copy <= 0:
            raise ValueError(f"пара {slug}: некорректный copy_form={copy!r}")
        if live == copy:
            raise ValueError(f"пара {slug}: live_form и copy_form совпадают ({live})")
        if not isinstance(draft, int) or isinstance(draft, bool) or draft < 0:
            raise ValueError(f"пара {slug}: некорректный draft_product={draft!r}")

        if live in seen_live or live in seen_copy:
            raise ValueError(f"пара {slug}: дубль live_form={live}")
        if copy in seen_copy or copy in seen_live:
            raise ValueError(f"пара {slug}: дубль copy_form={copy}")
        if draft > 0 and draft in seen_draft:
            raise ValueError(f"пара {slug}: дубль draft_product={draft}")

        for smoke_url in ([url] if url else []) + extra_urls:
            if smoke_url in seen_urls:
                raise ValueError(f"пара {slug}: дубль url={smoke_url}")
            seen_urls.add(smoke_url)

        seen_live.add(live)
        seen_copy.add(copy)
        if draft > 0:
            seen_draft.add(draft)

        cleaned_pair: dict[str, Any] = {
            "slug": slug,
            "live_form": live,
            "copy_form": copy,
            "draft_product": draft,
            "url": url,
        }
        if extra_urls:
            cleaned_pair["extra_urls"] = extra_urls
        cleaned.append(cleaned_pair)

    batch = re.sub(r"[^a-zA-Z0-9_-]", "", str(manifest.get("batch", "custom"))) or "custom"
    return {"batch": batch, "pairs": cleaned}


def load_manifest(batch: str | None, manifest_path: str | None) -> dict[str, Any]:
    """Загрузить манифест по номеру пакета или пути к JSON-файлу."""
    if manifest_path:
        raw = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
        return validate_manifest(raw)
    if batch and batch in BATCHES:
        return validate_manifest(BATCHES[batch])
    raise ValueError(f"укажите --batch ({', '.join(sorted(BATCHES))}) или --manifest <путь>")


def check_smoke_html(html: str, copy_form: int, slug: str) -> tuple[bool, list[str]]:
    """Проверить HTML боевой страницы после swap: id новой формы и вызов calcApi."""
    issues: list[str] = []
    form_marker = f"ezfc-form-{copy_form}"
    if form_marker not in html:
        issues.append(f"нет {form_marker}")
    api_re = re.compile(rf"calcApi\(\s*['\"]{re.escape(slug)}['\"]")
    if not api_re.search(html):
        issues.append(f"нет calcApi('{slug}'")
    return (len(issues) == 0, issues)


def check_smoke_material_html(html: str) -> tuple[bool, list[str]]:
    """Проверить HTML страницы от пользователя с read_material: блок таблицы материалов."""
    if "data-material-table" not in html:
        return False, ["нет data-material-table"]
    return True, []


def check_copy_material_block(elements: Sequence[dict[str, Any]]) -> tuple[bool, list[str]]:
    """Проверить элементы копии: есть htmMaterial, в HTML которого есть data-material-table."""
    for el in elements:
        data: Any = None
        if isinstance(el, dict):
            if isinstance(el.get("parsed"), dict):
                data = el["parsed"]
            elif isinstance(el.get("data"), dict):
                data = el["data"]
            else:
                data = el
        if not isinstance(data, dict):
            continue
        name = str(data.get("name", ""))
        html = str(data.get("html", ""))
        if name == "htmMaterial" and "data-material-table" in html:
            return True, []
    return False, ["нет htmMaterial с data-material-table"]


def _load_local_env() -> None:
    """Подхватить локальный .env, не перезаписывая уже заданное окружение."""
    env_path = ROOT / ".env"
    if not env_path.is_file():
        return
    try:
        text = env_path.read_text(encoding="utf-8")
    except OSError:
        return
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip("'\"").strip()
        if key and key not in os.environ:
            os.environ[key] = value


def load_smoke_credentials() -> tuple[str, str] | None:
    """Логин smoke-пользователя с read_material. Пароль для SSH-сессии не обязателен.

    Возвращает (логин, пароль); пароль может быть пустой строкой. Значения в вывод не пишутся.
    """
    _load_local_env()
    user = os.environ.get("INSAIN_SMOKE_USER", "").strip()
    password = os.environ.get("INSAIN_SMOKE_PASSWORD", "").strip()
    if user:
        return user, password
    return None


def _decode_body(raw: bytes, encoding_header: str) -> str:
    if encoding_header.lower() == "gzip":
        raw = gzip.decompress(raw)
    return raw.decode("utf-8", errors="replace")


def _fetch_page(
    url: str,
    timeout: float,
    *,
    opener: urllib.request.OpenerDirector | None = None,
    cookie: str | None = None,
) -> tuple[int, str]:
    headers = {
        "User-Agent": "insain-ezfc-smoke/1.0",
        "Accept-Encoding": "gzip",
        "Connection": "close",
    }
    if cookie:
        if any(ch in cookie for ch in "\r\n"):
            raise RuntimeError("сессия smoke: некорректная cookie")
        headers["Cookie"] = cookie
    req = urllib.request.Request(url, headers=headers)
    open_fn = opener.open if opener is not None else urllib.request.urlopen
    with open_fn(req, timeout=timeout) as resp:
        status = int(resp.status)
        raw = resp.read()
        html = _decode_body(raw, resp.headers.get("Content-Encoding", ""))
    return status, html


def _encode_smoke_payload(data: dict[str, Any]) -> str:
    """JSON → base64 только из безопасного алфавита, без сырых строк в PHP."""
    raw = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    payload = base64.b64encode(raw).decode("ascii")
    if not payload or not _B64_RE.fullmatch(payload):
        raise RuntimeError("некорректные данные для сессии smoke")
    return payload


def _php_with_payload(template: str, payload_b64: str) -> str:
    if not _B64_RE.fullmatch(payload_b64):
        raise RuntimeError("некорректные данные для сессии smoke")
    if "__PAYLOAD_B64__" not in template:
        raise RuntimeError("некорректный шаблон сессии smoke")
    return template.replace("__PAYLOAD_B64__", payload_b64)


def _parse_wp_json(stdout: str) -> dict[str, Any] | None:
    """Достать JSON-объект из stdout wp-cli, игнорируя предупреждения плагинов."""
    text = stdout or ""
    for line in reversed(text.splitlines()):
        candidate = line.strip()
        if candidate.startswith("{") and candidate.endswith("}"):
            try:
                data = json.loads(candidate)
            except json.JSONDecodeError:
                continue
            if isinstance(data, dict):
                return data
    start = text.rfind("{")
    end = text.rfind("}")
    if start >= 0 and end > start:
        try:
            data = json.loads(text[start : end + 1])
        except json.JSONDecodeError:
            return None
        if isinstance(data, dict):
            return data
    return None


def _ssh_wp_eval_php(php: str, *, ssh_host: str) -> dict[str, Any]:
    """Выполнить PHP через wp eval-file - по SSH. Stdout с cookie в исключения не попадает."""
    remote_cmd = f"sudo -u www-data wp eval-file - --path={WP_PATH}"
    try:
        proc = subprocess.run(
            ["ssh", ssh_host, remote_cmd],
            input=php.encode("utf-8"),
            capture_output=True,
            check=False,
        )
    except OSError:
        raise RuntimeError("не удалось выполнить wp-cli по SSH") from None
    stdout = proc.stdout.decode("utf-8", errors="replace") if proc.stdout else ""
    parsed = _parse_wp_json(stdout)
    if proc.returncode != 0 or parsed is None:
        raise RuntimeError("не удалось выполнить wp-cli по SSH")
    return parsed


def _session_error_message(parsed: dict[str, Any] | None, fallback: str) -> str:
    if not parsed:
        return fallback
    code = str(parsed.get("error") or "")
    return _SMOKE_SESSION_ERRORS.get(code, fallback)


def smoke_cookie_header(session: dict[str, Any]) -> str:
    """Собрать заголовок Cookie: LOGGED_IN_COOKIE=<cookie>. Значение в вывод не пишется."""
    name = str(session.get("cookie_name") or "").strip()
    value = str(session.get("cookie") or "")
    if not name or not value:
        raise RuntimeError("не удалось выпустить cookie сессии smoke")
    if any(ch in name or ch in value for ch in "\r\n;"):
        raise RuntimeError("сессия smoke: некорректная cookie")
    return f"{name}={value}"


def issue_smoke_session(
    user: str,
    *,
    ssh_host: str = DEFAULT_SSH_HOST,
    ttl: int = SMOKE_SESSION_TTL,
) -> dict[str, Any]:
    """Выпустить короткую WP-сессию smoke-пользователя через wp-cli. Секреты не печатаются."""
    login = (user or "").strip()
    if not login:
        raise RuntimeError("нет INSAIN_SMOKE_USER для сессии smoke")
    payload = _encode_smoke_payload({"login": login, "ttl": int(ttl)})
    php = _php_with_payload(_PHP_SMOKE_SESSION_CREATE, payload)
    try:
        parsed = _ssh_wp_eval_php(php, ssh_host=ssh_host)
    except RuntimeError:
        raise
    except Exception:
        raise RuntimeError("не удалось выпустить сессию smoke") from None
    if not parsed.get("ok"):
        raise RuntimeError(_session_error_message(parsed, "не удалось выпустить сессию smoke"))
    user_id = parsed.get("user_id")
    token = parsed.get("token")
    cookie_name = parsed.get("cookie_name")
    cookie = parsed.get("cookie")
    if (
        not isinstance(user_id, int)
        or isinstance(user_id, bool)
        or user_id <= 0
        or not isinstance(token, str)
        or not token
        or not isinstance(cookie_name, str)
        or not cookie_name
        or not isinstance(cookie, str)
        or not cookie
    ):
        if isinstance(user_id, int) and not isinstance(user_id, bool) and user_id > 0 and isinstance(token, str) and token:
            try:
                destroy_smoke_session({"user_id": user_id, "token": token}, ssh_host=ssh_host)
            except RuntimeError:
                pass
        raise RuntimeError("не удалось выпустить сессию smoke")
    return {
        "user_id": user_id,
        "token": token,
        "cookie_name": cookie_name,
        "cookie": cookie,
    }


def destroy_smoke_session(
    session: dict[str, Any],
    *,
    ssh_host: str = DEFAULT_SSH_HOST,
) -> None:
    """Отозвать токен сессии smoke. Token и cookie в исключения не попадают."""
    user_id = session.get("user_id")
    token = session.get("token")
    if (
        not isinstance(user_id, int)
        or isinstance(user_id, bool)
        or user_id <= 0
        or not isinstance(token, str)
        or not token
    ):
        raise RuntimeError("не удалось отозвать сессию smoke")
    payload = _encode_smoke_payload({"user_id": user_id, "token": token})
    php = _php_with_payload(_PHP_SMOKE_SESSION_DESTROY, payload)
    try:
        parsed = _ssh_wp_eval_php(php, ssh_host=ssh_host)
    except RuntimeError:
        raise RuntimeError("не удалось отозвать сессию smoke") from None
    except Exception:
        raise RuntimeError("не удалось отозвать сессию smoke") from None
    if not parsed.get("ok"):
        raise RuntimeError("не удалось отозвать сессию smoke")


def _run_cmd(cmd: Sequence[str]) -> int:
    proc = subprocess.run(cmd, check=False)
    return proc.returncode


def run_remote_swap(
    manifest: dict[str, Any],
    mode: str,
    *,
    ssh_host: str = DEFAULT_SSH_HOST,
    allow_drift: bool = False,
) -> int:
    """Передать PHP + JSON на VDS и запустить wp eval-file."""
    if not PHP_APPLY_PATH.is_file():
        raise FileNotFoundError(f"нет файла {PHP_APPLY_PATH}")

    remote_php = "/tmp/ezfc_swap_apply.php"
    remote_pkg = f"/tmp/ezfc-swap-pkg-{manifest['batch']}.json"

    with tempfile.NamedTemporaryFile("w", suffix=".json", encoding="utf-8", delete=False) as tmp:
        json.dump(manifest, tmp, ensure_ascii=False, indent=2)
        local_pkg = Path(tmp.name)

    try:
        rc = _run_cmd(["scp", "-q", str(PHP_APPLY_PATH), f"{ssh_host}:{remote_php}"])
        if rc != 0:
            return rc
        rc = _run_cmd(["scp", "-q", str(local_pkg), f"{ssh_host}:{remote_pkg}"])
        if rc != 0:
            return rc

        extra = " allow-drift" if allow_drift else ""
        remote_cmd = (
            f"sudo -u www-data wp eval-file {remote_php} {remote_pkg} {mode}{extra}"
            f" --path={WP_PATH}"
        )
        if mode == "apply":
            remote_cmd += (
                f" && sudo -u www-data wp cache flush --path={WP_PATH}"
                f" && (sudo -u www-data wp litespeed-purge all --path={WP_PATH} 2>/dev/null || true)"
            )
        return _run_cmd(["ssh", ssh_host, remote_cmd])
    finally:
        local_pkg.unlink(missing_ok=True)


def run_remote_restore(
    backup_path: str,
    *,
    apply: bool,
    ssh_host: str = DEFAULT_SSH_HOST,
) -> int:
    """Выполнить откат (или dry-run отката) на VDS по файлу бэкапа."""
    if not PHP_APPLY_PATH.is_file():
        raise FileNotFoundError(f"нет файла {PHP_APPLY_PATH}")
    remote_php = "/tmp/ezfc_swap_apply.php"
    rc = _run_cmd(["scp", "-q", str(PHP_APPLY_PATH), f"{ssh_host}:{remote_php}"])
    if rc != 0:
        return rc
    flag = " apply" if apply else ""
    remote_cmd = (
        f"sudo -u www-data wp eval-file {remote_php} restore {backup_path}{flag}"
        f" --path={WP_PATH}"
    )
    if apply:
        remote_cmd += (
            f" && sudo -u www-data wp cache flush --path={WP_PATH}"
            f" && (sudo -u www-data wp litespeed-purge all --path={WP_PATH} 2>/dev/null || true)"
        )
    return _run_cmd(["ssh", ssh_host, remote_cmd])


def _smoke_one(
    pair: dict[str, Any],
    base: str,
    timeout: float,
    *,
    auth_cookie: str,
) -> tuple[bool, str]:
    url_path = pair.get("url") or ""
    if not url_path:
        return True, f"  SKIP {pair['slug']}: не задан url"
    full_url = url_path if url_path.startswith("http") else f"{base}{url_path}"
    try:
        status, html = _fetch_page(full_url, timeout)
    except urllib.error.HTTPError as exc:
        return False, f"  FAIL {pair['slug']} ({pair['copy_form']}): HTTP {exc.code} — {full_url}"
    except Exception as exc:  # noqa: BLE001
        return False, f"  FAIL {pair['slug']} ({pair['copy_form']}): {exc} — {full_url}"

    ok, issues = check_smoke_html(html, pair["copy_form"], pair["slug"])
    if status != 200 or not ok:
        detail = f"HTTP {status}" + ("; " + ", ".join(issues) if issues else "")
        return False, f"  FAIL {pair['slug']} (form {pair['copy_form']}): {detail} — {url_path}"

    try:
        auth_status, auth_html = _fetch_page(full_url, timeout, cookie=auth_cookie)
    except urllib.error.HTTPError as exc:
        return False, (
            f"  FAIL {pair['slug']} ({pair['copy_form']}): "
            f"сессия read_material HTTP {exc.code} — {full_url}"
        )
    except Exception as exc:  # noqa: BLE001
        return False, (
            f"  FAIL {pair['slug']} ({pair['copy_form']}): "
            f"сессия read_material {exc} — {full_url}"
        )

    mat_ok, mat_issues = check_smoke_material_html(auth_html)
    if auth_status == 200 and mat_ok:
        return True, f"  OK   {pair['slug']} (form {pair['copy_form']}): 200 — {url_path}"
    detail = f"сессия read_material HTTP {auth_status}" + (
        "; " + ", ".join(mat_issues) if mat_issues else ""
    )
    return False, f"  FAIL {pair['slug']} (form {pair['copy_form']}): {detail} — {url_path}"


def run_smoke(
    manifest: dict[str, Any],
    *,
    site_base: str = SITE_BASE,
    timeout: float = 20.0,
    ssh_host: str = DEFAULT_SSH_HOST,
) -> int:
    """Быстрый HTTP-smoke боевых URL пакета после swap."""
    base = site_base.rstrip("/")
    creds = load_smoke_credentials()
    if creds is None:
        print(
            "FAIL smoke: нет логина пользователя с read_material "
            "(задайте INSAIN_SMOKE_USER)",
            flush=True,
        )
        return 1

    session: dict[str, Any] | None = None
    rc = 1
    try:
        session = issue_smoke_session(creds[0], ssh_host=ssh_host)
        auth_cookie = smoke_cookie_header(session)

        targets: list[dict[str, Any]] = []
        for pair in manifest["pairs"]:
            for url in pair_smoke_urls(pair):
                targets.append({**pair, "url": url})

        failed = 0
        print(f"SMOKE {manifest['batch']} ({len(targets)} страниц):", flush=True)
        with ThreadPoolExecutor(max_workers=4) as pool:
            results = list(
                pool.map(
                    lambda p: _smoke_one(p, base, timeout, auth_cookie=auth_cookie),
                    targets,
                )
            )
        for ok, line in results:
            print(line, flush=True)
            if not ok:
                failed += 1

        print(f"Итого smoke: {len(targets) - failed}/{len(targets)} OK", flush=True)
        rc = 0 if failed == 0 else 1
    except RuntimeError as exc:
        print(f"FAIL smoke: {exc}", flush=True)
        rc = 1
    finally:
        if session is not None:
            try:
                destroy_smoke_session(session, ssh_host=ssh_host)
            except RuntimeError as exc:
                print(f"FAIL smoke: {exc}", flush=True)
                rc = 1
    return rc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Swap ezfc_form_id боевых форм и копий API.")
    sub = parser.add_subparsers(dest="command", required=True)

    for cmd in ("check", "apply", "smoke"):
        p = sub.add_parser(cmd)
        p.add_argument("--batch", choices=sorted(BATCHES), help="Встроенный пакет (например, 1)")
        p.add_argument("--manifest", help="Путь к JSON-манифесту пар")
        p.add_argument("--ssh-host", default=DEFAULT_SSH_HOST)
        if cmd == "apply":
            p.add_argument("--allow-drift", action="store_true", help="Разрешить запись при дрейфе опций")
        if cmd == "smoke":
            p.add_argument("--site-base", default=SITE_BASE)

    pr = sub.add_parser("restore")
    pr.add_argument("--backup", required=True, help="Путь к JSON-бэкапу на VDS (/tmp/ezfc-swap-....json)")
    pr.add_argument("--apply", action="store_true", help="Выполнить откат (без флага — только показ)")
    pr.add_argument("--ssh-host", default=DEFAULT_SSH_HOST)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    _stdout_utf8()
    args = build_parser().parse_args(argv)
    if args.command == "restore":
        return run_remote_restore(args.backup, apply=args.apply, ssh_host=args.ssh_host)

    manifest = load_manifest(args.batch, args.manifest)
    if args.command == "smoke":
        return run_smoke(manifest, site_base=args.site_base, ssh_host=args.ssh_host)
    if args.command == "check":
        return run_remote_swap(manifest, "check", ssh_host=args.ssh_host)
    if args.command == "apply":
        return run_remote_swap(
            manifest,
            "apply",
            ssh_host=args.ssh_host,
            allow_drift=args.allow_drift,
        )
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
