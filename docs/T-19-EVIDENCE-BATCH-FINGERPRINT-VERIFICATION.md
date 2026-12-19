# T-19 — Evidence Batch Fingerprint Verification

**Work ID:** `T-19-EVIDENCE-BATCH-FINGERPRINT-VERIFIER`  
**Repository:** `TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB`  
**Base:** `main`  
**Mode:** Offline / PLAN_ONLY  
**Owner:** ABU TAHER

## Objective

Provide a verifier for the T-18 canonical evidence-batch fingerprint. A retained batch assessment can be checked later to detect accidental or unauthorized content changes relative to its recorded digest.

## Delivered scope

- `control_plane/evidence_batch_integrity.py` validates the fingerprint contract, removes the fingerprint field from a shallow copy, canonicalizes the remaining result using the same JSON settings as T-18, and recomputes SHA-256.
- Returns `MATCH`, `MISMATCH`, `MALFORMED_FINGERPRINT` or `MALFORMED_INPUT`.
- `tests/test_evidence_batch_integrity.py` covers valid verification, altered assessment content, malformed/missing fingerprint, modified fingerprint metadata, non-mapping input, non-JSON values and input immutability.

## Interpretation and safety

- `MATCH` means the supplied assessment content matches its declared T-18 fingerprint under the same canonicalization contract.
- `MISMATCH` means the recomputed digest differs from the declared digest.
- A match does not prove who created the fingerprint, when it was created, whether the source is genuine, or whether any repository claim is true.
- Fingerprint metadata is checked against the supported T-18 contract. The original batch result is not mutated.
- No network, GitHub API, file access, source fetch, signature verification, status promotion, workflow dispatch or deployment.

## Acceptance criteria

1. An unchanged T-18 batch result returns `MATCH`.
2. Changing any canonicalized assessment content returns `MISMATCH`.
3. Missing or malformed fingerprint metadata fails closed.
4. The verifier does not mutate its input.
5. The result explicitly denies authenticity proof and status promotion.

## Verification status

- Branch/commit readback and base comparison: recorded in the PR.
- Local tests: NOT RUN in the authoring environment.
- CI / Actions: pending exact PR head.
- Trusted signatures, timestamping, source authentication and persistence: NOT IMPLEMENTED / NOT TESTED.

**Owner action:** Review the PR and merge only if accepted. No merge or deployment is performed by the assistant.
