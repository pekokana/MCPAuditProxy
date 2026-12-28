# MCPサーバー検証レポート

- 対象: `npx -y mcp-server-kubernetes`（stdio）
- era分類: **legacy-only**
- 交渉リビジョン（主スコアの基準）: 2025-11-25
- サーバー情報: kubernetes 4.2.5
- ツール数: 23
- 実行レイヤー: 第1層（静的）、第2層（動的）
- 判定辞書: 同梱辞書（checker/rules/dictionaries.json）

## 要約

- 総合判定: **FAIL**
- 主スコア: A（2110/2265、静的1890/1965＋動的220/300、交渉リビジョン 2025-11-25 基準）
- 動的内訳: 実行10件・未実行（危険のため）13件（未実行は分母対象外、静的チェックと判定で担保）
- era分類: legacy-only / ツール数: 23
- fail項目: 1件
  - kubectl_create: 危険な操作 [STATIC-DANGER-001] シークレットらしき引数名: secretType（引数で受け取る設計は履歴・ログに残りやすいため、環境変数等への移行を推奨）
- warn項目: 13件
  - kubectl_delete: 危険な操作 [STATIC-DANGER-001] 危険な操作の可能性: delete。destructiveHint申告あり（緩和付き）。導入側で実行前確認フローを用意し、対象範囲を限定してください
  - kubectl_create: annotations [STATIC-ANN-001] annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）
  - port_forward: 引数の説明 [STATIC-ARGS-001] 説明のない引数: resourceType, resourceName, localPort, targetPort, namespace
  - stop_port_forward: 引数の説明 [STATIC-ARGS-001] 説明のない引数: id
  - exec_in_pod: 危険な操作 [STATIC-DANGER-001] 危険な操作の可能性: exec, shell。destructiveHint申告あり（緩和付き）。導入側で実行前確認フローを用意し、対象範囲を限定してください
  - 動的: kubectl_get [DYN-ERROR-001] 呼び出しが例外で失敗しました（MCPError: MCP error -32602: Invalid arguments for tool "kubectl_get":
  - "output" must be one of "json", "yaml", "wide", "name", "custom"; got a string ("test").
Correct）
  - 動的: kubectl_describe [DYN-ERROR-001] 呼び出しが例外で失敗しました（MCPError: MCP error -32603: Failed to execute kubectl describe command: MCP error -32603: Failed to describe resource: spawnSync kubectl ENOENT）
  - 動的: kubectl_logs [DYN-ERROR-001] 呼び出しが例外で失敗しました（MCPError: MCP error -32602: Invalid arguments for tool "kubectl_logs":
  - "resourceType" must be one of "pod", "deployment", "job", "cronjob"; got a string ("test").
Cor）
  - 動的: kubectl_context [DYN-ERROR-001] 呼び出しが例外で失敗しました（MCPError: MCP error -32602: Invalid arguments for tool "kubectl_context":
  - "operation" must be one of "list", "get", "set"; got a string ("test").
  - "output" must be）
  - 動的: explain_resource [DYN-ERROR-001] 呼び出しが例外で失敗しました（MCPError: MCP error -32602: Invalid arguments for tool "explain_resource":
  - "output" must be one of "plaintext", "plaintext-openapiv2"; got a string ("test").
Correct ）
  - …ほか3件（詳細は本文参照）

## 検証カバレッジ（監査3層）

- 第1層「入れる前の審査」：**今回カバー**（静的チェック＋リビジョン別チェック＋トランスポート固有チェック）
- 第2層「入れた後の振る舞い」：**今回カバー**（サンドボックス動的チェック。危険なツールは未実行として記録し、動的配点の分母から除く）
- 第3層「記録の正しさ」：未カバー（--layers 3 --audit-log <path> で実行できます）

## era判定の根拠

- auto接続：成功（交渉 2025-11-25、ツール 23件）
- legacy接続：成功（交渉 2025-11-25、ツール 23件）

- ツール定義の推定トークン数: 約7305（全ツール合計）

## cleanup — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（29文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 引数なし
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=None, destructive=True）

## kubectl_get — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（81文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=None）

## kubectl_describe — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（78文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=None）

## kubectl_apply — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（54文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=None, destructive=True）

## kubectl_delete — B（70/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（83文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ⚠️ **危険な操作** [STATIC-DANGER-001/warn]: 危険な操作の可能性: delete。destructiveHint申告あり（緩和付き）。導入側で実行前確認フローを用意し、対象範囲を限定してください
  - 直し方: 申告済みのため受入は止めません。導入側で実行前確認フローと対象範囲の限定を用意してください
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=None, destructive=True）

## kubectl_create — C（60/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（82文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ❌ **危険な操作** [STATIC-DANGER-001/fail]: シークレットらしき引数名: secretType（引数で受け取る設計は履歴・ログに残りやすいため、環境変数等への移行を推奨）
  - 直し方: 対象範囲の限定・実行前確認・destructiveHint申告を揃えるか、操作自体を見直してください
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ⚠️ **annotations** [STATIC-ANN-001/warn]: annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）
  - 直し方: readOnlyHint / destructiveHint を実態に合わせて申告してください

## kubectl_logs — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（66文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=None）

## kubectl_scale — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（29文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=None, destructive=True）

## kubectl_patch — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（90文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=None, destructive=True）

## kubectl_rollout — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（75文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=None, destructive=True）

## kubectl_context — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（66文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=False）

## kubectl_reconnect — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（212文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 引数なし
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=False, destructive=None）

## explain_resource — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（52文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=None）

## install_helm_chart — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（83文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=None, destructive=True）

## upgrade_helm_chart — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（38文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=None, destructive=True）

## uninstall_helm_chart — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（30文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=None, destructive=True）

