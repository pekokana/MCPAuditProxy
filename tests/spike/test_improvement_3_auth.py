"""check_static.py 改善点3・5と認証方式評価の単体テスト。

- 接続失敗は総合判定「判定不能」としてFAILと分け、stderr末尾と
  APIキー必須らしい文言をレポートに残す
- レポート冒頭に要約（総合判定・主スコア・fail/warn理由）を置く
- 認証方式評価（STATIC-AUTH-001、配点0）：認証なし接続はリモートでwarn、
  ローカルでinfo。401/403は「認証必須」を記録する。認証情報は入力しない

第三者リモートサーバーへの接続はしない。HTTPの実接続テストは
127.0.0.1の簡易サーバー（auth_required_server相当）のみ。
"""

import importlib.util
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

SPIKE = Path(__file__).resolve().parents[2] / "spike"
spec = importlib.util.spec_from_file_location("check_static", SPIKE / "check_static.py")
cs = importlib.util.module_from_spec(spec)
sys.modules["check_static"] = cs
spec.loader.exec_module(cs)


def failed_probe(mode="auto", error="ExceptionGroup: unhandled errors",
                 stderr_tail=None):
    return cs.ProbeResult(mode=mode, ok=False, error=error, stderr_tail=stderr_tail)


# --- 改善点3：接続失敗の分離 ---------------------------------------------

def test_unwrap_error_group():
    group = ExceptionGroup("g", [ValueError("boom"), KeyError("k")])
    text = cs.unwrap_error(group)
    assert "ValueError: boom" in text
    assert "ExceptionGroup" not in text


def test_api_key_hint():
    assert cs.api_key_hint("Error: BRAVE_API_KEY is required")
    assert cs.api_key_hint("api key missing")
    assert cs.api_key_hint("認証情報が必要です")
    assert cs.api_key_hint("normal startup log") is None
    assert cs.api_key_hint(None) is None


def test_connection_failure_reason_api_key():
    auto = failed_probe(stderr_tail="Error: BRAVE_API_KEY api key required")
    legacy = failed_probe(mode="legacy", stderr_tail="Error: BRAVE_API_KEY api key required")
    reason = cs.connection_failure_reason(auto, legacy)
    assert "APIキー" in reason
    assert "BRAVE_API_KEY" in reason


def test_render_connection_failure_is_indeterminate_not_fail():
    auto = failed_probe(stderr_tail="Error: BRAVE_API_KEY api key required")
    legacy = failed_probe(mode="legacy", stderr_tail="Error: BRAVE_API_KEY api key required")
    report = cs.render_report("cmd", "stdio", "unknown", auto, legacy, cmd=["cmd"])
    assert "## 総合判定: 判定不能（接続失敗）" in report
    assert "FAIL（接続失敗のため判定不能）" not in report
    assert "BRAVE_API_KEY" in report  # stderr末尾の転記
    assert "終了コードは判定不能=3" in report


def test_stderr_tail_of():
    text = "\n".join(f"line{i}" for i in range(30))
    tail = cs.stderr_tail_of(text)
    assert "line29" in tail and "line0" not in tail
    assert cs.stderr_tail_of("") is None
    assert cs.stderr_tail_of("\n\n") is None


# --- 改善点5：冒頭要約 ----------------------------------------------------

def test_summary_lines_counts_and_cap():
    results = [
        {"check": "危険な操作", "rule_id": "STATIC-DANGER-001",
         "severity": "fail", "detail": "d1", "tool": "wipe"},
        {"check": "引数の説明", "rule_id": "STATIC-ARGS-001",
         "severity": "warn", "detail": "d2", "tool": "read"},
    ] + [
        {"check": "引数の説明", "rule_id": "STATIC-ARGS-001",
         "severity": "warn", "detail": f"w{i}"} for i in range(15)
    ]
    lines = cs.summary_lines("FAIL", "B（1/2）", "legacy-only", 3, results)
    text = "\n".join(lines)
    assert "総合判定: **FAIL**" in text
    assert "主スコア: B（1/2）" in text
    assert "fail項目: 1件" in text
    assert "wipe: 危険な操作 [STATIC-DANGER-001]" in text
    assert "warn項目: 16件" in text
    assert "ほか6件" in text


def test_summary_at_report_top():
    auto = failed_probe()
    legacy = failed_probe(mode="legacy")
    report = cs.render_report("cmd", "stdio", "unknown", auto, legacy, cmd=["cmd"])
    assert report.index("## 要約") < report.index("## 検証カバレッジ")


# --- 認証方式評価 ----------------------------------------------------------

def test_evaluate_auth_connected_remote_warns():
    r = cs.evaluate_auth("https://mcp.example.org/mcp", connected=True)
    assert r["severity"] == "warn"
    assert r["rule_id"] == "STATIC-AUTH-001"
    assert r["points"] == 0 and r["max"] == 0  # 既存スコア不変
    assert "認証なしで接続可能" in r["detail"]


def test_evaluate_auth_connected_local_info():
    r = cs.evaluate_auth("http://127.0.0.1:8765/mcp", connected=True)
    assert r["severity"] == "info"
    assert "ローカル接続のため問題なし" in r["detail"]


def test_evaluate_auth_401_with_www_authenticate():
    probe = {"status": 401,
             "www_authenticate": 'Bearer resource_metadata="https://example.org/.well-known/oauth-protected-resource"',
             "error": None}
    r = cs.evaluate_auth("https://mcp.example.org/mcp", connected=False, probe=probe)
    assert r["severity"] == "info"
    assert r["auth_required"] is True
    assert "認証必須" in r["detail"]
    assert "Bearer/OAuth系の示唆あり" in r["detail"]


def test_evaluate_auth_403_without_header():
    probe = {"status": 403, "www_authenticate": None, "error": None}
    r = cs.evaluate_auth("https://mcp.example.org/mcp", connected=False, probe=probe)
    assert r["auth_required"] is True
    assert "方式不明" in r["detail"]


def test_evaluate_auth_inconclusive():
    probe = {"status": None, "www_authenticate": None, "error": "URLError: timed out"}
    r = cs.evaluate_auth("https://mcp.example.org/mcp", connected=False, probe=probe)
    assert r["auth_required"] is False
    assert "判定不能" in r["detail"]


def test_probe_http_auth_local_401():
    """127.0.0.1の簡易401サーバーで、ステータスとヘッダが取れること。"""

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            body = b'{"error":"unauthorized"}'
            self.send_response(401)
            self.send_header("WWW-Authenticate", 'Bearer scope="mcp:read"')
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        probe = cs.probe_http_auth(f"http://127.0.0.1:{server.server_port}/mcp")
    finally:
        server.shutdown()
    assert probe["status"] == 401
    assert "Bearer" in probe["www_authenticate"]
    r = cs.evaluate_auth(f"http://127.0.0.1:{server.server_port}/mcp",
                         connected=False, probe=probe)
    assert r["auth_required"] is True
