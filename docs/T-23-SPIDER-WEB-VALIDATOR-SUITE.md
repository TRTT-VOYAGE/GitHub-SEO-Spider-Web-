# T-23 — Spider Web Validator Suite

## Purpose

T-23 introduces an offline, fail-closed validator that composes the existing
public evidence pipeline into one inspectable Spider Web snapshot assessment.

## Pipeline

1. Adapt the supplied public registry into DISCOVERED evidence records.
2. Build and validate the deterministic evidence batch.
3. Re-run the T-14–T-20 integration audit.
4. Build the public repository graph and readiness evidence matrix.
5. Render the static control-view model from those same inputs.
6. Optionally verify caller-supplied dependency payload digests.

The validator reports component checks and retains each component result so an
Owner can inspect the exact evidence rather than relying on one opaque status.

## Result semantics

- PASS means all applicable offline structural and consistency checks passed.
- FAIL means at least one check failed; the report remains fail-closed.
- NOT_APPLICABLE means no dependency payload batch was supplied.
- A digest match establishes byte equality against a caller-supplied digest only.
- Graph edges remain ASSERTED / NOT_TESTED; relationships are not verified.
- Control-view live_status remains NOT_TESTED.
- Evidence statuses are never promoted and operational readiness is not inferred.

## Security and execution boundary

This module is offline and PLAN_ONLY. It does not call GitHub, fetch source
files, authenticate evidence sources, access private repositories, write to
repositories, dispatch workflows, run a crawler, or deploy anything. The
validator's SHA-256 fingerprint is reproducibility metadata, not a signature
or authenticity proof.

## Verification

- Synthetic unit tests: added in tests/test_spider_web_validator.py.
- Local test execution in authoring environment: NOT RUN.
- GitHub Actions: pending exact Child PR head.
- Live fleet discovery, dependency truth, crawler execution and deployment:
  NOT TESTED.
