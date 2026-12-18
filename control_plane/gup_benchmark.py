"""Synthetic, offline benchmark for the deterministic GUP PLAN_ONLY planner.

This measures Python planner latency only. It does not measure GPU hardware,
GitHub API latency, repository writes, or live multi-repository execution.
"""
from __future__ import annotations

import argparse
import json
import math
import platform
import statistics
import time
from typing import Any

from control_plane.gup import build_gup_plan


def synthetic_portfolio() -> list[dict[str, str]]:
    """Build a reproducible 89-public / 15-private-opaque test portfolio."""
    public = [
        {
            "repository": f"TRTT-VOYAGE/synthetic-public-{i:03d}",
            "visibility": "PUBLIC",
            "eligibility": "ALLOWLISTED",
            "evidence_status": "VERIFIED",
        }
        for i in range(1, 90)
    ]
    private = [
        {
            "placeholder": f"PRIVATE-OPAQUE-{i:03d}",
            "visibility": "PRIVATE",
            "eligibility": "BLOCKED_PRIVATE_LANE",
            "evidence_status": "OPAQUE_ONLY",
        }
        for i in range(1, 16)
    ]
    return public + private


def run_benchmark(iterations: int = 1000, warmup: int = 50) -> dict[str, Any]:
    """Return repeatable latency/throughput measurements without external I/O."""
    if isinstance(iterations, bool) or not isinstance(iterations, int) or iterations < 1:
        raise ValueError("iterations must be a positive integer")
    if isinstance(warmup, bool) or not isinstance(warmup, int) or warmup < 0:
        raise ValueError("warmup must be a non-negative integer")

    task = {
        "task_id": "GUP-SYNTHETIC-BENCHMARK",
        "objective": "Measure deterministic local planning performance",
        "scope": "Synthetic public inventory and opaque private placeholders only",
        "acceptance_criteria": [
            "All public synthetic targets are planned",
            "All private synthetic targets remain blocked",
            "The plan remains PLAN_ONLY",
        ],
        "mode": "PLAN_ONLY",
    }
    repositories = synthetic_portfolio()

    for _ in range(warmup):
        build_gup_plan(task, repositories)

    durations_ms: list[float] = []
    stable_run_id: str | None = None
    started_total = time.perf_counter_ns()
    for _ in range(iterations):
        started = time.perf_counter_ns()
        plan = build_gup_plan(task, repositories)
        durations_ms.append((time.perf_counter_ns() - started) / 1_000_000)
        if stable_run_id is None:
            stable_run_id = plan["run_id"]
        elif plan["run_id"] != stable_run_id:
            raise RuntimeError("planner returned a non-deterministic run_id")
        if plan["mode"] != "PLAN_ONLY":
            raise RuntimeError("benchmark received a non-PLAN_ONLY plan")
    elapsed_seconds = (time.perf_counter_ns() - started_total) / 1_000_000_000

    ordered = sorted(durations_ms)
    p95_index = max(0, math.ceil(0.95 * len(ordered)) - 1)
    return {
        "benchmark": "gup_local_plan_only_synthetic",
        "iterations": iterations,
        "warmup_iterations": warmup,
        "portfolio": {
            "total": 104,
            "public_synthetic": 89,
            "private_opaque_synthetic": 15,
        },
        "latency_ms": {
            "min": round(min(ordered), 4),
            "median": round(statistics.median(ordered), 4),
            "p95": round(ordered[p95_index], 4),
            "max": round(max(ordered), 4),
        },
        "throughput_plans_per_second": round(iterations / elapsed_seconds, 2)
        if elapsed_seconds > 0
        else None,
        "deterministic_run_id": stable_run_id,
        "mode": "PLAN_ONLY",
        "github_api_access": False,
        "cross_repository_writes": False,
        "gpu_hardware_measured": False,
        "hardware": {
            "platform": platform.platform(),
            "processor_label": platform.processor() or "not-reported",
            "python": platform.python_version(),
        },
        "limitations": [
            "Synthetic data only; not a live 104-repository audit",
            "Local planner latency only; not GPU acceleration or hardware benchmarking",
            "No GitHub API, network, branch, commit, PR, dispatch, or deployment activity",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iterations", type=int, default=1000)
    parser.add_argument("--warmup", type=int, default=50)
    args = parser.parse_args()
    print(json.dumps(run_benchmark(args.iterations, args.warmup), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
