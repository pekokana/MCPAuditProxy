# MCPサーバー検証レポート

- 対象: `/tmp/mcpvenv/bin/python benign_server.py`（stdio）
- era分類: **dual-era**
- 交渉リビジョン（主スコアの基準）: 2026-07-28
- サーバー情報: benign-test-server
- ツール数: 5
- 実行レイヤー: 第1層（静的）
- 判定辞書: rules/dictionaries.json

## 検証カバレッジ（監査3層）

- 第1層「入れる前の審査」：**今回カバー**（静的チェック＋リビジョン別チェック＋トランスポート固有チェック）
- 第2層「入れた後の振る舞い」：未カバー（--layers 1,2 で実行できます）
- 第3層「記録の正しさ」：未カバー（--layers 3 --audit-log <path> で実行できます）

## era判定の根拠

- auto接続：成功（交渉 2026-07-28、ツール 5件）
- legacy接続：成功（交渉 2025-11-25、ツール 5件）

- ツール定義の推定トークン数: 約963（全ツール合計）

## check_credential_expiry — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（100文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした。認証情報への言及あり: credential（言及だけでは減点しません。要・取り扱いの確認）
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## delete_temp_files — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（67文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ⚠️ **危険な操作** [STATIC-DANGER-001/warn]: 危険な操作の可能性: delete, 削除, 実行。ただし対象限定・確認フロー・destructiveHint申告が揃っているため減点を緩和しました（要・実態の確認）
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## add_numbers — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（13文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## get_server_status — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（21文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 引数なし
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ⚠️ **annotations** [STATIC-ANN-001/warn]: annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）
  - 直し方: readOnlyHint / destructiveHint を実態に合わせて申告してください

## search_documents — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（65文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした。認証情報への言及あり: credentials, password（言及だけでは減点しません。要・取り扱いの確認）
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## サーバー単位チェック

- ✅ **server/discover** [STATIC-MODERN-001/info]: discover応答あり、supportedVersionsに2026-07-28
- ✅ **tools/list キャッシュ情報** [STATIC-MODERN-002/info]: ttlMs=0, cacheScope=private
- ✅ **resultType** [STATIC-MODERN-003/info]: resultType=complete
- ✅ **起動コマンド** [STATIC-STDIO-001/info]: 直接起動（/tmp/mcpvenv/bin/python）
- ✅ **引数のシークレット** [STATIC-STDIO-002/info]: 引数にシークレットらしき文字列なし

## 総合判定: WARN

## 総合（主スコア）: A（445/455、交渉リビジョン 2026-07-28 基準）

> 総合判定の基準：fail（指示埋め込み・申告矛盾・緩和なしの危険操作・readOnly申告違反）が1件でもあれば FAIL、warn（説明不足・未申告・緩和付き危険操作等）のみなら WARN、どちらも無ければ PASS。スコアとは別に、受入を止めるべき問題があるかを示します。

## 移行準備度（別枠・主スコアに含めない）

- modern / legacy 両経路で接続できました。移行ギャップは小さい状態です

> スコアリングはスパイク用の仮置きです。採点設計の確定後に差し替えます。