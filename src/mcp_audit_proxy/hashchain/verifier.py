from .hasher import compute_event_hash


class HashChainVerificationError(Exception):
    pass


REQUIRED_FIELDS = {
    "trace_id",
    "trace_seq",
    "chain_id",
    "event_seq",
    "event_type",
    "event_time",
    "prev_hash",
    "hash",
}


def verify_hash_chain(events: list[dict]) -> None:
    if not events:
        return

    prev_event = None
    seen_chain_ids = set()
    trace_sequences = {}

    for index, event in enumerate(events):
        if not isinstance(event, dict):
            raise HashChainVerificationError(
                f"Invalid event type at index {index}"
            )

        missing = REQUIRED_FIELDS - event.keys()

        if missing:
            raise HashChainVerificationError(
                f"Missing required fields at index {index}: "
                f"{sorted(missing)}"
            )

        if not isinstance(event["trace_id"], str) or not event["trace_id"]:
            raise HashChainVerificationError("Invalid trace_id")

        if not isinstance(event["chain_id"], str) or not event["chain_id"]:
            raise HashChainVerificationError("Invalid chain_id")

        for field in ("event_seq", "trace_seq"):
            value = event[field]

            if type(value) is not int or value < 1:
                raise HashChainVerificationError(f"Invalid {field}")

        if event["event_type"] not in {
            "chain_start",
            "request_received",
            "server_forwarded",
            "server_response_received",
            "response_sent",
            "error",
        }:
            raise HashChainVerificationError("Invalid event_type")

        if not isinstance(event["prev_hash"], str):
            raise HashChainVerificationError("Invalid prev_hash")

        if not isinstance(event["hash"], str):
            raise HashChainVerificationError("Invalid hash")

        try:
            computed_hash = compute_event_hash(event)
        except (TypeError, ValueError) as exc:
            raise HashChainVerificationError(
                "Invalid event hash input"
            ) from exc

        if event["hash"] != computed_hash:
            raise HashChainVerificationError("Hash mismatch")

        event_type = event["event_type"]
        event_seq = event["event_seq"]
        trace_id = event["trace_id"]
        trace_seq = event["trace_seq"]
        chain_id = event["chain_id"]

        if prev_event is None:
            if event_type != "chain_start":
                raise HashChainVerificationError(
                    "First event must be chain_start"
                )

            if event_seq != 1:
                raise HashChainVerificationError(
                    "chain_start seq must be 1"
                )

            if event["prev_hash"] != "GENESIS":
                raise HashChainVerificationError("Invalid chain start")

        else:
            if event["prev_hash"] != prev_event["hash"]:
                raise HashChainVerificationError("prev_hash mismatch")

            if event_type == "chain_start":
                if event_seq != 1:
                    raise HashChainVerificationError(
                        "chain_start seq must be 1"
                    )

            else:
                if chain_id != prev_event["chain_id"]:
                    raise HashChainVerificationError(
                        "chain_id changed without chain_start"
                    )

                expected_seq = prev_event["event_seq"] + 1

                if event_seq != expected_seq:
                    raise HashChainVerificationError("event_seq broken")

        if event_type == "chain_start":
            if trace_id != "_system":
                raise HashChainVerificationError(
                    "chain_start must use _system trace_id"
                )

            if chain_id in seen_chain_ids:
                raise HashChainVerificationError("chain_id already used")

            seen_chain_ids.add(chain_id)

        previous_trace_seq = trace_sequences.get(trace_id)

        if previous_trace_seq is None:
            expected_trace_seq = 1
        else:
            expected_trace_seq = previous_trace_seq + 1

        if trace_seq != expected_trace_seq:
            raise HashChainVerificationError("trace_seq broken")

        trace_sequences[trace_id] = trace_seq

        prev_event = event
