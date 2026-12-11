import json
from pathlib import Path

from mcp_audit_proxy.hashchain.hasher import compute_event_hash
from mcp_audit_proxy.hashchain.verifier import verify_hash_chain


SAMPLE_PATH = Path("samples/audit_events_with_chain_start.json")


def main():
    with SAMPLE_PATH.open("r", encoding="utf-8") as f:
        events = json.load(f)

    prev_hash = "GENESIS"

    for event in events:
        event["prev_hash"] = prev_hash
        event["hash"] = compute_event_hash(event)
        prev_hash = event["hash"]

    # 保存前に検証
    verify_hash_chain(events)

    with SAMPLE_PATH.open("w", encoding="utf-8") as f:
        json.dump(
            events,
            f,
            ensure_ascii=False,
            indent=2,
        )
        f.write("\n")

    print("Sample hash chain regenerated successfully.")


if __name__ == "__main__":
    main()