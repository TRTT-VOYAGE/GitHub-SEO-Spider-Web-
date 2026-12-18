# GUP + Spider Web — Public Repository Master Blueprint

**Document ID:** `TRTT-GUP-SPIDER-MASTER-001`\
**Owner / final authority:** ABU TAHER — TRTT-VOYAGE\
**AI Engineering Partner:** DIAMOND KING\
**Control-plane / Discovery repository:** `TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB`\
**Canonical constitution:** [TheRules](https://github.com/TRTT-VOYAGE/TheRules)\
**Factory / coordination home:** [DR-DK SOVEREIGN AI OS](https://github.com/TRTT-VOYAGE/DR-DK-SOVEREIGN-AI-OS)\
**Status:** GUP PLAN-ONLY CONTROLLER IMPLEMENTED — WAITING FOR OWNER REVIEW

> **HUMAN LEADS. AI ASSISTS. GITHUB PROVES.**

## 1. Purpose and scope

This blueprint is the GUP operating specification for classifying, governing, inspecting and planning authorized public repository work through Spider Web. A deterministic local PLAN_ONLY controller is implemented in this PR; live scheduling and execution remain disabled.

This pull request changes **only this Discovery Hub repository**. It adds an offline PLAN_ONLY GUP controller and aligns the sparse Trigger address implementation to TheRules. It does not activate automation, dispatch GUP/worker triggers, install agents, modify other repositories, create child PRs, or access non-public repository source.

This public blueprint records only the public repository inventory needed for discovery and planning. It makes no claim about the size or composition of the complete cross-visibility account portfolio. GitHub's fork classification is not an independent authorship audit.

## 2. Canonical architecture and responsibility

| Layer | Responsibility | Authority boundary |
|---|---|---|
| **ABU TAHER — Owner / Commander** | Sets goals, priority, scope, approvals, product decisions and final acceptance. | Sole human authority; reviews and merges PRs. |
| **DIAMOND KING — AI Engineering Partner** | Inspects, plans, coordinates authorized work, implements scoped changes, tests and prepares evidence/PRs. | No self-approval, merge, default-branch write, secret access, deployment or autonomous fleet activation. |
| **TheRules — Constitution** | Canonical governance, security, privacy, repository standards, approval and evidence contracts. | Policy source; does not itself execute work. |
| **GUP — Master Controller / Planner** | Resolves task scope, validates evidence and privacy lanes, sequences verified dependencies, allocates bounded MT partitions and emits a deterministic run plan. | Local PLAN_ONLY controller implemented; no live scheduler, network client, queue or automation. |
| **Spider Web — Registry graph** | Records repository identity, visibility class, role, dependency edges, readiness and evidence links. | Registry/discovery layer; graph edges do not prove runtime integration. |
| **DR-DK SOVEREIGN AI OS — Factory** | Holds the AI-OS coordination and engineering workflow architecture. | Does not replace each product repository's source of truth. |
| **Each target repository** | Owns its own code, README, product behavior, data, tests and deployment. | Receives changes only through a separately scoped, Owner-authorized PR. |

**Core rule:** GUP decides *what work is eligible and in what order*; Spider Web records *what exists and what evidence supports it*; engineering workers prepare *the scoped change*; Abu Taher decides *whether it is accepted and merged*.

## 3. Public registry boundary

The public Spider Web registry contains only public repositories verified as non-forks in its dated public GitHub search snapshot. It does not publish non-public inventory, opaque placeholders, visibility-specific counts, or an overall cross-visibility total. Public forks are maintained separately in the public-fork reference index and are not part of the operational non-fork registry.

### 3.1 Public record lane

- Public records include canonical repository identity, public URL, public metadata, default branch, fork/archive classification and documented readiness evidence.
- Public membership does not prove readiness, security, live status or technical dependency.
- Every target change requires its own scope, branch, tests, evidence and PR.

### 3.2 Excluded visibility classes

- Repositories that are not public are excluded entirely from this public registry.
- No non-public names, URLs, IDs, source, metadata, dependency details, placeholders, or visibility-specific counts are stored in public files.
- Non-public source inspection or changes require a separate Owner-authorized workflow in an appropriate private environment. This public blueprint grants no such access.
- Do not copy non-public source, configuration, memory or credentials into the public OS, Spider Web, README, Actions logs or PR artifacts.

### 3.3 Reconciliation rule

The public registry is a dated snapshot, not a permanent guarantee. Re-discover and verify public inventory before future rollout. If public counts, visibility, fork status or ownership differ, stop the affected assignment and reconcile the public registry; do not silently rewrite history or expose non-public metadata.

## 4. GUP team structure — proposed responsibilities

These are **logical responsibilities**, not claims that separate agents, GitHub teams or autonomous workers are already deployed. The existing nine-repository pilot manifest remains a proposed/read-only pilot record; its member role implementations and live status are not code-verified.

| Team / role | Primary responsibility | Inputs | Outputs | Must not do |
|---|---|---|---|---|
| **GUP-00 — Commander / Intake** | Resolve Owner request, scope, priority, permission level and acceptance criteria. | Owner brief, active context, TheRules contract. | Task record, scope, approval checklist, stop/go recommendation. | Invent approval or expand scope. |
| **GUP-01 — Spider Web Registry** | Maintain the public-only inventory, stable public identities and evidence-backed graph edges. | Public GitHub metadata, approved public registry and privacy rules. | Public registry diff and provenance. | Publish non-public identifiers or infer dependencies. |
| **GUP-02 — Governance & Safety** | Check TheRules, permissions, privacy, licence/provenance, secret boundaries and failure policy. | Policy versions, target metadata, proposed diff. | Policy decision: PASS / BLOCKED / OWNER REVIEW. | Relax policy or grant itself privileges. |
| **GUP-03 — Repository Readiness & README** | Inspect each authorized public repository's six-field identity contract, README, purpose, setup, tests and status. | Public source and authorized public evidence. | Readiness report and exact README gaps. | Copy a generic README without inspecting the product. |
| **GUP-04 — Architecture & Dependency** | Map actual interfaces and technical dependencies; distinguish links from runtime dependencies. | Source imports, APIs, schemas, workflows and declared contracts. | Evidence-backed dependency graph and ordered work plan. | Infer dependencies from names, diagrams or directory links. |
| **GUP-05 — Engineering Workers** | Prepare one bounded, repository-specific implementation at a time or in an approved batch. | Approved task, target branch, local standards and test plan. | Scoped code/documentation change and candidate commit. | Write to default branch, change unrelated repos or merge. |
| **GUP-06 — QA / Security** | Run applicable tests, static checks, security/privacy checks and negative cases. | Exact proposed commit and acceptance criteria. | Test report, failures, risks and untested areas. | Mark an unrun check PASS. |
| **GUP-07 — Evidence & PR Steward** | Read back files/branches, detect duplicate work, assemble one coherent PR and evidence index. | Diff, commit, test logs, registry and policy decisions. | PR payload, changed-path list, SHA and evidence ledger entry. | Create duplicate PRs or claim merge/deploy. |
| **GUP-08 — Memory & Audit** | Maintain append-only, non-sensitive decision and execution records. | Owner decisions, task/PR IDs, SHAs, checks and blockers. | Dated audit entry and traceable history. | Store secrets, raw private memory or silently rewrite history. |

### 4.1 Command and execution ownership

- **MT-00** is the proposed GUP coordinator slot.
- **MT-01 through MT-19** are logical worker partitions for bounded work planning.
- A Master Trigger partition is not a repository, agent process, GitHub team or permission grant.
- The repository partitioner and `control_plane.gup.build_gup_plan()` generate deterministic `PLAN_ONLY` assignments. GUP validates the task envelope, public records, dependency evidence and cycles, produces a stable run ID, and assigns eligible public targets to MT-01..MT-19. It rejects non-public inputs before planning and emits no non-public placeholders or counts. It has no GitHub client, network access, branch creation, commit creation, PR creation or dispatcher.
- The existing nine-member pilot roster is not automatically converted into active GUP workers by this PR.

## 4.2 Implemented GUP plan-only controller

`control_plane.gup.build_gup_plan(task, repositories, dependencies)` is the local GUP control function. It requires a task ID, objective, exact scope and acceptance criteria; accepts only PLAN_ONLY; checks that public records carry caller-supplied `ALLOWLISTED` and `VERIFIED` assertions; rejects every non-public input before creating a plan; validates dependency pointer shape and graph cycles; generates a deterministic run ID; and partitions eligible public work across MT-01..MT-19. The public plan manifest contains no non-public placeholders or counts. The planner does **not** fetch or inspect source files, resolve URLs, verify repository identity, or independently validate dependency/runtime claims.

The controller has no network or GitHub client. Its output explicitly disables API access, branch/commit/PR creation, workflow dispatch, cross-repository writes, auto-merge and deployment. GUP-05 implementation remains WAITING_FOR_OWNER. See `control_plane/gup.py` and `schemas/gup-run-plan.schema.json`.

## 5. Spider Web repository record contract

Every repository record used for future planning must have a stable identity and evidence status. Public records may include:

- canonical `owner/name`, repository URL and repository ID;
- verified visibility, fork/archive state and default branch;
- TheRules six-field README identity: **Repo Name, Job, Connects To, Input, Output, Rule**;
- declared hub/product role and source-of-truth boundary;
- actual technical dependencies, each with a source/evidence reference;
- README, build, test, security and live-status evidence;
- readiness state, assigned logical partition and last verification timestamp.

Non-public repository records are excluded from this public repository. No non-public identity, placeholder or cross-visibility inventory total is stored in the public graph.

**Dependency semantics:** `portfolio_link`, `declared_dependency`, `source_verified_dependency` and `runtime_verified_dependency` are different states. In this planner, `evidence_status: VERIFIED` and dependency relationship labels are **caller-supplied assertions**. The planner checks declared values, pointer format and graph consistency only; it does not fetch URLs, inspect referenced files, or independently establish source/runtime truth. `evidence_ref` must contain a non-empty source-relative path or a path below the source repository's GitHub URL. These labels must not be presented as independently verified by the planner.

## 6. Repository README and standards review

The GUP README audit checks each repository against TheRules' six-field identity contract and the Repository Operational README Standard. The audit must inspect the repository's actual purpose and implementation.

Minimum review:

1. Correct repository identity and owner.
2. One-sentence job and explicit non-goals.
3. Real connections and dependencies, with evidence; navigation links are not runtime integrations.
4. Inputs and outputs, including data classification.
5. Setup, local use, supported runtime and reproducible commands.
6. Architecture and code map matching the actual tree.
7. Security, privacy, secrets, licensing and third-party provenance.
8. Tests, workflows and exact evidence status.
9. Contribution, branch, PR and Owner approval rules.
10. Known limitations, blockers and next acceptance criteria.

A README-only improvement does not prove code quality, deployment or production readiness. Use `IMPLEMENTED`, `TESTED`, `MEASURED`, `VERIFIED`, `NOT TESTED`, `NOT VERIFIED` and `BLOCKED` precisely.

## 7. One-million Trigger architecture — implemented sparse address namespace

The canonical TheRules architecture defines:

`20 domains × 10 branches × 10 modules × 500 Trigger slots = 1,000,000 logical Trigger IDs`.

A Trigger ID is a registry identity. It is not a prompt, GitHub PR, commit, worker, running process, or simultaneous execution. One million logical IDs do not mean one million active tasks or measured capacity.

### 7.1 Historical one-billion discrepancy — resolved in this PR

Before this PR, the Spider Web `control_plane/logical_trigger_space.py`, its legacy tests and its address-space note defined **1,000,000,000 (one billion)** logical slots. TheRules' canonical Master Spider Web + GUP Blueprint and Master Trigger Contract specify **1,000,000 (one million)**.

This PR aligns the sparse address implementation, all affected regression tests and the legacy address-space note to the canonical one-million contract. The mismatch is therefore resolved in the PR branch. The address namespace is implemented locally; it does not materialize records or activate execution.

### 7.2 Capacity and execution truth

- The namespace formula is design arithmetic, not a throughput or hardware claim.
- GPU Style means bounded parallel-work design: independent tasks, controlled concurrency, batching, memory/resource limits and evidence collection. It does not claim physical GPU hardware or acceleration.
- No one-million Trigger records are materialized by this blueprint.
- No GUP scheduler, worker fleet, dispatch, retry engine, cross-repository GitHub App or live execution capacity is activated here.
- The existing repository partitioner distributes a verified repository manifest over MT-01..MT-19 in `PLAN_ONLY` mode; this is separate from the logical Trigger namespace.
- The 19 MT worker partitions are a local planning layout, distinct from the separate 200- or 500-controller arithmetic in TheRules. No 200/500 controller fleet is deployed or load-tested.

## 8. Operating lifecycle — no automation enabled

The future human-governed workflow is:

`OWNER REQUEST → INSPECT → CLASSIFY PUBLIC / PRIVATE → POLICY CHECK → README & SOURCE AUDIT → DEPENDENCY MAP → PLAN ONLY → OWNER AUTHORIZATION → ONE REPOSITORY-SCOPED BRANCH / COMMIT / PR → TEST & READ-BACK → OWNER REVIEW & MERGE → POST-MERGE VERIFY`

The local GUP planner stops at **PLAN_ONLY / Owner Review**. It does not dispatch, schedule, install, enable, or execute automation.

### 8.1 Rollout stages after separate Owner authorization

| Stage | Work | Exit evidence |
|---|---|---|
| 0 — Blueprint | Approve the architecture, roles, privacy split and trigger contract. | Owner-reviewed/merged blueprint and resolved contract decisions. |
| 1 — Inventory audit | Reconcile public and private visibility classes without exposing private identities. | Dated, deduplicated inventory evidence; private mapping remains private. |
| 2 — Readiness audit | Inspect each repository README, source, workflows, tests, licence and purpose. | Per-repository readiness record with explicit unknowns. |
| 3 — Dependency map | Verify real technical dependencies and critical order. | Evidence-backed graph; unknown edges remain unknown. |
| 4 — GUP team preparation | Map logical roles to approved human/AI/tool responsibilities and test each role boundary. | Role matrix, permission matrix, acceptance tests and Owner approval. |
| 5 — Small pilot | Only a separately authorized, small set; read-only first, then individually approved PRs. | Exact branch/commit/PR/check/read-back evidence. |
| 6 — Controlled expansion | Expand only after pilot gates pass; public and private lanes stay separate. | Owner-approved batch plan and per-target evidence. |

No stage automatically authorizes the next. A failed or unknown target is isolated; successful independent work is not falsely marked failed, and no batch-wide rollback is inferred.

## 9. Permission and safety model

| Action | Default status |
|---|---|
| Read public repository metadata and public files | Allowed when connector access permits. |
| Inspect private repository source or metadata | Not authorized by this public blueprint. |
| Draft plans, tests, schemas and PR-ready changes | Allowed within this PR's scope. |
| Modify another repository | Requires separate, exact Owner authorization. |
| Create target branches or child PRs | Requires separate, exact Owner authorization. |
| Dispatch GUP work or enable automation | **Disabled / not authorized by this PR.** The pre-existing manual `workflow_dispatch` entry point runs only the read-only validation job. |
| Read, create or rotate secrets / change permissions | Owner-only, separate authorization and secure workflow. |
| Merge, force-push, delete branches, write default branch | Prohibited for the AI partner. |
| Deploy, publish, change billing or external services | Owner-only, separate authorization. |

Fail closed on private visibility, ambiguous identity, unverified ownership, unexpected files, missing permissions, secret exposure, conflicting PRs, failed checks or unknown dependencies.

## 10. Memory and audit rules

This blueprint follows the DR-DK OS-AI Owner Memory & GitHub Operating Rules and Memory and Audit Ledger:

- Project memory is dated and append-only. Correct errors with a new correction record; do not silently rewrite history.
- Record task ID, UTC timestamp, request/scope, repository/branch, changed paths, commit SHA, PR URL/state, checks, merge SHA if any, blockers and Owner decisions.
- Public memory contains only curated, non-sensitive project facts. Never store credentials, tokens, private source, private repository identifiers or raw private conversations.
- Git memory, local SQLite evidence and Sovereign Cloud Memory are separate layers; do not claim they are fully synchronized.
- ChatGPT Memory is not the GitHub project ledger and is not proof of repository state.
- The latest Owner trigger freeze recorded in OS-AI remains authoritative for the existing personal trigger program; this one-million logical namespace is a separate architecture concept, not permission to renumber or replace that program.

## 11. Acceptance gates for this blueprint

| Gate | Required proof | Status in this PR |
|---|---|---|
| Public registry scope | Only public non-fork records are published; non-public inventory, opaque placeholders and cross-visibility totals are excluded. | PASS — REGISTRY + PRIVACY REGRESSION TESTS |
| Non-public data boundary | PR diff reviewed; no non-public identities, placeholders, source, metadata or visibility-specific counts are published. | PASS — REGISTRY + PRIVACY REGRESSION TESTS |
| GUP role clarity | Nine roles have duties, inputs, outputs and prohibited actions; plan-only pipeline and Owner gate are tested. | PASS — SPEC + REGRESSION TESTS |
| Spider Web contract | Public-only validation, non-public input rejection, evidence gates and dependency DAG validation implemented and tested. | PASS — PLAN_ONLY REGRESSION TESTS |
| README audit standard | Six-field identity and operational README checks defined; individual repository README audits remain a later Owner-authorized phase. | DESIGNED — FLEET AUDIT NOT RUN |
| One-million namespace | Canonical arithmetic, sparse resolver and boundary tests aligned to TheRules. | PASS — EXACT PR-HEAD CI / 114 PYTHON TESTS + GENERATED PLAN SCHEMA VALIDATION |
| No automation | The existing repository-scoped test workflow includes tests, schemas, docs and README path filters on pull requests and main-branch pushes; it performs registry/GUP schema JSON syntax checks, installs pinned `jsonschema==4.23.0`, runs tests and the bounded synthetic benchmark. The workflow retains a pre-existing `workflow_dispatch` manual entry point; that event runs only the same `contents: read` validation job and does not dispatch GUP or perform repository writes. No privileged workflow, GUP dispatcher, secret, permission expansion or target-repository change was introduced; the GUP planner has no network/write path. The CI actions are pinned to immutable upstream commit SHAs and checkout credentials are not persisted. | PASS — DIFF + EXACT-HEAD CI |
| Memory alignment | Append-only, non-sensitive, separated memory layers and evidence vocabulary defined; no portfolio-wide memory ingestion performed. | DESIGNED — FLEET AUDIT NOT RUN |
| Runtime / fleet execution | No live GUP or cross-repository execution is claimed. | NOT IMPLEMENTED / NOT TESTED |

### PR-head CI evidence — 2026-12-18

The previously audited head `b901ea380b1b22d5491ee3a39d46c81a1781a77c` passed Child PR SHA Integrity run `50299337357` (both jobs; 114 Python tests and Node tests), Master Trigger Partitioner run `50299337517`, and Safe SEO Spider Tests run `50299337461`. These runs are historical evidence for that exact SHA only; this follow-up commit requires new exact-head CI before merge consideration.


The authoritative run ID, exact current PR head SHA, test count, and benchmark measurements are recorded in the PR description after the final documentation commit. The run must be on the exact current PR head and show **SUCCESS** before this acceptance gate is treated as passed.

CI installs the pinned `jsonschema==4.23.0` dependency, checks registry and GUP schema JSON syntax, compiles the Python control-plane/test code, runs the full Python suite, and runs the bounded synthetic GUP benchmark. Tests include generated-plan Draft 2020-12 schema validation, rejection of a privileged execution flag, and rejection of empty dependency evidence paths.

Benchmark evidence is synthetic/local only. It is not GPU measurement, portfolio-wide audit, non-public source inspection, production load testing, live fleet execution, or evidence that caller-supplied source assertions are independently true.

## 12. Sources of truth reviewed

- [TheRules — Master Spider Web + GUP Blueprint](https://github.com/TRTT-VOYAGE/TheRules/blob/main/docs/architecture/MASTER-SPIDER-WEB-GUP-GITOPS-BLUEPRINT.md)
- [TheRules — Master Trigger Contract](https://github.com/TRTT-VOYAGE/TheRules/blob/main/docs/architecture/MASTER-TRIGGER-CONTRACT.md)
- [GUP Plan-Only Controller code](../control_plane/gup.py)
- [GUP Run Plan JSON Schema](../schemas/gup-run-plan.schema.json)
- [TheRules — Owner-Governed GitOps Pipeline](https://github.com/TRTT-VOYAGE/TheRules/blob/main/docs/governance/OWNER-GOVERNED-GITOPS-PIPELINE.md)
- [TheRules — Repository Operational README Standard](https://github.com/TRTT-VOYAGE/TheRules/blob/main/104-REPOSITORY-OPERATIONAL-README-STANDARD.md)
- [DR-DK OS-AI — Owner Memory & GitHub Operating Rules](https://github.com/TRTT-VOYAGE/DR-DK-SOVEREIGN-AI-OS/blob/main/governance/docs/OWNER-MEMORY-AND-GITHUB-RULES.md)
- [DR-DK OS-AI — Memory and Audit Ledger](https://github.com/TRTT-VOYAGE/DR-DK-SOVEREIGN-AI-OS/blob/main/resources/wiki/Memory-and-Audit-Ledger.md)
- [Spider Web — Public Repository Fleet Registry](../config/public_repository_fleet.json)
- [Spider Web — GUP pilot team manifest](../config/gup_team_nine_repo.json)
- [Spider Web — Master Trigger Partitioner](MASTER-TRIGGER-PARTITIONER.md)
- [Spider Web — current logical Trigger address-space implementation](../control_plane/logical_trigger_space.py)

---

**ABU TAHER — OWNER / SYSTEM BUILDER**\
**DIAMOND KING — AI ENGINEERING PARTNER**\
**GUP PLAN_ONLY CONTROLLER · NO AUTOMATION · OWNER MERGES**
