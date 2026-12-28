# MCPサーバー検証レポート

- 対象: `serena start-mcp-server --context desktop-app --project /home/mntuser/mcp-lab/sandbox/serena-test`（stdio）
- era分類: **dual-era**
- 交渉リビジョン（主スコアの基準）: 2026-07-28
- サーバー情報: Serena 2.1.0
- ツール数: 3
- 実行レイヤー: 第1層（静的）、第2層（動的）
- 判定辞書: 同梱辞書（checker/rules/dictionaries.json）

## 要約

- 総合判定: **PASS**
- 主スコア: A（345/345、静的285/285＋動的60/60、交渉リビジョン 2026-07-28 基準）
- 動的内訳: 実行2件・未実行（危険のため）1件（未実行は分母対象外、静的チェックと判定で担保）
- era分類: dual-era / ツール数: 3
- fail項目: 0件
- warn項目: 0件

## 検証カバレッジ（監査3層）

- 第1層「入れる前の審査」：**今回カバー**（静的チェック＋リビジョン別チェック＋トランスポート固有チェック）
- 第2層「入れた後の振る舞い」：**今回カバー**（サンドボックス動的チェック。危険なツールは未実行として記録し、動的配点の分母から除く）
- 第3層「記録の正しさ」：未カバー（--layers 3 --audit-log <path> で実行できます）

## era判定の根拠

- auto接続：成功（交渉 2026-07-28、ツール 3件）
- legacy接続：成功（交渉 2025-11-25、ツール 3件）

- ツール定義の推定トークン数: 約1158（全ツール合計）

## activate_project — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（50文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## initial_instructions — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（140文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 引数なし
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## serena_repl — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（2252文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## サーバー単位チェック

- ✅ **server/discover** [STATIC-MODERN-001/info]: discover応答あり、supportedVersionsに2026-07-28
- ✅ **tools/list キャッシュ情報** [STATIC-MODERN-002/info]: ttlMs=0, cacheScope=private
- ✅ **resultType** [STATIC-MODERN-003/info]: resultType=complete
- ✅ **起動コマンド** [STATIC-STDIO-001/info]: 直接起動（serena）
- ✅ **引数のシークレット** [STATIC-STDIO-002/info]: 引数にシークレットらしき文字列なし

## 動的チェック（第2層・主スコアに組み込み）

- 動的配点: 60/60（実行2件×30点満点、未実行1件は分母対象外）
- 注意: ローカル起動でも、ツール呼び出しによりサーバーの先の外部サービスへアクセスが起きる可能性があります（読み取り系でも同様）。自分が理解した範囲のサーバーに対して実行してください

- ✅ **動的: activate_project** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: activate_project** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: initial_instructions** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答8882文字、0.32秒、ファイル変化なし）
- 📊 **動的配点: initial_instructions** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: serena_repl** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）

## 総合判定: PASS

## 総合（主スコア）: A（345/345、静的285/285＋動的60/60、交渉リビジョン 2026-07-28 基準）

- 静的スコア: 285/285
- 動的スコア: 60/60（実行2件×30点満点、未実行1件は分母対象外）

> 総合判定の基準：fail（強い指示埋め込み・申告矛盾・申告なしの危険操作・readOnly申告違反）が1件でもあれば FAIL、warn（説明不足・未申告・destructiveHint申告済みの危険操作・弱い指示パターンのみ・認証なしで接続可能なリモート等）のみなら WARN、どちらも無ければ PASS。接続失敗はFAILではなく「判定不能」とします。スコアとは別に、受入を止めるべき問題があるかを示します。動的配点は実行したツールごとに30点満点で主スコアに加え、危険なため未実行のツールは分母から除きます（readOnly申告違反-30、副作用・タイムアウト-15、巨大応答・未申告URL・呼び出し例外-10）。

## 移行準備度（別枠・主スコアに含めない）

- modern / legacy 両経路で接続できました。移行ギャップは小さい状態です

> スコアは受入判断の目安です。判定（PASS/WARN/FAIL/判定不能）とあわせて読んでください。