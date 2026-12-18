"""GUP v1.0 deterministic, fail-closed public-only PLAN_ONLY controller."""
from __future__ import annotations
import hashlib
import json
import re
from collections import defaultdict
from typing import Any

MASTER_TRIGGER_IDS = tuple(f"MT-{i:02d}" for i in range(20))
WORKER_TRIGGER_IDS = MASTER_TRIGGER_IDS[1:]
MAX_PORTFOLIO_TARGETS = 256
_PUBLIC = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


def _text(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be a non-empty string")
    return value.strip()


def _targets(records: list[dict[str, Any]]) -> list[dict[str, str]]:
    if not isinstance(records, list) or len(records) > MAX_PORTFOLIO_TARGETS:
        raise ValueError("repositories must be a list of at most 256 public records")
    public, seen = [], set()
    for i, record in enumerate(records):
        if not isinstance(record, dict):
            raise ValueError(f"repository record {i} must be an object")
        if record.get("visibility") != "PUBLIC":
            raise ValueError("public GUP planner accepts PUBLIC records only; non-public inputs are excluded")
        name = record.get("repository")
        if not isinstance(name, str) or not _PUBLIC.fullmatch(name):
            raise ValueError(f"public record {i} requires canonical owner/name")
        if record.get("eligibility") != "ALLOWLISTED":
            raise ValueError(f"{name} is not ALLOWLISTED")
        if record.get("evidence_status") != "VERIFIED":
            raise ValueError(f"{name} does not have VERIFIED evidence")
        key = name.casefold()
        if key in seen:
            raise ValueError(f"duplicate target: {name}")
        seen.add(key)
        public.append({"repository": name, "visibility": "PUBLIC", "eligibility": "ALLOWLISTED", "evidence_status": "VERIFIED"})
    return sorted(public, key=lambda x: x["repository"].casefold())


def _topological_order(names: set[str], edges: list[dict[str, Any]]) -> tuple[list[str], list[dict[str, str]]]:
    children, indegree, normalized, seen = defaultdict(list), {n: 0 for n in names}, [], set()
    for i, edge in enumerate(edges):
        if not isinstance(edge, dict):
            raise ValueError(f"dependency {i} must be an object")
        source = _text(edge.get("repository"), f"dependency {i} repository")
        target = _text(edge.get("depends_on"), f"dependency {i} depends_on")
        evidence = _text(edge.get("evidence_ref"), f"dependency {i} evidence_ref")
        if len(evidence) > 512 or any(ch.isspace() for ch in evidence):
            raise ValueError("dependency evidence_ref must be a compact public evidence pointer")
        github_prefix = f"https://github.com/{source}/"
        if evidence.startswith(github_prefix):
            evidence_path = evidence[len(github_prefix):]
        elif evidence.startswith("source:"):
            evidence_path = evidence[len("source:"):]
        else:
            raise ValueError("dependency evidence_ref must point to the source repository or a source-relative path")
        if not evidence_path or evidence_path.startswith("/") or ".." in evidence_path.split("/"):
            raise ValueError("dependency evidence_ref must include a non-empty, normalized source path")
        kind = edge.get("relationship_type")
        if kind not in {"source_verified_dependency", "runtime_verified_dependency"}:
            raise ValueError("dependency relationship_type is not evidence-verified")
        if source not in names or target not in names or source == target:
            raise ValueError("dependency endpoints must be distinct selected public repositories")
        if (source, target) in seen:
            raise ValueError(f"duplicate dependency edge: {source} -> {target}")
        seen.add((source, target))
        children[target].append(source)
        indegree[source] += 1
        normalized.append({"repository": source, "depends_on": target, "relationship_type": kind, "evidence_ref": evidence})
    ready, ordered = sorted(n for n, d in indegree.items() if d == 0), []
    while ready:
        current = ready.pop(0)
        ordered.append(current)
        for child in sorted(children[current]):
            indegree[child] -= 1
            if indegree[child] == 0:
                ready.append(child)
                ready.sort()
    if len(ordered) != len(names):
        raise ValueError("dependency graph contains a cycle")
    normalized.sort(key=lambda e: (e["repository"].casefold(), e["depends_on"].casefold()))
    return ordered, normalized


def build_gup_plan(task: dict[str, Any], repositories: list[dict[str, Any]], dependencies: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """Validate public task/evidence assertions and produce a stable PLAN_ONLY manifest.

    This public controller rejects non-public inputs. It checks evidence pointer
    shape and declared status values only; it does not fetch sources, resolve
    URLs, inspect files, or independently verify repository identity, dependency
    claims, or runtime behavior. It never performs I/O.
    """
    if not isinstance(task, dict):
        raise ValueError("task must be an object")
    task_data = {
        "task_id": _text(task.get("task_id"), "task_id"),
        "objective": _text(task.get("objective"), "objective"),
        "scope": _text(task.get("scope"), "scope"),
    }
    criteria = task.get("acceptance_criteria")
    if not isinstance(criteria, list) or not criteria or not all(isinstance(x, str) and x.strip() for x in criteria):
        raise ValueError("acceptance_criteria must be a non-empty list of strings")
    if task.get("mode", "PLAN_ONLY") != "PLAN_ONLY":
        raise ValueError("GUP controller only supports PLAN_ONLY mode")
    if task.get("write_authorized", False) is not False:
        raise ValueError("GUP plan-only controller cannot accept write authorization")

    public = _targets(repositories)
    order, deps = _topological_order({x["repository"] for x in public}, dependencies or [])
    canonical = {"task": {**task_data, "acceptance_criteria": [x.strip() for x in criteria], "mode": "PLAN_ONLY"}, "public": public, "dependencies": deps}
    digest = hashlib.sha256(json.dumps(canonical, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    run_id = "GUP-" + digest[:16].upper()
    base, rem = divmod(len(order), len(WORKER_TRIGGER_IDS))
    assignments, public_tasks, cursor = {w: [] for w in WORKER_TRIGGER_IDS}, [], 0
    for i, worker in enumerate(WORKER_TRIGGER_IDS):
        bucket = order[cursor:cursor + base + (1 if i < rem else 0)]
        cursor += len(bucket)
        assignments[worker] = bucket
        for name in bucket:
            public_tasks.append({"task_key": f"{run_id}:{name}", "repository": name, "visibility": "PUBLIC", "status": "PLANNED_READ_ONLY", "master_trigger_id": worker, "required_roles": ["GUP-01", "GUP-02", "GUP-03", "GUP-04", "GUP-06", "GUP-07", "GUP-08"], "implementation_role": "GUP-05", "implementation_status": "WAITING_FOR_OWNER"})
    public_tasks.sort(key=lambda x: order.index(x["repository"]))
    return {
        "schema_version": "1.0.0", "run_id": run_id, "task": canonical["task"], "mode": "PLAN_ONLY",
        "status": "PLAN_READY",
        "role_pipeline": [
            {"role_id": "GUP-00", "stage": "INTAKE", "status": "PLANNED"},
            {"role_id": "GUP-01", "stage": "PUBLIC_REGISTRY", "status": "PLANNED"},
            {"role_id": "GUP-02", "stage": "GOVERNANCE_AND_SAFETY", "status": "PLANNED"},
            {"role_id": "GUP-03", "stage": "README_AND_READINESS", "status": "PLANNED"},
            {"role_id": "GUP-04", "stage": "DEPENDENCY_ORDER", "status": "PLANNED"},
            {"role_id": "GUP-05", "stage": "IMPLEMENTATION", "status": "WAITING_FOR_OWNER"},
            {"role_id": "GUP-06", "stage": "QA_AND_SECURITY", "status": "NOT_STARTED"},
            {"role_id": "GUP-07", "stage": "PR_AND_EVIDENCE", "status": "NOT_STARTED"},
            {"role_id": "GUP-08", "stage": "MEMORY_AND_AUDIT", "status": "PLANNED"}],
        "dependency_order": order, "dependencies": deps,
        "worker_partitions": [{"master_trigger_id": w, "status": "PLANNED", "repository_targets": assignments[w]} for w in WORKER_TRIGGER_IDS],
        "public_tasks": public_tasks,
        "summary": {"portfolio_targets": len(public), "public_verified_targets": len(public), "public_tasks_planned": len(public_tasks), "dependency_edges": len(deps), "worker_partitions": 19},
        "execution_policy": {"network_access": False, "github_api_access": False, "branch_creation": False, "commit_creation": False, "pull_request_creation": False, "workflow_dispatch": False, "cross_repository_writes": False, "auto_merge": False, "deployment": False, "owner_approval_required_before_future_write_work": True}
    }
