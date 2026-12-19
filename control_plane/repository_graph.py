"""Deterministic public repository graph construction (offline / PLAN_ONLY)."""
from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping
from datetime import datetime
from typing import Any

from control_plane.repository_evidence import EvidenceRecordError, validate_evidence_record

_REPOSITORY = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
_RELATIONSHIPS = {
    "DOCUMENTED_REFERENCE", "SOURCE_DEPENDENCY_ASSERTION",
    "RUNTIME_DEPENDENCY_ASSERTION", "API_DEPENDENCY_ASSERTION",
    "DATA_DEPENDENCY_ASSERTION", "DEPLOYMENT_DEPENDENCY_ASSERTION",
}
_MAX_GRAPH_ITEMS = 1000


class RepositoryGraphError(ValueError):
    """Raised when public graph input violates the graph contract."""


def _canonical_digest(value: Mapping[str, Any]) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _source_path(reference: Any, label: str) -> str:
    if not isinstance(reference, str) or not reference.startswith("source:"):
        raise RepositoryGraphError(f"{label} must use a source-relative evidence pointer")
    path = reference[len("source:"):]
    if (
        not path or path.startswith("/") or "\\" in path
        or any(part in {"", ".", ".."} for part in path.split("/"))
        or any(ch.isspace() or ord(ch) < 32 for ch in path)
    ):
        raise RepositoryGraphError(f"{label} must contain a normalized source-relative path")
    return path


def build_repository_graph(
    records: list[Mapping[str, Any]],
    dependencies: list[Mapping[str, Any]] | None = None,
    *,
    now: datetime | None = None,
    max_age_days: int = 30,
) -> dict[str, Any]:
    """Build a stable public graph without promoting evidence or resolving edges."""
    if not isinstance(records, list) or not records:
        raise RepositoryGraphError("records must be a non-empty list")
    if len(records) > _MAX_GRAPH_ITEMS:
        raise RepositoryGraphError(f"records cannot exceed {_MAX_GRAPH_ITEMS} entries")
    if dependencies is None:
        dependencies = []
    if not isinstance(dependencies, list) or len(dependencies) > _MAX_GRAPH_ITEMS:
        raise RepositoryGraphError("dependencies must be a list of at most 1000 entries")

    nodes: dict[str, dict[str, Any]] = {}
    evidence_ids: set[str] = set()
    for index, record in enumerate(records):
        try:
            assessment = validate_evidence_record(record, now=now, max_age_days=max_age_days)
        except (EvidenceRecordError, TypeError) as exc:
            raise RepositoryGraphError(f"records[{index}] is invalid: {exc}") from exc
        evidence_id = assessment["evidence_id"]
        if evidence_id in evidence_ids:
            raise RepositoryGraphError(f"duplicate evidence_id: {evidence_id}")
        evidence_ids.add(evidence_id)
        repository = assessment["repository"]
        node = nodes.setdefault(repository, {"repository": repository, "visibility": "PUBLIC", "claims": []})
        node["claims"].append({
            "evidence_id": evidence_id,
            "claim_type": assessment["claim_type"],
            "claimed_status": assessment["claimed_status"],
            "decision": assessment["decision"],
            "freshness": assessment["freshness"],
        })

    for node in nodes.values():
        node["claims"].sort(key=lambda item: (item["claim_type"], item["evidence_id"]))
        node["claimed_statuses"] = sorted({item["claimed_status"] for item in node["claims"]})

    edge_keys: set[tuple[str, str, str, str]] = set()
    edges: list[dict[str, Any]] = []
    for index, dependency in enumerate(dependencies):
        if not isinstance(dependency, Mapping):
            raise RepositoryGraphError(f"dependencies[{index}] must be an object")
        expected = {"source", "target", "relationship_type", "evidence_ref"}
        if set(dependency) != expected:
            raise RepositoryGraphError(f"dependencies[{index}] must contain exactly {sorted(expected)}")
        source, target = dependency["source"], dependency["target"]
        if not isinstance(source, str) or _REPOSITORY.fullmatch(source) is None:
            raise RepositoryGraphError(f"dependencies[{index}].source must be owner/name")
        if not isinstance(target, str) or _REPOSITORY.fullmatch(target) is None:
            raise RepositoryGraphError(f"dependencies[{index}].target must be owner/name")
        if source == target:
            raise RepositoryGraphError("self-referential graph edges are not allowed")
        if source not in nodes or target not in nodes:
            raise RepositoryGraphError("dependency endpoints must exist as public evidence-backed graph nodes")
        relationship = dependency["relationship_type"]
        if not isinstance(relationship, str) or relationship not in _RELATIONSHIPS:
            raise RepositoryGraphError("unsupported relationship_type")
        reference = dependency["evidence_ref"]
        _source_path(reference, f"dependencies[{index}].evidence_ref")
        key = (source.casefold(), target.casefold(), relationship, reference)
        if key in edge_keys:
            raise RepositoryGraphError(f"duplicate graph edge: {source} -> {target}")
        edge_keys.add(key)
        edge = {
            "source": source, "target": target, "relationship_type": relationship,
            "evidence_ref": reference, "claim_status": "ASSERTED",
            "verification_status": "NOT_TESTED", "source_authenticated": False,
        }
        edge["edge_id"] = _canonical_digest(edge)
        edges.append(edge)

    ordered_nodes = [nodes[name] for name in sorted(nodes, key=str.casefold)]
    edges.sort(key=lambda item: (item["source"].casefold(), item["target"].casefold(), item["relationship_type"], item["edge_id"]))
    payload = {
        "schema_version": "1.0.0", "mode": "PLAN_ONLY",
        "status": "GRAPH_BUILT_FOR_REVIEW", "public_lane_only": True,
        "nodes": ordered_nodes, "edges": edges,
        "summary": {
            "repositories": len(ordered_nodes),
            "evidence_claims": sum(len(node["claims"]) for node in ordered_nodes),
            "relationship_assertions": len(edges), "verified_dependencies": 0,
        },
        "policy": {
            "status_promotion": False, "source_authentication": False,
            "dependency_resolution": False, "network_access": False,
            "github_api_access": False, "repository_writes": False,
            "workflow_dispatch": False, "deployment": False,
        },
    }
    payload["graph_fingerprint"] = {
        "algorithm": "SHA-256", "digest": _canonical_digest(payload),
        "authenticity_proof": False,
    }
    return payload
