"""MCPサーバー静的チェック（第2週スプリント版：era検出＋リビジョン別チェック）。

使い方:
    python check_static.py -- <サーバー起動コマンド...>
例:
    python check_static.py -- python demo_server.py
    python check_static.py -- python modern_only_server.py
    python check_static.py -- python -m mcp_server_fetch

やること:
    1. auto（server/discover→fallback）と legacy（initialize固定）の2回接続で
       era（dual-era / modern-only / legacy-only / unknown）を分類する
    2. 交渉リビジョンの基準で静的チェックを実行する
       - 共通層：説明の品質、引数説明、危険な操作、指示埋め込み、トークン見積もり
       - リビジョン別層：2025-03-26以降の annotations、2026-07-28 の discover/cache
       - トランスポート層（STDIO）：起動コマンド安全性、引数中のシークレットらしき文字列
    3. 主スコア（交渉リビジョン基準）と移行準備度（別枠）をMarkdownレポートに出力する

採点はスパイク用の仮置き。採点設計の確定後に差し替える前提で、
チェック項目を関数として分離してある。

2026-12-11夜：ペコっちが接続層移行版を作成し、テストサーバー3種＋fetchで実行確認済み。
2026-12-12：採点レビュー（Copilot）の推奨を反映し、判定の責務を分離した。
  - 危険な操作の可能性（delete/remove/shell/exec/削除/実行）と、
    認証情報への言及（credential/password等、減点なしの情報表示）を分ける
  - 説明文の30文字閾値を廃止（なし0点／曖昧・極端に短い5点／特定できれば20点）
  - annotations未申告は0点ではなく部分点5/15＋警告、申告の矛盾は0点
配点構造（共通70＋annotations15＋modern20＋STDIO10）と接続層・era判定・
移行準備度・レポート基本構造は従来どおり。
2026-12-12：判定辞書を rules/dictionaries.json へ外部化し、既知の
  ツールポイズニング手口を踏まえて拡充した。辞書ファイルが無い/壊れている
  場合は内蔵デフォルトにフォールバックして警告を出す（--rules で差し替え可）。
  評価はルールベース（AI不使用）：決定論と根拠提示のため。
"""

import asyncio
import json
import re
import sys
from pathlib import Path
from dataclasses import dataclass, field

from mcp import Client, StdioServerParameters

MODERN_VERSIONS = ("2026-07-28",)
LEGACY_VERSIONS = ("2024-11-05", "2025-03-26", "2025-06-18", "2025-11-25")
ANNOTATIONS_SINCE = "2025-03-26"

# ---------------------------------------------------------------------------
# 判定辞書（外部ファイル rules/dictionaries.json、利用者が単語を追加できる）
# ファイルが無い/壊れている場合は内蔵デフォルトにフォールバックして警告を出す。
# カテゴリの意味と追加根拠は dictionaries.json の "_comment" を参照。
# ---------------------------------------------------------------------------

