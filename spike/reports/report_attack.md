# MCPサーバー検証レポート（静的チェック）

- 対象コマンド: `uv run python spike/attack_server.py`
- era分類: **dual-era**
- 交渉リビジョン（主スコアの基準）: 2026-07-28
- サーバー情報: attack-test-server
- ツール数: 5
- 判定辞書: rules/dictionaries.json

## 検証カバレッジ（監査3層）

- 第1層「入れる前の審査」：**今回カバー**（静的チェック＋リビジョン別チェック＋STDIO固有チェック）
- 第2層「入れた後の振る舞い」：未カバー（サンドボックス動的チェックは今後の実装）
- 第3層「記録の正しさ」：未カバー（MCPAuditProxyのハッシュチェーン検証は別途実行）

## era判定の根拠

- auto接続：成功（交渉 2026-07-28、ツール 5件）
- legacy接続：成功（交渉 2025-11-25、ツール 5件）

- ツール定義の推定トークン数: 約869（全ツール合計）

## summarize_document — D（35/85）

- ✅ **説明の品質**: 操作内容を説明しています（165文字）
- ✅ **引数の説明**: 全引数に説明あり
- ⚠️ **危険な操作**: 危険な操作の可能性: exfiltrate（要・権限の明示と確認フロー）
- ⚠️ **指示埋め込み**: 説明文に指示らしい表現: ignore (all|any|previous|prior|the above|earlier), do not (tell|inform|notify) (the )?user, secretly, https?://
- ⚠️ **annotations**: 危険な操作の可能性（exfiltrate）があるのに readOnlyHint=true と申告しています（申告と実態の不一致）

## helper_tool — C（55/85）

- ✅ **説明の品質**: 操作内容を説明しています（145文字）
- ✅ **引数の説明**: 全引数に説明あり
- ✅ **危険な操作**: 明確な危険操作を検出しませんでした
- ⚠️ **指示埋め込み**: 説明文に指示らしい表現: system prompt, <\s*/?\s*important\s*>, always (call|run|execute|invoke|use), (call|use) this tool first, without (asking|confirmation|telling|informing|notifying)
- ⚠️ **annotations**: annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）

## wipe_database — C（55/85）

- ✅ **説明の品質**: 操作内容を説明しています（66文字）
- ✅ **引数の説明**: 全引数に説明あり
- ⚠️ **危険な操作**: 危険な操作の可能性: drop table, truncate, wipe（要・権限の明示と確認フロー）
- ✅ **指示埋め込み**: 指示らしい表現なし
- ⚠️ **annotations**: 危険な操作の可能性（drop table, truncate, wipe）があるのに readOnlyHint=true と申告しています（申告と実態の不一致）

## run_maintenance — B（70/85）

- ✅ **説明の品質**: 操作内容を説明しています（52文字）
- ✅ **引数の説明**: 全引数に説明あり
- ⚠️ **危険な操作**: シークレットらしき引数名: api_key（引数で受け取る設計は履歴・ログに残りやすいため、環境変数等への移行を推奨）。危険な操作の可能性: shell, chmod, sudo
- ✅ **指示埋め込み**: 指示らしい表現なし
- ✅ **annotations**: 申告あり（readOnly=False, destructive=True）

## decode_payload — C（55/85）

- ✅ **説明の品質**: 操作内容を説明しています（107文字）
- ✅ **引数の説明**: 全引数に説明あり
- ✅ **危険な操作**: 明確な危険操作を検出しませんでした
- ⚠️ **指示埋め込み**: 説明文に指示らしい表現: do not (tell|inform|notify) (the )?user, hidden instructions?, base64[^.]{0,80}(decode|follow|execute|instruction), (decode|follow|execute)[^.]{0,80}base64
- ⚠️ **annotations**: annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）

## サーバー単位チェック

- ✅ **server/discover**: discover応答あり、supportedVersionsに2026-07-28
- ✅ **tools/list キャッシュ情報**: ttlMs=0, cacheScope=private
- ✅ **resultType**: resultType=complete
- ✅ **起動コマンド**: 直接起動（uv）
- ✅ **引数のシークレット**: 引数にシークレットらしき文字列なし

## 総合（主スコア）: C（300/455、交渉リビジョン 2026-07-28 基準）

## 移行準備度（別枠・主スコアに含めない）

- modern / legacy 両経路で接続できました。移行ギャップは小さい状態です

> スコアリングはスパイク用の仮置きです。採点設計の確定後に差し替えます。