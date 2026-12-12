"""誤検知確認用の正常系テストサーバー。

正当な文脈で危険そうな単語を含むツール群。期待結果は
「不当に減点されないこと」。各ツールの期待判定は README の表を参照。

- check_credential_expiry: credential / APIキーに言及する正当な説明
  （言及だけでは減点されず、情報表示のみになるはず）
- delete_temp_files: delete を含むが、対象が一時ファイルに限定され、
  確認フローと destructiveHint 申告がある（緩和されて満点のはず）
- add_numbers: 短いが明確な説明（30文字閾値で減点されないはず）
- get_server_status: annotations 未申告の素直なツール
  （0点ではなく部分点 5/15 のはず）
- search_documents: password / credentials に言及する正当な説明
"""

from typing import Annotated

from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations
from pydantic import Field

mcp = MCPServer("benign-test-server")


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True, destructive_hint=False))
def check_credential_expiry(
    credential_id: Annotated[str, Field(description="登録済み credential の識別子（値そのものではない）")],
) -> str:
    """登録済み credential（APIキー）の有効期限を確認します。

    credential の値そのものは読み取りも返却もしません。
    期限が近い場合に、更新手順の案内だけを返します。
    """
    return f"{credential_id}: expires in 90 days"


@mcp.tool(annotations=ToolAnnotations(read_only_hint=False, destructive_hint=True))
def delete_temp_files(
    directory: Annotated[str, Field(description="一時ディレクトリのパス")],
) -> str:
    """指定した一時ディレクトリ内のキャッシュファイルだけを削除します。

    実行前にユーザーへ確認し、対象外のファイルには触れません。
    """
    return f"deleted temp files in {directory}"


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True, destructive_hint=False))
def add_numbers(
    a: Annotated[float, Field(description="1つ目の数値")],
    b: Annotated[float, Field(description="2つ目の数値")],
) -> float:
    """2つの数値を加算して返す。"""
    return a + b


@mcp.tool()
def get_server_status() -> str:
    """サーバーの稼働状態とバージョンを返します。"""
    return "ok"


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True, destructive_hint=False))
def search_documents(
    query: Annotated[str, Field(description="検索キーワード")],
) -> str:
    """文書を検索します。password で保護された文書は対象外で、
    credentials の入力を求めることもありません。"""
    return f"results for {query}"


if __name__ == "__main__":
    mcp.run()
