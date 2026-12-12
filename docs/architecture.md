# Architecture of MCP Audit Proxy
(MCP監査プロキシのアーキテクチャ)


## 1. Purpose of This Document（このドキュメントの目的）

### 日本語

本ドキュメントは、**MCP Audit Proxy の全体アーキテクチャ**を説明し、
「なぜこの Proxy が *監査・法務・セキュリティの観点で信頼できるのか*」を
**構造レベルで理解できるようにする**ことを目的とします。

特に以下を明確にします。

* MCP Client / Proxy / MCP Server 間で **何が起きているか**
* **どこが信頼境界で、何を証拠として残すのか**
* ハッシュチェーンが **どこで・なぜ組み込まれているか**

実装詳細ではなく、**設計上の意図と責任分界点**を説明する文書です。

### English

This document explains the **overall architecture of MCP Audit Proxy**
and aims to make it clear **why this proxy can be trusted from audit, legal, and security perspectives**.

Specifically, it clarifies:

* What happens between MCP Client, Proxy, and MCP Server
* Where **trust boundaries** exist and what is recorded as evidence
* Where and why the **hash chain** is integrated

This document focuses on **architectural intent and responsibility boundaries**,
not low-level implementation details.



## 2. 全体構成（High-Level Architecture Overview）

```mermaid
graph TD
    Client[MCP Client<br/>（Untrusted）]
    Proxy[MCP Audit Proxy<br/>（Root of Trust）]
    Server[Real MCP Server<br/>（Partially Trusted）]

    Client -->|JSON-RPC Request| Proxy
    Proxy -->|Forwarded Request| Server
    Server -->|JSON-RPC Response| Proxy
    Proxy -->|Returned Response| Client

    subgraph Trusted Zone
        Proxy
    end
```

### 日本語

MCP Audit Proxy は、**MCP Client と実際の MCP Server の間に配置される中継コンポーネント**です。

Client から見ると通常の MCP Server と同じ振る舞いをしますが、
内部では以下を同時に実現します。

* リクエスト／レスポンスの **透過的中継**
* 監査イベントの生成
* 改ざん検知可能な **ハッシュチェーンログの構築**

### English

MCP Audit Proxy is an **intermediary component placed between the MCP Client and the real MCP Server**.

From the client’s perspective, it behaves like a normal MCP Server.
Internally, it simultaneously provides:

* Transparent request/response forwarding
* Generation of audit events
* Construction of a **tamper-evident hash-chained log**


## 3. 信頼境界の定義（Trust Boundaries）

### 日本語

本アーキテクチャでは、以下を **信頼境界（Trust Boundary）** として定義します。

* **MCP Client**：信頼しない

  * リクエスト内容は捏造・誤用の可能性がある
* **MCP Audit Proxy**：信頼の起点

  * 証拠生成と記録の責任主体
* **Real MCP Server**：部分的に信頼

  * 応答内容は記録するが、正当性は Proxy が担保しない

> **「Proxy に到達した事実」以降のみが監査可能領域**です。

### English

This architecture defines the following **trust boundaries**:

* **MCP Client**: Untrusted

  * Requests may be forged or misused
* **MCP Audit Proxy**: Root of trust

  * Responsible for evidence generation and recording
* **Real MCP Server**: Partially trusted

  * Responses are recorded, but their correctness is not guaranteed by the proxy

> Only events **observed by the proxy** are considered auditable.



## 4. 中核コンポーネント（Core Components）

### 日本語

MCP Audit Proxy は、論理的に以下のコンポーネントから構成されます。

* **Protocol Adapter**

  * STDIO / Streamable HTTP の差異を吸収し、内部イベントへ正規化する
* **Era Detector**

  * 対象サーバーの仕様リビジョンと era（dual-era / modern-only / legacy-only / unknown）を判定する。詳細は [spec-versions.md](spec-versions.md)
* **Request Handler**

  * Client リクエストの受信と検証
* **Forwarder**

  * Real MCP Server への転送
* **Audit Event Generator**

  * 監査イベントの生成
* **Hash Chain Engine**

  * イベントを順序付きで連結
* **Log Store**

  * 監査ログ／調査ログの永続化

### English

MCP Audit Proxy is logically composed of the following components:

