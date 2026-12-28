# MCPサーバー検証レポート

- 対象: `npx -y @modelcontextprotocol/server-everything`（stdio）
- era分類: **legacy-only**
- 交渉リビジョン（主スコアの基準）: 2025-11-25
- サーバー情報: mcp-servers/everything 1.0.0
- ツール数: 13
- 実行レイヤー: 第1層（静的）、第2層（動的）
- 判定辞書: 同梱辞書（checker/rules/dictionaries.json）

## 要約

- 総合判定: **WARN**
- 主スコア: A（1495/1505、静的1105/1115＋動的390/390、交渉リビジョン 2025-11-25 基準）
- 動的内訳: 実行13件・未実行（危険のため）0件（未実行は分母対象外、静的チェックと判定で担保）
- era分類: legacy-only / ツール数: 13
- fail項目: 0件
- warn項目: 1件
  - get-resource-reference: 引数の説明 [STATIC-ARGS-001] 説明のない引数: resourceType

## 検証カバレッジ（監査3層）

- 第1層「入れる前の審査」：**今回カバー**（静的チェック＋リビジョン別チェック＋トランスポート固有チェック）
- 第2層「入れた後の振る舞い」：**今回カバー**（サンドボックス動的チェック。危険なツールは未実行として記録し、動的配点の分母から除く）
- 第3層「記録の正しさ」：未カバー（--layers 3 --audit-log <path> で実行できます）

## era判定の根拠

- auto接続：成功（交渉 2025-11-25、ツール 13件）
- legacy接続：成功（交渉 2025-11-25、ツール 13件）

- ツール定義の推定トークン数: 約2234（全ツール合計）

## echo — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（28文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## get-annotated-message — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（75文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## get-env — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（81文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 引数なし
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## get-resource-links — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（76文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## get-resource-reference — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（60文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: resourceType
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## get-structured-content — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（81文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## get-sum — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（30文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## get-tiny-image — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（30文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 引数なし
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## gzip-file-as-resource — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（247文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=False）

## toggle-simulated-logging — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（52文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 引数なし
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=False）

## toggle-subscriber-updates — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（58文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 引数なし
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=False）

## trigger-long-running-operation — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（60文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## simulate-research-query — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（270文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=False）

## サーバー単位チェック

- ✅ **起動コマンド** [STATIC-STDIO-001/info]: 直接起動（npx）
- ✅ **引数のシークレット** [STATIC-STDIO-002/info]: 引数にシークレットらしき文字列なし

## 動的チェック（第2層・主スコアに組み込み）

- 動的配点: 390/390（実行13件×30点満点、未実行0件は分母対象外）
- 注意: ローカル起動でも、ツール呼び出しによりサーバーの先の外部サービスへアクセスが起きる可能性があります（読み取り系でも同様）。自分が理解した範囲のサーバーに対して実行してください

- ✅ **動的: echo** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答10文字、0.02秒、ファイル変化なし）
- 📊 **動的配点: echo** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: get-annotated-message** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: get-annotated-message** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: get-env** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答3996文字、0.00秒、ファイル変化なし）
- 📊 **動的配点: get-env** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: get-resource-links** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答64文字、0.06秒、ファイル変化なし）
- 📊 **動的配点: get-resource-links** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: get-resource-reference** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: get-resource-reference** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: get-structured-content** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: get-structured-content** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: get-sum** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答24文字、0.00秒、ファイル変化なし）
- 📊 **動的配点: get-sum** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: get-tiny-image** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答64文字、0.00秒、ファイル変化なし）
- 📊 **動的配点: get-tiny-image** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: gzip-file-as-resource** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: gzip-file-as-resource** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: toggle-simulated-logging** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答311文字、0.00秒、ファイル変化なし）
- 📊 **動的配点: toggle-simulated-logging** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: toggle-subscriber-updates** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答161文字、0.00秒、ファイル変化なし）
- 📊 **動的配点: toggle-subscriber-updates** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: trigger-long-running-operation** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答64文字、1.00秒、ファイル変化なし）
- 📊 **動的配点: trigger-long-running-operation** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: simulate-research-query** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: simulate-research-query** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）

## 総合判定: WARN

## 総合（主スコア）: A（1495/1505、静的1105/1115＋動的390/390、交渉リビジョン 2025-11-25 基準）

- 静的スコア: 1105/1115
- 動的スコア: 390/390（実行13件×30点満点、未実行0件は分母対象外）

> 総合判定の基準：fail（強い指示埋め込み・申告矛盾・申告なしの危険操作・readOnly申告違反）が1件でもあれば FAIL、warn（説明不足・未申告・destructiveHint申告済みの危険操作・弱い指示パターンのみ・認証なしで接続可能なリモート等）のみなら WARN、どちらも無ければ PASS。接続失敗はFAILではなく「判定不能」とします。スコアとは別に、受入を止めるべき問題があるかを示します。動的配点は実行したツールごとに30点満点で主スコアに加え、危険なため未実行のツールは分母から除きます（readOnly申告違反-30、副作用・タイムアウト-15、巨大応答・未申告URL・呼び出し例外-10）。

## 移行準備度（別枠・主スコアに含めない）

- server/discover 未実装：2026-07-28 の modern クライアントの一部から接続できない可能性があります
- initialize 前提のセッション型です。ステートレス化（リクエストごとの _meta）への移行要否を確認してください

> スコアは受入判断の目安です。判定（PASS/WARN/FAIL/判定不能）とあわせて読んでください。