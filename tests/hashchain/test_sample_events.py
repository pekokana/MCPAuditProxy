import json
from pathlib import Path

import pytest

from jsonschema import Draft202012Validator, FormatChecker

from mcp_audit_proxy.hashchain.hasher import compute_event_hash
from mcp_audit_proxy.hashchain.verifier import (
    verify_hash_chain,
    HashChainVerificationError,
)


def test_sample_chain_valid(sample_events):
    """保存済みサンプルの正常性。"""

    verify_hash_chain(sample_events)


def test_sample_event_tampering(sample_events):
    """イベント内容の改ざん検知。"""

    verify_hash_chain(sample_events)

    sample_events[1]["event_type"] = "error"

    with pytest.raises(
        HashChainVerificationError,
        match="Hash mismatch",
    ):
        verify_hash_chain(sample_events)


def test_sample_broken_link(sample_events):
    """ハッシュチェーンの接続異常。"""

    verify_hash_chain(sample_events)

    sample_events[1]["prev_hash"] = "INVALID"
    sample_events[1]["hash"] = compute_event_hash(sample_events[1])

    with pytest.raises(
        HashChainVerificationError,
        match="prev_hash mismatch",
    ):
        verify_hash_chain(sample_events)


def test_sample_events_match_schema(sample_events):
    """保存済み監査イベントのJSON Schema適合性。"""

    schema_path = (
        Path(__file__).resolve().parents[2]
        / "schemas"
        / "audit-event.schema.json"
    )

    with schema_path.open("r", encoding="utf-8") as f:
        schema = json.load(f)

    Draft202012Validator.check_schema(schema)

    validator = Draft202012Validator(
        schema,
        format_checker=FormatChecker(),
    )

    for event in sample_events:
        validator.validate(event)


def test_sample_deleted_event_detected(sample_events):
    """サンプルから中間イベントを削除すると検知される。"""

    events = sample_events[:2] + sample_events[3:]

    with pytest.raises(HashChainVerificationError):
        verify_hash_chain(events)


def test_sample_reordered_events_detected(sample_events):
    """サンプルのイベントを並び替えると検知される。"""

    events = list(sample_events)
    events[1], events[2] = events[2], events[1]

    with pytest.raises(HashChainVerificationError):
        verify_hash_chain(events)
