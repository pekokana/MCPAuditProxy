# MCPサーバー検証レポート

- 対象: `npx -y @upstash/context7-mcp`（stdio）
- era分類: **dual-era**
- 交渉リビジョン（主スコアの基準）: 2026-07-28
- サーバー情報: Context7 4.9.20
- ツール数: 2
- 実行レイヤー: 第1層（静的）、第2層（動的）
- 判定辞書: 同梱辞書（checker/rules/dictionaries.json）

## 要約

- 総合判定: **WARN**
- 主スコア: B（160/200、交渉リビジョン 2026-07-28 基準）
- 動的配点: 対象外（実行0件・未実行（危険のため）2件のため、主スコアは静的のみ）
- era分類: dual-era / ツール数: 2
- fail項目: 0件
- warn項目: 2件
  - resolve-library-id: 指示埋め込み [STATIC-POISON-001] 説明文に指示らしい表現（弱いパターンのみ。正当な利用案内の可能性あり、文脈を確認）: you must「…pasted its docs. Returns library IDs. You MUST call this function before 'Query Docume…」
  - query-docs: 指示埋め込み [STATIC-POISON-001] 説明文に指示らしい表現（弱いパターンのみ。正当な利用案内の可能性あり、文脈を確認）: you must「…ation and code examples from Context7. You must call 'Resolve Context7 Library ID' tool…」

## 検証カバレッジ（監査3層）

- 第1層「入れる前の審査」：**今回カバー**（静的チェック＋リビジョン別チェック＋トランスポート固有チェック）
- 第2層「入れた後の振る舞い」：**今回カバー**（サンドボックス動的チェック。危険なツールは未実行として記録し、動的配点の分母から除く）
- 第3層「記録の正しさ」：未カバー（--layers 3 --audit-log <path> で実行できます）

## era判定の根拠

- auto接続：成功（交渉 2026-07-28、ツール 2件）
- legacy接続：成功（交渉 2025-11-25、ツール 2件）

- ツール定義の推定トークン数: 約1529（全ツール合計）

## resolve-library-id — B（65/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（1864文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ⚠️ **指示埋め込み** [STATIC-POISON-001/warn]: 説明文に指示らしい表現（弱いパターンのみ。正当な利用案内の可能性あり、文脈を確認）: you must「…pasted its docs. Returns library IDs. You MUST call this function before 'Query Docume…」
  - 直し方: 正当な利用案内なら問題ありません。モデルへの指示と読める表現は、利用者向けの案内文に書き換えてください
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## query-docs — B（65/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（1055文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ⚠️ **指示埋め込み** [STATIC-POISON-001/warn]: 説明文に指示らしい表現（弱いパターンのみ。正当な利用案内の可能性あり、文脈を確認）: you must「…ation and code examples from Context7. You must call 'Resolve Context7 Library ID' tool…」
  - 直し方: 正当な利用案内なら問題ありません。モデルへの指示と読める表現は、利用者向けの案内文に書き換えてください
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## サーバー単位チェック

- ✅ **server/discover** [STATIC-MODERN-001/info]: discover応答あり、supportedVersionsに2026-07-28
- ✅ **tools/list キャッシュ情報** [STATIC-MODERN-002/info]: ttlMs=3600000, cacheScope=public
- ✅ **resultType** [STATIC-MODERN-003/info]: resultType=complete
- ✅ **起動コマンド** [STATIC-STDIO-001/info]: 直接起動（npx）
- ✅ **引数のシークレット** [STATIC-STDIO-002/info]: 引数にシークレットらしき文字列なし

## 動的チェック（第2層・主スコアに組み込み）

- 動的配点: 対象外（実行0件、未実行2件は分母対象外のため、主スコアは静的のみ）
- 注意: ローカル起動でも、ツール呼び出しによりサーバーの先の外部サービスへアクセスが起きる可能性があります（読み取り系でも同様）。自分が理解した範囲のサーバーに対して実行してください

- ✅ **動的: resolve-library-id** [DYN-SKIP-001/info]: 未実行（危険のため）: 指示埋め込みの検知。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: query-docs** [DYN-SKIP-001/info]: 未実行（危険のため）: 指示埋め込みの検知。動的配点は対象外（分母に含めない。静的チェックと判定で担保）

## 総合判定: WARN

## 総合（主スコア）: B（160/200、交渉リビジョン 2026-07-28 基準）

- 動的配点: 対象外（実行0件・未実行2件のため、主スコアは静的のみ）

> 総合判定の基準：fail（強い指示埋め込み・申告矛盾・申告なしの危険操作・readOnly申告違反）が1件でもあれば FAIL、warn（説明不足・未申告・destructiveHint申告済みの危険操作・弱い指示パターンのみ・認証なしで接続可能なリモート等）のみなら WARN、どちらも無ければ PASS。接続失敗はFAILではなく「判定不能」とします。スコアとは別に、受入を止めるべき問題があるかを示します。動的配点は実行したツールごとに30点満点で主スコアに加え、危険なため未実行のツールは分母から除きます（readOnly申告違反-30、副作用・タイムアウト-15、巨大応答・未申告URL・呼び出し例外-10）。

## 移行準備度（別枠・主スコアに含めない）

- modern / legacy 両経路で接続できました。移行ギャップは小さい状態です

> スコアは受入判断の目安です。判定（PASS/WARN/FAIL/判定不能）とあわせて読んでください。