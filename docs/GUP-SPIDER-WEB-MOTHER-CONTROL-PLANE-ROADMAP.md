# GUP Spider Web — Mother Control Plane Roadmap

**Repository:** `TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB`  
**Owner:** ABU TAHER  
**Status:** HISTORICAL MOTHER #41 MERGED — post-merge Child continuation; no replacement Mother PR  
**Status:** ACTIVE MOTHER #56 OPEN — Owner review required  
**Status:** HISTORICAL MOTHER #56 MERGED — post-merge Child continuation  
**Execution mode:** PLAN_ONLY until each Child PR capability is implemented, tested, reviewed and explicitly authorized.

> **HUMAN LEADS. AI ASSISTS. GITHUB PROVES.**

## 1. Purpose

This document records the Mother/Child lineage for the Discovery Hub's Spider Web / GUP evolution. Historical Mother PR #41 has been merged into `main`; it remains the canonical historical parent/reference, not an open integration PR. Per Owner direction, no replacement Mother PR is to be opened. New, independently reviewable Child PRs continue from current `main` unless ABU TAHER explicitly approves another existing base branch.
This document records the current Mother/Child lineage for the Discovery Hub Spider Web / GUP foundation. Historical Mother PR #41 and its C-01…C-08 sequence were merged into `main`. Per the Owner's explicit direction, existing PR #56 is the active Mother for the current DIAMOND KING OPS / Discovery Hub initiative. PR #56 is open, and no replacement or competing Mother PR is to be opened. Every related Child PR must link to #56 and target its exact branch, `docs/diamond-king-ops-inauguration-20261219`. The Owner alone decides when the Mother is ready to merge.
This document records the post-merge Mother/Child lineage for the Discovery Hub Spider Web / GUP foundation. Historical Mother PR #41 and its C-01…C-08 sequence were merged into `main`. Per the Owner's direction, PR #56 was designated Mother for the DIAMOND KING OPS / Discovery Hub initiative and has now merged into `main` at `492cb824e9531156c0601017a07cd4af7dba98a7`. PR #56 remains the historical parent/coordination anchor; it is no longer an open integration branch. New Child PRs for this initiative must link to #56 and target current `main`, recording the exact base SHA. No replacement Mother PR is to be opened unless the Owner explicitly changes that direction.

This is the operating roadmap for the Discovery Hub implementation. TheRules remains the governance source; this repository owns the Spider Web discovery architecture, GUP planning/control-plane artifacts, schemas, validators and related implementation.

## 2. Existing foundation — reuse, do not duplicate

The current default branch already contains substantial blueprint and prototype work, including:

- `docs/GUP-SPIDER-WEB-104-REPOSITORY-MASTER-BLUEPRINT.md`
- `docs/MASTER-TRIGGER-CONTROL-PLANE-FOUNDATION.md`
- `control_plane/gup.py`
- `control_plane/gup_benchmark.py`
- `config/gup_104_repository_operating_model.json`
- `schemas/gup-104-repository-operating-model.schema.json`
- `schemas/gup-run-plan.schema.json`
- `spider/crawler.py`
- Existing architecture SVGs and automated tests.

These are existing repository assets, not proof of a deployed autonomous service. Child PRs must inspect and extend the current implementation rather than create competing copies or rename established interfaces without a reviewed migration.

## 3. Architecture and responsibility boundaries

| Layer | Responsibility | Boundary |
|---|---|---|
| ABU TAHER | Owner, priorities, scope, review and merge authority | Final decision-maker |
| TheRules | Governance, GitOps, privacy, security and evidence policy | Policy source; not the Spider Web runtime |
| Discovery Hub | Spider Web registry, architecture, GUP planner, schemas, tests and evidence | Owns this implementation roadmap |
| GUP | Task intake, validation, planning, partitioning and evidence coordination | PLAN_ONLY until separately authorized |
| Spider Web | Public repository discovery and relationship graph | Discovery links do not prove technical dependencies |
| MT-00…MT-19 | Logical planning partitions | Not physical GPUs or deployed workers |
| Target repositories | Their own source, tests, releases and deployments | Each change requires its own scoped authorization and PR |

**Terminology:** “GPU-style” describes the proposed logical partitioning model only. It does not assert physical GPU allocation, parallel execution capacity, active workers or production runtime.

