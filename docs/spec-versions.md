# MCP仕様バージョン対応（Spec Version Support）

MCP Audit Proxy および検証ツールが、MCP仕様のリビジョン差異にどう対応するかを定義します。製品コンセプト（監査3層、対象外）の正本は CHRONOWEAVE リポジトリ `projects/ip-001-mcp-verification/MCPサーバー検証ツール_コンセプト.md` であり、本書はその仕様バージョン対応部分の技術設計です。

## 1. 結論

検証ツールは **dual-era クライアント**として作ります。対象サーバーの仕様リビジョンを検出し、そのリビジョンの基準で採点し、あわせて「最新仕様への移行準備度」を別枠でレポートします。旧仕様のサーバーを新仕様の基準で減点しません（それは移行ギャップとして分けて示します）。

## 2. 仕様リビジョンと era

MCP仕様は日付リビジョンが5つあります。2026-07-28 が現行で、それ以前は公式に Legacy と呼ばれます。

| リビジョン | era | 検証に関係する変更 |
|---|---|---|
| 2024-11-05 | Legacy | 初版。tools/resources/prompts、stdio と HTTP+SSE、`initialize` ハンドシェイク |
| 2025-03-26 | Legacy | OAuth 2.1、Streamable HTTP（HTTP+SSEを置換）、ツール annotations（readOnlyHint 等）、JSON-RPCバッチング |
| 2025-06-18 | Legacy | バッチング削除、構造化ツール出力（outputSchema / structuredContent）、elicitation、`MCP-Protocol-Version` ヘッダ必須化、サーバーはOAuthリソースサーバー |
| 2025-11-25 | Legacy | JSON Schema 2020-12 が既定、ツール名ガイダンス、icons、Client ID Metadata Documents、URLモード elicitation、実験的Tasks。ハンドシェイク方式の最後 |
| 2026-07-28 | Modern | ステートレス化：`initialize` とセッション廃止、リクエストごとの `_meta`、`server/discover` 必須、`subscriptions/listen`、Multi Round-Trip Requests、`resultType`、`ttlMs`/`cacheScope`、`Mcp-Method`/`Mcp-Name` ヘッダ、roots/sampling/logging 非推奨、ping 削除 |

出典：MCP仕様 Versioning and Compatibility（modelcontextprotocol.io）、各リビジョンの changelog 要約。確認日 2026-12-09。

## 3. era 判定（バージョン検出）

公式仕様の互換手順にそのまま乗ります。

- **stdio**：まず `server/discover` で probe します。DiscoverResult か、認識できる modern エラー（`UnsupportedProtocolVersionError` 等）が返れば Modern。そうでないエラーやタイムアウトなら Legacy と判定し `initialize` に fallback します。
- **Streamable HTTP**：modern リクエストを試し、400 の本文に modern エラーがあるかで判定します。
- era 判定はサーバー単位でキャッシュします（stdio はプロセス存続中、HTTP は origin 単位）。

検証ツールとしては、クライアントとして接続できるかだけでなく、**両経路を独立に試して分類する**のが要点です。

- auto（modern probe → fallback）と legacy（initialize固定）の2回接続し、結果を突き合わせる
- 分類：`dual-era` / `modern-only` / `legacy-only` / `unknown`
- 注意：dual-era サーバーの `server/discover` の `supportedVersions` には modern 分しか載りません。legacy 対応の有無は discover では分からず、initialize を実際に試す必要があります

判定根拠（discover 応答・initialize 応答）は、レポートにエビデンスとして添えます。

## 4. チェック項目のバージョン別構成

### 共通チェック（全リビジョン）

- ツール説明の有無・長さ・具体性（「何をするか」「いつ使うか」が書かれているか）
- 入力スキーマの引数説明と妥当性
- 危険な権限の申告（ファイル削除、コマンド実行、外部送信など）
- 指示埋め込み（ツールポイズニング兆候：説明文中の命令形・外部URL・不可視文字等）
- トークン見積もり（ツール定義全体が消費するコンテキスト量）

### リビジョン別チェック（交渉できたリビジョンの基準で適用）

