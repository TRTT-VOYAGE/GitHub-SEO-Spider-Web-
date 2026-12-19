"""Offline, fail-closed validation for repository evidence records.

This module validates evidence-record structure, claim/status consistency and
freshness. It does not fetch or authenticate evidence, promote records, call
GitHub, inspect repositories, or perform writes.
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone
from typing import Any, Mapping


SCHEMA_VERSION = "1.0.0"
MAX_EVIDENCE_AGE_DAYS = 30
LIVE_EVIDENCE_MAX_AGE_DAYS = 1
_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
_REPOSITORY = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_STATUSES = {
    "DISCOVERED", "ASSERTED", "INDEPENDENTLY_VERIFIED",
    "ELIGIBLE", "ONBOARDED", "LIVE_VERIFIED",
}
_CLAIM_TYPES = {
    "REPOSITORY_IDENTITY", "VISIBILITY", "DEFAULT_BRANCH",
    "ARCHIVED", "FORK_STATUS", "DEPENDENCY", "ONBOARDING", "RUNTIME",
}
_SOURCE_KINDS = {
    "GITHUB_API_METADATA", "GITHUB_CONTENT_READBACK",
    "GITHUB_ACTIONS_RUN", "LIVE_ENDPOINT", "OWNER_ASSERTION",
    "SYNTHETIC_TEST",
}
_VERIFICATION_METHODS = {
    "NONE", "GITHUB_API_READBACK", "CONTENT_READBACK",
    "WORKFLOW_RUN_READBACK", "LIVE_ENDPOINT_PROBE", "OWNER_ATTESTATION",
}


class EvidenceRecordError(ValueError):
    """Raised when an evidence record violates the fail-closed contract."""


def _timestamp(value: Any, label: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise EvidenceRecordError(f"{label} must be a non-empty ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise EvidenceRecordError(f"{label} must be a valid ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise EvidenceRecordError(f"{label} must include an explicit timezone")
    return parsed.astimezone(timezone.utc)


def _exact_fields(value: Any, expected: set[str], label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise EvidenceRecordError(f"{label} must be an object")
    keys = set(value)
    if keys != expected:
        missing = sorted(expected - keys)
        extra = sorted(keys - expected)
        raise EvidenceRecordError(f"{label} fields mismatch (missing={missing}, unsupported={extra})")
    return value


def _sha256(value: Any, label: str, *, required: bool = False) -> str | None:
    if value is None and not required:
        return None
    if not isinstance(value, str) or _SHA256.fullmatch(value) is None:
        raise EvidenceRecordError(f"{label} must be a lowercase SHA-256 digest")
    return value


def validate_evidence_record(
    record: Mapping[str, Any],
    *,
    now: datetime | None = None,
    max_age_days: int = MAX_EVIDENCE_AGE_DAYS,
) -> dict[str, Any]:
    """Validate one record and return a non-promoting, PLAN_ONLY assessment.

    The status is a supplied claim. Even a structurally valid verification
    attestation is not authenticated by this offline function.
    """
    if isinstance(max_age_days, bool) or not isinstance(max_age_days, int) or max_age_days < 1:
        raise EvidenceRecordError("max_age_days must be a positive integer")
    top = _exact_fields(
        record,
        {"schema_version", "evidence_id", "repository", "visibility", "claim_type", "status", "source", "verification"},
        "record",
    )
    if top["schema_version"] != SCHEMA_VERSION:
        raise EvidenceRecordError("unsupported evidence schema version")
    if not isinstance(top["evidence_id"], str) or _ID.fullmatch(top["evidence_id"]) is None:
        raise EvidenceRecordError("evidence_id must be a bounded canonical identifier")
    if not isinstance(top["repository"], str) or _REPOSITORY.fullmatch(top["repository"]) is None:
        raise EvidenceRecordError("repository must be a canonical owner/name")
    if top["visibility"] != "PUBLIC":
        raise EvidenceRecordError("public evidence lane accepts PUBLIC records only; private records require a separate private lane")
    if top["claim_type"] not in _CLAIM_TYPES:
        raise EvidenceRecordError("unsupported claim_type")
    status = top["status"]
    if status not in _STATUSES:
        raise EvidenceRecordError("unsupported evidence status")

    source = _exact_fields(
        top["source"], {"kind", "locator", "observed_at", "sha256"}, "source"
    )
    if source["kind"] not in _SOURCE_KINDS:
        raise EvidenceRecordError("unsupported source kind")
    locator = source["locator"]
    if not isinstance(locator, str) or not locator.strip() or locator != locator.strip():
        raise EvidenceRecordError("source.locator must be a non-empty trimmed string")
    if len(locator) > 2048 or any(ord(char) < 32 for char in locator):
        raise EvidenceRecordError("source.locator is malformed")
    observed_at = _timestamp(source["observed_at"], "source.observed_at")
    source_digest = _sha256(source["sha256"], "source.sha256")

    verification = _exact_fields(
        top["verification"],
        {"method", "outcome", "verifier", "verified_at", "artifact_sha256"},
        "verification",
    )
    method = verification["method"]
    outcome = verification["outcome"]
    if method not in _VERIFICATION_METHODS:
        raise EvidenceRecordError("unsupported verification method")
    if outcome not in {"PASS", "FAIL", "NOT_TESTED"}:
        raise EvidenceRecordError("verification.outcome must be PASS, FAIL or NOT_TESTED")
    verifier = verification["verifier"]
    if verifier is not None and (
        not isinstance(verifier, str) or not verifier.strip() or verifier != verifier.strip()
    ):
        raise EvidenceRecordError("verification.verifier must be null or a non-empty trimmed string")
    verified_value = verification["verified_at"]
    verified_at = None if verified_value is None else _timestamp(verified_value, "verification.verified_at")
    artifact_digest = _sha256(verification["artifact_sha256"], "verification.artifact_sha256")

    if outcome == "NOT_TESTED":
        if method != "NONE" or verifier is not None or verified_at is not None or artifact_digest is not None:
            raise EvidenceRecordError("NOT_TESTED requires NONE method and empty verification details")
    elif verified_at is None or verifier is None:
        raise EvidenceRecordError("PASS/FAIL verification requires verifier and verified_at")
    if outcome == "PASS" and artifact_digest is None:
        raise EvidenceRecordError("PASS verification requires artifact_sha256")
    if outcome != "PASS" and artifact_digest is not None:
        raise EvidenceRecordError("non-PASS verification cannot carry artifact_sha256")
    if method == "OWNER_ATTESTATION" and status in {"INDEPENDENTLY_VERIFIED", "ELIGIBLE", "ONBOARDED", "LIVE_VERIFIED"}:
        raise EvidenceRecordError("Owner attestation alone cannot establish independent or operational status")
    if status == "DISCOVERED" and outcome != "NOT_TESTED":
        raise EvidenceRecordError("DISCOVERED status must remain untested")
    if status == "ASSERTED" and outcome == "PASS":
        raise EvidenceRecordError("ASSERTED status cannot be represented as a passing verification")
    if status in {"INDEPENDENTLY_VERIFIED", "ELIGIBLE", "ONBOARDED", "LIVE_VERIFIED"} and outcome != "PASS":
        raise EvidenceRecordError(f"{status} requires a PASS verification result")
    if status == "ELIGIBLE" and (
        top["claim_type"] not in {"REPOSITORY_IDENTITY", "VISIBILITY", "DEFAULT_BRANCH", "ARCHIVED", "FORK_STATUS"}
        or method != "GITHUB_API_READBACK"
    ):
        raise EvidenceRecordError("ELIGIBLE requires a repository metadata claim verified by GITHUB_API_READBACK")
    if status == "ONBOARDED" and (
        top["claim_type"] != "ONBOARDING" or method != "CONTENT_READBACK"
    ):
        raise EvidenceRecordError("ONBOARDED requires an ONBOARDING claim verified by CONTENT_READBACK")
    if status == "LIVE_VERIFIED" and (
        top["claim_type"] != "RUNTIME" or method != "LIVE_ENDPOINT_PROBE"
    ):
        raise EvidenceRecordError("LIVE_VERIFIED requires a RUNTIME claim verified by LIVE_ENDPOINT_PROBE")
    if status == "INDEPENDENTLY_VERIFIED" and method in {"NONE", "OWNER_ATTESTATION"}:
        raise EvidenceRecordError("INDEPENDENTLY_VERIFIED requires a non-owner verification method")

    reference_now = now or datetime.now(timezone.utc)
    if reference_now.tzinfo is None or reference_now.utcoffset() is None:
        raise EvidenceRecordError("now must be timezone-aware")
    reference_now = reference_now.astimezone(timezone.utc)
    if observed_at > reference_now + timedelta(minutes=5):
        raise EvidenceRecordError("source.observed_at cannot be in the future")
    if verified_at is not None and verified_at > reference_now + timedelta(minutes=5):
        raise EvidenceRecordError("verification.verified_at cannot be in the future")
    if verified_at is not None and verified_at < observed_at:
        raise EvidenceRecordError("verification.verified_at cannot precede source.observed_at")

    age_days = (reference_now - observed_at).total_seconds() / 86400
    allowed_age = min(max_age_days, LIVE_EVIDENCE_MAX_AGE_DAYS) if status == "LIVE_VERIFIED" else max_age_days
    freshness = "STALE" if age_days > allowed_age else "FRESH"
    return {
        "evidence_id": top["evidence_id"],
        "repository": top["repository"],
        "claim_type": top["claim_type"],
        "claimed_status": status,
        "decision": "BLOCKED_STALE" if freshness == "STALE" else "ACCEPTED_FOR_REVIEW",
        "freshness": freshness,
        "age_days": round(age_days, 3),
        "max_age_days": allowed_age,
        "source_sha256_present": source_digest is not None,
        "verification_artifact_present": artifact_digest is not None,
        "verification_attestation": "SHAPE_VALID_NOT_AUTHENTICATED",
        "status_promotion": False,
        "execution": {
            "mode": "PLAN_ONLY",
            "network_access": False,
            "github_api_calls": False,
            "repository_writes": False,
            "workflow_dispatch": False,
            "deployment": False,
        },
        "limitations": [
            "The record, source locator, timestamps, verifier identity and digests are caller supplied.",
            "This offline validator does not fetch, authenticate or independently verify the source or artifact.",
            "A PASS attestation is not proof of repository readiness, dependency, onboarding or live runtime.",
            "The validator never promotes a record status or performs network, GitHub, workflow or repository operations.",
        ],
    }
