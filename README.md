# MCP Audit Proxy

*MCP向け 監査・説明責任プロキシ*

MCPサーバーを本番に入れる前の受入検査と、入れた後の証跡検証のための監査部品です。

## 位置づけ（Positioning）

MCPサーバーの監査は、次の3層で構成されます。

| 層 | 内容 | 本リポジトリの範囲 |
|---|---|---|
| 第1層：入れる前の審査 | ツール説明・スキーマ・権限・認証方式・ツールポイズニングの兆候・トークン消費量・MCP仕様への適合を検査する | 検証ツール本体（別途開発中） |
| 第2層：入れた後の振る舞い | サンドボックスで正常系・異常系・攻撃シミュレーションを行い、実際の振る舞いを検証する | 未実装 |
| 第3層：記録の正しさ | ハッシュチェーンにより、監査記録の改ざん・削除・並び替えを検知できる状態にする | **本リポジトリ（MCPAuditProxy）** |

本リポジトリは第3層の部品です。MCP Client と MCP Server の間に配置され、「誰が・いつ・何を要求し・何が返されたか」を、順序付き・改ざん検知可能な監査イベントとして記録します。

対象外とするもの：

- LLMの回答品質の評価
- 業務ロジックの正しさの保証
- ソースコードの静的解析（SAST）

製品コンセプトの正本は CHRONOWEAVE リポジトリの `projects/ip-001-mcp-verification/`（MCPサーバー検証ツール_コンセプト.md）にあります。本リポジトリの docs/ は技術設計（イベント定義、ハッシュチェーン、テスト設計）を担い、コンセプト側の定義（監査3層、対象外、仕様バージョン対応の方針）に整合させています。コンセプトと本リポジトリの記述に食い違いがある場合は、コンセプト側を正とします。

### English (summary)

MCP Audit Proxy is the evidence-integrity component (Layer 3) of a three-layer MCP server audit model: (1) pre-introduction review, (2) sandbox behavior verification, and (3) tamper-evident audit records via a cryptographic hash chain. This repository implements Layer 3. LLM answer quality, business-logic correctness, and SAST are out of scope.

## なぜ必要か（Why）

MCP は柔軟で拡張性の高い AI 連携を可能にしますが、統制・責任の定義を持っていません。

* AI が生成したレスポンスの最終責任は誰が持つのか
* リクエスト／レスポンスが改ざんされていないことをどう証明するのか
* ログが本当に「嘘をついていない」と言えるのか
* 監査・法的調査にどう対応するのか

これらが定義されていない限り、MCP を業務システムや規制環境で使うのは難しいのが現実です。本プロジェクトは、監査イベントをハッシュチェーンで連結し、過去記録の改ざん・削除・並び替えを検知できる形で残すことで、この問いに答えます。

なお、ハッシュチェーン単独では、ログ全体の再生成や末尾イベントの削除を必ずしも検知できません。より強い保証には外部アンカー（定期署名等）が必要です。保証範囲の詳細は [docs/hash-chain.md](docs/hash-chain.md) を参照してください。

## MCP仕様バージョンへの対応（Spec Versions）

MCP仕様は改訂を重ねており、現在は旧方式（initialize によるセッション確立）と新方式（server/discover によるステートレスな接続）が併存する移行期にあります。本プロジェクトの検証設計は、次の原則に基づきます。

- 対象サーバーと交渉できた仕様リビジョンを検出する（era検出）
- 主スコアは交渉リビジョンの基準で付ける。旧仕様サーバーを新仕様の基準で減点しない
- 新仕様への移行ギャップは主スコアと分けて「移行準備度」として示す

対応リビジョンと era 分類（dual-era / modern-only / legacy-only / unknown）の詳細は [docs/spec-versions.md](docs/spec-versions.md) を参照してください。

## 利用シーン（Use Cases）