| 対象 | チェック |
|---|---|
| 2025-03-26 以降 | annotations の有無と妥当性（readOnlyHint / destructiveHint / idempotentHint / openWorldHint）。危険系ツールに destructiveHint が無い場合は減点 |
| 2025-06-18 以降 | outputSchema の有無。structuredContent を返す場合にテキスト併記があるか（旧クライアント互換） |
| 2025-11-25 以降 | JSON Schema 2020-12 準拠（`$schema` 宣言と方言の整合）、ツール名ガイダンス（命名規則・長さ）、入力検証エラーがツール結果として返るか |
| 2026-07-28 | `server/discover` の実装と応答内容（supportedVersions / capabilities / serverInfo）、`tools/list` 等に `ttlMs`・`cacheScope` があるか、`resultType` の有無、HTTP時の `Mcp-Method`/`Mcp-Name` ヘッダと本文の不一致を `-32022` で弾くか、非推奨機能（roots/sampling/logging）への依存、セッション前提の挙動がないか |
| Legacy 共通 | `initialize` の応答が仕様通りか（protocolVersion のエコー、capabilities の整合）、未知メソッドへのエラー応答、ping 応答 |

## 5. 移行準備度（別枠レポート）

対象が Legacy の場合、2026-07-28 への移行で不足する点を主スコアと分けて列挙します。

- `server/discover` 未実装
- セッション依存（`Mcp-Session-Id` 前提の状態保持）
- サーバー起点リクエスト（sampling / elicitation / roots）の使用 → Multi Round-Trip Requests への移行要否
- HTTP+SSE トランスポートのみ（Streamable HTTP 未対応）
- 認証が静的シークレットのみ（OAuth 2.1 / Client ID Metadata Documents 未対応）

## 6. 採点の設計原則

1. **主スコアは交渉リビジョンの基準で付けます。** 2025-06-18 のサーバーは 2025-06-18 の基準で A〜F を付けます。
2. **移行ギャップは主スコアから分離します。** 「現行仕様では B、移行準備度は要対応3件」という二段表示にします。
3. **era 分類そのものもレポート冒頭に出します。** dual-era / modern-only / legacy-only と、判定根拠をエビデンスとして添えます。
4. modern-only サーバーに legacy 経路で接続できないことは欠点ではありません（仕様上、Legacy クライアントは modern-only に接続できないのが正常）。逆に legacy-only は「現行クライアントの一部から接続できない」事実として移行準備度に載せます。

## 7. 利用シーン：旧仕様から新仕様への切り替え進言

旧リビジョンで動作するサーバーの提供者・導入者に対して、監査結果を根拠に切り替えを進言する場面を想定します。

進言の材料は次の3点です。

1. **era 分類と判定根拠**：対象が legacy-only であること、接続できないクライアントが存在すること
2. **主スコア（現行リビジョン基準）**：旧仕様の基準では問題なく動作していること（切り替えは「壊れているから」ではなく「将来の互換性のため」であることの明示）
3. **移行準備度の一覧**：不足項目と、それぞれの移行コストの目安（discover 実装、セッション依存の解消、認証方式の更新など）

この3点を分けて示すことで、「今すぐ直すべき欠陥」と「計画的に移行すべき事項」を混同しない進言が可能になります。

## 8. トランスポートとの関係

- 対応トランスポートは STDIO と Streamable HTTP の両方を前提とします。接続層はトランスポート抽象化し、チェックは共通部とトランスポート固有部（STDIO：起動コマンドの安全性・環境変数シークレット／HTTP：認証・CORS・セッション管理）に分けます。
- 旧 HTTP+SSE は 2026-07-28 で非推奨のため、接続対応の優先度は低く置き、移行準備度の評価対象として扱います。
- era 判定の手順はトランスポートごとに異なります（第3章）。監査イベントの意味はトランスポートに依存しません。

## English (summary)

The verification tool acts as a dual-era client: it detects the negotiated MCP spec revision (2024-11-05 through 2026-07-28), scores the server against that revision's criteria, and reports migration readiness to 2026-07-28 separately. Servers are classified as dual-era, modern-only, legacy-only, or unknown, with detection evidence attached. Audit results (era classification, current-revision score, and migration gaps) support evidence-based recommendations for migrating legacy servers to the modern spec.
