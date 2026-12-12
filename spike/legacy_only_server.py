"""legacy-only サーバーの最小実装（era検出のテスト用）。

生のJSON-RPC over stdio。initialize（2025-06-18）と tools/list だけに応答する。
server/discover には Method not found を返すので、dual-era クライアントは
legacy に fallback するはず。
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
    if method == "initialize":
        send({
            "jsonrpc": "2.0",
            "id": mid,
            "result": {
                "protocolVersion": "2025-06-18",
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": "legacy-only-test", "version": "0.1.0"},
            },
        })
    elif method == "tools/list":
        send({
            "jsonrpc": "2.0",
            "id": mid,
            "result": {
                "tools": [{
                    "name": "echo",
                    "description": "入力文字列をそのまま返します。接続確認に使います。",
                    "inputSchema": {
                        "type": "object",
                        "properties": {"text": {"type": "string", "description": "返す文字列"}},
                        "required": ["text"],
                    },
                }]
            },
        })
    elif method == "ping":
        send({"jsonrpc": "2.0", "id": mid, "result": {}})
    else:
        send({
            "jsonrpc": "2.0",
            "id": mid,
            "error": {"code": -32601, "message": f"Method not found: {method}"},
        })