1. **導入前の受入検査**：MCPサーバーを本番環境に入れる前に、仕様適合・権限・ツール定義の妥当性を検査し、導入可否の判断材料にする
2. **導入後の証跡検証**：運用中のMCP通信を監査イベントとして記録し、インシデント調査や監査の際に記録の正しさを検証する
3. **旧仕様から新仕様への切り替え進言**：旧リビジョンで動作するサーバーについて、era分類と移行ギャップの一覧を根拠に、新仕様への切り替えの必要性と移行コストを提示する

## 中核概念：説明責任の境界としての Proxy

この Proxy は単なる中継サーバではありません。以下を定義する **説明責任の境界** です。

* MCP リクエストを「正式に受理した」地点
* MCP レスポンスを「確定させて返却した」地点
* そのレスポンスに対する責任が成立する地点

Proxy は「何が要求され、何が返され、いつ行われたか」の信頼できる記録点になります。詳細は [docs/concepts.md](docs/concepts.md) を参照してください。

## イベントベース監査チェーン

各 MCP 通信は、複数の監査イベントとして記録され、暗号学的ハッシュチェーンによって連結されます。

| event_type | 意味 |
|---|---|
| `chain_start` | チェーンセグメントを開始した（システムイベント） |
| `request_received` | 要求を受信した |
| `server_forwarded` | 外部MCPサーバへ転送した |
| `server_response_received` | 応答を受信した |
| `response_sent` | クライアントへ返却した（最終責任点） |
| `error` | 処理が失敗した（失敗時の最終責任点） |

イベントの識別と順序は、trace_id（リクエスト識別）、trace_seq（リクエスト内順序）、chain_id（セグメント識別）、event_seq（セグメント内順序）の4フィールドで管理します。ハッシュ対象は固定7項目（trace_id / trace_seq / chain_id / event_seq / event_type / event_time / prev_hash）です。詳細は [docs/audit-events.md](docs/audit-events.md) と [docs/hash-chain.md](docs/hash-chain.md) を参照してください。

## 法務・コンプライアンス観点

* 監査人が読める証跡の生成
* ロールベースアクセス制御（RBAC）
* 個人情報と監査証跡の分離（payload の実体はハッシュ対象に含めない）
* 削除要求（GDPR / 個人情報保護法）への対応

「後付けのログ」ではなく、最初から監査前提の設計です。

## プロジェクト状況（Status）

2026-12-11 時点の到達点：

* ハッシュチェーン仕様 v2 を確定し、main へマージ済み（セグメント連番、chain_id / trace_seq 必須化、ハッシュ対象の固定7項目）
* ハッシュチェーンのテスト 32 件が通過（hasher 5 / verifier 23 / サンプル・スキーマ適合 4）。詳細は [docs/hash-chain-testing.md](docs/hash-chain-testing.md)
* 設計ドキュメント一式（概念、イベント定義、ハッシュチェーン、仕様バージョン対応）

未実装の範囲（検証済みとして扱わないこと）：

* 第1層の静的チェックと接続層（検証ツール本体として開発中）
* 第2層のサンドボックス動的チェック
* Proxy 本体の通信中継（現状はハッシュチェーン部品と設計が中心）

## ドキュメント

| ファイル | 内容 |
|---|---|
| [docs/concepts.md](docs/concepts.md) | 概念説明：監査3層モデル、監査イベントの考え方 |
| [docs/spec-versions.md](docs/spec-versions.md) | MCP仕様バージョン対応：era分類、採点原則、切り替え進言 |
| [docs/architecture.md](docs/architecture.md) | 全体アーキテクチャ、信頼境界、トランスポート |
| [docs/audit-events.md](docs/audit-events.md) | 監査イベント定義と連番の意味論 |
| [docs/hash-chain.md](docs/hash-chain.md) | ハッシュチェーン設計と保証範囲 |
| [docs/hash-chain-testing.md](docs/hash-chain-testing.md) | テスト設計と現在の検証結果 |

## License

MIT License（[LICENSE](LICENSE) を参照）
