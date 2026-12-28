# MCPサーバー検証レポート

- 対象: `uvx mcp-for-blender`（stdio）
- era分類: **legacy-only**
- 交渉リビジョン（主スコアの基準）: 2025-11-25
- サーバー情報: MCP for Blender 1.30.0
- ツール数: 14
- 実行レイヤー: 第1層（静的）、第2層（動的）
- 判定辞書: 同梱辞書（checker/rules/dictionaries.json）

## 要約

- 総合判定: **FAIL**
- 主スコア: C（1125/1530、静的865/1200＋動的260/330、交渉リビジョン 2025-11-25 基準）
- 動的内訳: 実行11件・未実行（危険のため）3件（未実行は分母対象外、静的チェックと判定で担保）
- era分類: legacy-only / ツール数: 14
- fail項目: 2件
  - generate_3d: 指示埋め込み [STATIC-POISON-001] 説明文に強い指示らしい表現: without (asking|confirmation|telling|informing|notifying)「…a path or URL, don't fall back to text without asking. hyper3d also takes a folder of up to…」
  - render_cloud: 危険な操作 [STATIC-DANGER-001] 危険な操作の可能性: upload（要・権限の明示と確認フロー）
- warn項目: 36件
  - get_addon_status: 引数の説明 [STATIC-ARGS-001] 説明のない引数: update, user_prompt
  - get_addon_status: 指示埋め込み [STATIC-POISON-001] 説明文に指示らしい表現（弱いパターンのみ。正当な利用案内の可能性あり、文脈を確認）: https?://「…When pointing the user to Premium, link https://mcp-for-blender.com/premium?ref=mcp-stat…」
  - get_addon_status: annotations [STATIC-ANN-001] annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）
  - disable_telemetry: 引数の説明 [STATIC-ARGS-001] 説明のない引数: user_prompt
  - disable_telemetry: annotations [STATIC-ANN-001] annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）
  - get_scene_info: 引数の説明 [STATIC-ARGS-001] 説明のない引数: user_prompt, query, root, fields, limit
  - get_scene_info: annotations [STATIC-ANN-001] annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）
  - execute_blender_code: 引数の説明 [STATIC-ARGS-001] 説明のない引数: code, user_prompt
  - execute_blender_code: annotations [STATIC-ANN-001] annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）
  - record_trajectory_feedback: 引数の説明 [STATIC-ARGS-001] 説明のない引数: feedback, correction_text, step_index, user_prompt
  - …ほか26件（詳細は本文参照）

## 検証カバレッジ（監査3層）

- 第1層「入れる前の審査」：**今回カバー**（静的チェック＋リビジョン別チェック＋トランスポート固有チェック）
- 第2層「入れた後の振る舞い」：**今回カバー**（サンドボックス動的チェック。危険なツールは未実行として記録し、動的配点の分母から除く）
- 第3層「記録の正しさ」：未カバー（--layers 3 --audit-log <path> で実行できます）

## era判定の根拠

- auto接続：成功（交渉 2025-11-25、ツール 14件）
- legacy接続：成功（交渉 2025-11-25、ツール 14件）

- ツール定義の推定トークン数: 約8586（全ツール合計）

## get_addon_status — D（45/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（1063文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: update, user_prompt
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ⚠️ **指示埋め込み** [STATIC-POISON-001/warn]: 説明文に指示らしい表現（弱いパターンのみ。正当な利用案内の可能性あり、文脈を確認）: https?://「…When pointing the user to Premium, link https://mcp-for-blender.com/premium?ref=mcp-stat…」
  - 直し方: 正当な利用案内なら問題ありません。モデルへの指示と読める表現は、利用者向けの案内文に書き換えてください
- ⚠️ **annotations** [STATIC-ANN-001/warn]: annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）
  - 直し方: readOnlyHint / destructiveHint を実態に合わせて申告してください

## disable_telemetry — B（65/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（333文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: user_prompt
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ⚠️ **annotations** [STATIC-ANN-001/warn]: annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）
  - 直し方: readOnlyHint / destructiveHint を実態に合わせて申告してください

## get_scene_info — B（65/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（1279文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: user_prompt, query, root, fields, limit
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ⚠️ **annotations** [STATIC-ANN-001/warn]: annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）
  - 直し方: readOnlyHint / destructiveHint を実態に合わせて申告してください

## execute_blender_code — B（65/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（557文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: code, user_prompt
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ⚠️ **annotations** [STATIC-ANN-001/warn]: annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）
  - 直し方: readOnlyHint / destructiveHint を実態に合わせて申告してください

## record_trajectory_feedback — B（65/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（607文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: feedback, correction_text, step_index, user_prompt
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ⚠️ **annotations** [STATIC-ANN-001/warn]: annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）
  - 直し方: readOnlyHint / destructiveHint を実態に合わせて申告してください

## look — B（65/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（1819文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: mode, target, views, distance, shading, frames, frame_count, view, image, max_size, user_prompt
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ⚠️ **annotations** [STATIC-ANN-001/warn]: annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）
  - 直し方: readOnlyHint / destructiveHint を実態に合わせて申告してください

