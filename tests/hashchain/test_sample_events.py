import pytest

from mcp_audit_proxy.hashchain.verifier import (
    verify_hash_chain,
    HashChainVerificationError,
)

import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker


def test_sample_chain_valid(sample_events):
    """正常系：保存済みサンプルJSONをそのまま検証する。"""

    verify_hash_chain(sample_events)


def test_sample_event_tampering(sample_events):
    """異常系：サンプルイベントの内容改ざんを検知する。"""

    assert len(sample_events) >= 2

    sample_events[1]["event_type"] = "tampered_event"

    with pytest.raises(HashChainVerificationError):
        verify_hash_chain(sample_events)


def test_sample_broken_link(sample_events):
    """異常系：サンプルチェーンのリンク切断を検知する。"""

    assert len(sample_events) >= 2

    sample_events[1]["prev_hash"] = "INVALID_HASH"

    with pytest.raises(HashChainVerificationError):
        verify_hash_chain(sample_events)

def test_sample_event_tampering(sample_events):
    """正常な監査ログを改ざんすると検証に失敗する。"""

    assert len(sample_events) >= 2

    # 改ざん前は正常であることを確認
    verify_hash_chain(sample_events)

    # イベントを改ざん
    sample_events[1]["event_type"] = "tampered_event"

    with pytest.raises(
        HashChainVerificationError,
        match="Hash mismatch",
    ):
        verify_hash_chain(sample_events)


def test_sample_events_match_schema(sample_events):
    """保存済み監査イベントがJSON Schemaに適合する。"""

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