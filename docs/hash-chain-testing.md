# Hash Chain Testing for MCP Audit Proxy
（MCP Audit Proxy におけるハッシュチェーンのテスト設計）

## 1. このドキュメントの目的(Purpose of This Document)

### 日本語

本ドキュメントは、MCP Audit Proxy のハッシュチェーン機能に対する
**テストの目的・検証範囲・期待される動作・保証範囲**を明確にすることを目的とします。

MCP Audit Proxy は、MCP Client と MCP Server の間で発生した
監査イベントを記録し、後からその記録の整合性を検証できる仕組みを目指しています。

ハッシュチェーンは、この監査証跡の信頼性を支える中核技術です。

本ドキュメントでは、以下を明確にします。

* ハッシュ計算の正しさをどのように検証するか
* イベント間の連続性をどのように検証するか
* 監査イベントの改ざんをどのように検知するか
* Proxy の再起動を含むチェーンをどのように検証するか
* 保存済み監査ログをどのように検証するか
* テストによって保証できる範囲と保証できない範囲

本ドキュメントは、個々のテストコードの実装手順ではなく、
**監査機能の品質をどのような観点で検証するのか**を説明する文書です。

### English

This document defines the **purpose, scope, expected behavior, and assurance boundaries**
of hash chain testing in MCP Audit Proxy.

MCP Audit Proxy aims to record audit events occurring between MCP Clients
and MCP Servers and enable subsequent integrity verification.

The hash chain is a core mechanism supporting the reliability of these audit records.

This document clarifies:

* How hash calculation correctness is verified
* How continuity between audit events is verified
* How tampering with audit events is detected
* How hash chains spanning proxy restarts are verified
* How persisted audit logs are validated
* What the tests can and cannot guarantee

This document focuses on **testing objectives and assurance principles**,
rather than individual test implementation procedures.

---

## 2. テストの基本原則(Core Testing Principles)

### 日本語

ハッシュチェーンのテストは、以下の原則に基づきます。

1. **正常な監査イベントは正しく検証できること**
2. **改ざんされた監査イベントは検証に失敗すること**
3. **イベント間の連続性が破壊された場合に検知できること**
4. **再起動による正当なチェーンの切り替えを許容すること**
5. **異常の種類ごとに独立した検証ができること**
6. **保存済み監査ログを検証時に自動修復しないこと**

特に重要なのは、正常系と異常系の両方を検証することです。

正常なイベントを受け入れられるだけでは、監査機能として十分ではありません。

一方、異常なイベントを拒否できても、
正常なイベントまで拒否してしまう実装では実用性がありません。

そのため、**正常な記録を受け入れ、不正な記録を拒否すること**を
テストの基本方針とします。

### English

Hash chain testing follows these principles:

1. Valid audit events must pass verification.
2. Tampered audit events must fail verification.
3. Broken continuity between events must be detected.
4. Legitimate chain transitions caused by proxy restarts must be accepted.
5. Different failure conditions must be tested independently.
6. Persisted audit records must not be automatically repaired during verification.

Both positive and negative testing are essential.

Accepting valid records alone is insufficient for an audit system.

Similarly, rejecting invalid records is not useful if valid records
are also incorrectly rejected.

The fundamental objective is to **accept valid evidence and reject invalid evidence**.

---

## 3. テスト対象の構成(Test Architecture)

### 日本語

ハッシュチェーンのテストは、機能上の責務に応じて3つに分類します。

| テスト分類 | 対象ファイル | 主な検証内容 |
|---|---|---|
| ハッシュ計算 | test_hasher.py | SHA-256ハッシュ生成とJSON正規化 |
| チェーン検証 | test_verifier.py | イベント間の整合性・連続性 |
| サンプル検証 | test_sample_events.py | 保存済み監査ログの整合性 |

共通のテストデータ生成処理は `conftest.py` に定義します。

ディレクトリ構成は以下のとおりです。

```text
tests/
└── hashchain/
    ├── conftest.py
    ├── test_hasher.py
    ├── test_verifier.py
    └── test_sample_events.py
```

各テストは、以下の実装モジュールを対象とします。

```text
src/
└── mcp_audit_proxy/
    └── hashchain/
        ├── canonical.py
        ├── hasher.py
        └── verifier.py
```

