"""modern-only サーバーの最小実装（era検出のテスト用）。

生のJSON-RPC over stdio。server/discover（2026-07-28）と tools/list だけに応答する。
initialize には Method not found を返すので、legacy 固定クライアントは接続できず、
dual-era クライアントだけが modern 経路で接続できるはず。

土曜スプリントのステップ4（テストサーバー3種で分岐確認）用。
2026-12-11夜にペコっちが作成し、era_probe.py で modern-only 分類を確認済み。
"""

import json
import sys


def send(obj):
    sys.stdout.write(json.dumps(obj) + "\n")
    sys.stdout.flush()


for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    msg = json.loads(line)
    method = msg.get("method")
    mid = msg.get("id")
    if mid is None:
        continue  # notification は無視
    if method == "server/discover":
        send({
            "jsonrpc": "2.0",
            "id": mid,
            "result": {
                "supportedVersions": ["2026-07-28"],
                "capabilities": {"tools": {"listChanged": False}},
                "_meta": {
                    "io.modelcontextprotocol/serverInfo": {
                        "name": "modern-only-test",
                        "version": "0.1.0",
                    }
                },
                "ttlMs": 60000,
                "cacheScope": "private",
                "resultType": "complete",
            },
        })
    elif method == "tools/list":
        send({
            "jsonrpc": "2.0",
            "id": mid,
            "result": {
                "tools": [{
                    "name": "echo",
                    "description": "入力文字列をそのまま返します。modern経路の接続確認に使います。",
                    "inputSchema": {
                        "type": "object",
                        "properties": {"text": {"type": "string", "description": "返す文字列"}},
                        "required": ["text"],
                    },
                    "annotations": {
                        "readOnlyHint": True,
                        "destructiveHint": False,
                        "idempotentHint": True,
                        "openWorldHint": False,
                    },
                }],
                "ttlMs": 60000,
                "cacheScope": "private",
                "resultType": "complete",
            },
        })
    else:
        send({
            "jsonrpc": "2.0",
            "id": mid,
            "error": {"code": -32601, "message": f"Method not found: {method}"},
        })
