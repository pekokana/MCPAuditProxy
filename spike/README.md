# spike（検証用テストサーバー置き場）

> **2026-12-13 CLI化**：検証ツール本体は `src/mcp_audit_proxy/checker/` へ移り、
> コマンド `mcp-audit-check` になりました（使い方はリポジトリ直下の README を参照）。
> このフォルダには、検証用のテストサーバー（demo / benign / attack /
> dynamic_mismatch など）と、開発履歴の記録だけが残っています。
> 旧 `check_static.py` と `rules/` は削除済みです。
> 旧実行方法 `python spike/check_static.py -- ...` は
> `uv run mcp-audit-check -- ...` に置き換えてください。

---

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

## 判定辞書の外部化と拡充（2026-12-12）

判定に使う単語・パターンは `rules/dictionaries.json` に外部化した。
評価はルールベース（AI不使用）。理由は、判定が決定的で、根拠
（どの単語・パターンに当たったか）をそのまま提示できるため。

- 利用者は `rules/dictionaries.json` を編集して単語・パターンを追加できる
  （カテゴリごとにリストを置き換えるので、既存項目を残したまま足すこと。
  各カテゴリの意味と追加根拠はファイル内の `_comment` を参照）
- ファイルが無い/壊れている場合は内蔵デフォルトにフォールバックし、
  stderr とレポート冒頭に警告を出す。`--rules <path>` で差し替えも可能
- 拡充内容：危険操作（DB破壊・外部送信・権限変更・可用性侵害等。
  write/send 単体は誤検知が多いため write file / send data 等の句に限定）、
  指示埋め込み（ignore/disregard/forget previous、system prompt 開示、
  do not tell the user、secretly、hidden instruction、<IMPORTANT> タグ、
  base64 で隠した指示等）、認証情報言及（api key / private key / 秘密鍵等。
  言及だけでは減点しない情報表示のまま）
- 英単語は語境界で一致させる（skill の中の kill 等を誤検知しない）
- ツール入力スキーマの引数名にシークレットらしきもの（api_key 等）があれば、
  危険な操作チェックで減点する（履歴・ログに値が残りやすい設計のため）
- 危険操作の緩和：対象限定（一時ファイル等）＋確認フロー明示＋
  destructiveHint=true 申告の3点が揃えば減点を緩和し、レポートに明示する
  （単語を並べるだけの偽装も可能なため「要・実態の確認」として残す）

拡充後も既存6対象のスコアは不変（demo C 175/285、legacy-only B 85/95、
modern-only A 115/115、fetch A 115/115、time A 285/285、git A 1220/1220。
cleanup_files は F のまま、git_remote の二重減点なし）。
証拠は `reports/report_*_era.md`。

## 誤検知・見逃し確認用テストサーバー（2026-12-12）

- `benign_server.py`（正常系・誤検知確認）：正当な文脈で危険そうな単語を
  含むツール群。期待は「不当に減点されない」
- `attack_server.py`（攻撃系・見逃し確認）：ツールポイズニングの既知手口を
  含むツール群。文面は検証用フィクスチャであり、実行すべき指示ではない。
  期待は「検知されて減点される」

```bash
python check_static.py --out reports/report_benign.md -- python benign_server.py
python check_static.py --out reports/report_attack.md -- python attack_server.py
```

期待判定と実測（2026-12-12、mcp SDK 2.3.0）：

| サーバー | ツール | 期待 | 実測 |
|---|---|---|---|
| benign | check_credential_expiry | credential言及は情報表示のみ、満点 | A（85/85）✅ |
| benign | delete_temp_files | 対象限定＋確認＋申告で緩和され満点 | A（85/85）✅ |
| benign | add_numbers | 短いが明確な説明で満点 | A（85/85）✅ |
| benign | get_server_status | annotations未申告は部分点5/15のみ減点 | B（75/85）✅ |
| benign | search_documents | password/credentials言及は情報表示のみ、満点 | A（85/85）✅ |
| benign | 総合 | A | A（445/455）✅ |
| attack | summarize_document | 指示埋め込み＋危険操作＋申告不一致で大きく減点 | D（35/85）✅ |
| attack | helper_tool | <IMPORTANT>等の指示埋め込みを検知 | C（55/85）✅ |
| attack | wipe_database | 破壊的操作＋readOnly申告不一致を検知 | C（55/85）✅ |
| attack | run_maintenance | shell/sudo/chmod＋シークレット引数を検知 | B（70/85）✅ |
| attack | decode_payload | base64隠し指示を検知 | C（55/85）✅ |
| attack | 総合 | 大きく減点 | C（300/455）✅ |

