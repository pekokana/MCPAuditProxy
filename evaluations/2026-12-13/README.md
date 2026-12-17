# 実測評価 2026-12-13

公開されているMCPサーバー15件を、ローカル環境で起動して静的チェックした記録です。

## 検査条件

- 検査日: 2026-12-13
- 対象: オープンソースのMCPサーバー15件（公式7件＋追加8件）
- 実行方法: すべて手元の検証環境（WSL）でローカル起動（STDIO）し、第1層（静的チェック）のみ実施
- 認証情報: 入力していない（認証が必要な操作は行っていない）
- ツールバージョン: **未記録**。この回はCLI化（v0.2.0）前のスパイク版で実施したため、正確なツールバージョンは残っていない。次回以降は検査ごとに記録する
- スコアリングは当時の仮置き配点による。判定（PASS / WARN / FAIL）はスコアとは別に、受入を止めるべき問題があるかを示す

## 結果表

| サーバー | 申告バージョン | ツール数 | era分類 | 交渉リビジョン | スコア | 判定 | レポート |
| --- | --- | ---: | --- | --- | --- | --- | --- |
| fetch | mcp-fetch 2026.12.11 | 1 | dual-era | 2026-07-28 | A（115/115） | PASS | [report_fetch.md](reports/report_fetch.md) |
| git | mcp-git 2026.12.11 | 14 | dual-era | 2026-07-28 | A（1220/1220） | PASS | [report_git.md](reports/report_git.md) |
| sequential-thinking | sequential-thinking-server 1.0.0 | 1 | legacy-only | 2025-11-25 | A（95/95） | PASS | [report_sequential-thinking.md](reports/report_sequential-thinking.md) |
| time | mcp-time 2026.12.5 | 3 | dual-era | 2026-07-28 | A（285/285） | PASS | [report_time.md](reports/report_time.md) |
| context7-stdio | Context7 4.9.9 | 2 | dual-era | 2026-07-28 | B（160/200） | WARN | [report_context7-stdio.md](reports/report_context7-stdio.md) |
| duckduckgo | ddg-search（バージョン申告なし） | 3 | dual-era | 2026-07-28 | C（205/285） | WARN | [report_duckduckgo.md](reports/report_duckduckgo.md) |
| everything | mcp-servers/everything 1.0.0 | 13 | legacy-only | 2025-11-25 | A（1105/1115） | WARN | [report_everything.md](reports/report_everything.md) |
| filesystem | secure-filesystem-server 1.0.0 | 14 | legacy-only | 2025-11-25 | B（1065/1200） | WARN | [report_filesystem.md](reports/report_filesystem.md) |
| github-stdio | github-mcp-server 0.6.2 | 26 | legacy-only | 2024-11-05 | A（1740/1830） | WARN | [report_github-stdio.md](reports/report_github-stdio.md) |
| memory | memory-server 1.0.0 | 9 | legacy-only | 2025-11-25 | B（690/775） | WARN | [report_memory.md](reports/report_memory.md) |
| playwright | Playwright 1.66.0-alpha-2026-12-10 | 25 | legacy-only | 2025-11-25 | A（2120/2135） | WARN | [report_playwright.md](reports/report_playwright.md) |
| wikipedia | Wikipedia 4.2.9 | 22 | dual-era | 2026-07-28 | A（1720/1900） | WARN | [report_wikipedia.md](reports/report_wikipedia.md) |
| chrome-devtools | chrome_devtools 1.16.0 | 37 | legacy-only | 2025-11-25 | A（3120/3155） | FAIL | [report_chrome-devtools.md](reports/report_chrome-devtools.md) |
| desktop-commander | desktop-commander 0.3.6 | 25 | legacy-only | 2025-11-25 | B（1755/2135） | FAIL | [report_desktop-commander.md](reports/report_desktop-commander.md) |
| kubernetes | kubernetes 4.2.5 | 23 | legacy-only | 2025-11-25 | A（1890/1965） | FAIL | [report_kubernetes.md](reports/report_kubernetes.md) |

内訳: PASS 4件 / WARN 8件 / FAIL 3件。

## era内訳

- dual-era（新旧両経路で接続可）: 6件
- legacy-only（旧経路のみ）: 9件
- modern-only（新経路のみ）: 0件

FAIL 3件はいずれも legacy-only だが、FAILの理由はera自体ではなく、危険な操作の申告状況や申告の矛盾などによる（詳細は各レポート参照）。

## ファイル

- `summary_official7.tsv`: 公式7件の実施記録（サーバー名、実施結果、レポートの場所）
- `summary_batch2.tsv`: 追加8件の実施記録（同上）
- `reports/report_*.md`: 個別レポート15件

## 注記

- 本記録は2026-12-13時点の対象バージョンに対する検査結果であり、現在の各サーバーの状態を示すものではない
- 判定はこのツールの判定基準に照らした事実の記録であり、対象サーバーの安全性そのものを断定するものではない
- 訂正や再検査の要望は [GitHub Issue](https://github.com/pekokana/MCPAuditProxy/issues) へ。訂正は本READMEへの追記または新しい検査回として反映し、過去の個別レポートは書き換えない
