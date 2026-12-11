import json
from pathlib import Path

import pytest

from mcp_audit_proxy.hashchain.hasher import compute_event_hash


SAMPLES_DIR = Path(__file__).resolve().parents[2] / "samples"


def make_event(
    trace_id: str,
    seq: int,
    prev_hash: str,
    event_type: str = "test_event",
    event_time: str | None = None,
) -> dict:
    """正しいハッシュを持つイベントを生成する。"""

    if event_time is None:
        event_time = f"2026-01-22T10:00:{seq:02d}Z"

    event = {
        "trace_id": trace_id,
        "event_seq": seq,
        "event_type": event_type,
        "event_time": event_time,
        "prev_hash": prev_hash,
    }

    event["hash"] = compute_event_hash(event)

    return event


@pytest.fixture
def event_factory():
    """イベント生成関数を提供する。"""
    return make_event


@pytest.fixture
def valid_chain(event_factory):
    """3イベントからなる正常なチェーン。"""

    events = []
    prev_hash = "GENESIS"

    for seq in range(1, 4):
        event = event_factory(
            trace_id="trace-1",
            seq=seq,
            prev_hash=prev_hash,
        )

        events.append(event)
        prev_hash = event["hash"]

    return events


@pytest.fixture
def sample_events():
    """保存済みのサンプルJSONをそのまま読み込む。"""

    path = SAMPLES_DIR / "audit_events_with_chain_start.json"

    with path.open("r", encoding="utf-8") as f:
        return json.load(f)