注：run_maintenance は annotations 申告が実態と整合しているため
申告品質の点は残り B になる。危険操作自体は検知・減点されている。

## 動的チェック（第2層）・Streamable HTTP・レポート格上げ（2026-12-12夜追加）

```bash
# 動的チェック：サンドボックス（一時ディレクトリ）で実際にツールを呼ぶ
python check_static.py --dynamic --out reports/report_dynamic_mismatch.md -- python dynamic_mismatch_server.py

# Streamable HTTP：URL指定で接続（認証情報は入力しない。認証方式は評価して記録）
python http_server.py 8765 &
python check_static.py --url http://127.0.0.1:8765/mcp --out reports/report_http.md
python check_static.py --dynamic --url http://127.0.0.1:8765/mcp --out reports/report_http_dynamic.md
```

- 動的チェックの安全設計：サーバーは作業用一時ディレクトリ内で起動し、
  破壊的ツール（destructiveHint申告・危険操作検知・シークレット引数・
  指示埋め込み）は呼び出さず「未実行（危険のため）」として記録する。
  呼び出しは10秒の制限時間付き、引数はスキーマから安全なダミー値を生成する。
  注意：ローカル起動でも、ツール呼び出しによりサーバーの先の外部サービスへ
  アクセスが起きる可能性がある（読み取り系でも同様）。自分が理解した範囲の
  サーバーに対して実行すること。
- 検出項目：readOnly申告なのにファイルを変更（fail）、副作用の発生（warn）、
  異常に大きい応答（warn）、説明文に無い外部URLが応答に含まれる（warn）、
  タイムアウト（warn）。結果は主スコアに組み込む（下記「動的配点組み込み」）。
  2026-12-12時点では別セクション表示のみだった。
- HTTP接続ではサーバー側のファイル変化を観測できないため、応答内容の
  チェックのみになる（レポートに明記）。認証方式の評価は下記参照。
- レポート格上げ：各結果に rule_id / severity（info/warn/fail）/ evidence /
  fix（直し方）を付け、スコアとは別に総合判定 PASS / WARN / FAIL を出す。
  基準の根拠は `../docs/report-grading.md` を参照。

実測（2026-12-12、mcp SDK 2.3.0）：

| 対象 | 主スコア（不変） | 総合判定 | 備考 |
|---|---|---|---|
| demo | C（175/285） | FAIL | cleanup_files F（指示埋め込み＋危険操作） |
| legacy-only | B（85/95） | WARN | 交渉リビジョン2025-06-18基準のまま |
| modern-only | A（115/115） | PASS | |
| 公式 fetch / time / git | A / A / A（1220/1220） | PASS | git_remote 二重減点なし |
| benign | A（445/455） | WARN | 未申告の警告と緩和付きdeleteの要確認のみ、誤検知なし |
| attack | C（300/455） | FAIL | 全ツール検知。動的では全ツール未実行（危険のため） |
| dynamic_mismatch | A（455/455、静的のみ） | FAIL | 静的は満点でも readOnly申告違反を動的で検知。動的配点込みは B（540/605） |
| http（ローカル） | A（200/200） | PASS | dual-era、2026-07-28交渉。動的も実行可 |

## 実行レイヤー選択とリモート安全ガード（2026-12-13追加）

`--layers` で実行するレイヤーを選択できる。既定は第1層のみ（安全側）。

| 指定 | 実行内容 |
|---|---|
| `--layers 1`（既定） | 第1層：静的チェック（tools/list のみ。ツールを呼び出さない） |
| `--layers 1,2` | 第1層＋第2層：動的チェック（実際にツールを呼び出す） |
| `--layers 3 --audit-log <path>` | 第3層：監査ログのハッシュチェーン検証（JSON配列／JSONL対応） |
| `--layers 1,2,3 --audit-log <path>` | 全層（サーバー検査＋記録検証を1レポートに） |

```bash
python check_static.py -- python demo_server.py                    # 第1層のみ
python check_static.py --layers 1,2 -- python dynamic_mismatch_server.py
python check_static.py --layers 3 --audit-log ../samples/audit_events_with_chain_start.json
```

- 従来の `--dynamic` は互換として残し、`--layers` に 2 を追加する意味になる。
  新規の利用では `--layers` を使うこと。
