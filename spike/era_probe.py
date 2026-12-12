"""MCPサーバーの仕様バージョン（era）検出プローブ。

検証ツールの「バージョン検出」層の試作。対象サーバーに対して
modern（2026-07-28、server/discover）と legacy（2025-11-25以前、initialize）の
両経路を試し、サーバーがどちらの era に対応するかを証拠付きで判定する。

使い方:
    python era_probe.py -- <サーバー起動コマンド...>
例:
    python era_probe.py -- python demo_server.py

判定:
    - dual-era: modern / legacy 両方で接続できる
    - modern-only: server/discover 経路のみ
    - legacy-only: initialize 経路のみ
    - unknown: どちらも失敗（起動失敗・プロトコル違反の可能性）

根拠: MCP仕様 Versioning and Compatibility
（stdio は server/discover で probe し、modern エラーでなければ legacy に fallback）
"""

import asyncio
import json
import sys

from mcp import Client, StdioServerParameters

MODERN_VERSIONS = ("2026-07-28",)
LEGACY_VERSIONS = ("2024-11-05", "2025-03-26", "2025-06-18", "2025-11-25")


def era_of(version: str | None) -> str:
    if version in MODERN_VERSIONS:
        return "modern"
    if version in LEGACY_VERSIONS:
        return "legacy"
    return "unknown"


async def probe(cmd: list[str], mode: str) -> dict:
    params = StdioServerParameters(command=cmd[0], args=cmd[1:])
    try:
        async with Client(params, mode=mode) as client:
            tools = await client.list_tools()
            result = {
                "mode": mode,
                "ok": True,
                "negotiated_version": client.protocol_version,
                "era": era_of(client.protocol_version),
                "server_info": client.server_info.model_dump(exclude_none=True)
                if client.server_info
                else None,
                "tool_count": len(tools.tools),
                "tools": [t.name for t in tools.tools],
            }
            discover = getattr(client.session, "discover_result", None)
            if discover is not None:
                result["discover"] = discover.model_dump(by_alias=True, exclude_none=True)
            init = getattr(client.session, "initialize_result", None)
            if init is not None:
                result["initialize"] = init.model_dump(by_alias=True, exclude_none=True)
            return result
    except Exception as e:  # 接続失敗自体が判定材料
        return {"mode": mode, "ok": False, "error": f"{type(e).__name__}: {e}"[:300]}


async def main() -> None:
    if "--" not in sys.argv:
        print(__doc__)
        sys.exit(1)
    cmd = sys.argv[sys.argv.index("--") + 1:]

    auto = await probe(cmd, "auto")
    legacy = await probe(cmd, "legacy")

    modern_ok = auto.get("ok") and auto.get("era") == "modern"
    legacy_ok = legacy.get("ok") and legacy.get("era") == "legacy"

    if modern_ok and legacy_ok:
        classification = "dual-era"
    elif modern_ok:
        classification = "modern-only"
    elif legacy_ok:
        classification = "legacy-only"
    else:
        classification = "unknown"

    report = {
        "target": " ".join(cmd),
        "classification": classification,
        "auto_probe": auto,
        "legacy_probe": legacy,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
