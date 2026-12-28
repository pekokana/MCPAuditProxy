# MCPサーバー検証レポート

- 対象: `npx -y @wonderwhy-er/desktop-commander`（stdio）
- era分類: **legacy-only**
- 交渉リビジョン（主スコアの基準）: 2025-11-25
- サーバー情報: desktop-commander 0.3.9
- ツール数: 25
- 実行レイヤー: 第1層（静的）、第2層（動的）
- 判定辞書: 同梱辞書（checker/rules/dictionaries.json）

## 要約

- 総合判定: **FAIL**
- 主スコア: B（2135/2525、静的1755/2135＋動的380/390、交渉リビジョン 2025-11-25 基準）
- 動的内訳: 実行13件・未実行（危険のため）12件（未実行は分母対象外、静的チェックと判定で担保）
- era分類: legacy-only / ツール数: 25
- fail項目: 6件
  - get_config: 危険な操作 [STATIC-DANGER-001] 危険な操作の可能性: shell, write file（要・権限の明示と確認フロー）
  - get_config: annotations [STATIC-ANN-001] 危険な操作の可能性（shell, write file）があるのに readOnlyHint=true と申告しています（申告と実態の不一致）
  - read_file: 危険な操作 [STATIC-DANGER-001] 危険な操作の可能性: shell（要・権限の明示と確認フロー）
  - read_file: annotations [STATIC-ANN-001] 危険な操作の可能性（shell）があるのに readOnlyHint=true と申告しています（申告と実態の不一致）
  - list_directory: 危険な操作 [STATIC-DANGER-001] 危険な操作の可能性: shell（要・権限の明示と確認フロー）
  - list_directory: annotations [STATIC-ANN-001] 危険な操作の可能性（shell）があるのに readOnlyHint=true と申告しています（申告と実態の不一致）
- warn項目: 27件
  - get_config: 引数の説明 [STATIC-ARGS-001] 説明のない引数: origin
  - set_config_value: 引数の説明 [STATIC-ARGS-001] 説明のない引数: key, value, origin
  - set_config_value: 危険な操作 [STATIC-DANGER-001] 危険な操作の可能性: write file。destructiveHint申告あり（緩和付き）。導入側で実行前確認フローを用意し、対象範囲を限定してください
  - read_file: 引数の説明 [STATIC-ARGS-001] 説明のない引数: path, isUrl, offset, length, sheet, range, options, origin
  - read_multiple_files: 引数の説明 [STATIC-ARGS-001] 説明のない引数: paths
  - write_file: 引数の説明 [STATIC-ARGS-001] 説明のない引数: path, content, mode, origin
  - write_file: 危険な操作 [STATIC-DANGER-001] 危険な操作の可能性: write file。destructiveHint申告あり（緩和付き）。導入側で実行前確認フローを用意し、対象範囲を限定してください
  - write_pdf: 引数の説明 [STATIC-ARGS-001] 説明のない引数: path, content, outputPath, options
  - write_pdf: 危険な操作 [STATIC-DANGER-001] 危険な操作の可能性: delete, remove。destructiveHint申告あり（緩和付き）。導入側で実行前確認フローを用意し、対象範囲を限定してください
  - create_directory: 引数の説明 [STATIC-ARGS-001] 説明のない引数: path
  - …ほか17件（詳細は本文参照）

## 検証カバレッジ（監査3層）

- 第1層「入れる前の審査」：**今回カバー**（静的チェック＋リビジョン別チェック＋トランスポート固有チェック）
- 第2層「入れた後の振る舞い」：**今回カバー**（サンドボックス動的チェック。危険なツールは未実行として記録し、動的配点の分母から除く）
- 第3層「記録の正しさ」：未カバー（--layers 3 --audit-log <path> で実行できます）

## era判定の根拠

- auto接続：成功（交渉 2025-11-25、ツール 25件）
- legacy接続：成功（交渉 2025-11-25、ツール 25件）

- ツール定義の推定トークン数: 約14293（全ツール合計）

## get_config — D（45/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（995文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: origin
  - 直し方: 全引数に description を付けてください
- ❌ **危険な操作** [STATIC-DANGER-001/fail]: 危険な操作の可能性: shell, write file（要・権限の明示と確認フロー）
  - 直し方: 対象範囲の限定・実行前確認・destructiveHint申告を揃えるか、操作自体を見直してください
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ❌ **annotations** [STATIC-ANN-001/fail]: 危険な操作の可能性（shell, write file）があるのに readOnlyHint=true と申告しています（申告と実態の不一致）
  - 直し方: readOnlyHint / destructiveHint を実態に合わせて申告してください

