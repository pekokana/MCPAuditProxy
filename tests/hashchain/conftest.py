import json
from pathlib import Path

import pytest

from mcp_audit_proxy.hashchain.hasher import compute_event_hash


SAMPLES_DIR = Path(__file__).resolve().parents[2] / "samples"


def make_event(
    trace_id: str,
    seq: int,
    prev_hash: str,
    event_type: str = "request_received",
    event_time: str | None = None,
    chain_id: str = "segment-001",
    trace_seq: int = 1,
) -> dict:
    """正しいハッシュを持つ監査イベントを生成する。"""

    if event_time is None:
        event_time = "2026-01-22T10:00:00Z"

    event = {
        "trace_id": trace_id,
        "trace_seq": trace_seq,
        "chain_id": chain_id,
        "event_seq": seq,
        "event_type": event_type,
        "event_time": event_time,
        "prev_hash": prev_hash,
    }

    event["hash"] = compute_event_hash(event)

    return event


@pytest.fixture
def event_factory():
    return make_event


@pytest.fixture
def valid_chain(event_factory):
    """chain_startを含む正常なチェーン。"""

    events = []
    prev_hash = "GENESIS"

    definitions = [
        ("_system", 1, 1, "chain_start"),
        ("trace-1", 2, 1, "request_received"),
        ("trace-1", 3, 2, "server_forwarded"),
    ]

    for trace_id, event_seq, trace_seq, event_type in definitions:
        event = event_factory(
            trace_id=trace_id,
            seq=event_seq,
            trace_seq=trace_seq,
            prev_hash=prev_hash,
            event_type=event_type,
        )

        events.append(event)
        prev_hash = event["hash"]

    return events


@pytest.fixture
def sample_events():
    """保存済みサンプルJSONを変更せずに読み込む。"""

    path = SAMPLES_DIR / "audit_events_with_chain_start.json"

    with path.open("r", encoding="utf-8") as f:
        return json.load(f)
