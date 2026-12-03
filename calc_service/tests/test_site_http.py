"""Тесты scripts/site_http.py и фильтрации --only в чекерах сайта."""

from __future__ import annotations

import gzip
import importlib.util
import io
import json
import sys
import time
import urllib.error
import zlib
from email.message import Message
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))


def _load(name: str):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, SCRIPTS_DIR / f"{name}.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


site_http = _load("site_http")
check_faq = _load("check_faq_and_facts")
check_org = _load("check_org_schema")
check_rekv = _load("check_rekvizity")


class _FakeResponse:
    def __init__(
        self,
        body: bytes,
        *,
        status: int = 200,
        headers: dict[str, str] | None = None,
    ):
        self._body = body
        self.status = status
        msg = Message()
        for k, v in (headers or {}).items():
            msg[k] = v
        self.headers = msg

    def read(self) -> bytes:
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


def test_fetch_decompresses_gzip_and_sends_accept_encoding(monkeypatch):
    seen_headers: list[dict[str, str]] = []
    payload = "Привет, Инсайн!".encode("utf-8")
    compressed = gzip.compress(payload)

    class _FakeOpener:
        def open(self, req, timeout=30):
            seen_headers.append(dict(req.header_items()))
            assert timeout == 15.0
            return _FakeResponse(
                compressed,
                status=200,
                headers={"Content-Encoding": "gzip", "Content-Type": "text/html; charset=utf-8"},
            )

    monkeypatch.setattr(site_http.urllib.request, "build_opener", lambda *a: _FakeOpener())

    resp = site_http.fetch("https://insain.ru/faq/", timeout=15.0)
    assert resp.status == 200
    assert resp.text == "Привет, Инсайн!"
    assert any(
        k.lower() == "accept-encoding" and "gzip" in v.lower()
        for hdrs in seen_headers
        for k, v in hdrs.items()
    )


def test_fetch_decompresses_deflate_raw_and_zlib(monkeypatch):
    text = "Ответ deflate"
    raw = text.encode("utf-8")
    for body in (zlib.compress(raw), zlib.compress(raw)[2:-4]):
        class _FakeOpener:
            def open(self, req, timeout=30):
                return _FakeResponse(body, headers={"Content-Encoding": "deflate"})

        monkeypatch.setattr(site_http.urllib.request, "build_opener", lambda *a: _FakeOpener())
        resp = site_http.fetch("https://insain.ru/")
        assert resp.text == text


def test_fetch_retries_on_urlerror_and_raises_after_exhaustion(monkeypatch):
    calls = {"n": 0}

    class _FlakyOpener:
        def open(self, req, timeout=30):
            calls["n"] += 1
            if calls["n"] < 3:
                raise urllib.error.URLError("temporary glitch")
            return _FakeResponse(b"ok", status=200)

    monkeypatch.setattr(site_http.urllib.request, "build_opener", lambda *a: _FlakyOpener())
    resp = site_http.fetch("https://insain.ru/", retries=3)
    assert resp.text == "ok"
    assert calls["n"] == 3

    class _DeadOpener:
        def open(self, req, timeout=30):
            raise TimeoutError("timed out")

    monkeypatch.setattr(site_http.urllib.request, "build_opener", lambda *a: _DeadOpener())
    with pytest.raises(TimeoutError):
        site_http.fetch("https://insain.ru/", retries=2)


def test_fetch_handles_http_errors_and_retries_5xx(monkeypatch):
    hdrs = Message()
    hdrs["X-Robots-Tag"] = "noindex"

    class _NotFoundOpener:
        def __init__(self):
            self.calls = 0

        def open(self, req, timeout=30):
            self.calls += 1
            raise urllib.error.HTTPError(req.full_url, 404, "Not Found", hdrs, io.BytesIO(b"missing"))

    not_found = _NotFoundOpener()
    monkeypatch.setattr(site_http.urllib.request, "build_opener", lambda *a: not_found)
    resp = site_http.fetch("https://insain.ru/missing/", retries=3, raise_for_status=False)
    assert resp.status == 404
    assert resp.text == "missing"
    assert resp.header("x-robots-tag") == "noindex"
    assert not_found.calls == 1  # 404 не ретраится

    with pytest.raises(urllib.error.HTTPError):
        site_http.fetch("https://insain.ru/missing/", retries=3, raise_for_status=True)

    attempts = {"n": 0}

    class _Server503Opener:
        def open(self, req, timeout=30):
            attempts["n"] += 1
            if attempts["n"] < 2:
                raise urllib.error.HTTPError(req.full_url, 503, "Busy", hdrs, io.BytesIO(b"busy"))
            return _FakeResponse(b"recovered", status=200)

    monkeypatch.setattr(site_http.urllib.request, "build_opener", lambda *a: _Server503Opener())
    resp503 = site_http.fetch("https://insain.ru/", retries=3, raise_for_status=True)
    assert resp503.text == "recovered"
    assert attempts["n"] == 2


