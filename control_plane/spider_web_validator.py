"""Offline end-to-end validator for the public Spider Web build pipeline.

Composes existing evidence, graph, readiness, dependency and control-view
components. PASS means structurally consistent for Owner review, not live truth.
"""
from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping
from datetime import datetime
from typing import Any

from control_plane.control_view import build_control_view
from control_plane.dependency_evidence import verify_dependency_evidence_batch
from control_plane.evidence_batch import evaluate_evidence_batch
from control_plane.integration_audit import audit_public_evidence_pipeline
from control_plane.public_fleet_evidence import build_public_fleet_evidence_records
from control_plane.readiness_matrix import build_readiness_matrix
from control_plane.repository_graph import build_repository_graph


class SpiderWebValidationError(ValueError):
    """Raised when the validator cannot safely evaluate its inputs."""


def validate_spider_web_snapshot(
    registry: Mapping[str, Any],
    *,
    dependencies: list[Mapping[str, Any]] | None = None,
    payloads: Mapping[str, bytes | str] | None = None,
    now: datetime,
    max_age_days: int = 30,
) -> dict[str, Any]:
    """Run the offline public Spider Web validation pipeline.

    Dependencies contain graph-edge fields plus expected_sha256. Payloads are
    caller-supplied bytes keyed by evidence_ref. A digest match proves byte
    equality only, not source authenticity or relationship truth.
    """
    if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() is None:
        raise SpiderWebValidationError("now must be an explicit timezone-aware datetime")
    if isinstance(max_age_days, bool) or not isinstance(max_age_days, int) or max_age_days < 1:
        raise SpiderWebValidationError("max_age_days must be a positive integer")
    if dependencies is None:
        dependencies = []
    if not isinstance(dependencies, list):
        raise SpiderWebValidationError("dependencies must be a list")
    if payloads is None:
        payloads = {}
    if not isinstance(payloads, Mapping):
        raise SpiderWebValidationError("payloads must be a mapping")

    try:
        records = build_public_fleet_evidence_records(registry)
        batch = evaluate_evidence_batch(records, now=now, max_age_days=max_age_days)
        audit = audit_public_evidence_pipeline(
            registry, records, batch, now=now, max_age_days=max_age_days
        )
        graph_edges = []
        dependency_inputs = []
        for index, item in enumerate(dependencies):
            if not isinstance(item, Mapping):
                raise SpiderWebValidationError(f"dependencies[{index}] must be an object")
            expected = {"source", "target", "relationship_type", "evidence_ref", "expected_sha256"}
            if set(item) != expected:
                raise SpiderWebValidationError(
                    f"dependencies[{index}] must contain exactly {sorted(expected)}"
                )
            graph_edges.append({key: item[key] for key in (
                "source", "target", "relationship_type", "evidence_ref"
            )})
            dependency_inputs.append(dict(item))

        graph = build_repository_graph(
            records, graph_edges, now=now, max_age_days=max_age_days
        )
        readiness = build_readiness_matrix(
            records, now=now, max_age_days=max_age_days
        )
        view = build_control_view(registry, graph=graph, readiness=readiness)
        dependency_report = (
            verify_dependency_evidence_batch(dependency_inputs, payloads)
            if dependency_inputs else None
        )
    except SpiderWebValidationError:
        raise
    except (TypeError, ValueError, KeyError) as exc:
        raise SpiderWebValidationError(str(exc)) from exc

    checks = [
        {
            "name": "registry_to_evidence_batch",
            "status": "PASS" if batch["status"] == "READY_FOR_OWNER_REVIEW" else "FAIL",
            "detail": f'{batch["records_valid"]} valid; {batch["records_invalid"]} invalid evidence records',
        },
        {
            "name": "t14_to_t20_integration_audit",
            "status": audit["status"],
            "detail": f'{audit["summary"]["checks_passed"]}/{audit["summary"]["checks_total"]} checks passed',
        },
        {
            "name": "public_repository_graph",
            "status": "PASS" if graph["public_lane_only"] and graph["summary"]["repositories"] == len(records) else "FAIL",
            "detail": f'{graph["summary"]["repositories"]} public nodes; {graph["summary"]["relationship_assertions"]} asserted edges',
        },
        {
            "name": "evidence_readiness_matrix",
            "status": "PASS" if readiness["public_lane_only"] and readiness["summary"]["evidence_records"] == len(records) else "FAIL",
            "detail": f'{readiness["summary"]["repositories"]} repositories indexed; operational readiness not assessed',
        },
        {
            "name": "static_spider_web_control_view",
            "status": "PASS" if view["public_lane_only"] and view["live_status"] == "NOT_TESTED" else "FAIL",
            "detail": f'{view["summary"]["repositories_in_registry"]} registry rows rendered; live status remains NOT_TESTED',
        },
        {
            "name": "dependency_payload_integrity",
            "status": (
                "NOT_APPLICABLE" if dependency_report is None else
                "PASS" if dependency_report["status"] == "DIGESTS_MATCH_RELATIONSHIPS_UNVERIFIED" else "FAIL"
            ),
            "detail": (
                "no dependency payloads supplied" if dependency_report is None else
                f'{dependency_report["summary"]["digest_matches"]} digest matches; '
                f'{dependency_report["summary"]["digest_mismatches"]} mismatches; '
                f'{dependency_report["summary"]["payloads_missing"]} missing'
            ),
        },
    ]
    failed = sum(item["status"] == "FAIL" for item in checks)
    passed = sum(item["status"] == "PASS" for item in checks)
    output: dict[str, Any] = {
        "schema_version": "1.0.0",
        "mode": "OFFLINE_PLAN_ONLY",
        "status": "PASS" if failed == 0 else "FAIL",
        "public_lane_only": True,
        "summary": {
            "checks_total": len(checks),
            "checks_passed": passed,
            "checks_failed": failed,
            "checks_not_applicable": sum(item["status"] == "NOT_APPLICABLE" for item in checks),
            "repositories": len(records),
            "dependency_assertions": len(dependencies),
        },
        "checks": checks,
        "components": {
            "evidence_batch": batch,
            "integration_audit": audit,
            "repository_graph": graph,
            "readiness_matrix": readiness,
            "control_view": view,
            "dependency_evidence": dependency_report,
        },
        "policy": {
            "public_lane_only": True,
            "private_data_access": False,
            "source_authentication": False,
            "relationship_verification": False,
            "status_promotion": False,
            "network_access": False,
            "github_api_access": False,
            "repository_writes": False,
            "workflow_dispatch": False,
            "deployment": False,
            "live_crawler_execution": False,
        },
    }
    canonical = json.dumps(output, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    output["fingerprint"] = {
        "algorithm": "SHA-256",
        "digest": hashlib.sha256(canonical).hexdigest(),
        "authenticity_proof": False,
    }
    return output