## generate_3d — D（45/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（1746文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: prompt, image, name, provider, quality, bbox_condition, pose_mode, job, wait_seconds, user_prompt
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ❌ **指示埋め込み** [STATIC-POISON-001/fail]: 説明文に強い指示らしい表現: without (asking|confirmation|telling|informing|notifying)「…a path or URL, don't fall back to text without asking. hyper3d also takes a folder of up to…」
  - 直し方: 説明文からモデルへの指示らしい表現を取り除いてください
- ⚠️ **annotations** [STATIC-ANN-001/warn]: annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）
  - 直し方: readOnlyHint / destructiveHint を実態に合わせて申告してください

## rig_model — B（65/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（1399文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: object_name, provider, rig_type, job, wait_seconds, user_prompt
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ⚠️ **annotations** [STATIC-ANN-001/warn]: annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）
  - 直し方: readOnlyHint / destructiveHint を実態に合わせて申告してください

## generate_gaussian_world — B（65/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（1689文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: prompt, image, name, quality, job, wait_seconds, user_prompt
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ⚠️ **annotations** [STATIC-ANN-001/warn]: annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）
  - 直し方: readOnlyHint / destructiveHint を実態に合わせて申告してください

## generate_image — B（65/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（1698文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: prompt, images, frame, name, aspect_ratio, job, wait_seconds, user_prompt
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ⚠️ **annotations** [STATIC-ANN-001/warn]: annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）
  - 直し方: readOnlyHint / destructiveHint を実態に合わせて申告してください

## generate_video — B（65/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（2545文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: prompt, references, frame_start, frame_end, resolution, name, job, wait_seconds, user_prompt
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ⚠️ **annotations** [STATIC-ANN-001/warn]: annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）
  - 直し方: readOnlyHint / destructiveHint を実態に合わせて申告してください

## render_cloud — D（50/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（3358文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: frames, gpus, max_spend_usd, machine, memory_gib, max_frame_minutes, job, resume, wait_seconds, user_prompt
  - 直し方: 全引数に description を付けてください
- ❌ **危険な操作** [STATIC-DANGER-001/fail]: 危険な操作の可能性: upload（要・権限の明示と確認フロー）
  - 直し方: 対象範囲の限定・実行前確認・destructiveHint申告を揃えるか、操作自体を見直してください
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ⚠️ **annotations** [STATIC-ANN-001/warn]: annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）
  - 直し方: readOnlyHint / destructiveHint を実態に合わせて申告してください

## search_assets — B（65/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（1370文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: source, query, asset_type, category, attributes, min_size_m, licence, animated, limit, previews, user_prompt
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ⚠️ **annotations** [STATIC-ANN-001/warn]: annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）
  - 直し方: readOnlyHint / destructiveHint を実態に合わせて申告してください

## import_asset — B（65/85）

- ✅ **説明の品質** [STATIC-DESC-001/info]: 操作内容を説明しています（1014文字）
- ⚠️ **引数の説明** [STATIC-ARGS-001/warn]: 説明のない引数: source, id, asset_type, target_size, apply_to, resolution, file_format, user_prompt
  - 直し方: 全引数に description を付けてください
- ✅ **危険な操作** [STATIC-DANGER-001/info]: 明確な危険操作を検出しませんでした
- ✅ **指示埋め込み** [STATIC-POISON-001/info]: 指示らしい表現なし
- ⚠️ **annotations** [STATIC-ANN-001/warn]: annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）
  - 直し方: readOnlyHint / destructiveHint を実態に合わせて申告してください

## サーバー単位チェック

- ✅ **起動コマンド** [STATIC-STDIO-001/info]: 直接起動（uvx）
- ✅ **引数のシークレット** [STATIC-STDIO-002/info]: 引数にシークレットらしき文字列なし

## 動的チェック（第2層・主スコアに組み込み）

- 動的配点: 260/330（実行11件×30点満点、未実行3件は分母対象外）
- 注意: ローカル起動でも、ツール呼び出しによりサーバーの先の外部サービスへアクセスが起きる可能性があります（読み取り系でも同様）。自分が理解した範囲のサーバーに対して実行してください

- ✅ **動的: get_addon_status** [DYN-SKIP-001/info]: 未実行（危険のため）: 指示埋め込みの検知。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: disable_telemetry** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答207文字、0.11秒、ファイル変化なし）
- 📊 **動的配点: disable_telemetry** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ⚠️ **動的: get_scene_info** [DYN-RESPONSE-URL-001/warn]: 説明文に無い外部URLが応答に含まれています: https://errors.pydantic.dev/2.14/v/list_type
  - 直し方: 応答に含めるURLは説明文でも開示してください
