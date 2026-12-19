# T-18 — Deterministic Evidence Batch Fingerprint

**Work ID:** `T-18-DETERMINISTIC-EVIDENCE-BATCH-FINGERPRINT`  
**Repository:** `TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB`  
**Base:** `main`  
**Mode:** Offline / PLAN_ONLY  
**Owner:** ABU TAHER

## Objective

Give every evidence-batch assessment a reproducible SHA-256 fingerprint so an exported assessment can later be compared with the same canonical result.

## Delivered scope

- `control_plane/evidence_batch.py` now canonicalizes the complete batch result before adding the fingerprint.
- Canonical JSON uses sorted object keys, compact separators and UTF-8 encoding.
- The result exposes the algorithm, digest, fingerprint scope, reproducibility inputs and an explicit `authenticity_proof: false` flag.
- Tests cover repeatability, sensitivity to changed assessed evidence, and preservation of the existing review decision/no-promotion behavior.

## Reproduction contract

To reproduce the fingerprint, run the same ordered input records with the same `now` timestamp and `max_age_days` policy. The digest covers the entire batch result before the `batch_fingerprint` field is attached. It is not intended to be stable across different assessment times or changed input ordering where diagnostics contain input indexes.

## Interpretation and safety

- The fingerprint detects whether a canonical assessment result has changed when compared against a separately retained digest.
- It is not a digital signature, trusted timestamp, source authentication, repository attestation or proof that any claim is true.
- It does not read or write files, fetch URLs, call GitHub, access the network, promote statuses, dispatch workflows or deploy.
- Existing duplicate-ID rejection, stale evidence handling, public/private separation and Owner review requirements remain unchanged.

## Acceptance criteria

1. Same ordered records, timestamp and freshness policy produce the same fingerprint.
2. A change to assessed evidence changes the fingerprint.
3. Fingerprinting does not change batch decisions or promote evidence statuses.
4. Fingerprint scope and lack of authenticity proof are explicit in the returned result and documentation.

## Verification status

- Branch and commit readback: recorded in the PR.
- Local tests: NOT RUN in authoring environment.
- CI / Actions: pending exact PR head.
- External persistence, signatures, source authentication, live onboarding and deployment: NOT IMPLEMENTED / NOT TESTED.

**Owner action:** Review the PR and merge only if accepted. No merge or deployment is performed by the assistant.
