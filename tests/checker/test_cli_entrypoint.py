"""CLI化（2026-12-13）のエントリポイント・ヘルプ・辞書同梱のテスト。"""

from pathlib import Path

from mcp_audit_proxy.checker import HELP_TEXT, __version__, main
from mcp_audit_proxy.checker import cli as cs


def test_help_mentions_layers_and_safety():
    assert "第1層" in HELP_TEXT
    assert "第2層" in HELP_TEXT
    assert "第3層" in HELP_TEXT
    assert "リモートURLでは第2層を指定しても実行せず" in HELP_TEXT
    assert "判定不能" in HELP_TEXT


def test_main_help_returns_zero(capsys):
    assert main(["--help"]) == 0
    assert "mcp-audit-check" in capsys.readouterr().out


def test_main_version_returns_zero(capsys):
    assert main(["--version"]) == 0
    assert __version__ in capsys.readouterr().out


def test_main_usage_error_returns_two(capsys):
    assert main(["--unknown-option"]) == 2
    assert "--help" in capsys.readouterr().err


def test_bundled_dictionary_is_loaded():
    # パッケージ同梱の辞書が読めていること（内蔵デフォルトへの
    # フォールバックになっていないこと）
    assert cs.DEFAULT_RULES_PATH.is_file()
    assert cs.DICTIONARY_WARNING is None
    assert "同梱辞書" in cs.DICTIONARY_SOURCE


def test_dictionary_path_is_inside_package():
    package_dir = Path(cs.__file__).resolve().parent
    assert cs.DEFAULT_RULES_PATH.parent.parent == package_dir
