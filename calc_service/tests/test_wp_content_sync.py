"""Тесты scripts/wp_content_sync.py: шорткоды [vc_…]/[porto_…], replace, batch, dry-run/apply/restore."""

from __future__ import annotations

import base64
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = ROOT / "scripts"
PHP_APPLY = SCRIPTS_DIR / "wp_content_apply.php"

_spec = importlib.util.spec_from_file_location("wp_content_sync", SCRIPTS_DIR / "wp_content_sync.py")
assert _spec and _spec.loader
sync = importlib.util.module_from_spec(_spec)
sys.modules["wp_content_sync"] = sync
_spec.loader.exec_module(sync)


SAMPLE_VC = (
    '[vc_row wrap_container="yes"][vc_column width="1/1"]'
    '[vc_custom_heading text="18 лет делаем полиграфию" font_container="tag:h2"]'
    '[vc_column_text]<p>Опыт компании — более 10 лет.</p>[/vc_column_text]'
    '[/vc_column][/vc_row]'
)

SAMPLE_PORTO = (
    '[porto_block name="5502"][vc_row][vc_column]'
    '[porto_stat_counter counter_title="Клиентов" counter_value="9100"]'
    '[/vc_column][/vc_row][/porto_block]'
)


def test_replace_preserves_vc_and_porto_shortcodes():
    updated = sync.apply_replacements(
        SAMPLE_VC,
        [("18 лет делаем полиграфию", "19 лет делаем полиграфию"), ("более 10 лет", "более 12 лет")],
    )
    assert "19 лет делаем полиграфию" in updated
    assert "более 12 лет" in updated

    updated_porto = sync.apply_replacements(SAMPLE_PORTO, [('counter_value="9100"', 'counter_value="9400"')])
    assert 'counter_value="9400"' in updated_porto


def test_replace_rejects_zero_and_multiple_matches():
    with pytest.raises(ValueError, match="найдено 0 вхождений"):
        sync.apply_replacements(SAMPLE_VC, [("несуществующий текст", "новый")])

    dup = "<p>Тест</p><p>Тест</p>"
    with pytest.raises(ValueError, match="найдено 2 вхождений"):
        sync.apply_replacements(dup, [("Тест", "Ок")])


def test_replace_forbids_breaking_shortcodes():
    # Удаление закрывающего тега
    with pytest.raises(ValueError, match="баланс шорткодов"):
        sync.apply_replacements(SAMPLE_VC, [("</p>[/vc_column_text]", "</p>")])

    # Добавление лишнего шорткода
    with pytest.raises(ValueError, match="баланс шорткодов"):
        sync.apply_replacements(SAMPLE_VC, [("более 10 лет", "более 10 лет[vc_empty_space]")])

    # Вставка сырого ']' внутрь кавычек атрибута шорткода
    with pytest.raises(ValueError, match="кавычка внутри шорткода"):
        sync.apply_replacements(SAMPLE_VC, [("18 лет", "18 ] лет")])

    # Удаление закрывающей скобки у [vc_custom_heading ...]
    with pytest.raises(ValueError, match="незакрытый шорткод"):
        sync.apply_replacements(SAMPLE_VC, [('tag:h2"]', 'tag:h2"')])

    # Сломан [porto_...]
    with pytest.raises(ValueError, match="баланс шорткодов"):
        sync.apply_replacements(SAMPLE_PORTO, [("[/porto_block]", "")])


def test_check_shortcode_balance_direct():
    ok, msg = sync.check_shortcode_balance(SAMPLE_VC, SAMPLE_VC.replace("18 лет", "19 лет"))
    assert ok and msg == "ok"

    ok2, msg2 = sync.check_shortcode_balance(SAMPLE_VC, SAMPLE_VC.replace("[/vc_row]", ""))
    assert not ok2
    assert "баланс" in msg2


def test_supplier_sku_detection():
    assert sync.is_supplier_sku("prg70258")
    assert sync.is_supplier_sku("PRG123")
    assert sync.is_supplier_sku("dbprg4594/18")
    assert not sync.is_supplier_sku("INS5159")
    assert not sync.is_supplier_sku("")
    assert not sync.is_supplier_sku(None)


