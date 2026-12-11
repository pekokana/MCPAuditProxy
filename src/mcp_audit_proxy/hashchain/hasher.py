import hashlib
from typing import Dict

from .canonical import canonical_json

# ハッシュ対象フィールド（固定7項目）
# metadata等の任意フィールドは対象外とし、将来のフィールド追加で
# 旧チェーンの検証が壊れないようにする。
HASH_FIELDS = (
    "trace_id",
    "trace_seq",
    "chain_id",
    "event_seq",
    "event_type",
    "event_time",
    "prev_hash",
)


def compute_event_hash(event: Dict) -> str:
    """
    Compute SHA-256 hash of a canonicalized audit event.
    Only the fixed HASH_FIELDS are included in the payload;
    the "hash" field itself is always excluded.
    """
    payload = {k: event[k] for k in HASH_FIELDS if k in event}
    canonical = canonical_json(payload)
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return digest
