# T-26 — DIAMOND KING Guarded Auto-Merge Controller

## Purpose

This controller executes only the finite, Owner-authorized T-26 batch in `control_plane/auto_merge_batch.json`. It cannot merge a PR outside that exact 80-entry manifest.

## Sequential queue

The controller processes only the first still-open PR in the ordered manifest. It verifies the PR number, branch and base, and proves that the current head descends from the exact Owner-pinned head. If `main` has advanced, it fast-forwards the PR branch to GitHub's synthetic merge commit using the Git refs API with `force=false`; the synthetic commit's second parent is the exact previous PR head. It proceeds only after the refreshed branch is current and GitHub reports it mergeable; the pinned original head must remain an ancestor. Conflicts or an unsuccessful update are held. No rebase, force-push or branch deletion is performed.

It then verifies the current GitHub merge-ref parents exactly `[current main SHA, refreshed PR head SHA]`. Missing proof statuses trigger the three allowlisted workflows through `workflow_dispatch` with the exact PR number and refreshed head SHA:

- `diamond-king/gup-quality-gates` on the exact PR head.
- `diamond-king/master-trigger-merge-candidate` on the current merge candidate.
- `diamond-king/child-pr-merge-candidate` on the current merge candidate.

Each workflow publishes its status only after its checks pass, then explicitly wakes the controller with a `workflow_dispatch` event. This avoids GitHub's token-based suppression of follow-on `workflow_run` events. Pending statuses prevent duplicate dispatch. Failure is held for repair; it is never bypassed. When all three are PASS, the controller calls `gh pr merge --squash --match-head-commit`, verifies the merged state, then updates and queues the next PR against the new `main`.

## Security boundary

- The privileged `workflow_run` job checks out only trusted `main` code; it never checks out or executes PR code.
- Permissions are limited to Actions write (to dispatch the three allowlisted workflows), contents write, pull-request write and commit-status write.
- No PR outside the exact manifest can be merged.
- No private repository identities or metadata are included.
- No force-push, branch deletion, deployment, release or publication.
- Native GitHub auto-merge is disabled. This is a custom exact-head controller, not GitHub's built-in auto-merge feature.
- The `main` branch is currently unprotected; this controller enforces its own gates for this finite batch but does not replace repository branch protection.

## Status semantics

Missing or pending evidence triggers a bounded check dispatch. Failure, error, stale merge candidate, changed code lineage, draft or conflict causes HOLD. The controller never converts an untested state into PASS.
