"""Тесты выбора контуров проверки в scripts/dev.py (check --site / check --auto)."""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("dev_cli_check", ROOT / "scripts" / "dev.py")
assert _spec and _spec.loader
dev_cli = importlib.util.module_from_spec(_spec)
sys.modules["dev_cli_check"] = dev_cli
_spec.loader.exec_module(dev_cli)


def test_site_test_patterns_resolve_expected_files():
    targets = dev_cli._resolve_calc_test_files(dev_cli.SITE_TEST_PATTERNS, repo_root=ROOT)
    expected = {
        "calc_service/tests/test_todo_files.py",
        "calc_service/tests/test_dashboard.py",
        "calc_service/tests/test_site_http.py",
        "calc_service/tests/test_wp_content_sync.py",
        "calc_service/tests/test_dev_check.py",
        "calc_service/tests/test_check_faq_and_facts.py",
        "calc_service/tests/test_check_rekvizity.py",
        "calc_service/tests/test_mu_org_schema.py",
    }
    assert expected.issubset(set(targets))


def test_select_check_contours_empty_and_todo_only():
    plan_empty = dev_cli.select_check_contours([], repo_root=ROOT)
    assert plan_empty["contours"] == ["base"]
    assert plan_empty["full"] is False
    assert plan_empty["run_bot"] is False
    assert plan_empty["calc_targets"] == [
        "calc_service/tests/test_dashboard.py",
        "calc_service/tests/test_todo_files.py",
    ]

    plan_todo = dev_cli.select_check_contours(
        ["todo/some-task.md", "docs/dashboard.md"], repo_root=ROOT
    )
    assert plan_todo["contours"] == ["base"]
    assert plan_todo["full"] is False
    assert plan_todo["run_bot"] is False


def test_select_check_contours_site_changes():
    site_files = [
        "todo/ai-seo-faq.md",
        "site/pages/faq.html",
        "wp-mu-plugins/insain-org-schema.php",
        "scripts/check_faq_and_facts.py",
        "scripts/wp_content_sync.py",
        "scripts/wp_content_apply.php",
        "scripts/site_http.py",
        ".cursor/skills/site-woo-product/SKILL.md",
        "docs/site/facts.md",
        ".cursor/rules/insain-site-autonomous.mdc",
    ]
    plan = dev_cli.select_check_contours(site_files, repo_root=ROOT)
    assert plan["contours"] == ["base", "site"]
    assert plan["full"] is False
    assert plan["run_bot"] is False
    assert "calc_service/tests/test_site_http.py" in plan["calc_targets"]
    assert "calc_service/tests/test_wp_content_sync.py" in plan["calc_targets"]
    assert "calc_service/tests/test_check_faq_and_facts.py" in plan["calc_targets"]
    assert "calc_service/tests/test_mu_org_schema.py" in plan["calc_targets"]
    assert "calc_service/tests" not in plan["calc_targets"]


def test_select_check_contours_wp_plugin():
    plan = dev_cli.select_check_contours(["wp-plugin/forms/laser.js"], repo_root=ROOT)
    assert plan["contours"] == ["base", "wp-plugin"]
    assert plan["full"] is False
    assert plan["run_bot"] is False
    assert "calc_service/tests/test_wp_plugin_forms.py" in plan["calc_targets"]
    assert "calc_service/tests/test_ezfc_copy.py" in plan["calc_targets"]
    assert "calc_service/tests/test_ezfc_form_builder.py" in plan["calc_targets"]


def test_select_check_contours_calc_and_bot():
    plan_calc = dev_cli.select_check_contours(["calc_service/calculators/laser.py"], repo_root=ROOT)
    assert plan_calc["contours"] == ["base", "calc"]
    assert plan_calc["calc_targets"] == ["calc_service/tests"]
    assert plan_calc["run_bot"] is False
    assert plan_calc["full"] is False

    plan_bot = dev_cli.select_check_contours(["bot_service/wiki_parser.py"], repo_root=ROOT)
    assert plan_bot["contours"] == ["base", "bot"]
    assert plan_bot["run_bot"] is True
    assert plan_bot["full"] is False
    assert plan_bot["calc_targets"] == [
        "calc_service/tests/test_dashboard.py",
        "calc_service/tests/test_todo_files.py",
    ]


def test_select_check_contours_dev_py_or_unknown_triggers_full():
    for trigger in ("scripts/dev.py", "AGENTS.md", "Makefile", "unknown/file.txt"):
        plan = dev_cli.select_check_contours([trigger], repo_root=ROOT)
        assert plan["full"] is True
        assert "full" in plan["contours"]
        assert plan["calc_targets"] == ["calc_service/tests"]
        assert plan["run_bot"] is True


def test_collect_changed_files_merges_status_and_branch_diff(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()

    def git(*args: str) -> str:
        return subprocess.check_output(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", *args],
            cwd=repo,
            text=True,
            encoding="utf-8",
        ).strip()

    git("init", "-b", "main")
    (repo / "a.txt").write_text("1\n", encoding="utf-8")
    git("add", "a.txt")
    git("commit", "-m", "init")

    git("switch", "-c", "task/demo")
    (repo / "site").mkdir()
    (repo / "site" / "faq.html").write_text("<p>1</p>\n", encoding="utf-8")
    git("add", "site/faq.html")
    git("commit", "-m", "branch change")

    (repo / "wp-plugin").mkdir()
    (repo / "wp-plugin" / "bridge.js").write_text("// dirty\n", encoding="utf-8")

    changed = dev_cli._collect_changed_files(repo_root=repo)
    assert "site/faq.html" in changed
    assert "wp-plugin/bridge.js" in changed


def test_cmd_check_dispatches_site_and_auto(monkeypatch, capsys):
    invoked: list[list[str]] = []
    dashed = {"n": 0}

    monkeypatch.delenv("CI", raising=False)
    sys.path.insert(0, str(ROOT / "scripts"))
    import dashboard

    monkeypatch.setattr(dashboard, "write", lambda: dashed.__setitem__("n", dashed["n"] + 1))
    monkeypatch.setattr(dev_cli, "_run_pytest_targets", lambda targets: invoked.append(list(targets)))

    dev_cli.cmd_check(site=True)
    assert dashed["n"] == 1
    assert len(invoked) == 1
    assert "calc_service/tests/test_site_http.py" in invoked[0]
    assert "check --site" in capsys.readouterr().out

    invoked.clear()
    monkeypatch.setattr(dev_cli, "_collect_changed_files", lambda: ["site/pages/faq.html"])
    dev_cli.cmd_check(auto=True)
    assert dashed["n"] == 2
    assert len(invoked) == 1
    out = capsys.readouterr().out
    assert "check --auto" in out
    assert "site" in out

    with pytest.raises(SystemExit, match="одновременно"):
        dev_cli.cmd_check(site=True, auto=True)
