# MCP Audit Proxy – Conceptual Overview
（MCP Audit Proxy 概念説明）



## 0. 監査3層モデルと本リポジトリの位置づけ(Three-Layer Audit Model)

### 日本語

MCPサーバーの監査は、目的の異なる3つの層で構成されます。

| 層 | 問い | 手段 |
|---|---|---|
| 第1層：入れる前の審査 | このサーバーを本番に入れてよいか | ツール説明・スキーマ・権限・認証方式・ツールポイズニングの兆候・トークン消費量・MCP仕様への適合の検査 |
| 第2層：入れた後の振る舞い | 実際に安全に振る舞うか | サンドボックスでの正常系・異常系・攻撃シミュレーション |
| 第3層：記録の正しさ | 記録は後から書き換えられていないか | ハッシュチェーンによる監査証跡の検証 |

本リポジトリ（MCPAuditProxy）は第3層の部品です。第1層の検証ツール本体は別途開発中であり、第2層の動的チェックは未実装です。3層のうち本リポジトリがカバーするのは第3層のみである点を、レポートや説明の際には明示します。

監査の対象外とするもの：

- LLMの回答品質（回答が正しいかどうかは監査の対象ではない）
- 業務ロジックの正しさ（ツールが業務上正しい結果を返すかは保証しない）
- ソースコードの静的解析（SAST）

MCP仕様のバージョン差異（旧initialize方式と新server/discover方式の併存）への対応は、第1層の審査基準に関わります。詳細は [spec-versions.md](spec-versions.md) を参照してください。

### English

MCP server auditing consists of three layers: (1) pre-introduction review, (2) sandbox behavior verification, and (3) evidence integrity via a hash chain. This repository implements Layer 3 only. LLM answer quality, business-logic correctness, and SAST are out of scope. Spec-version handling (legacy initialize vs. modern server/discover) belongs to Layer 1 criteria; see [spec-versions.md](spec-versions.md).

---

## 1. MCP Audit Proxyで何が起きているのか(What Happens Inside MCP Audit Proxy?)

### 日本語

MCP Audit Proxy は、**1回の MCP ツール呼び出し**に対して、
内部的には次のような 1 往復の通信を仲介します。

```
[ MCP Client ]
  |
  | (JSON-RPC Request)
  v
[ MCP Audit Proxy ]
  |
  | (Forward)
  v
[ Real MCP Server ]
  |
  | (JSON-RPC Response)
  v
[ MCP Audit Proxy ]
  |
  | (Return)
  v
[ MCP Client ]
```

この **1 往復の中で何が起きたのか** を、
後から第三者（監査人・法務・管理者）が
**嘘なく説明できるようにする**ことが、この Proxy の目的です。

---

### English

For a single MCP tool invocation, the MCP Audit Proxy mediates
a single request–response round trip:

```
[ MCP Client ]
  |
  | (JSON-RPC Request)
  v
[ MCP Audit Proxy ]
  |
  | (Forward)
  v
[ Real MCP Server ]
  |
  | (JSON-RPC Response)
  v
[ MCP Audit Proxy ]
  |
  | (Return)
  v
[ MCP Client ]
```


The purpose of the proxy is to ensure that **what actually happened**
during this round trip can be explained truthfully
to auditors, legal teams, and system owners.



## 2. 「監査的に意味のある瞬間」とは何か(What Are Audit-Meaningful Moments?)

### 日本語

監査人が後から知りたいことは、実は多くありません。

| 監査の問い | 意味 |
|-----------|------|
| 本当に要求は来たのか？ | 捏造防止 |
| 実際に外部へ送ったのか？ | 情報流出確認 |
| 結果として何を返したのか？ | 被害範囲特定 |

これらの問いに答えるために必要なのは、
**通信のすべて**ではなく、
**責任が確定する瞬間**だけです。

> この「否定できない瞬間」を **監査イベント（Audit Event）** と呼びます。

---

### English

Auditors typically need answers to only a few core questions:

| Audit Question | Meaning |
|---------------|---------|
| Did the request really exist? | Anti-forgery |
| Did data leave the boundary? | Data exposure |
| What was ultimately returned? | Impact analysis |

To answer these, we do not need full traffic logs.
We only need **moments where accountability is established**.

> These moments are called **Audit Events**.



## 3. なぜ「ログ」ではなく「イベント」なのか(Why Events Instead of Raw Logs?)

### 日本語

通常のログには次の問題があります。

* 量が多すぎて人が読めない
* 後から削除・改ざんできてしまう
* 「どこが責任点か」が分からない

MCP Audit Proxy は、
**後から否定されたら困る事実だけ**を
**順序付き・改ざん検知可能**に残します。

改ざんそのものを不可能にするのではなく、
改ざん・削除・並び替えが行われた場合に
**検知できる**形で残すことが要点です。


### English

Traditional logs often suffer from:

* Excessive volume
* Weak tamper resistance
* Unclear accountability points

MCP Audit Proxy records only **non-deniable facts**
and links them using a cryptographic hash chain.


## 4. Proxyは「説明責任の境界」である(Proxy as an Accountability Boundary)

### 日本語

この Proxy は単なる中継サーバではありません。

ここで次のことが確定します。

* MCP リクエストを「正式に受理した」地点
* MCP レスポンスを「確定させて返却した」地点
* そのレスポンスに対する責任が成立する地点

Proxy は  
**「何が・いつ・誰に渡ったか」**の  
**唯一の信頼できる記録点**になります。


### English

This proxy is not just a relay.

It defines the boundary where:

* Requests are formally accepted
* Responses are finalized
* Responsibility is established

It becomes the **single source of truth**
for MCP interactions.



## 5. イベントはチェーンとして記録される(Event-Based Hash Chain)

### 日本語

各 MCP 通信は、複数の監査イベントとして記録され、
それらは暗号学的ハッシュチェーンで連結されます。

これにより：

* 過去イベントの改ざんは検知可能
* イベントの順序が保証される
* 否認が技術的に困難になる


### English

Each MCP interaction is recorded as a sequence of audit events,
linked via a cryptographic hash chain.

This ensures:

* Tamper detection
* Event ordering
* Non-repudiation


## 6. 次に読むべきもの(Where to Go Next)

### 日本語

次のドキュメントでは、
**具体的にどのイベントが存在するのか**を定義します。

> [Audit Events Definition](audit-events.md)

MCP仕様のバージョン対応（era分類と採点原則）については、
次を参照してください。

> [Spec Versions](spec-versions.md)


### English

The next document defines **which audit events exist**
and what each one means.

> [Audit Events Definition](audit-events.md)

