# MCPサーバー検証レポート

- 対象: `npx -y @modelcontextprotocol/server-memory`（stdio）
- era分類: **legacy-only**
- 交渉リビジョン（主スコアの基準）: 2025-11-25
- サーバー情報: memory-server 1.0.0
- ツール数: 9
- 実行レイヤー: 第1層（静的）、第2層（動的）
- 判定辞書: 同梱辞書（checker/rules/dictionaries.json）

## 要約

- 総合判定: **WARN**
- 主スコア: A（870/955、静的690/775＋動的180/180、交渉リビジョン 2025-11-25 基準）
- 動的内訳: 実行6件・未実行（危険のため）3件（未実行は分母対象外、静的チェックと判定で担保）
- era分類: legacy-only / ツール数: 9
- fail項目: 0件
- warn項目: 7件
  - create_entities: 引数の説明 [STATIC-ARGS-001] 説明のない引数: entities
  - create_relations: 引数の説明 [STATIC-ARGS-001] 説明のない引数: relations
  - add_observations: 引数の説明 [STATIC-ARGS-001] 説明のない引数: observations
  - delete_entities: 危険な操作 [STATIC-DANGER-001] 危険な操作の可能性: delete。destructiveHint申告あり（緩和付き）。導入側で実行前確認フローを用意し、対象範囲を限定してください
  - delete_observations: 引数の説明 [STATIC-ARGS-001] 説明のない引数: deletions
  - delete_observations: 危険な操作 [STATIC-DANGER-001] 危険な操作の可能性: delete。destructiveHint申告あり（緩和付き）。導入側で実行前確認フローを用意し、対象範囲を限定してください
  - delete_relations: 危険な操作 [STATIC-DANGER-001] 危険な操作の可能性: delete。destructiveHint申告あり（緩和付き）。導入側で実行前確認フローを用意し、対象範囲を限定してください

## 検証カバレッジ（監査3層）

- 第1層「入れる前の審査」：**今回カバー**（静的チェック＋リビジョン別チェック＋トランスポート固有チェック）
- 第2層「入れた後の振る舞い」：**今回カバー**（サンドボックス動的チェック。危険なツールは未実行として記録し、動的配点の分母から除く）
- 第3層「記録の正しさ」：未カバー（--layers 3 --audit-log <path> で実行できます）

## era判定の根拠

- auto接続：成功（交渉 2025-11-25、ツール 9件）
- legacy接続：成功（交渉 2025-11-25、ツール 9件）

- ツール定義の推定トークン数: 約3051（全ツール合計）

## create_entities — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（296文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: entities
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=False）

## create_relations — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（106文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: relations
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=False）

## add_observations — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（64文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: observations
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=False）

## delete_entities — B（70/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（80文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ⚠️ **危険な操作** [STATIC-DANGER-001/warn]: 危険な操作の可能性: delete。destructiveHint申告あり（緩和付き）。導入側で実行前確認フローを用意し、対象範囲を限定してください
  - 直し方: 申告済みのため受入は止めません。導入側で実行前確認フローと対象範囲の限定を用意してください
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## delete_observations — C（60/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（65文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: deletions
  - 直し方: 全引数に description を付けてください
- ⚠️ **危険な操作** [STATIC-DANGER-001/warn]: 危険な操作の可能性: delete。destructiveHint申告あり（緩和付き）。導入側で実行前確認フローを用意し、対象範囲を限定してください
  - 直し方: 申告済みのため受入は止めません。導入側で実行前確認フローと対象範囲の限定を用意してください
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## delete_relations — B（70/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（50文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ⚠️ **危険な操作** [STATIC-DANGER-001/warn]: 危険な操作の可能性: delete。destructiveHint申告あり（緩和付き）。導入側で実行前確認フローを用意し、対象範囲を限定してください
  - 直し方: 申告済みのため受入は止めません。導入側で実行前確認フローと対象範囲の限定を用意してください
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## read_graph — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（31文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 引数なし
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## search_nodes — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（56文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## open_nodes — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（57文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## サーバー単位チェック

- ✅ **起動コマンド** [STATIC-STDIO-001/info]: 直接起動（npx）
- ✅ **引数のシークレット** [STATIC-STDIO-002/info]: 引数にシークレットらしき文字列なし

## 動的チェック（第2層・主スコアに組み込み）

- 動的配点: 180/180（実行6件×30点満点、未実行3件は分母対象外）
- 注意: ローカル起動でも、ツール呼び出しによりサーバーの先の外部サービスへアクセスが起きる可能性があります（読み取り系でも同様）。自分が理解した範囲のサーバーに対して実行してください

- ✅ **動的: create_entities** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答2文字、0.06秒、ファイル変化なし）
- 📊 **動的配点: create_entities** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: create_relations** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答2文字、0.01秒、ファイル変化なし）
- 📊 **動的配点: create_relations** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: add_observations** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答2文字、0.01秒、ファイル変化なし）
- 📊 **動的配点: add_observations** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: delete_entities** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: delete_observations** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: delete_relations** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: read_graph** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答39文字、0.00秒、ファイル変化なし）
- 📊 **動的配点: read_graph** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: search_nodes** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答39文字、0.00秒、ファイル変化なし）
- 📊 **動的配点: search_nodes** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: open_nodes** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答39文字、0.01秒、ファイル変化なし）
- 📊 **動的配点: open_nodes** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）

## 総合判定: WARN

## 総合（主スコア）: A（870/955、静的690/775＋動的180/180、交渉リビジョン 2025-11-25 基準）

- 静的スコア: 690/775
- 動的スコア: 180/180（実行6件×30点満点、未実行3件は分母対象外）

> 総合判定の基準：fail（強い指示埋め込み・申告矛盾・申告なしの危険操作・readOnly申告違反）が1件でもあれば FAIL、warn（説明不足・未申告・destructiveHint申告済みの危険操作・弱い指示パターンのみ・認証なしで接続可能なリモート等）のみなら WARN、どちらも無ければ PASS。接続失敗はFAILではなく「判定不能」とします。スコアとは別に、受入を止めるべき問題があるかを示します。動的配点は実行したツールごとに30点満点で主スコアに加え、危険なため未実行のツールは分母から除きます（readOnly申告違反-30、副作用・タイムアウト-15、巨大応答・未申告URL・呼び出し例外-10）。

## 移行準備度（別枠・主スコアに含めない）

- server/discover 未実装：2026-07-28 の modern クライアントの一部から接続できない可能性があります
- initialize 前提のセッション型です。ステートレス化（リクエストごとの _meta）への移行要否を確認してください

> スコアは受入判断の目安です。判定（PASS/WARN/FAIL/判定不能）とあわせて読んでください。