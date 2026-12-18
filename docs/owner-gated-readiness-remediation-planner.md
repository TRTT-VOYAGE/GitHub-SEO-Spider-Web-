# Owner-Gated Readiness Remediation Planner

## Purpose

Generate a deterministic, review-only action plan for repositories classified as `PARTIAL` by `tools/core_readiness_classifier.py`. The planner converts observed gaps into repository-specific inspection tasks. It is not a remediation engine and does not create Child PRs.

## Inputs

- `repository-fleet-audit.json`: schema version 1, `scope=public_repositories_only`, `mode=read_only`.
- `core-readiness-classification.json`: schema version 1, `scope=public_repositories_only`, `mode=classification_only`, policy `core-readiness-v1`.

The planner validates that both reports have the same owner and exact repository set, rejects duplicate repository names, and confirms that the per-repository source signals match between reports. It refuses non-public or non-read-only audit input.

## Planned actions

For each `PARTIAL` repository:

- If README status is `BLOCK_NOT_PRESENT`, request inspection and preparation of a repository-specific six-field identity caption: Repo Name, Job, Connects To, Input, Output, Rule. Values must be verified; existing README content must be preserved.
- If Pages status is `CONFIGURED`, preserve the existing configuration. Do not change it solely to improve classification.
- If caller workflow status is `NOT_INSTALLED`, inspect existing workflows, build commands, Pages source, permissions and deployment ownership. Add the shared caller workflow only if compatible and separately approved.
- Unknown or ambiguous states produce manual-inspection tasks, not automatic fixes.

The planner does not infer a repository's framework, build command, deployment ownership, runtime health, or eligibility for a shared workflow from the three readiness signals.

## Run

```bash
python tools/readiness_remediation_planner.py \
  --audit repository-fleet-audit.json \
  --classification core-readiness-classification.json \
  --json-out readiness-remediation-plan.json \
  --markdown-out readiness-remediation-plan.md
```

## Safety and evidence

- Public repositories only; private repositories are not accessed.
- Plan-only operation: no GitHub API calls, file writes to target repositories, branch creation, workflow installation, Child PR creation, deployment, or settings changes.
- Every planned action requires repository-specific inspection and Owner review/approval before implementation.
- Every output row sets `live_status=NOT_TESTED`.
- A Pages configuration signal is not proof of HTTP availability, successful build, DNS, or deployment.
- A generated plan is not authorization to execute its actions.

## Output

The JSON and Markdown outputs include the source audit timestamp, policy, PARTIAL repository rows, proposed inspection actions, explicit Owner gate, zero Child PRs created, and `live_verification=NOT_TESTED`.
