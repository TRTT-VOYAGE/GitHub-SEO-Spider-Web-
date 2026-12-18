# One-Million Logical Trigger Address Space

**Canonical contract:** TheRules — Master Trigger Contract v1.0.0  
**Hierarchy:** 20 domains × 10 branches × 10 modules × 500 Trigger slots = **1,000,000 logical IDs**.

## Purpose

This file retains its historical path for link stability; its contract is now one million, not one billion. It documents a deterministic sparse address model. It does not claim one million persisted records, jobs, automations, repository changes or simultaneous executions.

## Hierarchy and planning partitions

- MT-00 is the coordinator and receives no worker address slots.
- MT-01 through MT-19 are the 19 local planning partitions used by this Discovery Hub.
- The one-million global ordinal range is divided as evenly as possible across those 19 worker partitions.
- Stable IDs range from LT-0000000001 through LT-0001000000.
- A worker-local address resolves back to the same global ordinal.

The 19 local partitions are distinct from the separate 200- or 500-controller arithmetic described in TheRules. Neither is a deployed controller fleet or measured capacity.

## Sparse generation

The logical_trigger_space module provides worker_capacities, capacity_manifest, resolve_ordinal, resolve_address and lazy iter_trigger_addresses. It does not allocate a list of one million items.

## Boundaries

| Capability | Status |
|---|---|
| One-million logical address capacity | IMPLEMENTED IN CODE |
| Stable global and worker-local addressing | IMPLEMENTED IN CODE |
| Balanced 19-partition capacity map | IMPLEMENTED IN CODE |
| Lazy bounded range iteration | IMPLEMENTED IN CODE |
| Regression tests | INCLUDED IN THE 102-TEST PYTHON SUITE; exact-head CI run and SHA are recorded in the PR description; rerun after every PR-head change. |
| One million persisted Trigger records | NOT IMPLEMENTED |
| Live Trigger dispatch or queue processing | NOT IMPLEMENTED |
| GitHub API calls, branch/commit/PR creation by the planner | NOT IMPLEMENTED |
| Cross-repository writes across the 104 repositories | NOT AUTHORIZED / NOT IMPLEMENTED |
| Production-scale throughput or load testing | NOT TESTED |

The manifest sets dispatch_enabled=false, github_writes_enabled=false and auto_merge=false. This implementation grants no GitHub App permissions and changes no repository protections.

## Relationship to GUP and repository planning

The GUP planner coordinates verified public repository tasks and keeps private placeholders opaque and blocked. Repository targets (maximum 104) and logical Trigger addresses (1,000,000) are separate dimensions and must never be conflated.

## Next implementation boundary

Durable registry storage, queue semantics, cross-process idempotency, rate limits, permission scopes, observability and bounded dispatch remain future work requiring separate Owner authorization and independent tests.