def test_fetch_uses_noredirect_handler_by_default(monkeypatch):
    seen_handlers: list[tuple] = []

    class _FakeOpener:
        def open(self, req, timeout=30):
            return _FakeResponse(b"ok")

    def _build_opener(*handlers):
        seen_handlers.append(handlers)
        return _FakeOpener()

    monkeypatch.setattr(site_http.urllib.request, "build_opener", _build_opener)
    site_http.fetch("https://insain.ru/")
    assert site_http._NoRedirect in seen_handlers[0]


def test_fetch_many_preserves_order_and_collects_errors(monkeypatch):
    delays = {
        "https://insain.ru/1": 0.06,
        "https://insain.ru/2": 0.01,
        "https://insain.ru/3": 0.04,
        "https://insain.ru/4": 0.00,
    }

    def _fake_fetch(url, **kwargs):
        if url.endswith("/3"):
            raise urllib.error.URLError("boom")
        time.sleep(delays[url])
        return site_http.HttpResponse(status=200, headers={}, text=f"body:{url}")

    monkeypatch.setattr(site_http, "fetch", _fake_fetch)
    targets = [
        "https://insain.ru/1",
        site_http.FetchTarget("https://insain.ru/2", headers={"Cookie": "a=b"}),
        "https://insain.ru/3",
        "https://insain.ru/4",
    ]
    results = site_http.fetch_many(targets, max_workers=4)
    assert [r.url for r in results] == [
        "https://insain.ru/1",
        "https://insain.ru/2",
        "https://insain.ru/3",
        "https://insain.ru/4",
    ]
    assert results[0].response and results[0].response.text == "body:https://insain.ru/1"
    assert results[1].response and results[1].response.text == "body:https://insain.ru/2"
    assert results[2].response is None and isinstance(results[2].error, urllib.error.URLError)
    assert results[3].response and results[3].response.text == "body:https://insain.ru/4"


def test_parse_and_match_only_filters():
    filters = site_http.parse_only_filters(["faq, about", "Пермь"])
    assert filters == ["faq", "about", "пермь"]
    assert site_http.matches_only(filters, "/faq/", "https://insain.ru/faq/")
    assert site_http.matches_only(filters, "Пермь", "https://insain.ru/contacts/perm/")
    assert not site_http.matches_only(filters, "/rekvizity/", "Тюмень")
    assert site_http.matches_only([], "anything")


def test_checkers_only_filtering(monkeypatch, capsys):
    requested: list[tuple[str, dict[str, str] | None]] = []

    def _fake_many(targets, **kwargs):
        out = []
        for t in targets:
            requested.append((t.url, t.headers))
            if t.url.endswith("/faq/"):
                graph = {
                    "@context": "https://schema.org",
                    "@graph": [
                        {
                            "@type": "FAQPage",
                            "mainEntity": [
                                {
                                    "@type": "Question",
                                    "name": f"Q{i}",
                                    "acceptedAnswer": {"@type": "Answer", "text": "ok"},
                                }
                                for i in range(19)
                            ],
                        }
                    ],
                }
                html = f"<html><body><h1>FAQ</h1><script type='application/ld+json'>{json.dumps(graph)}</script></body></html>"
            elif "/rekvizity/" in t.url:
                html = (
                    '<html><body><article><div class="page-content">'
                    "<table><tr><td>Наименование</td><td>ООО «ИНСАЙН»</td></tr>"
                    "<tr><td>Юридический адрес</td><td>ул. Транспортная</td></tr>"
                    "<tr><td>ИНН</td><td>7423023065</td></tr></table>"
                    "</div></article></body></html>"
                )
            else:
                html = (
                    "<html><body><script type='application/ld+json'>"
                    '{"@context":"https://schema.org","@graph":[{"@type":"Organization","name":"Инсайн",'
                    '"sameAs":["https://vk.com/insain_ru","https://t.me/insainbot"]}]}'
                    "</script></body></html>"
                )
            out.append(
                site_http.FetchResult(
                    url=t.url,
                    response=site_http.HttpResponse(status=200, headers={}, text=html),
                )
            )
        return out

    monkeypatch.setattr(site_http, "fetch_many", _fake_many)

    assert check_faq.main(["--only", "faq"]) == 0
    assert [u for u, _ in requested] == [check_faq.FAQ_URL]
    assert "ok /faq/" in capsys.readouterr().out

    requested.clear()
    assert check_org.main(["--only", "home"]) == 0
    assert [u for u, _ in requested] == [check_org.HOME]
    assert f"ok {check_org.HOME}" in capsys.readouterr().out

    requested.clear()
    assert check_rekv.main(["--only", "Пермь"]) == 0
    assert len(requested) == 1
    assert "Пермь" in (requested[0][1] or {}).get("Cookie", "") or "%D0%9F%D0%B5%D1%80%D0%BC%D1%8C" in (requested[0][1] or {}).get("Cookie", "")
    assert "ok Пермь" in capsys.readouterr().out

    assert check_faq.main(["--only", "no-such-page"]) == 1
    assert check_org.main(["--only", "no-such-city"]) == 1
    assert check_rekv.main(["--only", "no-such-city"]) == 1
