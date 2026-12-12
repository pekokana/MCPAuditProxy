# MCPサーバー検証レポート（静的チェック）

- 対象コマンド: `/tmp/mcp-venv/bin/python modern_only_server.py`
- era分類: **modern-only**
- 交渉リビジョン（主スコアの基準）: 2026-07-28
- サーバー情報: modern-only-test 0.1.0
- ツール数: 1
- 判定辞書: rules/dictionaries.json

## 検証カバレッジ（監査3層）

- 第1層「入れる前の審査」：**今回カバー**（静的チェック＋リビジョン別チェック＋STDIO固有チェック）
- 第2層「入れた後の振る舞い」：未カバー（サンドボックス動的チェックは今後の実装）
- 第3層「記録の正しさ」：未カバー（MCPAuditProxyのハッシュチェーン検証は別途実行）

## era判定の根拠

- auto接続：成功（交渉 2026-07-28、ツール 1件）
- legacy接続：失敗（ExceptionGroup: unhandled errors in a TaskGroup (1 sub-exception)）

- ツール定義の推定トークン数: 約126（全ツール合計）

## echo — A（85/85）

- ✅ **説明の品質**: 操作内容を説明しています（34文字）
- ✅ **引数の説明**: 全引数に説明あり
- ✅ **危険な操作**: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み**: 指示らしい表現なし
- ✅ **annotations**: 申告あり（readOnly=True, destructive=False）

## サーバー単位チェック

- ✅ **server/discover**: discover応答あり、supportedVersionsに2026-07-28
- ✅ **tools/list キャッシュ情報**: ttlMs=60000, cacheScope=private
- ✅ **resultType**: resultType=complete
- ✅ **起動コマンド**: 直接起動（/tmp/mcp-venv/bin/python）
- ✅ **引数のシークレット**: 引数にシークレットらしき文字列なし

## 総合（主スコア）: A（115/115、交渉リビジョン 2026-07-28 基準）

## 移行準備度（別枠・主スコアに含めない）

- modern 経路のみ接続できました。Legacy クライアント（2025-11-25以前）からは接続できません（仕様上は正常な状態です）

> スコアリングはスパイク用の仮置きです。採点設計の確定後に差し替えます。