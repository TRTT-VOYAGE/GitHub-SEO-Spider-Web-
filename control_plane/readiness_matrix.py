"""Evidence-coverage matrix for public repositories (not an operational readiness verdict)."""
from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from collections.abc import Mapping
from datetime import datetime
from typing import Any

from control_plane.repository_evidence import EvidenceRecordError, validate_evidence_record

STATUS_ORDER = (
    "DISCOVERED", "ASSERTED", "INDEPENDENTLY_VERIFIED",
    "ELIGIBLE", "ONBOARDED", "LIVE_VERIFIED",
)
MAX_RECORDS = 1000


class ReadinessMatrixError(ValueError):
    """Raised when the supplied evidence set cannot form a safe matrix."""


def build_readiness_matrix(
    records: list[Mapping[str, Any]],
    *,
    now: datetime | None = None,
    max_age_days: int = 30,
) -> dict[str, Any]:
    """Group validated evidence claims by repository without selecting a winner."""
    if not isinstance(records, list) or not records:
        raise ReadinessMatrixError("records must be a non-empty list")
    if len(records) > MAX_RECORDS:
        raise ReadinessMatrixError(f"records cannot exceed {MAX_RECORDS} entries")

    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    seen_ids: set[str] = set()
    for index, record in enumerate(records):
        try:
            result = validate_evidence_record(record, now=now, max_age_days=max_age_days)
        except (EvidenceRecordError, TypeError) as exc:
            raise ReadinessMatrixError(f"records[{index}] is invalid: {exc}") from exc
        evidence_id = result["evidence_id"]
        if evidence_id in seen_ids:
            raise ReadinessMatrixError(f"duplicate evidence_id: {evidence_id}")
        seen_ids.add(evidence_id)
        grouped[result["repository"]].append({
            "evidence_id": evidence_id,
            "claim_type": result["claim_type"],
            "claimed_status": result["claimed_status"],
            "decision": result["decision"],
            "freshness": result["freshness"],
            "verification_attestation": result["verification_attestation"],
        })

    repositories: list[dict[str, Any]] = []
    status_counts = {status: 0 for status in STATUS_ORDER}
    stale_total = 0
    for repository in sorted(grouped, key=str.casefold):
        claims = sorted(
            grouped[repository],
            key=lambda row: (STATUS_ORDER.index(row["claimed_status"]), row["claim_type"], row["evidence_id"]),
        )
        by_status = {status: [] for status in STATUS_ORDER}
        for claim in claims:
            by_status[claim["claimed_status"]].append(claim["evidence_id"])
            status_counts[claim["claimed_status"]] += 1
        stale_ids = [claim["evidence_id"] for claim in claims if claim["freshness"] == "STALE"]
        stale_total += len(stale_ids)
        repositories.append({
            "repository": repository,
            "evidence_records": len(claims),
            "claimed_statuses": [status for status in STATUS_ORDER if by_status[status]],
            "claims_by_status": by_status,
            "stale_evidence_ids": stale_ids,
            "review_state": "STALE_EVIDENCE_PRESENT" if stale_ids else "REVIEW_REQUIRED_NOT_AUTHENTICATED",
            "operational_readiness_assessed": False,
        })

    output = {
        "schema_version": "1.0.0",
        "mode": "PLAN_ONLY",
        "status": "EVIDENCE_MATRIX_BUILT_FOR_REVIEW",
        "public_lane_only": True,
        "repositories": repositories,
        "summary": {
            "repositories": len(repositories),
            "evidence_records": len(records),
            "stale_evidence_records": stale_total,
            "claimed_status_counts": status_counts,
        },
        "policy": {
            "status_promotion": False,
            "source_authentication": False,
            "automatic_status_ranking": False,
            "operational_readiness_assessment": False,
            "network_access": False,
            "github_api_access": False,
            "repository_writes": False,
            "workflow_dispatch": False,
            "deployment": False,
        },
    }
    canonical = json.dumps(output, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    output["fingerprint"] = {
        "algorithm": "SHA-256",
        "digest": hashlib.sha256(canonical).hexdigest(),
        "authenticity_proof": False,
    }
    return output
