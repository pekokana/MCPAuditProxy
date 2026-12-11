import pytest

from mcp_audit_proxy.hashchain.hasher import compute_event_hash
from mcp_audit_proxy.hashchain.verifier import (
    verify_hash_chain,
    HashChainVerificationError,
)


def test_verify_valid_chain(valid_chain):
    """正常系：正しいチェーンを検証できる。"""

    verify_hash_chain(valid_chain)


def test_detect_tampering(valid_chain):
    """異常系：イベント内容の改ざんを検知する。"""

    valid_chain[1]["event_type"] = "tampered_event"

    with pytest.raises(
        HashChainVerificationError,
        match="Hash mismatch",
    ):
        verify_hash_chain(valid_chain)


def test_detect_broken_prev_hash(valid_chain):
    """異常系：prev_hashの不一致を検知する。"""

    valid_chain[1]["prev_hash"] = "INVALID_HASH"

    with pytest.raises(HashChainVerificationError):
        verify_hash_chain(valid_chain)


def test_detect_broken_sequence(valid_chain):
    """異常系：イベント連番の不連続を検知する。"""

    valid_chain[1]["event_seq"] = 99

    # ハッシュを再計算し、連番検証まで到達させる。
    valid_chain[1]["hash"] = compute_event_hash(valid_chain[1])

    # 後続イベントのリンクも修正する。
    valid_chain[2]["prev_hash"] = valid_chain[1]["hash"]
    valid_chain[2]["hash"] = compute_event_hash(valid_chain[2])

    with pytest.raises(
        HashChainVerificationError,
        match="event_seq broken",
    ):
        verify_hash_chain(valid_chain)


def test_verify_chain_with_restart(event_factory):
    """正常系：再起動を含むチェーンを検証できる。"""

    events = []
    prev_hash = "GENESIS"

    # 最初のセグメント
    for seq in range(1, 3):
        event = event_factory(
            trace_id="trace-1",
            seq=seq,
            prev_hash=prev_hash,
        )

        events.append(event)
        prev_hash = event["hash"]

    # 再起動イベント
    chain_start = event_factory(
        trace_id="_system",
        seq=1,
        prev_hash=prev_hash,
        event_type="chain_start",
        event_time="2026-01-22T11:00:00Z",
    )

    events.append(chain_start)
    prev_hash = chain_start["hash"]

    # 再起動後のイベント
    event = event_factory(
        trace_id="trace-2",
        seq=2,
        prev_hash=prev_hash,
        event_time="2026-01-22T11:00:01Z",
    )

    events.append(event)

    verify_hash_chain(events)


def test_sequence_reset_without_chain_start(valid_chain):
    """異常系：chain_startなしの連番リセットを検知する。"""

    valid_chain[2]["event_seq"] = 1

    # ハッシュ不一致ではなく連番異常を検証する。
    valid_chain[2]["hash"] = compute_event_hash(valid_chain[2])

    with pytest.raises(
        HashChainVerificationError,
        match="event_seq broken",
    ):
        verify_hash_chain(valid_chain)


def test_invalid_genesis(event_factory):
    """異常系：先頭イベントのprev_hashが不正。"""

    event = event_factory(
        trace_id="trace-1",
        seq=1,
        prev_hash="INVALID",
    )

    with pytest.raises(
        HashChainVerificationError,
        match="Invalid chain start",
    ):
        verify_hash_chain([event])


def test_empty_chain():
    """境界値：空のチェーンは現在の仕様では許容される。"""

    verify_hash_chain([])


def test_single_event(event_factory):
    """境界値：単一イベントを検証できる。"""

    event = event_factory(
        trace_id="trace-1",
        seq=1,
        prev_hash="GENESIS",
    )

    verify_hash_chain([event])


def test_invalid_restart_sequence(event_factory):
    """異常系：再起動イベントの連番が1以外なら検知する。"""

    first = event_factory(
        trace_id="trace-1",
        seq=1,
        prev_hash="GENESIS",
    )

    restart = event_factory(
        trace_id="_system",
        seq=5,
        prev_hash=first["hash"],
        event_type="chain_start",
    )

    with pytest.raises(
        HashChainVerificationError,
        match="chain_start seq must be 1",
    ):
        verify_hash_chain([first, restart])