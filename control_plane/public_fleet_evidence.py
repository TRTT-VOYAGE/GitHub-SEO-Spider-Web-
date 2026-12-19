"""Adapt a public fleet registry snapshot into DISCOVERED evidence records.

This is a deterministic, offline adapter. It records that a public registry
snapshot contains a repository entry; it does not independently verify the
repository or promote any claim beyond DISCOVERED.
"""
from __future__ import annotations

import re
from collections.abc import Mapping
from datetime import date
from typing import Any


_REPOSITORY = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
_MAX_NODES = 1000


class PublicFleetEvidenceError(ValueError):
    """Raised when a public fleet snapshot cannot be safely adapted."""


def build_public_fleet_evidence_records(
    registry: Mapping[str, Any],
) -> list[dict[str, Any]]:
    """Build deterministic T-14-compatible evidence records from a snapshot.

    The registry itself is the read-back source. Each record therefore makes
    only a DISCOVERED claim about an entry in that snapshot. In particular,
    public visibility, repository identity, fork status and runtime are not
    independently re-queried or authenticated by this adapter.
    """
    if not isinstance(registry, Mapping):
        raise PublicFleetEvidenceError("registry must be a mapping")
    if registry.get("scope") != "public_repositories_only":
        raise PublicFleetEvidenceError("only public_repositories_only registries are accepted")
    if registry.get("mode") != "registry_only":
        raise PublicFleetEvidenceError("registry mode must be registry_only")
    governance = registry.get("governance")
    if not isinstance(governance, Mapping) or governance.get("public_scope_only") is not True:
        raise PublicFleetEvidenceError("registry must explicitly declare public_scope_only")
    if governance.get("live_claims_from_configuration") is not False:
        raise PublicFleetEvidenceError("registry must forbid live claims from configuration")

    registry_id = registry.get("registry_id")
    owner = registry.get("owner")
    observed_on = registry.get("observed_on")
    if not isinstance(registry_id, str) or not registry_id.strip():
        raise PublicFleetEvidenceError("registry_id must be a non-empty string")
    if not isinstance(owner, str) or not owner.strip():
        raise PublicFleetEvidenceError("owner must be a non-empty string")
    if not isinstance(observed_on, str):
        raise PublicFleetEvidenceError("observed_on must be an ISO date")
    try:
        observed_at = date.fromisoformat(observed_on).isoformat() + "T00:00:00Z"
    except ValueError as exc:
        raise PublicFleetEvidenceError("observed_on must be an ISO date") from exc

    nodes = registry.get("nodes")
    if not isinstance(nodes, list) or not nodes:
        raise PublicFleetEvidenceError("nodes must be a non-empty list")
    if len(nodes) > _MAX_NODES:
        raise PublicFleetEvidenceError(f"nodes cannot exceed {_MAX_NODES} entries")

    summary = registry.get("summary")
    if not isinstance(summary, Mapping):
        raise PublicFleetEvidenceError("summary must be an object")
    if summary.get("public_repositories_registered") != len(nodes):
        raise PublicFleetEvidenceError("summary count must equal the number of registry nodes")

    seen_repositories: set[str] = set()
    seen_ids: set[int] = set()
    records: list[dict[str, Any]] = []

    for index, node in enumerate(nodes):
        if not isinstance(node, Mapping):
            raise PublicFleetEvidenceError(f"nodes[{index}] must be an object")
        repository = node.get("repository")
        repository_id = node.get("repository_id")
        if not isinstance(repository, str) or _REPOSITORY.fullmatch(repository) is None:
            raise PublicFleetEvidenceError(f"nodes[{index}].repository must be owner/name")
        if repository.split("/", 1)[0].casefold() != owner.casefold():
            raise PublicFleetEvidenceError(f"nodes[{index}].repository owner does not match registry owner")
        if isinstance(repository_id, bool) or not isinstance(repository_id, int) or repository_id <= 0:
            raise PublicFleetEvidenceError(f"nodes[{index}].repository_id must be a positive integer")
        if repository.casefold() in seen_repositories:
            raise PublicFleetEvidenceError(f"duplicate repository: {repository}")
        if repository_id in seen_ids:
            raise PublicFleetEvidenceError(f"duplicate repository_id: {repository_id}")
        seen_repositories.add(repository.casefold())
        seen_ids.add(repository_id)

        if node.get("visibility") != "public":
            raise PublicFleetEvidenceError(f"nodes[{index}] is outside the public evidence lane")
        if node.get("fork_status") != "NOT_FORK":
            raise PublicFleetEvidenceError(f"nodes[{index}] must be explicitly classified NOT_FORK")
        if node.get("repository_origin_status") != "NON_FORK_REPOSITORY":
            raise PublicFleetEvidenceError(f"nodes[{index}] origin status is inconsistent")
        if not isinstance(node.get("default_branch"), str) or not node["default_branch"].strip():
            raise PublicFleetEvidenceError(f"nodes[{index}].default_branch must be non-empty")
        if not isinstance(node.get("archived"), bool):
            raise PublicFleetEvidenceError(f"nodes[{index}].archived must be boolean")

        records.append({
            "schema_version": "1.0.0",
            "evidence_id": f"FLEET-{repository_id}-DISCOVERED",
            "repository": repository,
            "visibility": "PUBLIC",
            "claim_type": "REPOSITORY_IDENTITY",
            "status": "DISCOVERED",
            "source": {
                "kind": "GITHUB_CONTENT_READBACK",
                "locator": f"config/public_repository_fleet.json#nodes/{index}",
                "observed_at": observed_at,
                "sha256": None,
            },
            "verification": {
                "method": "NONE",
                "outcome": "NOT_TESTED",
                "verifier": None,
                "verified_at": None,
                "artifact_sha256": None,
            },
        })

    records.sort(key=lambda item: item["repository"].casefold())
    return records
