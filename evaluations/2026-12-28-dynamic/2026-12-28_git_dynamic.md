# MCPサーバー検証レポート

- 対象: `uvx mcp-server-git --repository /home/mntuser/mcp-lab/sandbox/repo`（stdio）
- era分類: **unknown**
- 交渉リビジョン（主スコアの基準）: 接続失敗
- ツール数: 0
- 実行レイヤー: 第1層（静的）、第2層（動的）
- 判定辞書: 同梱辞書（checker/rules/dictionaries.json）

## 要約

- 総合判定: **判定不能（接続失敗）**
- era分類: unknown / ツール数: 0
- fail項目: 0件
- warn項目: 1件
  - 動的チェック接続 [DYN-CONN-001] 接続失敗のため動的チェックは未実行です

- 推定理由: サーバーが起動時・接続時にエラーを出しました（stderr末尾を参照）

## 検証カバレッジ（監査3層）

- 第1層「入れる前の審査」：**今回カバー**（静的チェック＋リビジョン別チェック＋トランスポート固有チェック）
- 第2層「入れた後の振る舞い」：**今回カバー**（サンドボックス動的チェック。危険なツールは未実行として記録し、動的配点の分母から除く）
- 第3層「記録の正しさ」：未カバー（--layers 3 --audit-log <path> で実行できます）

## era判定の根拠

- auto接続：失敗（MCPError: Connection closed）
- legacy接続：失敗（MCPError: Connection closed）

## 接続失敗の詳細（判定不能）

- 推定理由: サーバーが起動時・接続時にエラーを出しました（stderr末尾を参照）
- auto接続時のサーバーstderr末尾:

```
Installed 32 packages in 39ms
ERROR:mcp_server_git.server:/home/mntuser/mcp-lab/sandbox/repo is not a valid Git repository
```

- legacy接続時のサーバーstderr末尾:

```
ERROR:mcp_server_git.server:/home/mntuser/mcp-lab/sandbox/repo is not a valid Git repository
```

## 動的チェック（第2層）

- 注意: ローカル起動でも、ツール呼び出しによりサーバーの先の外部サービスへアクセスが起きる可能性があります（読み取り系でも同様）。自分が理解した範囲のサーバーに対して実行してください

- ⚠️ **動的チェック接続** [DYN-CONN-001/warn]: 接続失敗のため動的チェックは未実行です
  - 直し方: サーバーが単独で起動できるか確認してください

## 総合判定: 判定不能（接続失敗）

> 総合判定の基準：接続失敗は「検査して不合格（FAIL）」ではなく「判定不能」として分けます。終了コードは判定不能=3、PASS/WARN/FAIL=0（レポート生成成功）、使い方エラー=2です。

- どちらの経路でも接続できませんでした。起動コマンドとサーバーの標準エラー出力を確認してください