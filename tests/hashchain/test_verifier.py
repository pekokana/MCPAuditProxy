import pytest

from mcp_audit_proxy.hashchain.hasher import compute_event_hash
from mcp_audit_proxy.hashchain.verifier import (
    verify_hash_chain,
    HashChainVerificationError,
)


def rehash_chain(events):
    """テスト用イベント列のハッシュリンクを再生成する。"""

    prev_hash = "GENESIS"

    for event in events:
        event["prev_hash"] = prev_hash
        event["hash"] = compute_event_hash(event)
        prev_hash = event["hash"]


def test_verify_valid_chain(valid_chain):
    verify_hash_chain(valid_chain)


def test_detect_tampering(valid_chain):
    valid_chain[1]["event_type"] = "error"

    with pytest.raises(
        HashChainVerificationError,
        match="Hash mismatch",
    ):
        verify_hash_chain(valid_chain)


def test_detect_broken_prev_hash(valid_chain):
    valid_chain[1]["prev_hash"] = "INVALID"
    valid_chain[1]["hash"] = compute_event_hash(valid_chain[1])

    with pytest.raises(
        HashChainVerificationError,
        match="prev_hash mismatch",
    ):
        verify_hash_chain(valid_chain)


def test_detect_broken_sequence(valid_chain):
    valid_chain[1]["event_seq"] = 99
    rehash_chain(valid_chain)

    with pytest.raises(
        HashChainVerificationError,
        match="event_seq broken",
    ):
        verify_hash_chain(valid_chain)


def test_sequence_reset_without_chain_start(valid_chain):
    valid_chain[2]["event_seq"] = 1
    rehash_chain(valid_chain)

    with pytest.raises(
        HashChainVerificationError,
        match="event_seq broken",
    ):
        verify_hash_chain(valid_chain)


def test_initial_chain_start_required(valid_chain):
    valid_chain[0]["event_type"] = "request_received"
    rehash_chain(valid_chain)

    with pytest.raises(
        HashChainVerificationError,
        match="First event must be chain_start",
    ):
        verify_hash_chain(valid_chain)


def test_initial_chain_start_seq(valid_chain):
    valid_chain[0]["event_seq"] = 2
    rehash_chain(valid_chain)

    with pytest.raises(
        HashChainVerificationError,
        match="chain_start seq must be 1",
    ):
        verify_hash_chain(valid_chain)


def test_invalid_genesis(valid_chain):
    valid_chain[0]["prev_hash"] = "INVALID"
    valid_chain[0]["hash"] = compute_event_hash(valid_chain[0])

    with pytest.raises(
        HashChainVerificationError,
        match="Invalid chain start",
    ):
        verify_hash_chain(valid_chain)


def test_empty_chain():
    verify_hash_chain([])


def test_single_event(event_factory):
    event = event_factory(
        trace_id="_system",
        seq=1,
        trace_seq=1,
        prev_hash="GENESIS",
        event_type="chain_start",
    )

    verify_hash_chain([event])


def test_invalid_restart_sequence(valid_chain, event_factory):
    restart = event_factory(
        trace_id="_system",
        seq=5,
        trace_seq=2,
        chain_id="segment-002",
        prev_hash=valid_chain[-1]["hash"],
        event_type="chain_start",
    )

    events = valid_chain + [restart]

    with pytest.raises(
        HashChainVerificationError,
        match="chain_start seq must be 1",
    ):
        verify_hash_chain(events)


def test_verify_chain_with_restart(valid_chain, event_factory):
    restart = event_factory(
        trace_id="_system",
        seq=1,
        trace_seq=2,
        chain_id="segment-002",
        prev_hash=valid_chain[-1]["hash"],
        event_type="chain_start",
    )

    next_event = event_factory(
        trace_id="trace-2",
        seq=2,
        trace_seq=1,
        chain_id="segment-002",
        prev_hash=restart["hash"],
    )

    verify_hash_chain(valid_chain + [restart, next_event])


def test_trace_seq_interleaving(event_factory):
    """異なるtrace_idのイベントが交互に発生しても正常。"""

    definitions = [
        ("_system", 1, 1, "chain_start"),
        ("trace-A", 2, 1, "request_received"),
        ("trace-B", 3, 1, "request_received"),
        ("trace-A", 4, 2, "server_forwarded"),
        ("trace-B", 5, 2, "response_sent"),
        ("trace-A", 6, 3, "response_sent"),
    ]

    events = []
    prev_hash = "GENESIS"

    for trace_id, seq, trace_seq, event_type in definitions:
        event = event_factory(
            trace_id=trace_id,
            seq=seq,
            trace_seq=trace_seq,
            prev_hash=prev_hash,
            event_type=event_type,
        )

        events.append(event)
        prev_hash = event["hash"]

    verify_hash_chain(events)


@pytest.mark.parametrize(
    "invalid_trace_seq",
    [0, 2, 99],
)
def test_invalid_first_trace_seq(valid_chain, invalid_trace_seq):
    valid_chain[1]["trace_seq"] = invalid_trace_seq
    rehash_chain(valid_chain)

    with pytest.raises(HashChainVerificationError):
        verify_hash_chain(valid_chain)


