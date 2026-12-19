# T-20 — Public Fleet Registry to Evidence Adapter

**Work ID:** `T-20-PUBLIC-FLEET-EVIDENCE-ADAPTER`  
**Repository:** `TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB`  
**Base:** `main`  
**Mode:** Offline / PLAN_ONLY  
**Owner:** ABU TAHER

## Objective

Bridge the existing public-only repository fleet snapshot to the T-14 evidence-record contract, so registry entries can be indexed by the T-15 batch evaluator without being misrepresented as independently verified repositories.

## Delivered

- `control_plane/public_fleet_evidence.py` adds `build_public_fleet_evidence_records(registry)`.
- Produces one deterministic T-14-compatible record per accepted public non-fork registry node.
- Uses the registry file read-back as the source locator and marks every generated record `DISCOVERED`, `NONE`, and `NOT_TESTED`.
- Sorts output by canonical repository name; evidence IDs are derived from the registry repository ID.
- Fails closed for non-public scope, non-registry mode, private/fork nodes, inconsistent owner, duplicate repository names or IDs, invalid dates, and summary/node-count mismatch.
- `tests/test_public_fleet_evidence.py` covers schema compatibility, deterministic ordering, fail-closed boundaries and input immutability.

## Evidence interpretation

This adapter records only that a repository entry exists in the supplied registry snapshot. It does **not** independently re-query GitHub or prove that a repository is currently public, non-fork, reachable, maintained, onboarded, eligible, or live. The registry snapshot's own observation date and source limitations remain in force.

The generated `GITHUB_CONTENT_READBACK` locator points to the corresponding node in `config/public_repository_fleet.json`; it is not a direct GitHub API evidence locator. All records remain `DISCOVERED` with verification `NOT_TESTED`. No status promotion is possible here.

## Security and operating boundary

- Public lane only. Private repository names or metadata are rejected and must remain in a separately governed private lane.
- No network, GitHub API, file-system, source fetch, workflow dispatch, repository write, Child PR creation, deployment, or release.
- The function does not mutate the registry input.
- Output is suitable as input to the existing offline evidence batch evaluator, subject to that evaluator's own validation and freshness rules.
- A registry-derived record is not a live 104-repository Spider Web connection.

## Acceptance criteria

1. A valid public-only registry produces deterministic `DISCOVERED` records.
2. Every generated record passes the existing T-14 evidence validator.
3. Private, fork, duplicate, malformed and internally inconsistent registry entries fail closed.
4. Registry input remains unchanged.
5. No generated record claims independent verification, onboarding, or live status.

## Verification status

- Branch comparison: PASS — 3 commits ahead, 0 behind at initial PR creation; the PR head is recorded in PR #70.
- Read-back: PASS for all 3 files at initial PR creation.
- Local tests: NOT RUN in authoring environment.
- CI / Actions: no workflow runs found for the initial PR head at latest readback; recheck after any head update.
- Live repository discovery, private-lane integration, and runtime: NOT IMPLEMENTED / NOT TESTED.

**Owner action:** Review the PR and merge only if accepted. No merge, release or deployment is performed by the assistant.