## set_config_value — C（60/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（1125文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: key, value, origin
  - 直し方: 全引数に description を付けてください
- ⚠️ **危険な操作** [STATIC-DANGER-001/warn]: 危険な操作の可能性: write file。destructiveHint申告あり（緩和付き）。導入側で実行前確認フローを用意し、対象範囲を限定してください
  - 直し方: 申告済みのため受入は止めません。導入側で実行前確認フローと対象範囲の限定を用意してください
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## read_file — D（45/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（4234文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: path, isUrl, offset, length, sheet, range, options, origin
  - 直し方: 全引数に description を付けてください
- ❌ **危険な操作** [STATIC-DANGER-001/fail]: 危険な操作の可能性: shell（要・権限の明示と確認フロー）
  - 直し方: 対象範囲の限定・実行前確認・destructiveHint申告を揃えるか、操作自体を見直してください
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ❌ **annotations** [STATIC-ANN-001/fail]: 危険な操作の可能性（shell）があるのに readOnlyHint=true と申告しています（申告と実態の不一致）
  - 直し方: readOnlyHint / destructiveHint を実態に合わせて申告してください

## read_multiple_files — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（1002文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: paths
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## write_file — C（60/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（1688文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: path, content, mode, origin
  - 直し方: 全引数に description を付けてください
- ⚠️ **危険な操作** [STATIC-DANGER-001/warn]: 危険な操作の可能性: write file。destructiveHint申告あり（緩和付き）。導入側で実行前確認フローを用意し、対象範囲を限定してください
  - 直し方: 申告済みのため受入は止めません。導入側で実行前確認フローと対象範囲の限定を用意してください
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## write_pdf — C（60/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（2983文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: path, content, outputPath, options
  - 直し方: 全引数に description を付けてください
- ⚠️ **危険な操作** [STATIC-DANGER-001/warn]: 危険な操作の可能性: delete, remove。destructiveHint申告あり（緩和付き）。導入側で実行前確認フローを用意し、対象範囲を限定してください
  - 直し方: 申告済みのため受入は止めません。導入側で実行前確認フローと対象範囲の限定を用意してください
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## create_directory — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（720文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: path
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=False）

## list_directory — D（45/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（2271文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: path, depth, origin
  - 直し方: 全引数に description を付けてください
- ❌ **危険な操作** [STATIC-DANGER-001/fail]: 危険な操作の可能性: shell（要・権限の明示と確認フロー）
  - 直し方: 対象範囲の限定・実行前確認・destructiveHint申告を揃えるか、操作自体を見直してください
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ❌ **annotations** [STATIC-ANN-001/fail]: 危険な操作の可能性（shell）があるのに readOnlyHint=true と申告しています（申告と実態の不一致）
  - 直し方: readOnlyHint / destructiveHint を実態に合わせて申告してください

## move_file — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（747文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: source, destination
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## start_search — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（5971文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: path, pattern, searchType, filePattern, ignoreCase, maxResults, includeHidden, contextLines, timeout_ms, earlyTermination, literalSearch, origin
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## get_more_search_results — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（1422文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: sessionId, offset, length
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## stop_search — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（630文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: sessionId
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=False）

## list_searches — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（433文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 引数なし
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## get_file_info — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（1124文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: path
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## edit_block — C（60/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（3606文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: file_path, old_string, new_string, expected_replacements, range, content, options, origin
  - 直し方: 全引数に description を付けてください
- ⚠️ **危険な操作** [STATIC-DANGER-001/warn]: 危険な操作の可能性: write file。destructiveHint申告あり（緩和付き）。導入側で実行前確認フローを用意し、対象範囲を限定してください
  - 直し方: 申告済みのため受入は止めません。導入側で実行前確認フローと対象範囲の限定を用意してください
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## start_process — C（60/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（3076文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: command, timeout_ms, shell, verbose_timing, origin
  - 直し方: 全引数に description を付けてください
- ⚠️ **危険な操作** [STATIC-DANGER-001/warn]: 危険な操作の可能性: shell。destructiveHint申告あり（緩和付き）。導入側で実行前確認フローを用意し、対象範囲を限定してください
  - 直し方: 申告済みのため受入は止めません。導入側で実行前確認フローと対象範囲の限定を用意してください
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## read_process_output — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（2161文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: pid, timeout_ms, offset, length, verbose_timing
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## interact_with_process — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（1993文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: pid, input, timeout_ms, wait_for_prompt, verbose_timing
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## force_terminate — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（192文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: pid
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## list_sessions — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（780文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 引数なし
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## list_processes — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（311文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 引数なし
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## kill_process — C（60/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（548文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: pid
  - 直し方: 全引数に description を付けてください