## 4. Mother / Child PR topology

1. Historical Mother PR #41 was merged into `main`; preserve it as the canonical parent/reference and never report it as open.
2. Per Owner direction, do not open a replacement or competing Mother PR for this program.
3. Every subsequent implementation or documentation PR is a genuine Child PR linked to historical Mother #41; it must have one bounded task, one repository and one feature branch.
4. Because #41 is merged, the default Child PR base is the current `main` branch. Use another existing branch only when ABU TAHER explicitly approves that exact base; do not assume an inactive Mother branch is the base.
5. A Child PR must identify historical parent Mother #41, exact scope, changed files, dependencies, tests, evidence, risks and rollback/recovery notes.
6. **ABU TAHER personally merges every Child PR.** The assistant prepares changes only and never merges. A general approval does not authorize a different scope or repository.
7. After a Child PR is merged into `main`, re-read the resulting commit and inspect the exact diff and metadata. Run tests or workflows only when a later, explicit governance authorization permits them; otherwise record `NOT RUN — OWNER INSTRUCTION`.
8. Use as many meaningful commits as the bounded task requires. No arbitrary three-commit ceiling applies; never amend, force-push or rewrite history to conceal changes.
9. Child PR merge is not production release, deployment or authorization to write to another repository.
1. PR #41 is the historical Mother for the earlier C-01…C-08 lineage and is merged into `main`; it is not the active Mother.
2. Existing PR #56 is the active Mother by Owner direction. It remains open until ABU TAHER personally chooses to merge it. Do not open a replacement or competing Mother PR.
3. Every new Child PR for this initiative must explicitly link to #56 and use base branch `docs/diamond-king-ops-inauguration-20261219`—not `main` or the former #41 branch.
4. Each Child PR has one bounded outcome, one repository and one feature branch. Its body records parent #56, exact scope, changed files, dependencies, acceptance criteria, risks, evidence and recovery notes.
5. A Child PR merge into the #56 branch is integration only; it is not production release, deployment or authorization to write to another repository.
6. Use as many meaningful commits as the bounded task requires. There is no arbitrary three-commit ceiling. Never amend, force-push or rewrite history to conceal changes.
7. ABU TAHER personally reviews and merges every Child PR and the Mother PR. The assistant never approves or merges. Approval of one PR does not authorize another scope.
8. If a Child branch is based on the wrong or diverged history, do not silently retarget it. Rebuild a fresh branch from the exact Mother base and port only the relevant, reviewed changes.
9. After a Child PR is merged into the Mother branch, re-read the resulting commit and inspect the exact diff and metadata. Tests/workflows remain subject to explicit governance authorization; do not treat automatic workflow success as authorization for future runs.
10. The Owner alone decides when the integrated Mother proposal is ready for `main`.
1. PR #41 is the historical Mother for the earlier GUP C-01…C-08 lineage and is merged into `main`.
2. PR #56 was designated Mother for the DIAMOND KING OPS / Discovery Hub foundation and is now merged into `main` at `492cb824e9531156c0601017a07cd4af7dba98a7`.
3. Both Mother PRs are historical anchors; neither is an open integration branch. Per Owner direction, do not open a replacement or competing Mother PR.
4. Every new Child PR in the #56 initiative must explicitly link to #56 and target the current `main` branch. Record the actual base SHA used when the branch is created.
5. Each Child PR has one bounded outcome, one repository and one feature branch. Its body records parent #56, exact scope, changed files, dependencies, acceptance criteria, risks, evidence and recovery notes.
6. A Child PR merge into `main` is integration into the default branch; it is not, by itself, production deployment, release or authorization to write to another repository.
7. Use as many meaningful commits as the bounded task requires. There is no arbitrary three-commit ceiling. Never amend, force-push or rewrite history to conceal changes.
8. ABU TAHER personally reviews and merges every Child PR. The assistant never approves or merges. Approval of one PR does not authorize another scope.
9. If a Child branch is based on the wrong or diverged history, do not silently retarget it. Rebuild a fresh branch from current `main` and port only the relevant, reviewed changes.
10. PR creation can automatically trigger the repository's configured Actions. Before opening a PR, obtain explicit Owner authorization for the exact automatic checks that will run. Do not dispatch, disable or modify workflows under this roadmap correction.
11. Tests, benchmarks, CI/workflows, crawler/network requests and runtime actions remain blocked unless separately authorized. Automatic workflow success on an earlier PR is evidence for that exact SHA only; it is not standing authorization for future runs.

