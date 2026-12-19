# T-26 — DIAMOND KING Guarded Auto-Merge Controller

## Purpose

This controller executes only the finite, Owner-authorized T-26 batch in `control_plane/auto_merge_batch.json`. It cannot merge a PR outside that exact 80-entry manifest.

## How the queue runs

The controller processes only the first still-open PR in the ordered manifest. It verifies exact PR number, branch and head SHA; open/non-draft state; `main` base; GitHub mergeability; and the current GitHub merge-ref parents exactly `[current main SHA, pinned PR head SHA]`.

If a proof status is missing, it posts a `pending` status and dispatches the corresponding existing workflow with the exact PR number and head SHA. Those workflows re-check the PR head or current merge ref and publish a commit status only after their tests pass. Pending statuses prevent duplicate dispatch. A failure is held for repair; it is never auto-retried or bypassed.

Required statuses:

- `diamond-king/gup-quality-gates` on the exact PR head.
- `diamond-king/master-trigger-merge-candidate` on the current merge candidate.
- `diamond-king/child-pr-merge-candidate` on the current merge candidate.

Only when all three are PASS does the controller call `gh pr merge --squash --match-head-commit`. It verifies GitHub's merged state and merge commit SHA, then queues missing proofs for the next PR. Every merge therefore causes fresh checks against the new `main` base.

## Security boundary

- The privileged `workflow_run` job checks out only trusted `main` code; it never checks out or executes PR code.
- Permissions are limited to Actions write (to dispatch the three allowlisted workflows), contents write, pull-request write and commit-status write.
- No PR outside the exact manifest can be merged.
- No private repository identities or metadata are included.
- No branch deletion, force-push, deployment, release or publication.
- Native GitHub auto-merge is disabled. This is a custom exact-head controller, not GitHub's built-in auto-merge feature.
- The `main` branch is currently unprotected; this controller enforces its own gates for this finite batch but does not replace repository branch protection.

## Status semantics

Missing or pending evidence triggers a bounded check dispatch. Failure, error, stale merge candidate, changed head, draft or conflict causes HOLD. The controller never converts an untested state into PASS.