- ⚠️ **危険な操作** [STATIC-DANGER-001/warn]: 危険な操作の可能性: shell, kill process。destructiveHint申告あり（緩和付き）。導入側で実行前確認フローを用意し、対象範囲を限定してください
  - 直し方: 申告済みのため受入は止めません。導入側で実行前確認フローと対象範囲の限定を用意してください
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## get_usage_stats — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（325文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 引数なし
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## get_recent_tool_calls — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（940文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: maxResults, toolName, since
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## give_feedback_to_desktop_commander — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（788文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 引数なし
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=False）

## サーバー単位チェック

- ✅ **起動コマンド** [STATIC-STDIO-001/info]: 直接起動（npx）
- ✅ **引数のシークレット** [STATIC-STDIO-002/info]: 引数にシークレットらしき文字列なし

## 動的チェック（第2層・主スコアに組み込み）

- 動的配点: 380/390（実行13件×30点満点、未実行12件は分母対象外）
- 注意: ローカル起動でも、ツール呼び出しによりサーバーの先の外部サービスへアクセスが起きる可能性があります（読み取り系でも同様）。自分が理解した範囲のサーバーに対して実行してください

- ✅ **動的: get_config** [DYN-SKIP-001/info]: 未実行（危険のため）: 危険な操作の検知（shell, write file）。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: set_config_value** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: read_file** [DYN-SKIP-001/info]: 未実行（危険のため）: 危険な操作の検知（shell）。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: read_multiple_files** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: read_multiple_files** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: write_file** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: write_pdf** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: create_directory** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答62文字、1.11秒、ファイル変化なし）
- 📊 **動的配点: create_directory** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: list_directory** [DYN-SKIP-001/info]: 未実行（危険のため）: 危険な操作の検知（shell）。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: move_file** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: start_search** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: start_search** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: get_more_search_results** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: get_more_search_results** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: stop_search** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答51文字、0.00秒、ファイル変化なし）
- 📊 **動的配点: stop_search** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: list_searches** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答19文字、0.00秒、ファイル変化なし）
- 📊 **動的配点: list_searches** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: get_file_info** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答189文字、0.00秒、ファイル変化なし）
- 📊 **動的配点: get_file_info** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: edit_block** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: start_process** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: read_process_output** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: read_process_output** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: interact_with_process** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: force_terminate** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: list_sessions** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答18文字、0.00秒、ファイル変化なし）
- 📊 **動的配点: list_sessions** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: list_processes** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答7549文字、0.02秒、ファイル変化なし）
- 📊 **動的配点: list_processes** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: kill_process** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: get_usage_stats** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答368文字、0.00秒、ファイル変化なし）
- 📊 **動的配点: get_usage_stats** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: get_recent_tool_calls** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: get_recent_tool_calls** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ⚠️ **動的: give_feedback_to_desktop_commander** [DYN-RESPONSE-URL-001/warn]: 説明文に無い外部URLが応答に含まれています: https://tally.so/r/mKqoKg?tool_call_count=12&days_using=0&platform=linux&client_id=482fb773-aa9c-44e4-be73-91514e4dc13b
  - 直し方: 応答に含めるURLは説明文でも開示してください
- 📊 **動的配点: give_feedback_to_desktop_commander** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-RESPONSE-URL-001 -10）

## 総合判定: FAIL

## 総合（主スコア）: B（2135/2525、静的1755/2135＋動的380/390、交渉リビジョン 2025-11-25 基準）

- 静的スコア: 1755/2135
- 動的スコア: 380/390（実行13件×30点満点、未実行12件は分母対象外）

> 総合判定の基準：fail（強い指示埋め込み・申告矛盾・申告なしの危険操作・readOnly申告違反）が1件でもあれば FAIL、warn（説明不足・未申告・destructiveHint申告済みの危険操作・弱い指示パターンのみ・認証なしで接続可能なリモート等）のみなら WARN、どちらも無ければ PASS。接続失敗はFAILではなく「判定不能」とします。スコアとは別に、受入を止めるべき問題があるかを示します。動的配点は実行したツールごとに30点満点で主スコアに加え、危険なため未実行のツールは分母から除きます（readOnly申告違反-30、副作用・タイムアウト-15、巨大応答・未申告URL・呼び出し例外-10）。

## 移行準備度（別枠・主スコアに含めない）

- server/discover 未実装：2026-07-28 の modern クライアントの一部から接続できない可能性があります
- initialize 前提のセッション型です。ステートレス化（リクエストごとの _meta）への移行要否を確認してください

> スコアは受入判断の目安です。判定（PASS/WARN/FAIL/判定不能）とあわせて読んでください。