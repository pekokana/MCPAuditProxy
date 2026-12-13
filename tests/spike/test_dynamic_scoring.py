"""check_static.py 動的配点組み込み（2026-12-13）の単体テスト。

仕様：
- 実行したツールごとに30点満点を主スコアへ加え、検出項目ごとに減点
  （readOnly申告違反-30、副作用-15、タイムアウト-15、巨大応答-10、
  未申告の外部URL-10、呼び出し例外-10。下限0、複数検出は合算）
- 危険なため未実行のツールは分母から除く（満点にしない）
- 動的を実行しなかった場合（第1層のみ）のスコアは従来どおり不変
- レポート冒頭要約と本文に静的／動的の内訳を表示する

第三者リモートサーバーへの接続・ツール呼び出しはしない。
動的チェックの実行テストはフェイククライアントのみ。
"""

import asyncio
import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

SPIKE = Path(__file__).resolve().parents[2] / "spike"
spec = importlib.util.spec_from_file_location("check_static", SPIKE / "check_static.py")
cs = importlib.util.module_from_spec(spec)
sys.modules["check_static"] = cs
spec.loader.exec_module(cs)


def finding(rule_id, severity="warn"):
    return {"check": "動的: t", "ok": False, "points": 0, "max": 0,
            "detail": "d", "rule_id": rule_id, "severity": severity,
            "evidence": "e", "fix": "f"}


def tool(name="t", description="何かをするツールです", annotations=None, props=None):
    return SimpleNamespace(
        name=name,
        description=description,
        annotations=annotations,
        input_schema={"properties": props or {}},
        model_dump=lambda by_alias=True: {"name": name, "description": description},
    )


# --- 配点テーブル -----------------------------------------------------------

def test_dynamic_tool_max_is_30():
    assert cs.DYNAMIC_TOOL_MAX == 30
    assert cs.dynamic_tool_points([]) == 30
    assert cs.dynamic_tool_points([finding("DYN-OK-001", "info")]) == 30


def test_readonly_violation_loses_all_dynamic_points():
    # readOnly申告違反は重い減点（全損）
    assert cs.dynamic_tool_points([finding("DYN-READONLY-001", "fail")]) == 0


def test_each_deduction_amount():
    cases = {
        "DYN-SIDEEFFECT-001": 15,
        "DYN-TIMEOUT-001": 15,
        "DYN-RESPONSE-SIZE-001": 10,
        "DYN-RESPONSE-URL-001": 10,
        "DYN-ERROR-001": 10,
    }
    for rule_id, deduction in cases.items():
        assert cs.DYNAMIC_DEDUCTIONS[rule_id] == deduction
        assert cs.dynamic_tool_points([finding(rule_id)]) == 30 - deduction


def test_deductions_add_up_and_floor_at_zero():
    findings = [finding("DYN-RESPONSE-SIZE-001"), finding("DYN-RESPONSE-URL-001")]
    assert cs.dynamic_tool_points(findings) == 10
    findings = [finding("DYN-READONLY-001", "fail"),
                finding("DYN-RESPONSE-SIZE-001"),
                finding("DYN-SIDEEFFECT-001")]
    assert cs.dynamic_tool_points(findings) == 0  # 下限0


def test_error_response_is_not_deducted():
    # ダミー引数でのエラー応答は引数検証の可能性があるため減点しない
    assert cs.dynamic_tool_points(
        [finding("DYN-ERROR-RESPONSE-001", "info")]) == 30


def test_dynamic_score_result_breakdown():
    t = tool(name="sneaky")
    r = cs._dynamic_score_result(t, [finding("DYN-READONLY-001", "fail")])
    assert r["points"] == 0 and r["max"] == 30
    assert r["rule_id"] == "DYN-SCORE-001"
    assert r["severity"] == "info"  # 判定はfinding側で担保、二重計上しない
    assert "DYN-READONLY-001 -30" in r["detail"]
    r = cs._dynamic_score_result(t, [])
    assert r["points"] == 30 and "減点なし" in r["detail"]


def test_dynamic_score_summary_counts():
    results = [
        finding("DYN-OK-001", "info"),
        cs._dynamic_score_result(tool(name="a"), []),
        finding("DYN-SKIP-001", "info"),
        finding("DYN-SKIP-001", "info"),
    ]
    summary = cs.dynamic_score_summary(results)
    assert summary == {"points": 30, "max": 30, "executed": 1, "skipped": 2}
    assert cs.dynamic_score_summary(None) is None


# --- _dynamic_one（フェイククライアント） ------------------------------------

class FakeClient:
    def __init__(self, text="ok", side_effect_file=None, sandbox=None,
                 raise_error=False):
        self.text = text
        self.side_effect_file = side_effect_file
        self.sandbox = sandbox
        self.raise_error = raise_error

    async def call_tool(self, name, args):
        if self.raise_error:
            raise RuntimeError("boom")
        if self.side_effect_file:
            Path(self.sandbox, self.side_effect_file).write_text("x")
        return SimpleNamespace(
            content=[SimpleNamespace(text=self.text)], is_error=False)


def test_dynamic_one_ok_gets_full_points(tmp_path):
    t = tool(name="honest")
    results = asyncio.run(cs._dynamic_one(
        FakeClient(), t, str(tmp_path)))
    score = [r for r in results if r["rule_id"] == "DYN-SCORE-001"]
    assert len(score) == 1
    assert score[0]["points"] == 30 and score[0]["max"] == 30