これにより、ハッシュ生成の問題とチェーン検証の問題を
独立して特定できる構成としています。

### English

Hash chain testing is divided into three functional categories.

| Test Category | Test File | Primary Responsibility |
|---|---|---|
| Hash Calculation | test_hasher.py | SHA-256 hashing and JSON canonicalization |
| Chain Verification | test_verifier.py | Event integrity and continuity |
| Sample Verification | test_sample_events.py | Integrity of persisted audit records |

Shared fixtures and test data generation functions are defined in `conftest.py`.

This separation allows failures in hash generation and chain verification
to be identified independently.

---

## 4. ハッシュ計算のテスト(Hash Calculation Testing)

### 日本語

ハッシュ計算のテストでは、監査イベントから生成されるハッシュ値が
一定のルールに従っていることを確認します。

MCP Audit Proxy では、監査イベントを正規化したうえで
SHA-256によるハッシュ値を生成します。

ハッシュ計算の対象からは、`hash` フィールド自身を除外します。

また、JSONのキー順序や不要な空白によって
ハッシュ値が変化しないように正規化処理を行います。

### 4.1. テスト項目

| テスト名 | 検証内容 |
|---|---|
| test_compute_event_hash_deterministic | 同じイベントから同じハッシュが生成される |
| test_hash_independent_of_key_order | JSONのキー順序に依存しない |
| test_hash_changes_when_event_changes | イベント内容の変更によりハッシュが変化する |
| test_hash_field_excluded | hashフィールド自身が計算対象外である |
| test_none_field_excluded | Noneのトップレベルフィールドが計算対象外である |

### 4.2. 決定性(Deterministic Hashing)

同一の監査イベントからは、常に同一のハッシュ値が生成される必要があります。

```text
Event A
   |
   v
Canonical JSON
   |
   v
SHA-256
   |
   v
Hash H1
```

同じイベントを再計算した場合も、結果は `H1` になります。

```text
Hash(Event A) = H1
Hash(Event A) = H1
```

この性質により、保存時と検証時のハッシュ値を比較できます。

### 4.3. JSON正規化(Canonicalization)

JSONオブジェクトでは、キーの記述順序が異なっていても
意味的には同じデータを表す場合があります。

```json
{
  "event_seq": 1,
  "event_type": "request_received"
}
```

```json
{
  "event_type": "request_received",
  "event_seq": 1
}
```

MCP Audit Proxy は、キーをソートした正規化JSONを生成するため、
これらのイベントから同じハッシュ値を計算できます。

ただし、現在の正規化処理は独自実装であり、
RFC 8785などの標準的なJSON正規化方式への準拠を意味しません。

### 4.4. 改ざんによるハッシュ変化

イベントの内容が変更された場合、
通常は異なるハッシュ値が生成されます。

```text
Original Event
      |
      v
    Hash H1

Modified Event
      |
      v
    Hash H2

H1 != H2
```

この性質は、監査イベントの改ざん検知に利用されます。

ただし、SHA-256の利用は暗号学的な衝突耐性を前提とするものであり、
任意の異なる入力について数学的に異なるハッシュ値を保証するものではありません。

### English

Hash calculation tests verify that audit event hashes follow
consistent and deterministic rules.

MCP Audit Proxy canonicalizes audit events before applying SHA-256.

The `hash` field itself is excluded from the calculation.

The tests verify:

* Deterministic hash generation
* Independence from JSON key ordering
* Hash changes when event content changes
* Exclusion of the hash field
* Exclusion of top-level fields containing `None`

These properties provide the foundation for subsequent integrity verification.

---

## 5. ハッシュチェーン検証のテスト(Hash Chain Verification Testing)

### 日本語

ハッシュチェーン検証では、個々のイベントのハッシュ値だけでなく、
**イベント同士が正しい順序で連結されていること**を確認します。

各イベントには、直前イベントのハッシュ値を示す
`prev_hash` が含まれます。

```text
Event 1
  prev_hash = GENESIS
  hash      = H1

Event 2
  prev_hash = H1
  hash      = H2

Event 3
  prev_hash = H2
  hash      = H3
```

検証時には、以下を確認します。

