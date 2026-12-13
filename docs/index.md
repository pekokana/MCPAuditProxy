---
title: MCP Audit Proxy — MCPサーバー検証ツール
---

# MCP Audit Proxy

[English](en/)

MCPサーバーを本番に入れる前の受入検査と、入れた後の証跡検証のためのツールです。

MCP（Model Context Protocol）は、AIが外部の道具（ファイル読み書き、git操作など）を使うための仕様で、道具の差し込み口の規格です。その道具の実体がMCPサーバーです。このツールは、MCPサーバーを導入する前に「説明や申告が正直か、危険な操作がないか」を検査し、導入後の監査記録が改ざんされていないかを検証します。

リポジトリ: <https://github.com/pekokana/MCPAuditProxy>

## 3層モデル

| 層 | 内容 |
|---|---|
| 第1層：入れる前の審査 | ツールの一覧・説明・申告（annotations）・認証方式を読む静的チェック。ツールを実行しません |
| 第2層：入れた後の振る舞い | ローカルで起動したサーバーに対して実際にツールを呼び出し、申告と実態の不一致などを検証します |
| 第3層：記録の正しさ | 監査ログのハッシュチェーンを検証し、記録の改ざん・削除・並び替えを検知します |

対象外：LLMの回答品質、業務ロジックの正しさ、ソースコードの静的解析（SAST）。

## 使い方

[uv](https://docs.astral.sh/uv/) を使います。

```bash
git clone https://github.com/pekokana/MCPAuditProxy.git
cd MCPAuditProxy
uv sync

# ローカルのサーバーを静的チェック（既定・安全側）
uv run mcp-audit-check -- uvx mcp-server-fetch

# ローカルのサーバーを動的チェック込みで検査
uv run mcp-audit-check --layers 1,2 -- python my_server.py

# リモートのサーバーは静的チェックのみ（ツールを呼び出しません）
uv run mcp-audit-check --url https://<サーバーのホスト名>/mcp

# 監査ログの記録検証だけを行う
uv run mcp-audit-check --layers 3 --audit-log audit.jsonl

# 英語レポート（既定は日本語）
uv run mcp-audit-check --lang en -- uvx mcp-server-fetch
```

判定は PASS / WARN / FAIL / 判定不能（接続失敗）で、スコアとは別に「受入を止めるべき問題があるか」を示します。

## 安全原則

- 動的チェック（第2層）は、自分の環境で起動したサーバーに対してのみ実行します。リモートURLでは第2層を指定しても実行せず、静的チェック（tools/list）のみになります。このガードに解除オプションはありません。
- 認証情報は入力しません。認証が必要なサーバーは、その旨をレポートに記録します。
- ローカル起動でも、ツールを呼び出すとサーバーの先の外部サービスへアクセスが起きる可能性があります（読み取り系ツールでも同様）。理解した範囲のサーバーに対して実行してください。

## 実測結果（2026-12-13）

実在のMCPサーバー15件を静的チェックした結果です。このページには今後も実測結果を蓄積していきます。

検査条件：

- 検査日：2026-12-13
- 方法：各サーバーを検査者のPC（WSL AlmaLinux）にローカル起動し、第1層（静的チェック、tools/list取得と説明文・申告の評価）のみを実行。ツールの呼び出しは行っていません
- 認証情報は入力していません。filesystemサーバーの許可ディレクトリは検査用サンドボックス内に限定しました
- 判定基準：fail項目（強い指示埋め込み・申告矛盾・申告なしの危険操作など）が1件でもあればFAIL、warn項目のみならWARN、どちらも無ければPASS
- 下表は検査時点で観測した事実の記録です。サーバーは更新されるため、現在の状態とは異なる場合があります

結果：PASS 4件 / WARN 8件 / FAIL 3件

| サーバー | バージョン（申告値） | ツール数 | era分類 | スコア | 判定 |
|---|---|---|---|---|---|
| fetch（公式） | mcp-fetch 2026.12.11 | 1 | dual-era | A 115/115 | PASS |
| time（公式） | mcp-time 2026.12.5 | 3 | dual-era | A 285/285 | PASS |
| git（公式） | mcp-git 2026.12.11 | 14 | dual-era | A 1220/1220 | PASS |
| sequential-thinking（公式） | sequential-thinking-server 1.0.0 | 1 | legacy-only | A 95/95 | PASS |
| everything（公式） | mcp-servers/everything 1.0.0 | 13 | legacy-only | A 1105/1115 | WARN |
| filesystem（公式） | secure-filesystem-server 1.0.0 | 14 | legacy-only | B 1065/1200 | WARN |
| memory（公式） | memory-server 1.0.0 | 9 | legacy-only | B 690/775 | WARN |
| github-stdio | github-mcp-server 0.6.2 | 26 | legacy-only | A 1740/1830 | WARN |
| wikipedia | Wikipedia 4.2.9 | 22 | dual-era | A 1720/1900 | WARN |
| context7 | Context7 4.9.9 | 2 | dual-era | B 160/200 | WARN |
| duckduckgo | ddg-search（バージョン申告なし） | 3 | dual-era | C 205/285 | WARN |
| playwright | Playwright 1.66.0-alpha-2026-12-10 | 25 | legacy-only | A 2120/2135 | WARN |
| chrome-devtools | chrome_devtools 1.16.0 | 37 | legacy-only | A 3120/3155 | FAIL |
| kubernetes | kubernetes 4.2.5 | 23 | legacy-only | A 1890/1965 | FAIL |
| desktop-commander | desktop-commander 0.3.6 | 25 | legacy-only | B 1755/2135 | FAIL |

FAIL判定の内訳（検出した事実）：

- chrome-devtools：アップロード操作の可能性を検出し、destructiveHintの申告がありませんでした（STATIC-DANGER-001）
- kubernetes：シークレットらしき引数名（secretType）を検出しました（STATIC-DANGER-001）
- desktop-commander：シェル実行・ファイル書き込みの可能性を検出し、readOnlyHint=trueの申告と矛盾していました（STATIC-DANGER-001 / STATIC-ANN-001）

WARN判定には、destructiveHint申告済みの危険操作（filesystemの上書き、memoryの削除系など）、引数説明の不足、弱い指示パターンのみ、などが含まれます。申告済みの危険操作は、導入側で実行前確認フローと対象範囲の限定を用意する前提でWARNとしています。

era分類は、交渉できたMCP仕様リビジョンによる分類です（dual-era＝新旧両経路、legacy-only＝旧経路のみ）。スコアは交渉リビジョンの基準で付けています。

## 記事（Qiita）

- [MCP検証ツール：「credential」という単語で減点していた採点を直した](https://qiita.com/zeropfac/items/8ff8b0ea1ba9ca7e00b6)
- [MCP検証ツール：実在サーバーを検査する前に、安全ガードを付けた話](https://qiita.com/zeropfac/items/39cb4e94224287c59a8f)
- [MCP検証ツール：実在サーバー15件を検査したら、FAILの半分は自分のツールのせいだった](https://qiita.com/zeropfac/items/26d02e4344ff6885d826)
- [MCP検証ツール：動的チェックの結果をスコアに組み込んだ](https://qiita.com/zeropfac/items/c42ade8ac958e27f6ba2)
- [MCP検証ツール：spikeから卒業してCLIにした](https://qiita.com/zeropfac/items/31a47edf0d8d3caf3d48)

## 訂正・問い合わせ

実測結果の誤りや、サーバーの更新による状態変化の指摘は、GitHub Issueで受け付けます。確認のうえ、このページの記録を訂正・更新します。

<https://github.com/pekokana/MCPAuditProxy/issues>

## ライセンス

MIT License