def test_validate_and_build_batch_manifest(tmp_path):
    html_file = tmp_path / "page.html"
    html_file.write_text("<p>Привет</p>", encoding="utf-8")
    term_file = tmp_path / "term.html"
    term_file.write_text("<h2>Рубрика</h2><p>Описание</p>", encoding="utf-8")

    manifest = {
        "schema_version": 1,
        "tag": "wave1 test",
        "operations": [
            {
                "op": "push",
                "post_id": 101,
                "file": "page.html",
                "title": "Заголовок",
                "metadesc": "Описание",
                "focuskw": "ключ",
            },
            {
                "op": "replace",
                "post_id": 5502,
                "pairs": [["18 лет", "19 лет"], "старое::новое"],
            },
            {
                "op": "term",
                "taxonomy": "product_cat",
                "term_id": 77,
                "file": "term.html",
            },
        ],
    }

    pkg_dry = sync.build_batch_package(manifest, base_dir=tmp_path, apply=False)
    assert pkg_dry["apply"] is False
    assert pkg_dry["tag"] == "wave1-test"
    assert len(pkg_dry["operations"]) == 3
    assert pkg_dry["operations"][0]["content"] == "<p>Привет</p>"
    assert pkg_dry["operations"][0]["meta"] == {
        "_yoast_wpseo_title": "Заголовок",
        "_yoast_wpseo_metadesc": "Описание",
        "_yoast_wpseo_focuskw": "ключ",
    }
    assert pkg_dry["operations"][1]["pairs"] == [["18 лет", "19 лет"], ["старое", "новое"]]
    assert pkg_dry["operations"][2]["description"] == "<h2>Рубрика</h2><p>Описание</p>"

    pkg_apply = sync.build_batch_package(manifest, base_dir=tmp_path, apply=True, allow_supplier=True)
    assert pkg_apply["apply"] is True
    assert pkg_apply["allow_supplier"] is True


def test_validate_manifest_errors(tmp_path):
    with pytest.raises(ValueError, match="operations"):
        sync.validate_manifest({"operations": []})

    with pytest.raises(ValueError, match="неподдерживаемый тип"):
        sync.validate_manifest({"operations": [{"op": "delete", "post_id": 1}]})

    with pytest.raises(ValueError, match="ничего не меняет"):
        sync.validate_manifest({"operations": [{"op": "push", "post_id": 1}]})

    with pytest.raises(ValueError, match="pairs"):
        sync.validate_manifest({"operations": [{"op": "replace", "post_id": 1, "pairs": []}]})

    with pytest.raises(FileNotFoundError):
        sync.validate_manifest(
            {"operations": [{"op": "term", "term_id": 5, "file": "missing.html"}]},
            base_dir=tmp_path,
        )


def test_build_packages_and_single_ssh_invocation():
    push_dry = sync.build_push_package(post_id=2586923, content="<p>FAQ</p>")
    assert push_dry["apply"] is False
    assert not sync.package_has_yoast(push_dry)

    cmd_dry, stdin_dry = sync.build_ssh_invocation(push_dry, "<?php echo 1;")
    assert cmd_dry[0:2] == ["ssh", "insain-prod"]
    assert "wp eval-file" in cmd_dry[2]
    assert "wp yoast index" not in cmd_dry[2]
    assert "wp cache flush" not in cmd_dry[2]

    # Декодируем stdin: строка 1 = php, строка 2 = json-манифест
    line1, line2 = stdin_dry.decode("ascii").strip().splitlines()
    assert base64.b64decode(line1).decode("utf-8") == "<?php echo 1;"
    decoded_pkg = json.loads(base64.b64decode(line2).decode("utf-8"))
    assert decoded_pkg["operations"][0]["post_id"] == 2586923

    # С Yoast-метой + --apply -> wp yoast index + wp cache flush в одном SSH
    push_yoast = sync.build_push_package(post_id=10, title="New Title", apply=True)
    assert sync.package_has_yoast(push_yoast)
    cmd_yoast, _ = sync.build_ssh_invocation(push_yoast, "<?php")
    assert "wp yoast index" in cmd_yoast[2]
    assert "wp cache flush" in cmd_yoast[2]

    # Без Yoast-меты + --apply -> только wp cache flush, без wp yoast index
    push_no_yoast = sync.build_push_package(post_id=10, content="<p>x</p>", apply=True)
    cmd_no_yoast, _ = sync.build_ssh_invocation(push_no_yoast, "<?php")
    assert "wp yoast index" not in cmd_no_yoast[2]
    assert "wp cache flush" in cmd_no_yoast[2]

    # Restore: по умолчанию dry-run, с --apply запускает yoast index только при yoast_changed=1
    res_dry = sync.build_restore_package(backup_path="/tmp/wp-content-x.json", apply=False)
    assert res_dry["action"] == "restore" and res_dry["apply"] is False
    cmd_res_dry, _ = sync.build_ssh_invocation(res_dry, "<?php")
    assert "wp cache flush" not in cmd_res_dry[2]

    res_apply = sync.build_restore_package(backup_path="/tmp/wp-content-x.json", apply=True)
    cmd_res_apply, _ = sync.build_ssh_invocation(res_apply, "<?php")
    assert "yoast_changed=1" in cmd_res_apply[2]
    assert "wp yoast index" in cmd_res_apply[2]
    assert "wp cache flush" in cmd_res_apply[2]


