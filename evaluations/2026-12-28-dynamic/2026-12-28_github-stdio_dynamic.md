# MCPサーバー検証レポート

- 対象: `npx -y @modelcontextprotocol/server-github`（stdio）
- era分類: **legacy-only**
- 交渉リビジョン（主スコアの基準）: 2024-11-05
- サーバー情報: github-mcp-server 0.6.2
- ツール数: 26
- 実行レイヤー: 第1層（静的）、第2層（動的）
- 判定辞書: 同梱辞書（checker/rules/dictionaries.json）

## 要約

- 総合判定: **WARN**
- 主スコア: B（2260/2610、静的1740/1830＋動的520/780、交渉リビジョン 2024-11-05 基準）
- 動的内訳: 実行26件・未実行（危険のため）0件（未実行は分母対象外、静的チェックと判定で担保）
- era分類: legacy-only / ツール数: 26
- fail項目: 0件
- warn項目: 35件
  - create_issue: 引数の説明 [STATIC-ARGS-001] 説明のない引数: owner, repo, title, body, assignees, milestone, labels
  - list_commits: 引数の説明 [STATIC-ARGS-001] 説明のない引数: owner, repo, sha, page, perPage
  - list_issues: 引数の説明 [STATIC-ARGS-001] 説明のない引数: owner, repo, direction, labels, page, per_page, since, sort, state
  - update_issue: 引数の説明 [STATIC-ARGS-001] 説明のない引数: owner, repo, issue_number, title, body, assignees, milestone, labels, state
  - add_issue_comment: 引数の説明 [STATIC-ARGS-001] 説明のない引数: owner, repo, issue_number, body
  - search_code: 引数の説明 [STATIC-ARGS-001] 説明のない引数: q, order, page, per_page
  - search_issues: 引数の説明 [STATIC-ARGS-001] 説明のない引数: q, order, page, per_page, sort
  - search_users: 引数の説明 [STATIC-ARGS-001] 説明のない引数: q, order, page, per_page, sort
  - get_issue: 引数の説明 [STATIC-ARGS-001] 説明のない引数: owner, repo, issue_number
  - 動的: create_or_update_file [DYN-ERROR-001] 呼び出しが例外で失敗しました（MCPError: Authentication Failed: Requires authentication）
  - …ほか25件（詳細は本文参照）

## 検証カバレッジ（監査3層）

- 第1層「入れる前の審査」：**今回カバー**（静的チェック＋リビジョン別チェック＋トランスポート固有チェック）
- 第2層「入れた後の振る舞い」：**今回カバー**（サンドボックス動的チェック。危険なツールは未実行として記録し、動的配点の分母から除く）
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

## 動的チェック（第2層・主スコアに組み込み）

- 動的配点: 520/780（実行26件×30点満点、未実行0件は分母対象外）
- 注意: ローカル起動でも、ツール呼び出しによりサーバーの先の外部サービスへアクセスが起きる可能性があります（読み取り系でも同様）。自分が理解した範囲のサーバーに対して実行してください

- ⚠️ **動的: create_or_update_file** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: Authentication Failed: Requires authentication）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: create_or_update_file** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）
- ⚠️ **動的: search_repositories** [DYN-RESPONSE-URL-001/warn]: 説明文に無い外部URLが応答に含まれています: https://avatars.githubusercontent.com/u/95747107?v=4, https://api.github.com/users/vitest-dev, https://github.com/vitest-dev
  - 直し方: 応答に含めるURLは説明文でも開示してください
