# C-01 — Spider Web / GUP Architecture Reconciliation

**Child ID:** `C-01`  
**Parent:** [Mother PR #41](https://github.com/TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB/pull/41)  
**Repository:** `TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB`  
**Base:** `feat/gup-spider-web-mother-control-plane-20261218`  
**Feature branch:** `child/c01-architecture-reconciliation-20261218`  
**Authorization:** `TRTT-GUP-SPIDER-WEB-ECOSYSTEM-002`  
**Scope:** Documentation-only architecture/source-map reconciliation in this repository.  
**Execution mode:** `PLAN_ONLY`; no runtime activation.

> HUMAN LEADS. AI ASSISTS. GITHUB PROVES.

## 1. Purpose

Record one evidence-led map of the existing Spider Web / GUP architecture so later Child PRs extend the existing implementation instead of creating parallel controllers, registries, schemas or diagrams.

This document is a source map and reconciliation record. It does not claim that the components are deployed, connected as a live service, or executing work autonomously.

## 2. Canonical responsibility map

| Component | Canonical responsibility | Current evidence / implementation | Boundary |
|---|---|---|---|
| ABU TAHER | Owner, scope, priority, approval and merge | Mother / Child operating model in `README.md` and Mother roadmap | Human decision-maker; assistant does not merge the Mother PR |
| TheRules | Governance, privacy, GitOps and authorization policy | External governance repository linked by the Discovery docs | Policy source; not the Discovery runtime |
| Discovery Hub | Spider Web public registry, architecture, GUP planning contracts, schemas and evidence docs | This repository | Implementation home for this workstream |
| GUP | Validate supplied public records and build deterministic plans | `control_plane/gup.py`; `schemas/gup-run-plan.schema.json`; `control_plane/gup_benchmark.py` | Local, offline `PLAN_ONLY`; no network or repository writes |
| GUP Core Contract | Fail-closed validation of caller-supplied records and evidence assertions | `control_plane/gup_core_contract.py`; `schemas/gup-core-contract.schema.json` | Does not independently fetch or verify evidence |
| Spider Web registry | Public repository inventory and declared relationships | `config/public_repository_fleet.json`, `config/gup_104_repository_operating_model.json`, registry documentation | Public discovery metadata; graph edges are not runtime dependencies |
| Spider crawler | Bounded, allowlist-only, read-only website metadata inspection | `spider/crawler.py` | Network-capable code exists, but this Child PR does not run or activate it |
| MT-00…MT-19 | Coordinator plus logical planning partitions | `control_plane/gup.py`; architecture SVG `02-logical-mt-layout.svg` | Logical slots only; no physical GPU or deployed worker claim |
| Target repositories | Own source, product behavior, tests, release and deployment | Six-hub map and repository links | Each cross-repository change requires its own applicable authorization and PR |

## 3. Existing source-of-truth map

| Concern | Reuse this existing source | Reconciliation rule |
|---|---|---|
| Overall system and authority | `docs/GUP-SPIDER-WEB-104-REPOSITORY-MASTER-BLUEPRINT.md` | Use for the high-level responsibility model; do not duplicate it in another master blueprint |
| Mother / Child delivery | `docs/GUP-SPIDER-WEB-MOTHER-CONTROL-PLANE-ROADMAP.md` | This is the delivery topology for the current Mother PR |
| GUP planning behavior | `control_plane/gup.py` | Treat implementation behavior as authoritative over aspirational prose |
| GUP output contract | `schemas/gup-run-plan.schema.json` | Keep schema changes paired with a separately scoped implementation proposal |
| Fail-closed input gate | `control_plane/gup_core_contract.py` and `schemas/gup-core-contract.schema.json` | Caller assertions are not independent provenance verification |
| Public portfolio model | `config/gup_104_repository_operating_model.json` and `config/public_repository_fleet.json` | Preserve dated snapshot and visibility boundaries; re-verify before future assignments |
| Website crawler | `spider/crawler.py` | Do not confuse crawler code with an approved or running crawl |
| Logical performance experiment | `control_plane/gup_benchmark.py` | Synthetic local planner benchmark only; not GPU or fleet throughput evidence |
| Visual architecture | `assets/architecture/01-master-architecture.svg` through `05-evidence-dependency-model.svg` | Existing SVGs remain the visual references; do not create competing diagrams for the same views |
| Six public operating hubs | `docs/SIX-PUBLIC-OPERATING-HUBS.md` and `assets/architecture/04-six-hub-map.svg` | Navigation/responsibility map only; not proof of technical integration |

## 4. Architecture diagram reconciliation

1. **01 — Master architecture:** Owner and governance lead into GUP planning and logical MT planning; Spider Web and target repositories are distinct responsibility areas. The diagram explicitly says it does not imply live cross-repository execution.
2. **02 — Logical MT layout:** MT-00 is the coordinator; MT-01…MT-19 are logical planning partitions. The code's worker partition identifiers are MT-01…MT-19. These are not physical GPUs or active workers.
3. **03 — GUP control plane:** GUP-00…GUP-08 are logical responsibilities, not nine deployed autonomous agents.
4. **04 — Six hubs:** the six repositories are grouped by intended responsibility and navigation. The diagram explicitly does not prove technical integration.
5. **05 — Evidence / dependency model:** a public registry record does not itself verify source, runtime, or a repository dependency; assignment requires separate evidence.

The existing five SVGs are complementary views of one architecture. This Child PR does not replace or redraw them.

## 5. Reconciled terminology and known drift

### 5.1 Planning target versus observed inventory

The legacy filename `GUP-SPIDER-WEB-104-REPOSITORY-MASTER-BLUEPRINT.md` contains “104” as a planning/document identifier. The current public operating model records a dated snapshot of 89 public non-fork repositories (2026-12-18). The number in a filename must not be presented as a verified current fleet count or a controller limit.

The GUP planner's `MAX_PORTFOLIO_TARGETS = 256` is a software input guard, not evidence that 256 repositories exist or have been audited.

### 5.2 Legacy control-plane repository label

`docs/MASTER-TRIGGER-CONTROL-PLANE-FOUNDATION.md` names an earlier repository, `TRTT-VOYAGE/GitHub-SEO-Spider-Web-`, as its control-plane repository. The current Mother roadmap and README identify `TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB` as the implementation home for the present Spider Web / GUP workstream. Treat the older label as historical document context, not as an instruction to create a second control plane. Updating that legacy document is outside this Child PR's scope.

### 5.3 “Verified” input labels

The GUP planner validates caller-supplied values such as `visibility=PUBLIC`, `eligibility=ALLOWLISTED` and `evidence_status=VERIFIED`; it does not independently query GitHub or verify evidence sources. The Core Contract likewise treats `verified=True` as a caller assertion. Later provenance work must add independent verification before these labels can authorize stronger decisions.

### 5.4 Crawler capability versus activation

`spider/crawler.py` contains bounded HTTP fetching, explicit domain allowlisting, public-address checks, robots handling and read-only metadata extraction. The presence of network-capable code is not approval to run it. No crawler invocation, DNS lookup, HTTP request, workflow dispatch or live scan was performed for this Child PR.

### 5.5 PLAN_ONLY versus execution

The GUP planner emits `PLAN_ONLY` plans and an execution policy with network, GitHub API, branch creation, commit creation, PR creation, workflow dispatch, cross-repository writes, auto-merge and deployment disabled. A generated plan is not a dispatched job. MT partitions and GUP roles remain logical planning constructs.

## 6. Dependency interpretation

Use these labels consistently:

- **Repository-local source dependency:** supported by inspected source/configuration references in the same repository.
- **Declared external relationship:** a link or owner-provided relationship that has not been independently proven from source.
- **Verified technical dependency:** only when direct, current source evidence supports the exact relationship and its scope.
- **Runtime/API/data/deployment dependency:** never infer from a README link, six-hub grouping, diagram connector or registry edge alone.

The current GUP dependency planner validates declared endpoints, relationship labels, evidence-pointer shape and graph acyclicity. Its own docstring states that it does not independently verify the source claims.

## 7. Child PR sequence alignment

The existing Mother roadmap remains the planning authority for C-01 through C-10. This reconciliation closes only the documentation/source-map portion of C-01. It does not implement the later workstreams.

| Next workstream | Reconciled dependency |
|---|---|
| C-02 — Mother / Child manifest contract | Build on the existing Mother roadmap and current GUP schemas; do not fork a competing manifest |
| C-03 — Public inventory evidence adapter | Reuse the current public fleet registry and preserve explicit public-only boundaries |
| C-04 — Dependency and provenance validator | Extend current dependency checks; add independent provenance rather than trusting caller labels |
| C-05 — GUP plan compiler | Extend `control_plane/gup.py` and its schema; avoid a second planner |
| C-06 — MT partition planner | Reuse MT-00…MT-19 semantics already implemented in the GUP planner |
| C-07 — Child PR evidence pack | Reuse Mother / Child metadata and exact-SHA evidence requirements |
| C-08 — Recovery and reconciliation | Preserve append-only history; no force-push, rewrite or branch deletion |
| C-09 — CI quality gates | Requires separate authorization; no workflow or test execution is part of this Child PR |
| C-10 — Controlled integration adapter | Requires separate explicit governance authorization; currently outside the permitted execution boundary |

## 8. Scope and evidence record

**Changed path:** `docs/GUP-SPIDER-WEB-ARCHITECTURE-RECONCILIATION.md`

**Inspected source paths:** the Mother roadmap, README, master blueprint, Master Trigger foundation, GUP Core Contract documentation, GUP planner, GUP Core Contract module, GUP plan schema, operating-model JSON, synthetic benchmark, crawler and five existing architecture SVGs.

**Tests / workflows:** `NOT RUN — OWNER INSTRUCTION`. No test, benchmark, crawler, workflow, DNS lookup, HTTP request or external service was invoked.

**Security / privacy review:** documentation-only; no credentials, tokens, private repository identifiers, personal data or non-public source included. No network or production action performed.

**Limitations:** this is a source-map reconciliation based on the inspected repository files. It does not independently verify remote repository dependencies, crawler behavior, inventory freshness beyond the dated snapshot, or runtime integration.

**Owner action:** review this Child PR and decide whether to merge it into the Mother branch. The Mother PR #41 remains open and is not merged by the assistant.