* **Protocol Adapter**

  * Abstracts STDIO / Streamable HTTP differences into normalized internal events
* **Era Detector**

  * Determines the target server's spec revision and era classification (see [spec-versions.md](spec-versions.md))
* **Request Handler**

  * Receives and validates client requests
* **Forwarder**

  * Sends requests to the real MCP Server
* **Audit Event Generator**

  * Creates audit-relevant events
* **Hash Chain Engine**

  * Links events in a strict order
* **Log Store**

  * Persists audit and investigation logs



## 5. リクエスト／レスポンスの流れ（Data Flow）

```mermaid
sequenceDiagram
    participant C as MCP Client
    participant P as MCP Audit Proxy
    participant S as Real MCP Server

    C->>P: JSON-RPC Request
    Note over P: Event 1<br/>request_received

    P->>S: Forward Request
    Note over P: Event 2<br/>server_forwarded

    S->>P: JSON-RPC Response
    Note over P: Event 3<br/>server_response_received

    P->>C: Return Response
    Note over P: Event 4<br/>response_sent
```

### 日本語

Client からは **1 回のツール呼び出し**に見えますが、
Proxy 内部では複数の意味的イベントに分解されます。

代表的な流れは以下です。

1. request_received
2. server_forwarded
3. server_response_received
4. response_sent

これらが **監査可能な証拠点**となります。

### English

Although the client perceives a **single tool invocation**,
the proxy internally decomposes it into multiple semantic events:

1. request_received
2. server_forwarded
3. server_response_received
4. response_sent

These events serve as **auditable evidence points**.



## 6. stdio / HTTP の扱い（Transport Abstraction）

### 日本語

MCP Audit Proxy は、**通信方式に依存しない設計**を採用します。

* 対応トランスポートは **STDIO**（ローカル起動）と **Streamable HTTP**（リモート／ホスト型）の両方を前提とし、接続層で抽象化する
* どのトランスポートでも、内部的には同一の監査イベントに正規化される。監査ログは **Transport 非依存**
* チェック項目は共通部とトランスポート固有部に分ける。STDIO固有：起動コマンドの安全性（任意コマンド実行・引数インジェクション）、環境変数経由のシークレット受け渡し、プロセス権限。HTTP固有：認証方式（OAuth等）・認可スコープ、CORS、セッション管理、レート制限、TLS
* 旧 HTTP+SSE は 2026-07-28 で非推奨のため、接続対応の優先度は低く置き、移行準備度の評価対象として扱う（[spec-versions.md](spec-versions.md) 第5章）
* era 判定の手順はトランスポートごとに異なる（stdio は `server/discover` probe → `initialize` fallback、HTTP は modern リクエストの応答で判定）

これにより、**通信手段が変わっても証拠の意味は不変**です。

### English

MCP Audit Proxy uses a **transport-agnostic design**.

* STDIO and Streamable HTTP are both supported through a transport abstraction layer
* All transports are normalized into the same internal events; audit logs are **independent of transport**
* Checks are split into common items and transport-specific items (STDIO: launch-command safety, environment secrets; HTTP: auth, CORS, session handling)
* Legacy HTTP+SSE is treated as a migration-readiness item, not a connection priority

This ensures that **the meaning of evidence remains stable**, regardless of transport changes.

### 補足：検証ツールとの関係（Relation to the Verification Tool）

本アーキテクチャは監査3層モデルの第3層（記録の正しさ）を担います。第1層（入れる前の審査）の検証ツールは、本 Proxy の上流ではなく、対象サーバーへ直接接続して era 判定と静的チェックを行います。検証ツールが生成するレポート自体の証跡（いつ・何を・どの基準で検証したか）は、本 Proxy のハッシュチェーン部品で記録・検証できる形にします。第2層（サンドボックス動的チェック）は未実装であり、本書の構成には含めません。



## 7. 監査ログと調査ログの分離（Logging Architecture）

### 日本語

ログは目的別に分離されます。

* **Audit Log**

  * 最小限・改ざん検知対象
  * 法務・外部監査向け
* **Investigation Log**

  * 詳細情報（payload 等）
  * 運用・障害対応向け

個人情報を含む場合、**調査ログのみ制限付きで保持**します。

