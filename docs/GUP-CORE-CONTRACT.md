# GUP Core Contract — Fail-Closed Policy Gate

**Version:** 1.0.0
**Mode:** offline validation only
**Status:** exact-scope implementation pilot prepared; Child PR review and Owner merge pending.

## Purpose

The Core Contract is the first gate in the GUP Control Plane. It accepts only caller-supplied records that are explicitly \`PUBLIC\`, \`ALLOWLISTED\`, and \`VERIFIED\`, with verified SHA-256 evidence pointers. It returns a deterministic \`PASS\` or \`BLOCK\` result.

## Input contract

- A valid task identifier.
- One or more \`PublicRecord\` values.
- Each record has a unique ID, \`PUBLIC\` visibility, \`allowlisted=True\`, \`verified=True\`, and at least one evidence item.
- Each evidence item has a valid source ID, a lowercase 64-character SHA-256 digest, and \`verified=True\`.
- Requested side-effect actions are always rejected.

## Fail-closed behavior

Any invalid, missing, duplicate, non-public, unallowlisted, unverified, or malformed input blocks the entire request. A blocked result contains no accepted record IDs or evidence digests, preventing partial acceptance from being mistaken for a valid plan. Failure messages do not echo caller-supplied private identifiers or action text.

## Trust boundary

\`verified=True\` is a caller assertion. This module does not fetch evidence, resolve URLs, inspect GitHub, verify repository visibility, or prove that a digest matches a remote object. A later Evidence/Provenance Validator must independently verify those claims before the system can advance beyond this gate.

## Explicit non-capabilities

This module does not access the network, GitHub, filesystem, credentials, subprocesses, workflows, branches, commits, pull requests, merge operations, deployments, or external services. It is not a GPU driver, live scheduler, autonomous agent, or execution engine.

## Test

Run from the repository root:

\`\`\`bash
python -m unittest discover -s tests -p 'test_gup_core_contract.py' -v
\`\`\`

The focused suite contains 24 tests and uses synthetic data only. It performs no network calls.
