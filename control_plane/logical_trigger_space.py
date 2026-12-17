"""Sparse, deterministic addressing for a one-billion logical Trigger space.

This module defines an address space and lazy iterator. It does not create
one billion records, dispatch work, call GitHub, or execute automations.
"""
from __future__ import annotations

from collections.abc import Iterator
from typing import Any

LOGICAL_TRIGGER_CAPACITY = 1_000_000_000
MASTER_TRIGGER_IDS = tuple(f"MT-{index:02d}" for index in range(20))
COORDINATOR_TRIGGER_ID = MASTER_TRIGGER_IDS[0]
WORKER_TRIGGER_IDS = MASTER_TRIGGER_IDS[1:]


def _require_integer(value: Any, label: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{label} must be an integer")
    return value


def worker_capacities(capacity: int = LOGICAL_TRIGGER_CAPACITY) -> dict[str, int]:
    """Return an even, deterministic capacity split across the 19 workers."""
    capacity = _require_integer(capacity, "capacity")
    if capacity < 0:
        raise ValueError("capacity cannot be negative")
    base, remainder = divmod(capacity, len(WORKER_TRIGGER_IDS))
    return {
        trigger_id: base + (1 if index < remainder else 0)
        for index, trigger_id in enumerate(WORKER_TRIGGER_IDS)
    }


def capacity_manifest() -> dict[str, Any]:
    """Describe the billion-slot address space without materializing its slots."""
    capacities = worker_capacities()
    return {
        "schema_version": "1.0.0",
        "mode": "ADDRESS_SPACE_ONLY",
        "logical_trigger_capacity": LOGICAL_TRIGGER_CAPACITY,
        "materialized_record_count": 0,
        "master_trigger_count": len(MASTER_TRIGGER_IDS),
        "coordinator": {
            "trigger_id": COORDINATOR_TRIGGER_ID,
            "worker_capacity": 0,
        },
        "workers": [
            {"trigger_id": trigger_id, "logical_trigger_capacity": count}
            for trigger_id, count in capacities.items()
        ],
        "execution_policy": {
            "dispatch_enabled": False,
            "github_writes_enabled": False,
            "auto_merge": False,
            "owner_approval_required": True,
        },
    }


def resolve_ordinal(ordinal: int) -> dict[str, Any]:
    """Resolve a 1-based global ordinal to its stable hierarchical address."""
    ordinal = _require_integer(ordinal, "ordinal")
    if not 1 <= ordinal <= LOGICAL_TRIGGER_CAPACITY:
        raise ValueError(
            f"ordinal must be between 1 and {LOGICAL_TRIGGER_CAPACITY}"
        )

    capacities = worker_capacities()
    remaining = ordinal
    for trigger_id, count in capacities.items():
        if remaining <= count:
            return {
                "logical_trigger_id": f"LT-{ordinal:010d}",
                "master_trigger_id": trigger_id,
                "worker_local_index": remaining,
                "worker_local_capacity": count,
            }
        remaining -= count

    raise AssertionError("ordinal was not assigned to a worker")


def resolve_address(master_trigger_id: str, worker_local_index: int) -> int:
    """Resolve a worker-local address back to its 1-based global ordinal."""
    if master_trigger_id not in WORKER_TRIGGER_IDS:
        raise ValueError("master_trigger_id must be one of MT-01 through MT-19")
    worker_local_index = _require_integer(worker_local_index, "worker_local_index")
    capacities = worker_capacities()
    limit = capacities[master_trigger_id]
    if not 1 <= worker_local_index <= limit:
        raise ValueError(
            f"worker_local_index must be between 1 and {limit} for {master_trigger_id}"
        )

    offset = sum(
        capacities[trigger_id]
        for trigger_id in WORKER_TRIGGER_IDS
        if WORKER_TRIGGER_IDS.index(trigger_id) < WORKER_TRIGGER_IDS.index(master_trigger_id)
    )
    return offset + worker_local_index


def iter_trigger_addresses(start: int = 1, end: int = 100) -> Iterator[dict[str, Any]]:
    """Yield an inclusive ordinal range lazily; never build a billion-item list."""
    start = _require_integer(start, "start")
    end = _require_integer(end, "end")
    if not 1 <= start <= LOGICAL_TRIGGER_CAPACITY:
        raise ValueError("start is outside the logical Trigger address space")
    if not start <= end <= LOGICAL_TRIGGER_CAPACITY:
        raise ValueError("end must be >= start and within the logical Trigger address space")
    for ordinal in range(start, end + 1):
        yield resolve_ordinal(ordinal)
