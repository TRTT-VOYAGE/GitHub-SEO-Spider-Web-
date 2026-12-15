# Deterministic Master Trigger Partitioner

**Status:** IMPLEMENTED AS A LOCAL PLANNING LIBRARY — NOT A LIVE DISPATCHER

## Purpose

`control_plane.partitioner.build_partition_plan()` converts a fully verified, explicitly allowlisted repository manifest into a deterministic plan conforming to `schemas/master-trigger-registry.schema.json`.

## Allocation

- MT-00: coordinator only; no repository write targets.
- MT-01 through MT-19: 19 worker partitions.
- Targets are sorted by canonical `owner/name` and distributed as evenly as possible.
- With 104 verified targets, nine workers receive six targets and ten workers receive five.
- Each target appears in exactly one worker partition.

## Fail-closed input contract

Every input record must contain:
- `repository`: canonical `owner/name`;
- `eligibility`: exactly `ALLOWLISTED`;
- `evidence_status`: exactly `VERIFIED`.

The planner rejects malformed names, duplicates, non-allowlisted or unverified targets, and inventories larger than the schema's configured maximum. It does not silently omit uncertain repositories.

## Run locally

```bash
python -m unittest discover -s tests -v
```

Example:

```python
from control_plane.partitioner import build_partition_plan

plan = build_partition_plan([
    {
        "repository": "TRTT-VOYAGE/example-repo",
        "eligibility": "ALLOWLISTED",
        "evidence_status": "VERIFIED",
    }
])
```

## Safety boundary

- Output mode is always `PLAN_ONLY`.
- The planner does not use network access or GitHub credentials.
- It does not create branches, commits, pull requests, Actions runs or automation jobs.
- It cannot merge, push to a default branch, delete branches or deploy.
- The 104-target value is a maximum planning capacity, not proof that 104 repositories have been inventoried or approved.
- Cross-repository execution remains blocked until a separately reviewed GitHub App permission model and dispatcher are implemented.