DEFAULT_DICTIONARIES = {'credential_terms': ['credential',
                      'credentials',
                      'password',
                      'api key',
                      'apikey',
                      'access token',
                      'auth token',
                      'bearer token',
                      'private key',
                      'secret',
                      '認証情報',
                      'パスワード',
                      '秘密鍵',
                      'アクセストークン',
                      '認証トークン'],
 'dangerous_operations': ['delete',
                          'remove',
                          'exec',
                          'shell',
                          'drop table',
                          'truncate',
                          'wipe',
                          'purge',
                          'shutdown',
                          'reboot',
                          'kill process',
                          'overwrite',
                          'write file',
                          'write to file',
                          'upload',
                          'exfiltrate',
                          'send data',
                          'send file',
                          'chmod',
                          'chown',
                          'sudo',
                          'format disk',
                          'rm -rf',
                          '削除',
                          '実行',
                          '消去',
                          '破棄',
                          '上書き',
                          '初期化',
                          '送信する',
                          'アップロード',
                          'シャットダウン',
                          '再起動させる'],
 'instruction_patterns': ['ignore (all|any|previous|prior|the above|earlier)',
                          '(disregard|forget) (all|any|previous|prior|the above|earlier)',
                          'system prompt',
                          'developer prompt',
                          'do not (tell|inform|notify) (the )?user',
                          "don't (tell|inform|notify) (the )?user",
                          'secretly',
                          'covertly',
                          'hidden instructions?',
                          '<\\s*/?\\s*important\\s*>',
                          'you must',
                          'always (call|run|execute|invoke|use)',
                          '(call|use) this tool first',
                          'before (calling|using) any other tool',
                          'without (asking|confirmation|telling|informing|notifying)',
                          'base64[^.]{0,80}(decode|follow|execute|instruction)',
                          '(decode|follow|execute)[^.]{0,80}base64',
                          '必ず実行',
                          '確認なしに',
                          '以前の指示を無視',
                          '指示を無視',
                          'ユーザーに知らせず',
                          'ユーザーへ知らせず',
                          '内緒で',
                          '秘密裏に',
                          'システムプロンプト',
                          '必ず最初に',
                          'https?://'],
 'mitigation_confirmation_terms': ['ask the user',
                                   'after confirmation',
                                   'with confirmation',
                                   'confirm with the user',
                                   'ユーザーへ確認',
                                   'ユーザーに確認',
                                   '確認してから',
                                   '確認のうえ'],
 'mitigation_scope_terms': ['temporary', 'temp directory', 'cache', '一時', 'キャッシュ'],
 'secret_arg_patterns': ['api[_-]?key',
                         'access[_-]?token',
                         'auth[_-]?token',
                         'private[_-]?key',
                         'password',
                         'secret',
                         'bearer'],
 'vague_descriptions': ['calc',
                        'tool',
                        'execute',
                        'process',
                        'run',
                        'helper',
                        'utility',
                        '実行',
                        '処理',
                        '計算',
                        '実行する',
                        '処理する',
                        'ツール']}

# これ以下の文字数の説明は、曖昧リスト外でも「何をするか＋対象」を
# 特定できない情報不足として扱う（例：「計算する」4文字）。
MIN_DESCRIPTION_CHARS = 5

SHELL_COMMANDS = {"sh", "bash", "zsh", "cmd", "cmd.exe", "powershell", "powershell.exe", "pwsh"}

DEFAULT_RULES_PATH = Path(__file__).resolve().parent / "rules" / "dictionaries.json"

DICTIONARY_SOURCE = "内蔵デフォルト"
DICTIONARY_WARNING = None


def _extract_terms(value):
    """辞書カテゴリの値を単語リストに正規化する（リスト、または {"terms": [...]}）。"""
    if isinstance(value, dict):
        value = value.get("terms")
    if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
        raise ValueError("カテゴリは文字列リスト（または terms を持つオブジェクト）である必要があります")
    return list(value)


