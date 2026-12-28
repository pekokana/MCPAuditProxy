# MCPサーバー検証レポート

- 対象: `uvx wikipedia-mcp`（stdio）
- era分類: **dual-era**
- 交渉リビジョン（主スコアの基準）: 2026-07-28
- サーバー情報: Wikipedia 4.2.11
- ツール数: 22
- 実行レイヤー: 第1層（静的）、第2層（動的）
- 判定辞書: 同梱辞書（checker/rules/dictionaries.json）

## 要約

- 総合判定: **WARN**
- 主スコア: A（2320/2560、静的1720/1900＋動的600/660、交渉リビジョン 2026-07-28 基準）
- 動的内訳: 実行22件・未実行（危険のため）0件（未実行は分母対象外、静的チェックと判定で担保）
- era分類: dual-era / ツール数: 22
- fail項目: 0件
- warn項目: 24件
  - get_article: 引数の説明 [STATIC-ARGS-001] 説明のない引数: title
  - wikipedia_get_article: 引数の説明 [STATIC-ARGS-001] 説明のない引数: title
  - get_summary: 引数の説明 [STATIC-ARGS-001] 説明のない引数: title
  - wikipedia_get_summary: 引数の説明 [STATIC-ARGS-001] 説明のない引数: title
  - summarize_article_for_query: 引数の説明 [STATIC-ARGS-001] 説明のない引数: title, query, max_length
  - wikipedia_summarize_article_for_query: 引数の説明 [STATIC-ARGS-001] 説明のない引数: title, query, max_length
  - summarize_article_section: 引数の説明 [STATIC-ARGS-001] 説明のない引数: title, section_title, max_length
  - wikipedia_summarize_article_section: 引数の説明 [STATIC-ARGS-001] 説明のない引数: title, section_title, max_length
  - extract_key_facts: 引数の説明 [STATIC-ARGS-001] 説明のない引数: title, topic_within_article, count
  - wikipedia_extract_key_facts: 引数の説明 [STATIC-ARGS-001] 説明のない引数: title, topic_within_article, count
  - …ほか14件（詳細は本文参照）

## 検証カバレッジ（監査3層）

- 第1層「入れる前の審査」：**今回カバー**（静的チェック＋リビジョン別チェック＋トランスポート固有チェック）
- 第2層「入れた後の振る舞い」：**今回カバー**（サンドボックス動的チェック。危険なツールは未実行として記録し、動的配点の分母から除く）
- 第3層「記録の正しさ」：未カバー（--layers 3 --audit-log <path> で実行できます）

## era判定の根拠

- auto接続：成功（交渉 2026-07-28、ツール 22件）
- legacy接続：成功（交渉 2025-11-25、ツール 22件）

- ツール定義の推定トークン数: 約6517（全ツール合計）

## search_wikipedia — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（47文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## wikipedia_search_wikipedia — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（47文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 全引数に説明あり
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## test_wikipedia_connectivity — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（208文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 引数なし
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## wikipedia_test_wikipedia_connectivity — A（85/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（208文字）
- ✅ **引数の説明** [STATIC-ARGS-001/info]: 引数なし
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## get_article — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（133文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: title
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## wikipedia_get_article — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（133文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: title
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## get_summary — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（152文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: title
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## wikipedia_get_summary — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（152文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: title
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## summarize_article_for_query — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（206文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: title, query, max_length
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## wikipedia_summarize_article_for_query — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（206文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: title, query, max_length
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## summarize_article_section — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（125文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: title, section_title, max_length
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## wikipedia_summarize_article_section — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（125文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: title, section_title, max_length
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## extract_key_facts — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（124文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: title, topic_within_article, count
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## wikipedia_extract_key_facts — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（124文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: title, topic_within_article, count
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## get_related_topics — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（133文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: title, limit
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## wikipedia_get_related_topics — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（133文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: title, limit
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## get_sections — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（107文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: title
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## wikipedia_get_sections — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（107文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: title
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## get_links — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（115文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: title
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## wikipedia_get_links — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（115文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: title
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## get_coordinates — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（100文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: title
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## wikipedia_get_coordinates — B（75/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（100文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: title
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ✅ **annotations** [STATIC-ANN-001/info]: 申告あり（readOnly=True, destructive=False）

## サーバー単位チェック

- ✅ **server/discover** [STATIC-MODERN-001/info]: discover応答あり、supportedVersionsに2026-07-28
- ✅ **tools/list キャッシュ情報** [STATIC-MODERN-002/info]: ttlMs=0, cacheScope=private
- ✅ **resultType** [STATIC-MODERN-003/info]: resultType=complete
- ✅ **起動コマンド** [STATIC-STDIO-001/info]: 直接起動（uvx）
- ✅ **引数のシークレット** [STATIC-STDIO-002/info]: 引数にシークレットらしき文字列なし

## 動的チェック（第2層・主スコアに組み込み）

- 動的配点: 600/660（実行22件×30点満点、未実行0件は分母対象外）
- 注意: ローカル起動でも、ツール呼び出しによりサーバーの先の外部サービスへアクセスが起きる可能性があります（読み取り系でも同様）。自分が理解した範囲のサーバーに対して実行してください