def test_trace_seq_gap(valid_chain):
    valid_chain[2]["trace_seq"] = 3
    rehash_chain(valid_chain)

    with pytest.raises(
        HashChainVerificationError,
        match="trace_seq broken",
    ):
        verify_hash_chain(valid_chain)


def test_trace_seq_duplicate(valid_chain):
    valid_chain[2]["trace_seq"] = 1
    rehash_chain(valid_chain)

    with pytest.raises(
        HashChainVerificationError,
        match="trace_seq broken",
    ):
        verify_hash_chain(valid_chain)


def test_missing_required_field(valid_chain):
    del valid_chain[1]["trace_seq"]

    with pytest.raises(
        HashChainVerificationError,
        match="Missing required fields",
    ):
        verify_hash_chain(valid_chain)


def test_chain_id_change_without_chain_start(valid_chain):
    valid_chain[2]["chain_id"] = "segment-002"
    rehash_chain(valid_chain)

    with pytest.raises(
        HashChainVerificationError,
        match="chain_id changed without chain_start",
    ):
        verify_hash_chain(valid_chain)


def test_duplicate_chain_id(valid_chain, event_factory):
    restart = event_factory(
        trace_id="_system",
        seq=1,
        trace_seq=2,
        chain_id="segment-001",
        prev_hash=valid_chain[-1]["hash"],
        event_type="chain_start",
    )

    with pytest.raises(
        HashChainVerificationError,
        match="chain_id already used",
    ):
        verify_hash_chain(valid_chain + [restart])


def test_system_trace_seq_continues(valid_chain, event_factory):
    restart = event_factory(
        trace_id="_system",
        seq=1,
        trace_seq=2,
        chain_id="segment-002",
        prev_hash=valid_chain[-1]["hash"],
        event_type="chain_start",
    )

    verify_hash_chain(valid_chain + [restart])


def test_system_trace_seq_reset_rejected(valid_chain, event_factory):
    restart = event_factory(
        trace_id="_system",
        seq=1,
        trace_seq=1,
        chain_id="segment-002",
        prev_hash=valid_chain[-1]["hash"],
        event_type="chain_start",
    )

    with pytest.raises(
        HashChainVerificationError,
        match="trace_seq broken",
    ):
        verify_hash_chain(valid_chain + [restart])


def test_detect_deleted_middle_event(valid_chain):
    """中間イベントの削除は prev_hash の不整合で検知される。"""

    events = [valid_chain[0], valid_chain[2]]

    with pytest.raises(
        HashChainVerificationError,
        match="prev_hash mismatch",
    ):
        verify_hash_chain(events)


def test_detect_deleted_chain_start(valid_chain, event_factory):
    """セグメント境界の chain_start 削除も検知される。"""

    restart = event_factory(
        trace_id="_system",
        seq=1,
        trace_seq=2,
        chain_id="segment-002",
        prev_hash=valid_chain[-1]["hash"],
        event_type="chain_start",
    )
    next_event = event_factory(
        trace_id="trace-2",
        seq=2,
        trace_seq=1,
        chain_id="segment-002",
        prev_hash=restart["hash"],
    )

    # chain_start を消すと、次イベントの prev_hash が直前イベントと合わない
    with pytest.raises(HashChainVerificationError):
        verify_hash_chain(valid_chain + [next_event])


def test_detect_reordered_events(valid_chain):
    """隣接イベントの並び替えは prev_hash の不整合で検知される。"""

    events = [valid_chain[0], valid_chain[2], valid_chain[1]]

    with pytest.raises(
        HashChainVerificationError,
        match="prev_hash mismatch",
    ):
        verify_hash_chain(events)


def test_detect_reordered_chain_start(valid_chain, event_factory):
    """chain_start をセグメント途中に移動する並び替えも検知される。"""

    restart = event_factory(
        trace_id="_system",
        seq=1,
        trace_seq=2,
        chain_id="segment-002",
        prev_hash=valid_chain[-1]["hash"],
        event_type="chain_start",
    )

    events = [valid_chain[0], restart, valid_chain[1], valid_chain[2]]

    with pytest.raises(HashChainVerificationError):
        verify_hash_chain(events)


def test_full_rechain_not_detectable_without_external_anchor(valid_chain):
    """既知の限界：全イベントを再計算（フルリチェーン）すると検知できない。

    削除・並び替え・改ざんの検知は「ハッシュを再計算していない」ことが前提。
    末尾ハッシュ等の外部アンカーが無い限り、整合した偽チェーンは通る。
    この限界をテストとして明示し、外部アンカー導入時の回帰条件にする。
    """

    events = [dict(event) for event in valid_chain]
    events[1]["event_type"] = "error"
    rehash_chain(events)

    # 現状は検知できない（例外が出ない）ことを固定する
    verify_hash_chain(events)
