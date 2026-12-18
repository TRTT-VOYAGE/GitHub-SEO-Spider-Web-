# Child PR SHA Integrity — Fail-Closed Blueprint

**Status:** Implemented and CI-verified on the audited PR head `b901ea380b1b22d5491ee3a39d46c81a1781a77c`; rerun required for every subsequent head.  
**Scope:** Public GitHub pull-request workflow in this repository.  
**Rule:** HUMAN LEADS. AI ASSISTS. GITHUB PROVES.

## Objective

Prevent a successful check for one commit from being mistaken for a successful check on another commit. Every result must be bound to the immutable Git object SHA that GitHub supplied for that event.

This is a fail-closed identity design, not a promise of zero infrastructure failures. It does not claim that a passing test suite proves code correctness, security, production readiness, or merge authorization.

## Two independent identities are checked

### 1. Exact PR head

For every `pull_request` event, the `Exact PR HEAD` job:

1. Reads the immutable `github.event.pull_request.head.sha` from the event payload.
2. Checks out that exact SHA explicitly; it does not rely on the default PR merge-ref checkout.
3. Compares the full expected SHA with `git rev-parse HEAD`.
4. Fails if either value is absent, abbreviated, malformed, or different.
5. Runs compilation and the repository's Python and public-directory test suites.
6. Repeats the SHA comparison after tests, so test commands cannot silently move the checkout.

### 2. Merge candidate

For every `pull_request` event, the `Merge candidate` job checks out `github.sha` explicitly and verifies:

- The checked-out commit equals the event SHA.
- The synthetic PR merge commit has exactly two parents.
- Parent 1 equals the event's base SHA.
- Parent 2 equals the event's PR head SHA.

It then runs the same test suites. A swapped parent, missing parent, wrong parent, or unexpected merge shape fails closed.

For `merge_group` events, the job verifies the exact queue-candidate SHA and runs the same tests. It does not assume that GitHub's merge-queue commit has the same two-parent shape as a normal pull-request merge ref.

## Stale-run and SHA isolation

- GitHub Actions creates each run from an event containing an immutable commit SHA.
- The workflow's concurrency group is scoped to repository + PR number (or merge-group ref); a newer event cancels an older in-progress run for that same PR.
- Check results remain attached to the SHA that triggered the run. A success attached to an old SHA is not evidence for a newer head SHA.
- When a PR head changes, GitHub emits a new event and this workflow must pass again for that new SHA.
- Do not copy, relabel, or manually reuse a prior run's PASS for a later commit.
- If a run is cancelled, skipped, missing, or attached to a different SHA, classify it as **NOT PASS** for the current head.

This avoids a central polling service. Each PR is event-driven and validates itself; the design does not enumerate thousands of PRs or depend on a truncated first API page.

## Scale and rate-limit posture

- No per-PR GitHub API polling is performed by these jobs.
- No repository-wide PR enumeration or pagination is required for the per-PR identity guarantee.
- Concurrency is isolated per PR, so unrelated Child PRs do not cancel one another.
- GitHub-hosted runner capacity, Actions quotas, queue delays, outages, and organization/repository policy limits still apply. A queued or unavailable check is **PENDING / NOT VERIFIED**, never PASS.
- For fleet dashboards or periodic audits, paginate every API collection until no next page remains; never infer completeness from page 1. Such a dashboard is supplementary and must not be the authority for per-commit status.

## Required Owner configuration

The workflow creates two stable check names:

- `Exact PR HEAD`
- `Merge candidate`

Before relying on this as a merge gate, the Owner must configure repository rulesets or branch protection on the protected target branch to require both checks, prevent bypass except explicitly authorized Owner policy, and require branches to be up to date if that is the chosen governance policy.

**Current repository protection was previously read as unconfirmed / not enabled.** This PR does not change repository settings and cannot make these checks mandatory by itself. Until the Owner configures and verifies required checks, status is **IMPLEMENTED, NOT ENFORCED**.

For merge queues, enable the `merge_group` event and require the merge-candidate check in the queue's ruleset. Verify the actual check names shown by GitHub after the first run.

## Security boundaries

- Uses `pull_request`, not `pull_request_target`.
- `permissions: contents: read` only.
- Checkout credential persistence is disabled.
- Actions are pinned to full commit SHAs.
- No secrets, write permissions, dispatch to other repositories, PR creation, merge, deployment, or branch mutation.
- No untrusted PR code receives write-capable credentials.
- The SHA helper is local and deterministic; it does not access the network.

## Test coverage

The helper tests prove:

- Exact SHA match passes.
- SHA mismatch fails.
- Abbreviated/malformed SHA fails.
- SHA-1 and SHA-256 length forms are accepted.
- Merge parent order is enforced.
- Missing, extra, malformed, or swapped parents fail.

These are unit tests of the guard logic. GitHub Actions logs on the resulting PR head are still required to prove the workflow actually ran as configured.

## Acceptance matrix

| Requirement | Evidence / status |
|---|---|
| Exact PR-head checkout | PASS — run `50299337357` on audited head `b901ea380b1b22d5491ee3a39d46c81a1781a77c` |
| Full SHA comparison before tests | PASS — run `50299337357` on audited head `b901ea380b1b22d5491ee3a39d46c81a1781a77c` |
| Full SHA comparison after tests | PASS — run `50299337357` on audited head `b901ea380b1b22d5491ee3a39d46c81a1781a77c` |
| Merge candidate SHA comparison | PASS — run `50299337357` on audited head `b901ea380b1b22d5491ee3a39d46c81a1781a77c` |
| PR merge parent order validation | PASS — run `50299337357` on audited head `b901ea380b1b22d5491ee3a39d46c81a1781a77c` |
| Merge queue SHA validation | Implemented; merge-queue event NOT TESTED in this PR |
| Stale-run cancellation per PR | Implemented; live cancellation race NOT TESTED |
| Old SHA PASS cannot stand in for new SHA | Enforced by commit-bound check identity; Owner must require checks |
| Required branch protection / ruleset | Owner configuration required; NOT ENFORCED until verified |
| Thousands-of-PR live load test | NOT TESTED |
| Zero-failure guarantee | Not claimed; impossible to certify from this blueprint |

## Recorded CI evidence and failure history

- Successful run: [Child PR SHA Integrity run 50299337357](https://github.com/TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB/actions/runs/50299337357), on PR head `b901ea380b1b22d5491ee3a39d46c81a1781a77c`.
- Both `Exact PR HEAD` and `Merge candidate` jobs completed SUCCESS. Each ran Python compilation, 114 Python unit tests, Node public-directory tests, and its final SHA identity check. The merge-candidate job also verified ordered base/head parents.
- First attempt [run 50299147266](https://github.com/TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB/actions/runs/50299147266) failed closed because the shallow checkout did not expose the merge parents. `fetch-depth: 2` was added; the successful second run proves the fix on that earlier head.
- These results apply only to the recorded SHA above. This documentation/workflow update creates a new head and requires fresh CI before merge consideration.
- Python 3.12 and `jsonschema==4.23.0` are now installed explicitly in both workflow jobs; no reliance on hosted-runner preinstalled packages is intended.

## Operational rule

**A PR is SHA-READY only when both required checks are green on the exact current head, the merge-candidate check matches the current base/head pair, and repository protection requires those checks.** Otherwise use **PENDING / FAIL / NOT VERIFIED / NOT ENFORCED** as applicable.

No Child PR should be created or merged merely because this blueprint exists. Owner authorization and the repository's governance contract remain mandatory.
