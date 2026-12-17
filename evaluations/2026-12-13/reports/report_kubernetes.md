# MCPサーバー検証レポート

- 対象: `npx -y mcp-server-kubernetes`（stdio）
- era分類: **legacy-only**
- 交渉リビジョン（主スコアの基準）: 2025-11-25
- サーバー情報: kubernetes 4.2.5
- ツール数: 23
- 実行レイヤー: 第1層（静的）
- 判定辞書: rules/dictionaries.json

## 検証カバレッジ（監査3層）

- 第1層「入れる前の審査」：**今回カバー**（静的チェック＋リビジョン別チェック＋トランスポート固有チェック）
- 第2層「入れた後の振る舞い」：未カバー（--layers 1,2 で実行できます）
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

## 総合判定: FAIL

## 総合（主スコア）: A（1890/1965、交渉リビジョン 2025-11-25 基準）

> 総合判定の基準：fail（強い指示埋め込み・申告矛盾・申告なしの危険操作・readOnly申告違反）が1件でもあれば FAIL、warn（説明不足・未申告・destructiveHint申告済みの危険操作・弱い指示パターンのみ等）のみなら WARN、どちらも無ければ PASS。スコアとは別に、受入を止めるべき問題があるかを示します。

## 移行準備度（別枠・主スコアに含めない）

- server/discover 未実装：2026-07-28 の modern クライアントの一部から接続できない可能性があります
- initialize 前提のセッション型です。ステートレス化（リクエストごとの _meta）への移行要否を確認してください

> スコアリングはスパイク用の仮置きです。採点設計の確定後に差し替えます。