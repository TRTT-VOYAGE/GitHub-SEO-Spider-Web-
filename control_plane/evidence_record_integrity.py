"""Bind supplied payload bytes to declared evidence-record digests.

This is an offline integrity check only. It validates the record shape and
compares caller-supplied payloads with declared digests; it does not fetch,
authenticate, or promote evidence.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any, Mapping

from control_plane.evidence_integrity import verify_sha256_payload
from control_plane.repository_evidence import validate_evidence_record


def verify_evidence_record_payloads(
    record: Mapping[str, Any],
    *,
    source_payload: bytes | str | None = None,
    artifact_payload: bytes | str | None = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Validate a record and compare any declared source/artifact digests.

    A digest with no supplied payload is INCOMPLETE. A digest mismatch is
    INTEGRITY_FAIL. A record with no source digest does not require a source
    payload. PASS records require an artifact digest by the base contract;
    their artifact payload is still caller-supplied and may be absent.
    """
    assessment = validate_evidence_record(record, now=now)
    source_digest = record["source"]["sha256"]
    artifact_digest = record["verification"]["artifact_sha256"]

    def check(label: str, payload: bytes | str | None, digest: str | None) -> dict[str, Any]:
        if digest is None:
            return {
                "name": label,
                "state": "NOT_DECLARED",
                "integrity_verified": False,
            }
        if payload is None:
            return {
                "name": label,
                "state": "PAYLOAD_NOT_SUPPLIED",
                "expected_sha256": digest,
                "integrity_verified": False,
            }
        result = verify_sha256_payload(payload, digest)
        return {
            "name": label,
            "state": result["result"],
            "expected_sha256": result["expected_sha256"],
            "actual_sha256": result["actual_sha256"],
            "payload_bytes": result["payload_bytes"],
            "integrity_verified": result["integrity_verified"],
        }

    checks = [
        check("SOURCE", source_payload, source_digest),
        check("VERIFICATION_ARTIFACT", artifact_payload, artifact_digest),
    ]
    states = {item["state"] for item in checks}
    if "MISMATCH" in states:
        overall = "INTEGRITY_FAIL"
    elif "PAYLOAD_NOT_SUPPLIED" in states:
        overall = "INCOMPLETE"
    else:
        overall = "INTEGRITY_CHECKED"

    return {
        "mode": "OFFLINE",
        "record_decision": assessment["decision"],
        "claimed_status": assessment["claimed_status"],
        "integrity_status": overall,
        "checks": checks,
        "status_promotion": False,
        "source_authenticated": False,
        "policy": {
            "source_payload_fetch": False,
            "artifact_payload_fetch": False,
            "network_access": False,
            "github_api_access": False,
            "repository_writes": False,
        },
    }
