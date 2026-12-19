# T-16 — Offline Evidence Digest Verification

**Work ID:** `T-16-OFFLINE-EVIDENCE-DIGEST-VERIFICATION`  
**Repository:** `TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB`  
**Mode:** Offline / PLAN_ONLY  
**Owner:** ABU TAHER

## Objective

Close one narrow gap left by T-14 and T-15: those components validate SHA-256 digest *format*, but do not calculate a digest from supplied evidence bytes. T-16 adds a deterministic offline comparison for caller-supplied payloads.

## Delivered scope

- `control_plane/evidence_integrity.py` exposes `verify_sha256_payload(payload, expected_sha256)`.
- Accepts only bytes or a UTF-8 string.
- Hashes the exact supplied bytes; strings are UTF-8 encoded without Unicode normalization or newline rewriting.
- Returns `MATCH` or `MISMATCH`, expected and actual digest, byte length, and explicit integrity/authentication flags.
- `tests/test_evidence_integrity.py` covers matching bytes, matching strings, mismatch, exact-byte behavior, malformed digests and unsupported payload types.

## Interpretation and safety

- **MATCH** proves only that the supplied payload bytes match the supplied expected SHA-256 digest.
- It does not prove who created the payload, where it came from, whether a URL is genuine, whether the source is controlled by the named repository, or whether the evidence claim is true.
- It does not fetch locators, read local files, call GitHub, access the network, write repositories, dispatch workflows or deploy.
- No record status is promoted. The existing public/private evidence lane boundary is unchanged.

## Acceptance criteria

1. Exact byte payloads produce deterministic SHA-256 values.
2. UTF-8 strings are hashed without implicit normalization.
3. Digest mismatch is reported as `MISMATCH`, not silently accepted.
4. Malformed digest and unsupported payload types fail closed.
5. Every result explicitly states `source_authenticated: false`.

## Verification status

- Branch and commit readback: recorded in the PR.
- Local tests: NOT RUN in the authoring environment.
- CI / Actions: pending exact PR head.
- Source authentication, network verifier, crawler, private lane, live onboarding and deployment: NOT IMPLEMENTED / NOT TESTED.

**Owner action:** Review the PR and merge only if accepted. No merge or deployment is performed by the assistant.