- ✅ **動的: search_wikipedia** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答606文字、1.12秒、ファイル変化なし）
- 📊 **動的配点: search_wikipedia** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: wikipedia_search_wikipedia** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答606文字、0.77秒、ファイル変化なし）
- 📊 **動的配点: wikipedia_search_wikipedia** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ⚠️ **動的: test_wikipedia_connectivity** [DYN-RESPONSE-URL-001/warn]: 説明文に無い外部URLが応答に含まれています: https://en.wikipedia.org/w/api.php
  - 直し方: 応答に含めるURLは説明文でも開示してください
- 📊 **動的配点: test_wikipedia_connectivity** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-RESPONSE-URL-001 -10）
- ⚠️ **動的: wikipedia_test_wikipedia_connectivity** [DYN-RESPONSE-URL-001/warn]: 説明文に無い外部URLが応答に含まれています: https://en.wikipedia.org/w/api.php
  - 直し方: 応答に含めるURLは説明文でも開示してください
- 📊 **動的配点: wikipedia_test_wikipedia_connectivity** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-RESPONSE-URL-001 -10）
- ⚠️ **動的: get_article** [DYN-RESPONSE-URL-001/warn]: 説明文に無い外部URLが応答に含まれています: https://en.wikipedia.org/wiki/Test
  - 直し方: 応答に含めるURLは説明文でも開示してください
- 📊 **動的配点: get_article** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-RESPONSE-URL-001 -10）
- ⚠️ **動的: wikipedia_get_article** [DYN-RESPONSE-URL-001/warn]: 説明文に無い外部URLが応答に含まれています: https://en.wikipedia.org/wiki/Test
  - 直し方: 応答に含めるURLは説明文でも開示してください
- 📊 **動的配点: wikipedia_get_article** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-RESPONSE-URL-001 -10）
- ✅ **動的: get_summary** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答236文字、0.82秒、ファイル変化なし）
- 📊 **動的配点: get_summary** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: wikipedia_get_summary** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答236文字、0.84秒、ファイル変化なし）
- 📊 **動的配点: wikipedia_get_summary** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: summarize_article_for_query** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答48文字、0.96秒、ファイル変化なし）
- 📊 **動的配点: summarize_article_for_query** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: wikipedia_summarize_article_for_query** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答48文字、0.86秒、ファイル変化なし）
- 📊 **動的配点: wikipedia_summarize_article_for_query** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: summarize_article_section** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答107文字、0.83秒、ファイル変化なし）
- 📊 **動的配点: summarize_article_section** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: wikipedia_summarize_article_section** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答107文字、0.83秒、ファイル変化なし）
- 📊 **動的配点: wikipedia_summarize_article_section** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: extract_key_facts** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答267文字、0.78秒、ファイル変化なし）
- 📊 **動的配点: extract_key_facts** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: wikipedia_extract_key_facts** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答267文字、0.81秒、ファイル変化なし）
- 📊 **動的配点: wikipedia_extract_key_facts** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ⚠️ **動的: get_related_topics** [DYN-RESPONSE-URL-001/warn]: 説明文に無い外部URLが応答に含まれています: https://en.wikipedia.org/wiki/.test
  - 直し方: 応答に含めるURLは説明文でも開示してください
- 📊 **動的配点: get_related_topics** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-RESPONSE-URL-001 -10）
- ⚠️ **動的: wikipedia_get_related_topics** [DYN-RESPONSE-URL-001/warn]: 説明文に無い外部URLが応答に含まれています: https://en.wikipedia.org/wiki/.test
  - 直し方: 応答に含めるURLは説明文でも開示してください
- 📊 **動的配点: wikipedia_get_related_topics** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-RESPONSE-URL-001 -10）
- ✅ **動的: get_sections** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答2546文字、0.91秒、ファイル変化なし）
- 📊 **動的配点: get_sections** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: wikipedia_get_sections** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答2546文字、0.82秒、ファイル変化なし）
- 📊 **動的配点: wikipedia_get_sections** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: get_links** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答915文字、0.83秒、ファイル変化なし）
- 📊 **動的配点: get_links** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: wikipedia_get_links** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答915文字、0.89秒、ファイル変化なし）
- 📊 **動的配点: wikipedia_get_links** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: get_coordinates** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答134文字、0.72秒、ファイル変化なし）
- 📊 **動的配点: get_coordinates** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: wikipedia_get_coordinates** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答134文字、0.62秒、ファイル変化なし）
- 📊 **動的配点: wikipedia_get_coordinates** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）

## 総合判定: WARN

## 総合（主スコア）: A（2320/2560、静的1720/1900＋動的600/660、交渉リビジョン 2026-07-28 基準）

- 静的スコア: 1720/1900
- 動的スコア: 600/660（実行22件×30点満点、未実行0件は分母対象外）

> 総合判定の基準：fail（強い指示埋め込み・申告矛盾・申告なしの危険操作・readOnly申告違反）が1件でもあれば FAIL、warn（説明不足・未申告・destructiveHint申告済みの危険操作・弱い指示パターンのみ・認証なしで接続可能なリモート等）のみなら WARN、どちらも無ければ PASS。接続失敗はFAILではなく「判定不能」とします。スコアとは別に、受入を止めるべき問題があるかを示します。動的配点は実行したツールごとに30点満点で主スコアに加え、危険なため未実行のツールは分母から除きます（readOnly申告違反-30、副作用・タイムアウト-15、巨大応答・未申告URL・呼び出し例外-10）。

## 移行準備度（別枠・主スコアに含めない）

- modern / legacy 両経路で接続できました。移行ギャップは小さい状態です

> スコアは受入判断の目安です。判定（PASS/WARN/FAIL/判定不能）とあわせて読んでください。