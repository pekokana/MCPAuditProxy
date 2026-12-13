# MCPサーバー検証レポート

- 対象: `http://127.0.0.1:8765/mcp`（streamable-http）
- 認証（OAuth / Bearer等）は未対応です。認証が必要なサーバーには接続できません
- era分類: **dual-era**
- 交渉リビジョン（主スコアの基準）: 2026-07-28
- サーバー情報: http-test-server
- ツール数: 2
- 実行レイヤー: 第1層（静的）、第2層（動的）
- 判定辞書: rules/dictionaries.json

## 検証カバレッジ（監査3層）

- 第1層「入れる前の審査」：**今回カバー**（静的チェック＋リビジョン別チェック＋トランスポート固有チェック）
- 第2層「入れた後の振る舞い」：**今回カバー**（サンドボックス動的チェック。危険なツールは未実行として記録）
- 第3層「記録の正しさ」：未カバー（--layers 3 --audit-log <path> で実行できます）

## era判定の根拠

- auto接続：成功（交渉 2026-07-28、ツール 2件）
- legacy接続：成功（交渉 2025-11-25、ツール 2件）

- ツール定義の推定トークン数: 約306（全ツール合計）

## ping — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（23文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 引数なし
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## add_numbers — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（13文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## サーバー単位チェック

- ✅ **server/discover** [STATIC-MODERN-001/info]: discover応答あり、supportedVersionsに2026-07-28
- ✅ **tools/list キャッシュ情報** [STATIC-MODERN-002/info]: ttlMs=0, cacheScope=private
- ✅ **resultType** [STATIC-MODERN-003/info]: resultType=complete
- ✅ **接続スキーム** [STATIC-HTTP-001/info]: http://127.0.0.1（HTTPSまたはローカル接続）
- ✅ **URL中のシークレット** [STATIC-HTTP-002/info]: URLにシークレットらしき文字列なし

## 動的チェック（第2層・静的スコアに含めない）

- ✅ **動的チェックの範囲** [DYN-SCOPE-001/info]: HTTP接続のためサーバー側のファイル変化は観測できません。応答内容のチェックのみ実行します
- ✅ **動的: ping** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答4文字、0.07秒、ファイル変化なし）
- ✅ **動的: add_numbers** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答3文字、0.01秒、ファイル変化なし）

## 総合判定: PASS

## 総合（主スコア）: A（200/200、交渉リビジョン 2026-07-28 基準）

> 総合判定の基準：fail（指示埋め込み・申告矛盾・緩和なしの危険操作・readOnly申告違反）が1件でもあれば FAIL、warn（説明不足・未申告・緩和付き危険操作等）のみなら WARN、どちらも無ければ PASS。スコアとは別に、受入を止めるべき問題があるかを示します。

## 移行準備度（別枠・主スコアに含めない）

- modern / legacy 両経路で接続できました。移行ギャップは小さい状態です

> スコアリングはスパイク用の仮置きです。採点設計の確定後に差し替えます。