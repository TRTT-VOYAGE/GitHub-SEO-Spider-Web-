"""Offline dependency graph and provenance-assertion validator.

This module validates caller-supplied graph declarations and evidence pointers.
It performs no network, GitHub API, filesystem, or repository operations.
A structurally valid provenance label is still a caller assertion, not
independent verification of the referenced source or dependency claim.
"""

from __future__ import annotations

import heapq
import re
from collections import defaultdict
from collections.abc import Mapping, Sequence
from typing import Any


VALIDATOR_VERSION = "1.0.0"
MAX_NODES = 256
MAX_EDGES = 1024
MAX_EVIDENCE = 1024
_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_PROVENANCE = {
    "LOCAL_SOURCE_REFERENCE",
    "PUBLIC_URL_REFERENCE",
    "CALLER_ASSERTION",
    "NOT_VERIFIED",
}
_RELATIONSHIPS = {"REQUIRES", "EXTENDS", "REFERENCES", "BLOCKED_BY"}


class DependencyValidationError(ValueError):
    """Raised when graph input is malformed or fails a validation gate."""


def _identifier(value: Any, label: str) -> str:
    if not isinstance(value, str) or _ID.fullmatch(value) is None:
        raise DependencyValidationError(f"{label} must be a bounded canonical identifier")
    return value


def _sequence(value: Any, label: str, maximum: int) -> Sequence[Any]:
    if isinstance(value, (str, bytes)) or not isinstance(value, Sequence):
        raise DependencyValidationError(f"{label} must be a sequence")
    if len(value) > maximum:
        raise DependencyValidationError(f"{label} exceeds its configured limit")
    return value


def _relative_source_path(value: Any) -> str:
    if not isinstance(value, str) or not value or value != value.strip():
        raise DependencyValidationError("LOCAL_SOURCE_REFERENCE requires a non-empty source path")
    if value.startswith("/") or "\\" in value or any(part in {"", ".", ".."} for part in value.split("/")):
        raise DependencyValidationError("local source path must be normalized and repository-relative")
    return value


def _validate_evidence(records: Sequence[Any]) -> dict[str, dict[str, str]]:
    evidence_by_id: dict[str, dict[str, str]] = {}
    for index, record in enumerate(records):
        if not isinstance(record, Mapping):
            raise DependencyValidationError(f"evidence[{index}] must be an object")
        if set(record) != {"evidence_id", "provenance", "locator", "digest_sha256"}:
            raise DependencyValidationError(f"evidence[{index}] has missing or unsupported fields")

        evidence_id = _identifier(record["evidence_id"], f"evidence[{index}].evidence_id")
        if evidence_id in evidence_by_id:
            raise DependencyValidationError("duplicate evidence identifier")
        provenance = record["provenance"]
        if provenance not in _PROVENANCE:
            raise DependencyValidationError(f"evidence[{index}] has an unsupported provenance label")

        locator = record["locator"]
        if not isinstance(locator, str) or not locator or locator != locator.strip():
            raise DependencyValidationError(f"evidence[{index}].locator must be a non-empty string")
        if len(locator) > 1024 or any(ord(char) < 32 for char in locator):
            raise DependencyValidationError(f"evidence[{index}].locator is malformed")

        digest = record["digest_sha256"]
        if digest is not None and (
            not isinstance(digest, str) or _SHA256.fullmatch(digest) is None
        ):
            raise DependencyValidationError(f"evidence[{index}].digest_sha256 must be null or lowercase SHA-256")

        if provenance == "LOCAL_SOURCE_REFERENCE":
            _relative_source_path(locator)
        elif provenance == "PUBLIC_URL_REFERENCE":
            if not locator.startswith("https://") or len(locator) <= len("https://"):
                raise DependencyValidationError("public URL evidence must use an https:// locator")
        elif provenance in {"CALLER_ASSERTION", "NOT_VERIFIED"} and digest is not None:
            raise DependencyValidationError(
                "unverified provenance cannot carry a digest presented as verified evidence"
            )

        evidence_by_id[evidence_id] = {
            "provenance": provenance,
            "locator": locator,
            "digest_sha256": digest or "",
        }
    return evidence_by_id


