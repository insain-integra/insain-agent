"""Общий HTTP-клиент для чекеров https://insain.ru: gzip/deflate, ретраи и параллельный обход."""

from __future__ import annotations

import concurrent.futures
import gzip
import urllib.error
import urllib.request
import zlib
from dataclasses import dataclass
from typing import Sequence

DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)
DEFAULT_TIMEOUT = 30.0
DEFAULT_RETRIES = 3
DEFAULT_MAX_WORKERS = 4
RETRYABLE_HTTP_CODES = frozenset({500, 502, 503, 504})


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


@dataclass(frozen=True)
class HttpResponse:
    """Результат одного HTTP-запроса."""

    status: int
    headers: dict[str, str]
    text: str

    def header(self, name: str, default: str = "") -> str:
        target = name.casefold()
        for key, value in self.headers.items():
            if key.casefold() == target:
                return value
        return default


@dataclass(frozen=True)
class FetchTarget:
    """Цель для пакетной загрузки в fetch_many."""

    url: str
    headers: dict[str, str] | None = None


@dataclass(frozen=True)
class FetchResult:
    """Результат элемента из fetch_many с сохранением ошибки."""

    url: str
    response: HttpResponse | None = None
    error: Exception | None = None


def _headers_to_dict(headers: object) -> dict[str, str]:
    if headers is None:
        return {}
    if hasattr(headers, "items"):
        return {str(k): str(v) for k, v in headers.items()}
    return {}


def _get_header(headers: dict[str, str], name: str) -> str:
    target = name.casefold()
    for key, value in headers.items():
        if key.casefold() == target:
            return value
    return ""


def _decode_body(raw: bytes, content_encoding: str, charset: str | None) -> str:
    enc = content_encoding.casefold()
    data = raw
    if data:
        if "gzip" in enc:
            data = gzip.decompress(data)
        elif "deflate" in enc:
            try:
                data = zlib.decompress(data)
            except zlib.error:
                data = zlib.decompress(data, -zlib.MAX_WBITS)
    return data.decode(charset or "utf-8", errors="replace")


def _extract_charset(headers_obj: object, headers_dict: dict[str, str]) -> str | None:
    if headers_obj is not None and hasattr(headers_obj, "get_content_charset"):
        charset = headers_obj.get_content_charset()
        if charset:
            return str(charset)
    content_type = _get_header(headers_dict, "Content-Type")
    for part in content_type.split(";"):
        part = part.strip()
        if part.casefold().startswith("charset="):
            return part.split("=", 1)[1].strip().strip("\"'")
    return None


def fetch(
    url: str,
    *,
    headers: dict[str, str] | None = None,
    timeout: float = DEFAULT_TIMEOUT,
    retries: int = DEFAULT_RETRIES,
    follow_redirects: bool = False,
    raise_for_status: bool = False,
) -> HttpResponse:
    """Скачать URL с gzip/deflate, ретраями и без следования редиректам по умолчанию."""
    req_headers = {
        "User-Agent": DEFAULT_USER_AGENT,
        "Accept-Encoding": "gzip, deflate",
    }
    if headers:
        req_headers.update(headers)
    request = urllib.request.Request(url, headers=req_headers)
    opener = (
        urllib.request.build_opener()
        if follow_redirects
        else urllib.request.build_opener(_NoRedirect)
    )

    attempts = max(1, int(retries))
    last: Exception | None = None
    for attempt in range(attempts):
        try:
            with opener.open(request, timeout=timeout) as response:
                raw = response.read()
                hdrs = _headers_to_dict(response.headers)
                charset = _extract_charset(response.headers, hdrs)
                text = _decode_body(raw, _get_header(hdrs, "Content-Encoding"), charset)
                return HttpResponse(status=int(response.status), headers=hdrs, text=text)
        except urllib.error.HTTPError as exc:
            if exc.code in RETRYABLE_HTTP_CODES and attempt < attempts - 1:
                last = exc
                continue
            if raise_for_status:
                raise
            raw = exc.read()
            hdrs = _headers_to_dict(exc.headers)
            charset = _extract_charset(exc.headers, hdrs)
            text = _decode_body(raw, _get_header(hdrs, "Content-Encoding"), charset)
            return HttpResponse(status=int(exc.code), headers=hdrs, text=text)
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last = exc
    assert last is not None
    raise last


def fetch_many(
    targets: Sequence[str | FetchTarget],
    *,
    max_workers: int = DEFAULT_MAX_WORKERS,
    timeout: float = DEFAULT_TIMEOUT,
    retries: int = DEFAULT_RETRIES,
    follow_redirects: bool = False,
    raise_for_status: bool = False,
) -> list[FetchResult]:
    """Параллельно скачать список URL/FetchTarget с сохранением исходного порядка."""
    normalized = [
        target if isinstance(target, FetchTarget) else FetchTarget(url=str(target))
        for target in targets
    ]
    if not normalized:
        return []

    workers = max(1, min(int(max_workers), len(normalized)))
    results: list[FetchResult | None] = [None] * len(normalized)

    def _run_one(target: FetchTarget) -> FetchResult:
        try:
            resp = fetch(
                target.url,
                headers=target.headers,
                timeout=timeout,
                retries=retries,
                follow_redirects=follow_redirects,
                raise_for_status=raise_for_status,
            )
            return FetchResult(url=target.url, response=resp)
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            return FetchResult(url=target.url, error=exc)

    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        future_map = {
            pool.submit(_run_one, target): idx for idx, target in enumerate(normalized)
        }
        for future in concurrent.futures.as_completed(future_map):
            idx = future_map[future]
            results[idx] = future.result()

    return [item for item in results if item is not None]


def parse_only_filters(raw_items: Sequence[str] | None) -> list[str]:
    """Разобрать значения --only (повторяемый или через запятую) в список подстрок."""
    if not raw_items:
        return []
    filters: list[str] = []
    for raw in raw_items:
        for part in str(raw).split(","):
            needle = part.strip().casefold()
            if needle and needle not in filters:
                filters.append(needle)
    return filters


def matches_only(filters: Sequence[str], *candidates: str) -> bool:
    """Проверить, подходит ли хотя бы один фильтр --only к кандидатам (метка/URL/город)."""
    if not filters:
        return True
    folded = [c.casefold() for c in candidates if c]
    return any(needle in cand for needle in filters for cand in folded)
