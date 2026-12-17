# Core Readiness Classification v1

## Purpose

Convert the read-only public repository fleet audit JSON into a deterministic readiness classification. This is a classification layer, not a remediation engine.

## Input contract

- Input: `repository-fleet-audit.json` emitted by `tools/repository_fleet_audit.py`.
- Requires `schema_version: 1`, `scope: public_repositories_only`, and `mode: read_only`.
- Requires the per-repository README, Pages configuration, and caller workflow status fields.
- Refuses unknown top-level scope/mode and classifies missing or unknown per-repository signals as `NOT_VERIFIED`.

## Classes

| Class | Rule |
|---|---|
| `READY_FOR_NEXT_STAGE` | README connected marker, Pages configuration, and caller workflow all present; repository not archived. |
| `PARTIAL` | One or two of the three readiness signals present. |
| `NOT_READY` | None of the three readiness signals present. |
| `BLOCKED` | Repository is archived. |
| `NOT_VERIFIED` | A required signal is missing or unrecognized. |

Archived repositories take precedence over otherwise positive configuration signals. Unknown/missing evidence takes precedence over a readiness claim.

## Explicit non-claims

- `READY_FOR_NEXT_STAGE` does not mean LIVE.
- Pages API configuration is not proof of a successful build, deployment, DNS, or HTTP response.
- This tool does not call GitHub APIs, change repositories, create branches, open PRs, deploy, or access private repositories.
- Every output row sets `live_status: NOT_TESTED`.

## Run

```bash
python tools/core_readiness_classifier.py \
  --input repository-fleet-audit.json \
  --json-out core-readiness-classification.json \
  --markdown-out core-readiness-classification.md
```

## Owner boundary

Any later remediation or Child PR generation requires a separate Owner-approved stage and must consume this classification as input.