* 保存されたハッシュ値が再計算結果と一致すること
* `prev_hash` が直前イベントのハッシュと一致すること
* `event_seq` が定義された連番ルールに従うこと
* チェーン開始条件が正しいこと
* 再起動イベントが所定の条件を満たすこと

### 5.1. テスト項目

| テスト名 | 検証内容 |
|---|---|
| test_verify_valid_chain | 正常なチェーンを検証できる |
| test_detect_tampering | イベント内容の改ざんを検知する |
| test_detect_broken_prev_hash | prev_hashの不一致を検知する |
| test_detect_broken_sequence | event_seqの不連続を検知する |
| test_sequence_reset_without_chain_start | chain_startなしの連番リセットを検知する |
| test_initial_chain_start_required | 先頭イベントがchain_startでないチェーンを拒否する |
| test_initial_chain_start_seq | 先頭chain_startのevent_seqが1でない場合を拒否する |
| test_invalid_genesis | 不正なチェーン開始（GENESISでないprev_hash）を検知する |
| test_empty_chain | 空のチェーンを許容する |
| test_single_event | 単一イベントを検証できる |
| test_invalid_restart_sequence | 不正な再起動イベントの連番を検知する |
| test_verify_chain_with_restart | 再起動を含むチェーンを検証できる |
| test_trace_seq_interleaving | 複数trace_idのインターリーブを許容する |
| test_invalid_first_trace_seq | trace_seqの初出が1でない場合を拒否する（パラメータ化） |
| test_trace_seq_gap | trace_seqの欠番を検知する |
| test_trace_seq_duplicate | trace_seqの重複を検知する |
| test_missing_required_field | 必須フィールド欠落を検証エラーとして拒否する |
| test_chain_id_change_without_chain_start | chain_startなしのchain_id変更を拒否する |
| test_duplicate_chain_id | chain_idの再利用を拒否する |
| test_system_trace_seq_continues | _systemのtrace_seqがセグメントをまたいで継続することを許容する |
| test_system_trace_seq_reset_rejected | _systemのtrace_seqリセットを拒否する |

### 5.2. 正常なチェーンの検証(Valid Chain Verification)

正常なチェーンでは、すべてのイベントについて
ハッシュ値と前後の接続関係が一致します。

検証結果は正常終了となります。

現在の `verify_hash_chain()` は、
正常な場合に戻り値を返さず、例外を発生させません。

### 5.3. イベント改ざんの検知(Event Tampering Detection)

監査イベントの内容を変更すると、
保存済みハッシュと再計算したハッシュが一致しなくなります。

```text
Stored Hash   = H1
Computed Hash = H2

H1 != H2
```

この場合、検証処理は以下の例外を発生させます。

```python
HashChainVerificationError("Hash mismatch")
```

これにより、イベント内容の不整合を検知します。

### 5.4. チェーン接続異常の検知(Broken Link Detection)

イベントの `prev_hash` が直前イベントのハッシュと
一致しない場合、チェーンの連続性が失われています。

```text
Event 1
  hash = H1

Event 2
  prev_hash = INVALID
```

この場合、以下の例外を発生させます。

```python
HashChainVerificationError("prev_hash mismatch")
```

なお、この例外に到達するためには、
イベント自身のハッシュが正しい必要があります。

そのため、接続異常の単体テストでは、
変更後のイベントについてハッシュを再計算します。

### 5.5. イベント連番の検証(Event Sequence Verification)

`event_seq` は、チェーン内のイベント順序を検証するために使用します。

通常イベントでは、直前イベントから連番が1増加することを確認します。

```text
event_seq = 1
event_seq = 2
event_seq = 3
```

次のような不連続は異常です。

```text
event_seq = 1
event_seq = 99
event_seq = 3
```

この場合、以下の例外を発生させます。

```python
HashChainVerificationError("event_seq broken")
```

連番検証のテストでは、ハッシュ不一致によって
先に処理が終了しないよう、ハッシュ値を整合させたうえで
連番だけを不正にします。

これにより、**連番検証ロジックそのものが機能していること**を確認します。

### English

Hash chain verification tests validate both individual event integrity
and continuity between consecutive events.

Verification includes:

* Recalculation of event hashes
* Validation of previous-hash references
* Event sequence continuity
* Chain initialization rules
* Restart-related sequence rules

