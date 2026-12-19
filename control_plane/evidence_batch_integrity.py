"""Verify the integrity of a previously generated evidence-batch result.

The verifier recomputes the canonical SHA-256 digest locally from the
supplied result. It does not authenticate the evidence source or signer.
"""
from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping
from typing import Any


_EXPECTED_SCOPE = "canonical batch result before fingerprint field"
_EXPECTED_REPRODUCIBILITY = "same ordered input, now and max_age_days"
_DIGEST_RE = re.compile(r"^[0-9a-f]{64}$")


def verify_evidence_batch_fingerprint(batch_result: Mapping[str, Any]) -> dict[str, Any]:
    """Return MATCH or MISMATCH after recomputing a batch result fingerprint.

    The input mapping is never mutated. Fingerprint metadata is checked for
    the currently supported contract before the digest is recomputed.
    """
    if not isinstance(batch_result, Mapping):
        return {
            "state": "MALFORMED_INPUT",
            "integrity_verified": False,
            "reason": "batch_result must be a mapping",
            "authenticity_proof": False,
        }

    fingerprint = batch_result.get("batch_fingerprint")
    if not isinstance(fingerprint, Mapping):
        return {
            "state": "MALFORMED_FINGERPRINT",
            "integrity_verified": False,
            "reason": "batch_fingerprint must be a mapping",
            "authenticity_proof": False,
        }

    expected = fingerprint.get("digest")
    metadata_valid = (
        fingerprint.get("algorithm") == "SHA-256"
        and fingerprint.get("scope") == _EXPECTED_SCOPE
        and fingerprint.get("reproducibility") == _EXPECTED_REPRODUCIBILITY
        and fingerprint.get("authenticity_proof") is False
        and isinstance(expected, str)
        and _DIGEST_RE.fullmatch(expected) is not None
    )
    if not metadata_valid:
        return {
            "state": "MALFORMED_FINGERPRINT",
            "integrity_verified": False,
            "reason": "fingerprint metadata or digest format is invalid",
            "authenticity_proof": False,
        }

    unsigned_result = dict(batch_result)
    unsigned_result.pop("batch_fingerprint", None)
    try:
        canonical = json.dumps(
            unsigned_result, sort_keys=True, separators=(",", ":"), ensure_ascii=False
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        return {
            "state": "MALFORMED_INPUT",
            "integrity_verified": False,
            "reason": f"batch result is not canonical-JSON serializable: {exc}",
            "authenticity_proof": False,
        }

    actual = hashlib.sha256(canonical).hexdigest()
    matched = actual == expected
    return {
        "state": "MATCH" if matched else "MISMATCH",
        "expected_sha256": expected,
        "actual_sha256": actual,
        "integrity_verified": matched,
        "authenticity_proof": False,
        "policy": {
            "network_access": False,
            "source_authentication": False,
            "status_promotion": False,
            "input_mutated": False,
        },
    }
