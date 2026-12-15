"""Deterministic, plan-only partitioning for the Spider Web Master Triggers.

This module plans verified repository targets. It does not call GitHub, create
branches, open pull requests, or execute workflows.
"""
from __future__ import annotations

import re
from typing import Any, Iterable

MASTER_TRIGGER_IDS = tuple(f"MT-{index:02d}" for index in range(20))
WORKER_TRIGGER_IDS = MASTER_TRIGGER_IDS[1:]
MAX_REPOSITORY_TARGETS = 104
_REPOSITORY_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


def build_partition_plan(repositories: Iterable[dict[str, Any]]) -> dict[str, Any]:
    """Build a stable 20-trigger plan from a fully verified allowlist.

    Every input record must contain:
      - repository: canonical owner/name
      - eligibility: ALLOWLISTED
      - evidence_status: VERIFIED

    MT-00 is the coordinator and receives no repository targets. Eligible
    repositories are sorted and split as evenly as possible across MT-01..19.
    The returned document conforms to master-trigger-registry.schema.json.
    """
    records = list(repositories)
    if len(records) > MAX_REPOSITORY_TARGETS:
        raise ValueError(f"target count exceeds the configured maximum of {MAX_REPOSITORY_TARGETS}")

    normalized: list[dict[str, str]] = []
    seen: set[str] = set()

    for index, record in enumerate(records):
        if not isinstance(record, dict):
            raise ValueError(f"repository record {index} must be an object")

        repository = record.get("repository")
        eligibility = record.get("eligibility")
        evidence_status = record.get("evidence_status")

        if not isinstance(repository, str) or not _REPOSITORY_RE.fullmatch(repository):
            raise ValueError(f"repository record {index} must use canonical owner/name")
        if repository in seen:
            raise ValueError(f"duplicate repository target: {repository}")
        seen.add(repository)

        if eligibility != "ALLOWLISTED":
            raise ValueError(f"{repository} is not allowlisted; planning fails closed")
        if evidence_status != "VERIFIED":
            raise ValueError(f"{repository} lacks VERIFIED evidence; planning fails closed")

        normalized.append({
            "repository": repository,
            "eligibility": "ALLOWLISTED",
            "evidence_status": "VERIFIED",
        })

    normalized.sort(key=lambda item: item["repository"].casefold())

    triggers: list[dict[str, Any]] = [{
        "trigger_id": "MT-00",
        "status": "PLANNED",
        "repository_targets": [],
    }]

    count = len(normalized)
    base_size, remainder = divmod(count, len(WORKER_TRIGGER_IDS))
    cursor = 0

    for worker_index, trigger_id in enumerate(WORKER_TRIGGER_IDS):
        bucket_size = base_size + (1 if worker_index < remainder else 0)
        bucket = normalized[cursor:cursor + bucket_size]
        cursor += bucket_size
        triggers.append({
            "trigger_id": trigger_id,
            "status": "PLANNED",
            "repository_targets": bucket,
        })

    if cursor != count:
        raise AssertionError("partition planner did not account for every target")

    return {
        "schema_version": "1.0.0",
        "mode": "PLAN_ONLY",
        "target_count": count,
        "inventory_status": "VERIFIED",
        "master_triggers": triggers,
        "execution_policy": {
            "default_mode": "PLAN_ONLY",
            "owner_approval_required": True,
            "auto_merge": False,
            "default_branch_writes": False,
            "branch_deletion": False,
        },
    }
