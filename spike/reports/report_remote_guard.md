# MCPサーバー検証レポート

- 対象: `http://127.0.0.2:9/mcp`（streamable-http）
- 認証（OAuth / Bearer等）は未対応です。認証が必要なサーバーには接続できません
- era分類: **unknown**
- 交渉リビジョン（主スコアの基準）: 接続失敗
- ツール数: 0
- 実行レイヤー: 第1層（静的）
- リモートのため静的チェックのみ（tools/list）。動的チェックはローカル起動サーバーのみ実行します（安全原則、解除不可）
- ⚠️ リモートURLのため第2層（動的チェック）は実行しません。静的チェック（tools/list）のみを行います（安全原則：動的チェックはローカル起動サーバーのみ、解除不可）
- 判定辞書: rules/dictionaries.json

## 検証カバレッジ（監査3層）

- 第1層「入れる前の審査」：**今回カバー**（静的チェック＋リビジョン別チェック＋トランスポート固有チェック）
- 第2層「入れた後の振る舞い」：未カバー（リモートのため実行しません。ローカルに起動したサーバーに対して --layers 1,2 で実行できます）
- 第3層「記録の正しさ」：未カバー（--layers 3 --audit-log <path> で実行できます）

## era判定の根拠

- auto接続：失敗（ExceptionGroup: unhandled errors in a TaskGroup (1 sub-exception)）
- legacy接続：失敗（ExceptionGroup: unhandled errors in a TaskGroup (1 sub-exception)）

## 総合判定: FAIL（接続失敗のため判定不能）

- どちらの経路でも接続できませんでした。起動コマンドとサーバーの標準エラー出力を確認してください