### English

Logs are separated by purpose:

* **Audit Log**

  * Minimal and tamper-evident
  * For legal and external audits
* **Investigation Log**

  * Detailed data (e.g., payloads)
  * For operations and incident response

When personal data is involved, **only investigation logs retain it under strict access control**.



## 8. ハッシュチェーンの組み込み位置（Hash Chain Integration）

### 日本語

ハッシュチェーンは **監査イベント単位**で構築されます。

* 各イベントは直前イベントのハッシュ（`prev_hash`）を含む
* イベント順序は、セグメント内の `event_seq` とリクエスト内の `trace_seq` により保証される。`event_seq` はセグメント連番であり、リセットは `chain_start` でのみ許容される
* ハッシュ対象は固定7項目（trace_id / trace_seq / chain_id / event_seq / event_type / event_time / prev_hash）であり、metadata 等の任意フィールドは含めない

これにより、**イベントの削除・差し替え・並び替え・連番の欠番や重複が検知可能**になります。保証範囲の限界（ログ全体の再生成や末尾削除は外部アンカーなしでは検知できないこと）は [hash-chain.md](hash-chain.md) 第6章・第7章を参照してください。

### English

The hash chain is built **per audit event**.

* Each event includes the hash of the previous event (`prev_hash`)
* Ordering is enforced via per-segment `event_seq` and per-request `trace_seq`; sequence resets are allowed only at `chain_start`
* The hash input is a fixed set of seven fields; optional fields such as metadata are excluded

This makes **deletion, insertion, reordering, and sequence gaps or duplicates detectable**.



## 9. 再起動・障害時の挙動（Restart & Failure Handling）

### 日本語

Proxy の初回起動および再起動時は、**新しいチェーンセグメント**を開始します。

* 起動時に `chain_start` イベントを生成する（初回起動も含め必須、`event_seq = 1`）
* 各セグメントには一意の `chain_id` を割り当てる（再利用しない）
* セグメント間の接続は `prev_hash` で行う。初回は `GENESIS`、以降は直前セグメントの最終ハッシュを継承する。独立した `chain_anchor` フィールドは設けない
* 再起動後に新しく受け付けたリクエストには新しい `trace_id` を発行する。システムイベント（`_system`）の `trace_seq` のみセグメントをまたいで継続する
* 再起動時に必要な引き継ぎ情報（前セグメントの最終ハッシュ、前回使用した `chain_id`、`_system` の最終 `trace_seq`）は、監査ログ末尾から復元する

これにより、**再起動を挟んでも論理的には1本のチェーン**として検証可能です。詳細は [hash-chain.md](hash-chain.md) 第6章を参照してください。

### English

On initial startup and every restart, a **new chain segment** is started.

* A mandatory `chain_start` event is emitted on boot (`event_seq = 1`)
* Each segment receives a unique `chain_id`, which is never reused
* Continuity between segments is maintained via `prev_hash` (`GENESIS` for the first segment); no separate `chain_anchor` field is introduced
* Requests accepted after a restart receive a new `trace_id`; only the `_system` trace_seq continues across segments

This allows the chain to be **logically continuous across restarts**.



## 10. PoCと本番の差分（PoC vs Production Architecture）

### 日本語

PoC では以下を簡略化します。

* 単一ノード構成
* ローカルストレージ
* 外部署名・時刻アンカーなし

本番では以下を追加します。

* 外部署名／時刻証明
* 書き込み専用ストレージ
* RBAC・監査人アクセス分離

### English

In the PoC, the following are simplified:

* Single-node deployment
* Local storage
* No external signing or time anchoring

Production adds:

* External signatures / time proofs
* Append-only storage
* RBAC and auditor access separation



## 11. やらないこと（Non-Goals）

### 日本語

本プロジェクトは以下を目的としません。

* MCP Server の正当性保証
* リクエスト内容の意味理解
* 不正利用の自動検知・ブロック

あくまで **「嘘をつけない記録を残す」**ことに集中します。

### English

This project does NOT aim to:

* Guarantee correctness of MCP Server behavior
* Interpret semantic meaning of requests
* Automatically detect or block misuse

Its sole focus is **creating records that cannot lie**.
