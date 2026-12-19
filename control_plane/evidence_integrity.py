"""Offline SHA-256 integrity checks for supplied evidence payloads.

This module compares caller-supplied bytes with a declared digest. It does
not fetch source locators, authenticate origin, or establish that a payload
came from the repository or verifier named in an evidence record.
"""
from __future__ import annotations

import hashlib
import re
from typing import Any


_SHA256 = re.compile(r"^[0-9a-f]{64}$")


class EvidenceDigestError(ValueError):
    """Raised when a payload or expected digest is malformed."""


def verify_sha256_payload(payload: bytes | str, expected_sha256: str) -> dict[str, Any]:
    """Compare the exact supplied payload bytes against a lowercase SHA-256.

    Strings are encoded as UTF-8 without normalization. Byte payloads are
    hashed exactly as supplied. A mismatch is returned as a result rather
    than raised, so callers can preserve explicit FAIL evidence.
    """
    if not isinstance(payload, (bytes, str)):
        raise EvidenceDigestError("payload must be bytes or a UTF-8 string")
    if not isinstance(expected_sha256, str) or _SHA256.fullmatch(expected_sha256) is None:
        raise EvidenceDigestError("expected_sha256 must be a lowercase SHA-256 digest")

    raw = payload.encode("utf-8") if isinstance(payload, str) else payload
    actual = hashlib.sha256(raw).hexdigest()
    matches = actual == expected_sha256
    return {
        "algorithm": "SHA-256",
        "expected_sha256": expected_sha256,
        "actual_sha256": actual,
        "payload_bytes": len(raw),
        "result": "MATCH" if matches else "MISMATCH",
        "integrity_verified": matches,
        "source_authenticated": False,
        "mode": "OFFLINE",
    }
