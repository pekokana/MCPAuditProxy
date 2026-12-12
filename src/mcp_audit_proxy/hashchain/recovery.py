"""再起動後のハッシュチェーン状態復元。

方針：別途の状態ファイルは持たず、監査ログ自体から復元する。
復元に必要なのは次の3点で、いずれもログから機械的に得られる。

- 前セグメント最終ハッシュ（末尾イベントの hash）
  → 次の chain_start の prev_hash になる
- 使用済み chain_id の集合（chain_id 再利用の禁止に必要。
  末尾だけでは分からないため全イベントを走査する）
- _system の最終 trace_seq（セグメントをまたいで継続するため）

復元前に verify_hash_chain でログ全体を検証し、壊れたログからは
復元しない（壊れた末尾に新しいセグメントを継がない）。

設計メモ：docs/hash-chain-recovery.md
"""

import json
from dataclasses import dataclass, field

from .hasher import compute_event_hash
from .verifier import verify_hash_chain


@dataclass(frozen=True)
class ChainState:
    """再起動後に新しいセグメントを開始するために必要な状態。"""

    prev_hash: str = "GENESIS"
    last_chain_id: str | None = None
    system_trace_seq: int = 0
    known_chain_ids: frozenset = field(default_factory=frozenset)


def recover_state(events: list[dict]) -> ChainState:
    """監査イベント列から再開用状態を復元する。

    空のログは初回起動として GENESIS 状態を返す。
    ログが検証を通らない場合は HashChainVerificationError を送出する。
    """
    if not events:
        return ChainState()

    verify_hash_chain(events)

    system_trace_seq = 0
    known_chain_ids = set()
    for event in events:
        known_chain_ids.add(event["chain_id"])
        if event["trace_id"] == "_system":
            system_trace_seq = max(system_trace_seq, event["trace_seq"])

    last = events[-1]
    return ChainState(
        prev_hash=last["hash"],
        last_chain_id=last["chain_id"],
        system_trace_seq=system_trace_seq,
        known_chain_ids=frozenset(known_chain_ids),
    )


def recover_state_from_jsonl(lines) -> ChainState:
    """JSONL形式の監査ログ（1行1イベント）から状態を復元する。

    空行は読み飛ばす。壊れた行（書き込み途中の切断等）は
    ValueError として送出し、黙って切り捨てない。
    切断行の扱い（末尾だけ許容するか等）は運用判断のため、
    ここでは厳格に倒す。論点は docs/hash-chain-recovery.md を参照。
    """
    events = []
    for number, line in enumerate(lines, start=1):
        line = line.strip()
        if not line:
            continue
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON at log line {number}") from exc
    return recover_state(events)


def make_chain_start(state: ChainState, chain_id: str, event_time: str) -> dict:
    """復元状態から次のセグメントの chain_start イベントを作る。

    chain_id は未使用のものを呼び出し側が採番する（UUID等）。
    使用済み chain_id は verifier でも弾かれるが、書く前に止める。
    """
    if not chain_id:
        raise ValueError("chain_id must not be empty")
    if chain_id in state.known_chain_ids:
        raise ValueError(f"chain_id already used: {chain_id}")

    event = {
        "trace_id": "_system",
        "trace_seq": state.system_trace_seq + 1,
        "chain_id": chain_id,
        "event_seq": 1,
        "event_type": "chain_start",
        "event_time": event_time,
        "prev_hash": state.prev_hash,
    }
    event["hash"] = compute_event_hash(event)
    return event