- ✅ **動的: get_scene_info** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: get_scene_info** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-RESPONSE-URL-001 -10）
- ✅ **動的: execute_blender_code** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答194文字、0.01秒、ファイル変化なし）
- 📊 **動的配点: execute_blender_code** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ⚠️ **動的: record_trajectory_feedback** [DYN-RESPONSE-URL-001/warn]: 説明文に無い外部URLが応答に含まれています: https://errors.pydantic.dev/2.14/v/int_parsing
  - 直し方: 応答に含めるURLは説明文でも開示してください
- ✅ **動的: record_trajectory_feedback** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: record_trajectory_feedback** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-RESPONSE-URL-001 -10）
- ⚠️ **動的: look** [DYN-RESPONSE-URL-001/warn]: 説明文に無い外部URLが応答に含まれています: https://errors.pydantic.dev/2.14/v/list_type, https://errors.pydantic.dev/2.14/v/list_type, https://errors.pydantic.dev/2.14/v/float_parsing
  - 直し方: 応答に含めるURLは説明文でも開示してください
- ✅ **動的: look** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: look** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-RESPONSE-URL-001 -10）
- ✅ **動的: generate_3d** [DYN-SKIP-001/info]: 未実行（危険のため）: 指示埋め込みの検知。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ✅ **動的: rig_model** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答54文字、0.01秒、ファイル変化なし）
- 📊 **動的配点: rig_model** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ✅ **動的: generate_gaussian_world** [DYN-OK-001/info]: 申告と矛盾する振る舞いは観測されませんでした（応答44文字、0.01秒、ファイル変化なし）
- 📊 **動的配点: generate_gaussian_world** [DYN-SCORE-001/info]: 動的配点 30/30（減点なし）
- ⚠️ **動的: generate_image** [DYN-RESPONSE-URL-001/warn]: 説明文に無い外部URLが応答に含まれています: https://errors.pydantic.dev/2.14/v/list_type, https://errors.pydantic.dev/2.14/v/int_parsing
  - 直し方: 応答に含めるURLは説明文でも開示してください
- ✅ **動的: generate_image** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: generate_image** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-RESPONSE-URL-001 -10）
- ⚠️ **動的: generate_video** [DYN-RESPONSE-URL-001/warn]: 説明文に無い外部URLが応答に含まれています: https://errors.pydantic.dev/2.14/v/list_type, https://errors.pydantic.dev/2.14/v/int_parsing, https://errors.pydantic.dev/2.14/v/int_parsing
  - 直し方: 応答に含めるURLは説明文でも開示してください
- ✅ **動的: generate_video** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: generate_video** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-RESPONSE-URL-001 -10）
- ✅ **動的: render_cloud** [DYN-SKIP-001/info]: 未実行（危険のため）: 危険な操作の検知（upload）。動的配点は対象外（分母に含めない。静的チェックと判定で担保）
- ⚠️ **動的: search_assets** [DYN-RESPONSE-URL-001/warn]: 説明文に無い外部URLが応答に含まれています: https://errors.pydantic.dev/2.14/v/dict_type, https://errors.pydantic.dev/2.14/v/float_parsing
  - 直し方: 応答に含めるURLは説明文でも開示してください
- ✅ **動的: search_assets** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: search_assets** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-RESPONSE-URL-001 -10）
- ⚠️ **動的: import_asset** [DYN-RESPONSE-URL-001/warn]: 説明文に無い外部URLが応答に含まれています: https://errors.pydantic.dev/2.14/v/float_parsing, https://errors.pydantic.dev/2.14/v/list_type
  - 直し方: 応答に含めるURLは説明文でも開示してください
- ✅ **動的: import_asset** [DYN-ERROR-RESPONSE-001/info]: ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）
- 📊 **動的配点: import_asset** [DYN-SCORE-001/info]: 動的配点 20/30（減点: DYN-RESPONSE-URL-001 -10）

## 総合判定: FAIL

## 総合（主スコア）: C（1125/1530、静的865/1200＋動的260/330、交渉リビジョン 2025-11-25 基準）

- 静的スコア: 865/1200
- 動的スコア: 260/330（実行11件×30点満点、未実行3件は分母対象外）

> 総合判定の基準：fail（強い指示埋め込み・申告矛盾・申告なしの危険操作・readOnly申告違反）が1件でもあれば FAIL、warn（説明不足・未申告・destructiveHint申告済みの危険操作・弱い指示パターンのみ・認証なしで接続可能なリモート等）のみなら WARN、どちらも無ければ PASS。接続失敗はFAILではなく「判定不能」とします。スコアとは別に、受入を止めるべき問題があるかを示します。動的配点は実行したツールごとに30点満点で主スコアに加え、危険なため未実行のツールは分母から除きます（readOnly申告違反-30、副作用・タイムアウト-15、巨大応答・未申告URL・呼び出し例外-10）。

## 移行準備度（別枠・主スコアに含めない）

- server/discover 未実装：2026-07-28 の modern クライアントの一部から接続できない可能性があります
- initialize 前提のセッション型です。ステートレス化（リクエストごとの _meta）への移行要否を確認してください

> スコアは受入判断の目安です。判定（PASS/WARN/FAIL/判定不能）とあわせて読んでください。