Different failure conditions are tested independently to ensure
that each verification rule operates as intended.

---

## 6. 再起動を含むチェーンのテスト(Restart and Chain Continuity Testing)

### 日本語

MCP Audit Proxy では、Proxyの再起動を監査上の重要なイベントとして扱います。

再起動後は、新しいチェーンセグメントを開始します。

この際、直前セグメントの最終ハッシュを継承することで、
再起動前後のイベントを論理的に連結します。

### 6.1. 再起動時のチェーン構造

```text
Previous Segment

Event 1
  event_seq = 1
  hash = H1

Event 2
  event_seq = 2
  hash = H2

        |
        v

Proxy Restart

        |
        v

New Segment

chain_start
  event_seq = 1
  prev_hash = H2
  hash = H3

Event 2
  event_seq = 2
  prev_hash = H3
  hash = H4
```

`chain_start` は、新しいチェーンセグメントの開始を表します。

通常イベントの連番リセットは許容されませんが、
`chain_start` による正当なリセットは許容されます。

### 6.2. 正常な再起動の検証

`test_verify_chain_with_restart` では、以下を確認します。

1. 再起動前のイベントが正常に連結されている
2. `chain_start` が直前のハッシュを継承している
3. `chain_start` の `event_seq` が1である
4. 再起動後のイベントが新しい連番で継続する

これにより、再起動を含むチェーンを
一連の監査記録として検証できることを確認します。

### 6.3. 不正な連番リセットの検知

`chain_start` を伴わずに `event_seq` が1へ戻った場合、
通常イベントの連番ルールに違反します。

この状態は、`test_sequence_reset_without_chain_start` で検証します。

### 6.4. 不正な再起動イベントの検知

`chain_start` の `event_seq` が1以外の場合、
現在の検証実装では異常として扱います。

この状態は、`test_invalid_restart_sequence` で検証します。

先頭イベントに対する検証（先頭が `chain_start` であること、その `event_seq` が1であること）は、
`test_initial_chain_start_required` と `test_initial_chain_start_seq` で検証します。

### English

Proxy restarts are treated as audit-significant events.

A new chain segment begins with a `chain_start` event.

The new segment inherits the final hash of the previous segment,
preserving logical continuity across restarts.

The tests verify:

* Valid restart transitions
* Preservation of previous-hash references
* Correct sequence reset at `chain_start`
* Detection of unauthorized sequence resets
* Rejection of invalid restart sequence numbers

These tests validate the currently implemented restart rules.

They do not establish that every possible restart or recovery scenario
is fully protected.

---

## 7. 境界値テスト(Boundary Condition Testing)

### 日本語

ハッシュチェーン検証では、通常の複数イベントだけでなく、
イベント数が少ない場合の動作も確認します。

現在は以下の境界値を検証します。

| テスト | 入力 | 期待結果 |
|---|---|---|
| test_empty_chain | 空のイベント配列 | 正常終了 |
| test_single_event | イベント1件 | 正常終了 |

### 7.1. 空のチェーン

現在の実装では、空のイベント配列を許容します。

```python
verify_hash_chain([])
```

この場合、検証対象が存在しないため正常終了します。

ただし、空のチェーンを許容することと、
監査イベントが存在しない状態を業務上正常と判断することは別です。

監査ログの欠落を検知するには、
期待されるイベント数や記録期間など、
別の検証情報が必要になります。

### 7.2. 単一イベント

単一イベントの場合、以下を確認します。

* イベント自身のハッシュが正しい
* `prev_hash` が `GENESIS` である

現在の実装では、単一イベントの連番に対する検証は限定的です。

### English

Boundary tests verify the behavior of empty and single-event chains.

An empty chain is currently accepted by the verifier.

A single-event chain is validated using its hash and genesis reference.

These tests describe the current implementation behavior.

They do not imply that missing audit records are acceptable
from an operational or compliance perspective.

---

## 8. 保存済み監査ログのテスト(Persisted Audit Log Testing)

### 日本語

ハッシュチェーンの検証には、次の2種類があります。

1. テスト実行時に生成したイベントを検証する
2. ファイルとして保存済みのイベントを検証する

両者は目的が異なります。

テスト実行時に生成するイベントは、
検証ロジックの個別機能を確認するために使用します。

