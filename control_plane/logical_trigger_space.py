"""Sparse addressing for TheRules' canonical one-million logical Trigger namespace."""
from __future__ import annotations
from collections.abc import Iterator
from typing import Any

LOGICAL_TRIGGER_CAPACITY = 1_000_000
MASTER_TRIGGER_IDS = tuple(f"MT-{i:02d}" for i in range(20))
COORDINATOR_TRIGGER_ID = MASTER_TRIGGER_IDS[0]
WORKER_TRIGGER_IDS = MASTER_TRIGGER_IDS[1:]


def _integer(value: Any, label: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{label} must be an integer")
    return value


def worker_capacities(capacity: int = LOGICAL_TRIGGER_CAPACITY) -> dict[str, int]:
    capacity = _integer(capacity, "capacity")
    if capacity < 0:
        raise ValueError("capacity cannot be negative")
    base, remainder = divmod(capacity, len(WORKER_TRIGGER_IDS))
    return {worker: base + (i < remainder) for i, worker in enumerate(WORKER_TRIGGER_IDS)}


def capacity_manifest() -> dict[str, Any]:
    capacities = worker_capacities()
    return {
        "schema_version": "1.0.0", "mode": "ADDRESS_SPACE_ONLY",
        "logical_trigger_capacity": LOGICAL_TRIGGER_CAPACITY,
        "hierarchy": {"domains": 20, "branches_per_domain": 10, "modules_per_branch": 10, "trigger_slots_per_module": 500},
        "materialized_record_count": 0, "master_trigger_count": 20,
        "coordinator": {"trigger_id": COORDINATOR_TRIGGER_ID, "worker_capacity": 0},
        "workers": [{"trigger_id": k, "logical_trigger_capacity": v} for k, v in capacities.items()],
        "execution_policy": {"dispatch_enabled": False, "github_writes_enabled": False, "auto_merge": False, "owner_approval_required": True}
    }


def resolve_ordinal(ordinal: int) -> dict[str, Any]:
    ordinal = _integer(ordinal, "ordinal")
    if not 1 <= ordinal <= LOGICAL_TRIGGER_CAPACITY:
        raise ValueError(f"ordinal must be between 1 and {LOGICAL_TRIGGER_CAPACITY}")
    remaining = ordinal
    for worker, count in worker_capacities().items():
        if remaining <= count:
            return {"logical_trigger_id": f"LT-{ordinal:010d}", "master_trigger_id": worker, "worker_local_index": remaining, "worker_local_capacity": count}
        remaining -= count
    raise AssertionError("ordinal was not assigned")


def resolve_address(master_trigger_id: str, worker_local_index: int) -> int:
    if master_trigger_id not in WORKER_TRIGGER_IDS:
        raise ValueError("master_trigger_id must be one of MT-01 through MT-19")
    index = _integer(worker_local_index, "worker_local_index")
    capacities = worker_capacities()
    limit = capacities[master_trigger_id]
    if not 1 <= index <= limit:
        raise ValueError(f"worker_local_index must be between 1 and {limit}")
    offset = sum(capacities[w] for w in WORKER_TRIGGER_IDS[:WORKER_TRIGGER_IDS.index(master_trigger_id)])
    return offset + index


def iter_trigger_addresses(start: int = 1, end: int = 100) -> Iterator[dict[str, Any]]:
    start, end = _integer(start, "start"), _integer(end, "end")
    if not 1 <= start <= LOGICAL_TRIGGER_CAPACITY:
        raise ValueError("start is outside the logical Trigger address space")
    if not start <= end <= LOGICAL_TRIGGER_CAPACITY:
        raise ValueError("end must be >= start and within the logical Trigger address space")
    for ordinal in range(start, end + 1):
        yield resolve_ordinal(ordinal)
