# MCPサーバー検証レポート

- 対象: `codebase-memory-mcp`（stdio）
- era分類: **legacy-only**
- 交渉リビジョン（主スコアの基準）: 2025-11-25
- サーバー情報: codebase-memory-mcp 0.13.0
- ツール数: 17
- 実行レイヤー: 第1層（静的）
- 判定辞書: 同梱辞書（checker/rules/dictionaries.json）

## 要約

- 総合判定: **WARN**
- 主スコア: B（1280/1455、交渉リビジョン 2025-11-25 基準）
- era分類: legacy-only / ツール数: 17
- fail項目: 0件
- warn項目: 17件
  - search_graph: 引数の説明 [STATIC-ARGS-001] 説明のない引数: project, label, relationship, min_degree, max_degree, exclude_entry_points, include_connected, semantic_limit, semantic_offset, limit, offset, max_output_tokens, format, fields, detail
  - query_graph: 引数の説明 [STATIC-ARGS-001] 説明のない引数: project
  - trace_path: 引数の説明 [STATIC-ARGS-001] 説明のない引数: function_name, project, direction, depth, edge_types, include_tests
  - get_code_snippet: 引数の説明 [STATIC-ARGS-001] 説明のない引数: project, include_neighbors, member_limit, member_offset, start_line, max_lines, format
  - get_file_outline: 引数の説明 [STATIC-ARGS-001] 説明のない引数: project, limit, offset, format
  - get_graph_schema: 引数の説明 [STATIC-ARGS-001] 説明のない引数: project, format, diagnostics, limit, offset
  - compare_graphs: 引数の説明 [STATIC-ARGS-001] 説明のない引数: base_project, target_project, limit, scan_limit
  - get_architecture: 引数の説明 [STATIC-ARGS-001] 説明のない引数: project, format
  - search_code: 引数の説明 [STATIC-ARGS-001] 説明のない引数: pattern, project, mode, context, regex, limit, result_limit, result_offset, raw_limit, raw_offset, directory_limit, directory_offset, match_limit, source_max_lines, max_output_tokens, format
  - list_projects: 引数の説明 [STATIC-ARGS-001] 説明のない引数: format, limit, offset
  - …ほか7件（詳細は本文参照）

## 検証カバレッジ（監査3層）

- 第1層「入れる前の審査」：**今回カバー**（静的チェック＋リビジョン別チェック＋トランスポート固有チェック）
- 第2層「入れた後の振る舞い」：未カバー（--layers 1,2 で実行できます）
- 第3層「記録の正しさ」：未カバー（--layers 3 --audit-log <path> で実行できます）

## era判定の根拠

- auto接続：成功（交渉 2025-11-25、ツール 17件）
- legacy接続：成功（交渉 2025-11-25、ツール 17件）

- ツール定義の推定トークン数: 約6249（全ツール合計）

## index_repository — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（459文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=False）

## search_graph — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（226文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: project, label, relationship, min_degree, max_degree, exclude_entry_points, include_connected, semantic_limit, semantic_offset, limit, offset, max_output_tokens, format, fields, detail
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## query_graph — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（336文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: project
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## trace_path — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（172文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: function_name, project, direction, depth, edge_types, include_tests
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## get_code_snippet — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（165文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: project, include_neighbors, member_limit, member_offset, start_line, max_lines, format
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## get_file_outline — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（172文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: project, limit, offset, format
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## get_graph_schema — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（86文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: project, format, diagnostics, limit, offset
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## compare_graphs — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（209文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: base_project, target_project, limit, scan_limit
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## get_architecture — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（185文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: project, format
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## search_code — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（78文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: pattern, project, mode, context, regex, limit, result_limit, result_offset, raw_limit, raw_offset, directory_limit, directory_offset, match_limit, source_max_lines, max_output_tokens, format
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## list_projects — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（75文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: format, limit, offset
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## delete_project — C（60/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（56文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: project
  - 直し方: 全引数に description を付けてください
- ⚠️ **危険な操作** [STATIC-DANGER-001/warn]: 危険な操作の可能性: delete。destructiveHint申告あり（緩和付き）。導入側で実行前確認フローを用意し、対象範囲を限定してください
  - 直し方: 申告済みのため受入は止めません。導入側で実行前確認フローと対象範囲の限定を用意してください
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## index_status — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（258文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: project, format
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## check_index_coverage — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（142文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: project, paths, path_limit, path_offset, scopes, scope_limit, scope_offset, diagnostics, format
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## detect_changes — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（63文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: project, scope, depth, seed_limit, seed_offset, limit, impact_offset, impact_cursor, changed_limit, changed_offset, changed_cursor, module_limit, module_offset, module_cursor, since, format
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## manage_adr — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（59文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: project, section_limit, section_offset, format
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## ingest_traces — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（407文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: traces, project
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=True）

## サーバー単位チェック

- ✅ **起動コマンド** [STATIC-STDIO-001/info]: 直接起動（codebase-memory-mcp）
- ✅ **引数のシークレット** [STATIC-STDIO-002/info]: 引数にシークレットらしき文字列なし

## 総合判定: WARN

## 総合（主スコア）: B（1280/1455、交渉リビジョン 2025-11-25 基準）

> 総合判定の基準：fail（強い指示埋め込み・申告矛盾・申告なしの危険操作・readOnly申告違反）が1件でもあれば FAIL、warn（説明不足・未申告・destructiveHint申告済みの危険操作・弱い指示パターンのみ・認証なしで接続可能なリモート等）のみなら WARN、どちらも無ければ PASS。接続失敗はFAILではなく「判定不能」とします。スコアとは別に、受入を止めるべき問題があるかを示します。

## 移行準備度（別枠・主スコアに含めない）

- server/discover 未実装：2026-07-28 の modern クライアントの一部から接続できない可能性があります
- initialize 前提のセッション型です。ステートレス化（リクエストごとの _meta）への移行要否を確認してください

> スコアは受入判断の目安です。判定（PASS/WARN/FAIL/判定不能）とあわせて読んでください。