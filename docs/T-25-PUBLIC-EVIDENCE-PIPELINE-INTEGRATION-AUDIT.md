# T-25 — Public Evidence Pipeline Integration Audit

**Work ID:** `T-25-PUBLIC-EVIDENCE-PIPELINE-AUDIT`  
**Repository:** `TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB`  
**Historical coordination anchor:** [Mother PR #56](https://github.com/TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB/pull/56) — merged  
**Base:** `main` · **Mode:** Offline / PLAN_ONLY · **Owner:** ABU TAHER

## Objective

Add one deterministic audit that checks the already-merged T-14 through T-20 public evidence path as a connected pipeline: registry snapshot → evidence adapter → evidence batch → batch fingerprint.

## Delivered

- `control_plane/integration_audit.py` — `audit_public_evidence_pipeline(registry, evidence_records, batch_result, now=...)`.
- `tests/test_integration_audit.py` — full pipeline pass, tampered batch, registry/record mismatch, timezone requirement and input immutability.

## Audit checks

1. **Registry adapter:** supplied evidence records must exactly match the T-20 deterministic adapter output.
2. **Batch recomputation:** supplied T-15 result must match a recomputation using the same explicit timezone-aware `now` and freshness policy.
3. **Batch fingerprint:** T-19 fingerprint is recomputed from the supplied result.
4. **Public isolation:** registry and evidence records must remain in the public lane.
5. **No promotion:** registry-derived records remain `DISCOVERED`; the batch policy must forbid status promotion.

## Interpretation

- PASS means these supplied offline artifacts are internally consistent under their declared contracts.
- It does not authenticate the source, prove repository visibility today, verify dependencies, onboard repositories, or prove live runtime.
- The evaluation timestamp must match the one used to create the batch because freshness and fingerprint output depend on it.

## Safety boundary

No network, GitHub API, file access, private-lane data, workflow dispatch, repository writes, status promotion, deployment or release.

## Acceptance criteria

1. A consistent T-14/T-15/T-19/T-20 artifact set produces five PASS audit checks.
2. Tampered batch content or fingerprint is reported FAIL.
3. Evidence records that do not match the T-20 adapter are reported FAIL.
4. Naive timestamps are rejected.
5. Inputs are not mutated and no source-authentication claim is made.

## Verification

- Feature branch and file read-back: record exact commit SHAs in the PR.
- Local tests: NOT RUN in authoring environment.
- Automatic PR checks: pending exact-head readback.
- Live repository discovery, dependency verification, onboarding and runtime: NOT TESTED.

**Owner action:** Review and merge only if accepted. No merge, release or deployment is performed by the assistant.
