"""Deterministic bounded GUP plan compiler.

This compiler composes the existing offline GUP planner. It accepts only
caller-supplied records and compiles PLAN_ONLY output; it performs no I/O,
network access, GitHub API calls, scheduling, or repository writes.

The planner's VERIFIED and ALLOWLISTED fields remain caller assertions. This
compiler does not independently verify them. Dependency edges are deliberately
not accepted here: they must not be translated from structural provenance
labels into source/runtime-verified claims without a separate evidence policy.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping, Sequence
from typing import Any

from control_plane.gup import MAX_PORTFOLIO_TARGETS, build_gup_plan


COMPILER_VERSION = "1.0.0"
MAX_ACCEPTANCE_CRITERIA = 64
MAX_TASK_TEXT_LENGTH = 2000
MAX_REPOSITORY_RECORDS = MAX_PORTFOLIO_TARGETS
_ALLOWED_TASK_FIELDS = {
    "task_id",
    "objective",
    "scope",
    "acceptance_criteria",
    "mode",
    "write_authorized",
}
_ALLOWED_REPOSITORY_FIELDS = {
    "repository",
    "visibility",
    "eligibility",
    "evidence_status",
}


class GUPPlanCompileError(ValueError):
    """Raised when a caller-supplied plan input fails a compiler gate."""


def _text(value: Any, label: str, maximum: int = MAX_TASK_TEXT_LENGTH) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > maximum:
        raise GUPPlanCompileError(f"{label} must be a non-empty bounded string")
    return value.strip()


def _exact_fields(
    record: Mapping[str, Any],
    allowed: set[str],
    required: set[str],
    label: str,
) -> None:
    keys = set(record)
    if required - keys:
        raise GUPPlanCompileError(f"{label} is missing required fields")
    if keys - allowed:
        raise GUPPlanCompileError(f"{label} contains unsupported fields")


def compile_gup_plan(
    *,
    task: Mapping[str, Any],
    repositories: Sequence[Mapping[str, Any]],
    dependencies: Sequence[Mapping[str, Any]] = (),
) -> dict[str, Any]:
    """Compile bounded caller assertions into a stable, read-only GUP plan.

    The compiler is fail-closed and all-or-nothing. The existing GUP planner
    remains the source of plan structure and partition assignment. This wrapper
    adds strict input-shape limits, rejects all dependency edges until the
    dependency provenance model is explicitly reconciled with GUP's stronger
    relationship labels, and fingerprints the complete canonical plan.
    """
    if not isinstance(task, Mapping):
        raise GUPPlanCompileError("task must be an object")
    _exact_fields(
        task,
        _ALLOWED_TASK_FIELDS,
        {"task_id", "objective", "scope", "acceptance_criteria"},
        "task",
    )

    normalized_task = {
        "task_id": _text(task["task_id"], "task_id", 128),
        "objective": _text(task["objective"], "objective"),
        "scope": _text(task["scope"], "scope"),
        "acceptance_criteria": task["acceptance_criteria"],
        "mode": task.get("mode", "PLAN_ONLY"),
        "write_authorized": task.get("write_authorized", False),
    }
    criteria = normalized_task["acceptance_criteria"]
    if (
        not isinstance(criteria, list)
        or not criteria
        or len(criteria) > MAX_ACCEPTANCE_CRITERIA
    ):
        raise GUPPlanCompileError("acceptance_criteria must be a bounded non-empty list")
    normalized_task["acceptance_criteria"] = [
        _text(item, f"acceptance_criteria[{index}]", 500)
        for index, item in enumerate(criteria)
    ]
    if normalized_task["mode"] != "PLAN_ONLY":
        raise GUPPlanCompileError("only PLAN_ONLY compilation is supported")
    if normalized_task["write_authorized"] is not False:
        raise GUPPlanCompileError("write authorization is forbidden")

    if isinstance(repositories, (str, bytes)) or not isinstance(repositories, Sequence):
        raise GUPPlanCompileError("repositories must be a sequence")
    if not repositories or len(repositories) > MAX_REPOSITORY_RECORDS:
        raise GUPPlanCompileError("repository input must contain 1..256 records")

    normalized_repositories: list[dict[str, str]] = []
    for index, record in enumerate(repositories):
        if not isinstance(record, Mapping):
            raise GUPPlanCompileError(f"repositories[{index}] must be an object")
        _exact_fields(
            record,
            _ALLOWED_REPOSITORY_FIELDS,
            _ALLOWED_REPOSITORY_FIELDS,
            f"repositories[{index}]",
        )
        normalized_repositories.append(
            {
                "repository": _text(record["repository"], f"repositories[{index}].repository", 255),
                "visibility": record["visibility"],
                "eligibility": record["eligibility"],
                "evidence_status": record["evidence_status"],
            }
        )

    if isinstance(dependencies, (str, bytes)) or not isinstance(dependencies, Sequence):
        raise GUPPlanCompileError("dependencies must be a sequence")
    if dependencies:
        raise GUPPlanCompileError(
            "dependency edges are blocked until C-04 provenance semantics are reconciled "
            "with GUP source/runtime-verified relationship labels"
        )

    try:
        plan = build_gup_plan(
            normalized_task,
            normalized_repositories,
            dependencies=[],
        )
    except (TypeError, ValueError) as exc:
        raise GUPPlanCompileError("GUP planner rejected supplied task or repository assertions") from exc

    canonical_plan = json.dumps(
        plan,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    plan_digest = hashlib.sha256(canonical_plan).hexdigest()

    return {
        "compiler_version": COMPILER_VERSION,
        "decision": "COMPILED_FOR_PLAN_ONLY",
        "plan_digest_sha256": plan_digest,
        "plan": plan,
        "evidence_limits": [
            "Repository visibility, allowlist membership, and VERIFIED evidence status are caller assertions.",
            "No repository metadata, evidence locator, or source digest is fetched or independently authenticated.",
            "Dependency edges are intentionally rejected until C-04 provenance semantics are reconciled with GUP relationship labels.",
            "MT-01 through MT-19 are logical planning partitions, not physical GPUs or deployed workers.",
            "A compiled plan is not execution approval, runtime readiness, or deployment evidence.",
        ],
        "execution": {
            "mode": "PLAN_ONLY",
            "network_access": False,
            "github_api_access": False,
            "scheduler_activation": False,
            "branch_creation": False,
            "commit_creation": False,
            "pull_request_creation": False,
            "workflow_dispatch": False,
            "cross_repository_writes": False,
            "auto_merge": False,
            "deployment": False,
        },
    }