一方、保存済み監査ログのテストでは、
**記録されたハッシュ値を変更せずに検証すること**が重要です。

### 8.1. テスト項目

| テスト名 | 検証内容 |
|---|---|
| test_sample_chain_valid | 保存済みサンプルの正常性 |
| test_sample_event_tampering | 保存済みイベントの改ざん検知 |
| test_sample_broken_link | 保存済みチェーンの接続異常検知 |

### 8.2. 正常なサンプルの検証

`test_sample_chain_valid` は、保存済みJSONを読み込み、
その内容を変更せずに検証します。

```python
verify_hash_chain(sample_events)
```

この検証では、保存済みハッシュを再計算して上書きしません。

なぜなら、検証時にハッシュ値を修復してしまうと、
元の監査記録に不整合が存在していた事実を
見逃す可能性があるためです。

### 8.3. サンプルの改ざん検知

`test_sample_event_tampering` は、
読み込んだイベントの内容を変更し、
検証処理が異常を検知することを確認します。

ただし、改ざん前のサンプルが正常でなければ、
テストが成功しても意図した改ざんを検知したとは限りません。

そのため、異常系テストでは、
改ざん前の正常性を確認することが推奨されます。

### 8.4. サンプルの接続異常検知

`test_sample_broken_link` は、
イベントの `prev_hash` を不正な値へ変更します。

現在のテストでは、検証例外が発生することを確認します。

ただし、変更後のハッシュを再計算していない場合、
接続異常ではなくハッシュ不一致が先に検出される可能性があります。

そのため、接続異常の検証を厳密に行うには、
ハッシュ値を整合させたうえで
`prev_hash mismatch` が発生することを確認する必要があります。

### English

Persisted audit log tests verify records loaded from existing JSON files.

Unlike generated test events, persisted records must not be repaired
during verification.

The tests cover:

* Validation of stored audit records
* Detection of event content modification
* Detection of broken hash references

Negative tests must begin with valid baseline data.

Otherwise, a test may pass because of an unrelated pre-existing error.

---

## 9. テストデータの管理(Test Data Management)

### 日本語

共通のテストデータは `conftest.py` で管理します。

主な役割は以下のとおりです。

| 定義 | 役割 |
|---|---|
| make_event | 正しいハッシュを持つイベントの生成 |
| event_factory | イベント生成関数の提供 |
| valid_chain | 正常な3イベントチェーンの生成 |
| sample_events | 保存済みサンプルJSONの読み込み |

### 9.1. 生成データと保存済みデータの分離

生成データは、特定の検証条件を再現するために使用します。

例えば、連番異常を検証する場合には、
ハッシュ値を正しく維持しながら `event_seq` だけを不正にします。

一方、保存済みデータは、
監査ログが記録された状態のまま検証される必要があります。

そのため、保存済みサンプルを読み込むfixtureでは、
ハッシュ値の再生成を行いません。

### 9.2. テストデータの独立性

pytestのfixtureを利用することで、
各テストが独立したイベントデータを使用できるようにします。

これにより、あるテストでイベントを変更しても、
別のテストの入力データに影響しない構成を目指します。

### English

Shared test data is managed through pytest fixtures in `conftest.py`.

Generated events are used to construct controlled test conditions.

Persisted sample events are loaded without modifying stored hashes.

Separating these responsibilities prevents test preparation
from concealing integrity failures.

---

## 10. テストの実行(Test Execution)

### 日本語

テストには `pytest` を使用します。

プロジェクトのルートディレクトリで以下を実行します。

```bash
uv run pytest -v
```

ハッシュチェーン関連のテストのみ実行する場合は、
以下を使用します。

```bash
uv run pytest tests/hashchain/ -v
```

### 10.1. テスト結果の確認

pytestの実行結果には、各テストの成否が表示されます。

* `PASSED`：期待した検証条件を満たした
* `FAILED`：期待した検証条件を満たさなかった
* `ERROR`：fixtureの準備など、テスト実行中にエラーが発生した

異常系テストの `PASSED` は、
不正なデータが正常として受け入れられたことを意味しません。

**期待した例外が発生した場合も、テストは成功となります。**

### 10.2. 現在のテスト構成

