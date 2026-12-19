"""Offline integration audit for the T-14 to T-20 public evidence pipeline."""
from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping
from datetime import datetime
from typing import Any

from control_plane.evidence_batch import evaluate_evidence_batch
from control_plane.evidence_batch_integrity import verify_evidence_batch_fingerprint
from control_plane.public_fleet_evidence import PublicFleetEvidenceError, build_public_fleet_evidence_records


class IntegrationAuditError(ValueError):
    """Raised when an integration audit cannot be evaluated safely."""


def audit_public_evidence_pipeline(
    registry: Mapping[str, Any],
    evidence_records: list[Mapping[str, Any]],
    batch_result: Mapping[str, Any],
    *,
    now: datetime,
    max_age_days: int = 30,
) -> dict[str, Any]:
    """Cross-check registry adaptation, evidence batch output and fingerprint.

    The audit is offline and requires the same explicit timezone-aware
    evaluation timestamp used to create the supplied batch result.
    """
    if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() is None:
        raise IntegrationAuditError("now must be an explicit timezone-aware datetime")
    if isinstance(max_age_days, bool) or not isinstance(max_age_days, int) or max_age_days < 1:
        raise IntegrationAuditError("max_age_days must be a positive integer")
    if not isinstance(evidence_records, list):
        raise IntegrationAuditError("evidence_records must be a list")
    if not isinstance(batch_result, Mapping):
        raise IntegrationAuditError("batch_result must be an object")

    checks: list[dict[str, Any]] = []

    try:
        expected_records = build_public_fleet_evidence_records(registry)
        adapter_match = evidence_records == expected_records
        checks.append({
            "name": "registry_to_evidence_adapter",
            "status": "PASS" if adapter_match else "FAIL",
            "detail": "supplied records match the deterministic public registry adapter" if adapter_match
                      else "supplied records differ from the deterministic public registry adapter",
        })
    except (PublicFleetEvidenceError, TypeError, ValueError) as exc:
        expected_records = []
        checks.append({
            "name": "registry_to_evidence_adapter", "status": "FAIL",
            "detail": f"registry adapter rejected input: {exc}",
        })

    try:
        recomputed_batch = evaluate_evidence_batch(
            evidence_records, now=now, max_age_days=max_age_days
        )
        batch_match = dict(batch_result) == recomputed_batch
        checks.append({
            "name": "evidence_batch_recomputation",
            "status": "PASS" if batch_match else "FAIL",
            "detail": "supplied batch equals the deterministic T-15 batch result" if batch_match
                      else "supplied batch differs from the deterministic T-15 batch result",
        })
    except (TypeError, ValueError) as exc:
        batch_match = False
        checks.append({
            "name": "evidence_batch_recomputation", "status": "FAIL",
            "detail": f"evidence batch could not be recomputed: {exc}",
        })

    fingerprint = verify_evidence_batch_fingerprint(batch_result)
    fingerprint_match = fingerprint.get("state") == "MATCH" and fingerprint.get("integrity_verified") is True
    checks.append({
        "name": "batch_fingerprint",
        "status": "PASS" if fingerprint_match else "FAIL",
        "detail": "T-19 batch fingerprint recomputed successfully" if fingerprint_match
                  else f"T-19 fingerprint state: {fingerprint.get('state', 'UNKNOWN')}",
    })

    public_only = (
        isinstance(registry, Mapping)
        and registry.get("scope") == "public_repositories_only"
        and isinstance(evidence_records, list)
        and all(isinstance(item, Mapping) and item.get("visibility") == "PUBLIC" for item in evidence_records)
    )
    checks.append({
        "name": "public_lane_isolation",
        "status": "PASS" if public_only else "FAIL",
        "detail": "all supplied evidence records remain in the public lane" if public_only
                  else "non-public or malformed evidence input detected",
    })

    no_promotion = (
        all(isinstance(item, Mapping) and item.get("status") == "DISCOVERED" for item in evidence_records)
        and batch_result.get("policy", {}).get("status_promotion") is False
    )
    checks.append({
        "name": "no_status_promotion",
        "status": "PASS" if no_promotion else "FAIL",
        "detail": "registry-derived evidence remains DISCOVERED and batch policy forbids promotion" if no_promotion
                  else "unexpected status or promotion policy detected",
    })

    passed = sum(item["status"] == "PASS" for item in checks)
    failed = len(checks) - passed
    output = {
        "schema_version": "1.0.0",
        "mode": "PLAN_ONLY",
        "status": "PASS" if failed == 0 else "FAIL",
        "public_lane_only": True,
        "summary": {
            "checks_total": len(checks), "checks_passed": passed,
            "checks_failed": failed, "registry_records_expected": len(expected_records),
            "evidence_records_supplied": len(evidence_records),
        },
        "checks": checks,
        "policy": {
            "source_authentication": False, "status_promotion": False,
            "network_access": False, "github_api_access": False,
            "repository_writes": False, "workflow_dispatch": False,
            "deployment": False,
        },
    }
    canonical = json.dumps(output, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    output["audit_fingerprint"] = {
        "algorithm": "SHA-256", "digest": hashlib.sha256(canonical).hexdigest(),
        "authenticity_proof": False,
    }
    return output