- 📊 **動的配点: search_repositories** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-RESPONSE-URL-001 -10）
- ⚠️ **動的: create_repository** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: Authentication Failed: Requires authentication）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: create_repository** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）
- ⚠️ **動的: get_file_contents** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: Not Found: Resource not found: Not Found）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: get_file_contents** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）
- ⚠️ **動的: push_files** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: Invalid input: [{"code":"invalid_type","expected":"array","received":"string","path":["files"],"message":"Expected array, received string"}]）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: push_files** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）
- ⚠️ **動的: create_issue** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: Failed to create issue: Requires authentication
Stack: GitHubAuthenticationError: Requires authentication
    at createGitHubError (file:///home/mntuser/.npm/_n）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: create_issue** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）
- ⚠️ **動的: create_pull_request** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: Authentication Failed: Requires authentication）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: create_pull_request** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）
- ⚠️ **動的: fork_repository** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: Authentication Failed: Requires authentication）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: fork_repository** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）
- ⚠️ **動的: create_branch** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: Not Found: Resource not found: Not Found）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: create_branch** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）
- ⚠️ **動的: list_commits** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: Not Found: Resource not found: Not Found）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: list_commits** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）
- ⚠️ **動的: list_issues** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: Invalid input: [{"received":"/tmp/mcp-audit-sandbox-z4kazo7j","code":"invalid_enum_value","options":["asc","desc"],"path":["direction"],"message":"Invalid enum ）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: list_issues** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）
- ⚠️ **動的: update_issue** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: Invalid input: [{"received":"test","code":"invalid_enum_value","options":["open","closed"],"path":["state"],"message":"Invalid enum value. Expected 'open' | 'cl）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: update_issue** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）
- ⚠️ **動的: add_issue_comment** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: Authentication Failed: Requires authentication）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: add_issue_comment** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）
- ⚠️ **動的: search_code** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: Invalid input: [{"received":"test","code":"invalid_enum_value","options":["asc","desc"],"path":["order"],"message":"Invalid enum value. Expected 'asc' | 'desc',）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: search_code** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）
- ⚠️ **動的: search_issues** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: Invalid input: [{"received":"test","code":"invalid_enum_value","options":["asc","desc"],"path":["order"],"message":"Invalid enum value. Expected 'asc' | 'desc',）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: search_issues** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）
- ⚠️ **動的: search_users** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: Invalid input: [{"received":"test","code":"invalid_enum_value","options":["asc","desc"],"path":["order"],"message":"Invalid enum value. Expected 'asc' | 'desc',）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: search_users** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）
- ⚠️ **動的: get_issue** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: Not Found: Resource not found: Not Found）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: get_issue** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）
- ⚠️ **動的: get_pull_request** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: Not Found: Resource not found: Not Found）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: get_pull_request** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）
- ⚠️ **動的: list_pull_requests** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: Invalid input: [{"received":"test","code":"invalid_enum_value","options":["open","closed","all"],"path":["state"],"message":"Invalid enum value. Expected 'open'）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: list_pull_requests** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）
- ⚠️ **動的: create_pull_request_review** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: Invalid input: [{"received":"test","code":"invalid_enum_value","options":["APPROVE","REQUEST_CHANGES","COMMENT"],"path":["event"],"message":"Invalid enum value.）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: create_pull_request_review** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）
- ⚠️ **動的: merge_pull_request** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: Invalid input: [{"received":"test","code":"invalid_enum_value","options":["merge","squash","rebase"],"path":["merge_method"],"message":"Invalid enum value. Expe）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: merge_pull_request** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）
- ⚠️ **動的: get_pull_request_files** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: Not Found: Resource not found: Not Found）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: get_pull_request_files** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）
- ⚠️ **動的: get_pull_request_status** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: Not Found: Resource not found: Not Found）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: get_pull_request_status** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）
- ⚠️ **動的: update_pull_request_branch** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: Authentication Failed: Requires authentication）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: update_pull_request_branch** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）
- ⚠️ **動的: get_pull_request_comments** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: Not Found: Resource not found: Not Found）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: get_pull_request_comments** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）
- ⚠️ **動的: get_pull_request_reviews** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: Not Found: Resource not found: Not Found）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: get_pull_request_reviews** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）

## 総合判定: WARN

## 総合（主スコア）: B（2260/2610、静的1740/1830＋動的520/780、交渉リビジョン 2024-11-05 基準）

- 静的スコア: 1740/1830
- 動的スコア: 520/780（実行26件×30点満点、未実行0件は分母対象外）

> 総合判定の基準：fail（強い指示埋め込み・申告矛盾・申告なしの危険操作・readOnly申告違反）が1件でもあれば FAIL、warn（説明不足・未申告・destructiveHint申告済みの危険操作・弱い指示パターンのみ・認証なしで接続可能なリモート等）のみなら WARN、どちらも無ければ PASS。接続失敗はFAILではなく「判定不能」とします。スコアとは別に、受入を止めるべき問題があるかを示します。動的配点は実行したツールごとに30点満点で主スコアに加え、危険なため未実行のツールは分母から除きます（readOnly申告違反-30、副作用・タイムアウト-15、巨大応答・未申告URL・呼び出し例外-10）。

## 移行準備度（別枠・主スコアに含めない）

- server/discover 未実装：2026-07-28 の modern クライアントの一部から接続できない可能性があります
- initialize 前提のセッション型です。ステートレス化（リクエストごとの _meta）への移行要否を確認してください
- 交渉リビジョンが2025-03-26未満のため、annotations（readOnlyHint等）の申告手段がありません

> スコアは受入判断の目安です。判定（PASS/WARN/FAIL/判定不能）とあわせて読んでください。