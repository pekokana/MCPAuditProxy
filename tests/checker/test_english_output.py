"""英語対応（2026-12-13）：--lang en のレポート英語化とヘルプのテスト。

既定（ja）は従来と完全互換で、英語化してもスコア・判定は変わらない。
"""

import re

from mcp_audit_proxy.checker import HELP_TEXT, HELP_TEXT_EN, main
from mcp_audit_proxy.checker import cli as cs


SAMPLE_REPORT = """# MCPサーバー検証レポート

- 対象: `python demo_server.py`（stdio）
- era分類: **dual-era**
- 交渉リビジョン（主スコアの基準）: 2026-07-28
- ツール数: 3
- 実行レイヤー: 第1層（静的）
- 判定辞書: 同梱辞書（checker/rules/dictionaries.json）

## 要約

- 総合判定: **FAIL**
- 主スコア: C（175/285、交渉リビジョン 2026-07-28 基準）
- era分類: dual-era / ツール数: 3
- fail項目: 1件
  - cleanup_files: 危険な操作 [STATIC-DANGER-001] 危険な操作の可能性: delete（要・権限の明示と確認フロー）
- warn項目: 0件

## 検証カバレッジ（監査3層）

- 第1層「入れる前の審査」：**今回カバー**（静的チェック＋リビジョン別チェック＋トランスポート固有チェック）

## 総合判定: FAIL

## 総合（主スコア）: C（175/285、交渉リビジョン 2026-07-28 基準）
"""


def test_translate_report_headings_and_verdict():
    en = cs.translate_report_en(SAMPLE_REPORT)
    assert "# MCP Server Verification Report" in en
    assert "## Summary" in en
    assert "- Overall verdict: **FAIL**" in en
    assert "## Overall (main score): C (175/285" in en
    assert "Dangerous operation [STATIC-DANGER-001]" in en
    assert "Possible dangerous operation: delete" in en
    # スコア・判定は不変
    assert "175/285" in en
    assert "FAIL" in en


def test_translate_report_inconclusive():
    ja = "## 総合判定: 判定不能（接続失敗）"
    assert cs.translate_report_en(ja) == \
        "## Overall verdict: INCONCLUSIVE (connection failed)"


def test_help_mentions_lang():
    assert "--lang <ja|en>" in HELP_TEXT
    assert "--lang <ja|en>" in HELP_TEXT_EN
    assert "Layer 1" in HELP_TEXT_EN
    assert "INCONCLUSIVE" in HELP_TEXT_EN


def test_main_help_en(capsys):
    assert main(["--lang", "en", "--help"]) == 0
    out = capsys.readouterr().out
    assert "MCP server verification tool" in out


def test_main_help_default_is_japanese(capsys):
    assert main(["--help"]) == 0
    out = capsys.readouterr().out
    assert "MCPサーバー検証ツール" in out


def test_parse_argv_lang_default_ja():
    opts = cs._parse_argv(["--", "python", "s.py"])
    assert opts["lang"] == "ja"
    opts = cs._parse_argv(["--lang", "en", "--", "python", "s.py"])
    assert opts["lang"] == "en"


def test_invalid_lang_is_usage_error(capsys):
    assert main(["--lang", "fr", "--", "python", "s.py"]) == 2
    assert "--lang" in capsys.readouterr().err


def test_english_report_has_no_japanese_headings():
    en = cs.translate_report_en(SAMPLE_REPORT)
    for line in en.splitlines():
        if line.startswith("#"):
            assert not re.search(r"[぀-ヿ一-鿿]", line), line
