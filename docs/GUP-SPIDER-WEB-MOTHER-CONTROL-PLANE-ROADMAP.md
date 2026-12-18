# GUP Spider Web — Mother Control Plane Roadmap

**Repository:** `TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB`  
**Owner:** ABU TAHER  
**Status:** PROPOSAL — Mother PR open for Owner review  
**Execution mode:** PLAN_ONLY until each Child PR capability is implemented, tested, reviewed and explicitly authorized.

> **HUMAN LEADS. AI ASSISTS. GITHUB PROVES.**

## 1. Purpose

This document establishes one long-lived **Mother PR** as the integration and review line for the Discovery Hub's Spider Web / GUP evolution. Small, independently reviewable **Child PRs** may propose incremental changes against the Mother branch. The Mother PR remains open until ABU TAHER reviews and merges it.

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

1. The Mother PR is opened from a dedicated feature branch against `main`.
2. The Mother PR remains open as the single long-lived integration proposal; only ABU TAHER may merge it. No competing Mother PR may be opened for the same Spider Web / GUP program.
3. Every subsequent implementation or documentation PR in this program is a Child PR linked to the one Mother PR; no standalone/parallel Mother PR is created.
4. Each Child PR has one bounded task, one repository and one feature branch.
5. A Child PR targeting this work must use the current Mother branch as its base, not `main`, unless the Owner explicitly changes the delivery plan.
6. **Commit budget:** target one focused commit per PR; the hard maximum is three commits per PR. Never exceed three. If scope needs more, stop and split the work into separately scoped Child PRs or ask the Owner before proceeding. Do not amend, force-push or rewrite history to hide extra commits.
7. The Child PR must identify its parent Mother PR, exact scope, changed files, dependencies, tests, evidence, risks and rollback/recovery notes.
8. **ABU TAHER personally merges every Mother and Child PR.** The assistant may prepare branches, commits and PRs within authorization, but never merges. A general approval does not authorize a different scope or repository.
9. After a Child PR is merged into the Mother branch, re-read the resulting commit and inspect the exact diff and metadata. Run tests or workflows only when a later, explicit governance authorization permits them; the current authorization says `NOT RUN — OWNER INSTRUCTION`.
10. The Mother PR is never merged by the assistant. The Owner alone decides when the integrated proposal is ready for `main`.

**Scope of delegation:** These rules govern this Discovery Hub program. They do not override TheRules' current repository-level restrictions or grant write/merge authority in other repositories. A Child PR outside this repository remains `BLOCKED / OWNER DECISION REQUIRED` until TheRules is explicitly updated and the Owner merges that policy change.

A Child PR merge into the Mother branch is an integration step, not a production release, deployment or authorization to write to another repository.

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
- **Commit budget:** one commit preferred; never more than three commits in one PR.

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

If a Child PR fails before merge, keep the Mother branch unchanged and prepare a scoped correction only after inspecting the failure. If a merged Child PR introduces a regression, preserve the commit history and prepare a corrective Child PR against the current Mother branch. Record the affected Child PR, bad commit, observed failure and corrective change. Retest only when a later authorization permits it. Do not silently close PRs, rewrite history or delete branches.

## 9. Definition of done for this Mother PR

This initial Mother PR is ready for Owner review when:

- The roadmap is committed on a dedicated feature branch.
- Existing Discovery Hub assets are referenced rather than duplicated.
- Mother / Child topology and approval boundaries are explicit.
- Child workstreams have bounded deliverables and evidence gates.
- PLAN_ONLY and public-only limits are explicit.
- No runtime, deployment or autonomous execution is claimed.

**Not included in this initial Mother PR:** live GitHub automation, production runtime, cross-repository write access, mass Child PR creation, automatic merge, deployment, release or changes to repository settings.

## 10. Owner decision

**ABU TAHER:** review, amend or reject this Mother PR. The Mother PR remains open until the Owner chooses to merge it. The Owner alone merges the Mother PR. Every later PR in this program is a Child PR; one commit is preferred and three commits is the hard ceiling. ABU TAHER personally merges all PRs; the assistant never merges. C-09 and C-10 remain blocked until separate governance authorization. No deployment occurs without separate authorization.

---

**HUMAN LEADS. AI ASSISTS. GITHUB PROVES.**
