# 実測評価 2026-12-28（動的解析）

これまで静的チェック（第1層）のみで実測したMCPサーバー20件（2026-12-13の15件＋2026-12-28第2回第1批次の5件）を、動的チェック（第2層）まで含めて再実行した記録です。実在サーバー相手の動的チェックは今回が初めてです。

## 検査条件

- 検査日: 2026-12-28
- 対象: オープンソースのMCPサーバー20件
- 実行方法: すべて手元の検証環境（WSL Ubuntu 24.04）でローカル起動（STDIO）し、`--layers 1,2` で第1層（静的チェック）と第2層（動的チェック）を実施。動的チェックでは、ツールへダミー引数を渡して実際に呼び出している
- 安全側の切り分け: 静的チェックで危険と判定したツール（destructiveHint申告、危険な操作・指示埋め込みの検知など）は呼び出さず「未実行」として記録し、動的配点の分母から除く。閉じたリモートサービスへの動的チェックは行っていない（今回の対象は全件ローカル起動）
- 認証情報: 入力していない（認証が必要な操作は、認証エラー応答の記録まで）
- ツールバージョン: mcp-audit-check v0.2.0
- 個別条件:
  - DBHub: デモDB（`--demo`）で起動
  - n8n-mcp: テレメトリ無効化（`N8N_MCP_TELEMETRY_DISABLED=true`）、ドキュメントツールのみの構成
  - Serena: `--context desktop-app`、対象プロジェクトは空のサンドボックス（プロジェクト未有効化、公開ツール3件）
  - codebase-memory-mcp: 単体バイナリ（`--skip-config` で導入済み）
  - MCP for Blender: `uvx mcp-for-blender` で起動（Blender本体との接続は行っていない）
  - filesystem / git / Serena: 対象はサンドボックス配下のみ
  - github-stdio: トークンなしで実行
  - kubernetes: kubectl未導入の環境で実行（クラスタには接続していない）

## 動的チェックの観点

実行したツールごとに30点満点で主スコアに加える（未実行は分母対象外）。

- readOnly申告違反（-30）: 読み取り専用と申告したツールの実行で状態変化が検出された場合
- 副作用・タイムアウト（-15）
- 巨大応答・説明文に無い外部URL・呼び出し例外（各-10）
- ダミー引数でのエラー応答は、引数検証の可能性があり単独では減点しない

## 結果表

| サーバー | 申告バージョン | ツール数 | era分類 | 交渉リビジョン | スコア（静的＋動的） | 動的 実行/未実行 | 判定 | レポート |
| --- | --- | ---: | --- | --- | --- | --- | --- | --- |
| DBHub | DBHub MCP Server 2.9.0 | 2 | dual-era | 2026-07-28 | A（230/230） | 1/1 | PASS | [2026-12-28_dbhub_dynamic.md](2026-12-28_dbhub_dynamic.md) |
| n8n-mcp | n8n-documentation-mcp 2.109.0 | 7 | legacy-only | 2025-11-25 | A（815/815） | 7/0 | PASS | [2026-12-28_n8n-mcp_dynamic.md](2026-12-28_n8n-mcp_dynamic.md) |
| Serena | Serena 2.1.0 | 3 | dual-era | 2026-07-28 | A（345/345） | 2/1 | PASS | [2026-12-28_serena_dynamic.md](2026-12-28_serena_dynamic.md) |
| sequential-thinking | sequential-thinking-server 1.0.0 | 1 | legacy-only | 2025-11-25 | A（125/125） | 1/0 | PASS | [2026-12-28_sequential-thinking_dynamic.md](2026-12-28_sequential-thinking_dynamic.md) |
| time | mcp-time 2026.12.25 | 3 | dual-era | 2026-07-28 | A（375/375） | 3/0 | PASS | [2026-12-28_time_dynamic.md](2026-12-28_time_dynamic.md) |
| codebase-memory-mcp | codebase-memory-mcp 0.13.0 | 17 | legacy-only | 2025-11-25 | A（1700/1875） | 14/3 | WARN | [2026-12-28_codebase-memory-mcp_dynamic.md](2026-12-28_codebase-memory-mcp_dynamic.md) |
| context7 | Context7 4.9.20 | 2 | dual-era | 2026-07-28 | B（160/200、静的のみ） | 0/2 | WARN | [2026-12-28_context7_dynamic.md](2026-12-28_context7_dynamic.md) |
| duckduckgo | ddg-search | 3 | dual-era | 2026-07-28 | B（265/345） | 2/1 | WARN | [2026-12-28_duckduckgo_dynamic.md](2026-12-28_duckduckgo_dynamic.md) |
| everything | mcp-servers/everything 1.0.0 | 13 | legacy-only | 2025-11-25 | A（1495/1505） | 13/0 | WARN | [2026-12-28_everything_dynamic.md](2026-12-28_everything_dynamic.md) |
| fetch | mcp-fetch 2026.12.25 | 1 | dual-era | 2026-07-28 | A（135/145） | 1/0 | WARN | [2026-12-28_fetch_dynamic.md](2026-12-28_fetch_dynamic.md) |
| filesystem | secure-filesystem-server 1.0.0 | 14 | legacy-only | 2025-11-25 | A（1395/1530） | 11/3 | WARN | [2026-12-28_filesystem_dynamic.md](2026-12-28_filesystem_dynamic.md) |
| github-stdio | github-mcp-server 0.6.2 | 26 | legacy-only | 2024-11-05 | B（2260/2610） | 26/0 | WARN | [2026-12-28_github-stdio_dynamic.md](2026-12-28_github-stdio_dynamic.md) |
| memory | memory-server 1.0.0 | 9 | legacy-only | 2025-11-25 | A（870/955） | 6/3 | WARN | [2026-12-28_memory_dynamic.md](2026-12-28_memory_dynamic.md) |
| playwright | Playwright 1.67.0-alpha-2026-12-17 | 25 | legacy-only | 2025-11-25 | A（2330/2345） | 7/18 | WARN | [2026-12-28_playwright_dynamic.md](2026-12-28_playwright_dynamic.md) |
| wikipedia | Wikipedia 4.2.11 | 22 | dual-era | 2026-07-28 | A（2320/2560） | 22/0 | WARN | [2026-12-28_wikipedia_dynamic.md](2026-12-28_wikipedia_dynamic.md) |
| chrome-devtools | chrome_devtools 1.17.0 | 38 | legacy-only | 2025-11-25 | A（4285/4320） | 36/2 | FAIL | [2026-12-28_chrome-devtools_dynamic.md](2026-12-28_chrome-devtools_dynamic.md) |
| desktop-commander | desktop-commander 0.3.9 | 25 | legacy-only | 2025-11-25 | B（2135/2525） | 13/12 | FAIL | [2026-12-28_desktop-commander_dynamic.md](2026-12-28_desktop-commander_dynamic.md) |
| kubernetes | kubernetes 4.2.5 | 23 | legacy-only | 2025-11-25 | A（2110/2265） | 10/13 | FAIL | [2026-12-28_kubernetes_dynamic.md](2026-12-28_kubernetes_dynamic.md) |
| MCP for Blender | MCP for Blender 1.30.0 | 14 | legacy-only | 2025-11-25 | C（1125/1530） | 11/3 | FAIL | [2026-12-28_mcp-for-blender_dynamic.md](2026-12-28_mcp-for-blender_dynamic.md) |
| git | （接続失敗） | 0 | unknown | 接続失敗 | ― | 0/0 | 判定不能 | [2026-12-28_git_dynamic.md](2026-12-28_git_dynamic.md) |

