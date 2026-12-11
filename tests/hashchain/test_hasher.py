import re

from mcp_audit_proxy.hashchain.hasher import compute_event_hash


def test_compute_event_hash_deterministic():
    """同一イベントから同一ハッシュが生成される。"""

    event = {
        "trace_id": "trace-1",
        "event_seq": 1,
        "event_type": "request_received",
        "event_time": "2026-01-22T10:00:00Z",
        "prev_hash": "GENESIS",
    }

    h1 = compute_event_hash(event)
    h2 = compute_event_hash(event)

    assert h1 == h2
    assert re.fullmatch(r"[0-9a-f]{64}", h1)


def test_hash_independent_of_key_order():
    """辞書のキー順序によってハッシュが変わらない。"""

    event1 = {
        "trace_id": "trace-1",
        "event_seq": 1,
        "prev_hash": "GENESIS",
    }

    event2 = {
        "prev_hash": "GENESIS",
        "event_seq": 1,
        "trace_id": "trace-1",
    }

    assert compute_event_hash(event1) == compute_event_hash(event2)


def test_hash_changes_when_event_changes():
    """イベント内容を変更するとハッシュが変わる。"""

    event = {
        "trace_id": "trace-1",
        "event_seq": 1,
        "prev_hash": "GENESIS",
    }

    original_hash = compute_event_hash(event)

    event["event_seq"] = 2

    modified_hash = compute_event_hash(event)

    assert original_hash != modified_hash


def test_hash_field_excluded():
    """hashフィールド自身は計算対象外。"""

    event = {
        "trace_id": "trace-1",
        "event_seq": 1,
        "prev_hash": "GENESIS",
    }

    original_hash = compute_event_hash(event)

    event["hash"] = "ANY_VALUE"

    assert compute_event_hash(event) == original_hash


def test_none_field_excluded():
    """Noneのトップレベルフィールドは計算対象外。"""

    event1 = {
        "trace_id": "trace-1",
        "event_seq": 1,
    }

    event2 = {
        "trace_id": "trace-1",
        "event_seq": 1,
        "optional_field": None,
    }

    assert compute_event_hash(event1) == compute_event_hash(event2)