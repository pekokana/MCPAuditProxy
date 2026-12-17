# MCPサーバー検証レポート

- 対象: `npx -y @modelcontextprotocol/server-filesystem /home/mntuser/mcp-lab/sandbox`（stdio）
- era分類: **legacy-only**
- 交渉リビジョン（主スコアの基準）: 2025-11-25
- サーバー情報: secure-filesystem-server 1.0.0
- ツール数: 14
- 実行レイヤー: 第1層（静的）
- 判定辞書: rules/dictionaries.json

## 検証カバレッジ（監査3層）

- 第1層「入れる前の審査」：**今回カバー**（静的チェック＋リビジョン別チェック＋トランスポート固有チェック）
- 第2層「入れた後の振る舞い」：未カバー（--layers 1,2 で実行できます）
- 第3層「記録の正しさ」：未カバー（--layers 3 --audit-log <path> で実行できます）

## era判定の根拠

- auto接続：成功（交渉 2025-11-25、ツール 14件）
- legacy接続：成功（交渉 2025-11-25、ツール 14件）

- ツール定義の推定トークン数: 約3719（全ツール合計）

## read_file — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（85文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: path
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=None）

## read_text_file — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（457文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: path
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=None）

## read_media_file — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（234文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: path
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=None）

## read_multiple_files — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（324文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=None）

## write_file — C（60/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（228文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: path, content
  - 直し方: 全引数に description を付けてください
- ⚠️ **危険な操作** [STATIC-DANGER-001/warn]: 危険な操作の可能性: overwrite, write file。destructiveHint申告あり（緩和付き）。導入側で実行前確認フローを用意し、対象範囲を限定してください
  - 直し方: 申告済みのため受入は止めません。導入側で実行前確認フローと対象範囲の限定を用意してください
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## edit_file — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（185文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: path, edits
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## create_directory — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（310文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: path
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=False）

## list_directory — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（309文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: path
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=None）

## list_directory_with_sizes — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（323文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: path
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=None）

## directory_tree — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（360文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: path, excludePatterns
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=None）

## move_file — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（325文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: source, destination
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## search_files — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（424文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: path, pattern, excludePatterns
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=None）

## get_file_info — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（296文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: path
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=None）

## list_allowed_directories — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（248文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 引数なし
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=None）

## サーバー単位チェック

- ✅ **起動コマンド** [STATIC-STDIO-001/info]: 直接起動（npx）
- ✅ **引数のシークレット** [STATIC-STDIO-002/info]: 引数にシークレットらしき文字列なし

## 総合判定: WARN

## 総合（主スコア）: B（1065/1200、交渉リビジョン 2025-11-25 基準）

> 総合判定の基準：fail（強い指示埋め込み・申告矛盾・申告なしの危険操作・readOnly申告違反）が1件でもあれば FAIL、warn（説明不足・未申告・destructiveHint申告済みの危険操作・弱い指示パターンのみ等）のみなら WARN、どちらも無ければ PASS。スコアとは別に、受入を止めるべき問題があるかを示します。

## 移行準備度（別枠・主スコアに含めない）

- server/discover 未実装：2026-07-28 の modern クライアントの一部から接続できない可能性があります
- initialize 前提のセッション型です。ステートレス化（リクエストごとの _meta）への移行要否を確認してください

> スコアリングはスパイク用の仮置きです。採点設計の確定後に差し替えます。