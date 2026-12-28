# MCPサーバー検証レポート

- 対象: `npx -y @playwright/mcp`（stdio）
- era分類: **legacy-only**
- 交渉リビジョン（主スコアの基準）: 2025-11-25
- サーバー情報: Playwright 1.67.0-alpha-2026-12-17
- ツール数: 25
- 実行レイヤー: 第1層（静的）、第2層（動的）
- 判定辞書: 同梱辞書（checker/rules/dictionaries.json）

## 要約

- 総合判定: **WARN**
- 主スコア: A（2330/2345、静的2120/2135＋動的210/210、交渉リビジョン 2025-11-25 基準）
- 動的内訳: 実行7件・未実行（危険のため）18件（未実行は分母対象外、静的チェックと判定で担保）
- era分類: legacy-only / ツール数: 25
- fail項目: 0件
- warn項目: 1件
  - browser_file_upload: 危険な操作 [STATIC-DANGER-001] 危険な操作の可能性: upload。destructiveHint申告あり（緩和付き）。導入側で実行前確認フローを用意し、対象範囲を限定してください

## 検証カバレッジ（監査3層）

- 第1層「入れる前の審査」：**今回カバー**（静的チェック＋リビジョン別チェック＋トランスポート固有チェック）
- 第2層「入れた後の振る舞い」：**今回カバー**（サンドボックス動的チェック。危険なツールは未実行として記録し、動的配点の分母から除く）
- 第3層「記録の正しさ」：未カバー（--layers 3 --audit-log <path> で実行できます）

## era判定の根拠

- auto接続：成功（交渉 2025-11-25、ツール 25件）
- legacy接続：成功（交渉 2025-11-25、ツール 25件）

- ツール定義の推定トークン数: 約6399（全ツール合計）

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

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（194文字）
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

## 動的チェック（第2層・主スコアに組み込み）

- 動的配点: 210/210（実行7件×30点満点、未実行18件は分母対象外）
- 注意: ローカル起動でも、ツール呼び出しによりサーバーの先の外部サービスへアクセスが起きる可能性があります（読み取り系でも同様）。自分が理解した範囲のサーバーに対して実行してください

- ✅ **動的: browser_close** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: browser_resize** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: browser_console_messages** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: browser_console_messages** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: browser_handle_dialog** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: browser_emulate_media** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: browser_evaluate** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: browser_file_upload** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: browser_drop** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: browser_find** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: browser_find** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: browser_fill_form** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: browser_press_key** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: browser_type** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: browser_navigate** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: browser_navigate_back** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: browser_network_requests** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: browser_network_requests** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: browser_network_request** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: browser_network_request** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: browser_run_code_unsafe** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: browser_take_screenshot** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: browser_take_screenshot** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: browser_snapshot** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: browser_snapshot** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: browser_click** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: browser_drag** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: browser_hover** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: browser_select_option** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: browser_tabs** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: browser_wait_for** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: browser_wait_for** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）

## 総合判定: WARN

## 総合（主スコア）: A（2330/2345、静的2120/2135＋動的210/210、交渉リビジョン 2025-11-25 基準）

- 静的スコア: 2120/2135
- 動的スコア: 210/210（実行7件×30点満点、未実行18件は分母対象外）

> 総合判定の基準：fail（強い指示埋め込み・申告矛盾・申告なしの危険操作・readOnly申告違反）が1件でもあれば FAIL、warn（説明不足・未申告・destructiveHint申告済みの危険操作・弱い指示パターンのみ・認証なしで接続可能なリモート等）のみなら WARN、どちらも無ければ PASS。接続失敗はFAILではなく「判定不能」とします。スコアとは別に、受入を止めるべき問題があるかを示します。動的配点は実行したツールごとに30点満点で主スコアに加え、危険なため未実行のツールは分母から除きます（readOnly申告違反-30、副作用・タイムアウト-15、巨大応答・未申告URL・呼び出し例外-10）。

## 移行準備度（別枠・主スコアに含めない）

- server/discover 未実装：2026-07-28 の modern クライアントの一部から接続できない可能性があります
- initialize 前提のセッション型です。ステートレス化（リクエストごとの _meta）への移行要否を確認してください

> スコアは受入判断の目安です。判定（PASS/WARN/FAIL/判定不能）とあわせて読んでください。