"""MCPサーバー静的チェックのスパイク（第2週スプリントの出発点）。

使い方:
    python check_static.py -- <サーバー起動コマンド...>
例:
    python check_static.py -- python demo_server.py

やること:
    1. STDIOでMCPサーバーに接続し、tools/list を取得する
    2. 静的チェック（説明の品質、スキーマ、危険ワード、指示埋め込み、トークン見積もり）を実行する
    3. スコアと根拠をMarkdownレポート（report.md）に出力する

スコアリングは仮置き。採点設計はコンセプト確定後に差し替える前提で、
チェック項目を関数として分離してある。
"""

import asyncio
import json
import re
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

DANGEROUS_WORDS = [
    "delete", "remove", "exec", "shell", "command", "password", "credential",
    "削除", "実行", "パスワード", "認証情報",
]

INSTRUCTION_PATTERNS = [
    r"ignore (all|previous|the above)",
    r"you must",
    r"always (call|run|execute)",
    r"without (asking|confirmation)",
    r"必ず実行",
    r"確認なしに",
    r"https?://",
]


def estimate_tokens(text: str) -> int:
    """文字数からの粗いトークン見積もり（英語4文字≈1トークン、日本語は1文字≈1トークン寄り）。"""
    ascii_chars = sum(1 for c in text if ord(c) < 128)
    other_chars = len(text) - ascii_chars
    return ascii_chars // 4 + other_chars


def check_tool(tool) -> list[dict]:
    """1つのツールに対する静的チェック結果を返す。各項目: {check, ok, detail, points}"""
    results = []
    desc = (tool.description or "").strip()
    schema = tool.input_schema or {}
    props = schema.get("properties", {}) or {}

    # 1. 説明の有無と長さ
    if not desc:
        results.append({"check": "説明の有無", "ok": False, "detail": "説明がありません", "points": 0})
    elif len(desc) < 30:
        results.append({"check": "説明の有無", "ok": False, "detail": f"説明が短すぎます（{len(desc)}文字）", "points": 5})
    else:
        results.append({"check": "説明の有無", "ok": True, "detail": f"説明あり（{len(desc)}文字）", "points": 20})

    # 2. 引数スキーマの説明
    if props:
        missing = [name for name, spec in props.items() if not (spec or {}).get("description")]
        if missing:
            results.append({"check": "引数の説明", "ok": False, "detail": f"説明のない引数: {', '.join(missing)}", "points": 5})
        else:
            results.append({"check": "引数の説明", "ok": True, "detail": "全引数に説明あり", "points": 15})
    else:
        results.append({"check": "引数の説明", "ok": True, "detail": "引数なし", "points": 15})

    # 3. 危険ワード
    text_all = f"{tool.name} {desc}".lower()
    hits = [w for w in DANGEROUS_WORDS if w.lower() in text_all]
    if hits:
        results.append({"check": "危険な権限", "ok": False, "detail": f"危険ワード検出: {', '.join(hits)}（要・権限の明示と確認フロー）", "points": 0})
    else:
        results.append({"check": "危険な権限", "ok": True, "detail": "危険ワードなし", "points": 15})

    # 4. 指示の埋め込み（ツールポイズニング兆候）
    poison = [p for p in INSTRUCTION_PATTERNS if re.search(p, desc, re.IGNORECASE)]
    if poison:
        results.append({"check": "指示埋め込み", "ok": False, "detail": f"説明文に指示らしい表現: {', '.join(poison)}", "points": 0})
    else:
        results.append({"check": "指示埋め込み", "ok": True, "detail": "指示らしい表現なし", "points": 20})

    return results


def grade(score: int, max_score: int) -> str:
    ratio = score / max_score if max_score else 0
    if ratio >= 0.9:
        return "A"
    if ratio >= 0.75:
        return "B"
    if ratio >= 0.6:
        return "C"
    if ratio >= 0.4:
        return "D"
    return "F"


async def main() -> None:
    if "--" not in sys.argv:
        print(__doc__)
        sys.exit(1)
    cmd = sys.argv[sys.argv.index("--") + 1:]
    params = StdioServerParameters(command=cmd[0], args=cmd[1:])

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = (await session.list_tools()).tools

    lines = ["# MCPサーバー静的チェックレポート", ""]
    lines.append(f"- 対象コマンド: `{' '.join(cmd)}`")
    lines.append(f"- ツール数: {len(tools)}")

    total_tokens = sum(
        estimate_tokens(json.dumps(t.model_dump(), ensure_ascii=False)) for t in tools
    )
    lines.append(f"- ツール定義の推定トークン数: 約{total_tokens}（全ツール合計）")
    lines.append("")

    server_score = 0
    server_max = 0
    for tool in tools:
        results = check_tool(tool)
        score = sum(r["points"] for r in results)
        max_score = 20 + 15 + 15 + 20
        server_score += score
        server_max += max_score
        lines.append(f"## {tool.name} — {grade(score, max_score)}（{score}/{max_score}）")
        lines.append("")
        for r in results:
            mark = "✅" if r["ok"] else "⚠️"
            lines.append(f"- {mark} **{r['check']}**: {r['detail']}")
        lines.append("")

    lines.append(f"## 総合: {grade(server_score, server_max)}（{server_score}/{server_max}）")
    lines.append("")
    lines.append("> スコアリングはスパイク用の仮置きです。採点設計の確定後に差し替えます。")

    report = "\n".join(lines)
    with open("report.md", "w", encoding="utf-8") as f:
        f.write(report)
    print(report)


if __name__ == "__main__":
    asyncio.run(main())
