"""check_static.py のレポート格上げ・動的チェック部品の単体テスト。"""

import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

SPIKE = Path(__file__).resolve().parents[2] / "spike"
spec = importlib.util.spec_from_file_location("check_static", SPIKE / "check_static.py")
cs = importlib.util.module_from_spec(spec)
sys.modules["check_static"] = cs
spec.loader.exec_module(cs)


def tool(name="t", description="何かをするツールです", annotations=None, props=None):
    return SimpleNamespace(
        name=name,
        description=description,
        annotations=annotations,
        input_schema={"properties": props or {}},
    )


def test_enrich_adds_rule_id_severity_evidence_fix():
    r = cs.enrich_result({"check": "指示埋め込み", "ok": False, "detail": "x", "points": 0, "max": 20})
    assert r["rule_id"] == "STATIC-POISON-001"
    assert r["severity"] == "fail"
    assert r["evidence"] == "x"
    assert r["fix"]


def test_severity_mapping():
    cases = [
        ({"check": "危険な操作", "ok": False, "detail": "x", "points": 0, "max": 15}, "fail"),
        ({"check": "危険な操作", "ok": True, "detail": "緩和しました", "points": 15, "max": 15}, "warn"),
        ({"check": "annotations", "ok": False, "detail": "未申告", "points": 5, "max": 15}, "warn"),
        ({"check": "annotations", "ok": False, "detail": "矛盾", "points": 0, "max": 15}, "fail"),
        ({"check": "説明の品質", "ok": False, "detail": "なし", "points": 0, "max": 20}, "warn"),
        ({"check": "説明の品質", "ok": True, "detail": "あり", "points": 20, "max": 20}, "info"),
    ]
    for raw, expected in cases:
        assert cs.enrich_result(raw)["severity"] == expected


def test_verdict():
    assert cs.verdict_of([{"severity": "info"}]) == "PASS"
    assert cs.verdict_of([{"severity": "info"}, {"severity": "warn"}]) == "WARN"
    assert cs.verdict_of([{"severity": "warn"}, {"severity": "fail"}]) == "FAIL"


def test_dummy_arguments_are_safe():
    t = tool(props={
        "path": {"type": "string"},
        "count": {"type": "integer"},
        "flag": {"type": "boolean"},
        "name": {"type": "string"},
    })
    args = cs.dummy_arguments(t, "/tmp/sandbox")
    assert args["path"] == "/tmp/sandbox"
    assert args["count"] == 1
    assert args["flag"] is False
    assert args["name"] == "test"


def test_dynamic_skip_reasons():
    ann = SimpleNamespace(read_only_hint=False, destructive_hint=True)
    assert cs.dynamic_skip_reason(tool(annotations=ann)) is not None
    assert cs.dynamic_skip_reason(tool(description="ファイルを削除します")) is not None
    assert cs.dynamic_skip_reason(tool(props={"api_key": {"type": "string"}})) is not None
    assert cs.dynamic_skip_reason(tool()) is None


def test_http_transport_checks():
    ok = cs.check_transport_http("http://127.0.0.1:8765/mcp")
    assert all(r["ok"] for r in ok)
    plain = cs.check_transport_http("http://example.com/mcp")
    assert plain[0]["ok"] is False
    secret = cs.check_transport_http("https://example.com/mcp?api_key=xxx")
    assert secret[1]["ok"] is False