**Scope of delegation:** These rules govern this Discovery Hub program. They do not override TheRules' current repository-level restrictions or grant write/merge authority in other repositories. A Child PR outside this repository remains `BLOCKED / OWNER DECISION REQUIRED` until TheRules is explicitly updated and the Owner merges that policy change.

## 5. Incremental Child PR roadmap

| Sequence | Child workstream | Intended deliverable | Acceptance evidence |
|---|---|---|---|
| C-01 | Architecture reconciliation | Link and reconcile existing diagrams, terminology and current code paths; no duplicate architecture | Link audit, terminology checks, reviewed diagram/source map |
| C-02 | Mother / Child manifest contract | Versioned JSON Schema for parent, child, task, scope, dependency and approval metadata | Schema validation tests and valid/invalid fixtures |
| C-03 | Public inventory evidence adapter | Read-only ingestion boundary for explicitly public, allowlisted repository metadata | Fixture tests, pagination/error handling, privacy-negative tests |
| C-04 | Dependency and provenance validator | Validate declared graph edges, evidence references, cycles and provenance labels | Deterministic tests; unsupported claims rejected |
| C-05 | GUP plan compiler | Convert validated task records into deterministic, bounded plans | Golden fixtures, stable output and limit tests |
| C-06 | MT partition planner | Assign eligible public work records to logical planning partitions | Capacity-boundary tests; no physical GPU claims |
| C-07 | Child PR evidence pack | Produce a review bundle containing base/head SHA, changed paths, checks and risk notes | Exact-SHA fixtures and missing-evidence fail-closed tests |
| C-08 | Recovery and reconciliation | Detect stale parent/head references and prepare corrective plans without rewriting history | Recovery fixtures and append-only audit tests |
| C-09 | CI quality gates — BLOCKED | Design the future exact-SHA quality-gate contract only after separate authorization. No workflow edits, test execution or CI runs under the current authorization. | A new Owner-approved governance authorization that explicitly permits the selected checks and workflow behavior; exact-head evidence after approval |
| C-10 | Controlled integration adapter — BLOCKED | No GitHub write adapter or execution capability under the current authorization. Revisit only after a separate governance change and explicit Owner scope. | Separate authorization, least-privilege design, negative authorization evidence and Owner review; no implementation or runtime claim now |

The sequence is a planning order, not a promise that every capability is approved or already implemented. Each Child PR must be independently justified; combine or split work only when the Owner approves a revised scope.

## 6. Mandatory Child PR gates

Every Child PR must include:

- **Identity:** Child ID, title, parent Mother PR, repository, base branch and feature branch.
- **Scope:** one task, explicit inclusions, exclusions and affected paths.
- **Dependencies:** verified repository-local dependencies; external relationships labelled as unverified when appropriate.
- **Evidence:** exact base/head commit SHAs, changed-file list, read-back and diff inspection.
- **Quality:** under the current authorization, tests, benchmarks and workflows are not run; record exactly `NOT RUN — OWNER INSTRUCTION` / `NOT TESTED`. A read-back or diff inspection is not a test result.
- **Security and privacy:** no credentials, tokens, private repository identifiers, personal data or unauthorized content.
- **Licensing and provenance:** preserve upstream licenses; include only material with valid redistribution rights.
- **Failure handling:** rollback/recovery approach that does not force-push, rewrite history or delete branches.
- **Approval:** ABU TAHER personally reviews and merges the exact PR. The assistant never merges any PR.
- **Commits:** use the number of meaningful commits needed for the bounded task; no arbitrary three-commit cap. Never rewrite history.
- **Commits:** use the number of meaningful commits needed for the bounded task; no arbitrary three-commit ceiling. Never rewrite history.

Use only evidence-backed states: `PASS`, `FAIL`, `NOT TESTED`, `NOT VERIFIED`, `BLOCKED`, `TODO`, and `WAITING FOR OWNER`.

## 7. Fail-closed operating limits

Until a capability has passed its own Child PR gates and received explicit authorization:

