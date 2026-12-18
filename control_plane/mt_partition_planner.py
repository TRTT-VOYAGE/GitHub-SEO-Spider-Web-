"""Deterministic capacity-bounded logical MT partition planner.

Consumes a C-05 compiled PLAN_ONLY envelope and assigns its eligible public
work records to logical MT-01..MT-19 partitions. It performs no I/O, network,
GitHub API, scheduler, worker, GPU, or repository operation.

Partition identifiers are planning labels only. Capacity is a record-count
bound for a plan, not compute capacity or physical infrastructure evidence.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping
from typing import Any


PLANNER_VERSION = "1.0.0"
PARTITION_IDS = tuple(f"MT-{index:02d}" for index in range(1, 20))
MAX_PORTFOLIO_RECORDS = 256
DEFAULT_PARTITION_CAPACITY = 14
MAX_PARTITION_CAPACITY = 14
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_TASK_FIELDS = {
    "task_key",
    "repository",
    "visibility",
    "status",
    "master_trigger_id",
    "required_roles",
    "implementation_role",
    "implementation_status",
}


class MTPartitionPlanError(ValueError):
    """Raised when a compiled plan cannot be safely partitioned."""


def _bounded_capacity(value: Any) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise MTPartitionPlanError("partition_capacity must be an integer")
    if value < 1 or value > MAX_PARTITION_CAPACITY:
        raise MTPartitionPlanError(
            f"partition_capacity must be between 1 and {MAX_PARTITION_CAPACITY}"
        )
    return value


def _validate_compiled_plan(compiled: Any) -> tuple[Mapping[str, Any], list[Mapping[str, Any]], str]:
    if not isinstance(compiled, Mapping):
        raise MTPartitionPlanError("compiled plan envelope must be an object")
    if compiled.get("decision") != "COMPILED_FOR_PLAN_ONLY":
        raise MTPartitionPlanError("input must be a C-05 COMPILED_FOR_PLAN_ONLY envelope")

    source_digest = compiled.get("plan_digest_sha256")
    if not isinstance(source_digest, str) or _SHA256.fullmatch(source_digest) is None:
        raise MTPartitionPlanError("compiled plan must include a lowercase SHA-256 digest")

    plan = compiled.get("plan")
    if not isinstance(plan, Mapping):
        raise MTPartitionPlanError("compiled envelope must contain a plan object")
    if plan.get("mode") != "PLAN_ONLY" or plan.get("status") != "PLAN_READY":
        raise MTPartitionPlanError("source plan must be PLAN_ONLY and PLAN_READY")

    execution_policy = plan.get("execution_policy")
    if not isinstance(execution_policy, Mapping):
        raise MTPartitionPlanError("source plan must include execution_policy")
    forbidden_flags = (
        "network_access",
        "github_api_access",
        "branch_creation",
        "commit_creation",
        "pull_request_creation",
        "workflow_dispatch",
        "cross_repository_writes",
        "auto_merge",
        "deployment",
    )
    if any(execution_policy.get(flag) is not False for flag in forbidden_flags):
        raise MTPartitionPlanError("source plan contains a missing or enabled side-effect capability")

    records = plan.get("public_tasks")
    if not isinstance(records, list) or len(records) > MAX_PORTFOLIO_RECORDS:
        raise MTPartitionPlanError("public_tasks must be a list of at most 256 records")
    if not records:
        raise MTPartitionPlanError("no eligible public work records were supplied")

    return plan, records, source_digest


def plan_mt_partitions(
    compiled_plan: Mapping[str, Any],
    *,
    partition_capacity: int = DEFAULT_PARTITION_CAPACITY,
) -> dict[str, Any]:
    """Assign compiled public work records to balanced, bounded logical MT slots.

    Records retain their input order, which is the C-05 planner's deterministic
    dependency order when no dependency edges are supplied. The function rejects
    untrusted/ineligible records and fails the whole request if total capacity
    is insufficient. It does not infer or verify physical compute resources.
    """
    capacity = _bounded_capacity(partition_capacity)
    plan, records, source_digest = _validate_compiled_plan(compiled_plan)

    if len(records) > len(PARTITION_IDS) * capacity:
        raise MTPartitionPlanError("eligible work exceeds total logical partition capacity")

    normalized: list[dict[str, Any]] = []
    seen_keys: set[str] = set()
    seen_repositories: set[str] = set()

    for index, record in enumerate(records):
        if not isinstance(record, Mapping) or set(record) != _TASK_FIELDS:
            raise MTPartitionPlanError(f"public_tasks[{index}] has missing or unsupported fields")

        task_key = record.get("task_key")
        repository = record.get("repository")
        if not isinstance(task_key, str) or not task_key.strip() or len(task_key) > 512:
            raise MTPartitionPlanError(f"public_tasks[{index}].task_key is invalid")
        if not isinstance(repository, str) or not re.fullmatch(
            r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository
        ):
            raise MTPartitionPlanError(f"public_tasks[{index}].repository is not canonical owner/name")

        key = task_key.strip()
        repo_key = repository.casefold()
        if key in seen_keys or repo_key in seen_repositories:
            raise MTPartitionPlanError("duplicate task_key or repository record")
        seen_keys.add(key)
        seen_repositories.add(repo_key)

        if record.get("visibility") != "PUBLIC":
            raise MTPartitionPlanError("only PUBLIC records can enter logical MT partitions")
        if record.get("status") != "PLANNED_READ_ONLY":
            raise MTPartitionPlanError("only PLANNED_READ_ONLY records can enter logical MT partitions")
        if record.get("implementation_role") != "GUP-05":
            raise MTPartitionPlanError("implementation role must remain GUP-05")
        if record.get("implementation_status") != "WAITING_FOR_OWNER":
            raise MTPartitionPlanError("implementation must remain WAITING_FOR_OWNER")

        roles = record.get("required_roles")
        if (
            not isinstance(roles, list)
            or not roles
            or any(not isinstance(role, str) or not re.fullmatch(r"GUP-0[0-8]", role) for role in roles)
            or len(set(roles)) != len(roles)
        ):
            raise MTPartitionPlanError(f"public_tasks[{index}].required_roles is invalid")

        prior_partition = record.get("master_trigger_id")
        if prior_partition not in PARTITION_IDS:
            raise MTPartitionPlanError(f"public_tasks[{index}] has an unknown logical MT identifier")

        normalized.append(
            {
                "task_key": key,
                "repository": repository,
                "visibility": "PUBLIC",
                "status": "PLANNED_READ_ONLY",
                "required_roles": list(roles),
                "implementation_role": "GUP-05",
                "implementation_status": "WAITING_FOR_OWNER",
            }
        )

    base, remainder = divmod(len(normalized), len(PARTITION_IDS))
    assignments: list[dict[str, Any]] = []
    cursor = 0
    for index, partition_id in enumerate(PARTITION_IDS):
        take = base + (1 if index < remainder else 0)
        bucket = normalized[cursor : cursor + take]
        cursor += take
        assignments.append(
            {
                "partition_id": partition_id,
                "kind": "LOGICAL_PLANNING_PARTITION",
                "status": "PLANNED",
                "capacity_records": capacity,
                "assigned_records": len(bucket),
                "remaining_capacity": capacity - len(bucket),
                "tasks": bucket,
            }
        )

    if cursor != len(normalized):
        raise MTPartitionPlanError("internal partition allocation did not account for every record")

    canonical = {
        "planner_version": PLANNER_VERSION,
        "source_plan_digest_sha256": source_digest,
        "partition_capacity_records": capacity,
        "partitions": assignments,
        "summary": {
            "eligible_public_records": len(normalized),
            "assigned_records": sum(item["assigned_records"] for item in assignments),
            "logical_partitions": len(PARTITION_IDS),
            "empty_partitions": sum(item["assigned_records"] == 0 for item in assignments),
            "physical_gpu_count": None,
        },
        "execution": {
            "mode": "PLAN_ONLY",
            "partition_activation": False,
            "worker_start": False,
            "gpu_allocation": False,
            "network_access": False,
            "github_api_access": False,
            "repository_writes": False,
            "deployment": False,
        },
        "limitations": [
            "MT-01 through MT-19 are logical planning partitions, not physical GPUs or deployed workers.",
            "Capacity counts planned public records only; it is not CPU, memory, GPU, time, or throughput capacity.",
            "Source visibility, allowlist membership, and evidence status remain caller assertions inherited from C-05.",
            "No worker is started and no task is executed or dispatched.",
        ],
    }
    digest = hashlib.sha256(
        json.dumps(canonical, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    ).hexdigest()
    return {**canonical, "partition_plan_digest_sha256": digest}
