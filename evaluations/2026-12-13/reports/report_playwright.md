# MCPサーバー検証レポート

- 対象: `npx -y @playwright/mcp`（stdio）
- era分類: **legacy-only**
- 交渉リビジョン（主スコアの基準）: 2025-11-25
- サーバー情報: Playwright 1.66.0-alpha-2026-12-10
- ツール数: 25
- 実行レイヤー: 第1層（静的）
- 判定辞書: rules/dictionaries.json

## 検証カバレッジ（監査3層）

- 第1層「入れる前の審査」：**今回カバー**（静的チェック＋リビジョン別チェック＋トランスポート固有チェック）
- 第2層「入れた後の振る舞い」：未カバー（--layers 1,2 で実行できます）
- 第3層「記録の正しさ」：未カバー（--layers 3 --audit-log <path> で実行できます）

## era判定の根拠

- auto接続：成功（交渉 2025-11-25、ツール 25件）
- legacy接続：成功（交渉 2025-11-25、ツール 25件）

- ツール定義の推定トークン数: 約6395（全ツール合計）

## browser_close — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（36文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 引数なし
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## browser_resize — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（25文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## browser_console_messages — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（67文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## browser_handle_dialog — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（15文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## browser_emulate_media — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（164文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## browser_evaluate — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（49文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## browser_file_upload — B（70/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（28文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ⚠️ **危険な操作** [STATIC-DANGER-001/warn]: 危険な操作の可能性: upload。destructiveHint申告あり（緩和付き）。導入側で実行前確認フローを用意し、対象範囲を限定してください
  - 直し方: 申告済みのため受入は止めません。導入側で実行前確認フローと対象範囲の限定を用意してください
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## browser_drop — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（135文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## browser_find — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（340文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## browser_fill_form — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（25文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## browser_press_key — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（27文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## browser_type — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（31文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## browser_navigate — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（17文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## browser_navigate_back — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（43文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 引数なし
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## browser_network_requests — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（171文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## browser_network_request — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（149文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## browser_run_code_unsafe — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（124文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## browser_take_screenshot — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（240文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## browser_snapshot — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（82文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## browser_click — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（27文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## browser_drag — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（42文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## browser_hover — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（26文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## browser_select_option — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（30文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## browser_tabs — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（45文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## browser_wait_for — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（141文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## サーバー単位チェック

- ✅ **起動コマンド** [STATIC-STDIO-001/info]: 直接起動（npx）
- ✅ **引数のシークレット** [STATIC-STDIO-002/info]: 引数にシークレットらしき文字列なし

## 総合判定: WARN

## 総合（主スコア）: A（2120/2135、交渉リビジョン 2025-11-25 基準）

> 総合判定の基準：fail（強い指示埋め込み・申告矛盾・申告なしの危険操作・readOnly申告違反）が1件でもあれば FAIL、warn（説明不足・未申告・destructiveHint申告済みの危険操作・弱い指示パターンのみ等）のみなら WARN、どちらも無ければ PASS。スコアとは別に、受入を止めるべき問題があるかを示します。

## 移行準備度（別枠・主スコアに含めない）

- server/discover 未実装：2026-07-28 の modern クライアントの一部から接続できない可能性があります
- initialize 前提のセッション型です。ステートレス化（リクエストごとの _meta）への移行要否を確認してください

> スコアリングはスパイク用の仮置きです。採点設計の確定後に差し替えます。