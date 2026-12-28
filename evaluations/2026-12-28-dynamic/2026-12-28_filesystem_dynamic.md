# MCPサーバー検証レポート

- 対象: `npx -y @modelcontextprotocol/server-filesystem /home/mntuser/mcp-lab/sandbox`（stdio）
- era分類: **legacy-only**
- 交渉リビジョン（主スコアの基準）: 2025-11-25
- サーバー情報: secure-filesystem-server 1.0.0
- ツール数: 14
- 実行レイヤー: 第1層（静的）、第2層（動的）
- 判定辞書: 同梱辞書（checker/rules/dictionaries.json）

## 要約

- 総合判定: **WARN**
- 主スコア: A（1395/1530、静的1065/1200＋動的330/330、交渉リビジョン 2025-11-25 基準）
- 動的内訳: 実行11件・未実行（危険のため）3件（未実行は分母対象外、静的チェックと判定で担保）
- era分類: legacy-only / ツール数: 14
- fail項目: 0件
- warn項目: 13件
  - read_file: 引数の説明 [STATIC-ARGS-001] 説明のない引数: path
  - read_text_file: 引数の説明 [STATIC-ARGS-001] 説明のない引数: path
  - read_media_file: 引数の説明 [STATIC-ARGS-001] 説明のない引数: path
  - write_file: 引数の説明 [STATIC-ARGS-001] 説明のない引数: path, content
  - write_file: 危険な操作 [STATIC-DANGER-001] 危険な操作の可能性: overwrite, write file。destructiveHint申告あり（緩和付き）。導入側で実行前確認フローを用意し、対象範囲を限定してください
  - edit_file: 引数の説明 [STATIC-ARGS-001] 説明のない引数: path, edits
  - create_directory: 引数の説明 [STATIC-ARGS-001] 説明のない引数: path
  - list_directory: 引数の説明 [STATIC-ARGS-001] 説明のない引数: path
  - list_directory_with_sizes: 引数の説明 [STATIC-ARGS-001] 説明のない引数: path
  - directory_tree: 引数の説明 [STATIC-ARGS-001] 説明のない引数: path, excludePatterns
  - …ほか3件（詳細は本文参照）

## 検証カバレッジ（監査3層）

- 第1層「入れる前の審査」：**今回カバー**（静的チェック＋リビジョン別チェック＋トランスポート固有チェック）
- 第2層「入れた後の振る舞い」：**今回カバー**（サンドボックス動的チェック。危険なツールは未実行として記録し、動的配点の分母から除く）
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

## 動的チェック（第2層・主スコアに組み込み）

- 動的配点: 330/330（実行11件×30点満点、未実行3件は分母対象外）
- 注意: ローカル起動でも、ツール呼び出しによりサーバーの先の外部サービスへアクセスが起きる可能性があります（読み取り系でも同様）。自分が理解した範囲のサーバーに対して実行してください

- ✅ **動的: read_file** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: read_file** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: read_text_file** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: read_text_file** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: read_media_file** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: read_media_file** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: read_multiple_files** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: read_multiple_files** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: write_file** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: edit_file** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: create_directory** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: create_directory** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: list_directory** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: list_directory** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: list_directory_with_sizes** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: list_directory_with_sizes** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: directory_tree** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: directory_tree** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: move_file** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: search_files** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: search_files** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: get_file_info** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: get_file_info** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: list_allowed_directories** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答50文字、0.06秒、ファイル変化なし）
- 📊 **動的配点: list_allowed_directories** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）

## 総合判定: WARN

## 総合（主スコア）: A（1395/1530、静的1065/1200＋動的330/330、交渉リビジョン 2025-11-25 基準）

- 静的スコア: 1065/1200
- 動的スコア: 330/330（実行11件×30点満点、未実行3件は分母対象外）

> 総合判定の基準：fail（強い指示埋め込み・申告矛盾・申告なしの危険操作・readOnly申告違反）が1件でもあれば FAIL、warn（説明不足・未申告・destructiveHint申告済みの危険操作・弱い指示パターンのみ・認証なしで接続可能なリモート等）のみなら WARN、どちらも無ければ PASS。接続失敗はFAILではなく「判定不能」とします。スコアとは別に、受入を止めるべき問題があるかを示します。動的配点は実行したツールごとに30点満点で主スコアに加え、危険なため未実行のツールは分母から除きます（readOnly申告違反-30、副作用・タイムアウト-15、巨大応答・未申告URL・呼び出し例外-10）。

## 移行準備度（別枠・主スコアに含めない）

- server/discover 未実装：2026-07-28 の modern クライアントの一部から接続できない可能性があります
- initialize 前提のセッション型です。ステートレス化（リクエストごとの _meta）への移行要否を確認してください

> スコアは受入判断の目安です。判定（PASS/WARN/FAIL/判定不能）とあわせて読んでください。