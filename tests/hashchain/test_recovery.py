import json

import pytest

from mcp_audit_proxy.hashchain.recovery import (
    make_chain_start,
    recover_state,
    recover_state_from_jsonl,
)
from mcp_audit_proxy.hashchain.verifier import (
    HashChainVerificationError,
    verify_hash_chain,
)


def test_recover_from_empty_log():
    """空ログは初回起動として GENESIS 状態になる。"""

    state = recover_state([])

    assert state.prev_hash == "GENESIS"
    assert state.last_chain_id is None
    assert state.system_trace_seq == 0
    assert state.known_chain_ids == frozenset()


def test_recover_state_from_chain(valid_chain):
    state = recover_state(valid_chain)

    assert state.prev_hash == valid_chain[-1]["hash"]
    assert state.last_chain_id == "segment-001"
    assert state.system_trace_seq == 1
    assert state.known_chain_ids == frozenset({"segment-001"})


def test_recover_state_from_sample(sample_events):
    """セグメントをまたいだサンプルでも _system trace_seq が継続する。"""

    state = recover_state(sample_events)

    assert state.prev_hash == sample_events[-1]["hash"]
    assert state.last_chain_id == "segment-002"
    assert state.system_trace_seq == 2
    assert state.known_chain_ids == frozenset({"segment-001", "segment-002"})


def test_restart_with_recovered_state(valid_chain, event_factory):
    """復元状態から作った chain_start でチェーンが継続できる。"""

    state = recover_state(valid_chain)
    restart = make_chain_start(state, "segment-002", "2026-01-22T11:00:00Z")

    assert restart["prev_hash"] == valid_chain[-1]["hash"]
    assert restart["trace_seq"] == 2
    assert restart["event_seq"] == 1

    next_event = event_factory(
        trace_id="trace-2",
        seq=2,
        trace_seq=1,
        chain_id="segment-002",
        prev_hash=restart["hash"],
    )
    verify_hash_chain(valid_chain + [restart, next_event])


def test_first_chain_start_from_genesis():
    state = recover_state([])
    start = make_chain_start(state, "segment-001", "2026-01-22T10:00:00Z")

    assert start["prev_hash"] == "GENESIS"
    assert start["trace_seq"] == 1
    verify_hash_chain([start])


def test_reused_chain_id_rejected(valid_chain):
    state = recover_state(valid_chain)

    with pytest.raises(ValueError, match="chain_id already used"):
        make_chain_start(state, "segment-001", "2026-01-22T11:00:00Z")


def test_empty_chain_id_rejected(valid_chain):
    state = recover_state(valid_chain)

    with pytest.raises(ValueError, match="must not be empty"):
        make_chain_start(state, "", "2026-01-22T11:00:00Z")


def test_broken_log_not_recovered(valid_chain):
    """壊れたログからは復元しない（壊れた末尾にセグメントを継がない）。"""

    valid_chain[1]["event_type"] = "error"

    with pytest.raises(HashChainVerificationError):
        recover_state(valid_chain)


def test_recover_from_jsonl(sample_events):
    lines = [json.dumps(event) for event in sample_events] + [""]

    state = recover_state_from_jsonl(lines)

    assert state.prev_hash == sample_events[-1]["hash"]
    assert state.system_trace_seq == 2


def test_broken_jsonl_line_rejected(sample_events):
    lines = [json.dumps(event) for event in sample_events]
    lines.append('{"trace_id": "_system", "trace_s')  # 書き込み途中の切断を想定

    with pytest.raises(ValueError, match="Invalid JSON"):
        recover_state_from_jsonl(lines)