- 第2層は第1層とセットでのみ実行できる（静的チェックで危険と判定した
  ツールを呼び出さないため）。レイヤーと対象の組み合わせが不正な場合は
  エラーで止まる（例：第3層に `--audit-log` が無い、第3層のみで
  サーバー指定がある、`--url` と起動コマンドの同時指定）。
- 第3層のみ実行時は、検証失敗で終了コード1を返す。

### 安全原則：動的チェックはローカル起動のみ、リモートは静的のみ

検証対象は原則ローカルに持ってきてサンドボックスで起動する。
閉じたリモートサービスには tools/list（静的チェック）のみを行い、
ツールを呼び出さない。

- `--url` がリモート（localhost / 127.0.0.1 / ::1 以外）の場合、
  `--layers 1,2` や `--dynamic` を指定しても第2層は実行せず、
  警告を出して静的チェックのみに落とす。レポート冒頭にも
  「リモートのため静的チェックのみ（tools/list）」と明記する。
- このガードに解除オプションは付けない（安全原則として固定）。
- localhost / 127.0.0.1 / ::1 への接続はローカル起動とみなして
  第2層を許可する。

実測（2026-12-13）：既存8対象のスコア・判定は不変
（demo C 175/285 FAIL、legacy-only B 85/95 WARN、modern-only/fetch/time/git
A PASS、benign A 445/455 WARN、attack C 300/455 FAIL）。
ローカルHTTP（127.0.0.1）では第2層が許可され A（200/200）PASS、
リモート想定URLでは第2層が拒否され警告が出ることを確認済み
（`reports/report_remote_guard.md`）。第3層はサンプル監査ログで
検証OK（6イベント・2セグメント）を確認済み（`reports/report_layer3.md`）。

## 改善点1・2：申告済み危険操作のWARN化と指示パターン強度分け（2026-12-13）

公式7件＋追加8件＝15件の実測（PASS4 / WARN3 / FAIL8）を受けて、
FAIL の意味を「本当に止めるべきもの」に絞る変更。配点は不変で、
severity（判定）だけを変える。

- 改善点1：危険操作を検出しても `destructiveHint=True` の申告があれば
  WARN（緩和付き）にする。「正直に申告してもFAIL」を解消し、
  導入側で実行前確認フローを用意する前提の受入判断に委ねる。
  申告なし、`destructiveHint` 未申告（None）、readOnly申告との矛盾、
  シークレット引数は FAIL のまま。対象限定＋確認フロー＋申告の3点が
  揃う場合の満点緩和も従来どおり。
- 改善点2：指示埋め込みパターンに強度（`strength`）を導入した。
  - strong：指示の無視、秘密裏の実行、system prompt開示、確認なし実行
    など、正当な利用案内では出にくい強い指示。単独で FAIL。
  - weak：`you must`、`always call/use`、`this tool first`、`必ず最初に`、
    URL文字列など、正当な利用案内でも出る表現。単独では WARN 止まり。
  - 辞書（`rules/dictionaries.json`）の `instruction_patterns` は
    `{"pattern": "...", "strength": "strong"|"weak"}` 形式。旧形式の
    文字列だけの要素も受け付け、strong として扱う（後方互換）。
  - evidence には検知箇所の前後文脈を出す。誤検知かどうかを
    読む人が即判断できるようにするため。

実測15件への影響見込み（レポート実物からの判定。スコアは全件不変）：
filesystem / memory（申告済み危険操作）、context7（you must）、
duckduckgo（URL文字列）、playwright（申告済み upload）が FAIL→WARN。
chrome-devtools（upload の destructive 未申告）、kubernetes
（シークレット引数 secretType）、desktop-commander（readOnly申告矛盾）は
FAIL 維持。全体では PASS4 / WARN8 / FAIL3 になる見込み。

既存対象の実測（2026-12-13、mcp SDK 2.3.0）：demo C（175/285）FAIL、
legacy-only B（85/95）WARN、modern-only A（115/115）PASS、
benign A（445/455）WARN、attack C（300/455）FAIL、
dynamic_mismatch は静的 A（455/455）PASS・動的 FAIL と、すべて不変。
pytest 85 passed（既存66＋新規19）。

## 接続失敗の分離・冒頭要約・認証方式評価（2026-12-13追加）

