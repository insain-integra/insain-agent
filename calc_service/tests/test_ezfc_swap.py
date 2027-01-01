"""Тесты скрипта пакетного swap ezfc_form_id (scripts/ezfc_swap.py)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT_PATH = ROOT / "scripts" / "ezfc_swap.py"
PHP_PATH = ROOT / "scripts" / "ezfc_swap_apply.php"


def _load_module():
    spec = importlib.util.spec_from_file_location("ezfc_swap", SCRIPT_PATH)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_batch_1_manifest_valid_and_has_14_forms():
    mod = _load_module()
    manifest = mod.load_manifest("1", None)
    assert manifest["batch"] == "batch-1"
    assert len(manifest["pairs"]) == 14
    live_ids = {p["live_form"] for p in manifest["pairs"]}
    copy_ids = {p["copy_form"] for p in manifest["pairs"]}
    assert live_ids.isdisjoint(copy_ids)
    assert all(p["url"].startswith("/catalog/") for p in manifest["pairs"])
    assert all(p["draft_product"] > 0 for p in manifest["pairs"])


def test_batch_2_manifest_valid_and_has_10_forms():
    mod = _load_module()
    manifest = mod.load_manifest("2", None)
    assert manifest["batch"] == "batch-2"
    pairs = manifest["pairs"]
    assert len(pairs) == 10

    live_ids = {p["live_form"] for p in pairs}
    copy_ids = {p["copy_form"] for p in pairs}
    draft_ids = {p["draft_product"] for p in pairs}
    assert len(live_ids) == 10
    assert len(copy_ids) == 10
    assert len(draft_ids) == 10
    assert live_ids.isdisjoint(copy_ids)

    batch1 = mod.load_manifest("1", None)
    b1_forms = {p["live_form"] for p in batch1["pairs"]} | {p["copy_form"] for p in batch1["pairs"]}
    b1_drafts = {p["draft_product"] for p in batch1["pairs"]}
    assert live_ids.isdisjoint(b1_forms)
    assert copy_ids.isdisjoint(b1_forms)
    assert draft_ids.isdisjoint(b1_drafts)

    assert all(p["url"].startswith("/catalog/") for p in pairs)
    assert all(p["draft_product"] > 0 for p in pairs)


def _manifest_urls(mod, pairs):
    urls: list[str] = []
    for pair in pairs:
        urls.extend(mod.pair_smoke_urls(pair))
    return urls


def test_batch_3_manifest_valid_and_has_7_forms_10_urls():
    mod = _load_module()
    manifest = mod.load_manifest("3", None)
    assert manifest["batch"] == "batch-3"
    pairs = manifest["pairs"]
    assert len(pairs) == 7

    live_ids = {p["live_form"] for p in pairs}
    copy_ids = {p["copy_form"] for p in pairs}
    draft_ids = {p["draft_product"] for p in pairs}
    assert len(live_ids) == 7
    assert len(copy_ids) == 7
    assert len(draft_ids) == 7
    assert live_ids.isdisjoint(copy_ids)

    urls = _manifest_urls(mod, pairs)
    assert len(urls) == 10
    assert len(set(urls)) == 10
    assert all(u.startswith("/catalog/") for u in urls)
    assert all(p["draft_product"] > 0 for p in pairs)

    expected = {
        12: (101, 2586896, "button_pins"),
        34: (113, 2586909, "metal_pins"),
        64: (114, 2586910, "badge"),
        31: (123, 2586920, "badge"),
        60: (124, 2586929, "badge"),
        61: (125, 2586930, "badge"),
        84: (126, 2586931, "badge"),
    }
    by_live = {p["live_form"]: p for p in pairs}
    assert set(by_live) == set(expected)
    for live, (copy, draft, slug) in expected.items():
        pair = by_live[live]
        assert pair["copy_form"] == copy
        assert pair["draft_product"] == draft
        assert pair["slug"] == slug

    assert "/catalog/bejdzhi-s-lazernoj-gravirovkoj/" in by_live[64]["extra_urls"]
    assert by_live[61]["extra_urls"] == [
        "/catalog/znachki-plastikovye-s-uf-pechatyu/",
        "/catalog/znachki-derevyannye/",
    ]

    for batch_id in ("1", "2"):
        other = mod.load_manifest(batch_id, None)
        other_forms = {p["live_form"] for p in other["pairs"]} | {
            p["copy_form"] for p in other["pairs"]
        }
        other_drafts = {p["draft_product"] for p in other["pairs"]}
        other_urls = set(_manifest_urls(mod, other["pairs"]))
        assert live_ids.isdisjoint(other_forms)
        assert copy_ids.isdisjoint(other_forms)
        assert draft_ids.isdisjoint(other_drafts)
        assert set(urls).isdisjoint(other_urls)


def test_extra_urls_optional_and_batches_1_2_unchanged():
    mod = _load_module()
    for batch_id, count in (("1", 14), ("2", 10)):
        manifest = mod.load_manifest(batch_id, None)
        assert len(manifest["pairs"]) == count
        assert all("extra_urls" not in p for p in manifest["pairs"])
        assert len(_manifest_urls(mod, manifest["pairs"])) == count

    cleaned = mod.validate_manifest(
        {
            "batch": "custom",
            "pairs": [
                {
                    "slug": "badge",
                    "live_form": 64,
                    "copy_form": 114,
                    "draft_product": 1,
                    "url": "/catalog/bejdzhi-s-uf-pechatyu/",
                    "extra_urls": ["/catalog/bejdzhi-s-lazernoj-gravirovkoj/"],
                }
            ],
        }
    )
    assert cleaned["pairs"][0]["extra_urls"] == ["/catalog/bejdzhi-s-lazernoj-gravirovkoj/"]

    with pytest.raises(ValueError, match="extra_urls"):
        mod.validate_manifest(
            {
                "pairs": [
                    {
                        "slug": "badge",
                        "live_form": 64,
                        "copy_form": 114,
                        "extra_urls": "не список",
                    }
                ]
            }
        )


def test_validate_manifest_rejects_same_ids_and_duplicates():
    mod = _load_module()
    with pytest.raises(ValueError, match="совпадают"):
        mod.validate_manifest({"pairs": [{"slug": "plaque", "live_form": 69, "copy_form": 69}]})

    with pytest.raises(ValueError, match="дубль"):
        mod.validate_manifest(
            {
                "pairs": [
                    {"slug": "plaque", "live_form": 69, "copy_form": 86, "draft_product": 1},
                    {"slug": "mug", "live_form": 41, "copy_form": 86, "draft_product": 2},
                ]
            }
        )

    with pytest.raises(ValueError, match="дубль draft_product"):
        mod.validate_manifest(
            {
                "pairs": [
                    {"slug": "plaque", "live_form": 69, "copy_form": 86, "draft_product": 100},
                    {"slug": "mug", "live_form": 41, "copy_form": 88, "draft_product": 100},
                ]
            }
        )


def test_check_smoke_html_detects_form_and_calc_api():
    mod = _load_module()
    html_ok = (
        '<form id="ezfc-form-86" class="ezfc-form">'
        "<script>insaincalc.calcApi('plaque', {quantity: 1});</script></form>"
    )
    ok, issues = mod.check_smoke_html(html_ok, 86, "plaque")
    assert ok is True
    assert issues == []

    html_old = (
        '<form id="ezfc-form-69" class="ezfc-form">'
        "<script>insaincalc.calcPlaque(1);</script></form>"
    )
    ok2, issues2 = mod.check_smoke_html(html_old, 86, "plaque")
    assert ok2 is False
    assert any("ezfc-form-86" in msg for msg in issues2)
    assert any("calcApi('plaque'" in msg for msg in issues2)


def test_php_apply_uses_update_post_meta_and_supports_restore():
    php = PHP_PATH.read_text(encoding="utf-8")
    assert "update_post_meta(" in php
    assert "ezfc_swap_run_restore" in php
    assert "wp_cache_flush()" in php
    # Нет прямого SQL на запись в таблицы ezFC
    assert "wpdb->update" not in php
    assert "wpdb->insert" not in php
    assert "wpdb->delete" not in php


def test_php_check_requires_htm_material_table():
    php = PHP_PATH.read_text(encoding="utf-8")
    assert "htmMaterial" in php
    assert "data-material-table" in php
    assert "нет htmMaterial с data-material-table" in php


def test_copy_without_material_block_is_check_error():
    mod = _load_module()
    encoded_ok = {
        "name": "htmMaterial",
        "html": (
            "[access capability=&quot;read_material&quot;]\r\n"
            "&lt;div class=&quot;data-material-table&quot;&gt;&nbsp;&lt;/div&gt;"
        ),
    }
    ok, issues = mod.check_copy_material_block([{"parsed": encoded_ok}])
    assert ok is True
    assert issues == []

    missing_name, missing_issues = mod.check_copy_material_block(
        [{"parsed": {"name": "htmCost", "html": "<div class='data-material-table'></div>"}}]
    )
    assert missing_name is False
    assert any("htmMaterial" in msg and "data-material-table" in msg for msg in missing_issues)

    no_marker, no_marker_issues = mod.check_copy_material_block(
        [{"data": {"name": "htmMaterial", "html": "<div class='data-material'></div>"}}]
    )
    assert no_marker is False
    assert any("data-material-table" in msg for msg in no_marker_issues)

    empty_ok, empty_issues = mod.check_copy_material_block([])
    assert empty_ok is False
    assert empty_issues


def test_check_smoke_material_html_requires_table():
    mod = _load_module()
    ok, issues = mod.check_smoke_material_html(
        '<div class="data-material-table"><table></table></div>'
    )
    assert ok is True
    assert issues == []

    bad, bad_issues = mod.check_smoke_material_html("<form id='ezfc-form-86'></form>")
    assert bad is False
    assert any("data-material-table" in msg for msg in bad_issues)


def _smoke_manifest():
    return {
        "batch": "test",
        "pairs": [
            {
                "slug": "plaque",
                "live_form": 69,
                "copy_form": 86,
                "draft_product": 1,
                "url": "/catalog/kalkulyator-nagradnyh-plaketok/",
            }
        ],
    }


_GUEST_HTML = (
    '<form id="ezfc-form-86" class="ezfc-form">'
    "<script>insaincalc.calcApi('plaque', {quantity: 1});</script></form>"
)


_FAKE_SESSION = {
    "user_id": 17,
    "token": "session-token-value",
    "cookie_name": "wordpress_logged_in_testhash",
    "cookie": "cookie-value-secret",
}
_FAKE_COOKIE_HEADER = "wordpress_logged_in_testhash=cookie-value-secret"


def _patch_smoke_session(monkeypatch, mod, destroyed: list | None = None):
    monkeypatch.setattr(mod, "load_smoke_credentials", lambda: ("smoke-user", ""))
    monkeypatch.setattr(mod, "issue_smoke_session", lambda *a, **k: dict(_FAKE_SESSION))

    def fake_destroy(session, ssh_host=None):
        if destroyed is not None:
            destroyed.append(session.get("user_id"))

    monkeypatch.setattr(mod, "destroy_smoke_session", fake_destroy)


def _assert_no_smoke_secrets(text: str) -> None:
    assert "secret-pass" not in text
    assert "smoke-user" not in text
    assert "session-token-value" not in text
    assert "cookie-value-secret" not in text
    assert _FAKE_COOKIE_HEADER not in text


def test_smoke_fails_without_material_table(monkeypatch, capsys):
    mod = _load_module()
    destroyed: list = []
    _patch_smoke_session(monkeypatch, mod, destroyed)

    def fake_fetch(url, timeout, opener=None, cookie=None):
        return 200, _GUEST_HTML

    monkeypatch.setattr(mod, "_fetch_page", fake_fetch)
    rc = mod.run_smoke(_smoke_manifest(), site_base="https://example.test")
    out = capsys.readouterr().out
    assert rc == 1
    assert "FAIL" in out
    assert "data-material-table" in out
    assert destroyed == [17]
    _assert_no_smoke_secrets(out)


def test_smoke_ok_when_logged_in_html_has_material_table(monkeypatch, capsys):
    mod = _load_module()
    destroyed: list = []
    _patch_smoke_session(monkeypatch, mod, destroyed)
    auth_html = _GUEST_HTML + '<div class="data-material-table">&nbsp;</div>'
    seen_cookies: list[str | None] = []

    def fake_fetch(url, timeout, opener=None, cookie=None):
        seen_cookies.append(cookie)
        if not cookie:
            return 200, _GUEST_HTML
        return 200, auth_html

    monkeypatch.setattr(mod, "_fetch_page", fake_fetch)
    rc = mod.run_smoke(_smoke_manifest(), site_base="https://example.test")
    out = capsys.readouterr().out
    assert rc == 0
    assert "OK" in out
    assert _FAKE_COOKIE_HEADER in seen_cookies
    assert destroyed == [17]
    _assert_no_smoke_secrets(out)


def test_smoke_fails_without_read_material_credentials(monkeypatch, capsys):
    mod = _load_module()
    monkeypatch.setattr(mod, "load_smoke_credentials", lambda: None)
    rc = mod.run_smoke(_smoke_manifest(), site_base="https://example.test")
    out = capsys.readouterr().out
    assert rc == 1
    assert "read_material" in out
    assert "INSAIN_SMOKE_USER" in out


def test_smoke_checks_extra_urls(monkeypatch, capsys):
    mod = _load_module()
    destroyed: list = []
    _patch_smoke_session(monkeypatch, mod, destroyed)
    seen: list[str] = []
    guest_html = (
        '<form id="ezfc-form-114" class="ezfc-form">'
        "<script>insaincalc.calcApi('badge', {quantity: 1});</script></form>"
    )
    auth_html = guest_html + '<div class="data-material-table">&nbsp;</div>'

    def fake_fetch(url, timeout, opener=None, cookie=None):
        seen.append(url)
        if not cookie:
            return 200, guest_html
        return 200, auth_html

    monkeypatch.setattr(mod, "_fetch_page", fake_fetch)
    manifest = {
        "batch": "test-extra",
        "pairs": [
            {
                "slug": "badge",
                "live_form": 64,
                "copy_form": 114,
                "draft_product": 1,
                "url": "/catalog/bejdzhi-s-uf-pechatyu/",
                "extra_urls": ["/catalog/bejdzhi-s-lazernoj-gravirovkoj/"],
            }
        ],
    }
    rc = mod.run_smoke(manifest, site_base="https://example.test")
    out = capsys.readouterr().out
    assert rc == 0
    assert "2/2 OK" in out
    assert any(u.endswith("/catalog/bejdzhi-s-uf-pechatyu/") for u in seen)
    assert any(u.endswith("/catalog/bejdzhi-s-lazernoj-gravirovkoj/") for u in seen)
    assert destroyed == [17]


def test_load_smoke_credentials_requires_user_not_password(monkeypatch):
    mod = _load_module()
    monkeypatch.setattr(mod, "_load_local_env", lambda: None)
    monkeypatch.delenv("INSAIN_SMOKE_USER", raising=False)
    monkeypatch.setenv("INSAIN_SMOKE_PASSWORD", "secret-pass")
    assert mod.load_smoke_credentials() is None

    monkeypatch.setenv("INSAIN_SMOKE_USER", "smoke-user")
    monkeypatch.delenv("INSAIN_SMOKE_PASSWORD", raising=False)
    creds = mod.load_smoke_credentials()
    assert creds is not None
    assert creds[0] == "smoke-user"
    assert creds[1] == ""


def test_issue_smoke_session_sends_base64_payload_over_ssh(monkeypatch):
    import base64
    import json

    mod = _load_module()
    captured: dict = {}

    class FakeProc:
        returncode = 0
        stdout = json.dumps(
            {
                "ok": True,
                "user_id": 17,
                "cookie_name": "wordpress_logged_in_testhash",
                "cookie": "cookie-value-secret",
                "token": "session-token-value",
            }
        ).encode("utf-8")
        stderr = b""

    def fake_run(cmd, input=None, capture_output=False, check=False):
        captured["cmd"] = cmd
        captured["input"] = input
        return FakeProc()

    monkeypatch.setattr(mod.subprocess, "run", fake_run)
    tricky_login = "smoke-user';phpinfo();//"
    session = mod.issue_smoke_session(tricky_login, ssh_host="example-host")
    php = captured["input"].decode("utf-8")
    assert php.startswith("<?php\n")
    assert tricky_login not in php
    assert "phpinfo" not in php
    assert "smoke-user" not in php
    assert "get_user_by" in php
    assert "read_material" in php
    assert "WP_Session_Tokens::get_instance" in php
    assert "wp_generate_auth_cookie" in php
    assert "LOGGED_IN_COOKIE" in php
    assert captured["cmd"][:2] == ["ssh", "example-host"]
    assert "wp eval-file -" in captured["cmd"][2]
    assert "--path=/var/www/insain.ru" in captured["cmd"][2]
    marker = '$raw = "'
    start = php.index(marker) + len(marker)
    end = php.index('"', start)
    payload = json.loads(base64.b64decode(php[start:end]).decode("utf-8"))
    assert payload["login"] == tricky_login
    assert payload["ttl"] == 600
    assert session["user_id"] == 17
    assert session["cookie_name"] == "wordpress_logged_in_testhash"


def test_issue_smoke_session_rejects_missing_read_material(monkeypatch):
    mod = _load_module()

    def fake_eval(php, ssh_host):
        return {"ok": False, "error": "no_read_material"}

    monkeypatch.setattr(mod, "_ssh_wp_eval_php", fake_eval)
    with pytest.raises(RuntimeError, match="read_material"):
        mod.issue_smoke_session("smoke-user")


def test_smoke_fails_when_user_lacks_read_material(monkeypatch, capsys):
    mod = _load_module()
    monkeypatch.setattr(mod, "load_smoke_credentials", lambda: ("smoke-user", ""))

    def boom(*a, **k):
        raise RuntimeError("у пользователя smoke нет права read_material")

    destroyed: list = []
    monkeypatch.setattr(mod, "issue_smoke_session", boom)
    monkeypatch.setattr(
        mod, "destroy_smoke_session", lambda session, ssh_host=None: destroyed.append(1)
    )
    rc = mod.run_smoke(_smoke_manifest(), site_base="https://example.test")
    out = capsys.readouterr().out
    assert rc == 1
    assert "read_material" in out
    assert destroyed == []
    _assert_no_smoke_secrets(out)


def test_smoke_destroys_session_when_check_raises(monkeypatch, capsys):
    mod = _load_module()
    destroyed: list = []
    _patch_smoke_session(monkeypatch, mod, destroyed)

    def boom(*a, **k):
        raise RuntimeError("сбой проверки страницы")

    monkeypatch.setattr(mod, "_smoke_one", boom)
    rc = mod.run_smoke(_smoke_manifest(), site_base="https://example.test")
    out = capsys.readouterr().out
    assert rc == 1
    assert destroyed == [17]
    assert "сбой проверки страницы" in out
    _assert_no_smoke_secrets(out)


def test_destroy_smoke_session_sends_token_as_base64(monkeypatch):
    import base64
    import json

    mod = _load_module()
    captured: dict = {}

    class FakeProc:
        returncode = 0
        stdout = b'{"ok": true}'
        stderr = b""

    def fake_run(cmd, input=None, capture_output=False, check=False):
        captured["input"] = input
        captured["cmd"] = cmd
        return FakeProc()

    monkeypatch.setattr(mod.subprocess, "run", fake_run)
    mod.destroy_smoke_session(_FAKE_SESSION, ssh_host="example-host")
    php = captured["input"].decode("utf-8")
    assert php.startswith("<?php\n")
    assert "session-token-value" not in php
    assert "WP_Session_Tokens::get_instance" in php
    assert "destroy" in php
    marker = '$raw = "'
    start = php.index(marker) + len(marker)
    end = php.index('"', start)
    payload = json.loads(base64.b64decode(php[start:end]).decode("utf-8"))
    assert payload["user_id"] == 17
    assert payload["token"] == "session-token-value"


def test_fetch_page_sets_cookie_header(monkeypatch):
    mod = _load_module()
    seen: dict = {}

    class FakeResp:
        status = 200
        headers = {"Content-Encoding": ""}

        def read(self):
            return b"<html>ok</html>"

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

    def fake_urlopen(req, timeout=None):
        seen["cookie"] = req.get_header("Cookie")
        return FakeResp()

    monkeypatch.setattr(mod.urllib.request, "urlopen", fake_urlopen)
    status, html = mod._fetch_page(
        "https://example.test/catalog/",
        5.0,
        cookie=_FAKE_COOKIE_HEADER,
    )
    assert status == 200
    assert "ok" in html
    assert seen["cookie"] == _FAKE_COOKIE_HEADER


def test_php_session_templates_start_with_php_open_tag(monkeypatch):
    """wp eval-file - исполняет PHP только если скрипт начинается с <?php."""
    mod = _load_module()
    assert mod._PHP_SMOKE_SESSION_CREATE.startswith("<?php\n")
    assert mod._PHP_SMOKE_SESSION_DESTROY.startswith("<?php\n")

    captured: dict = {}

    class FakeProc:
        returncode = 0
        stdout = b'{"ok": true}'
        stderr = b""

    def fake_run(cmd, input=None, capture_output=False, check=False):
        captured.setdefault("inputs", []).append(input)
        return FakeProc()

    monkeypatch.setattr(mod.subprocess, "run", fake_run)
    create_php = mod._php_with_payload(mod._PHP_SMOKE_SESSION_CREATE, "e30=")
    destroy_php = mod._php_with_payload(mod._PHP_SMOKE_SESSION_DESTROY, "e30=")
    assert create_php.startswith("<?php\n")
    assert destroy_php.startswith("<?php\n")
    mod._ssh_wp_eval_php(create_php, ssh_host="example-host")
    mod._ssh_wp_eval_php(destroy_php, ssh_host="example-host")
    assert len(captured["inputs"]) == 2
    for raw in captured["inputs"]:
        assert raw.decode("utf-8").startswith("<?php\n")


def test_php_session_templates_use_core_wp_apis():
    mod = _load_module()
    create_php = mod._PHP_SMOKE_SESSION_CREATE
    destroy_php = mod._PHP_SMOKE_SESSION_DESTROY
    assert "get_user_by('login'" in create_php or 'get_user_by("login"' in create_php
    assert "user_can(" in create_php
    assert "read_material" in create_php
    assert "WP_Session_Tokens::get_instance" in create_php
    assert "->create(" in create_php
    assert "wp_generate_auth_cookie(" in create_php
    assert "'logged_in'" in create_php or '"logged_in"' in create_php
    assert "LOGGED_IN_COOKIE" in create_php
    assert "->destroy(" in destroy_php
    assert "wp-login.php" not in create_php
    script = SCRIPT_PATH.read_text(encoding="utf-8")
    assert "login_smoke_user" not in script
    assert "/wp-login.php" not in script
