# T-26 — DIAMOND KING Guarded Auto-Merge Controller

## Purpose

This controller executes the Owner-delegated, finite T-26 batch only. It is not a repository-wide merge bot and cannot merge PRs outside `control_plane/auto_merge_batch.json`.

## Merge gates

For the first still-open PR in the ordered manifest, the controller requires:

1. Exact PR number, branch and head SHA match the manifest.
2. PR is open, not draft, targets `main`, and GitHub reports `mergeable=true`.
3. PR base SHA equals the current `main` SHA.
4. The latest run of each authorized workflow is `completed/success` for the exact PR head SHA and current base SHA:
   - GUP Spider Web Quality Gates
   - Master Trigger Partitioner
   - Child PR SHA Integrity
5. The manifest carries the explicit finite Owner batch authorization and contains exactly 80 unique PR entries.

Only then does the controller call `gh pr merge --squash --match-head-commit`. It verifies GitHub's merged state and merge commit SHA. A changed head, stale base, pending/missing/failing check, draft, conflict or out-of-batch PR is held.

## Sequential base refresh

Each merge changes `main`. The next PR must be refreshed against the new base and receive fresh checks before it can merge. DIAMOND KING advances the queue one PR at a time; it does not treat old merge-candidate checks as current. A failed PR stops the queue until repaired and revalidated.

## Security boundary

- The privileged `workflow_run` job checks out only trusted `main` code; it never checks out or executes PR code.
- Permissions are limited to Actions read, contents write and pull-request write.
- No private repository identities or metadata are included.
- No branch deletion, force-push, manual workflow dispatch, deployment, release or publication.
- The repository's native GitHub auto-merge setting is disabled. This is a custom exact-head controller, not GitHub's built-in auto-merge feature.
- The `main` branch is currently unprotected; this controller enforces its own gates for this finite batch but does not replace repository branch protection.

## Status semantics

The controller reports `HOLD` for any missing, pending, failed, stale or mismatched evidence. It never converts an untested state into PASS. The batch manifest is immutable in intent: if a PR head changes, update the manifest through a separately reviewed change before that PR can be considered.
