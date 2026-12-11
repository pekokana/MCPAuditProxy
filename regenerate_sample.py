import json
from pathlib import Path

from mcp_audit_proxy.hashchain.hasher import compute_event_hash
from mcp_audit_proxy.hashchain.verifier import verify_hash_chain


SAMPLE_PATH = Path("samples/audit_events_with_chain_start.json")


def build_sample_events():
    """新仕様に対応したサンプルイベントを生成する。"""

    definitions = [
        {
            "trace_id": "_system",
            "trace_seq": 1,
            "chain_id": "segment-001",
            "event_seq": 1,
            "event_type": "chain_start",
            "event_time": "2026-01-22T10:00:00Z",
        },
        {
            "trace_id": "trace-1",
            "trace_seq": 1,
            "chain_id": "segment-001",
            "event_seq": 2,
            "event_type": "request_received",
            "event_time": "2026-01-22T10:00:01Z",
        },
        {
            "trace_id": "trace-1",
            "trace_seq": 2,
            "chain_id": "segment-001",
            "event_seq": 3,
            "event_type": "server_forwarded",
            "event_time": "2026-01-22T10:00:02Z",
        },
        {
            "trace_id": "_system",
            "trace_seq": 2,
            "chain_id": "segment-002",
            "event_seq": 1,
            "event_type": "chain_start",
            "event_time": "2026-01-22T11:00:00Z",
        },
        {
            "trace_id": "trace-2",
            "trace_seq": 1,
            "chain_id": "segment-002",
            "event_seq": 2,
            "event_type": "request_received",
            "event_time": "2026-01-22T11:00:01Z",
        },
        {
            "trace_id": "trace-2",
            "trace_seq": 2,
            "chain_id": "segment-002",
            "event_seq": 3,
            "event_type": "response_sent",
            "event_time": "2026-01-22T11:00:02Z",
        },
    ]

    events = []
    prev_hash = "GENESIS"

    for definition in definitions:
        event = dict(definition)
        event["prev_hash"] = prev_hash
        event["hash"] = compute_event_hash(event)
        events.append(event)
        prev_hash = event["hash"]

    return events


def main():
    events = build_sample_events()
    verify_hash_chain(events)

    with SAMPLE_PATH.open("w", encoding="utf-8") as f:
        json.dump(events, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print("Sample hash chain regenerated successfully.")


if __name__ == "__main__":
    main()
