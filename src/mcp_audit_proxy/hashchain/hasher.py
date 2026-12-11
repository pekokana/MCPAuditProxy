import hashlib
from typing import Dict

from .canonical import canonical_json


def compute_event_hash(event: Dict) -> str:
    """
    Compute SHA-256 hash of a canonicalized audit event.
    The "hash" field itself is excluded from the payload.
    """
    payload = {k: v for k, v in event.items() if k != "hash"}
    canonical = canonical_json(payload)
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return digest
