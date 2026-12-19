# T-17 — Evidence Record Payload Binding

**Work ID:** `T-17-EVIDENCE-RECORD-PAYLOAD-BINDING`  
**Repository:** `TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB`  
**Mode:** Offline / PLAN_ONLY  
**Owner:** ABU TAHER

## Objective

Connect the T-16 digest checker to the T-14/T-15 evidence record contract. T-17 checks caller-supplied source and verification-artifact payloads against the digests declared by a structurally valid evidence record.

## Delivered scope

- `control_plane/evidence_record_integrity.py` validates the record using the existing evidence contract, then independently checks any declared source and artifact digests.
- A declared digest without its payload is `PAYLOAD_NOT_SUPPLIED`; a mismatch is `MISMATCH`; an undeclared source digest is `NOT_DECLARED`.
- Overall results are `INTEGRITY_CHECKED`, `INCOMPLETE` or `INTEGRITY_FAIL`.
- `tests/test_evidence_record_integrity.py` covers matching digests, source/artifact mismatch, missing payload, undeclared source digest and public-lane rejection.

## Interpretation and safety

- `INTEGRITY_CHECKED` means all declared digests with required supplied payloads matched. It does not authenticate source origin, verifier identity, repository ownership or claim truth.
- The function does not fetch source locators or artifact URLs. Callers must supply the exact bytes/string to check.
- The underlying evidence status remains a claim; no status promotion occurs.
- Private records remain rejected by the public-lane validator.
- No network, GitHub API, file-system access, repository writes, workflow dispatch or deployment.

## Acceptance criteria

1. The existing T-14 record validator runs before digest comparison.
2. Declared source and artifact digests are checked separately.
3. Missing payloads are explicit and cannot be reported as a successful comparison.
4. Any digest mismatch produces `INTEGRITY_FAIL`.
5. No source authentication or status promotion is implied.

## Verification status

- Branch/commit readback and base comparison: recorded in the PR.
- Local tests: NOT RUN in the authoring environment.
- CI / Actions: pending exact PR head.
- Source authentication, network verifier, crawler, private lane, live onboarding and deployment: NOT IMPLEMENTED / NOT TESTED.

**Owner action:** Review the PR and merge only if accepted. No merge or deployment is performed by the assistant.
