# MVPスパイク（第2週スプリントの出発点）

2026-12-07に用意。MCPサーバー検証ツールの最初の技術ステップ
「サーバーに接続して tools/list を取得し、静的チェックを回す」が
実際に動くことを確認済みの最小コード。

## 動かし方

```bash
# 依存関係（mcp SDK 2.x）
uv venv && uv pip install mcp   # または pip install mcp

# デモサーバーに対して実行
python check_static.py -- python demo_server.py

# 実在のサーバーに対して実行（例：公式fetchサーバー）
pip install mcp-server-fetch
python check_static.py -- python -m mcp_server_fetch
```

実行すると `report.md` にスコア付きレポートが出力される。

## 中身

- `check_static.py`：STDIO接続 → tools/list 取得 → 静的チェック4種（説明の有無・長さ／引数の説明／危険ワード／指示埋め込み）→ トークン見積もり → Markdownレポート。チェックは関数分離してあるので、採点設計が固まったら差し替えられる。
- `demo_server.py`：品質のばらついた3ツールを持つデモサーバー（良い例／悪い例／危険な例）。
- `report_demo_sample.md`：デモサーバーの検証結果（総合C。危険なツールはF判定）。
- `report_fetch_sample.md`：公式fetchサーバーの検証結果（A判定）。

## 確認済みの事実（2026-12-07）

- Python MCP SDK 2.x で接続・tools/list 取得・レポート生成まで一通り動く。
- SDK 2.x では FastMCP が MCPServer に改名され、Tool の属性も `inputSchema` → `input_schema` に変わっている（v1のコードはそのままでは動かない）。
- docstring の Args 記述はJSONスキーマの引数説明に自動では反映されない（Annotated + Field(description=...) が必要）。「説明を書いたつもりでもスキーマに載っていない」ケースは実在し、検証ツールのチェック項目として意味がある。

## era検出の試作（2026-12-09追加）

仕様バージョン対応（設計：`../MCP検証ツール_仕様バージョン対応設計.md`）の検出層の試作。

- `era_probe.py`：auto（server/discover→fallback）と legacy（initialize固定）の2回接続で、対象を dual-era / modern-only / legacy-only / unknown に分類し、判定根拠をJSONで出す
- `legacy_only_server.py`：legacy-only のテスト用サーバー（生JSON-RPC、2025-06-18）
- `probe_demo_sample.json`：デモサーバーへの実行結果（dual-era と判定）

```bash
python era_probe.py -- python demo_server.py          # dual-era になる
python era_probe.py -- python legacy_only_server.py   # legacy-only になる
```

実測済みの事実：

- デモサーバーは auto で 2026-07-28、legacy で 2025-11-25 に接続できる
- dual-era サーバーの `server/discover` の supportedVersions には modern 分しか載らない。legacy 対応は initialize を試さないと分からない
- 既存 `check_static.py` の `ClientSession.initialize()` 経路は dual-era 相手でも 2025-11-25 止まり。modern 対応には `Client(mode="auto")` への移行が要る

## 土曜の出発点

1. このスパイクを自分の環境で動かす（上記コマンド）
2. `check_static.py` の接続層を `Client(mode="auto")` に移行し、era判定をレポート冒頭に追加する
3. チェック項目と採点を、コンセプト／バージョン対応設計と突き合わせて確定する
4. 実在サーバー数件でレポートサンプルを作る（era分類付き）

## 第2週スプリント版（2026-12-11夜更新）

`check_static.py` は dual-era 対応版に置き換えた（旧版は `check_static_v1_spike.py`）。

- auto／legacy の2回接続で era 分類（dual-era / modern-only / legacy-only / unknown）し、交渉リビジョン基準で採点する
- リビジョン別チェック：2025-03-26以降の annotations、2026-07-28 の discover／cache（ttlMs・cacheScope・resultType）
- STDIO固有チェック：シェル経由起動、引数中のシークレットらしき文字列
- レポート冒頭に監査3層のカバレッジと移行準備度（別枠）を明示する
- テストサーバーは3種：`demo_server.py`（dual-era）、`legacy_only_server.py`（legacy-only）、`modern_only_server.py`（modern-only、2026-12-11新規）
- 実行証拠は `reports/`（レポート6件＋era判定JSON3件）。mcp SDK 2.3.0 で確認済み

```bash
python check_static.py --out reports/report_demo_era.md -- python demo_server.py
python check_static.py --out reports/report_modern_era.md -- python modern_only_server.py
python check_static.py --out reports/report_fetch_era.md -- python -m mcp_server_fetch
```
