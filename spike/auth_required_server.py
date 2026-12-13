"""認証必須（401 + WWW-Authenticate）を返す簡易テストサーバー（ローカル専用）。

使い方:
    python auth_required_server.py [port]   # 既定 8766
    python check_static.py --url http://127.0.0.1:8766/mcp

認証方式評価（STATIC-AUTH-001）の確認用。MCPサーバーとしては機能せず、
どのリクエストにも401を返す。127.0.0.1にのみバインドする。
"""

import sys
from http.server import BaseHTTPRequestHandler, HTTPServer


class Handler(BaseHTTPRequestHandler):
    def _reply(self):
        body = b'{"error":"unauthorized"}'
        self.send_response(401)
        self.send_header(
            "WWW-Authenticate",
            'Bearer resource_metadata="http://127.0.0.1/.well-known/oauth-protected-resource", '
            'scope="mcp:read"',
        )
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    do_POST = _reply
    do_GET = _reply

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8766
    HTTPServer(("127.0.0.1", port), Handler).serve_forever()