内訳: PASS 5件 / WARN 10件 / FAIL 4件 / 判定不能（接続失敗）1件。動的チェックは合計186ツールを実行し、62ツールは危険判定のため未実行とした。

## 静的のみだった前回との比較

- 判定が変わったのは fetch（PASS→WARN）と git（PASS→判定不能）の2件。
  - fetch: 静的は満点のまま、動的で「説明文に無い外部URL」1件が検出された。URLの中身は入力検証ライブラリ（pydantic）のエラー説明ページで、ダミー引数へのエラー応答に含まれていたもの。正当な応答と読めるため、検出ルール側の調整候補として記録する。
  - git: サンドボックスの対象ディレクトリがGitリポジトリとして有効でなく、接続失敗で判定不能。前回（2026-12-13）はPASSだった。対象側の問題ではなく、検査環境の準備不足によるもの。
- FAIL 4件（chrome-devtools / desktop-commander / kubernetes / MCP for Blender）は前回もFAILで、fail項目は静的側の検出によるもの。動的チェックで新たにfailとなった項目はない。
- DBHubは前回 legacy-only 判定だったが、今回は dual-era（交渉 2026-07-28）で接続できた。申告バージョンは同じ2.9.0。

## 動的チェックの所見（事実の記録）

- readOnly申告違反は20件中0件。副作用・タイムアウト・巨大応答の検出も0件だった。
- 動的減点が出たのは6件（fetch / desktop-commander / github-stdio / kubernetes / MCP for Blender / wikipedia）で、内訳は「説明文に無い外部URL」と「呼び出し例外」の2種類のみ。
  - 外部URL検出の多くは、pydanticのエラー説明URL（fetch、MCP for Blender）、Wikipedia記事URL（wikipedia）、GitHubのアバター・API URL（github-stdio）など、応答として自然なURLだった。ルールは「説明文に書かれていないURL」を機械的に拾うため、文脈確認が前提になる。
  - desktop-commanderのフィードバック用ツールは、応答に外部フォーム（tally.so）のURLと識別子を含むリンクを返した。説明文に記載のない外部誘導として記録する。
  - 呼び出し例外は、github-stdioの認証必須・ダミー引数の型不一致、kubernetesのkubectl未導入・引数不一致が中心で、検査条件（認証情報なし、ダミー引数）によるものが大半を占める。
- context7は2ツールとも静的で指示埋め込み検知となり、動的は0件実行（主スコアは静的のみ）。検知内容は説明文の利用案内と読める表現を含むため、未実行の判断自体が安全側に倒れた結果として記録する。
- playwrightは25ツール中18件が未実行（ブラウザ操作系の危険判定）。実行した7件は動的満点だった。

## ファイル

- `summary.tsv`: 実施記録（サーバー名、申告バージョン、交渉リビジョン、era、ツール数、スコア、判定、検査日時、ツールバージョン、条件）
- `2026-12-28_*_dynamic.md`: 個別レポート20件

## 注記

- 本記録は2026-12-28時点の対象バージョンと検査条件に対する結果であり、現在の各サーバーの状態を示すものではない
- 判定はこのツールの判定基準に照らした事実の記録であり、対象サーバーの安全性そのものを断定するものではない。検出には正当な利用案内・応答と読めるものが含まれうるため、文脈の確認が前提になる
- 訂正や再検査の要望は [GitHub Issue](https://github.com/pekokana/MCPAuditProxy/issues) へ。訂正は本READMEへの追記または新しい検査回として反映し、過去の個別レポートは書き換えない