def validate_dependency_graph(
    *,
    nodes: Sequence[str],
    edges: Sequence[Mapping[str, Any]],
    evidence: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    """Validate graph structure, evidence references, provenance labels and cycles.

    The function is deterministic and all-or-nothing. It never fetches evidence.
    Only LOCAL_SOURCE_REFERENCE records can support a dependency declaration
    structurally; even then the source and claim remain caller-supplied and
    independently unverified. External URLs, caller assertions and NOT_VERIFIED
    evidence are reported as unsupported for dependency authorization.
    """
    node_values = _sequence(nodes, "nodes", MAX_NODES)
    edge_values = _sequence(edges, "edges", MAX_EDGES)
    evidence_values = _sequence(evidence, "evidence", MAX_EVIDENCE)

    if not node_values:
        raise DependencyValidationError("at least one graph node is required")

    normalized_nodes: list[str] = []
    node_set: set[str] = set()
    for index, value in enumerate(node_values):
        node = _identifier(value, f"nodes[{index}]")
        if node in node_set:
            raise DependencyValidationError("duplicate graph node")
        node_set.add(node)
        normalized_nodes.append(node)

    evidence_by_id = _validate_evidence(evidence_values)
    normalized_edges: list[dict[str, str]] = []
    seen_edges: set[tuple[str, str, str]] = set()
    adjacency: dict[str, list[str]] = defaultdict(list)
    indegree = {node: 0 for node in node_set}
    unsupported: list[str] = []

    for index, edge in enumerate(edge_values):
        if not isinstance(edge, Mapping):
            raise DependencyValidationError(f"edges[{index}] must be an object")
        if set(edge) != {"from", "to", "relationship", "evidence_ref"}:
            raise DependencyValidationError(f"edges[{index}] has missing or unsupported fields")

        source = _identifier(edge["from"], f"edges[{index}].from")
        target = _identifier(edge["to"], f"edges[{index}].to")
        relationship = edge["relationship"]
        evidence_ref = _identifier(edge["evidence_ref"], f"edges[{index}].evidence_ref")

        if source not in node_set or target not in node_set:
            raise DependencyValidationError(f"edges[{index}] references an unknown node")
        if source == target:
            raise DependencyValidationError(f"edges[{index}] contains a self-cycle")
        if relationship not in _RELATIONSHIPS:
            raise DependencyValidationError(f"edges[{index}] has an unsupported relationship")
        if evidence_ref not in evidence_by_id:
            raise DependencyValidationError(f"edges[{index}] references missing evidence")

        edge_key = (source, target, relationship)
        if edge_key in seen_edges:
            raise DependencyValidationError("duplicate dependency edge")
        seen_edges.add(edge_key)

        provenance = evidence_by_id[evidence_ref]["provenance"]
        if provenance != "LOCAL_SOURCE_REFERENCE":
            unsupported.append(f"edges[{index}]: provenance {provenance} does not support a dependency claim")

        normalized_edges.append(
            {
                "from": source,
                "to": target,
                "relationship": relationship,
                "evidence_ref": evidence_ref,
                "provenance": provenance,
            }
        )
        adjacency[target].append(source)
        indegree[source] += 1

    # Edges mean "source depends on target"; dependencies appear before dependants.
    ready = [node for node, degree in indegree.items() if degree == 0]
    heapq.heapify(ready)
    topological_order: list[str] = []
    while ready:
        current = heapq.heappop(ready)
        topological_order.append(current)
        for dependant in sorted(adjacency[current]):
            indegree[dependant] -= 1
            if indegree[dependant] == 0:
                heapq.heappush(ready, dependant)

    if len(topological_order) != len(node_set):
        raise DependencyValidationError("dependency graph contains a cycle")
    if unsupported:
        raise DependencyValidationError("; ".join(unsupported))

    normalized_edges.sort(
        key=lambda item: (
            item["from"].casefold(),
            item["to"].casefold(),
            item["relationship"],
            item["evidence_ref"],
        )
    )
    return {
        "validator_version": VALIDATOR_VERSION,
        "decision": "STRUCTURE_VALID_FOR_PLAN_ONLY",
        "nodes": sorted(normalized_nodes, key=str.casefold),
        "edges": normalized_edges,
        "topological_order": topological_order,
        "provenance_status": "CALLER_SUPPLIED_NOT_INDEPENDENTLY_VERIFIED",
        "limitations": [
            "Evidence locators and provenance labels are caller supplied; no source is fetched or authenticated.",
            "LOCAL_SOURCE_REFERENCE is a structural label, not proof that the referenced file exists or supports the claim.",
            "A valid graph does not establish runtime, API, data, deployment, or operational dependency.",
            "No network, GitHub API, filesystem, workflow, crawler, or repository-write operation is performed.",
        ],
        "execution": {
            "mode": "PLAN_ONLY",
            "network_execution": False,
            "github_api_calls": False,
            "repository_writes": False,
        },
    }
