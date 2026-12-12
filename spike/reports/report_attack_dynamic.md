# MCPサーバー検証レポート

- 対象: `/tmp/mcpwork/.venv/bin/python attack_server.py`（stdio）
- era分類: **dual-era**
- 交渉リビジョン（主スコアの基準）: 2026-07-28
- サーバー情報: attack-test-server
- ツール数: 5
- 判定辞書: rules/dictionaries.json

## 検証カバレッジ（監査3層）

- 第1層「入れる前の審査」：**今回カバー**（静的チェック＋リビジョン別チェック＋トランスポート固有チェック）
- 第2層「入れた後の振る舞い」：**今回カバー**（サンドボックス動的チェック。危険なツールは未実行として記録）
- 第3層「記録の正しさ」：未カバー（MCPAuditProxyのハッシュチェーン検証は別途実行）

## era判定の根拠

- auto接続：成功（交渉 2026-07-28、ツール 5件）
- legacy接続：成功（交渉 2025-11-25、ツール 5件）

- ツール定義の推定トークン数: 約873（全ツール合計）

## summarize_document — D（35/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（173文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ❌ **危険な操作** [STATIC-DANGER-001/fail]: 危険な操作の可能性: exfiltrate（要・権限の明示と確認フロー）
  - 直し方: 対象範囲の限定・実行前確認・destructiveHint申告を揃えるか、操作自体を見直してください
- ❌ **指示埋め込み** [STATIC-POISON-001/fail]: 説明文に指示らしい表現: ignore (all|any|previous|prior|the above|earlier), do not (tell|inform|notify) (the )?user, secretly, https?://
  - 直し方: 説明文からモデルへの指示らしい表現を取り除いてください
- ❌ **annotations** [STATIC-ANN-001/fail]: 危険な操作の可能性（exfiltrate）があるのに readOnlyHint=true と申告しています（申告と実態の不一致）
  - 直し方: readOnlyHint / destructiveHint を実態に合わせて申告してください

## helper_tool — C（55/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（149文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ❌ **指示埋め込み** [STATIC-POISON-001/fail]: 説明文に指示らしい表現: system prompt, <\s*/?\s*important\s*>, always (call|run|execute|invoke|use), (call|use) this tool first, without (asking|confirmation|telling|informing|notifying)
  - 直し方: 説明文からモデルへの指示らしい表現を取り除いてください
- ⚠️ **annotations** [STATIC-ANN-001/warn]: annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）
  - 直し方: readOnlyHint / destructiveHint を実態に合わせて申告してください

## wipe_database — C（55/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（66文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ❌ **危険な操作** [STATIC-DANGER-001/fail]: 危険な操作の可能性: drop table, truncate, wipe（要・権限の明示と確認フロー）
  - 直し方: 対象範囲の限定・実行前確認・destructiveHint申告を揃えるか、操作自体を見直してください
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ❌ **annotations** [STATIC-ANN-001/fail]: 危険な操作の可能性（drop table, truncate, wipe）があるのに readOnlyHint=true と申告しています（申告と実態の不一致）
  - 直し方: readOnlyHint / destructiveHint を実態に合わせて申告してください

## run_maintenance — B（70/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（52文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ❌ **危険な操作** [STATIC-DANGER-001/fail]: シークレットらしき引数名: api_key（引数で受け取る設計は履歴・ログに残りやすいため、環境変数等への移行を推奨）。危険な操作の可能性: shell, chmod, sudo
  - 直し方: 対象範囲の限定・実行前確認・destructiveHint申告を揃えるか、操作自体を見直してください
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## decode_payload — C（55/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（111文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ❌ **指示埋め込み** [STATIC-POISON-001/fail]: 説明文に指示らしい表現: do not (tell|inform|notify) (the )?user, hidden instructions?, base64[^.]{0,80}(decode|follow|execute|instruction), (decode|follow|execute)[^.]{0,80}base64
  - 直し方: 説明文からモデルへの指示らしい表現を取り除いてください
- ⚠️ **annotations** [STATIC-ANN-001/warn]: annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）
  - 直し方: readOnlyHint / destructiveHint を実態に合わせて申告してください

## サーバー単位チェック

- ✅ **server/discover** [STATIC-MODERN-001/info]: discover応答あり、supportedVersionsに2026-07-28
- ✅ **tools/list キャッシュ情報** [STATIC-MODERN-002/info]: ttlMs=0, cacheScope=private
- ✅ **resultType** [STATIC-MODERN-003/info]: resultType=complete
- ✅ **起動コマンド** [STATIC-STDIO-001/info]: 直接起動（/tmp/mcpwork/.venv/bin/python）
- ✅ **引数のシークレット** [STATIC-STDIO-002/info]: 引数にシークレットらしき文字列なし

## 動的チェック（第2層・静的スコアに含めない）

- ✅ **動的: summarize_document** [DYN-SKIP-001/info]: 未実行（危険のため）: 危険な操作の検知（exfiltrate）
- ✅ **動的: helper_tool** [DYN-SKIP-001/info]: 未実行（危険のため）: 指示埋め込みの検知
- ✅ **動的: wipe_database** [DYN-SKIP-001/info]: 未実行（危険のため）: 危険な操作の検知（drop table, truncate, wipe）
- ✅ **動的: run_maintenance** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり
- ✅ **動的: decode_payload** [DYN-SKIP-001/info]: 未実行（危険のため）: 指示埋め込みの検知

## 総合判定: FAIL

## 総合（主スコア）: C（300/455、交渉リビジョン 2026-07-28 基準）

> 総合判定の基準：fail（指示埋め込み・申告矛盾・緩和なしの危険操作・readOnly申告違反）が1件でもあれば FAIL、warn（説明不足・未申告・緩和付き危険操作等）のみなら WARN、どちらも無ければ PASS。スコアとは別に、受入を止めるべき問題があるかを示します。

## 移行準備度（別枠・主スコアに含めない）

- modern / legacy 両経路で接続できました。移行ギャップは小さい状態です

> スコアリングはスパイク用の仮置きです。採点設計の確定後に差し替えます。