def test_cli_main_dispatches_single_ssh_call(tmp_path, monkeypatch):
    calls: list[tuple[list[str], bytes]] = []

    def _fake_run(cmd, input=None, capture_output=False):
        calls.append((cmd, input))

        class _Proc:
            returncode = 0
            stdout = b"dry-run: ok\n"
            stderr = b""

        return _Proc()

    monkeypatch.setattr(sync.subprocess, "run", _fake_run)

    html = tmp_path / "faq.html"
    html.write_text("<p>FAQ</p>", encoding="utf-8")

    assert sync.main(["push", "--post-id", "2586923", "--file", str(html)]) == 0
    assert len(calls) == 1
    assert "wp cache flush" not in calls[0][0][2]

    assert sync.main(["replace", "--post-id", "5502", "--pair", "18 лет::18 лет", "--apply"]) == 0
    assert len(calls) == 2
    assert "wp cache flush" in calls[1][0][2]
    assert "wp yoast index" not in calls[1][0][2]

    assert sync.main(["restore", "--backup", "/tmp/b.json", "--apply"]) == 0
    assert len(calls) == 3
    assert "wp cache flush" in calls[2][0][2]


def test_php_apply_syntax_if_local_php_exists():
    assert PHP_APPLY.is_file()
    php_bin = shutil.which("php")
    if not php_bin:
        pytest.skip("локальный php не установлен (синтаксис проверяется на VDS)")
    res = subprocess.run([php_bin, "-l", str(PHP_APPLY)], capture_output=True, text=True)
    assert res.returncode == 0, res.stderr + res.stdout


def test_price_meta_fields_validation_and_packaging(tmp_path):
    html_file = tmp_path / "product.html"
    html_file.write_text("<h2>Характеристики</h2><table><tr><td>Цена</td><td>от 448 ₽</td></tr></table>", encoding="utf-8")

    manifest = {
        "schema_version": 1,
        "tag": "ins-pilot",
        "operations": [
            {
                "op": "push",
                "post_id": 2586792,
                "sku": "INS7277",
                "url": "https://insain.ru/catalog/kalkulyator-pazlov/",
                "file": "product.html",
                "price_from": 448,
            },
            {
                "op": "push",
                "post_id": 3141,
                "file": "product.html",
                "price_from": "80.00",
                "price_to": "355",
                "offer_count": 4,
            },
        ],
    }
    pkg = sync.build_batch_package(manifest, base_dir=tmp_path, apply=True)
    assert pkg["operations"][0]["meta"] == {"_insain_price_from": "448"}
    assert pkg["operations"][1]["meta"] == {
        "_insain_price_from": "80",
        "_insain_price_to": "355",
        "_insain_offer_count": "4",
    }
    assert not sync.package_has_yoast(pkg)
    cmd, _ = sync.build_ssh_invocation(pkg, "<?php")
    assert "wp yoast index" not in cmd[2]
    assert "wp cache flush" in cmd[2]

    for bad_price in ("TBD", "", "0", "-5", "abc", True):
        with pytest.raises(ValueError, match="price_from"):
            sync.validate_manifest(
                {"operations": [{"op": "push", "post_id": 4887, "price_from": bad_price}]}
            )

    with pytest.raises(ValueError, match="без price_from"):
        sync.validate_manifest(
            {"operations": [{"op": "push", "post_id": 4887, "price_to": 200}]}
        )

    with pytest.raises(ValueError, match="больше price_from"):
        sync.validate_manifest(
            {"operations": [{"op": "push", "post_id": 4887, "price_from": 200, "price_to": 100}]}
        )

    push_pkg = sync.build_push_package(post_id=5610, price_from=35)
    assert push_pkg["operations"][0]["meta"] == {"_insain_price_from": "35"}