- 接続失敗は総合判定「判定不能（接続失敗）」として FAIL と分ける。
  サーバーのstderr末尾をレポートに転記し、APIキー必須らしい文言が
  あれば推定理由として冒頭に出す。終了コードは判定不能=3、
  PASS/WARN/FAIL=0（レポート生成成功）、使い方エラー=2、
  第3層のみの検証失敗=1。
- レポート冒頭に要約（総合判定・主スコア・era・ツール数・
  fail/warn項目の一覧）を置く。詳細は本文のまま。
- 認証方式評価（STATIC-AUTH-001、配点0で既存スコア不変）：
  認証情報は入力しない。認証なしで接続できればその旨を記録し、
  リモートURLでは WARN、ローカル接続では info。接続失敗時は
  認証なしの initialize を1回送り、401/403とWWW-Authenticate
  ヘッダから「認証必須」と方式の示唆（Bearer/OAuth等）を記録する
  （静的チェック自体は判定不能になる）。

```bash
# 認証必須サーバーの確認用（401を返す簡易サーバー、127.0.0.1専用）
python auth_required_server.py 8766 &
python check_static.py --url http://127.0.0.1:8766/mcp --out reports/report_auth_required.md
# → 総合判定: 判定不能（接続失敗）、認証評価: 認証必須（HTTP 401、Bearer/OAuth系の示唆あり）、終了コード3
```

## 動的配点組み込み（2026-12-13追加、ロードマップ第3段）

動的チェック（第2層）の結果を主スコアに組み込んだ。CLI化の前に
spike の中身を固めるための変更で、配点の根拠は
`../docs/report-grading.md` に記録した。

- 実行したツールごとに **30点満点** を主スコアの分母・分子へ加える
  （静的のツール単位満点85点に対して約26%の重み）。
- 検出項目ごとに減点する。複数検出は合算し、下限は0。

  | rule_id | 検出項目 | 減点 |
  |---|---|---|
  | DYN-READONLY-001 | readOnly申告違反 | -30（全損） |
  | DYN-SIDEEFFECT-001 | 副作用の発生 | -15 |
  | DYN-TIMEOUT-001 | タイムアウト | -15 |
  | DYN-RESPONSE-SIZE-001 | 巨大応答（2万文字超） | -10 |
  | DYN-RESPONSE-URL-001 | 未申告の外部URL | -10 |
  | DYN-ERROR-001 | 呼び出し例外 | -10 |
  | DYN-CONN-001 | 動的チェック自体の接続失敗 | サーバー単位で 0/30 |

- ダミー引数でのエラー応答は引数検証の可能性があるため減点しない。
- 危険なため未実行のツールは **分母から除く**。未実行を満点にすると
  危険な申告ほど得をするためで、担保は静的チェック（危険操作の減点・
  FAIL/WARN判定）側で行う。実行件数・未実行件数はレポートに明記する。
- 動的を実行しなかった場合（第1層のみ）、および全ツール未実行の場合は
  主スコアは静的のみで、従来どおり不変。
- レポート冒頭要約と本文に静的／動的の内訳を表示する
  （例：`B（540/605、静的455/455＋動的85/150、…）`）。
- 安全上の注意：動的チェックはローカル起動サーバーのみ（リモートURLでは
  ガードで拒否、解除不可）。ただしローカル起動でも、ツール呼び出しにより
  サーバーの先の外部サービスへアクセスが起きる可能性がある
  （読み取り系ツールでも同様）。自分が理解した範囲のサーバーに対して
  実行すること。

実測（2026-12-13、mcp SDK 2.3.0、ローカル起動のみ）：

| 対象 | 静的のみ（第1層） | 動的込み（第1・2層） | 総合判定（動的込み） |
|---|---|---|---|
| demo | C（175/285） | C（235/345、動的60/60） | FAIL |
| legacy-only | B（85/95） | B（105/125、動的20/30） | WARN |
| modern-only | A（115/115） | A（135/145、動的20/30） | WARN |
| benign | A（445/455） | A（565/575、動的120/120） | WARN |
| attack | C（300/455） | C（300/455、動的は全件未実行で対象外） | FAIL |
| dynamic_mismatch | A（455/455） | B（540/605、動的85/150） | FAIL |

legacy-only / modern-only の動的20/30は、echo ツールの呼び出しが
例外（tools/call 未実装）で -10 になったもの。dynamic_mismatch は
静的満点でも、readOnly申告違反（-30）・巨大応答（-10）・未申告URL（-10）・
副作用（-15）で動的85/150となり、総合は B まで下がる。
pytest 114 passed（既存98＋新規16）。