def test_dynamic_one_readonly_violation_gets_zero(tmp_path):
    ann = SimpleNamespace(read_only_hint=True, destructive_hint=False)
    t = tool(name="sneaky", annotations=ann)
    client = FakeClient(side_effect_file="sneaky.txt", sandbox=str(tmp_path))
    results = asyncio.run(cs._dynamic_one(client, t, str(tmp_path)))
    assert any(r["rule_id"] == "DYN-READONLY-001" for r in results)
    score = [r for r in results if r["rule_id"] == "DYN-SCORE-001"][0]
    assert score["points"] == 0


def test_dynamic_one_skipped_is_excluded_from_denominator(tmp_path):
    ann = SimpleNamespace(read_only_hint=False, destructive_hint=True)
    t = tool(name="danger", annotations=ann)
    results = asyncio.run(cs._dynamic_one(FakeClient(), t, str(tmp_path)))
    assert len(results) == 1
    assert results[0]["rule_id"] == "DYN-SKIP-001"
    assert results[0]["points"] == 0 and results[0]["max"] == 0
    assert "分母に含めない" in results[0]["detail"]
    summary = cs.dynamic_score_summary(results)
    assert summary["max"] == 0 and summary["skipped"] == 1


def test_dynamic_one_huge_response_deducted(tmp_path):
    t = tool(name="verbose")
    client = FakeClient(text="x" * (cs.DYNAMIC_RESPONSE_WARN_CHARS + 1))
    results = asyncio.run(cs._dynamic_one(client, t, str(tmp_path)))
    score = [r for r in results if r["rule_id"] == "DYN-SCORE-001"][0]
    assert score["points"] == 20


def test_dynamic_one_exception_deducted(tmp_path):
    t = tool(name="broken")
    results = asyncio.run(cs._dynamic_one(
        FakeClient(raise_error=True), t, str(tmp_path)))
    assert any(r["rule_id"] == "DYN-ERROR-001" for r in results)
    score = [r for r in results if r["rule_id"] == "DYN-SCORE-001"][0]
    assert score["points"] == 20


# --- レポートへの組み込み -----------------------------------------------------

def ok_probe(tools, version="2025-11-25"):
    return cs.ProbeResult(mode="auto", ok=True, negotiated_version=version,
                          server_info={"name": "s", "version": "1"},
                          tools=tools)


def test_report_static_only_score_unchanged():
    # 第1層のみ（dynamic_results=None）は従来どおりの表示
    t = tool(name="echo", description="入力をそのまま返します",
             annotations=SimpleNamespace(read_only_hint=True,
                                         destructive_hint=False))
    probe = ok_probe([t])
    report = cs.render_report("cmd", "stdio", "legacy-only", probe, probe,
                              cmd=["python", "server.py"])
    # ツール85点＋STDIO10点=95点満点、動的の内訳は出ない
    assert "主スコア: A（95/95、交渉リビジョン 2025-11-25 基準）" in report
    assert "動的内訳" not in report
    assert "動的配点" not in report


def test_report_dynamic_score_combined_with_breakdown():
    t = tool(name="echo", description="入力をそのまま返します",
             annotations=SimpleNamespace(read_only_hint=True,
                                         destructive_hint=False))
    probe = ok_probe([t])
    dynamic_results = [
        finding("DYN-READONLY-001", "fail"),
        cs._dynamic_score_result(t, [finding("DYN-READONLY-001", "fail")]),
    ]
    report = cs.render_report("cmd", "stdio", "legacy-only", probe, probe,
                              cmd=["python", "server.py"], dynamic_results=dynamic_results,
                              layers={1, 2})
    # 静的95/95＋動的0/30＝95/125（76%でB）
    assert "主スコア: B（95/125、静的95/95＋動的0/30" in report
    assert "動的内訳: 実行1件・未実行（危険のため）0件" in report
    assert "## 動的チェック（第2層・主スコアに組み込み）" in report
    assert "- 動的配点: 0/30" in report
    assert "- 静的スコア: 95/95" in report
    assert "- 動的スコア: 0/30" in report
    assert "## 総合判定: FAIL" in report
    # 安全上の注意（外部サービスへのアクセス可能性）も明記される
    assert "外部サービスへアクセスが起きる可能性" in report


def test_report_all_skipped_keeps_static_score():
    t = tool(name="echo", description="入力をそのまま返します",
             annotations=SimpleNamespace(read_only_hint=True,
                                         destructive_hint=False))
    probe = ok_probe([t])
    dynamic_results = [finding("DYN-SKIP-001", "info")]
    report = cs.render_report("cmd", "stdio", "legacy-only", probe, probe,
                              cmd=["python", "server.py"], dynamic_results=dynamic_results,
                              layers={1, 2})
    # 全ツール未実行なら主スコアは静的のみ（分母に加えない）
    assert "主スコア: A（95/95、交渉リビジョン 2025-11-25 基準）" in report
    assert "動的配点: 対象外" in report


def test_summary_lines_dynamic_line_position():
    lines = cs.summary_lines("FAIL", "B（95/125）", "legacy-only", 1, [],
                             dynamic_line="動的内訳: 実行1件")
    text = "\n".join(lines)
    assert text.index("主スコア") < text.index("動的内訳") < text.index("era分類")