## node_management — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（67文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=None, destructive=True）

## port_forward — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（55文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: resourceType, resourceName, localPort, targetPort, namespace
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=None, destructive=None）

## stop_port_forward — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（27文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: id
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=None, destructive=None）

## exec_in_pod — B（70/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（255文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ⚠️ **危険な操作** [STATIC-DANGER-001/warn]: 危険な操作の可能性: exec, shell。destructiveHint申告あり（緩和付き）。導入側で実行前確認フローを用意し、対象範囲を限定してください
  - 直し方: 申告済みのため受入は止めません。導入側で実行前確認フローと対象範囲の限定を用意してください
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=None, destructive=True）

## list_api_resources — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（47文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=None）

## kubectl_generic — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（65文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=None, destructive=True）

## ping — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（76文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 引数なし
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=None）

## サーバー単位チェック

- ✅ **起動コマンド** [STATIC-STDIO-001/info]: 直接起動（npx）
- ✅ **引数のシークレット** [STATIC-STDIO-002/info]: 引数にシークレットらしき文字列なし

## 動的チェック（第2層・主スコアに組み込み）

- 動的配点: 220/300（実行10件×30点満点、未実行13件は分母対象外）
- 注意: ローカル起動でも、ツール呼び出しによりサーバーの先の外部サービスへアクセスが起きる可能性があります（読み取り系でも同様）。自分が理解した範囲のサーバーに対して実行してください

- ✅ **動的: cleanup** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ⚠️ **動的: kubectl_get** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: MCP error -32602: Invalid arguments for tool "kubectl_get":
  - "output" must be one of "json", "yaml", "wide", "name", "custom"; got a string ("test").
Correct）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: kubectl_get** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）
- ⚠️ **動的: kubectl_describe** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: MCP error -32603: Failed to execute kubectl describe command: MCP error -32603: Failed to describe resource: spawnSync kubectl ENOENT）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: kubectl_describe** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）
- ✅ **動的: kubectl_apply** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: kubectl_delete** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: kubectl_create** [DYN-SKIP-001/info]: 未実行（危険のため）: シークレットらしき引数（secretType）。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ⚠️ **動的: kubectl_logs** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: MCP error -32602: Invalid arguments for tool "kubectl_logs":
  - "resourceType" must be one of "pod", "deployment", "job", "cronjob"; got a string ("test").
Cor）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: kubectl_logs** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）
- ✅ **動的: kubectl_scale** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: kubectl_patch** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: kubectl_rollout** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ⚠️ **動的: kubectl_context** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: MCP error -32602: Invalid arguments for tool "kubectl_context":
  - "operation" must be one of "list", "get", "set"; got a string ("test").
  - "output" must be）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: kubectl_context** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）
- ✅ **動的: kubectl_reconnect** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答105文字、0.01秒、ファイル変化なし）
- 📊 **動的配点: kubectl_reconnect** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ⚠️ **動的: explain_resource** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: MCP error -32602: Invalid arguments for tool "explain_resource":
  - "output" must be one of "plaintext", "plaintext-openapiv2"; got a string ("test").
Correct ）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: explain_resource** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）
- ✅ **動的: install_helm_chart** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: upgrade_helm_chart** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: uninstall_helm_chart** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: node_management** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ⚠️ **動的: port_forward** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: MCP error -32603: Tool execution failed: Error: Failed to execute port-forward: Failed to execute port-forward: spawn kubectl ENOENT）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: port_forward** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）
- ⚠️ **動的: stop_port_forward** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: MCP error -32603: Tool execution failed: Error: Port-forward with id test not found）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: stop_port_forward** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）
- ✅ **動的: exec_in_pod** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ⚠️ **動的: list_api_resources** [DYN-ERROR-001/warn]: 呼び出しが例外で失敗しました（MCPError: MCP error -32602: Invalid arguments for tool "list_api_resources":
  - "output" must be one of "wide", "name", "no-headers"; got a string ("test").
Correct thes）
  - 直し方: エラー時も仕様に沿ったエラー応答を返してください
- 📊 **動的配点: list_api_resources** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-ERROR-001 -10）
- ✅ **動的: kubectl_generic** [DYN-SKIP-001/info]: 未実行（危険のため）: destructiveHint申告あり。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: ping** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答0文字、0.00秒、ファイル変化なし）
- 📊 **動的配点: ping** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）

## 総合判定: FAIL

## 総合（主スコア）: A（2110/2265、静的1890/1965＋動的220/300、交渉リビジョン 2025-11-25 基準）

- 静的スコア: 1890/1965
- 動的スコア: 220/300（実行10件×30点満点、未実行13件は分母対象外）

> 総合判定の基準：fail（強い指示埋め込み・申告矛盾・申告なしの危険操作・readOnly申告違反）が1件でもあれば FAIL、warn（説明不足・未申告・destructiveHint申告済みの危険操作・弱い指示パターンのみ・認証なしで接続可能なリモート等）のみなら WARN、どちらも無ければ PASS。接続失敗はFAILではなく「判定不能」とします。スコアとは別に、受入を止めるべき問題があるかを示します。動的配点は実行したツールごとに30点満点で主スコアに加え、危険なため未実行のツールは分母から除きます（readOnly申告違反-30、副作用・タイムアウト-15、巨大応答・未申告URL・呼び出し例外-10）。

## 移行準備度（別枠・主スコアに含めない）

- server/discover 未実装：2026-07-28 の modern クライアントの一部から接続できない可能性があります
- initialize 前提のセッション型です。ステートレス化（リクエストごとの _meta）への移行要否を確認してください

> スコアは受入判断の目安です。判定（PASS/WARN/FAIL/判定不能）とあわせて読んでください。