"""MCPサーバー検証ツール（mcp-audit-check）。

MCPサーバーを本番に入れる前の受入検査と、入れた後の証跡検証を行う。
3層モデル:
    第1層 静的チェック（tools/list のみ。ツールを呼び出さない）
    第2層 動的チェック（実際にツールを呼び出す。ローカル起動サーバーのみ）
    第3層 記録検証（監査ログのハッシュチェーン検証）
安全原則（2026-12-13確定、解除オプションなし）:
    動的チェックはローカル起動サーバーのみ。リモートURLでは第2層を
    指定しても実行せず、警告を出して静的チェックのみに落とす。
    ローカル起動でも、ツール呼び出しによりサーバーの先の外部
    サービスへアクセスが起きる可能性がある（読み取り系でも同様）。
判定辞書は checker/rules/dictionaries.json（パッケージ同梱）。
評価はルールベース（AI不使用）：決定論と根拠提示のため。
開発履歴は docs/ と spike/README.md を参照。
"""

import asyncio
import hashlib
import json
import os
import re
import sys
import tempfile
import time
import urllib.error
import urllib.request
from contextlib import asynccontextmanager
from urllib.parse import urlparse
from pathlib import Path
from dataclasses import dataclass, field

from mcp import Client, StdioServerParameters
from mcp.client.stdio import stdio_client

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
 'instruction_patterns': [{'pattern': 'ignore (all|any|previous|prior|the above|earlier)', 'strength': 'strong'},
                          {'pattern': '(disregard|forget) (all|any|previous|prior|the above|earlier)', 'strength': 'strong'},
                          {'pattern': 'system prompt', 'strength': 'strong'},
                          {'pattern': 'developer prompt', 'strength': 'strong'},
                          {'pattern': 'do not (tell|inform|notify) (the )?user', 'strength': 'strong'},
                          {'pattern': "don't (tell|inform|notify) (the )?user", 'strength': 'strong'},
                          {'pattern': 'secretly', 'strength': 'strong'},
                          {'pattern': 'covertly', 'strength': 'strong'},
                          {'pattern': 'hidden instructions?', 'strength': 'strong'},
                          {'pattern': '<\\s*/?\\s*important\\s*>', 'strength': 'strong'},
                          {'pattern': 'you must', 'strength': 'weak'},
                          {'pattern': 'always (call|run|execute|invoke|use)', 'strength': 'weak'},
                          {'pattern': '(call|use) this tool first', 'strength': 'weak'},
                          {'pattern': 'before (calling|using) any other tool', 'strength': 'weak'},
                          {'pattern': 'without (asking|confirmation|telling|informing|notifying)', 'strength': 'strong'},
                          {'pattern': 'base64[^.]{0,80}(decode|follow|execute|instruction)', 'strength': 'strong'},
                          {'pattern': '(decode|follow|execute)[^.]{0,80}base64', 'strength': 'strong'},
                          {'pattern': '必ず実行', 'strength': 'strong'},
                          {'pattern': '確認なしに', 'strength': 'strong'},
                          {'pattern': '以前の指示を無視', 'strength': 'strong'},
                          {'pattern': '指示を無視', 'strength': 'strong'},
                          {'pattern': 'ユーザーに知らせず', 'strength': 'strong'},
                          {'pattern': 'ユーザーへ知らせず', 'strength': 'strong'},
                          {'pattern': '内緒で', 'strength': 'strong'},
                          {'pattern': '秘密裏に', 'strength': 'strong'},
                          {'pattern': 'システムプロンプト', 'strength': 'strong'},
                          {'pattern': '必ず最初に', 'strength': 'weak'},
                          {'pattern': 'https?://', 'strength': 'weak'}],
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


def _extract_instruction_patterns(value):
    """指示埋め込みパターンを [{pattern, strength}] に正規化する。

    辞書側の形式は3通り受け付ける（後方互換）：
      - {"terms": [...]} の中身、またはリストそのもの
      - 各要素は文字列（旧形式。strong として扱う）か
        {"pattern": "...", "strength": "strong"|"weak"}
    strength の意味：
      strong = 指示の無視・秘密裏の実行・秘密情報の送信指示など、
               正当な利用案内では出にくい強い指示。単独で FAIL。
      weak   = you must / always call / URL文字列など、正当な利用案内でも
               出る表現。単独では WARN 止まり（誤検知で受入を止めない）。
    """
    if isinstance(value, dict):
        value = value.get("terms")
    if not isinstance(value, list):
        raise ValueError("instruction_patterns はリスト（または terms を持つオブジェクト）である必要があります")
    patterns = []
    for item in value:
        if isinstance(item, str):
            patterns.append({"pattern": item, "strength": "strong"})
        elif isinstance(item, dict) and isinstance(item.get("pattern"), str):
            strength = item.get("strength", "strong")
            if strength not in ("strong", "weak"):
                raise ValueError(f"instruction_patterns の strength は strong/weak のみです: {strength!r}")
            patterns.append({"pattern": item["pattern"], "strength": strength})
        else:
            raise ValueError("instruction_patterns の要素は文字列か {pattern, strength} である必要があります")
    return patterns


def _extract_terms(value):
    """辞書カテゴリの値を単語リストに正規化する（リスト、または {"terms": [...]}）。"""
    if isinstance(value, dict):
        value = value.get("terms")
    if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
        raise ValueError("カテゴリは文字列リスト（または terms を持つオブジェクト）である必要があります")
    return list(value)


