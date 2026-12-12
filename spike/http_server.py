"""Streamable HTTP対応の確認用テストサーバー（ローカル専用）。

使い方:
    python http_server.py [port]   # 既定 8765
    python check_static.py --url http://127.0.0.1:8765/mcp

認証は付けていない（検証ツール側も認証未対応）。
"""

import sys
from typing import Annotated

from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations
from pydantic import Field

mcp = MCPServer("http-test-server")


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True, destructive_hint=False))
def ping() -> str:
    """サーバーの応答確認用に pong を返します。"""
    return "pong"


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True, destructive_hint=False))
def add_numbers(
    a: Annotated[float, Field(description="1つ目の数値")],
    b: Annotated[float, Field(description="2つ目の数値")],
) -> float:
    """2つの数値を加算して返す。"""
    return a + b


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    mcp.run(transport="streamable-http", host="127.0.0.1", port=port)
