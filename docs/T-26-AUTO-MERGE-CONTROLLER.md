# T-26 — DIAMOND KING Guarded Auto-Merge Controller

## Purpose

This controller executes only the finite, Owner-authorized T-26 batch in `control_plane/auto_merge_batch.json`. It cannot merge a PR outside that exact 80-entry manifest.

## Merge gates

For the first still-open PR in the ordered manifest, the controller requires:

1. Exact PR number, branch and head SHA match the manifest.
2. PR is open, not draft, targets `main`, and GitHub reports `mergeable=true`.
3. GitHub's current `refs/pull/{number}/merge` commit has exactly two ordered parents: current `main` SHA, then the manifest's exact PR head SHA.
4. The latest run of each authorized workflow is `completed/success` for that exact PR head:
   - GUP Spider Web Quality Gates
   - Master Trigger Partitioner
   - Child PR SHA Integrity
5. The corresponding commit statuses are successful on the exact commits:
   - `diamond-king/gup-quality-gates` on the PR head.
   - `diamond-king/master-trigger-merge-candidate` on the current merge candidate.
   - `diamond-king/child-pr-merge-candidate` on the current merge candidate.
6. The manifest contains the explicit finite Owner batch authorization and exactly 80 unique PR entries.

Only then does the controller call `gh pr merge --squash --match-head-commit`. It verifies GitHub's merged state and merge commit SHA. Changed head, stale merge candidate, missing/pending/failing check, missing status, draft, conflict or out-of-batch PR is held.

## Sequential base refresh

Each merge changes `main`. The next PR must receive fresh checks against the new merge candidate before it can merge. DIAMOND KING advances the queue one PR at a time; it does not reuse stale merge-candidate evidence.

## Security boundary

- The privileged `workflow_run` job checks out only trusted `main` code; it never checks out or executes PR code.
- Permissions are limited to Actions read, contents write, pull-request write and status read. The three existing PR workflows can publish only their named proof statuses.
- No private repository identities or metadata are included.
- No branch deletion, force-push, manual workflow dispatch, deployment, release or publication.
- Native GitHub auto-merge is disabled. This is a custom exact-head controller, not GitHub's built-in auto-merge feature.
- The `main` branch is currently unprotected; this controller enforces its own gates for this finite batch but does not replace repository branch protection.

## Status semantics

The controller reports `HOLD` for any missing, pending, failed, stale or mismatched evidence. It never converts an untested state into PASS.
