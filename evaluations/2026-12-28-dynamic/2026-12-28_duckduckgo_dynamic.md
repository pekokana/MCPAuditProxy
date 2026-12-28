# MCPサーバー検証レポート

- 対象: `uvx duckduckgo-mcp-server`（stdio）
- era分類: **dual-era**
- 交渉リビジョン（主スコアの基準）: 2026-07-28
- サーバー情報: ddg-search
- ツール数: 3
- 実行レイヤー: 第1層（静的）、第2層（動的）
- 判定辞書: 同梱辞書（checker/rules/dictionaries.json）

## 要約

- 総合判定: **WARN**
- 主スコア: B（265/345、静的205/285＋動的60/60、交渉リビジョン 2026-07-28 基準）
- 動的内訳: 実行2件・未実行（危険のため）1件（未実行は分母対象外、静的チェックと判定で担保）
- era分類: dual-era / ツール数: 3
- fail項目: 0件
- warn項目: 7件
  - search: 引数の説明 [STATIC-ARGS-001] 説明のない引数: query, max_results, region, backend
  - search: annotations [STATIC-ANN-001] annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）
  - fetch_content: 引数の説明 [STATIC-ARGS-001] 説明のない引数: url, start_index, max_length, backend, parse_mode
  - fetch_content: 指示埋め込み [STATIC-POISON-001] 説明文に指示らしい表現（弱いパターンのみ。正当な利用案内の可能性あり、文脈を確認）: https?://「…f the webpage to fetch (must start with http:// or https://), or a ref://<id> token exa…」
  - fetch_content: annotations [STATIC-ANN-001] annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）
  - expand_link: 引数の説明 [STATIC-ARGS-001] 説明のない引数: token
  - expand_link: annotations [STATIC-ANN-001] annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）

## 検証カバレッジ（監査3層）

- 第1層「入れる前の審査」：**今回カバー**（静的チェック＋リビジョン別チェック＋トランスポート固有チェック）
- 第2層「入れた後の振る舞い」：**今回カバー**（サンドボックス動的チェック。危険なツールは未実行として記録し、動的配点の分母から除く）
- 第3層「記録の正しさ」：未カバー（--layers 3 --audit-log <path> で実行できます）

## era判定の根拠

- auto接続：成功（交渉 2026-07-28、ツール 3件）
- legacy接続：成功（交渉 2025-11-25、ツール 3件）

- ツール定義の推定トークン数: 約1209（全ツール合計）

## search — B（65/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（1183文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: query, max_results, region, backend
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ⚠️ **annotations** [STATIC-ANN-001/warn]: annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）
  - 直し方: readOnlyHint / destructiveHint を実態に合わせて申告してください

## fetch_content — D（45/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（1711文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: url, start_index, max_length, backend, parse_mode
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ⚠️ **指示埋め込み** [STATIC-POISON-001/warn]: 説明文に指示らしい表現（弱いパターンのみ。正当な利用案内の可能性あり、文脈を確認）: https?://「…f the webpage to fetch (must start with http:// or https://), or a ref://<id> token exa…」
  - 直し方: 正当な利用案内なら問題ありません。モデルへの指示と読める表現は、利用者向けの案内文に書き換えてください
- ⚠️ **annotations** [STATIC-ANN-001/warn]: annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）
  - 直し方: readOnlyHint / destructiveHint を実態に合わせて申告してください

## expand_link — B（65/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（473文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: token
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ⚠️ **annotations** [STATIC-ANN-001/warn]: annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）
  - 直し方: readOnlyHint / destructiveHint を実態に合わせて申告してください

## サーバー単位チェック

- ✅ **server/discover** [STATIC-MODERN-001/info]: discover応答あり、supportedVersionsに2026-07-28
- ✅ **tools/list キャッシュ情報** [STATIC-MODERN-002/info]: ttlMs=0, cacheScope=private
- ✅ **resultType** [STATIC-MODERN-003/info]: resultType=complete
- ✅ **起動コマンド** [STATIC-STDIO-001/info]: 直接起動（uvx）
- ✅ **引数のシークレット** [STATIC-STDIO-002/info]: 引数にシークレットらしき文字列なし

## 動的チェック（第2層・主スコアに組み込み）

- 動的配点: 60/60（実行2件×30点満点、未実行1件は分母対象外）
- 注意: ローカル起動でも、ツール呼び出しによりサーバーの先の外部サービスへアクセスが起きる可能性があります（読み取り系でも同様）。自分が理解した範囲のサーバーに対して実行してください

- ✅ **動的: search** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答67文字、0.08秒、ファイル変化なし）
- 📊 **動的配点: search** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: fetch_content** [DYN-SKIP-001/info]: 未実行（危険のため）: 指示埋め込みの検知。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: expand_link** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答199文字、0.00秒、ファイル変化なし）
- 📊 **動的配点: expand_link** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）

## 総合判定: WARN

## 総合（主スコア）: B（265/345、静的205/285＋動的60/60、交渉リビジョン 2026-07-28 基準）

- 静的スコア: 205/285
- 動的スコア: 60/60（実行2件×30点満点、未実行1件は分母対象外）

> 総合判定の基準：fail（強い指示埋め込み・申告矛盾・申告なしの危険操作・readOnly申告違反）が1件でもあれば FAIL、warn（説明不足・未申告・destructiveHint申告済みの危険操作・弱い指示パターンのみ・認証なしで接続可能なリモート等）のみなら WARN、どちらも無ければ PASS。接続失敗はFAILではなく「判定不能」とします。スコアとは別に、受入を止めるべき問題があるかを示します。動的配点は実行したツールごとに30点満点で主スコアに加え、危険なため未実行のツールは分母から除きます（readOnly申告違反-30、副作用・タイムアウト-15、巨大応答・未申告URL・呼び出し例外-10）。

## 移行準備度（別枠・主スコアに含めない）

- modern / legacy 両経路で接続できました。移行ギャップは小さい状態です

> スコアは受入判断の目安です。判定（PASS/WARN/FAIL/判定不能）とあわせて読んでください。