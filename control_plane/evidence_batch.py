"""Deterministic batch indexing for public repository evidence records.

The index reports evidence coverage and review needs. It never selects a
winning claim, promotes a status, authenticates sources, or performs I/O.
"""
from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from datetime import datetime
from typing import Any, Mapping

from control_plane.repository_evidence import EvidenceRecordError, validate_evidence_record


MAX_EVIDENCE_RECORDS = 1000


def evaluate_evidence_batch(
    records: list[Mapping[str, Any]],
    *,
    now: datetime | None = None,
    max_age_days: int = 30,
) -> dict[str, Any]:
    """Validate, index and fingerprint a bounded public-lane evidence batch.

    The fingerprint covers the complete canonical JSON result before the
    fingerprint field is added. Reproduce it from the same ordered input,
    validation time and freshness policy. It is not a signature or proof
    that the supplied evidence is authentic.
    """
    if not isinstance(records, list) or not records:
        raise EvidenceRecordError("records must be a non-empty list")
    if len(records) > MAX_EVIDENCE_RECORDS:
        raise EvidenceRecordError(f"records cannot exceed {MAX_EVIDENCE_RECORDS} entries")

    seen_ids: set[str] = set()
    evaluations: list[dict[str, Any]] = []
    invalid: list[dict[str, Any]] = []
    grouped: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)

    for index, record in enumerate(records):
        if isinstance(record, Mapping):
            evidence_id = record.get("evidence_id")
            if isinstance(evidence_id, str):
                if evidence_id in seen_ids:
                    raise EvidenceRecordError(f"duplicate evidence_id: {evidence_id}")
                seen_ids.add(evidence_id)
        try:
            result = validate_evidence_record(record, now=now, max_age_days=max_age_days)
        except EvidenceRecordError as exc:
            invalid.append({"index": index, "error": str(exc)})
            continue
        evaluations.append(result)
        grouped[(result["repository"], result["claim_type"])].append(result)

    claims = []
    for (repository, claim_type), items in sorted(grouped.items()):
        ordered = sorted(items, key=lambda item: item["evidence_id"])
        if any(item["decision"] == "BLOCKED_STALE" for item in ordered):
            disposition = "STALE_EVIDENCE_PRESENT"
        elif len(ordered) > 1:
            disposition = "MULTIPLE_RECORDS_REVIEW_REQUIRED"
        else:
            disposition = ordered[0]["decision"]
        claims.append({
            "repository": repository,
            "claim_type": claim_type,
            "record_count": len(ordered),
            "evidence_ids": [item["evidence_id"] for item in ordered],
            "disposition": disposition,
            "status_promotion": False,
        })

    evaluations.sort(key=lambda item: (item["repository"].casefold(), item["claim_type"], item["evidence_id"]))
    status = "BLOCKED_INVALID_RECORDS" if invalid else "READY_FOR_OWNER_REVIEW"
    result = {
        "schema_version": "1.0.0",
        "mode": "PLAN_ONLY",
        "status": status,
        "public_lane_only": True,
        "records_received": len(records),
        "records_valid": len(evaluations),
        "records_invalid": len(invalid),
        "claims_indexed": len(claims),
        "records": evaluations,
        "invalid_records": invalid,
        "claims": claims,
        "policy": {
            "duplicate_evidence_ids": "REJECT_BATCH",
            "multiple_records_for_same_claim": "REVIEW_REQUIRED_NO_AUTOMATIC_WINNER",
            "invalid_record": "BLOCK_BATCH_FOR_OWNER_REVIEW",
            "private_records": "REJECTED_BY_PUBLIC_EVIDENCE_RECORD_VALIDATOR",
            "status_promotion": False,
            "source_authentication": False,
            "network_access": False,
            "github_api_access": False,
            "repository_writes": False,
            "workflow_dispatch": False,
            "deployment": False,
        },
    }
    canonical = json.dumps(
        result, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")
    result["batch_fingerprint"] = {
        "algorithm": "SHA-256",
        "digest": hashlib.sha256(canonical).hexdigest(),
        "scope": "canonical batch result before fingerprint field",
        "reproducibility": "same ordered input, now and max_age_days",
        "authenticity_proof": False,
    }
    return result