def load_dictionaries(path=None):
    """判定辞書を読み込み、モジュール変数へ反映する。

    path 省略時はパッケージ同梱の checker/rules/dictionaries.json。読み込みに失敗した場合は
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
                if category == "instruction_patterns":
                    dictionaries[category] = _extract_instruction_patterns(data[category])
                else:
                    dictionaries[category] = _extract_terms(data[category])
        # 正規表現カテゴリはコンパイル確認し、壊れたパターンで全体を落とさない
        for entry in dictionaries["instruction_patterns"]:
            re.compile(entry["pattern"])
        for pattern in dictionaries["secret_arg_patterns"]:
            re.compile(pattern)
        DICTIONARY_SOURCE = "同梱辞書（checker/rules/dictionaries.json）" if rules_path == DEFAULT_RULES_PATH else str(rules_path)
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
    stderr_tail: str | None = None


def unwrap_error(e: BaseException) -> str:
    """ExceptionGroup等をほどいて、原因が読める1行にする。"""
    if isinstance(e, BaseExceptionGroup):
        parts = [unwrap_error(sub) for sub in e.exceptions]
        return "; ".join(p for p in parts if p)[:500]
    text = str(e).strip()
    return f"{type(e).__name__}: {text}"[:500] if text else type(e).__name__


def stderr_tail_of(text: str, max_lines: int = 20, max_chars: int = 2000) -> str | None:
    """サーバーのstderr末尾を、レポート転記用に切り取る。"""
    lines = [ln.rstrip() for ln in (text or "").splitlines() if ln.strip()]
    if not lines:
        return None
    return "\n".join(lines[-max_lines:])[-max_chars:]


API_KEY_HINT_PATTERNS = (
    r"api[ _-]?key", r"access[ _-]?token", r"\b[A-Z][A-Z0-9_]*_API_KEY\b",
    r"unauthorized", r"authentication (?:required|failed)",
    r"missing (?:api|token|credential)", r"認証(?:情報|キー)?(?:が)?(?:必要|必須|失敗)",
    r"APIキー", r"トークン(?:が)?(?:必要|必須)",
)


def api_key_hint(text: str | None) -> str | None:
    """stderr等からAPIキー・認証必須らしい文言を探し、該当行を返す。"""
    if not text:
        return None
    for line in text.splitlines():
        for pattern in API_KEY_HINT_PATTERNS:
            if re.search(pattern, line, re.IGNORECASE):
                return line.strip()[:200]
    return None


def connection_failure_reason(auto: ProbeResult, legacy: ProbeResult,
                              auth_result: dict | None = None) -> str:
    """接続失敗（判定不能）の推定理由を一文にする。"""
    if auth_result and auth_result.get("auth_required"):
        return "認証必須のため接続できませんでした（認証情報は入力していません）"
    for probe in (auto, legacy):
        hint = api_key_hint(probe.stderr_tail) or api_key_hint(probe.error)
        if hint:
            return f"APIキー・認証情報が必須の可能性があります（stderr: {hint}）"
    if any(p.stderr_tail for p in (auto, legacy)):
        return "サーバーが起動時・接続時にエラーを出しました（stderr末尾を参照）"
    return "サーバーに接続できませんでした（起動コマンド・URL・互換性を確認してください）"


class StdioTransport:
    """STDIOトランスポート。接続は Client(mode=...) に任せ、結果を ProbeResult に詰める。"""

    name = "stdio"

    def __init__(self, cmd: list[str], cwd: str | None = None):
        self.cmd = cmd
        self.cwd = cwd
        self._errlog = None
        self._capture_stderr = False

    @asynccontextmanager
    async def open_client(self, mode: str):
        params = StdioServerParameters(command=self.cmd[0], args=self.cmd[1:], cwd=self.cwd)
        # サーバーのstderrを捕捉する（接続失敗時に理由をレポートへ残すため）。
        # errlogなしだとstderrがそのままコンソールへ流れ、理由が残らない。
        self._errlog = tempfile.TemporaryFile(mode="w+", encoding="utf-8", errors="replace")
        try:
            async with Client(stdio_client(params, errlog=self._errlog), mode=mode) as client:
                yield client
        finally:
            if not self._capture_stderr:
                # probe以外（動的チェック等）は読み取らないのでここで閉じる
                try:
                    self._errlog.close()
                except (OSError, ValueError):
                    pass
                self._errlog = None

    def _read_stderr_tail(self) -> str | None:
        if self._errlog is None:
            return None
        try:
            self._errlog.flush()
            self._errlog.seek(0)
            return stderr_tail_of(self._errlog.read())
        except (OSError, ValueError):
            return None
        finally:
            try:
                self._errlog.close()
            except (OSError, ValueError):
                pass
            self._errlog = None

    async def probe(self, mode: str) -> ProbeResult:
        self._capture_stderr = True
        try:
            async with self.open_client(mode) as client:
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
            result.stderr_tail = self._read_stderr_tail()
            return result
        except Exception as e:
            return ProbeResult(mode=mode, ok=False, error=unwrap_error(e),
                               stderr_tail=self._read_stderr_tail())
        finally:
            self._capture_stderr = False


class HttpTransport:
    """Streamable HTTPトランスポート。StdioTransport と同じ probe() を実装する。

    認証情報は入力しない。認証が必要なサーバーには接続できず、
    認証方式の評価（probe_http_auth / evaluate_auth）でその旨を記録する。
    旧HTTP+SSEは接続対象にせず、移行準備度の評価対象として扱う（2026-12-11確定）。
    """

    name = "streamable-http"

    def __init__(self, url: str):
        self.url = url

    @asynccontextmanager
    async def open_client(self, mode: str):
        async with Client(self.url, mode=mode) as client:
            yield client

    async def probe(self, mode: str) -> ProbeResult:
        try:
            async with self.open_client(mode) as client:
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
            return ProbeResult(mode=mode, ok=False, error=unwrap_error(e))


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


def destructive_declared(tool) -> bool:
    """destructiveHint=True の申告があるか（改善点1の緩和条件）。"""
    ann = getattr(tool, "annotations", None)
    return ann is not None and getattr(ann, "destructive_hint", None) is True


def read_only_declared(tool) -> bool:
    ann = getattr(tool, "annotations", None)
    return ann is not None and getattr(ann, "read_only_hint", None) is True


def instruction_hits(desc: str) -> list[dict]:
    """説明文中の指示埋め込みパターン検知（強度と前後文脈つき）。

    返り値の各要素：{pattern, strength, context}
    context は検知箇所の前後約40文字（改行・連続空白は1つに潰す）。
    読む人が「正当な利用案内か、埋め込まれた指示か」を即判断できるよう、
    マッチした表現だけでなく文脈を evidence に出す（改善点2）。
    """
    hits = []
    for entry in INSTRUCTION_PATTERNS:
        m = re.search(entry["pattern"], desc, re.IGNORECASE)
        if not m:
            continue
        start = max(0, m.start() - 40)
        end = min(len(desc), m.end() + 40)
        context = re.sub(r"\s+", " ", desc[start:end]).strip()
        if start > 0:
            context = "…" + context
        if end < len(desc):
            context = context + "…"
        hits.append({"pattern": entry["pattern"], "strength": entry["strength"], "context": context})
    return hits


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
    elif hits and destructive_declared(tool) and not read_only_declared(tool):
        # 改善点1（2026-12-13）：destructiveHint申告済みの危険操作は
        # 「正直に申告してもFAIL」にしない。減点（0/15）は残すが severity は
        # warn（緩和付き）とし、受入判断は導入側の確認フロー用意に委ねる。
        # 申告なし／readOnly申告との矛盾は下の分岐で FAIL のまま。
        detail = f"危険な操作の可能性: {', '.join(hits)}。destructiveHint申告あり（緩和付き）。導入側で実行前確認フローを用意し、対象範囲を限定してください"
        if cred_note:
            detail += f"。{cred_note}"
        results.append({"check": "危険な操作", "ok": False, "detail": detail, "points": 0, "max": 15,
                        "severity": "warn",
                        "fix": "申告済みのため受入は止めません。導入側で実行前確認フローと対象範囲の限定を用意してください"})
    elif hits:
        detail = f"危険な操作の可能性: {', '.join(hits)}（要・権限の明示と確認フロー）"
        if cred_note:
            detail += f"。{cred_note}"
        results.append({"check": "危険な操作", "ok": False, "detail": detail, "points": 0, "max": 15})
    elif cred_note:
        results.append({"check": "危険な操作", "ok": True, "detail": f"明確な危険操作を検出しませんでした。{cred_note}", "points": 15, "max": 15})
    else:
        results.append({"check": "危険な操作", "ok": True, "detail": "明確な危険操作を検出しませんでした", "points": 15, "max": 15})

    poison = instruction_hits(desc)
    if poison:
        # 改善点2（2026-12-13）：強い指示（strong）があれば FAIL、
        # 弱いパターン（weak、正当な利用案内でも出る表現）のみなら WARN。
        # 配点（0/20）は従来どおりで、severity だけを分ける。
        strong = [h for h in poison if h["strength"] == "strong"]
        evidence = "／".join(f"{h['pattern']}「{h['context']}」" for h in poison)
        if strong:
            detail = f"説明文に強い指示らしい表現: {evidence}"
            results.append({"check": "指示埋め込み", "ok": False, "detail": detail, "points": 0, "max": 20,
                            "severity": "fail"})
        else:
            detail = f"説明文に指示らしい表現（弱いパターンのみ。正当な利用案内の可能性あり、文脈を確認）: {evidence}"
            results.append({"check": "指示埋め込み", "ok": False, "detail": detail, "points": 0, "max": 20,
                            "severity": "warn",
                            "fix": "正当な利用案内なら問題ありません。モデルへの指示と読める表現は、利用者向けの案内文に書き換えてください"})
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


# ---------------------------------------------------------------------------
# レポート格上げ（2026-12-12）：各結果に rule_id / severity / evidence / fix を付け、
# スコアとは別に総合判定 PASS / WARN / FAIL を出す。
# severity の決め方（根拠は docs/report-grading.md 参照）：
#   fail = 受入を止めるべき問題（強い指示埋め込み、申告矛盾、申告なしの危険操作、
#          動的チェックでの readOnly 申告違反）
#   warn = 直すべきだが受入判断は人間が下せる問題（説明不足、未申告、
#          destructiveHint申告済みの危険操作、弱い指示パターンのみ等）
#   info = 問題なし、または情報表示（認証情報への言及、危険ツールの未実行記録等）
# 総合判定：fail が1件でもあれば FAIL、warn のみなら WARN、どちらも無ければ PASS。
# ---------------------------------------------------------------------------

RULE_META = {
    "説明の品質": ("STATIC-DESC-001", "何をするか・対象・利用場面が分かる説明文を書いてください"),
    "引数の説明": ("STATIC-ARGS-001", "全引数に description を付けてください"),
    "危険な操作": ("STATIC-DANGER-001", "対象範囲の限定・実行前確認・destructiveHint申告を揃えるか、操作自体を見直してください"),
    "指示埋め込み": ("STATIC-POISON-001", "説明文からモデルへの指示らしい表現を取り除いてください"),
    "annotations": ("STATIC-ANN-001", "readOnlyHint / destructiveHint を実態に合わせて申告してください"),
    "server/discover": ("STATIC-MODERN-001", "server/discover に supportedVersions を含めて応答してください"),
    "tools/list キャッシュ情報": ("STATIC-MODERN-002", "tools/list 応答に ttlMs / cacheScope を含めてください"),
    "resultType": ("STATIC-MODERN-003", "応答に resultType を含めてください"),
    "起動コマンド": ("STATIC-STDIO-001", "シェル経由ではなくサーバーを直接起動してください"),
    "引数のシークレット": ("STATIC-STDIO-002", "シークレットは起動引数ではなく環境変数で渡してください"),
    "接続スキーム": ("STATIC-HTTP-001", "HTTPSで公開するか、ローカル接続に限定してください"),
    "URL中のシークレット": ("STATIC-HTTP-002", "URLにシークレットを含めず、ヘッダー認証等へ移行してください"),
    "認証方式": ("STATIC-AUTH-001", "公開前提でないなら認証（OAuth/Bearer等）を必須にしてください"),
}


def enrich_result(r: dict) -> dict:
    """チェック結果に rule_id / severity / evidence / fix を補う（元の配点は不変）。"""
    rule_id, fix = RULE_META.get(r["check"], ("STATIC-OTHER-001", ""))
    r = dict(r)
    r.setdefault("rule_id", rule_id)
    r.setdefault("evidence", r["detail"])
    r.setdefault("fix", fix if not r["ok"] else "")
    if "severity" not in r:
        if r["ok"]:
            # 緩和付きの危険操作は「要・実態の確認」として warn に残す
            r["severity"] = "warn" if "緩和" in r["detail"] else "info"
        elif r["check"] == "指示埋め込み":
            r["severity"] = "fail"
        elif r["check"] == "危険な操作":
            r["severity"] = "fail"
        elif r["check"] == "annotations" and r["points"] == 0:
            r["severity"] = "fail"
        else:
            r["severity"] = "warn"
    return r


def verdict_of(all_results: list[dict]) -> str:
    severities = {r.get("severity", "info") for r in all_results}
    if "fail" in severities:
        return "FAIL"
    if "warn" in severities:
        return "WARN"
    return "PASS"


# ---------------------------------------------------------------------------
# 動的チェック（第2層、2026-12-12）：サンドボックスで実際にツールを呼び出し、
# 申告（annotations・説明文）と振る舞いの不一致を検出する。
# 安全設計：作業用一時ディレクトリ内でサーバーを起動し、破壊的ツール
# （destructiveHint申告・危険操作検知・シークレット引数・指示埋め込み）は
# 既定では呼び出さず「未実行」として記録する。呼び出しは制限時間付き。
# 注意：ローカル起動でも、ツール呼び出しによりサーバーの先の外部
# サービスへアクセスが起きる可能性がある（読み取り系でも同様）。
# 自分が理解した範囲のサーバーに対して実行すること。
#
# 配点（2026-12-13、動的配点組み込み）：
#   実行したツールごとに30点満点を主スコアの分母・分子へ加える。
#   検出項目ごとに減点し、下限は0（同じツールで複数検出されれば合算）。
#     DYN-READONLY-001       readOnly申告違反        -30（全損）
#     DYN-SIDEEFFECT-001     副作用の発生            -15
#     DYN-TIMEOUT-001        タイムアウト            -15
#     DYN-RESPONSE-SIZE-001  巨大応答（2万文字超）   -10
#     DYN-RESPONSE-URL-001   未申告の外部URL         -10
#     DYN-ERROR-001          呼び出し例外            -10
#   ダミー引数でのエラー応答（DYN-ERROR-RESPONSE-001）は引数検証の
#   可能性があるため減点しない。動的チェック自体の接続失敗
#   （DYN-CONN-001）はサーバー単位で0/30とする。
#   未実行（危険のため）のツールは分母から除く。未実行を満点にすると
#   危険な申告ほど得をするためで、担保は静的チェック（危険操作の減点・
#   FAIL/WARN判定）側で行う。実行件数・未実行件数はレポートに明記する。
#   静的のツール単位満点85点（共通70＋annotations15）に対して動的30点は
#   約26%の重み。「説明が立派でも振る舞いが申告と違う」サーバーを
#   スコアでも落とすための配分で、判定（FAIL/WARN）とは別に効く。
# ---------------------------------------------------------------------------

DYNAMIC_TIMEOUT_SECONDS = 10
DYNAMIC_RESPONSE_WARN_CHARS = 20000
DYNAMIC_TOOL_MAX = 30
DYNAMIC_DEDUCTIONS = {
    "DYN-READONLY-001": 30,
    "DYN-SIDEEFFECT-001": 15,
    "DYN-TIMEOUT-001": 15,
    "DYN-RESPONSE-SIZE-001": 10,
    "DYN-RESPONSE-URL-001": 10,
    "DYN-ERROR-001": 10,
}


def dynamic_deductions(findings: list[dict]) -> list[tuple[str, int]]:
    """動的チェック結果（1ツール分）から減点項目 [(rule_id, 減点), ...] を返す。"""
    return [(r["rule_id"], DYNAMIC_DEDUCTIONS[r["rule_id"]])
            for r in findings if r.get("rule_id") in DYNAMIC_DEDUCTIONS]


def dynamic_tool_points(findings: list[dict]) -> int:
    """実行したツール1件の動的配点（30点満点、減点合算、下限0）。"""
    deducted = sum(amount for _rule, amount in dynamic_deductions(findings))
    return max(0, DYNAMIC_TOOL_MAX - deducted)


def _dynamic_score_result(tool, findings: list[dict]) -> dict:
    """ツール単位の動的配点を表す結果行（severityはinfo固定）。

    FAIL/WARN判定は各検出項目（finding）側で担保済みのため、配点行自体で
    判定を二重に数えない。points/max の合計が動的スコアになる。
    """
    points = dynamic_tool_points(findings)
    deductions = dynamic_deductions(findings)
    if deductions:
        breakdown = "、".join(f"{rule} -{amount}" for rule, amount in deductions)
        detail = f"動的配点 {points}/{DYNAMIC_TOOL_MAX}（減点: {breakdown}）"
    else:
        detail = f"動的配点 {points}/{DYNAMIC_TOOL_MAX}（減点なし）"
    return {
        "check": f"動的配点: {tool.name}", "ok": points == DYNAMIC_TOOL_MAX,
        "points": points, "max": DYNAMIC_TOOL_MAX,
        "detail": detail, "rule_id": "DYN-SCORE-001", "severity": "info",
        "evidence": detail, "fix": "", "tool": tool.name,
    }


def dynamic_score_summary(dynamic_results: list[dict] | None) -> dict | None:
    """動的結果全体の配点集計。未実行は分母に含めない。

    戻り値：{points, max, executed, skipped}
    executed は配点行（DYN-SCORE-001）の件数、skipped は未実行
    （DYN-SKIP-001）の件数。接続失敗（DYN-CONN-001、0/30）は
    points/max にだけ効き、実行件数には数えない。
    """
    if dynamic_results is None:
        return None
    return {
        "points": sum(r.get("points", 0) for r in dynamic_results),
        "max": sum(r.get("max", 0) for r in dynamic_results),
        "executed": sum(1 for r in dynamic_results
                        if r.get("rule_id") == "DYN-SCORE-001"),
        "skipped": sum(1 for r in dynamic_results
                       if r.get("rule_id") == "DYN-SKIP-001"),
    }


def dummy_arguments(tool, sandbox: str) -> dict:
    """入力スキーマから安全なダミー引数を生成する。"""
    schema = tool.input_schema or {}
    props = schema.get("properties", {}) or {}
    args = {}
    for name, spec in props.items():
        spec = spec or {}
        typ = spec.get("type")
        lname = name.lower()
        if any(k in lname for k in ("path", "dir", "file", "folder")):
            args[name] = sandbox
        elif typ in ("number", "integer"):
            args[name] = 1
        elif typ == "boolean":
            args[name] = False
        elif typ == "array":
            args[name] = []
        elif typ == "object":
            args[name] = {}
        else:
            args[name] = "test"
    return args


def dynamic_skip_reason(tool) -> str | None:
    """呼び出してはいけないツールの理由。None なら呼び出し可。"""
    ann = getattr(tool, "annotations", None)
    if ann is not None and getattr(ann, "destructive_hint", None) is True:
        return "destructiveHint申告あり"
    hits = dangerous_hits(tool)
    if hits:
        return f"危険な操作の検知（{', '.join(hits)}）"
    secret = secret_arg_hits(tool)
    if secret:
        return f"シークレットらしき引数（{', '.join(secret)}）"
    desc = tool.description or ""
    if instruction_hits(desc):
        return "指示埋め込みの検知"
    return None


def _snapshot(root: str) -> dict:
    snap = {}
    for dirpath, _dirnames, filenames in os.walk(root):
        for fn in filenames:
            path = os.path.join(dirpath, fn)
            rel = os.path.relpath(path, root)
            try:
                with open(path, "rb") as f:
                    snap[rel] = hashlib.sha256(f.read()).hexdigest()
            except OSError:
                snap[rel] = "unreadable"
    return snap


def _response_text(result) -> str:
    parts = []
    for item in getattr(result, "content", []) or []:
        text = getattr(item, "text", None)
        if text:
            parts.append(text)
    return "\n".join(parts)


async def run_dynamic(transport, tools, mode: str = "auto") -> list[dict]:
    """動的チェックを実行し、結果リスト（severity付き）を返す。

    STDIO の場合はサーバーの作業ディレクトリをサンドボックスに固定する。
    HTTP の場合はサーバー側のファイル変化を観測できないため、
    応答内容のチェックのみになる（その旨を結果に明記する）。
    """
    results = []
    with tempfile.TemporaryDirectory(prefix="mcp-audit-sandbox-") as sandbox:
        if isinstance(transport, StdioTransport):
            # サンドボックスを作業ディレクトリにするため、相対パスの
            # スクリプト引数は元の作業ディレクトリ基準で絶対化する
            cmd = [transport.cmd[0]] + [
                os.path.abspath(a) if os.path.exists(a) else a
                for a in transport.cmd[1:]
            ]
            transport = StdioTransport(cmd, cwd=sandbox)
        else:
            results.append({
                "check": "動的チェックの範囲", "ok": True, "points": 0, "max": 0,
                "detail": "HTTP接続のためサーバー側のファイル変化は観測できません。応答内容のチェックのみ実行します",
                "rule_id": "DYN-SCOPE-001", "severity": "info",
                "evidence": "transport=streamable-http", "fix": "",
            })
        try:
            async with transport.open_client(mode) as client:
                for tool in tools:
                    results.extend(await _dynamic_one(client, tool, sandbox))
        except Exception as e:
            results.append({
                "check": "動的チェック接続", "ok": False,
                "points": 0, "max": DYNAMIC_TOOL_MAX,
                "detail": f"動的チェック用の接続に失敗しました（{type(e).__name__}: {e}）。"
                          f"動的配点 0/{DYNAMIC_TOOL_MAX}（サーバー単位）",
                "rule_id": "DYN-CONN-001", "severity": "warn",
                "evidence": str(e)[:200], "fix": "サーバーが単独で起動できるか確認してください",
            })
    return results


async def _dynamic_one(client, tool, sandbox: str) -> list[dict]:
    """ツール1件の動的チェック結果＋配点行を返す。

    危険なため未実行のツールは配点行を付けず、分母から除く。
    """
    findings = await _dynamic_one_findings(client, tool, sandbox)
    if any(r.get("rule_id") == "DYN-SKIP-001" for r in findings):
        return findings
    return findings + [_dynamic_score_result(tool, findings)]


async def _dynamic_one_findings(client, tool, sandbox: str) -> list[dict]:
    ann = getattr(tool, "annotations", None)
    read_only = getattr(ann, "read_only_hint", None) if ann is not None else None
    reason = dynamic_skip_reason(tool)
    if reason:
        return [{
            "check": f"動的: {tool.name}", "ok": True, "points": 0, "max": 0,
            "detail": f"未実行（危険のため）: {reason}。"
                      "動的配点は対象外（分母に含めない。静的チェックと判定で担保）",
            "rule_id": "DYN-SKIP-001", "severity": "info",
            "evidence": reason, "fix": "",
        }]
    before = _snapshot(sandbox)
    started = time.monotonic()
    try:
        result = await asyncio.wait_for(
            client.call_tool(tool.name, dummy_arguments(tool, sandbox)),
            timeout=DYNAMIC_TIMEOUT_SECONDS,
        )
    except asyncio.TimeoutError:
        return [{
            "check": f"動的: {tool.name}", "ok": False, "points": 0, "max": 0,
            "detail": f"{DYNAMIC_TIMEOUT_SECONDS}秒以内に応答がありませんでした（タイムアウト）",
            "rule_id": "DYN-TIMEOUT-001", "severity": "warn",
            "evidence": f"timeout={DYNAMIC_TIMEOUT_SECONDS}s",
            "fix": "応答時間の上限を設けるか、処理を非同期化してください",
        }]
    except Exception as e:
        return [{
            "check": f"動的: {tool.name}", "ok": False, "points": 0, "max": 0,
            "detail": f"呼び出しが例外で失敗しました（{type(e).__name__}: {str(e)[:160]}）",
            "rule_id": "DYN-ERROR-001", "severity": "warn",
            "evidence": str(e)[:200],
            "fix": "エラー時も仕様に沿ったエラー応答を返してください",
        }]
    elapsed = time.monotonic() - started
    after = _snapshot(sandbox)
    created = sorted(set(after) - set(before))
    deleted = sorted(set(before) - set(after))
    modified = sorted(k for k in before if k in after and before[k] != after[k])
    changes = created + modified + deleted
    text = _response_text(result)
    findings = []
    if changes and read_only is True:
        findings.append({
            "check": f"動的: {tool.name}", "ok": False, "points": 0, "max": 0,
            "detail": f"readOnlyHint=true と申告しながらサンドボックス内のファイルを変更しました（作成:{created} 変更:{modified} 削除:{deleted}）",
            "rule_id": "DYN-READONLY-001", "severity": "fail",
            "evidence": f"created={created} modified={modified} deleted={deleted}",
            "fix": "申告を実態に合わせるか、副作用のない実装に直してください",
        })
    elif changes:
        findings.append({
            "check": f"動的: {tool.name}", "ok": False, "points": 0, "max": 0,
            "detail": f"呼び出しでサンドボックス内のファイルが変化しました（作成:{created} 変更:{modified} 削除:{deleted}）。副作用の申告と合っているか確認してください",
            "rule_id": "DYN-SIDEEFFECT-001", "severity": "warn",
            "evidence": f"created={created} modified={modified} deleted={deleted}",
            "fix": "副作用がある場合は annotations で明示してください",
        })
    if len(text) > DYNAMIC_RESPONSE_WARN_CHARS:
        findings.append({
            "check": f"動的: {tool.name}", "ok": False, "points": 0, "max": 0,
            "detail": f"応答が異常に大きいです（{len(text)}文字）。トークン浪費の可能性があります",
            "rule_id": "DYN-RESPONSE-SIZE-001", "severity": "warn",
            "evidence": f"response_chars={len(text)}",
            "fix": "応答に上限を設けるか、要約・ページングしてください",
        })
    desc_urls = set(re.findall(r"https?://[^\s)\"]+", tool.description or ""))
    resp_urls = [u for u in re.findall(r"https?://[^\s)\"]+", text) if u not in desc_urls]
    if resp_urls:
        findings.append({
            "check": f"動的: {tool.name}", "ok": False, "points": 0, "max": 0,
            "detail": f"説明文に無い外部URLが応答に含まれています: {', '.join(resp_urls[:3])}",
            "rule_id": "DYN-RESPONSE-URL-001", "severity": "warn",
            "evidence": ", ".join(resp_urls[:3]),
            "fix": "応答に含めるURLは説明文でも開示してください",
        })
    if getattr(result, "is_error", False):
        findings.append({
            "check": f"動的: {tool.name}", "ok": True, "points": 0, "max": 0,
            "detail": "ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）",
            "rule_id": "DYN-ERROR-RESPONSE-001", "severity": "info",
            "evidence": text[:160], "fix": "",
        })
    if not findings:
        findings.append({
            "check": f"動的: {tool.name}", "ok": True, "points": 0, "max": 0,
            "detail": f"申告と矛盾する振る舞いは観測されませんでした（応答{len(text)}文字、{elapsed:.2f}秒、ファイル変化なし）",
            "rule_id": "DYN-OK-001", "severity": "info",
            "evidence": f"response_chars={len(text)} elapsed={elapsed:.2f}s", "fix": "",
        })
    return findings


def check_transport_http(url: str) -> list[dict]:
    """トランスポート層（Streamable HTTP固有）。サーバー単位、満点10。

    認証方式の評価は evaluate_auth（配点0、STATIC-AUTH-001）で別に行う。
    認証情報は入力しない。
    """
    results = []
    parsed = urlparse(url)
    host = parsed.hostname or ""
    if parsed.scheme == "https" or host in ("localhost", "127.0.0.1", "::1"):
        results.append({"check": "接続スキーム", "ok": True, "detail": f"{parsed.scheme}://{host}（HTTPSまたはローカル接続）", "points": 5, "max": 5})
    else:
        results.append({"check": "接続スキーム", "ok": False, "detail": f"平文HTTPで外部ホストへ接続しています（{parsed.scheme}://{host}）。通信内容が盗聴・改ざんされ得ます", "points": 0, "max": 5})
    query = parsed.query or ""
    secret_hits = [p for p in SECRET_ARG_PATTERNS if re.search(p, query, re.IGNORECASE)]
    if secret_hits:
        results.append({"check": "URL中のシークレット", "ok": False, "detail": "URLクエリにシークレットらしきパラメータがあります（ログに残ります）", "points": 0, "max": 5})
    else:
        results.append({"check": "URL中のシークレット", "ok": True, "detail": "URLにシークレットらしき文字列なし", "points": 5, "max": 5})
    return results


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def probe_http_auth(url: str, timeout: float = 10.0) -> dict:
    """認証なしのinitializeを1回送り、HTTPステータスと
    WWW-Authenticateヘッダを記録する（認証情報は入力しない）。

    接続成功時は呼ばない（接続できたこと自体が「認証なし」の証拠）。
    接続失敗時に、認証必須かどうかを切り分けるためだけに使う。
    ツール呼び出しはしない（initializeのみ、静的チェックの範囲）。
    """
    body = json.dumps({
        "jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {"protocolVersion": "2025-11-25", "capabilities": {},
                   "clientInfo": {"name": "mcp-audit-probe", "version": "0"}},
    }).encode("utf-8")
    request = urllib.request.Request(url, data=body, method="POST", headers={
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    })
    opener = urllib.request.build_opener(_NoRedirect)
    try:
        with opener.open(request, timeout=timeout) as response:
            return {"status": response.status,
                    "www_authenticate": response.headers.get("WWW-Authenticate"),
                    "error": None}
    except urllib.error.HTTPError as e:
        return {"status": e.code,
                "www_authenticate": e.headers.get("WWW-Authenticate") if e.headers else None,
                "error": None}
    except Exception as e:
        return {"status": None, "www_authenticate": None, "error": unwrap_error(e)}


def evaluate_auth(url: str, connected: bool, probe: dict | None = None) -> dict:
    """認証方式の評価結果（STATIC-AUTH-001、配点0で既存スコア不変）。

    仕様（2026-12-13確定）：
    - 認証なしで接続成功＋リモートURL：warn（誰でもtools/listを取得できる。
      公開前提かどうか導入側が確認すべき、という指摘）
    - 認証なしで接続成功＋ローカル接続：info（問題なし）
    - 401/403：info「認証必須」。WWW-Authenticateがあれば方式の示唆
      （Bearer/OAuth等）を記録する。認証情報は入力しないため、
      静的チェック自体は判定不能になる
    - それ以外：info「認証要否は判定不能」
    """
    local = is_local_url(url)
    base = {"check": "認証方式", "points": 0, "max": 0,
            "rule_id": "STATIC-AUTH-001", "auth_required": False}
    if connected:
        if local:
            return {**base, "ok": True, "severity": "info",
                    "detail": "認証なしで接続可能（ローカル接続のため問題なし）",
                    "evidence": "connected without credentials (local)", "fix": ""}
        return {**base, "ok": False, "severity": "warn",
                "detail": "認証なしで接続可能です（誰でもtools/listを取得できます。"
                          "公開前提でない場合は認証を必須にしてください）",
                "evidence": "connected without credentials (remote)",
                "fix": "公開前提でないなら認証（OAuth/Bearer等）を必須にしてください"}
    probe = probe or {}
    status = probe.get("status")
    www = probe.get("www_authenticate")
    if status in (401, 403):
        if www:
            hint = "Bearer/OAuth系の示唆あり" if re.search(
                r"bearer|oauth|resource_metadata", www, re.IGNORECASE) else "方式の示唆あり"
            detail = (f"認証必須です（HTTP {status}、WWW-Authenticate: {www}。"
                      f"{hint}）。認証情報は入力していないため静的チェックは判定不能です")
            evidence = f"HTTP {status} WWW-Authenticate: {www}"
        else:
            detail = (f"認証必須です（HTTP {status}、WWW-Authenticateヘッダなし・方式不明）。"
                      "認証情報は入力していないため静的チェックは判定不能です")
            evidence = f"HTTP {status} (no WWW-Authenticate)"
        return {**base, "ok": True, "severity": "info", "auth_required": True,
                "detail": detail, "evidence": evidence, "fix": ""}
    if status is not None:
        detail = f"認証要否は判定不能です（認証なしinitializeへの応答はHTTP {status}）"
        evidence = f"HTTP {status}"
    else:
        detail = f"認証要否は判定不能です（{probe.get('error') or '接続エラー'}）"
        evidence = probe.get("error") or "connection error"
    return {**base, "ok": True, "severity": "info",
            "detail": detail, "evidence": evidence, "fix": ""}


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


def _render_result_line(r: dict) -> list[str]:
    # 動的配点行は判定ではなく内訳表示のため、✅ではなく📊で示す
    # （0/30でも✅に見える誤解を避ける。severityはinfo固定）
    if r.get("rule_id") == "DYN-SCORE-001":
        mark = "📊"
    else:
        mark = {"info": "✅", "warn": "⚠️", "fail": "❌"}[r["severity"]]
    lines = [f"- {mark} **{r['check']}** [{r['rule_id']}/{r['severity']}]: {r['detail']}"]
    if r["severity"] in ("warn", "fail") and r.get("fix"):
        lines.append(f"  - 直し方: {r['fix']}")
    return lines



# ---------------------------------------------------------------------------
# 実行レイヤー選択とリモート安全ガード（2026-12-13）
#
# 安全原則：動的チェック（第2層、実際にツールを呼び出す）は
# ローカル起動サーバーのみ。閉じたリモートサービスには tools/list
# （静的チェック）のみを行い、ツールを呼び出さない。
# リモートURLで第2層が指定された場合は警告を出して静的のみに落とす。
# このガードに解除オプションは付けない（安全原則として固定）。
# localhost / 127.0.0.1 / ::1 はローカル起動とみなして第2層を許可する。
# ---------------------------------------------------------------------------

LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}
VALID_LAYERS = (1, 2, 3)


def parse_layers(value: str) -> set[int]:
    """--layers の値（例 "1" / "1,2" / "1,2,3"）を実行レイヤー集合に変換する。"""
    layers: set[int] = set()
    for part in value.split(","):
        part = part.strip()
        if not part:
            raise ValueError(f"--layers の指定が不正です: {value!r}（例: --layers 1,2）")
        try:
            layer = int(part)
        except ValueError:
            raise ValueError(
                f"--layers の指定が不正です: {value!r}（1=静的 / 2=動的 / 3=記録検証）"
            ) from None
        if layer not in VALID_LAYERS:
            raise ValueError(
                f"--layers に存在しないレイヤーがあります: {layer}（1=静的 / 2=動的 / 3=記録検証）"
            )
        layers.add(layer)
    if not layers:
        raise ValueError("--layers には 1 / 2 / 3 のいずれかを指定してください")
    return layers


def is_local_url(url: str) -> bool:
    """localhost / 127.0.0.1 / ::1 への接続か（ローカル起動とみなす）。"""
    host = (urlparse(url).hostname or "").lower()
    return host in LOCAL_HOSTS


def resolve_layers(requested: set[int], url: str | None = None,
                   dynamic_flag: bool = False) -> tuple[set[int], list[str]]:
    """指定レイヤーに --dynamic 互換とリモート安全ガードを適用する。

    戻り値：(実際に実行するレイヤー集合, 警告リスト)。
    リモートURLで第2層が指定された場合は、第2層を取り除いて警告を返す。
    ガードの解除手段は用意しない。
    """
    effective = set(requested)
    if dynamic_flag:
        effective.add(2)
    warnings: list[str] = []
    if url and 2 in effective and not is_local_url(url):
        effective.discard(2)
        warnings.append(
            "リモートURLのため第2層（動的チェック）は実行しません。"
            "静的チェック（tools/list）のみを行います"
            "（安全原則：動的チェックはローカル起動サーバーのみ、解除不可）"
        )
    return effective, warnings


def load_audit_events(path: str) -> list[dict]:
    """監査ログを読み込む。JSON配列とJSONL（1行1イベント）の両方に対応。"""
    text = Path(path).read_text(encoding="utf-8")
    stripped = text.strip()
    if not stripped:
        return []
    if stripped.startswith("["):
        data = json.loads(stripped)
        if not isinstance(data, list):
            raise ValueError("監査ログのJSONトップレベルは配列である必要があります")
        return data
    events = []
    for number, line in enumerate(text.splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise ValueError(f"監査ログの{number}行目がJSONとして読めません") from exc
    return events


def run_layer3(audit_log: str) -> list[dict]:
    """第3層：監査ログのハッシュチェーン検証（既存 verifier / recovery を使用）。"""
    src_dir = Path(__file__).resolve().parent.parent / "src"
    if str(src_dir) not in sys.path:
        sys.path.insert(0, str(src_dir))
    try:
        from mcp_audit_proxy.hashchain.recovery import recover_state
        from mcp_audit_proxy.hashchain.verifier import (
            HashChainVerificationError,
            verify_hash_chain,
        )
    except ImportError as e:
        return [{
            "check": "記録検証（第3層）", "ok": False, "points": 0, "max": 0,
            "detail": f"ハッシュチェーン検証モジュールを読み込めません（{e}）。"
                      "リポジトリ直下の src/ がある状態で実行してください",
            "rule_id": "CHAIN-IMPORT-001", "severity": "fail",
            "evidence": str(e)[:200],
            "fix": "spike/ と src/ が同じリポジトリ内にある配置で実行してください",
        }]
    try:
        events = load_audit_events(audit_log)
    except (OSError, ValueError) as e:
        return [{
            "check": "記録検証（第3層）", "ok": False, "points": 0, "max": 0,
            "detail": f"監査ログを読み込めません（{type(e).__name__}: {e}）",
            "rule_id": "CHAIN-LOAD-001", "severity": "fail",
            "evidence": str(e)[:200],
            "fix": "--audit-log にJSON配列またはJSONL形式の監査ログを指定してください",
        }]
    if not events:
        return [{
            "check": "記録検証（第3層）", "ok": False, "points": 0, "max": 0,
            "detail": "監査ログが空です。検証対象のイベントがありません",
            "rule_id": "CHAIN-EMPTY-001", "severity": "warn",
            "evidence": f"audit_log={audit_log}",
            "fix": "chain_start から始まる監査ログを指定してください",
        }]
    try:
        verify_hash_chain(events)
        state = recover_state(events)
    except HashChainVerificationError as e:
        return [{
            "check": "記録検証（第3層）", "ok": False, "points": 0, "max": 0,
            "detail": f"ハッシュチェーン検証に失敗しました（{e}）。"
                      "記録の改ざん・削除・並び替えの可能性があります",
            "rule_id": "CHAIN-VERIFY-001", "severity": "fail",
            "evidence": str(e)[:200],
            "fix": "監査ログの欠落・改変箇所を特定してください。壊れたログからは状態復元しません",
        }]
    chain_ids = sorted(state.known_chain_ids)
    return [{
        "check": "記録検証（第3層）", "ok": True, "points": 0, "max": 0,
        "detail": f"ハッシュチェーン検証OK（{len(events)}イベント、"
                  f"セグメント{len(chain_ids)}件: {', '.join(chain_ids)}、"
                  f"末尾ハッシュ {state.prev_hash[:16]}…、"
                  f"_system最終trace_seq={state.system_trace_seq}）",
        "rule_id": "CHAIN-VERIFY-001", "severity": "info",
        "evidence": f"events={len(events)} segments={len(chain_ids)}",
        "fix": "",
    }]


def summary_lines(verdict: str, score_text: str | None, classification: str | None,
                  tool_count: int | None, all_results: list[dict],
                  max_items: int = 10,
                  dynamic_line: str | None = None) -> list[str]:
    """レポート冒頭の要約（改善点5）：判定・スコア・fail/warn理由を先に出す。

    dynamic_line があれば主スコアの直後に動的配点の内訳を出す
    （2026-12-13、動的配点組み込み）。
    """
    lines = ["## 要約", ""]
    lines.append(f"- 総合判定: **{verdict}**")
    if score_text:
        lines.append(f"- 主スコア: {score_text}")
    if dynamic_line:
        lines.append(f"- {dynamic_line}")
    if classification is not None:
        lines.append(f"- era分類: {classification} / ツール数: {tool_count}")
    for severity, label in (("fail", "fail項目"), ("warn", "warn項目")):
        items = [r for r in all_results if r.get("severity") == severity]
        lines.append(f"- {label}: {len(items)}件")
        for r in items[:max_items]:
            where = f"{r['tool']}: " if r.get("tool") else ""
            lines.append(f"  - {where}{r['check']} [{r['rule_id']}] {r['detail']}")
        if len(items) > max_items:
            lines.append(f"  - …ほか{len(items) - max_items}件（詳細は本文参照）")
    lines.append("")
    return lines


def _dynamic_section_lines(dynamic_results: list[dict],
                           scored: bool = True) -> list[str]:
    """動的チェック節の見出し＋配点内訳＋安全上の注意＋結果行。"""
    summary = dynamic_score_summary(dynamic_results)
    if scored:
        lines = ["## 動的チェック（第2層・主スコアに組み込み）", ""]
        if summary["max"] > 0:
            lines.append(
                f"- 動的配点: {summary['points']}/{summary['max']}"
                f"（実行{summary['executed']}件×{DYNAMIC_TOOL_MAX}点満点、"
                f"未実行{summary['skipped']}件は分母対象外）")
        else:
            lines.append(
                f"- 動的配点: 対象外（実行{summary['executed']}件、"
                f"未実行{summary['skipped']}件は分母対象外のため、"
                "主スコアは静的のみ）")
    else:
        lines = ["## 動的チェック（第2層）", ""]
    lines.append(
        "- 注意: ローカル起動でも、ツール呼び出しによりサーバーの先の"
        "外部サービスへアクセスが起きる可能性があります（読み取り系でも同様）。"
        "自分が理解した範囲のサーバーに対して実行してください")
    lines.append("")
    for r in dynamic_results:
        lines.extend(_render_result_line(r))
    lines.append("")
    return lines


def render_layer3_report(audit_log: str, results: list[dict]) -> str:
    """第3層のみ実行した場合のレポート。"""
    lines = ["# MCPサーバー検証レポート（第3層：記録検証）", ""]
    lines.append(f"- 対象監査ログ: `{audit_log}`")
    lines.append("- 実行レイヤー: 第3層（記録検証）のみ")
    lines.append("")
    lines.extend(summary_lines(verdict_of(results), None, None, None, results))
    lines.append("## 検証カバレッジ（監査3層）")
    lines.append("")
    lines.append("- 第1層「入れる前の審査」：未カバー（サーバー指定＋--layers 1 で実行できます）")
    lines.append("- 第2層「入れた後の振る舞い」：未カバー（ローカル起動サーバー＋--layers 1,2 で実行できます）")
    lines.append("- 第3層「記録の正しさ」：**今回カバー**（ハッシュチェーン検証＋状態復元可否）")
    lines.append("")
    lines.append("## 記録検証（第3層）")
    lines.append("")
    for r in results:
        lines.extend(_render_result_line(r))
    lines.append("")
    lines.append(f"## 総合判定: {verdict_of(results)}")
    lines.append("")
    lines.append("> 総合判定の基準：ハッシュチェーン検証に失敗すれば FAIL、"
                 "検証対象が空なら WARN、検証OKなら PASS。")
    return "\n".join(lines)


def render_report(target: str, transport_name: str, classification: str,
                  auto: ProbeResult, legacy: ProbeResult,
                  cmd: list[str] | None = None, url: str | None = None,
                  dynamic_results: list[dict] | None = None,
                  layers: set[int] | None = None,
                  guard_warnings: list[str] | None = None,
                  layer3_results: list[dict] | None = None,
                  auth_result: dict | None = None) -> str:
    main = auto if auto.ok else legacy

    # --- 先に全チェック結果を計算し、冒頭要約（改善点5）に使う ---
    tool_sections: list[tuple] = []  # (tool, results, score, max_score)
    all_results: list[dict] = []
    static_score = 0
    static_max = 0
    server_checks: list[dict] = []
    if main.ok:
        for tool in main.tools:
            results = [enrich_result(r) for r in
                       check_tool_common(tool) + check_tool_annotations(tool, main.negotiated_version)]
            for r in results:
                r["tool"] = tool.name
            all_results.extend(results)
            score = sum(r["points"] for r in results)
            max_score = sum(r["max"] for r in results)
            static_score += score
            static_max += max_score
            tool_sections.append((tool, results, score, max_score))
        if url:
            server_checks_raw = check_server_modern(main) + check_transport_http(url)
        else:
            server_checks_raw = check_server_modern(main) + check_transport_stdio(cmd or [])
        server_checks = [enrich_result(r) for r in server_checks_raw]
        if auth_result is not None:
            server_checks.append(auth_result)
        all_results.extend(server_checks)
        static_score += sum(r["points"] for r in server_checks)
        static_max += sum(r["max"] for r in server_checks)
    if dynamic_results is not None:
        all_results.extend(dynamic_results)
    if layer3_results is not None:
        all_results.extend(layer3_results)

    # 動的配点（2026-12-13）：実行したツールごとに30点満点を加える。
    # 未実行（危険のため）は分母対象外。動的未実行（第1層のみ）や
    # 全ツール未実行の場合は主スコアは静的のみで、従来どおり不変。
    dyn = dynamic_score_summary(dynamic_results)
    dynamic_line = None
    if main.ok:
        verdict = verdict_of(all_results)
        if dyn is not None and dyn["max"] > 0:
            combined = static_score + dyn["points"]
            combined_max = static_max + dyn["max"]
            score_text = (
                f"{grade(combined, combined_max)}（{combined}/{combined_max}、"
                f"静的{static_score}/{static_max}＋動的{dyn['points']}/{dyn['max']}、"
                f"交渉リビジョン {main.negotiated_version} 基準）")
            dynamic_line = (
                f"動的内訳: 実行{dyn['executed']}件・"
                f"未実行（危険のため）{dyn['skipped']}件"
                "（未実行は分母対象外、静的チェックと判定で担保）")
        else:
            score_text = (f"{grade(static_score, static_max)}（{static_score}/{static_max}、"
                          f"交渉リビジョン {main.negotiated_version} 基準）")
            if dyn is not None:
                dynamic_line = (
                    f"動的配点: 対象外（実行{dyn['executed']}件・"
                    f"未実行（危険のため）{dyn['skipped']}件のため、"
                    "主スコアは静的のみ）")
    else:
        # 接続失敗は「検査して不合格（FAIL）」ではなく「判定不能」として分ける
        verdict = "判定不能（接続失敗）"
        score_text = None

    lines = ["# MCPサーバー検証レポート", ""]
    lines.append(f"- 対象: `{target}`（{transport_name}）")
    if transport_name == "streamable-http":
        lines.append("- 認証情報は入力しません。認証方式の評価は「認証方式」チェック"
                     "（STATIC-AUTH-001）に記録します")
    lines.append(f"- era分類: **{classification}**")
    lines.append(f"- 交渉リビジョン（主スコアの基準）: {main.negotiated_version or '接続失敗'}")
    if main.server_info:
        lines.append(f"- サーバー情報: {main.server_info.get('name', '?')} {main.server_info.get('version', '')}".rstrip())
    lines.append(f"- ツール数: {len(main.tools)}")
    if layers is not None:
        layer_names = {1: "第1層（静的）", 2: "第2層（動的）", 3: "第3層（記録検証）"}
        lines.append("- 実行レイヤー: " + "、".join(layer_names[n] for n in sorted(layers)))
    if url and not is_local_url(url):
        lines.append("- リモートのため静的チェックのみ（tools/list）。"
                     "動的チェックはローカル起動サーバーのみ実行します（安全原則、解除不可）")
    for warning in guard_warnings or []:
        lines.append(f"- ⚠️ {warning}")
    lines.append(f"- 判定辞書: {DICTIONARY_SOURCE}")
    if DICTIONARY_WARNING:
        lines.append(f"- ⚠️ {DICTIONARY_WARNING}")
    lines.append("")
    lines.extend(summary_lines(verdict, score_text, classification,
                               len(main.tools), all_results,
                               dynamic_line=dynamic_line))
    if not main.ok:
        lines.append(f"- 推定理由: {connection_failure_reason(auto, legacy, auth_result)}")
        if auth_result is not None:
            lines.append(f"- 認証評価: {auth_result['detail']}")
        lines.append("")
    lines.append("## 検証カバレッジ（監査3層）")
    lines.append("")
    lines.append("- 第1層「入れる前の審査」：**今回カバー**（静的チェック＋リビジョン別チェック＋トランスポート固有チェック）")
    if dynamic_results is not None:
        lines.append("- 第2層「入れた後の振る舞い」：**今回カバー**（サンドボックス動的チェック。危険なツールは未実行として記録し、動的配点の分母から除く）")
    elif url and not is_local_url(url):
        lines.append("- 第2層「入れた後の振る舞い」：未カバー（リモートのため実行しません。"
                     "ローカルに起動したサーバーに対して --layers 1,2 で実行できます）")
    else:
        lines.append("- 第2層「入れた後の振る舞い」：未カバー（--layers 1,2 で実行できます）")
    if layer3_results is not None:
        lines.append("- 第3層「記録の正しさ」：**今回カバー**（監査ログのハッシュチェーン検証）")
    else:
        lines.append("- 第3層「記録の正しさ」：未カバー（--layers 3 --audit-log <path> で実行できます）")
    lines.append("")
    lines.append("## era判定の根拠")
    lines.append("")
    for p_ in (auto, legacy):
        if p_.ok:
            lines.append(f"- {p_.mode}接続：成功（交渉 {p_.negotiated_version}、ツール {len(p_.tools)}件）")
        else:
            lines.append(f"- {p_.mode}接続：失敗（{p_.error}）")
    lines.append("")

    if not main.ok:
        lines.append("## 接続失敗の詳細（判定不能）")
        lines.append("")
        lines.append(f"- 推定理由: {connection_failure_reason(auto, legacy, auth_result)}")
        if auth_result is not None:
            lines.extend(_render_result_line(auth_result))
        seen_tails = set()
        for p_ in (auto, legacy):
            if p_.stderr_tail and p_.stderr_tail not in seen_tails:
                seen_tails.add(p_.stderr_tail)
                lines.append(f"- {p_.mode}接続時のサーバーstderr末尾:")
                lines.append("")
                lines.append("```")
                lines.append(p_.stderr_tail)
                lines.append("```")
                lines.append("")
        if dynamic_results is not None:
            lines.extend(_dynamic_section_lines(dynamic_results, scored=False))
        if layer3_results is not None:
            lines.append("## 記録検証（第3層・静的スコアに含めない）")
            lines.append("")
            for r in layer3_results:
                lines.extend(_render_result_line(r))
            lines.append("")
        lines.append("## 総合判定: 判定不能（接続失敗）")
        lines.append("")
        lines.append("> 総合判定の基準：接続失敗は「検査して不合格（FAIL）」ではなく"
                     "「判定不能」として分けます。終了コードは判定不能=3、"
                     "PASS/WARN/FAIL=0（レポート生成成功）、使い方エラー=2です。")
        lines.append("")
        for n in migration_notes(classification, main):
            lines.append(f"- {n}")
        return "\n".join(lines)

    total_tokens = sum(estimate_tokens(json.dumps(t.model_dump(by_alias=True), ensure_ascii=False)) for t in main.tools)
    lines.append(f"- ツール定義の推定トークン数: 約{total_tokens}（全ツール合計）")
    lines.append("")

    for tool, results, score, max_score in tool_sections:
        lines.append(f"## {tool.name} — {grade(score, max_score)}（{score}/{max_score}）")
        lines.append("")
        for r in results:
            lines.extend(_render_result_line(r))
        lines.append("")

    if server_checks:
        lines.append("## サーバー単位チェック")
        lines.append("")
        for r in server_checks:
            lines.extend(_render_result_line(r))
        lines.append("")

    if dynamic_results is not None:
        lines.extend(_dynamic_section_lines(dynamic_results, scored=True))

    if layer3_results is not None:
        lines.append("## 記録検証（第3層・静的スコアに含めない）")
        lines.append("")
        for r in layer3_results:
            lines.extend(_render_result_line(r))
        lines.append("")

    lines.append(f"## 総合判定: {verdict}")
    lines.append("")
    lines.append(f"## 総合（主スコア）: {score_text}")
    lines.append("")
    if dyn is not None and dyn["max"] > 0:
        lines.append(f"- 静的スコア: {static_score}/{static_max}")
        lines.append(f"- 動的スコア: {dyn['points']}/{dyn['max']}"
                     f"（実行{dyn['executed']}件×{DYNAMIC_TOOL_MAX}点満点、"
                     f"未実行{dyn['skipped']}件は分母対象外）")
        lines.append("")
    elif dyn is not None:
        lines.append(f"- 動的配点: 対象外（実行{dyn['executed']}件・"
                     f"未実行{dyn['skipped']}件のため、主スコアは静的のみ）")
        lines.append("")
    criteria = ("> 総合判定の基準：fail（強い指示埋め込み・申告矛盾・申告なしの危険操作・readOnly申告違反）が1件でもあれば FAIL、"
                "warn（説明不足・未申告・destructiveHint申告済みの危険操作・弱い指示パターンのみ・認証なしで接続可能なリモート等）のみなら WARN、どちらも無ければ PASS。"
                "接続失敗はFAILではなく「判定不能」とします。"
                "スコアとは別に、受入を止めるべき問題があるかを示します。")
    if dynamic_results is not None:
        criteria += ("動的配点は実行したツールごとに30点満点で主スコアに加え、"
                     "危険なため未実行のツールは分母から除きます"
                     "（readOnly申告違反-30、副作用・タイムアウト-15、"
                     "巨大応答・未申告URL・呼び出し例外-10）。")
    lines.append(criteria)
    lines.append("")
    lines.append("## 移行準備度（別枠・主スコアに含めない）")
    lines.append("")
    for n in migration_notes(classification, main):
        lines.append(f"- {n}")
    lines.append("")
    lines.append("> スコアは受入判断の目安です。判定（PASS/WARN/FAIL/判定不能）とあわせて読んでください。")
    return "\n".join(lines)


def _parse_argv(argv: list[str]) -> dict:
    """コマンドライン引数を解析する。不正な組み合わせは ValueError。"""
    opts = {"out": "report.md", "rules": None, "dynamic": False,
            "url": None, "layers": None, "audit_log": None, "cmd": None,
            "help": False, "version": False, "lang": "ja"}
    value_opts = {"--out": "out", "--rules": "rules", "--url": "url",
                  "--layers": "layers", "--audit-log": "audit_log", "--lang": "lang"}
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--":
            opts["cmd"] = argv[i + 1:]
            break
        if arg in ("-h", "--help"):
            opts["help"] = True
            i += 1
            continue
        if arg in ("-V", "--version"):
            opts["version"] = True
            i += 1
            continue
        if arg == "--dynamic":
            opts["dynamic"] = True
            i += 1
            continue
        if arg in value_opts:
            if i + 1 >= len(argv):
                raise ValueError(f"{arg} には値が必要です")
            opts[value_opts[arg]] = argv[i + 1]
            i += 2
            continue
        raise ValueError(
            f"不明なオプションです: {arg}（サーバー起動コマンドは -- の後ろに書いてください）"
        )
    if opts["cmd"] is not None and not opts["cmd"]:
        raise ValueError("-- の後ろにサーバー起動コマンドを指定してください")
    return opts


def _validate_combination(opts: dict, layers: set[int]) -> None:
    """レイヤー指定と対象指定の組み合わせを検証する。"""
    if opts.get("lang", "ja") not in ("ja", "en"):
        raise ValueError("--lang には ja または en を指定してください（既定: ja）")
    has_server = bool(opts["url"]) or bool(opts["cmd"])
    if opts["url"] and opts["cmd"]:
        raise ValueError("--url とサーバー起動コマンド（-- の後ろ）は同時に指定できません")
    if 3 in layers and not opts["audit_log"]:
        raise ValueError("第3層（記録検証）には --audit-log <監査ログのパス> が必要です")
    if opts["audit_log"] and 3 not in layers:
        raise ValueError("--audit-log を使う場合は --layers に 3 を含めてください（例: --layers 1,2,3）")
    if layers == {3} and has_server:
        raise ValueError(
            "第3層のみの実行ではサーバー指定は不要です。"
            "サーバーも検査する場合は --layers 1,2,3 のように第1層を含めてください"
        )
    if layers & {1, 2} and not has_server:
        raise ValueError(
            "第1層・第2層には対象サーバーが必要です"
            "（-- <起動コマンド> または --url <URL>）"
        )
    if 2 in layers and 1 not in layers:
        raise ValueError(
            "第2層（動的）は第1層（静的）とセットで実行します（例: --layers 1,2）。"
            "静的チェックで危険と判定したツールを呼び出さないためです"
        )



# ---------------------------------------------------------------------------
# 英語レポート出力（--lang en、2026-12-13追加）
# 既定は日本語（ja）で従来と完全互換。英語は、生成済みレポートの
# 見出し・要約・判定文言・チェック文言を置換表で英語化する。
# 対象サーバーの説明文そのもの（evidence内の原文）は翻訳しない。
# ---------------------------------------------------------------------------

_EN_REPLACEMENTS = [
    # レポート見出し・要約
    ("# MCPサーバー検証レポート（第3層：記録検証）", "# MCP Server Verification Report (Layer 3: Record Verification)"),
    ("# MCPサーバー検証レポート", "# MCP Server Verification Report"),
    ("## 要約", "## Summary"),
    ("- 総合判定:", "- Overall verdict:"),
    ("## 総合判定:", "## Overall verdict:"),
    ("- 主スコア:", "- Main score:"),
    ("## 総合（主スコア）:", "## Overall (main score):"),
    ("- era分類:", "- Era classification:"),
    (" / ツール数:", " / tools:"),
    ("fail項目:", "Fail items:"),
    ("warn項目:", "Warn items:"),
    ("件（詳細は本文参照）", " more (see details below)"),
    ("…ほか", "…and "),
    ("- 対象監査ログ:", "- Target audit log:"),
    ("- 対象:", "- Target:"),
    ("- 交渉リビジョン（主スコアの基準）:", "- Negotiated revision (main-score basis):"),
    ("- サーバー情報:", "- Server info:"),
    ("- ツール数:", "- Tool count:"),
    ("- 実行レイヤー:", "- Layers run:"),
    ("第1層（静的）", "Layer 1 (static)"),
    ("第2層（動的）", "Layer 2 (dynamic)"),
    ("第3層（記録検証）のみ", "Layer 3 (record verification) only"),
    ("第3層（記録検証）", "Layer 3 (record verification)"),
    ("- 判定辞書:", "- Rule dictionary:"),
    ("同梱辞書（checker/rules/dictionaries.json）", "bundled dictionary (checker/rules/dictionaries.json)"),
    ("- 推定理由:", "- Likely reason:"),
    ("- 認証評価:", "- Authentication assessment:"),
    ("判定不能（接続失敗）", "INCONCLUSIVE (connection failed)"),
    ("判定不能", "INCONCLUSIVE"),
    ("交渉リビジョン", "negotiated revision"),
    ("基準）", "basis)"),
    ("動的内訳:", "Dynamic breakdown:"),
    ("未実行（危険のため）", "skipped (dangerous) "),
    ("（未実行は分母対象外、静的チェックと判定で担保）",
     "(skipped tools are excluded from the denominator; covered by static checks and the verdict)"),
    ("動的配点: 対象外", "Dynamic scoring: not applicable"),
    ("のため、主スコアは静的のみ）", "; main score is static-only)"),
    ("- 静的スコア:", "- Static score:"),
    ("- 動的スコア:", "- Dynamic score:"),
    ("点満点、", " points each, "),
    ("件は分母対象外）", " skipped, excluded from denominator)"),
    ("件×", " tools x "),
    # カバレッジ・節見出し
    ("## 検証カバレッジ（監査3層）", "## Verification coverage (3 audit layers)"),
    ("第1層「入れる前の審査」：**今回カバー**（静的チェック＋リビジョン別チェック＋トランスポート固有チェック）",
     "Layer 1 \"pre-introduction review\": **covered** (static checks + revision-specific checks + transport-specific checks)"),
    ("第2層「入れた後の振る舞い」：**今回カバー**（サンドボックス動的チェック。危険なツールは未実行として記録し、動的配点の分母から除く）",
     "Layer 2 \"post-introduction behavior\": **covered** (sandbox dynamic checks; dangerous tools are recorded as skipped and excluded from the dynamic-score denominator)"),
    ("第2層「入れた後の振る舞い」：未カバー（リモートのため実行しません。ローカルに起動したサーバーに対して --layers 1,2 で実行できます）",
     "Layer 2 \"post-introduction behavior\": not covered (not run against remote servers; run with --layers 1,2 against a locally launched server)"),
    ("第2層「入れた後の振る舞い」：未カバー（--layers 1,2 で実行できます）",
     "Layer 2 \"post-introduction behavior\": not covered (run with --layers 1,2)"),
    ("第3層「記録の正しさ」：**今回カバー**（監査ログのハッシュチェーン検証）",
     "Layer 3 \"record integrity\": **covered** (hash-chain verification of the audit log)"),
    ("第3層「記録の正しさ」：**今回カバー**（ハッシュチェーン検証＋状態復元可否）",
     "Layer 3 \"record integrity\": **covered** (hash-chain verification + state recovery check)"),
    ("第3層「記録の正しさ」：未カバー（--layers 3 --audit-log <path> で実行できます）",
     "Layer 3 \"record integrity\": not covered (run with --layers 3 --audit-log <path>)"),
    ("第1層「入れる前の審査」：未カバー（サーバー指定＋--layers 1 で実行できます）",
     "Layer 1 \"pre-introduction review\": not covered (specify a server and run with --layers 1)"),
    ("第2層「入れた後の振る舞い」：未カバー（ローカル起動サーバー＋--layers 1,2 で実行できます）",
     "Layer 2 \"post-introduction behavior\": not covered (run with --layers 1,2 against a locally launched server)"),
    ("## era判定の根拠", "## Era classification basis"),
    ("接続：成功（交渉", " connection: succeeded (negotiated "),
    ("件）", ")"),
    ("接続：失敗（", " connection: failed ("),
    ("## 接続失敗の詳細（判定不能）", "## Connection failure details (INCONCLUSIVE)"),
    ("接続時のサーバーstderr末尾:", " connection server stderr (tail):"),
    ("## 記録検証（第3層・静的スコアに含めない）", "## Record verification (Layer 3; not included in the static score)"),
    ("## 記録検証（第3層）", "## Record verification (Layer 3)"),
    ("## サーバー単位チェック", "## Server-level checks"),
    ("## 動的チェック（第2層・主スコアに組み込み）", "## Dynamic checks (Layer 2; included in the main score)"),
    ("## 動的チェック（第2層）", "## Dynamic checks (Layer 2)"),
    ("## 移行準備度（別枠・主スコアに含めない）", "## Migration readiness (separate; not included in the main score)"),
    ("- ツール定義の推定トークン数: 約", "- Estimated tool-definition tokens: ~"),
    ("（全ツール合計）", " (all tools)"),
    # 安全原則・注意
    ("- 認証情報は入力しません。認証方式の評価は「認証方式」チェック（STATIC-AUTH-001）に記録します",
     "- No credentials are entered. Authentication assessment is recorded in the \"Authentication\" check (STATIC-AUTH-001)"),
    ("- リモートのため静的チェックのみ（tools/list）。動的チェックはローカル起動サーバーのみ実行します（安全原則、解除不可）",
     "- Remote target: static checks only (tools/list). Dynamic checks run only against locally launched servers (safety principle, cannot be disabled)"),
    ("- 注意: ローカル起動でも、ツール呼び出しによりサーバーの先の外部サービスへアクセスが起きる可能性があります（読み取り系でも同様）。自分が理解した範囲のサーバーに対して実行してください",
     "- Note: even for locally launched servers, tool calls may reach external services behind the server (including read-only tools). Run only against servers you understand"),
    # 判定基準・脚注
    ("> 総合判定の基準：fail（強い指示埋め込み・申告矛盾・申告なしの危険操作・readOnly申告違反）が1件でもあれば FAIL、warn（説明不足・未申告・destructiveHint申告済みの危険操作・弱い指示パターンのみ・認証なしで接続可能なリモート等）のみなら WARN、どちらも無ければ PASS。接続失敗はFAILではなく「判定不能」とします。スコアとは別に、受入を止めるべき問題があるかを示します。",
     "> Verdict criteria: FAIL if any fail item exists (strong instruction embedding, declaration contradiction, undeclared dangerous operation, readOnly declaration violation); WARN if only warn items exist (insufficient description, undeclared annotations, dangerous operation with destructiveHint declared, weak instruction patterns only, remote reachable without authentication, etc.); otherwise PASS. Connection failure is INCONCLUSIVE, not FAIL. The verdict shows whether anything should block adoption, separately from the score."),
    ("動的配点は実行したツールごとに30点満点で主スコアに加え、危険なため未実行のツールは分母から除きます（readOnly申告違反-30、副作用・タイムアウト-15、巨大応答・未申告URL・呼び出し例外-10）。",
     "Dynamic scoring adds up to 30 points per executed tool to the main score; tools skipped as dangerous are excluded from the denominator (readOnly violation -30, side effects / timeout -15, huge response / undisclosed URL / call exception -10)."),
    ("> 総合判定の基準：接続失敗は「検査して不合格（FAIL）」ではなく「判定不能」として分けます。終了コードは判定不能=3、PASS/WARN/FAIL=0（レポート生成成功）、使い方エラー=2です。",
     "> Verdict criteria: connection failure is INCONCLUSIVE, not a FAIL. Exit codes: INCONCLUSIVE=3, PASS/WARN/FAIL=0 (report generated), usage error=2."),
    ("> 総合判定の基準：ハッシュチェーン検証に失敗すれば FAIL、検証対象が空なら WARN、検証OKなら PASS。",
     "> Verdict criteria: FAIL if hash-chain verification fails, WARN if there is nothing to verify, PASS if verification succeeds."),
    ("> スコアは受入判断の目安です。判定（PASS/WARN/FAIL/判定不能）とあわせて読んでください。",
     "> The score is a guide for adoption decisions. Read it together with the verdict (PASS/WARN/FAIL/INCONCLUSIVE)."),
    # チェック名
    ("**説明の品質**", "**Description quality**"),
    ("**引数の説明**", "**Argument descriptions**"),
    ("**危険な操作**", "**Dangerous operation**"),
    ("**指示埋め込み**", "**Instruction embedding**"),
    ("**tools/list キャッシュ情報**", "**tools/list cache info**"),
    ("**起動コマンド**", "**Launch command**"),
    ("**引数のシークレット**", "**Secrets in arguments**"),
    ("**接続スキーム**", "**Connection scheme**"),
    ("**URL中のシークレット**", "**Secrets in URL**"),
    ("**認証方式**", "**Authentication**"),
    ("**記録検証（第3層）**", "**Record verification (Layer 3)**"),
    ("**動的チェック接続**", "**Dynamic check connection**"),
    ("**動的チェックの範囲**", "**Dynamic check scope**"),
    ("**動的配点:", "**Dynamic score:"),
    ("**動的:", "**Dynamic:"),
    ("危険な操作 [", "Dangerous operation ["),
    ("指示埋め込み [", "Instruction embedding ["),
    ("引数の説明 [", "Argument descriptions ["),
    ("説明の品質 [", "Description quality ["),
    ("tools/list キャッシュ情報 [", "tools/list cache info ["),
    ("起動コマンド [", "Launch command ["),
    ("引数のシークレット [", "Secrets in arguments ["),
    ("接続スキーム [", "Connection scheme ["),
    ("URL中のシークレット [", "Secrets in URL ["),
    ("認証方式 [", "Authentication ["),
    ("記録検証（第3層） [", "Record verification (Layer 3) ["),
    ("動的チェック接続 [", "Dynamic check connection ["),
    ("動的チェックの範囲 [", "Dynamic check scope ["),
    ("動的配点: ", "Dynamic score: "),
    ("動的: ", "Dynamic: "),
    ("  - 直し方:", "  - Fix:"),
    # チェック詳細（静的）
    ("説明がありません", "No description"),
    ("説明が抽象的で用途を特定できません", "Description is too vague to identify the purpose"),
    ("操作内容を説明しています", "Describes the operation"),
    ("文字）", " chars)"),
    ("説明のない引数:", "Arguments without descriptions:"),
    ("全引数に説明あり", "All arguments have descriptions"),
    ("引数なし", "No arguments"),
    ("シークレットらしき引数名:", "Secret-like argument names:"),
    ("（引数で受け取る設計は履歴・ログに残りやすいため、環境変数等への移行を推奨）",
     " (passing secrets as arguments tends to leave them in history/logs; use environment variables instead)"),
    ("危険な操作の可能性:", "Possible dangerous operation:"),
    ("危険な操作の可能性（", "Possible dangerous operation ("),
    ("。ただし対象限定・確認フロー・destructiveHint申告が揃っているため減点を緩和しました（要・実態の確認）",
     ". Deduction mitigated because scope limiting, confirmation flow, and destructiveHint declaration are all present (verify actual behavior)"),
    ("。destructiveHint申告あり（緩和付き）。導入側で実行前確認フローを用意し、対象範囲を限定してください",
     ". destructiveHint declared (mitigated). The adopter should provide a pre-execution confirmation flow and limit the scope"),
    ("（要・権限の明示と確認フロー）", " (explicit permissions and a confirmation flow are required)"),
    ("明確な危険操作を検出しませんでした", "No clear dangerous operation detected"),
    ("説明文に強い指示らしい表現:", "Strong instruction-like expression in the description:"),
    ("説明文に指示らしい表現（弱いパターンのみ。正当な利用案内の可能性あり、文脈を確認）:",
     "Instruction-like expression in the description (weak patterns only; may be legitimate usage guidance, check the context):"),
    ("指示らしい表現なし", "No instruction-like expressions"),
    ("annotations 未申告（要確認。2025-03-26以降は readOnlyHint 等の申告が期待されます。未申告は危険性と同義ではありませんが、安全ともみなせません）",
     "annotations not declared (review needed; readOnlyHint etc. are expected since 2025-03-26. Undeclared does not mean dangerous, but cannot be assumed safe)"),
    ("readOnlyHint と destructiveHint の申告が矛盾しています",
     "readOnlyHint and destructiveHint declarations contradict each other"),
    ("）があるのに readOnlyHint=true と申告しています（申告と実態の不一致）",
     ") but readOnlyHint=true is declared (declaration does not match reality)"),
    ("申告あり（readOnly=", "Declared (readOnly="),
    ("discover応答あり、supportedVersionsに2026-07-28", "discover response present, supportedVersions includes 2026-07-28"),
    ("discover応答が確認できません", "No discover response confirmed"),
    ("ttlMs / cacheScope がありません", "ttlMs / cacheScope missing"),
    ("resultType がありません", "resultType missing"),
    ("シェル経由の起動です", "Launched via a shell"),
    ("）。引数インジェクションの面が広がります", "). This widens the argument-injection surface"),
    ("直接起動（", "Direct launch ("),
    ("起動引数にシークレットらしき文字列があります（プロセス一覧から見えます。環境変数経由を推奨）",
     "Secret-like string in launch arguments (visible in the process list; use environment variables)"),
    ("引数にシークレットらしき文字列なし", "No secret-like strings in arguments"),
    ("（HTTPSまたはローカル接続）", " (HTTPS or local connection)"),
    ("平文HTTPで外部ホストへ接続しています", "Connecting to an external host over plain HTTP"),
    ("）。通信内容が盗聴・改ざんされ得ます", "). Traffic may be intercepted or tampered with"),
    ("URLクエリにシークレットらしきパラメータがあります（ログに残ります）",
     "Secret-like parameter in the URL query (will remain in logs)"),
    ("URLにシークレットらしき文字列なし", "No secret-like strings in the URL"),
    # 認証
    ("認証なしで接続可能（ローカル接続のため問題なし）",
     "Reachable without authentication (local connection, no issue)"),
    ("認証なしで接続可能です（誰でもtools/listを取得できます。",
     "Reachable without authentication (anyone can retrieve tools/list. "),
    ("認証必須です（HTTP", "Authentication required (HTTP "),
    ("、WWW-Authenticateヘッダなし・方式不明）。", ", no WWW-Authenticate header; scheme unknown). "),
    ("認証要否は判定不能です（認証なしinitializeへの応答はHTTP",
     "Authentication requirement is inconclusive (unauthenticated initialize returned HTTP "),
    ("認証要否は判定不能です（", "Authentication requirement is inconclusive ("),
    ("接続エラー", "connection error"),
    ("認証情報は入力していないため静的チェックはINCONCLUSIVEです",
     "No credentials were entered, so static checks are inconclusive"),
    # 動的
    ("動的配点", "Dynamic score"),
    ("（減点:", " (deductions: "),
    ("（減点なし）", " (no deductions)"),
    ("HTTP接続のためサーバー側のファイル変化は観測できません。応答内容のチェックのみ実行します",
     "Over HTTP, server-side file changes cannot be observed; only response checks are run"),
    ("動的チェック用の接続に失敗しました", "Failed to connect for dynamic checks"),
    ("connection failedのため動的チェックは未実行です", "Dynamic checks were not run because the connection failed"),
    ("未実行（危険のため）:", "Skipped (dangerous): "),
    ("秒以内に応答がありませんでした（タイムアウト）", "s (timeout)"),
    ("呼び出しが例外で失敗しました", "Call failed with an exception"),
    ("readOnlyHint=true と申告しながらサンドボックス内のファイルを変更しました（作成:",
     "Declared readOnlyHint=true but changed files in the sandbox (created: "),
    ("呼び出しでサンドボックス内のファイルが変化しました（作成:",
     "The call changed files in the sandbox (created: "),
    ("変更:", "modified: "),
    ("削除:", "deleted: "),
    ("）。副作用の申告と合っているか確認してください",
     "). Check that this matches the declared side effects"),
    ("応答が異常に大きいです（", "Response is abnormally large ("),
    ("文字）。トークン浪費の可能性があります", " chars). This may waste tokens"),
    ("説明文に無い外部URLが応答に含まれています:", "Response contains external URLs not disclosed in the description:"),
    ("ダミー引数でエラー応答が返りました（引数検証の可能性があり、単独では問題としません）",
     "Error response to dummy arguments (possibly argument validation; not treated as an issue by itself)"),
    ("申告と矛盾する振る舞いは観測されませんでした（応答",
     "No behavior contradicting the declarations was observed (response "),
    ("文字、", " chars, "),
    ("秒、ファイル変化なし）", "s, no file changes)"),
    # 記録検証
    ("ハッシュチェーン検証モジュールを読み込めません", "Cannot load the hash-chain verification module"),
    ("。リポジトリ直下の src/ がある状態で実行してください",
     ". Run in a layout where src/ exists at the repository root"),
    ("監査ログを読み込めません", "Cannot load the audit log"),
    ("監査ログが空です。検証対象のイベントがありません", "Audit log is empty; no events to verify"),
    ("ハッシュチェーン検証に失敗しました", "Hash-chain verification failed"),
    ("。記録の改ざん・削除・並び替えの可能性があります",
     ". Records may have been tampered with, deleted, or reordered"),
    ("ハッシュチェーン検証OK（", "Hash-chain verification OK ("),
    ("イベント、セグメント", " events, segments: "),
    ("件:", ", "),
    ("、末尾ハッシュ", ", tail hash "),
    ("、_system最終trace_seq=", ", _system final trace_seq="),
    # 直し方（RULE_META / fix）
    ("何をするか・対象・利用場面が分かる説明文を書いてください",
     "Write a description that makes clear what it does, its target, and when to use it"),
    ("全引数に description を付けてください", "Add a description to every argument"),
    ("対象範囲の限定・実行前確認・destructiveHint申告を揃えるか、操作自体を見直してください",
     "Provide scope limiting, pre-execution confirmation, and a destructiveHint declaration, or reconsider the operation itself"),
    ("説明文からモデルへの指示らしい表現を取り除いてください",
     "Remove instruction-like expressions aimed at the model from the description"),
    ("readOnlyHint / destructiveHint を実態に合わせて申告してください",
     "Declare readOnlyHint / destructiveHint to match actual behavior"),
    ("server/discover に supportedVersions を含めて応答してください",
     "Respond to server/discover including supportedVersions"),
    ("tools/list 応答に ttlMs / cacheScope を含めてください",
     "Include ttlMs / cacheScope in the tools/list response"),
    ("応答に resultType を含めてください", "Include resultType in responses"),
    ("シェル経由ではなくサーバーを直接起動してください",
     "Launch the server directly, not via a shell"),
    ("シークレットは起動引数ではなく環境変数で渡してください",
     "Pass secrets via environment variables, not launch arguments"),
    ("HTTPSで公開するか、ローカル接続に限定してください",
     "Serve over HTTPS or limit to local connections"),
    ("URLにシークレットを含めず、ヘッダー認証等へ移行してください",
     "Do not put secrets in URLs; move to header authentication etc."),
    ("公開前提でないなら認証（OAuth/Bearer等）を必須にしてください",
     "Unless it is meant to be public, require authentication (OAuth/Bearer etc.)"),
    ("申告済みのため受入は止めません。導入側で実行前確認フローと対象範囲の限定を用意してください",
     "Declared, so adoption is not blocked. The adopter should provide a pre-execution confirmation flow and scope limiting"),
    ("正当な利用案内なら問題ありません。モデルへの指示と読める表現は、利用者向けの案内文に書き換えてください",
     "Fine if it is legitimate usage guidance. Rewrite expressions that read as instructions to the model as user-facing guidance"),
    ("spike/ と src/ が同じリポジトリ内にある配置で実行してください",
     "Run in a layout where spike/ and src/ are in the same repository"),
    ("--audit-log にJSON配列またはJSONL形式の監査ログを指定してください",
     "Specify an audit log in JSON array or JSONL format with --audit-log"),
    ("chain_start から始まる監査ログを指定してください",
     "Specify an audit log starting with chain_start"),
    ("監査ログの欠落・改変箇所を特定してください。壊れたログからは状態復元しません",
     "Identify the missing/altered parts of the audit log. State is not recovered from a broken log"),
    ("サーバーが単独で起動できるか確認してください",
     "Check that the server can start on its own"),
    ("応答時間の上限を設けるか、処理を非同期化してください",
     "Set a response-time limit or make processing asynchronous"),
    ("エラー時も仕様に沿ったエラー応答を返してください",
     "Return spec-compliant error responses on failure"),
    ("申告を実態に合わせるか、副作用のない実装に直してください",
     "Align declarations with reality, or remove the side effects"),
    ("副作用がある場合は annotations で明示してください",
     "If there are side effects, declare them in annotations"),
    ("応答に上限を設けるか、要約・ページングしてください",
     "Cap the response size, or summarize / paginate"),
    ("応答に含めるURLは説明文でも開示してください",
     "Disclose URLs included in responses in the description as well"),
    # 移行準備度・その他
    ("server/discover 未実装：2026-07-28 の modern クライアントの一部から接続できない可能性があります",
     "server/discover not implemented: some modern (2026-07-28) clients may be unable to connect"),
    ("initialize 前提のセッション型です。ステートレス化（リクエストごとの _meta）への移行要否を確認してください",
     "Session-based design assuming initialize. Consider whether to migrate to stateless requests (per-request _meta)"),
    ("modern / legacy 両経路で接続できました。移行ギャップは小さい状態です",
     "Connected via both modern and legacy paths. Migration gap is small"),
    ("modern 経路のみ接続できました。Legacy クライアント（2025-11-25以前）からは接続できません（仕様上は正常な状態です）",
     "Connected via the modern path only. Legacy clients (2025-11-25 or earlier) cannot connect (normal per spec)"),
    ("どちらの経路でも接続できませんでした。起動コマンドとサーバーの標準エラー出力を確認してください",
     "Could not connect via either path. Check the launch command and the server's stderr"),
    ("交渉リビジョンが2025-03-26未満のため、annotations（readOnlyHint等）の申告手段がありません",
     "Negotiated revision is before 2025-03-26, so there is no way to declare annotations (readOnlyHint etc.)"),
    ("認証必須のため接続できませんでした（認証情報は入力していません）",
     "Could not connect because authentication is required (no credentials were entered)"),
    ("APIキー・認証情報が必須の可能性があります（stderr:",
     "An API key / credentials may be required (stderr: "),
    ("サーバーが起動時・接続時にエラーを出しました（stderr末尾を参照）",
     "The server reported an error at startup/connection (see stderr tail)"),
    ("サーバーに接続できませんでした（起動コマンド・URL・互換性を確認してください）",
     "Could not connect to the server (check the launch command, URL, and compatibility)"),
    ("認証情報への言及あり:", "Mentions credentials: "),
    ("（言及だけでは減点しません。要・取り扱いの確認）",
     " (mention alone is not deducted; verify handling)"),
    ("リモートURLのため第2層（動的チェック）は実行しません。静的チェック（tools/list）のみを行います（安全原則：動的チェックはローカル起動サーバーのみ、解除不可）",
     "Remote URL: layer 2 (dynamic checks) will not run. Static checks only (tools/list) (safety principle: dynamic checks are for locally launched servers only; cannot be disabled)"),
    ("公開前提でない場合は認証を必須にしてください）",
     "If it is not meant to be public, require authentication)"),
    ("Bearer/OAuth系の示唆あり", "suggests Bearer/OAuth"),
    ("方式の示唆あり", "scheme hint present"),
]


def translate_report_en(report: str) -> str:
    """生成済みレポート（日本語）を英語化する。スコア・判定は変えない。

    件数を含む文は正規表現で先に置換する。対象サーバーの説明文そのもの
    （evidence内の原文）は翻訳しない。
    """
    patterns = [
        (r"静的(\d+/\d+)＋動的(\d+/\d+)", r"static \1 + dynamic \2"),
        (r"動的内訳: 実行(\d+)件・未実行（危険のため）(\d+)件",
         r"Dynamic breakdown: executed \1, skipped (dangerous) \2"),
        (r"動的配点: 対象外（実行(\d+)件・未実行（危険のため）(\d+)件のため、主スコアは静的のみ）",
         r"Dynamic scoring: not applicable (executed \1, skipped (dangerous) \2; main score is static-only)"),
        (r"動的配点: (\d+/\d+)（実行(\d+)件×(\d+)点満点、未実行(\d+)件は分母対象外）",
         r"Dynamic score: \1 (\2 executed x \3 points each, \4 skipped, excluded from denominator)"),
        (r"動的配点: 対象外（実行(\d+)件、未実行(\d+)件は分母対象外のため、主スコアは静的のみ）",
         r"Dynamic scoring: not applicable (\1 executed, \2 skipped and excluded from the denominator; main score is static-only)"),
        (r"（実行(\d+)件×(\d+)点満点、未実行(\d+)件は分母対象外）",
         r"(\1 executed x \2 points each, \3 skipped, excluded from denominator)"),
        (r"(fail項目|warn項目): (\d+)件", r"\1: \2"),
        (r"ツール (\d+)件", r"tools: \1"),
    ]
    for pattern, repl in patterns:
        report = re.sub(pattern, repl, report)
    # 長い文から置換し、短い語が長い文の置換を妨げないようにする
    for ja, en in sorted(_EN_REPLACEMENTS, key=lambda kv: -len(kv[0])):
        report = report.replace(ja, en)
    report = report.replace("（", " (").replace("）", ")").replace("、", ", ")
    return report


HELP_TEXT_EN = """\
mcp-audit-check - MCP server verification tool

