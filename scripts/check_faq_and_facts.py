#!/usr/bin/env python3
"""Сверка FAQ и фактов https://insain.ru с docs/site/facts.md.

`--check-draft PATH` — локальный черновик блока `wp:yoast/faq-block`
(ровно 19 вопросов, без Lorem, вопроса 17, порогов аудита, WhatsApp,
Instagram, «офис 1» в вопросе про реквизиты и «помещ. 8» в вопросе 2).
Код 0 и строка `ok draft (19 questions)`.

Без аргументов — боевые страницы. По строке `ok <адрес>` или причина.
На `/faq/` ссылки `{"@id"}` в `mainEntity` разворачиваются по `@graph`.
«Требования к макету» ищутся в блоке FAQ и в текстах FAQPage, не в подвале.
На `/about/` числа счётчиков читаются из видимого текста и из `data-counter-value`
(до анимации Porto в тексте счётчика «0»).
Код 0, только если все проверки прошли.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from html import unescape
from pathlib import Path

HOME = "https://insain.ru/"
ABOUT = "https://insain.ru/about/"
CONTACTS_ALL = "https://insain.ru/contacts/all/"
CALENDAR = "https://insain.ru/category/print/kalendari/nastolnye-kalendari-2020-2021/"
FAQ_URL = "https://insain.ru/faq/"
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)
EXPECTED = 19
# В черновике вопросы идут как № 1–6, 8–16, затем 18–21: шестой пункт — реквизиты.
QUESTION2_INDEX = 1
QUESTION6_INDEX = 5
CALENDAR_SLUG = "nastolnye-kalendari-2020-2021"
BLOCK_NEEDLE = "wp:yoast/faq-block"
LDJSON_RE = re.compile(
    r"<script[^>]*type=[\"']application/ld\+json[\"'][^>]*>(.*?)</script>",
    re.IGNORECASE | re.DOTALL,
)
OFFICE1_RE = re.compile(r"(?:офис|оф\.)\s*1(?!\d)", re.IGNORECASE)
POMESH8_RE = re.compile(r"помещ\w*\.?\s*8(?!\d)", re.IGNORECASE)
MAKET_RE = re.compile(r"требовани\w*\s+к\s+макет", re.IGNORECASE)
WHATSAPP_RE = re.compile(r"whatsapp|wa\.me|ватсап|вотсап", re.IGNORECASE)
INSTAGRAM_RE = re.compile(r"instagram", re.IGNORECASE)
LOREM_RE = re.compile(r"lorem", re.IGNORECASE)
CURABITUR_RE = re.compile(r"curabitur", re.IGNORECASE)
# Пробел или «50 000 / 750»: сплошной номер счёта (…50000…) не порог.
THRESHOLD_50_RE = re.compile(r"(?<!\d)50(?:[\s\u00a0]+000(?!\d)|[\s\u00a0]*000\s*/\s*750)")
THRESHOLD_25_RE = re.compile(r"(?<!\d)25(?:[\s\u00a0]+000(?!\d)|[\s\u00a0]*000\s*/\s*300)")
PREPAY_RE = re.compile(r"(?:100\s*%\s*предоплат|предоплат\w*\s+100\s*%)", re.IGNORECASE)
H1_RE = re.compile(r"<h1\b", re.IGNORECASE)
ROBOTS_META_RE = re.compile(r"<meta\b[^>]*>", re.IGNORECASE)
SCRIPT_RE = re.compile(r"<script\b[^>]*>.*?</script>", re.IGNORECASE | re.DOTALL)
DIV_TOKEN_RE = re.compile(r"<div\b[^>]*>|</div\s*>", re.IGNORECASE)
CLASS_RE = re.compile(r"class\s*=\s*[\"']([^\"']*)[\"']", re.IGNORECASE)
FAQ_BLOCK_CLASSES = frozenset({"schema-faq", "wp-block-yoast-faq-block"})
FAQ_SECTION_CLASS = "schema-faq-section"
YEARS_REQUIRED = (
    (re.compile(r"(?<!\d)18\s*лет", re.IGNORECASE), "нет «18 лет»"),
    (re.compile(r"(?<!\d)14\s*лет", re.IGNORECASE), "нет «14 лет»"),
    (re.compile(r"(?<!\d)2008(?!\d)"), "нет «2008»"),
)
YEARS_FORBIDDEN = (
    (re.compile(r"(?<!\d)11\s*лет", re.IGNORECASE), "есть «11 лет»"),
    (re.compile(r"(?<!\d)7\s*лет", re.IGNORECASE), "есть «7 лет»"),
    (re.compile(r"конец\s+2019", re.IGNORECASE), "есть «конец 2019»"),
    (re.compile(r"(?<!\d)3[\s\u00a0]?900(?!\d)"), "есть «3900»"),
    (re.compile(r"(?<!\d)22[\s\u00a0]?000(?!\d)"), "есть «22000»"),
    (re.compile(r"(?<!\d)3[\s\u00a0]?781(?!\d)"), "есть «3781»"),
    (re.compile(r"(?<!\d)99\s*%"), "есть «99%»"),
)
ABOUT_REQUIRED = (
    (re.compile(r"(?<!\d)9[\s\u00a0]?100(?!\d)"), "нет «9100»"),
    (re.compile(r"(?<!\d)36[\s\u00a0]?000(?!\d)"), "нет «36000» / «36 000»"),
    (re.compile(r"(?<!\d)6[\s\u00a0]?200(?!\d)"), "нет «6200»"),
)
COUNTER_VALUE_RE = re.compile(
    r"""data-counter-value\s*=\s*["']([^"']*)["']""",
    re.IGNORECASE,
)
PHONE_RE = re.compile(r"\+7\s*\(343\)\s*383[\s-]*02[\s-]*73")
OLD_PHONE_RE = re.compile(r"173[\s-]*63[\s-]*16")
OLD_EMAIL_RE = re.compile(r"info@insain\.ru", re.IGNORECASE)
ONLINE_RE = re.compile(r"действует\s+в\s+формате\s+онлайн", re.IGNORECASE)
EMAIL_RE = re.compile(r"ekb@insain\.ru", re.IGNORECASE)


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _stdout_utf8() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except (OSError, ValueError):
            return


def _join(reasons: list[str]) -> str | None:
    unique = list(dict.fromkeys(reason for reason in reasons if reason))
    return "; ".join(unique) if unique else None


def folded_html(html: str) -> str:
    """Текст страницы: сущности раскрыты, комментарии сохранены, теги сняты.

    Маркеры `<!--` / `-->` снимаются отдельно: иначе комментарий блока
    `wp:yoast/faq-block` съедается как один тег вместе с JSON.
    """
    text = unescape(html).replace("\xa0", " ").replace("\u202f", " ")
    text = text.replace("–", "-").replace("—", "-").replace("−", "-")
    text = text.replace("<!--", " ").replace("-->", " ")
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text)


def _block_payloads(text: str) -> list[str]:
    found: list[str] = []
    start = 0
    while True:
        index = text.find(BLOCK_NEEDLE, start)
        if index < 0:
            break
        end = text.find("-->", index)
        if end < 0:
            break
        body = text[index + len(BLOCK_NEEDLE) : end].strip()
        if body.endswith("/"):
            body = body[:-1].strip()
        if body.startswith("{"):
            found.append(body)
        start = end + 3
    return found


def _rich(value: object) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return "".join(_rich(item) for item in value)
    if isinstance(value, dict):
        for key in ("text", "html", "content"):
            if key in value:
                return _rich(value[key])
        return ""
    return str(value)


def _plain_piece(value: object) -> str:
    return folded_html(_rich(value))


def parse_faq_block(text: str) -> tuple[list[dict] | None, str | None]:
    """JSON атрибутов единственного блока `wp:yoast/faq-block`."""
    payloads = _block_payloads(text)
    if not payloads:
        return None, "нет блока wp:yoast/faq-block"
    if len(payloads) != 1:
        return None, f"блоков wp:yoast/faq-block {len(payloads)}, ожидался один"
    try:
        data = json.loads(payloads[0])
    except json.JSONDecodeError as exc:
        return None, f"JSON блока не разбирается: {exc}"
    if not isinstance(data, dict) or not isinstance(data.get("questions"), list):
        return None, "в блоке нет списка questions"
    questions = data["questions"]
    if any(not isinstance(item, dict) for item in questions):
        return None, "вопрос блока не объект"
    return questions, None


def _question_blob(item: dict) -> str:
    parts = (
        item.get("jsonQuestion"),
        item.get("question"),
        item.get("jsonAnswer"),
        item.get("answer"),
    )
    return " ".join(_plain_piece(part) for part in parts if _plain_piece(part))


def _question_sides(item: dict) -> tuple[str, str]:
    question = _plain_piece(item.get("jsonQuestion")) or _plain_piece(item.get("question"))
    answer = _plain_piece(item.get("jsonAnswer")) or _plain_piece(item.get("answer"))
    return question, answer


def forbidden_faq(text: str, *, curabitur: bool = False, maket: bool = True) -> list[str]:
    """Запреты, общие для черновика и боевой `/faq/`.

    `maket=False` — не искать вопрос 17 здесь. На боевой странице его
    проверяют отдельно: только блок FAQ и тексты JSON-LD `FAQPage`.
    """
    reasons: list[str] = []
    if LOREM_RE.search(text):
        reasons.append("есть Lorem")
    if curabitur and CURABITUR_RE.search(text):
        reasons.append("есть Curabitur")
    if maket and MAKET_RE.search(text):
        reasons.append("есть вопрос 17 (требования к макету)")
    if THRESHOLD_50_RE.search(text):
        reasons.append("есть порог 50 000 / 750")
    if THRESHOLD_25_RE.search(text):
        reasons.append("есть порог 25 000 / 300")
    if PREPAY_RE.search(text):
        reasons.append("есть порог 100% предоплата")
    if WHATSAPP_RE.search(text):
        reasons.append("есть WhatsApp")
    if INSTAGRAM_RE.search(text):
        reasons.append("есть Instagram")
    return reasons


def check_draft_text(text: str) -> str | None:
    """Причина отказа черновика или None, если блок годится."""
    questions, error = parse_faq_block(text)
    reasons: list[str] = []
    if error:
        reasons.append(error)
        questions = []
    assert questions is not None
    if not error and len(questions) != EXPECTED:
        reasons.append(f"вопросов {len(questions)}, ожидалось {EXPECTED}")
    for item in questions:
        question, answer = _question_sides(item)
        if not question or not answer:
            reasons.append("пустой вопрос или ответ")
            break
    if len(questions) > QUESTION2_INDEX and POMESH8_RE.search(_question_blob(questions[QUESTION2_INDEX])):
        reasons.append("в вопросе 2 есть помещ. 8")
    if len(questions) > QUESTION6_INDEX and OFFICE1_RE.search(_question_blob(questions[QUESTION6_INDEX])):
        reasons.append("в вопросе 6 есть «офис 1»")
    reasons.extend(forbidden_faq(folded_html(text)))
    raw = unescape(text)
    if WHATSAPP_RE.search(raw):
        reasons.append("есть WhatsApp")
    if INSTAGRAM_RE.search(raw):
        reasons.append("есть Instagram")
    return _join(reasons)


def counter_attribute_text(html: str) -> str:
    """Числа `data-counter-value`: до анимации видимый текст счётчика — «0»."""
    parts: list[str] = []
    for match in COUNTER_VALUE_RE.finditer(html):
        value = unescape(match.group(1)).replace("\xa0", " ").replace("\u202f", " ")
        value = re.sub(r"\s+", " ", value).strip()
        if value:
            parts.append(value)
    return " ".join(parts)


def check_counters(html: str, *, about: bool) -> str | None:
    """`/` и `/about/`: годы 2026 и запрет старых счётчиков. На `/about/` ещё 9100/36000/6200.

    На `/about/` к видимому тексту добавляются числа из `data-counter-value`.
    Если атрибута нет, остаётся только видимый текст.
    """
    text = folded_html(html)
    if about:
        extra = counter_attribute_text(html)
        if extra:
            text = f"{text} {extra}"
    reasons: list[str] = []
    for pattern, message in YEARS_REQUIRED:
        if pattern.search(text) is None:
            reasons.append(message)
    if about:
        for pattern, message in ABOUT_REQUIRED:
            if pattern.search(text) is None:
                reasons.append(message)
    for pattern, message in YEARS_FORBIDDEN:
        if pattern.search(text):
            reasons.append(message)
    return _join(reasons)


def check_home(html: str) -> str | None:
    reasons: list[str] = []
    counters = check_counters(html, about=False)
    if counters:
        reasons.append(counters)
    if CALENDAR_SLUG in html:
        reasons.append(f"есть ссылка {CALENDAR_SLUG}")
    return _join(reasons)


def check_about(html: str) -> str | None:
    return check_counters(html, about=True)


def check_contacts_all(html: str) -> str | None:
    text = folded_html(html)
    reasons: list[str] = []
    if PHONE_RE.search(text) is None:
        reasons.append("нет +7 (343) 383-02-73")
    if EMAIL_RE.search(text) is None:
        reasons.append("нет ekb@insain.ru")
    if OLD_PHONE_RE.search(text):
        reasons.append("есть 173-63-16")
    if OLD_EMAIL_RE.search(text):
        reasons.append("есть info@insain.ru")
    if ONLINE_RE.search(text):
        reasons.append("есть «действует в формате онлайн»")
    return _join(reasons)


def check_removed_category(status: int) -> str | None:
    if status != 404:
        return f"HTTP {status}, ожидался 404"
    return None


def node_types(node: dict) -> list[str]:
    raw = node.get("@type", [])
    if isinstance(raw, str):
        return [raw]
    if isinstance(raw, list):
        return [str(item) for item in raw]
    return []


def flatten_ld(data: object) -> list[dict]:
    if isinstance(data, list):
        pieces: list[dict] = []
        for item in data:
            pieces.extend(flatten_ld(item))
        return pieces
    if isinstance(data, dict):
        if "@graph" in data:
            return flatten_ld(data["@graph"])
        return [data]
    return []


def parse_ld(html: str) -> tuple[list[dict], str | None]:
    pieces: list[dict] = []
    found = False
    for raw in LDJSON_RE.findall(html):
        found = True
        text = raw.strip()
        if text.startswith("<!--"):
            text = text.removeprefix("<!--").removesuffix("-->").strip()
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            return [], f"JSON-LD не разбирается: {exc}"
        pieces.extend(flatten_ld(data))
    if not found:
        return [], "нет JSON-LD"
    return pieces, None


def _answer_text(node: dict) -> str:
    answer = node.get("acceptedAnswer")
    if isinstance(answer, list):
        answer = answer[0] if answer else None
    if isinstance(answer, str):
        return answer
    if isinstance(answer, dict):
        return str(answer.get("text") or "")
    return ""


def _index_by_id(pieces: list[dict]) -> dict[str, dict]:
    """Узлы `@graph` по `@id`. Первое вхождение, без перезаписи."""
    index: dict[str, dict] = {}
    for node in pieces:
        node_id = node.get("@id")
        if isinstance(node_id, str) and node_id and node_id not in index:
            index[node_id] = node
    return index


def _resolve_entity(item: object, index: dict[str, dict]) -> dict | None:
    """Question как есть, либо ссылка `{"@id"}` / строка `@id` из графа Yoast."""
    if isinstance(item, str):
        return index.get(item)
    if not isinstance(item, dict):
        return None
    node_id = item.get("@id")
    if (
        isinstance(node_id, str)
        and node_id in index
        and "name" not in item
        and "acceptedAnswer" not in item
    ):
        return index[node_id]
    return item


def faq_questions(pieces: list[dict]) -> tuple[list[tuple[str, str]], str | None]:
    pages = [node for node in pieces if "FAQPage" in node_types(node)]
    if not pages:
        return [], "нет FAQPage"
    index = _index_by_id(pieces)
    found: list[tuple[str, str]] = []
    for page in pages:
        main = page.get("mainEntity", [])
        if isinstance(main, (dict, str)):
            main = [main]
        if not isinstance(main, list):
            return [], "mainEntity FAQPage не список"
        for item in main:
            node = _resolve_entity(item, index)
            if not isinstance(node, dict):
                continue
            types = node_types(node)
            if types and "Question" not in types:
                continue
            if not types and "name" not in node and "acceptedAnswer" not in node:
                continue
            found.append((str(node.get("name") or ""), _answer_text(node)))
    return found, None


def _tag_classes(tag: str) -> set[str]:
    match = CLASS_RE.search(tag)
    if not match:
        return set()
    return set(match.group(1).split())


def _balanced_div_end(html: str, after_open: int) -> int:
    depth = 1
    for match in DIV_TOKEN_RE.finditer(html, after_open):
        token = match.group(0)
        if token.lower().startswith("</"):
            depth -= 1
        elif token.rstrip().endswith("/>"):
            continue
        else:
            depth += 1
        if depth == 0:
            return match.end()
    return -1


def _faq_block_html(html: str) -> str:
    """Видимый блок FAQ Yoast. Подвал и прочий HTML страницы не входят.

    Сначала обёртка `schema-faq` / `wp-block-yoast-faq-block`. Если её нет —
    отдельные `schema-faq-section`. JSON-LD в `<script>` не мешает границам.
    """
    visible = SCRIPT_RE.sub(" ", html)
    wrappers: list[str] = []
    sections: list[str] = []
    for match in DIV_TOKEN_RE.finditer(visible):
        token = match.group(0)
        if token.lower().startswith("</") or token.rstrip().endswith("/>"):
            continue
        classes = _tag_classes(token)
        if classes & FAQ_BLOCK_CLASSES:
            bucket = wrappers
        elif FAQ_SECTION_CLASS in classes:
            bucket = sections
        else:
            continue
        end = _balanced_div_end(visible, match.end())
        if end < 0:
            continue
        bucket.append(visible[match.start() : end])
    return "\n".join(wrappers or sections)


def _maket_scope(html: str, questions: list[tuple[str, str]]) -> str:
    """Где искать вопрос 17: блок FAQ и тексты развёрнутой FAQPage."""
    parts = [_faq_block_html(html)]
    parts.extend(f"{name} {answer}" for name, answer in questions)
    return folded_html("\n".join(parts))


def h1_count(html: str) -> int:
    cleaned = re.sub(r"<!--.*?-->", " ", html, flags=re.DOTALL)
    return len(H1_RE.findall(cleaned))


def robots_noindex(html: str, header: str = "") -> bool:
    blob = header or ""
    for tag in ROBOTS_META_RE.findall(html):
        if re.search(r"\bname\s*=\s*[\"'](?:robots|googlebot)[\"']", tag, re.IGNORECASE):
            blob += " " + tag
    return re.search(r"noindex", blob, re.IGNORECASE) is not None


def check_faq_page(html: str, status: int = 200, robots_header: str = "") -> str | None:
    """Боевая `/faq/`: 200, без noindex, один h1, FAQPage из 19 ответов.

    `mainEntity` из ссылок `{"@id"}` считается по узлам `@graph`.
    Вопрос 17 ищется в блоке FAQ и в текстах этих вопросов, не по всему HTML.
    """
    reasons: list[str] = []
    if status != 200:
        reasons.append(f"HTTP {status}, ожидался 200")
    if robots_noindex(html, robots_header):
        reasons.append("robots содержит noindex")
    count = h1_count(html)
    if count != 1:
        reasons.append(f"h1: {count}, ожидался один")
    pieces, error = parse_ld(html)
    questions: list[tuple[str, str]] = []
    if error:
        reasons.append(error)
    else:
        questions, faq_error = faq_questions(pieces)
        if faq_error:
            reasons.append(faq_error)
        elif len(questions) != EXPECTED:
            reasons.append(f"Question {len(questions)}, ожидалось {EXPECTED}")
        elif any(not answer.strip() for _name, answer in questions):
            reasons.append("пустой acceptedAnswer.text")
    blob = folded_html(html)
    blob += " " + " ".join(f"{name} {answer}" for name, answer in questions)
    reasons.extend(forbidden_faq(blob, curabitur=True, maket=False))
    if MAKET_RE.search(_maket_scope(html, questions)):
        reasons.append("есть вопрос 17 (требования к макету)")
    raw = unescape(html)
    if WHATSAPP_RE.search(raw):
        reasons.append("есть WhatsApp")
    if INSTAGRAM_RE.search(raw):
        reasons.append("есть Instagram")
    return _join(reasons)


def fetch(url: str) -> tuple[int, str, str]:
    """Статус, заголовок X-Robots-Tag и тело. Редиректы не следуют."""
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    opener = urllib.request.build_opener(_NoRedirect)
    last: Exception | None = None
    for _ in range(3):
        try:
            with opener.open(request, timeout=30) as response:
                raw = response.read()
                charset = response.headers.get_content_charset() or "utf-8"
                robots = response.headers.get("X-Robots-Tag") or ""
                return response.status, robots, raw.decode(charset, errors="replace")
        except urllib.error.HTTPError as exc:
            raw = exc.read()
            headers = exc.headers
            if headers is None:
                return exc.code, "", raw.decode("utf-8", errors="replace")
            charset = headers.get_content_charset() or "utf-8"
            robots = headers.get("X-Robots-Tag") or ""
            return exc.code, robots, raw.decode(charset, errors="replace")
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last = exc
    assert last is not None
    raise last


def _report(label: str, reason: str | None) -> bool:
    if reason:
        print(f"{label}: {reason}")
        return False
    print(f"ok {label}")
    return True


def check_live() -> int:
    pages = (
        ("/", HOME, "home"),
        ("/about/", ABOUT, "about"),
        ("/contacts/all/", CONTACTS_ALL, "contacts"),
        ("/category/print/kalendari/nastolnye-kalendari-2020-2021/", CALENDAR, "calendar"),
        ("/faq/", FAQ_URL, "faq"),
    )
    failed = False
    for label, url, kind in pages:
        try:
            status, robots, html = fetch(url)
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            print(f"{label}: не скачалась: {exc}")
            failed = True
            continue
        if kind == "calendar":
            reason = check_removed_category(status)
        elif status != 200:
            reason = f"HTTP {status}, ожидался 200"
        elif kind == "home":
            reason = check_home(html)
        elif kind == "about":
            reason = check_about(html)
        elif kind == "contacts":
            reason = check_contacts_all(html)
        else:
            reason = check_faq_page(html, status, robots)
        if not _report(label, reason):
            failed = True
    return 1 if failed else 0


def main(argv: list[str] | None = None) -> int:
    _stdout_utf8()
    parser = argparse.ArgumentParser(description="Сверка FAQ и фактов insain.ru с docs/site/facts.md")
    parser.add_argument("--check-draft", metavar="PATH", help="локальный черновик блока FAQ")
    args = parser.parse_args(argv)
    if args.check_draft:
        path = Path(args.check_draft)
        try:
            text = path.read_text(encoding="utf-8")
        except OSError as exc:
            print(f"draft: не прочитан: {exc}")
            return 1
        reason = check_draft_text(text)
        if reason:
            print(f"draft: {reason}")
            return 1
        print(f"ok draft ({EXPECTED} questions)")
        return 0
    return check_live()


if __name__ == "__main__":
    sys.exit(main())