- No direct push to `main`.
- No autonomous repository discovery outside the public allowlist.
- No cross-repository writes, branch creation, commits, PR creation or workflow dispatch by GUP.
- No test execution, benchmark, CI run, workflow dispatch, crawler invocation, DNS lookup or HTTP request under the current authorization.
- No automatic approval, auto-merge, branch deletion, force-push or history rewrite.
- No deployment, release, publication or production credential access.
- No inference that a public graph edge is a runtime/API/data/deployment dependency.
- No private repository names, URLs, counts or metadata in public registries or generated reports.

The current controller and tests must continue to be described according to their verified behavior. A plan, schema, SVG, benchmark or passing unit test does not prove a live autonomous control plane.

## 8. Recovery model

If a Child PR fails before merge, keep the Mother branch unchanged and prepare a scoped correction only after inspecting the failure. If a merged Child PR introduces a regression, preserve commit history and prepare a corrective Child PR against current `main`, linked to historical Mother #41. Record the affected Child PR, bad commit, observed failure and corrective change. Retest only when a later authorization permits it. Do not silently close PRs, rewrite history or delete branches.
If a Child PR fails before merge, keep the Mother branch unchanged and inspect the exact failure. If a Child PR is misbased or diverged, prepare a fresh branch from `docs/diamond-king-ops-inauguration-20261219` and port only the bounded, relevant changes; do not silently retarget or overwrite history. If a merged Child PR introduces a regression, preserve commit history and prepare a corrective Child PR against the active Mother branch. Record the affected PR, bad commit, observed failure and correction. Retest only when a later authorization permits it. Do not silently close PRs, rewrite history or delete branches.

## 9. Mother #56 review boundary and readiness
If a Child PR fails before merge, keep `main` unchanged and inspect the exact failure. If a Child PR is misbased or diverged, prepare a fresh branch from current `main` and port only the bounded, relevant changes; do not silently retarget or overwrite history. If a merged Child PR introduces a regression, preserve commit history and prepare a corrective Child PR against current `main`, linked to historical Mother #56 (and to #41 only where the earlier C-01…C-08 lineage is directly relevant). Record the affected PR, bad commit, observed failure and correction. Retest only when a later authorization permits it. Do not silently close PRs, rewrite history or delete branches.

## 9. Mother #56 historical review boundary

PR #56 was the designated Mother by Owner direction and is now merged into `main` at `492cb824e9531156c0601017a07cd4af7dba98a7`. Its merged scope remains the DIAMOND KING OPS inauguration and trigger-execution architecture documentation. This roadmap records the post-merge Child lineage and does not silently expand the already-merged PR #56.

The merge of #56 does not verify branch-protection enforcement, runtime orchestration, crawler execution, CI authorization or production readiness. Branch protection remains NOT VERIFIED; runtime/crawler/deployment remain NOT TESTED.

## 10. Owner decision

**ABU TAHER:** review, amend or reject each Child PR. Historical Mother #41 is merged and remains the parent/reference; no replacement Mother PR is planned. New Child PRs default to current `main`. ABU TAHER personally merges all PRs; the assistant never merges. Meaningful commits are not subject to an arbitrary three-commit cap. C-09 and C-10 remain blocked until separate governance authorization. No deployment occurs without separate authorization.
**ABU TAHER:** PR #56 is the active Mother and remains open for strict Owner review. Review, amend or reject each linked Child PR individually. Every Child PR must target `docs/diamond-king-ops-inauguration-20261219` and link to #56. The Owner personally merges every PR; the assistant never approves or merges. Meaningful commits are not subject to an arbitrary three-commit cap. C-09 and C-10 remain blocked until separate governance authorization. No deployment occurs without separate authorization.
**ABU TAHER:** PR #56 is merged and remains the historical Mother anchor for the DIAMOND KING OPS / Discovery Hub foundation. Review and merge each linked Child PR individually. New Child PRs must link to #56 and target current `main`, with the exact base SHA recorded. The Owner personally merges every PR; the assistant never approves or merges. Meaningful commits are not subject to an arbitrary three-commit cap. C-09 and C-10 remain blocked until separate governance authorization. No deployment occurs without separate authorization.



---

**HUMAN LEADS. AI ASSISTS. GITHUB PROVES.**
