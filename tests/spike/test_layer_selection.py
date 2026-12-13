"""check_static.py の実行レイヤー選択・リモート安全ガード・第3層の単体テスト。

安全原則（2026-12-13確定）：動的チェック（第2層）はローカル起動
サーバーのみ。リモートURLでは第2層を指定しても実行せず静的のみに
落とす。ガードに解除オプションは付けない。
"""

import importlib.util
import json
import sys
from pathlib import Path

import pytest

SPIKE = Path(__file__).resolve().parents[2] / "spike"
spec = importlib.util.spec_from_file_location("check_static", SPIKE / "check_static.py")
cs = importlib.util.module_from_spec(spec)
sys.modules["check_static"] = cs
spec.loader.exec_module(cs)

SAMPLE_LOG = Path(__file__).resolve().parents[2] / "samples" / "audit_events_with_chain_start.json"


def test_parse_layers():
    assert cs.parse_layers("1") == {1}
    assert cs.parse_layers("1,2") == {1, 2}
    assert cs.parse_layers("1, 2, 3") == {1, 2, 3}
    assert cs.parse_layers("3") == {3}
    for bad in ("", "0", "4", "a", "1,,2", "1,"):
        with pytest.raises(ValueError):
            cs.parse_layers(bad)


def test_is_local_url():
    assert cs.is_local_url("http://127.0.0.1:8765/mcp")
    assert cs.is_local_url("http://localhost:8765/mcp")
    assert cs.is_local_url("http://[::1]:8765/mcp")
    assert not cs.is_local_url("https://example.com/mcp")
    assert not cs.is_local_url("http://192.168.1.10:8765/mcp")


def test_remote_guard_removes_dynamic_layer():
    effective, warnings = cs.resolve_layers({1, 2}, url="https://example.com/mcp")
    assert effective == {1}
    assert warnings and "静的チェック（tools/list）のみ" in warnings[0]


def test_remote_guard_applies_to_dynamic_flag_too():
    effective, warnings = cs.resolve_layers({1}, url="https://example.com/mcp",
                                            dynamic_flag=True)
    assert effective == {1}
    assert warnings


def test_local_url_allows_dynamic_layer():
    effective, warnings = cs.resolve_layers({1, 2}, url="http://127.0.0.1:8765/mcp")
    assert effective == {1, 2}
    assert warnings == []


def test_stdio_allows_dynamic_layer():
    effective, warnings = cs.resolve_layers({1, 2}, url=None)
    assert effective == {1, 2}
    assert warnings == []


def test_validate_combination_errors():
    base = {"out": "report.md", "rules": None, "dynamic": False,
            "url": None, "layers": None, "audit_log": None, "cmd": None}
    # 第3層に監査ログなし
    with pytest.raises(ValueError):
        cs._validate_combination({**base, "cmd": ["python", "s.py"]}, {1, 2, 3})
    # 監査ログありで第3層なし
    with pytest.raises(ValueError):
        cs._validate_combination({**base, "cmd": ["python", "s.py"],
                                  "audit_log": "log.json"}, {1})
    # 第3層のみでサーバー指定あり
    with pytest.raises(ValueError):
        cs._validate_combination({**base, "cmd": ["python", "s.py"],
                                  "audit_log": "log.json"}, {3})
    # 第1層ありで対象なし
    with pytest.raises(ValueError):
        cs._validate_combination(base, {1})
    # 第2層のみ（第1層なし）
    with pytest.raises(ValueError):
        cs._validate_combination({**base, "cmd": ["python", "s.py"]}, {2})
    # --url と起動コマンドの同時指定
    with pytest.raises(ValueError):
        cs._validate_combination({**base, "url": "http://127.0.0.1/mcp",
                                  "cmd": ["python", "s.py"]}, {1})
    # 正常系は例外なし
    cs._validate_combination({**base, "audit_log": "log.json"}, {3})
    cs._validate_combination({**base, "cmd": ["python", "s.py"],
                              "audit_log": "log.json"}, {1, 2, 3})


def test_load_audit_events_json_and_jsonl(tmp_path):
    events = json.loads(SAMPLE_LOG.read_text(encoding="utf-8"))
    jsonl = tmp_path / "log.jsonl"
    jsonl.write_text("\n".join(json.dumps(e) for e in events) + "\n", encoding="utf-8")
    assert cs.load_audit_events(str(SAMPLE_LOG)) == events
    assert cs.load_audit_events(str(jsonl)) == events


def test_run_layer3_sample_ok():
    results = cs.run_layer3(str(SAMPLE_LOG))
    assert results[0]["severity"] == "info"
    assert "検証OK" in results[0]["detail"]
    assert cs.verdict_of(results) == "PASS"


def test_run_layer3_tampered_fails(tmp_path):
    events = json.loads(SAMPLE_LOG.read_text(encoding="utf-8"))
    events[1]["event_time"] = "2026-01-22T10:00:59Z"  # ハッシュ対象の改変
    path = tmp_path / "tampered.json"
    path.write_text(json.dumps(events), encoding="utf-8")
    results = cs.run_layer3(str(path))
    assert results[0]["severity"] == "fail"
    assert cs.verdict_of(results) == "FAIL"


def test_run_layer3_missing_file_fails():
    results = cs.run_layer3("/nonexistent/audit.json")
    assert results[0]["severity"] == "fail"
