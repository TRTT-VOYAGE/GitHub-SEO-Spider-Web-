# T-14 — Repository Evidence Record Contract

**Work ID:** `T-14-EVIDENCE-RECORD-VALIDATION`  
**Repository:** `TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB`  
**Base:** `main`  
**Mode:** Offline / PLAN_ONLY  
**Owner:** ABU TAHER

## Objective

Introduce one strict, versioned evidence-record contract for the public Spider Web repository lane. The record distinguishes discovery, assertion, independent-verification claims, eligibility, onboarding and live-verification claims, and carries source provenance, verification method, timestamps and digests.

## Delivered scope

- `schemas/repository-evidence-record.schema.json` defines the closed JSON record shape and requires `visibility: PUBLIC`.
- `control_plane/repository_evidence.py` validates exact fields, canonical repository identity, claim/status consistency, timezone-aware timestamps, SHA-256 formats and evidence freshness.
- `tests/test_repository_evidence.py` covers positive, stale, future-dated, malformed, unsupported-status and fail-closed cases.

## Public/private boundary

- This registry accepts public records only. Private repository identifiers and metadata are rejected and must use a separately governed private lane; do not place them in this public repository.
- The public-lane validator does not independently confirm visibility. The `PUBLIC` value is a supplied claim and must be backed by a separately read-back evidence source before operational use.

## Safety and interpretation

- This validator is offline. It does not fetch URLs, call GitHub, inspect repository source, run workflows, create branches/PRs, write to target repositories or deploy.
- `INDEPENDENTLY_VERIFIED`, `ELIGIBLE`, `ONBOARDED` and `LIVE_VERIFIED` are claims in the supplied record. The validator checks their declared method/status shape; it does not authenticate the verifier or source.
- Every successful result is labelled `SHAPE_VALID_NOT_AUTHENTICATED`; no record is promoted automatically.
- Default freshness window is 30 days; `LIVE_VERIFIED` evidence expires for planning after one day. Stale evidence is blocked.
- A metadata readback cannot establish runtime readiness. Onboarding requires content readback. Live status requires a live endpoint probe.

## Acceptance criteria

1. Schema is valid JSON Schema Draft 2020-12 and rejects unsupported fields/statuses.
2. Validator rejects missing/extra fields, malformed IDs, non-canonical repositories, naive/future timestamps and invalid digests.
3. Validator blocks stale evidence and applies the one-day live-evidence window.
4. Status/method combinations fail closed.
5. Tests verify that the validator never promotes a status and never claims source authentication.
6. Existing GUP PLAN_ONLY and public/private separation remain unchanged.

## Evidence status

- Branch creation and source readback: recorded in the PR.
- Local tests: NOT RUN in the authoring environment.
- T-14 PR #62: all three Owner-authorized automatic Actions completed PASS on the exact PR head.
- T-15 batch-index tests and Actions: pending this PR's run.
- Network verifier, live crawler, private lane, 104-repository live onboarding and deployment: NOT IMPLEMENTED / NOT TESTED.

**Owner action:** Review the PR and merge only if accepted. No merge or deployment is performed by the assistant.


## T-15 — Public Evidence Batch Index

- `control_plane/evidence_batch.py` validates a bounded batch, rejects duplicate evidence IDs, groups records by repository and claim, and produces deterministic review output.
- Multiple records for one claim are explicitly marked `MULTIPLE_RECORDS_REVIEW_REQUIRED`; no automatic winner or status promotion is selected.
- Any invalid record blocks the batch for Owner review while preserving per-record diagnostics.
- The batch index remains offline / PLAN_ONLY and accepts only records marked PUBLIC by the public-lane record contract.
