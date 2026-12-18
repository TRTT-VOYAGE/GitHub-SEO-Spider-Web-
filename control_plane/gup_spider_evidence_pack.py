"""Build a deterministic, offline evidence pack joining GUP, Spider Web,
logical compute planning, and the six public operating hubs.

This module packages caller-supplied evidence only. It performs no network,
GitHub API, filesystem, scheduler, worker, GPU, or repository operation.
A structurally valid pack is not independent verification or execution approval.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping, Sequence
from typing import Any


PACK_VERSION = "1.0.0"
AUTHORIZATION_ID = "TRTT-GUP-SPIDER-WEB-ECOSYSTEM-002"
_SHA40 = re.compile(r"^[0-9a-f]{40}$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_REPOSITORY = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
_PARTITIONS = tuple(f"MT-{index:02d}" for index in range(1, 20))

# These are portfolio responsibility labels, not technical integration claims.
SIX_PUBLIC_HUBS = {
    "governance": {
        "repository": "TRTT-VOYAGE/TheRules",
        "responsibility": "Owner rules, privacy, and GitOps policy",
    },
    "factory_os_ai": {
        "repository": "TRTT-VOYAGE/DR-DK-SOVEREIGN-AI-OS",
        "responsibility": "Future governed orchestration",
    },
    "discovery": {
        "repository": "TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB",
        "responsibility": "Public directory, graph, and PLAN_ONLY planning",
    },
    "crm_product": {
        "repository": "TRTT-VOYAGE/TRTT-CLIENTFLOW",
        "responsibility": "CRM product source and runtime",
    },
    "publishing": {
        "repository": "TRTT-VOYAGE/TRTT-Voyage-Publishing-Website",
        "responsibility": "Publishing website and editorial workflow",
    },
    "presentation": {
        "repository": "TRTT-VOYAGE/TRTTVOYAG-BLOG-THEME-DESIGH-TEST-AND-DAILY-UPDATE-CENTER",
        "responsibility": "Presentation and interface work",
    },
}


class EvidencePackError(ValueError):
    """Raised when supplied integration evidence is incomplete or unsafe."""


def _object(value: Any, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise EvidencePackError(f"{label} must be an object")
    return value


def _sha(value: Any, pattern: re.Pattern[str], label: str) -> str:
    if not isinstance(value, str) or pattern.fullmatch(value) is None:
        raise EvidencePackError(f"{label} must be a canonical lowercase SHA")
    return value


def _bounded_text(value: Any, label: str, maximum: int = 1000) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > maximum:
        raise EvidencePackError(f"{label} must be a non-empty bounded string")
    if any(ord(char) < 32 for char in value):
        raise EvidencePackError(f"{label} contains control characters")
    return value.strip()


def _relative_path(value: Any, label: str) -> str:
    path = _bounded_text(value, label, 500)
    if (
        path.startswith("/")
        or "\\" in path
        or any(part in {"", ".", ".."} for part in path.split("/"))
    ):
        raise EvidencePackError(f"{label} must be a normalized repository-relative path")
    return path


def _bounded_list(value: Any, label: str, maximum: int) -> Sequence[Any]:
    if isinstance(value, (str, bytes)) or not isinstance(value, Sequence):
        raise EvidencePackError(f"{label} must be a list")
    if not value or len(value) > maximum:
        raise EvidencePackError(f"{label} must contain 1..{maximum} records")
    return value


def _validate_gup(gup: Any) -> dict[str, Any]:
    record = _object(gup, "gup")
    if record.get("decision") != "COMPILED_FOR_PLAN_ONLY":
        raise EvidencePackError("GUP evidence must be COMPILED_FOR_PLAN_ONLY")
    digest = _sha(record.get("plan_digest_sha256"), _SHA256, "gup.plan_digest_sha256")
    execution = _object(record.get("execution"), "gup.execution")
    required_false = (
        "network_access",
        "github_api_access",
        "scheduler_activation",
        "branch_creation",
        "commit_creation",
        "pull_request_creation",
        "workflow_dispatch",
        "cross_repository_writes",
        "auto_merge",
        "deployment",
    )
    if execution.get("mode") != "PLAN_ONLY" or any(
        execution.get(flag) is not False for flag in required_false
    ):
        raise EvidencePackError("GUP execution flags must remain PLAN_ONLY and disabled")
    return {
        "decision": "COMPILED_FOR_PLAN_ONLY",
        "plan_digest_sha256": digest,
        "execution_mode": "PLAN_ONLY",
        "evidence_origin": "CALLER_SUPPLIED_NOT_INDEPENDENTLY_VERIFIED",
    }


def _validate_spider(spider: Any) -> dict[str, Any]:
    record = _object(spider, "spider_web")
    graph_digest = _sha(
        record.get("graph_digest_sha256"), _SHA256, "spider_web.graph_digest_sha256"
    )
    nodes = record.get("node_count")
    edges = record.get("edge_count")
    if isinstance(nodes, bool) or not isinstance(nodes, int) or not 1 <= nodes <= 256:
        raise EvidencePackError("spider_web.node_count must be between 1 and 256")
    if isinstance(edges, bool) or not isinstance(edges, int) or not 0 <= edges <= 1024:
        raise EvidencePackError("spider_web.edge_count must be between 0 and 1024")
    return {
        "graph_digest_sha256": graph_digest,
        "node_count": nodes,
        "edge_count": edges,
        "relationship_evidence": "DECLARED_GRAPH_NOT_RUNTIME_DEPENDENCY_PROOF",
        "evidence_origin": "CALLER_SUPPLIED_NOT_INDEPENDENTLY_VERIFIED",
    }


def _validate_logical_compute(compute: Any) -> dict[str, Any]:
    record = _object(compute, "logical_compute")
    partition_ids = record.get("partition_ids")
    if (
        not isinstance(partition_ids, list)
        or tuple(partition_ids) != _PARTITIONS
    ):
        raise EvidencePackError("logical_compute.partition_ids must be MT-01 through MT-19 in order")
    capacity = record.get("capacity_records_per_partition")
    assigned = record.get("planned_record_count")
    if isinstance(capacity, bool) or not isinstance(capacity, int) or not 1 <= capacity <= 14:
        raise EvidencePackError("logical partition capacity must be between 1 and 14 records")
    if isinstance(assigned, bool) or not isinstance(assigned, int) or not 0 <= assigned <= 256:
        raise EvidencePackError("planned_record_count must be between 0 and 256")
    if assigned > len(_PARTITIONS) * capacity:
        raise EvidencePackError("planned records exceed logical partition record capacity")
    if record.get("physical_gpu_count") is not None:
        raise EvidencePackError("physical GPU count must remain unknown (null)")
    if record.get("gpu_allocation_authorized") is not False:
        raise EvidencePackError("GPU allocation is not authorized by this PLAN_ONLY contract")
    if record.get("worker_activation") is not False:
        raise EvidencePackError("worker activation must remain disabled")
    return {
        "partition_ids": list(_PARTITIONS),
        "partition_model": "LOGICAL_PLANNING_PARTITIONS",
        "capacity_records_per_partition": capacity,
        "planned_record_count": assigned,
        "physical_gpu_count": None,
        "gpu_allocation_authorized": False,
        "worker_activation": False,
    }


def _validate_hubs(hubs: Any) -> list[dict[str, str]]:
    supplied = _object(hubs, "six_hubs")
    if set(supplied) != set(SIX_PUBLIC_HUBS):
        raise EvidencePackError("six_hubs must contain exactly the six canonical hub keys")
    result: list[dict[str, str]] = []
    for key, expected in SIX_PUBLIC_HUBS.items():
        item = _object(supplied[key], f"six_hubs.{key}")
        repository = item.get("repository")
        if repository != expected["repository"]:
            raise EvidencePackError(f"six_hubs.{key} repository does not match the canonical hub map")
        if item.get("relationship") not in {"RESPONSIBILITY_MAP", "DECLARED_TECHNICAL_DEPENDENCY"}:
            raise EvidencePackError(f"six_hubs.{key}.relationship is unsupported")
        # A responsibility map is the only permitted claim in this pack.
        if item.get("relationship") != "RESPONSIBILITY_MAP":
            raise EvidencePackError("hub links cannot be promoted to verified technical dependencies")
        result.append({
            "hub_key": key,
            "repository": expected["repository"],
            "responsibility": expected["responsibility"],
            "relationship": "RESPONSIBILITY_MAP",
        })
    return result


def _validate_pr_evidence(pr: Any) -> dict[str, Any]:
    record = _object(pr, "pr_evidence")
    base_sha = _sha(record.get("base_sha"), _SHA40, "pr_evidence.base_sha")
    head_sha = _sha(record.get("head_sha"), _SHA40, "pr_evidence.head_sha")
    repository = _bounded_text(record.get("repository"), "pr_evidence.repository", 255)
    if _REPOSITORY.fullmatch(repository) is None:
        raise EvidencePackError("pr_evidence.repository must be owner/name")
    paths = _bounded_list(record.get("changed_paths"), "pr_evidence.changed_paths", 200)
    normalized_paths = [_relative_path(path, "changed path") for path in paths]
    if len(set(normalized_paths)) != len(normalized_paths):
        raise EvidencePackError("changed_paths contains duplicates")
    checks = record.get("checks")
    if not isinstance(checks, list) or len(checks) > 100:
        raise EvidencePackError("checks must be a list of at most 100 records")
    normalized_checks: list[dict[str, str]] = []
    allowed_status = {
        "PASS", "FAIL", "NOT_TESTED", "NOT_RUN_OWNER_INSTRUCTION", "BLOCKED", "NOT_APPLICABLE"
    }
    for index, check in enumerate(checks):
        item = _object(check, f"checks[{index}]")
        name = _bounded_text(item.get("name"), f"checks[{index}].name", 200)
        status = item.get("status")
        if status not in allowed_status:
            raise EvidencePackError(f"checks[{index}].status is unsupported")
        note = _bounded_text(item.get("evidence_note"), f"checks[{index}].evidence_note", 1000)
        normalized_checks.append({"name": name, "status": status, "evidence_note": note})
    risks = _bounded_list(record.get("risk_notes"), "pr_evidence.risk_notes", 50)
    normalized_risks = [
        _bounded_text(item, f"risk_notes[{index}]", 1000)
        for index, item in enumerate(risks)
    ]
    return {
        "repository": repository,
        "base_sha": base_sha,
        "head_sha": head_sha,
        "changed_paths": normalized_paths,
        "checks": normalized_checks,
        "risk_notes": normalized_risks,
        "readback_status": record.get("readback_status", "NOT_READ"),
    }


def build_gup_spider_evidence_pack(
    *,
    gup: Mapping[str, Any],
    spider_web: Mapping[str, Any],
    logical_compute: Mapping[str, Any],
    six_hubs: Mapping[str, Any],
    pr_evidence: Mapping[str, Any],
) -> dict[str, Any]:
    """Build one deterministic evidence envelope from supplied component records.

    All inputs are caller-supplied assertions. The result coordinates evidence
    across the GUP plan, Spider Web graph, logical MT resource model and six
    operating hubs without starting a crawler, GPU worker, scheduler or job.
    """
    canonical = {
        "pack_version": PACK_VERSION,
        "authorization_id": AUTHORIZATION_ID,
        "architecture": {
            "control_plane": "GUP",
            "discovery_graph": "SPIDER_WEB",
            "resource_model": "LOGICAL_MT_PARTITIONS",
            "hub_support_model": "SIX_PUBLIC_OPERATING_HUBS",
            "integration_status": "EVIDENCE_COORDINATION_CONTRACT_ONLY",
        },
        "gup": _validate_gup(gup),
        "spider_web": _validate_spider(spider_web),
        "logical_compute": _validate_logical_compute(logical_compute),
        "six_hubs": _validate_hubs(six_hubs),
        "pr_evidence": _validate_pr_evidence(pr_evidence),
        "execution": {
            "mode": "PLAN_ONLY",
            "network_access": False,
            "github_api_access": False,
            "crawler_activation": False,
            "scheduler_activation": False,
            "gpu_allocation": False,
            "worker_activation": False,
            "cross_repository_writes": False,
            "deployment": False,
        },
        "limitations": [
            "All source evidence is caller-supplied and is not independently authenticated.",
            "Spider Web graph edges and six-hub links do not prove technical or runtime dependencies.",
            "MT-01 through MT-19 are logical planning partitions, not physical GPUs or workers.",
            "No physical GPU inventory, allocation, scheduling, execution, crawl, or deployment is performed.",
            "A valid evidence pack is not Owner approval, merge authorization, or production readiness.",
        ],
    }
    digest = hashlib.sha256(
        json.dumps(canonical, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    ).hexdigest()
    return {**canonical, "pack_digest_sha256": digest}
