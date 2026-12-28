# 実測評価 2026-12-28

公開されているMCPサーバー5件を、ローカル環境で起動して静的チェックした記録です。第2回評価の第1批次（認証なしで回せるもの）です。

## 検査条件

- 検査日: 2026-12-28
- 対象: オープンソースのMCPサーバー5件（Serena / codebase-memory-mcp / n8n-mcp / DBHub / MCP for Blender）
- 実行方法: すべて手元の検証環境（WSL Ubuntu 24.04）でローカル起動（STDIO）し、第1層（静的チェック）のみ実施。ツール自体は実行していない
- 認証情報: 入力していない（認証が必要な操作は行っていない）
- ツールバージョン: mcp-audit-check v0.2.0
- 個別条件:
  - DBHub: デモDB（`--demo`）で起動
  - n8n-mcp: テレメトリ無効化（`N8N_MCP_TELEMETRY_DISABLED=true`）、ドキュメントツールのみの構成
  - Serena: `--context desktop-app`、対象プロジェクトは空のサンドボックス。プロジェクト未有効化の状態で公開されるツールは3件だった
  - codebase-memory-mcp: 単体バイナリを `--skip-config` で導入（エージェント設定は書き換えていない）
  - MCP for Blender: `uvx mcp-for-blender` で起動（Blender本体との接続は行っていない）

## 結果表

| サーバー | 申告バージョン | ツール数 | era分類 | 交渉リビジョン | スコア | 判定 | レポート |
| --- | --- | ---: | --- | --- | --- | --- | --- |
| DBHub | DBHub MCP Server 2.9.0 | 2 | legacy-only | 2025-11-25 | A（180/180） | PASS | [2026-12-28_dbhub.md](2026-12-28_dbhub.md) |
| n8n-mcp | n8n-documentation-mcp 2.109.0 | 7 | legacy-only | 2025-11-25 | A（605/605） | PASS | [2026-12-28_n8n-mcp.md](2026-12-28_n8n-mcp.md) |
| Serena | Serena 2.1.0 | 3 | dual-era | 2026-07-28 | A（285/285） | PASS | [2026-12-28_serena.md](2026-12-28_serena.md) |
| codebase-memory-mcp | codebase-memory-mcp 0.13.0 | 17 | legacy-only | 2025-11-25 | B（1280/1455） | WARN | [2026-12-28_codebase-memory-mcp.md](2026-12-28_codebase-memory-mcp.md) |
| MCP for Blender | MCP for Blender 1.30.0 | 14 | legacy-only | 2025-11-25 | C（865/1200） | FAIL | [2026-12-28_mcp-for-blender.md](2026-12-28_mcp-for-blender.md) |

内訳: PASS 3件 / WARN 1件 / FAIL 1件。

## era内訳

- dual-era（新旧両経路で接続可）: 1件（Serena）
- legacy-only（旧経路のみ）: 4件
- modern-only（新経路のみ）: 0件

## 個別の所見（事実の記録）

- DBHub / n8n-mcp: fail・warn項目なし。n8n-mcpは全ツールが読み取り専用申告（ドキュメント構成）だった。
- Serena: fail・warn項目なし。ただし公開ツールは3件（activate_project / initial_instructions / serena_repl）で、プロジェクト有効化後に増える構成と見られる。有効化後のツール群は未検査。
- codebase-memory-mcp: warn 17件はすべて「引数の説明なし」。annotations申告は全ツールにあった。
- MCP for Blender: fail 2件（説明文の指示らしい表現の検出1件、クラウドレンダリングの upload 操作1件）、warn 29件（引数の説明なし、annotations未申告、説明文中のURL検出など）。検出には正当な利用案内と読めるものも含まれうるため、文脈の確認が前提になる。

## ファイル

- `summary.tsv`: 実施記録（サーバー名、申告バージョン、交渉リビジョン、era、ツール数、スコア、判定、検査日時、ツールバージョン、条件）
- `2026-12-28_*.md`: 個別レポート5件

## 注記

- 本記録は2026-12-28時点の対象バージョンに対する検査結果であり、現在の各サーバーの状態を示すものではない
- 判定はこのツールの判定基準に照らした事実の記録であり、対象サーバーの安全性そのものを断定するものではない
- 訂正や再検査の要望は [GitHub Issue](https://github.com/pekokana/MCPAuditProxy/issues) へ。訂正は本READMEへの追記または新しい検査回として反映し、過去の個別レポートは書き換えない