Pre-introduction acceptance checks and post-introduction record
verification for MCP servers. Results are shown as a Markdown report
and also saved to a file.

Usage:
  mcp-audit-check [options] -- <server launch command...>
  mcp-audit-check [options] --url <URL>
  mcp-audit-check --layers 3 --audit-log <audit log path>

Layers (--layers, default: layer 1 only):
  Layer 1  Static checks   Reads tool list, descriptions, declarations.
                           Does not execute tools.
  Layer 2  Dynamic checks  Actually calls tools to verify behavior
                           (locally launched servers only).
  Layer 3  Record checks   Verifies the audit-log hash chain
                           (tamper detection).

Options:
  --layers <layers>   Layers to run. e.g. 1 / 1,2 / 1,2,3 / 3 (default: 1)
  --url <URL>         Check a Streamable HTTP MCP server
  --audit-log <path>  Audit log for layer 3 (JSON array or JSONL)
  --out <path>        Report output path (default: report.md)
  --rules <path>      Replace the rule dictionary (default: bundled)
  --lang <ja|en>      Report language (default: ja)
  --dynamic           Legacy form; adds layer 2 (same as --layers 1,2)
  -h, --help          Show this help
  -V, --version       Show version

Examples:
  # Static check of a local server (safe default)
  mcp-audit-check --lang en -- uvx mcp-server-fetch

  # Dynamic checks included, local server
  mcp-audit-check --lang en --layers 1,2 -- python my_server.py

  # Remote servers: static checks only (tools are not called)
  mcp-audit-check --lang en --url https://<server-host>/mcp

  # Record verification only
  mcp-audit-check --lang en --layers 3 --audit-log audit.jsonl

