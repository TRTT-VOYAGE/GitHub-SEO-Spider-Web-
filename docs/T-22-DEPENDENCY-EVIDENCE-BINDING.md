# T-22 — Dependency Evidence Payload Binding

**Work ID:** `T-22-DEPENDENCY-EVIDENCE-BINDING`  
**Repository:** `TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB`  
**Historical coordination anchor:** [Mother PR #56](https://github.com/TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB/pull/56) — merged  
**Base:** `main` · **Mode:** Offline / PLAN_ONLY · **Owner:** ABU TAHER

## Objective

Close a narrow gap in the existing GUP dependency contract: dependency evidence pointers are shape-checked, but the referenced payload is not fetched or bound to a supplied digest. T-22 adds an offline batch evaluator for dependency assertions and caller-supplied payload bytes.

## Delivered

- `control_plane/dependency_evidence.py` — `verify_dependency_evidence_batch(dependencies, payloads)`.
- `tests/test_dependency_evidence.py` — match, mismatch, missing payload, exact bytes, duplicate/self-edge and malformed input cases.

## Interpretation

- A `DIGEST_MATCH` means only that supplied bytes match the caller-supplied SHA-256.
- Missing bytes are `PAYLOAD_NOT_SUPPLIED`; mismatches are `DIGEST_MISMATCH`.
- Every edge remains `ASSERTED`; `relationship_verified` and `source_authenticated` remain false even on a digest match.
- No URL is fetched and no source file is opened. The caller must supply bytes and the expected digest.

## Safety boundary

Offline only. No network, GitHub API, file access, private-lane data, workflow dispatch, repository writes, status promotion, deployment or release.

## Acceptance criteria

1. Valid dependency assertions are checked against exact supplied bytes.
2. Missing payloads and digest mismatches remain explicit, non-PASS states.
3. Duplicate edges, self-edges, unsupported relationships, malformed paths/digests and invalid payload types fail closed.
4. No result claims that a dependency is technically verified or that a source is authenticated.
5. Results are deterministically sorted and fingerprinted for reproducibility.

## Verification

- Feature branch and file read-back: record exact commit SHAs in the PR.
- Local tests: NOT RUN in authoring environment.
- Automatic PR checks: pending exact-head readback.
- Source authentication, network discovery and runtime dependency verification: NOT TESTED.

**Owner action:** Review and merge only if accepted. No merge, release or deployment is performed by the assistant.