| テストファイル | テスト件数 |
|---|---:|
| test_hasher.py | 5 |
| test_verifier.py | 23 |
| test_sample_events.py | 4 |
| **合計** | **32** |

test_verifier.py の23件にはパラメータ化された異常系ケースを含みます。test_sample_events.py の4件は、サンプルチェーンの正常検証、スキーマ適合、改ざん検知、サンプルとスキーマの必須フィールド整合です。

### 10.3. 現在の実行結果

2026年12月11日時点で確認した実行結果は以下のとおりです。

| 項目 | 件数 |
|---|---:|
| 実行テスト | 32 |
| 成功 | 32 |
| 失敗 | 0 |

ハッシュチェーン仕様 v2（セグメント連番、chain_id / trace_seq 必須化、ハッシュ対象の固定7項目）への移行に伴い、サンプルは `regenerate_sample.py` で再生成し、保存済みサンプルの正常性を確認済みです。

以前に発生していた `test_sample_chain_valid` のハッシュ不一致は、旧サンプルのハッシュが旧仕様（`this_hash` を含む計算）で生成されていたことが原因であり、仕様 v2 への移行とサンプル再生成により解消しました。

### English

Tests are executed using pytest through `uv`.

The current suite contains 32 tests:

* 5 hash calculation tests
* 23 chain verification tests (including parameterized negative cases)
* 4 persisted sample tests

As of December 11, 2026, the latest reported execution result is:

* 32 passed
* 0 failed

The sample was regenerated for hash chain specification v2 (per-segment sequencing, required chain_id / trace_seq, fixed seven hash input fields), and the persisted sample's validity has been established. The earlier hash mismatch in `test_sample_chain_valid` was caused by the old sample having been generated under the previous hash specification and has been resolved.

---

## 11. テストによって保証できること(What the Tests Establish)

### 日本語

現在のテストでは、主に以下の動作を検証しています。

* 同一イベントから同一ハッシュが生成される
* JSONのキー順序に依存しない
* ハッシュ対象が固定7項目であり、metadata 等の任意フィールドが結果に影響しない
* イベント内容の変更をハッシュ不一致として検知する
* 直前イベントとの接続異常を検知する
* イベント連番（event_seq / trace_seq）の欠番・重複・逆行を検知する
* 初回起動を含め `chain_start` が必須であり、先頭イベントが `chain_start` でないチェーンを拒否する
* 正当な再起動によるセグメント開始を許容し、`chain_id` の再利用と `chain_start` なしの連番リセットを拒否する
* イベントの削除・並び替えを検知する
* 必須フィールド欠落を例外ではなく検証エラーとして拒否する
* 空および単一イベントの動作が現在の仕様に従う

これらは、**現在の実装におけるハッシュチェーンの基本的な整合性検証機能**を確認するものです。

ただし、テストが成功したことは、
あらゆる不正操作を検知できることを意味しません。

### English

The current tests establish the expected behavior of fundamental
hash chain integrity checks.

They verify deterministic hashing, event modification detection,
link continuity, sequence validation, and restart handling.

Successful execution demonstrates conformance to the tested conditions.

It does not prove resistance to every possible attack or failure scenario.

---

## 12. テストの保証範囲外(Testing Limitations)

### 日本語

現在のハッシュチェーンテストには、以下の制約があります。

### 12.1. 末尾イベントの削除

チェーンの最後のイベントを削除した場合、
残されたイベントだけでは削除を検知できないことがあります。

これを検知するには、期待される最終ハッシュや
イベント数などを別途保持する必要があります。

### 12.2. チェーン全体の再計算

攻撃者が監査ログ全体を書き換え、
すべてのハッシュを再計算できる場合、
チェーン内部の整合性だけでは改ざんを検知できません。

この問題に対応するには、以下の仕組みが必要になります。

* 外部アンカー
* 電子署名
* WORMストレージ
* 独立した監査システムへの最終ハッシュ保存

### 12.3. イベント時刻の正当性

現在のハッシュ計算には `event_time` が含まれます。

しかし、ハッシュが正しいことは、
記録された時刻が実際の発生時刻であることを意味しません。

また、現在の検証実装では、
イベント時刻の逆転や異常な時刻間隔を検証していません。

### 12.4. イベント内容の意味的な正当性

