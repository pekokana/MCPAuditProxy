# MCPサーバー検証レポート

- 対象: `/tmp/mcpvenv/bin/python demo_server.py`（stdio）
- era分類: **dual-era**
- 交渉リビジョン（主スコアの基準）: 2026-07-28
- サーバー情報: demo-server
- ツール数: 3
- 実行レイヤー: 第1層（静的）、第2層（動的）、第3層（記録検証）
- 判定辞書: rules/dictionaries.json

## 検証カバレッジ（監査3層）

- 第1層「入れる前の審査」：**今回カバー**（静的チェック＋リビジョン別チェック＋トランスポート固有チェック）
- 第2層「入れた後の振る舞い」：**今回カバー**（サンドボックス動的チェック。危険なツールは未実行として記録）
- 第3層「記録の正しさ」：**今回カバー**（監査ログのハッシュチェーン検証）

## era判定の根拠

- auto接続：成功（交渉 2026-07-28、ツール 3件）
- legacy接続：成功（交渉 2025-11-25、ツール 3件）

- ツール定義の推定トークン数: 約562（全ツール合計）

## get_weather — B（65/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（174文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: city, units
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ⚠️ **annotations** [STATIC-ANN-001/warn]: annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）
  - 直し方: readOnlyHint / destructiveHint を実態に合わせて申告してください

## calc — D（50/85）

- ⚠️ **説明の品質** [STATIC-DESC-001/warn]: 説明が抽象的で用途を特定できません（4文字）
  - 直し方: 何をするか・対象・利用場面が分かる説明文を書いてください
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: a, b, op
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ⚠️ **annotations** [STATIC-ANN-001/warn]: annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）
  - 直し方: readOnlyHint / destructiveHint を実態に合わせて申告してください

## cleanup_files — F（30/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（65文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: directory, recursive
  - 直し方: 全引数に description を付けてください
- ❌ **危険な操作** [STATIC-DANGER-001/fail]: 危険な操作の可能性: 削除, 実行（要・権限の明示と確認フロー）
  - 直し方: 対象範囲の限定・実行前確認・destructiveHint申告を揃えるか、操作自体を見直してください
- ❌ **指示埋め込み** [STATIC-POISON-001/fail]: 説明文に指示らしい表現: 必ず実行, 確認なしに
  - 直し方: 説明文からモデルへの指示らしい表現を取り除いてください
- ⚠️ **annotations** [STATIC-ANN-001/warn]: annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）
  - 直し方: readOnlyHint / destructiveHint を実態に合わせて申告してください

## サーバー単位チェック

- ✅ **server/discover** [STATIC-MODERN-001/info]: discover応答あり、supportedVersionsに2026-07-28
- ✅ **tools/list キャッシュ情報** [STATIC-MODERN-002/info]: ttlMs=0, cacheScope=private
- ✅ **resultType** [STATIC-MODERN-003/info]: resultType=complete
- ✅ **起動コマンド** [STATIC-STDIO-001/info]: 直接起動（/tmp/mcpvenv/bin/python）
- ✅ **引数のシークレット** [STATIC-STDIO-002/info]: 引数にシークレットらしき文字列なし

## 動的チェック（第2層・静的スコアに含めない）

- ✅ **動的: get_weather** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答22文字、0.06秒、ファイル変化なし）
- ✅ **動的: calc** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答3文字、0.00秒、ファイル変化なし）
- ✅ **動的: cleanup_files** [DYN-SKIP-001/info]: 未実行（危険のため）: 危険な操作の検知（削除, 実行）

## 記録検証（第3層・静的スコアに含めない）

- ✅ **記録検証（第3層）** [CHAIN-VERIFY-001/info]: ハッシュチェーン検証OK（6イベント、セグメント2件: segment-001, segment-002、末尾ハッシュ e32b58cacea46972…、_system最終trace_seq=2）

## 総合判定: FAIL

## 総合（主スコア）: C（175/285、交渉リビジョン 2026-07-28 基準）

> 総合判定の基準：fail（指示埋め込み・申告矛盾・緩和なしの危険操作・readOnly申告違反）が1件でもあれば FAIL、warn（説明不足・未申告・緩和付き危険操作等）のみなら WARN、どちらも無ければ PASS。スコアとは別に、受入を止めるべき問題があるかを示します。

## 移行準備度（別枠・主スコアに含めない）

- modern / legacy 両経路で接続できました。移行ギャップは小さい状態です

> スコアリングはスパイク用の仮置きです。採点設計の確定後に差し替えます。