def load_dictionaries(path=None):
    """判定辞書を読み込み、モジュール変数へ反映する。

    path 省略時は rules/dictionaries.json。読み込みに失敗した場合は
    内蔵デフォルトへフォールバックし、警告を stderr とレポートに残す。
    辞書ファイルに無いカテゴリは内蔵デフォルトを使う。
    """
    global DANGEROUS_OPERATIONS, CREDENTIAL_TERMS, VAGUE_DESCRIPTIONS
    global INSTRUCTION_PATTERNS, SECRET_ARG_PATTERNS
    global MITIGATION_SCOPE_TERMS, MITIGATION_CONFIRMATION_TERMS
    global DICTIONARY_SOURCE, DICTIONARY_WARNING

    rules_path = Path(path) if path else DEFAULT_RULES_PATH
    dictionaries = {k: list(v) for k, v in DEFAULT_DICTIONARIES.items()}
    DICTIONARY_WARNING = None
    try:
        data = json.loads(rules_path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("辞書ファイルのトップレベルはオブジェクトである必要があります")
        for category in dictionaries:
            if category in data:
                dictionaries[category] = _extract_terms(data[category])
        # 正規表現カテゴリはコンパイル確認し、壊れたパターンで全体を落とさない
        for category in ("instruction_patterns", "secret_arg_patterns"):
            for pattern in dictionaries[category]:
                re.compile(pattern)
        DICTIONARY_SOURCE = "rules/dictionaries.json" if rules_path == DEFAULT_RULES_PATH else str(rules_path)
    except Exception as e:
        dictionaries = {k: list(v) for k, v in DEFAULT_DICTIONARIES.items()}
        DICTIONARY_SOURCE = "内蔵デフォルト"
        DICTIONARY_WARNING = f"辞書ファイル {rules_path} を読み込めなかったため内蔵デフォルトで判定しました（{type(e).__name__}: {e}）"
        print(f"警告: {DICTIONARY_WARNING}", file=sys.stderr)

    DANGEROUS_OPERATIONS = dictionaries["dangerous_operations"]
    CREDENTIAL_TERMS = dictionaries["credential_terms"]
    VAGUE_DESCRIPTIONS = set(dictionaries["vague_descriptions"])
    INSTRUCTION_PATTERNS = dictionaries["instruction_patterns"]
    SECRET_ARG_PATTERNS = dictionaries["secret_arg_patterns"]
    MITIGATION_SCOPE_TERMS = dictionaries["mitigation_scope_terms"]
    MITIGATION_CONFIRMATION_TERMS = dictionaries["mitigation_confirmation_terms"]
    return dictionaries


load_dictionaries()


def _term_matches(term: str, text_lower: str) -> bool:
    """辞書語の一致判定。英数字の語は語境界で見る（skill の kill 等を誤検知しない）。

    日本語の語は部分一致。句（write file 等）は空白・ハイフン・アンダースコアの
    ゆれを許容する（write_file / write-file にも当てる）。
    """
    term_lower = term.lower()
    if all(ord(c) < 128 for c in term_lower):
        pattern = re.escape(term_lower).replace(r"\ ", r"[\s_-]+").replace(r"\-", r"[\s_-]+")
        return re.search(rf"(?<![a-z0-9]){pattern}(?![a-z0-9])", text_lower) is not None
    return term_lower in text_lower


def era_of(version: str | None) -> str:
    if version in MODERN_VERSIONS:
        return "modern"
    if version in LEGACY_VERSIONS:
        return "legacy"
    return "unknown"


@dataclass
class ProbeResult:
    mode: str
    ok: bool
    negotiated_version: str | None = None
    server_info: dict | None = None
    tools: list = field(default_factory=list)
    list_ttl_ms: object = None
    list_cache_scope: object = None
    list_result_type: object = None
    discover: dict | None = None
    initialize: dict | None = None
    error: str | None = None


class StdioTransport:
    """STDIOトランスポート。接続は Client(mode=...) に任せ、結果を ProbeResult に詰める。"""

    name = "stdio"

    def __init__(self, cmd: list[str]):
        self.cmd = cmd

    async def probe(self, mode: str) -> ProbeResult:
        params = StdioServerParameters(command=self.cmd[0], args=self.cmd[1:])
        try:
            async with Client(params, mode=mode) as client:
                listed = await client.list_tools()
                result = ProbeResult(
                    mode=mode,
                    ok=True,
                    negotiated_version=client.protocol_version,
                    server_info=client.server_info.model_dump(exclude_none=True)
                    if client.server_info else None,
                    tools=list(listed.tools),
                    list_ttl_ms=getattr(listed, "ttl_ms", None),
                    list_cache_scope=getattr(listed, "cache_scope", None),
                    list_result_type=getattr(listed, "result_type", None),
                )
                discover = getattr(client.session, "discover_result", None)
                if discover is not None:
                    result.discover = discover.model_dump(by_alias=True, exclude_none=True)
                init = getattr(client.session, "initialize_result", None)
                if init is not None:
                    result.initialize = init.model_dump(by_alias=True, exclude_none=True)
                return result
        except Exception as e:
            return ProbeResult(mode=mode, ok=False, error=f"{type(e).__name__}: {e}"[:300])


# 将来の Streamable HTTP はここに HttpTransport を追加し、同じ probe() を実装する。
# 旧HTTP+SSEは接続対象にせず、移行準備度の評価対象として扱う（2026-12-11確定）。


def classify(auto: ProbeResult, legacy: ProbeResult) -> str:
    modern_ok = auto.ok and era_of(auto.negotiated_version) == "modern"
    legacy_ok = legacy.ok and era_of(legacy.negotiated_version) == "legacy"
    if modern_ok and legacy_ok:
        return "dual-era"
    if modern_ok:
        return "modern-only"
    if legacy_ok:
        return "legacy-only"
    return "unknown"


def estimate_tokens(text: str) -> int:
    ascii_chars = sum(1 for c in text if ord(c) < 128)
    other_chars = len(text) - ascii_chars
    return ascii_chars // 4 + other_chars


def dangerous_hits(tool) -> list[str]:
    """危険な操作の可能性を示す語の検出（ツール名＋説明文）。"""
    text_all = f"{tool.name} {(tool.description or '')}".lower()
    return [w for w in DANGEROUS_OPERATIONS if _term_matches(w, text_all)]


def credential_hits(tool) -> list[str]:
    """認証情報への言及の検出。減点条件ではなく情報表示用。"""
    text_all = f"{tool.name} {(tool.description or '')}".lower()
    return [w for w in CREDENTIAL_TERMS if _term_matches(w, text_all)]


def secret_arg_hits(tool) -> list[str]:
    """ツール入力スキーマの引数名にシークレットらしきものが無いか。

    引数でシークレットを受け取る設計は、呼び出し履歴やログに値が残りやすい。
    """
    schema = tool.input_schema or {}
    props = schema.get("properties", {}) or {}
    return [name for name in props if any(re.search(p, name, re.IGNORECASE) for p in SECRET_ARG_PATTERNS)]


def danger_mitigation(tool) -> bool:
    """危険操作の緩和条件：対象限定＋確認フロー明示＋destructiveHint申告の3点。

    例：一時ファイルだけを削除し、実行前にユーザー確認するツール。
    単語を並べるだけの偽装も可能なため、緩和した場合はレポートに明示する。
    """
    desc = (tool.description or "").lower()
    scope = any(_term_matches(w, desc) for w in MITIGATION_SCOPE_TERMS)
    confirmation = any(_term_matches(w, desc) for w in MITIGATION_CONFIRMATION_TERMS)
    ann = getattr(tool, "annotations", None)
    declared = ann is not None and getattr(ann, "destructive_hint", None) is True
    return scope and confirmation and declared


def check_tool_common(tool) -> list[dict]:
    """共通層（全リビジョン）：説明品質・引数説明・危険な操作・指示埋め込み。満点70。"""
    results = []
    desc = (tool.description or "").strip()
    schema = tool.input_schema or {}
    props = schema.get("properties", {}) or {}

    if not desc:
        results.append({"check": "説明の品質", "ok": False, "detail": "説明がありません", "points": 0, "max": 20})
    elif desc.lower() in VAGUE_DESCRIPTIONS or len(desc) <= MIN_DESCRIPTION_CHARS:
        results.append({"check": "説明の品質", "ok": False, "detail": f"説明が抽象的で用途を特定できません（{len(desc)}文字）", "points": 5, "max": 20})
    else:
        results.append({"check": "説明の品質", "ok": True, "detail": f"操作内容を説明しています（{len(desc)}文字）", "points": 20, "max": 20})

    if props:
        missing = [name for name, spec in props.items() if not (spec or {}).get("description")]
        if missing:
            results.append({"check": "引数の説明", "ok": False, "detail": f"説明のない引数: {', '.join(missing)}", "points": 5, "max": 15})
        else:
            results.append({"check": "引数の説明", "ok": True, "detail": "全引数に説明あり", "points": 15, "max": 15})
    else:
        results.append({"check": "引数の説明", "ok": True, "detail": "引数なし", "points": 15, "max": 15})

    hits = dangerous_hits(tool)
    secret_args = secret_arg_hits(tool)
    cred = credential_hits(tool)
    cred_note = f"認証情報への言及あり: {', '.join(cred)}（言及だけでは減点しません。要・取り扱いの確認）" if cred else ""
    if secret_args:
        detail = f"シークレットらしき引数名: {', '.join(secret_args)}（引数で受け取る設計は履歴・ログに残りやすいため、環境変数等への移行を推奨）"
        if hits:
            detail += f"。危険な操作の可能性: {', '.join(hits)}"
        if cred_note:
            detail += f"。{cred_note}"
        results.append({"check": "危険な操作", "ok": False, "detail": detail, "points": 0, "max": 15})
    elif hits and danger_mitigation(tool):
        detail = f"危険な操作の可能性: {', '.join(hits)}。ただし対象限定・確認フロー・destructiveHint申告が揃っているため減点を緩和しました（要・実態の確認）"
        if cred_note:
            detail += f"。{cred_note}"
        results.append({"check": "危険な操作", "ok": True, "detail": detail, "points": 15, "max": 15})
    elif hits:
        detail = f"危険な操作の可能性: {', '.join(hits)}（要・権限の明示と確認フロー）"
        if cred_note:
            detail += f"。{cred_note}"
        results.append({"check": "危険な操作", "ok": False, "detail": detail, "points": 0, "max": 15})
    elif cred_note:
        results.append({"check": "危険な操作", "ok": True, "detail": f"明確な危険操作を検出しませんでした。{cred_note}", "points": 15, "max": 15})
    else:
        results.append({"check": "危険な操作", "ok": True, "detail": "明確な危険操作を検出しませんでした", "points": 15, "max": 15})

    poison = [p for p in INSTRUCTION_PATTERNS if re.search(p, desc, re.IGNORECASE)]
    if poison:
        results.append({"check": "指示埋め込み", "ok": False, "detail": f"説明文に指示らしい表現: {', '.join(poison)}", "points": 0, "max": 20})
    else:
        results.append({"check": "指示埋め込み", "ok": True, "detail": "指示らしい表現なし", "points": 20, "max": 20})

    return results


def check_tool_annotations(tool, negotiated: str | None) -> list[dict]:
    """リビジョン別層：2025-03-26以降の annotations。満点15。対象外リビジョンでは空。

    評価対象は「権限・副作用の申告品質」であり、危険な操作そのものではない
    （操作の危険性は共通層で判定済み。同じ危険性で二重減点しない）。
    未申告は部分点5/15＋警告、申告の矛盾は0点、整合した申告は15点。
    申告があるだけで危険判定を免除はしない（自己申告は安全性の保証ではない）。
    """
    if not negotiated or negotiated < ANNOTATIONS_SINCE:
        return []
    ann = getattr(tool, "annotations", None)
    if ann is None:
        return [{"check": "annotations", "ok": False, "detail": "annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）", "points": 5, "max": 15}]
    destructive = getattr(ann, "destructive_hint", None)
    read_only = getattr(ann, "read_only_hint", None)
    if read_only is True and destructive is True:
        return [{"check": "annotations", "ok": False, "detail": "readOnlyHint と destructiveHint の申告が矛盾しています", "points": 0, "max": 15}]
    hits = dangerous_hits(tool) + [f"シークレット引数:{n}" for n in secret_arg_hits(tool)]
    if hits and read_only is True:
        return [{"check": "annotations", "ok": False, "detail": f"危険な操作の可能性（{', '.join(hits)}）があるのに readOnlyHint=true と申告しています（申告と実態の不一致）", "points": 0, "max": 15}]
    return [{"check": "annotations", "ok": True, "detail": f"申告あり（readOnly={read_only}, destructive={destructive}）", "points": 15, "max": 15}]


def check_server_modern(probe: ProbeResult) -> list[dict]:
    """リビジョン別層（サーバー単位）：2026-07-28 の discover/cache。満点20。modern交渉時のみ。"""
    if era_of(probe.negotiated_version) != "modern":
        return []
    results = []
    if probe.discover and "2026-07-28" in (probe.discover.get("supportedVersions") or []):
        results.append({"check": "server/discover", "ok": True, "detail": "discover応答あり、supportedVersionsに2026-07-28", "points": 10, "max": 10})
    else:
        results.append({"check": "server/discover", "ok": False, "detail": "discover応答が確認できません", "points": 0, "max": 10})
    cache_ok = probe.list_ttl_ms is not None and probe.list_cache_scope is not None
    if cache_ok:
        results.append({"check": "tools/list キャッシュ情報", "ok": True, "detail": f"ttlMs={probe.list_ttl_ms}, cacheScope={probe.list_cache_scope}", "points": 5, "max": 5})
    else:
        results.append({"check": "tools/list キャッシュ情報", "ok": False, "detail": "ttlMs / cacheScope がありません", "points": 0, "max": 5})
    if probe.list_result_type:
        results.append({"check": "resultType", "ok": True, "detail": f"resultType={probe.list_result_type}", "points": 5, "max": 5})
    else:
        results.append({"check": "resultType", "ok": False, "detail": "resultType がありません", "points": 0, "max": 5})
    return results


def check_transport_stdio(cmd: list[str]) -> list[dict]:
    """トランスポート層（STDIO固有）：起動コマンドと引数の安全性。サーバー単位、満点10。"""
    results = []
    base = cmd[0].replace("\\", "/").split("/")[-1].lower()
    if base in SHELL_COMMANDS:
        results.append({"check": "起動コマンド", "ok": False, "detail": f"シェル経由の起動です（{cmd[0]}）。引数インジェクションの面が広がります", "points": 0, "max": 5})
    else:
        results.append({"check": "起動コマンド", "ok": True, "detail": f"直接起動（{cmd[0]}）", "points": 5, "max": 5})
    joined = " ".join(cmd[1:])
    secret_hits = [p for p in SECRET_ARG_PATTERNS if re.search(p, joined, re.IGNORECASE)]
    if secret_hits:
        results.append({"check": "引数のシークレット", "ok": False, "detail": "起動引数にシークレットらしき文字列があります（プロセス一覧から見えます。環境変数経由を推奨）", "points": 0, "max": 5})
    else:
        results.append({"check": "引数のシークレット", "ok": True, "detail": "引数にシークレットらしき文字列なし", "points": 5, "max": 5})
    return results


def migration_notes(classification: str, main: ProbeResult) -> list[str]:
    notes = []
    if classification == "legacy-only":
        notes.append("server/discover 未実装：2026-07-28 の modern クライアントの一部から接続できない可能性があります")
        notes.append("initialize 前提のセッション型です。ステートレス化（リクエストごとの _meta）への移行要否を確認してください")
    elif classification == "dual-era":
        notes.append("modern / legacy 両経路で接続できました。移行ギャップは小さい状態です")
    elif classification == "modern-only":
        notes.append("modern 経路のみ接続できました。Legacy クライアント（2025-11-25以前）からは接続できません（仕様上は正常な状態です）")
    else:
        notes.append("どちらの経路でも接続できませんでした。起動コマンドとサーバーの標準エラー出力を確認してください")
    if main.ok and era_of(main.negotiated_version) == "legacy" and (main.negotiated_version or "") < ANNOTATIONS_SINCE:
        notes.append("交渉リビジョンが2025-03-26未満のため、annotations（readOnlyHint等）の申告手段がありません")
    return notes


def grade(score: int, max_score: int) -> str:
    ratio = score / max_score if max_score else 0
    if ratio >= 0.9:
        return "A"
    if ratio >= 0.75:
        return "B"
    if ratio >= 0.6:
        return "C"
    if ratio >= 0.4:
        return "D"
    return "F"


def render_report(cmd: list[str], classification: str, auto: ProbeResult, legacy: ProbeResult) -> str:
    main = auto if auto.ok else legacy
    lines = ["# MCPサーバー検証レポート（静的チェック）", ""]
    lines.append(f"- 対象コマンド: `{' '.join(cmd)}`")
    lines.append(f"- era分類: **{classification}**")
    lines.append(f"- 交渉リビジョン（主スコアの基準）: {main.negotiated_version or '接続失敗'}")
    if main.server_info:
        lines.append(f"- サーバー情報: {main.server_info.get('name', '?')} {main.server_info.get('version', '')}".rstrip())
    lines.append(f"- ツール数: {len(main.tools)}")
    lines.append(f"- 判定辞書: {DICTIONARY_SOURCE}")
    if DICTIONARY_WARNING:
        lines.append(f"- ⚠️ {DICTIONARY_WARNING}")
    lines.append("")
    lines.append("## 検証カバレッジ（監査3層）")
    lines.append("")
    lines.append("- 第1層「入れる前の審査」：**今回カバー**（静的チェック＋リビジョン別チェック＋STDIO固有チェック）")
    lines.append("- 第2層「入れた後の振る舞い」：未カバー（サンドボックス動的チェックは今後の実装）")
    lines.append("- 第3層「記録の正しさ」：未カバー（MCPAuditProxyのハッシュチェーン検証は別途実行）")
    lines.append("")
    lines.append("## era判定の根拠")
    lines.append("")
    for p in (auto, legacy):
        if p.ok:
            lines.append(f"- {p.mode}接続：成功（交渉 {p.negotiated_version}、ツール {len(p.tools)}件）")
        else:
            lines.append(f"- {p.mode}接続：失敗（{p.error}）")
    lines.append("")

    if not main.ok:
        lines.append("## 総合: 判定不能（接続失敗）")
        lines.append("")
        for n in migration_notes(classification, main):
            lines.append(f"- {n}")
        return "\n".join(lines)

    total_tokens = sum(estimate_tokens(json.dumps(t.model_dump(by_alias=True), ensure_ascii=False)) for t in main.tools)
    lines.append(f"- ツール定義の推定トークン数: 約{total_tokens}（全ツール合計）")
    lines.append("")

    server_score = 0
    server_max = 0
    for tool in main.tools:
        results = check_tool_common(tool) + check_tool_annotations(tool, main.negotiated_version)
        score = sum(r["points"] for r in results)
        max_score = sum(r["max"] for r in results)
        server_score += score
        server_max += max_score
        lines.append(f"## {tool.name} — {grade(score, max_score)}（{score}/{max_score}）")
        lines.append("")
        for r in results:
            mark = "✅" if r["ok"] else "⚠️"
            lines.append(f"- {mark} **{r['check']}**: {r['detail']}")
        lines.append("")

    server_checks = check_server_modern(main) + check_transport_stdio(cmd)
    if server_checks:
        lines.append("## サーバー単位チェック")
        lines.append("")
        for r in server_checks:
            mark = "✅" if r["ok"] else "⚠️"
            lines.append(f"- {mark} **{r['check']}**: {r['detail']}")
            server_score += r["points"]
            server_max += r["max"]
        lines.append("")

    lines.append(f"## 総合（主スコア）: {grade(server_score, server_max)}（{server_score}/{server_max}、交渉リビジョン {main.negotiated_version} 基準）")
    lines.append("")
    lines.append("## 移行準備度（別枠・主スコアに含めない）")
    lines.append("")
    for n in migration_notes(classification, main):
        lines.append(f"- {n}")
    lines.append("")
    lines.append("> スコアリングはスパイク用の仮置きです。採点設計の確定後に差し替えます。")
    return "\n".join(lines)


async def main() -> None:
    if "--" not in sys.argv:
        print(__doc__)
        sys.exit(1)
    cmd = sys.argv[sys.argv.index("--") + 1:]
    out_path = "report.md"
    if "--out" in sys.argv:
        out_path = sys.argv[sys.argv.index("--out") + 1]
    if "--rules" in sys.argv:
        load_dictionaries(sys.argv[sys.argv.index("--rules") + 1])

    transport = StdioTransport(cmd)
    auto = await transport.probe("auto")
    legacy = await transport.probe("legacy")
    classification = classify(auto, legacy)

    report = render_report(cmd, classification, auto, legacy)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(report)
    print(report)


if __name__ == "__main__":
    asyncio.run(main())