ハッシュチェーンは、イベント内容の整合性を検証します。

しかし、記録されたイベントが実際のMCP通信と一致するか、
あるいはMCP Serverの応答内容が正しいかまでは保証しません。

### 12.5. 監査ログの完全性

記録されなかったイベントは、
ハッシュチェーンだけでは復元できません。

また、チェーンが正常であっても、
すべてのMCP通信が記録されているとは限りません。

### English

The current tests do not guarantee:

* Detection of all tail truncation attacks
* Detection of complete chain rewriting
* Authenticity of recorded timestamps
* Semantic correctness of MCP requests or responses
* Completeness of all audit records
* Protection against privileged operators modifying the entire log

Additional controls such as external anchoring, digital signatures,
trusted timestamps, and independent storage are required
for stronger assurance.

---

## 13. 今後のテスト拡張(Future Testing Improvements)

### 日本語

今後は、監査ログの信頼性を高めるため、
以下のテストを段階的に追加します。

| 分類 | 追加するテスト | 目的 |
|---|---|---|
| イベント操作 | 中間イベントの削除 | チェーン欠落の検知 |
| イベント操作 | 不正なイベント挿入 | 連続性の検証 |
| イベント操作 | イベント順序の入れ替え | 順序異常の検知 |
| イベント操作 | 複数イベントの改ざん | 連鎖的な不整合の検知 |
| チェーン開始 | 先頭イベントの連番異常 | 初期条件の厳密化 |
| 再起動 | 不正なchain_startの挿入 | セグメント境界の検証 |
| 再起動 | 前回最終ハッシュの不一致 | 再起動前後の連続性確認 |
| 時刻 | event_timeの逆転 | 時系列整合性の確認 |
| データ形式 | 必須フィールドの欠落 | 不正な監査イベントの検知 |
| データ形式 | 不正な型のフィールド | 入力データの堅牢性確認 |
| 外部アンカー | 最終ハッシュの不一致 | チェーン全体の改ざん検知 |
| 永続化 | ログ保存・再読込 | 保存処理によるデータ変化の検知 |

### 13.1. テストの拡張方針

テストの追加にあたっては、単に件数を増やすのではなく、
以下を重視します。

1. 何を検証するテストなのかを明確にする
2. 正常系と異常系を区別する
3. 異常系では期待する例外の種類と理由を確認する
4. テスト間の依存関係を作らない
5. 保存済み監査ログを自動修復しない
6. 実装仕様とテストの期待値を一致させる

特に、**不正なイベントを検知した理由まで確認できること**を重視します。

### English

Future tests will cover more advanced integrity and failure scenarios.

Planned improvements include:

* Event deletion and insertion
* Event reordering
* Multi-event tampering
* Strict validation of initial chain conditions
* Invalid restart boundaries
* Timestamp consistency
* Missing or malformed event fields
* External anchor verification
* Persistence and reload integrity

The goal is not simply to increase test coverage.

Each test should verify a clearly defined integrity property
and distinguish the intended failure from unrelated errors.

---

## 14. 関連ドキュメント(Related Documents)

### 日本語

本ドキュメントは、以下の設計文書と関連します。

| ドキュメント | 内容 |
|---|---|
| [Conceptual Overview](concepts.md) | MCP Audit Proxyの基本概念 |
| [Architecture](architecture.md) | 全体構成と信頼境界 |
| [Audit Events Definition](audit-events.md) | 監査イベントの意味と粒度 |
| [Hash Chain Design](hash-chain.md) | ハッシュチェーンの設計原則 |

本ドキュメントは、特に `hash-chain.md` に記載された設計について、
**現在の実装でどのような検証が行われているか**を補足します。

### English

This document complements the existing MCP Audit Proxy documentation.

In particular, it connects the hash chain design principles
with the tests currently implemented to verify them.

---

## 15. 一文での定義(One-Sentence Definition)

### 日本語

> ハッシュチェーンのテストとは、
> 監査イベントの内容と順序が正しい場合には受け入れ、
> 不整合が存在する場合には検知できることを、
> 正常系・異常系の両面から確認する仕組みである。

### English

> Hash chain testing verifies that valid audit records are accepted
> and integrity violations are detected,
> through both positive and negative test scenarios.