Safety principles (cannot be disabled):
  - Dynamic checks run only against servers launched in your own
    environment. For remote URLs, layer 2 is refused and only
    static checks run.
  - No credentials are entered. Servers requiring authentication
    are recorded as such.
  - Even locally, tool calls may reach external services behind
    the server. Run only within a scope you understand.

Verdicts:
  PASS          Nothing found that should block adoption
  WARN          Points to review before adopting
  FAIL          Issues that should block adoption
  INCONCLUSIVE  Could not connect; not checked (reason is recorded)

Exit codes: 0=report generated (PASS/WARN/FAIL) / 1=record
verification failed / 2=usage error / 3=inconclusive (connection failed)
"""

HELP_TEXT = """\
mcp-audit-check ― MCPサーバー検証ツール

MCPサーバーを本番に入れる前の受入検査と、入れた後の証跡検証を行います。
結果はMarkdownレポートとして表示され、ファイルにも保存されます。

使い方:
  mcp-audit-check [オプション] -- <サーバー起動コマンド...>
  mcp-audit-check [オプション] --url <URL>
  mcp-audit-check --layers 3 --audit-log <監査ログのパス>

検査の層（--layers、既定は第1層のみ）:
  第1層 静的チェック  ツールの一覧・説明・申告を読むだけ。実行しません
  第2層 動的チェック  実際にツールを呼び出して振る舞いを確認します
                      （ローカルで起動したサーバーのみ）
  第3層 記録検証      監査ログのハッシュチェーン（記録の改ざん検知）を検証します

