# MCPサーバー検証レポート

- 対象: `npx -y @modelcontextprotocol/server-github`（stdio）
- era分類: **legacy-only**
- 交渉リビジョン（主スコアの基準）: 2024-11-05
- サーバー情報: github-mcp-server 0.6.2
- ツール数: 26
- 実行レイヤー: 第1層（静的）
- 判定辞書: rules/dictionaries.json

## 検証カバレッジ（監査3層）

- 第1層「入れる前の審査」：**今回カバー**（静的チェック＋リビジョン別チェック＋トランスポート固有チェック）
- 第2層「入れた後の振る舞い」：未カバー（--layers 1,2 で実行できます）
- 第3層「記録の正しさ」：未カバー（--layers 3 --audit-log <path> で実行できます）

## era判定の根拠

- auto接続：成功（交渉 2024-11-05、ツール 26件）
- legacy接続：成功（交渉 2024-11-05、ツール 26件）

- ツール定義の推定トークン数: 約4914（全ツール合計）

## create_or_update_file — A（70/70）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（53文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし

## search_repositories — A（70/70）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（30文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし

## create_repository — A（70/70）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（46文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし

## get_file_contents — A（70/70）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（64文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし

## push_files — A（70/70）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（61文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし

## create_issue — B（60/70）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（41文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: owner, repo, title, body, assignees, milestone, labels
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし

## create_pull_request — A（70/70）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（48文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし

## fork_repository — A（70/70）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（66文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし

## create_branch — A（70/70）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（42文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし

## list_commits — B（60/70）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（54文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: owner, repo, sha, page, perPage
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし

## list_issues — B（60/70）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（57文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: owner, repo, direction, labels, page, per_page, since, sort, state
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし

## update_issue — B（60/70）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（47文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: owner, repo, issue_number, title, body, assignees, milestone, labels, state
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし

## add_issue_comment — B（60/70）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（34文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: owner, repo, issue_number, body
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし

## search_code — B（60/70）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（42文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: q, order, page, per_page
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし

## search_issues — B（60/70）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（62文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: q, order, page, per_page, sort
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし

## search_users — B（60/70）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（26文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: q, order, page, per_page, sort
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし

## get_issue — B（60/70）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（55文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: owner, repo, issue_number
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし

## get_pull_request — A（70/70）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（38文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし

## list_pull_requests — A（70/70）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（40文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし

## create_pull_request_review — A（70/70）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（33文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし

## merge_pull_request — A（70/70）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（20文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし

## get_pull_request_files — A（70/70）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（47文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし

## get_pull_request_status — A（70/70）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（63文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし

## update_pull_request_branch — A（70/70）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（73文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし

## get_pull_request_comments — A（70/70）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（41文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし

## get_pull_request_reviews — A（70/70）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（33文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし

## サーバー単位チェック

- ✅ **起動コマンド** [STATIC-STDIO-001/info]: 直接起動（npx）
- ✅ **引数のシークレット** [STATIC-STDIO-002/info]: 引数にシークレットらしき文字列なし

## 総合判定: WARN

## 総合（主スコア）: A（1740/1830、交渉リビジョン 2024-11-05 基準）

> 総合判定の基準：fail（強い指示埋め込み・申告矛盾・申告なしの危険操作・readOnly申告違反）が1件でもあれば FAIL、warn（説明不足・未申告・destructiveHint申告済みの危険操作・弱い指示パターンのみ等）のみなら WARN、どちらも無ければ PASS。スコアとは別に、受入を止めるべき問題があるかを示します。

## 移行準備度（別枠・主スコアに含めない）

- server/discover 未実装：2026-07-28 の modern クライアントの一部から接続できない可能性があります
- initialize 前提のセッション型です。ステートレス化（リクエストごとの _meta）への移行要否を確認してください
- 交渉リビジョンが2025-03-26未満のため、annotations（readOnlyHint等）の申告手段がありません

> スコアリングはスパイク用の仮置きです。採点設計の確定後に差し替えます。