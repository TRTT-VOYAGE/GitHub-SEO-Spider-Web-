# One-Billion Logical Trigger Address Space

## Purpose

This change adds a deterministic address model for **1,000,000,000 logical Trigger slots** to the existing 20-Master-Trigger control-plane foundation.

It is an address-space implementation, not a claim that one billion Trigger records, jobs, automations, or repository changes already exist.

## Hierarchy

- `MT-00` is the coordinator and receives no worker slots.
- `MT-01` through `MT-19` are the 19 worker partitions.
- The one-billion global ordinal range is divided as evenly as possible across those 19 workers.
- Every slot has a stable global identifier: `LT-0000000001` through `LT-1000000000`.
- A worker-local address is the pair `(master_trigger_id, worker_local_index)`. It can be resolved back to the same global ordinal.

For one billion slots, the first worker receives 52,631,579 slots and each of the remaining 18 workers receives 52,631,578. The sum is exactly one billion.

## Sparse generation

`control_plane/logical_trigger_space.py` provides:

- `worker_capacities()` — deterministic capacity distribution.
- `capacity_manifest()` — compact summary with zero materialized records.
- `resolve_ordinal(n)` — map one global ordinal to its worker address.
- `resolve_address(worker, local_index)` — reverse-map a worker address.
- `iter_trigger_addresses(start, end)` — lazily yield only the requested inclusive range.

The implementation does not allocate a list of one billion items. A caller can inspect a small range without materializing the full address space.

## Boundaries and safety

| Capability | Status in this change |
|---|---|
| One-billion logical address capacity | **IMPLEMENTED IN CODE** |
| Stable global and worker-local addressing | **IMPLEMENTED IN CODE** |
| Balanced 19-worker capacity map | **IMPLEMENTED IN CODE** |
| Lazy bounded range iteration | **IMPLEMENTED IN CODE** |
| Unit tests for mapping, boundaries and policy | **ADDED; CI RESULT PENDING** |
| One billion persisted Trigger records | **NOT IMPLEMENTED** |
| Live Trigger dispatch or queue processing | **NOT IMPLEMENTED** |
| GitHub API calls, branch creation or PR creation by the planner | **NOT IMPLEMENTED** |
| Cross-repository writes across the 104 repositories | **NOT AUTHORIZED / NOT IMPLEMENTED** |
| Production-scale throughput or load testing | **NOT TESTED** |

The manifest explicitly sets `dispatch_enabled=false`, `github_writes_enabled=false` and `auto_merge=false`. Owner approval remains required. This PR does not grant GitHub App permissions or change repository protections.

## Validation

The repository's existing Master Trigger Partitioner workflow runs Python's standard-library unittest discovery when the control-plane code or `tests/test_partitioner.py` changes. The workflow result for this PR must be read from GitHub Actions before the change can be marked PASS.

## Relationship to the repository planner

The existing repository partition planner remains responsible for verified repository targets and retains its 104-target ceiling. This logical Trigger address space is a separate layer: **one billion logical work addresses do not mean one billion repositories**, and the two counts must not be conflated.

## Next implementation boundary

A future, separately reviewed phase may design durable registry storage, queue semantics, idempotency, rate limits, permission scopes, observability and bounded dispatch. Those components must be tested independently before any live cross-repository operation is enabled.