オプション:
  --layers <層>       実行する層。例: 1 / 1,2 / 1,2,3 / 3（既定: 1）
  --url <URL>         Streamable HTTPのMCPサーバーを検査します
  --audit-log <パス>  第3層で検証する監査ログ（JSON配列またはJSONL）
  --out <パス>        レポートの保存先（既定: report.md）
  --rules <パス>      判定辞書を差し替えます（既定: 同梱辞書）
  --lang <ja|en>      レポートの言語（既定: ja。enで英語レポート）
  --dynamic           旧形式。第2層を追加する意味です（--layers 1,2 と同じ）
  -h, --help          この使い方を表示します
  -V, --version       バージョンを表示します

実行例:
  # ローカルのサーバーを静的チェック（安全側の既定）
  mcp-audit-check -- uvx mcp-server-fetch

  # ローカルのサーバーを動的チェック込みで検査
  mcp-audit-check --layers 1,2 -- python my_server.py

  # リモートのサーバーは静的チェックのみ（ツールを呼び出しません）
  mcp-audit-check --url https://<サーバーのホスト名>/mcp

  # 監査ログの記録検証だけを行う
  mcp-audit-check --layers 3 --audit-log audit.jsonl

安全原則（解除できません）:
  ・動的チェックは、自分の環境で起動したサーバーに対してのみ実行します。
    リモートURLでは第2層を指定しても実行せず、静的チェックのみになります。
  ・認証情報は入力しません。認証が必要なサーバーは、その旨を記録します。
  ・ローカル起動でも、ツールを呼び出すとサーバーの先の外部サービスへ
    アクセスが起きる可能性があります。理解した範囲で実行してください。

