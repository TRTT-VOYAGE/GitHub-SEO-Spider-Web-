"""Offline digest binding for supplied public dependency evidence payloads."""
from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping
from typing import Any

from control_plane.evidence_integrity import EvidenceDigestError, verify_sha256_payload

_REPOSITORY = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_RELATIONSHIPS = {
    "DOCUMENTED_REFERENCE", "SOURCE_DEPENDENCY_ASSERTION",
    "RUNTIME_DEPENDENCY_ASSERTION", "API_DEPENDENCY_ASSERTION",
    "DATA_DEPENDENCY_ASSERTION", "DEPLOYMENT_DEPENDENCY_ASSERTION",
}
_MAX_DEPENDENCIES = 1000


class DependencyEvidenceError(ValueError):
    """Raised when a dependency evidence batch violates its input contract."""


def _validate_reference(value: Any) -> str:
    if not isinstance(value, str) or not value.startswith("source:"):
        raise DependencyEvidenceError("evidence_ref must use source:<relative-path>")
    path = value[len("source:"):]
    if (
        not path or path.startswith("/") or "\\" in path
        or any(part in {"", ".", ".."} for part in path.split("/"))
        or any(ch.isspace() or ord(ch) < 32 for ch in path)
    ):
        raise DependencyEvidenceError("evidence_ref must contain a normalized source-relative path")
    return path


def verify_dependency_evidence_batch(
    dependencies: list[Mapping[str, Any]],
    payloads: Mapping[str, bytes | str],
) -> dict[str, Any]:
    """Compare caller-supplied payload bytes to declared dependency digests.

    A digest match establishes byte integrity against a caller-supplied digest
    only. It does not authenticate the source or prove the asserted relationship.
    """
    if not isinstance(dependencies, list) or not dependencies:
        raise DependencyEvidenceError("dependencies must be a non-empty list")
    if len(dependencies) > _MAX_DEPENDENCIES:
        raise DependencyEvidenceError(f"dependencies cannot exceed {_MAX_DEPENDENCIES} entries")
    if not isinstance(payloads, Mapping):
        raise DependencyEvidenceError("payloads must be a mapping keyed by evidence_ref")

    seen: set[tuple[str, str, str, str]] = set()
    results: list[dict[str, Any]] = []
    for index, item in enumerate(dependencies):
        if not isinstance(item, Mapping):
            raise DependencyEvidenceError(f"dependencies[{index}] must be an object")
        expected_fields = {"source", "target", "relationship_type", "evidence_ref", "expected_sha256"}
        if set(item) != expected_fields:
            raise DependencyEvidenceError(f"dependencies[{index}] must contain exactly {sorted(expected_fields)}")
        source, target = item["source"], item["target"]
        if not isinstance(source, str) or _REPOSITORY.fullmatch(source) is None:
            raise DependencyEvidenceError(f"dependencies[{index}].source must be owner/name")
        if not isinstance(target, str) or _REPOSITORY.fullmatch(target) is None:
            raise DependencyEvidenceError(f"dependencies[{index}].target must be owner/name")
        if source.casefold() == target.casefold():
            raise DependencyEvidenceError("dependency source and target must be different repositories")
        relationship = item["relationship_type"]
        if not isinstance(relationship, str) or relationship not in _RELATIONSHIPS:
            raise DependencyEvidenceError("unsupported relationship_type")
        reference = item["evidence_ref"]
        _validate_reference(reference)
        digest = item["expected_sha256"]
        if not isinstance(digest, str) or _SHA256.fullmatch(digest) is None:
            raise DependencyEvidenceError("expected_sha256 must be a lowercase SHA-256 digest")
        key = (source.casefold(), target.casefold(), relationship, reference)
        if key in seen:
            raise DependencyEvidenceError(f"duplicate dependency assertion: {source} -> {target}")
        seen.add(key)

        if reference not in payloads:
            integrity = {"state": "PAYLOAD_NOT_SUPPLIED", "integrity_verified": False}
        else:
            try:
                checked = verify_sha256_payload(payloads[reference], digest)
            except EvidenceDigestError as exc:
                raise DependencyEvidenceError(f"dependencies[{index}] payload is invalid: {exc}") from exc
            integrity = {
                "state": "DIGEST_MATCH" if checked["result"] == "MATCH" else "DIGEST_MISMATCH",
                "integrity_verified": checked["integrity_verified"],
                "actual_sha256": checked["actual_sha256"],
                "payload_bytes": checked["payload_bytes"],
            }
        results.append({
            "source": source, "target": target, "relationship_type": relationship,
            "evidence_ref": reference, "expected_sha256": digest,
            "claim_status": "ASSERTED", "evidence_integrity": integrity,
            "relationship_verified": False, "source_authenticated": False,
        })

    results.sort(key=lambda row: (
        row["source"].casefold(), row["target"].casefold(),
        row["relationship_type"], row["evidence_ref"],
    ))
    matched = sum(row["evidence_integrity"]["state"] == "DIGEST_MATCH" for row in results)
    mismatched = sum(row["evidence_integrity"]["state"] == "DIGEST_MISMATCH" for row in results)
    missing = sum(row["evidence_integrity"]["state"] == "PAYLOAD_NOT_SUPPLIED" for row in results)
    if mismatched:
        status = "INTEGRITY_MISMATCH"
    elif missing:
        status = "EVIDENCE_INCOMPLETE"
    else:
        status = "DIGESTS_MATCH_RELATIONSHIPS_UNVERIFIED"
    output = {
        "schema_version": "1.0.0", "mode": "OFFLINE",
        "status": status, "public_lane_only": True,
        "summary": {
            "dependencies_received": len(results), "digest_matches": matched,
            "digest_mismatches": mismatched, "payloads_missing": missing,
            "relationships_verified": 0,
        },
        "dependencies": results,
        "policy": {
            "relationship_verification": False, "source_authentication": False,
            "network_access": False, "github_api_access": False,
            "repository_writes": False, "workflow_dispatch": False,
            "status_promotion": False, "deployment": False,
        },
    }
    canonical = json.dumps(output, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    output["fingerprint"] = {
        "algorithm": "SHA-256", "digest": hashlib.sha256(canonical).hexdigest(),
        "authenticity_proof": False,
    }
    return output