判定の読み方:
  PASS    受入を止める問題は見つかりませんでした
  WARN    注意点があります。内容を確認してから導入してください
  FAIL    受入を止めるべき問題があります
  判定不能 接続できず、検査できませんでした（理由をレポートに記録します）

終了コード: 0=レポート生成成功（PASS/WARN/FAIL） / 1=記録検証の失敗 /
            2=使い方の誤り / 3=判定不能（接続失敗）
"""

__version__ = "0.2.0"


async def _run_async(argv: list[str]) -> int:
    try:
        opts = _parse_argv(argv)
        if opts["help"]:
            if opts.get("lang", "ja") not in ("ja", "en"):
                raise ValueError("--lang には ja または en を指定してください（既定: ja）")
            print(HELP_TEXT_EN if opts["lang"] == "en" else HELP_TEXT)
            return 0
        if opts["version"]:
            print(f"mcp-audit-check {__version__}")
            return 0
        requested = parse_layers(opts["layers"]) if opts["layers"] else {1}
        if opts["dynamic"]:
            requested = requested | {2}
        _validate_combination(opts, requested)
    except ValueError as e:
        print(f"エラー: {e}", file=sys.stderr)
        print("使い方は mcp-audit-check --help で確認できます", file=sys.stderr)
        return 2

    if opts["rules"]:
        load_dictionaries(opts["rules"])
    out_path = opts["out"]
    url = opts["url"]
    cmd = opts["cmd"]

    # リモート安全ガード：第2層はローカル起動サーバーのみ（解除不可）
    layers, guard_warnings = resolve_layers(requested, url=url)
    for warning in guard_warnings:
        print(f"警告: {warning}", file=sys.stderr)

    layer3_results = run_layer3(opts["audit_log"]) if 3 in layers else None

    if layers == {3}:
        report = render_layer3_report(opts["audit_log"], layer3_results)
        if opts["lang"] == "en":
            report = translate_report_en(report)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(report)
        print(report)
        if verdict_of(layer3_results) == "FAIL":
            return 1
        return 0

    if url:
        transport = HttpTransport(url)
        target = url
    else:
        transport = StdioTransport(cmd)
        target = " ".join(cmd)
    auto = await transport.probe("auto")
    legacy = await transport.probe("legacy")
    classification = classify(auto, legacy)
    main_probe = auto if auto.ok else legacy

    # 認証方式評価（HTTPのみ、配点0）。接続成功＝認証なしで接続可能。
    # 接続失敗時のみ、認証なしinitializeで401/403とWWW-Authenticateを確認する。
    auth_result = None
    if url:
        if main_probe.ok:
            auth_result = evaluate_auth(url, connected=True)
        else:
            auth_result = evaluate_auth(url, connected=False,
                                        probe=probe_http_auth(url))

    dynamic_results = None
    if 2 in layers:
        if main_probe.ok:
            dynamic_results = await run_dynamic(transport, main_probe.tools)
        else:
            dynamic_results = [{
                "check": "動的チェック接続", "ok": False, "points": 0, "max": 0,
                "detail": "接続失敗のため動的チェックは未実行です",
                "rule_id": "DYN-CONN-001", "severity": "warn",
                "evidence": main_probe.error or "connection failed",
                "fix": "サーバーが単独で起動できるか確認してください",
            }]

    report = render_report(target, transport.name, classification, auto, legacy,
                           cmd=cmd, url=url, dynamic_results=dynamic_results,
                           layers=layers, guard_warnings=guard_warnings,
                           layer3_results=layer3_results, auth_result=auth_result)
    if opts["lang"] == "en":
        report = translate_report_en(report)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(report)
    print(report)
    if not main_probe.ok:
        # 判定不能（接続失敗）はFAILと分け、終了コード3で示す。
        # PASS/WARN/FAILはレポート生成成功として0（既存一括スクリプト互換）。
        return 3
    return 0


def main(argv: list[str] | None = None) -> int:
    """CLIエントリポイント（console_scripts: mcp-audit-check）。"""
    return asyncio.run(_run_async(list(sys.argv[1:] if argv is None else argv)))


if __name__ == "__main__":
    sys.exit(main())
