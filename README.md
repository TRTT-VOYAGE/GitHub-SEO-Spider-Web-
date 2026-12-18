# TRTT VOYAGE Discovery Hub

<div align="center">

<a href="https://github.com/TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB/blob/main/SYSTEM%20MAP.jpeg"><img src="https://raw.githubusercontent.com/TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB/main/SYSTEM%20MAP.jpeg" alt="TRTT Voyage TRTT VOYAGE Discovery Hub system map" width="100%" /></a>

**TRTT VOYAGE · DISCOVERY HUB**
**HUMAN LEADS. AI ASSISTS. GITHUB PROVES.**

</div>

> **One-line purpose:** A public, evidence-led directory for discovering TRTT Voyage repositories, with a separate opt-in, bounded, read-only crawler for inspecting authorized websites' basic SEO metadata.

## 0. Owner's visual master dashboard — GitHub / GUP / GPU plan

> **Purpose:** Let ABU TAHER inspect the public-facing portfolio map, logical GPU/MT plan, GUP responsibilities, evidence state and approval gates before deciding whether to merge PR #39.
>
> **Important truth label:** “GPU plan” here means the proposed logical planning/allocation architecture. This repository does **not** prove that physical GPUs, 20 deployed workers, live GUP agents, or automated cross-repository execution exist. The implemented controller is local and `PLAN_ONLY`.

### At-a-glance — dated public evidence

| View | Current evidence | What it does not prove |
|---|---|---|
| Public Spider Web registry | **89 public, non-fork repository records**, observed 2026-12-18 | Complete account inventory, private-repository totals, code audit or live integration |
| Logical Trigger address space | **1,000,000 sparse logical addresses** | One million active jobs, stored records or executions |
| Master Trigger layout | **MT-00 coordinator + MT-01…MT-19 planning partitions** | 20 physical GPUs or deployed worker agents |
| GUP roles | **GUP-00…GUP-08** documented responsibilities | Nine running agents or autonomous permissions |
| GUP controller | Local deterministic **PLAN_ONLY** planner | GitHub API writes, dispatch, child-PR creation, merge or deployment |
| Child PR SHA guard | Exact-head and merge-candidate identity checks implemented; current PR head CI evidence linked below | Zero failures, guaranteed runner availability or enforced branch protection |
| Fleet audit | Public metadata / registry snapshot only | Full source, security, README and runtime audit of every repository |

### The six public operating hubs

These are responsibility groupings and navigation links—not six merge authorities and not proof of technical integration.

| Hub | Repository | Intended responsibility |
|---|---|---|
| **Governance** | [TheRules](https://github.com/TRTT-VOYAGE/TheRules) | Owner rules, privacy, GitOps policy and evidence contracts |
| **Factory / OS-AI** | [DR-DK SOVEREIGN AI OS](https://github.com/TRTT-VOYAGE/DR-DK-SOVEREIGN-AI-OS) | Future governed orchestration and engineering workflow |
| **Discovery** | [TRTT-VOYAGE-DISCOVERY-HUB](https://github.com/TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB) | Public repository directory, Spider Web map and PLAN_ONLY planning |
| **CRM Product** | [TRTT-CLIENTFLOW](https://github.com/TRTT-VOYAGE/TRTT-CLIENTFLOW) | CRM product source and product runtime |
| **Publishing** | [TRTT-Voyage-Publishing-Website](https://github.com/TRTT-VOYAGE/TRTT-Voyage-Publishing-Website) | Publishing website and editorial workflow |
| **Presentation** | [TRTTVOYAG-BLOG-THEME-DESIGH-TEST-AND-DAILY-UPDATE-CENTER](https://github.com/TRTT-VOYAGE/TRTTVOYAG-BLOG-THEME-DESIGH-TEST-AND-DAILY-UPDATE-CENTER) | Blog theme, presentation and UI work |

### Master architecture — who decides, plans and owns code

```mermaid
flowchart TD
    OWNER["ABU TAHER<br/>Owner · priority · approval · merge"] --> RULES["TheRules<br/>Governance · privacy · GitOps"]
    RULES --> GUP["GUP-00…GUP-08<br/>Local PLAN_ONLY planning"]
    GUP --> WEB["Spider Web<br/>Public registry + evidence graph"]
    WEB --> MT["Master Trigger layout<br/>MT-00 coordinator"]
    MT --> PARTS["MT-01…MT-19<br/>Logical planning partitions"]
    PARTS --> TARGETS["Individually approved target repositories"]
    TARGETS -. "separate scoped PRs only" .-> OWNER
    OS["DR-DK SOVEREIGN AI OS<br/>Future Factory / orchestration"] -. "planned coordination" .-> GUP
```

**Read the arrows carefully:** the diagram describes responsibility and intended information flow. The implemented GUP and MT tools produce local plans only; they do not call GitHub, create target branches, open child PRs, or execute work. Every target repository remains its own source of truth.

### GPU / Master Trigger logical layout

| Logical slot | Planned responsibility | Current state |
|---|---|---|
| **MT-00** | Coordinator / plan assembly; receives no repository targets | Documented planning role |
| **MT-01…MT-19** | 19 bounded worker partitions for eligible, verified public targets | Deterministic local partition plan only |
| **Trigger address space** | 20 × 10 × 10 × 500 = **1,000,000** logical addresses | Sparse resolver implemented; zero records materialized |

The partitioner accepts only canonical repository names with `eligibility: ALLOWLISTED` and `evidence_status: VERIFIED`. It rejects malformed, duplicate, unapproved or unverified records. The documented 104-target value is a planner capacity limit—not evidence that 104 targets have been inventoried, approved or loaded. See [Master Trigger Partitioner](docs/MASTER-TRIGGER-PARTITIONER.md) and [Logical Trigger Address Space](docs/ONE-BILLION-LOGICAL-TRIGGER-ADDRESS-SPACE.md).

### GUP responsibility map

| Role | Planned responsibility | Authority boundary |
|---|---|---|
| **GUP-00** | Owner intake, task scope and acceptance | Cannot invent approval |
| **GUP-01** | Public Spider Web registry and provenance | Public records only |
| **GUP-02** | Governance, privacy, safety and licence checks | Cannot grant itself privileges |
| **GUP-03** | Repository readiness and README inspection | Reports evidence; does not claim unrun audits |
| **GUP-04** | Dependency validation and ordering | Checks supplied assertions/graph shape; does not independently prove external dependencies |
| **GUP-05** | Owner approval gate | Waits for explicit Owner decision |
| **GUP-06** | Quality, tests and SHA evidence | Reports exact commit-bound results |
| **GUP-07** | PR preparation and evidence package | No self-approval or merge |
| **GUP-08** | Audit ledger and status reporting | Records PASS / FAIL / NOT TESTED / NOT VERIFIED / BLOCKED |

These are nine documented logical responsibilities—not nine deployed agents. See the [GUP + Spider Web Master Blueprint](docs/GUP-SPIDER-WEB-104-REPOSITORY-MASTER-BLUEPRINT.md).

### Public Spider Web — inspect the actual repository list

- [Open the public repository directory](https://github.com/TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB) — browse the searchable directory UI.
- [Open the public graph JSON](https://github.com/TRTT-VOYAGE/TheRules/blob/main/registry/public-spider-web-graph.json) — inspect the dated public-only node records and relationship semantics.
- [Open the six-hub governance and architecture contract](https://github.com/TRTT-VOYAGE/TheRules/blob/main/docs/104-REPOSITORY-SPIDER-WEB-EXECUTION-CONTRACT.md).

The graph's edges are public portfolio/navigation relationships. They are **not** technical dependency proofs, runtime connections, shared databases, deployed services or evidence that repositories have been code-audited. Unclassified repositories remain unclassified until their README/source is inspected. Non-public repository identities and counts are intentionally not shown.

### Readiness and evidence gates

| Gate | Status at this README update | Evidence / next requirement |
|---|---|---|
| Public registry privacy | **PASS — current public snapshot** | Public-only records; strict registry-key validation and negative regression test |
| GUP planner | **PASS — PLAN_ONLY tests** | Local deterministic planning; no remote execution |
| MT partitioner | **PASS — PLAN_ONLY tests** | Allowlist + verified-evidence input contract |
| Trigger resolver | **PASS — sparse implementation** | One-million address space; zero materialized records |
| Exact PR HEAD SHA | **CHECK LIVE PR STATUS** | The latest-head result is shown on the [PR #39 Checks tab](https://github.com/TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB/pull/39/checks); each new commit requires fresh evidence. |
| Merge candidate SHA | **CHECK LIVE PR STATUS** | The latest-head result is shown on the [PR #39 Checks tab](https://github.com/TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB/pull/39/checks); verify exact SHA and ordered parents. |
| Master Trigger Partitioner CI | **CHECK LIVE PR STATUS** | [PR #39 Checks tab](https://github.com/TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB/pull/39/checks) — verify the latest head. |
| Safe SEO Spider CI | **CHECK LIVE PR STATUS** | [PR #39 Checks tab](https://github.com/TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB/pull/39/checks) — verify the latest head. |
| Branch protection / required checks | **NOT ENFORCED / NOT VERIFIED** | Owner must inspect repository Settings → Branches / Rulesets; read access to branch protection was denied |
| Full public fleet source/security audit | **NOT DONE** | Audit each repository independently with exact-SHA evidence |
| Live GUP dispatch / child PR orchestration | **NOT IMPLEMENTED** | Separate design, threat model, permission review and explicit Owner authorization required |
| Physical GPU capacity / production load | **NOT TESTED** | No hardware inventory, live GPU benchmark or fleet-scale load test claimed |
| Production deployment / runtime integration | **NOT VERIFIED** | Product-specific deployment and integration acceptance required |

### Owner approval and merge flow

```mermaid
flowchart TD
    A["AI inspects and prepares one scoped change"] --> B["Exact-head tests + diff + privacy review"]
    B --> C{"All applicable evidence PASS?"}
    C -- "No" --> D["STOP · fix or mark BLOCKED / NOT TESTED"]
    C -- "Yes" --> E["Open / update the scoped PR"]
    E --> F["ABU TAHER reviews the exact PR head"]
    F --> G{"Explicit approval for this PR?"}
    G -- "No" --> H["WAITING FOR OWNER · no merge"]
    G -- "Yes" --> I["Owner performs the merge"]
    I --> J["Read back merge commit and changed files"]
```

**Owner rule:** AI may prepare evidence and PRs within the applicable repository rules. AI must never self-approve or merge. Each PR requires the Owner's explicit approval for that specific PR and target repository. For PR #39, ABU TAHER has stated that he alone will perform the merge.

### PR #39 review panel — current evidence snapshot

- **PR:** [#39 — Public Spider Web master blueprint](https://github.com/TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB/pull/39)
- **Exact head:** always read the live PR #39 metadata; do not rely on a SHA copied into this README.
- **State:** OPEN / NOT MERGED at the last verified read-back.
- **Scope rating:** 100% applies only to the documented GUP + Spider Web BLUEPRINT / PLAN_ONLY deliverable scope—not the whole OS-AI, fleet, GPU hardware, production or live automation.
- **Current-head CI:** status is commit-specific. Verify all required workflow runs on the live PR head in the [PR #39 Checks tab](https://github.com/TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB/pull/39/checks).
- **Owner action:** inspect the latest diff and confirm the current head and checks in GitHub before personally merging. Any new commit invalidates previous exact-head CI evidence until fresh runs pass.

### Read this dashboard with the detailed source documents

1. [GUP + Spider Web master blueprint](docs/GUP-SPIDER-WEB-104-REPOSITORY-MASTER-BLUEPRINT.md)
2. [Master Trigger partitioner contract](docs/MASTER-TRIGGER-PARTITIONER.md)
3. [Child PR SHA integrity blueprint](docs/CHILD-PR-SHA-INTEGRITY-FAIL-CLOSED-BLUEPRINT.md)
4. [Public repository directory data contract](docs/PUBLIC-REPOSITORY-DIRECTORY.md)
5. [TheRules execution contract](https://github.com/TRTT-VOYAGE/TheRules/blob/main/docs/104-REPOSITORY-SPIDER-WEB-EXECUTION-CONTRACT.md)

---

## Repository identity — TheRules six-field contract

> **Repo Name:** `TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB`
> **Job:** Discovery Hub — publish public repository navigation, consume the approved public portfolio registry, and provide a deterministic local GUP plan-only controller, repository partition planner, sparse Trigger address resolver and opt-in read-only SEO metadata crawler.
> **Connects To:** [TheRules public Spider Web graph](https://github.com/TRTT-VOYAGE/TheRules/blob/main/registry/public-spider-web-graph.json) as a read-only public data source; [TheRules GitOps policy](https://github.com/TRTT-VOYAGE/TheRules/blob/main/docs/governance/OWNER-GOVERNED-GITOPS-PIPELINE.md) as governance. These are registry/data and policy relationships, not permission to write to other repositories.
> **Input:** Owner-defined task envelopes, public allowlisted repository records with caller-supplied evidence-status assertions and dependency references that are structurally checked but not independently verified, public registry JSON and explicitly supplied website start URLs plus hostname allowlists for crawler runs.
> **Output:** A searchable public directory, deterministic GUP run manifests and MT partition plans, sparse one-million Trigger addresses, and local SEO metadata JSON. No GUP output changes a remote repository or website.
> **Rule:** Follow [TheRules — Owner-Governed GitOps Pipeline](https://github.com/TRTT-VOYAGE/TheRules/blob/main/docs/governance/OWNER-GOVERNED-GITOPS-PIPELINE.md) and the [Repository Operational README Standard](https://github.com/TRTT-VOYAGE/TheRules/blob/main/104-REPOSITORY-OPERATIONAL-README-STANDARD.md).

## 1. What this repository is — and is not

TRTT VOYAGE Discovery Hub is the **Discovery Hub** in the TRTT Voyage six-hub portfolio. It helps a visitor find public projects and understand their documented portfolio roles. It also contains local plan-only control-plane tools: the deterministic GUP run planner, the Master Trigger repository partition planner, the sparse one-million Trigger address resolver, and a bounded website metadata crawler.

**It is:**
- A static public directory (`index.html`) with search/filter behavior and public repository links.
- A consumer of TheRules' public-only repository graph; the browser reads the public raw JSON snapshot without GitHub credentials.
- A local `PLAN_ONLY` GUP controller that validates task scope, public-only boundaries, evidence and dependency order, then emits deterministic work plans.
- A local `PLAN_ONLY` repository partition planner and sparse one-million Trigger address resolver.
- A local, opt-in crawler that inspects server-delivered HTML metadata on websites the operator is authorized to inspect.

**It is not:**
- The DR-DK SOVEREIGN AI OS, a live multi-repository dispatcher, or an autonomous PR/merge agent.
- A full browser crawler, JavaScript renderer, vulnerability scanner, SEO ranking engine, or guarantee of Google ranking/traffic.
- A source-code audit of the repositories shown in the directory.
- Permission to create, edit, rename, archive, or deploy other repositories.

## 2. Role in the “1 Prompt = 1 Master PR” system

The intended responsibility split is:

| Layer | Responsibility |
|---|---|
| **TheRules — Governance** | Defines Owner authority, security/privacy boundaries, required approvals, evidence and GitOps rules. |
| **DR-DK SOVEREIGN AI OS — Factory / Orchestration** | Owns the proposed Master PR workflow: task scope, execution coordination, validation, PR preparation and evidence collection under Owner authorization. |
| **TRTT VOYAGE Discovery Hub — Discovery** | Supplies public target discovery, repository metadata links and a deterministic plan-only partition of an explicitly verified/allowlisted manifest. |
| **Target repository — Implementation** | Receives its own scoped change through its own branch and PR; it owns its code and product behavior. |

### What is implemented here

`control_plane.partitioner.build_partition_plan()` accepts repository records only when each has a canonical `owner/name`, `eligibility: ALLOWLISTED` and `evidence_status: VERIFIED`. It rejects malformed names, duplicates, unapproved targets, unverified evidence and inventories above its configured maximum. It sorts targets deterministically and creates logical slots `MT-00` through `MT-19`.

- `MT-00` is a coordinator slot and receives no repository targets.
- `MT-01` through `MT-19` are planning partitions.
- The partitioner distributes the supplied allowlisted manifest deterministically across bounded logical worker partitions.
- The planner always returns `mode: PLAN_ONLY`; it has no GitHub client, credentials or repository-write operation.

**Master PR boundary:** Spider Web helps identify and partition candidate public targets. It does **not** create the Master PR, dispatch worker agents, create branches, open child PRs, merge, or deploy. Those actions require a separately implemented and authorized orchestration workflow. Do not describe the partition plan as an executed batch.

## 3. Connection to TheRules

TheRules has two distinct connections to this repository:

1. **Governance:** this repository links to TheRules' Owner-Governed GitOps Pipeline and README standard. Changes must use a focused feature branch and PR; the Owner reviews and approves every merge. TheRules policy does not grant standing cross-repository write permission.
2. **Public registry data:** the directory page reads `registry/public-spider-web-graph.json` from TheRules' public raw-content endpoint. This is a read-only data flow. The page filters and displays public records; it does not request credentials or write back to TheRules.

The public graph defines its edges as portfolio-directory links, not technical dependencies or proof of runtime integration. A listed repository is not thereby code-audited, deployed, secure, or operational. If the registry cannot be fetched, the directory has a fallback message and curated links.

Useful canonical references:
- [TheRules public Spider Web graph](https://github.com/TRTT-VOYAGE/TheRules/blob/main/registry/public-spider-web-graph.json)
- [TheRules Owner-Governed GitOps Pipeline](https://github.com/TRTT-VOYAGE/TheRules/blob/main/docs/governance/OWNER-GOVERNED-GITOPS-PIPELINE.md)
- [TheRules Repository Operational README Standard](https://github.com/TRTT-VOYAGE/TheRules/blob/main/104-REPOSITORY-OPERATIONAL-README-STANDARD.md)

## 4. Install and use — step by step

### Requirements

- Git.
- Python 3.12 for the crawler and Python test suite.
- Node.js for the static-directory JavaScript test.
- The crawler itself uses only the Python standard library. The GUP JSON Schema test suite additionally requires the pinned `jsonschema==4.23.0` package.

### A. Get the repository

```bash
git clone https://github.com/TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB.git
cd TRTT-VOYAGE-DISCOVERY-HUB
python --version
```

Use Python 3.12 for parity with the crawler test workflow. If your system uses `python3`, replace `python` with `python3` in the commands below.

### B. Preview the public directory locally

```bash
python -m http.server 8000
```

Open `http://localhost:8000` in your browser. This serves the static files from your local checkout; it does not deploy the site or modify GitHub.

### C. Run the SEO crawler in safe plan-only mode first

```bash
python -m spider.crawler --start-url https://example.com/ --allow-domain example.com
```

Without `--run`, the crawler validates the supplied start URL and hostname allowlist, prints a `PLAN_ONLY` JSON plan, and makes **no network request**.

### D. Run a bounded crawl only when authorized

Replace the example domain with a website you own or are explicitly authorized to inspect:

```bash
python -m spider.crawler --start-url https://example.com/ --allow-domain example.com --run --max-pages 20 --max-depth 1 --delay-seconds 1
```

The report is JSON printed to standard output. You may save it locally with shell redirection, for example `> seo-report.json`. The crawler uses GET requests only, checks `robots.txt`, rejects non-public IP destinations and hosts outside the allowlist, does not follow redirects, and applies request/response limits. Robots rules are not legal permission; obtain authorization and follow the target site's terms and applicable law.

### E. Install the GUP test dependency and run the tests

The GUP controller tests validate generated run plans against the Draft 2020-12 JSON Schema. Install the same pinned validator used by CI:

```bash
python -m pip install jsonschema==4.23.0
```

Then run the repository test suites:

```bash
python -m compileall -q control_plane spider tests
python -m unittest discover -s tests -v
node --test tests/public-repository-directory.test.cjs
```

The Python suite covers the GUP planner, Trigger address resolver, crawler, partitioner, registry and readiness-related modules. The Node test covers the public directory behavior. The crawler tests use injected/fake transport; they are not a live website crawl.

## 5. Position in the Owner-designated portfolio

- **Portfolio hub:** `discovery` — one of the six operating hubs, alongside Factory, Governance, CRM Product, Publishing and Presentation.
- **Public graph position:** one of the **89 public non-fork repository records** in TheRules public graph snapshot observed on 2026-12-18. This is a membership statement, not a rank or maturity score.
- **Public-only registry:** the Spider fleet configuration contains public repository records only. Non-public inventory, opaque placeholders, visibility-specific counts and cross-visibility totals are excluded.
- **Evidence caveat:** the current main-branch fleet configuration's source-query metadata is inconsistent with its 89 registered public nodes. [PR #35](https://github.com/TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB/pull/35) proposes reconciling the query and onboarding counts; it remains a separate Owner-review item until merged.
- **This repository's node status in the current fleet config:** `DISCOVERED`, `onboarding: NOT_STARTED`, `gup_role: UNASSIGNED`, `role implementation: NOT_CODE_VERIFIED`, `live status: NOT_TESTED`.

Therefore, Spider Web is **one public Discovery repository within the Owner-designated portfolio**. It is not “repository number one”, does not own other repositories, and is not proof that the portfolio is integrated or operational. Public counts are dated evidence, not a real-time guarantee.

## 6. Architecture and code map

| Path | Responsibility |
|---|---|
| `index.html` | Static directory UI, public repository cards, search/filter and public graph loading. |
| `spider/crawler.py` | Bounded, allowlist-only, read-only SEO metadata crawler and CLI. |
| `control_plane/gup.py` | Deterministic GUP task planner; validates public/private lanes and evidence-backed dependencies, then emits a read-only run manifest. |
| `control_plane/partitioner.py` | Deterministic `PLAN_ONLY` Master Trigger repository partition planner. |
| `control_plane/logical_trigger_space.py` | Sparse one-million logical Trigger address resolver; materializes zero records. |
| `config/public_repository_fleet.json` | Public-only fleet snapshot; non-public inventory and cross-visibility totals are excluded. |
| `config/public_fork_repository_index.json` | Separate index of public forks; forks are not the non-fork operational fleet. |
| `config/gup_team_nine_repo.json` | GUP pilot team manifest; membership/roles must not be treated as live agent capability. |
| `schemas/` | JSON contracts for registry, partition plans, the GUP operating model and GUP run manifests. |
| `tests/` | Python unit tests and Node directory tests. |
| `docs/` | Detailed crawler, directory, architecture, fleet, trigger and evidence documentation. |
| `.github/workflows/` | Repository-scoped tests, audits, Pages workflow and privileged administrative workflows. |

## 7. Security, privacy and workflow permissions

### Crawler boundary

- Explicit start URL and hostname allowlist are required.
- HTTP/HTTPS only; URL credentials, IP-literal hosts and non-standard ports are rejected.
- DNS results are checked and non-public IP addresses are rejected before requests.
- `robots.txt` is checked; unavailable/error responses fail closed, while HTTP 404 means no robots file was published.
- GET only; no forms, authentication, JavaScript execution, redirects or remote content changes.
- Default mode is `PLAN_ONLY`; network activity requires the explicit `--run` flag.
- The crawler reports title, meta description, canonical URL, H1 count, HTTP status and content type. It does not store full page bodies or claim ranking improvements.

### Directory and repository privacy

- The browser consumes public registry data only; it does not request a GitHub token.
- Private repository identifiers and metadata must never be copied into this public README, page, issue, workflow log or artifact.
- Repository names, diagrams and directory links do not establish technical dependencies or operational status.

### Privileged GitHub workflows — read before use

This repository also contains administrative workflows separate from the public directory and local crawler. In particular, `create-10-trtt-project-repositories.yml`, `create-12-curated-trtt-repositories.yml`, `create-trtt-gitops-evidence-ledger.yml` and `owner-approved-repository-creation-proof.yml` reference the `TRTT_GITHUB_TOKEN` secret and contain repository-creation operations. Some have manual dispatch and/or workflow-file push triggers. They can create public repositories and are **not required** for directory preview, crawler use or partition planning.

Do not dispatch these workflows, change their triggers, or modify their target allowlists unless the Owner has reviewed and explicitly authorized the exact operation, target list and token scope. The reusable Pages workflow requests Pages deployment permissions when called; a workflow definition or repository Pages setting alone is not proof of a successful live deployment.

## 8. Documentation

- [Safe SEO Crawler — boundaries and usage](docs/SAFE-SEO-CRAWLER.md)
- [Public Repository Directory — data and privacy boundary](docs/PUBLIC-REPOSITORY-DIRECTORY.md)
- [Master Trigger Partitioner — plan-only contract](docs/MASTER-TRIGGER-PARTITIONER.md)
- [Master Trigger Control Plane Foundation](docs/MASTER-TRIGGER-CONTROL-PLANE-FOUNDATION.md)
- [One-Million Logical Trigger Address Space](docs/ONE-BILLION-LOGICAL-TRIGGER-ADDRESS-SPACE.md)
- [GUP + Spider Web — Public Repository Master Blueprint](docs/GUP-SPIDER-WEB-104-REPOSITORY-MASTER-BLUEPRINT.md)
- [Public Repository Fleet Registry](docs/public-repository-fleet-registry.md)
- [Public Fork Repository Index](docs/public-fork-repository-index.md)
- [TRTT GitOps Evidence Ledger Blueprint](docs/TRTT-GITOPS-EVIDENCE-LEDGER-BLUEPRINT.md)
- [Repository Admission and Priority Plan](docs/REPOSITORY-ADMISSION-AND-PRIORITY-PLAN.md)
- [400-Repository Architecture Blueprint — candidate catalog only](docs/400-REPOSITORY-ARCHITECTURE-BLUEPRINT.md)

## 9. Status and evidence

| Capability | Current evidence status |
|---|---|
| Static directory source | `SOURCE PRESENT` — `index.html` is present. |
| Public registry integration | `SOURCE PRESENT` — documented read-only fetch of TheRules public graph; live fetch behavior is not a full integration test. |
| Local SEO crawler | `SOURCE PRESENT` — implementation and unit tests exist; live crawl is `NOT TESTED` here. |
| GUP controller | `IMPLEMENTED — PLAN_ONLY` — deterministic local run planner; no network, GitHub or write path. |
| Master Trigger partitioner | `IMPLEMENTED — PLAN_ONLY` — local deterministic planning library; no dispatcher or GitHub writes. |
| Logical Trigger namespace | `IMPLEMENTED — 1,000,000 sparse addresses` — zero records materialized; no live execution. |
| GitHub Pages deployment | `NOT VERIFIED` by this README review. |
| Search ranking / traffic improvement | `NOT PROVIDED / NOT VERIFIED`. |
| GUP role assignment for this node | `UNASSIGNED` in the current fleet configuration. |
| Full code/security audit of all listed repositories | `NOT PERFORMED` by this README. |

The `Master Trigger Partitioner` GitHub Actions workflow declares `permissions: contents: read` and runs on pull requests and pushes to `main` when changes match `control_plane/**`, `tests/**`, `schemas/**`, `docs/**`, `README.md`, or the workflow file itself. It validates the registry and GUP schema JSON, installs the pinned `jsonschema==4.23.0` dependency, compiles `control_plane` and `tests`, runs the Python unit suite, and executes the bounded synthetic GUP benchmark. The workflow retains its pre-existing `workflow_dispatch` manual entry point; manually starting it runs only this same read-only validation job and does not dispatch GUP, write to target repositories, or deploy. `actions/checkout` and `actions/setup-python` are pinned to immutable upstream commit SHAs, and checkout credentials are not persisted. This workflow does not run the Node public-directory test; that test must be run separately when validating directory behavior. A README-only change does trigger this workflow because `README.md` is explicitly included in both path filters. Report the exact run link and result in the PR; do not treat missing workflow evidence as a pass.

**License:** no repository license was identified in the inspected root listing / GitHub repository metadata. Do not assume that public visibility grants permission to reuse or redistribute code or assets. Confirm licensing and provenance before reuse.

## Contribution and change control

1. Confirm the task belongs to the Discovery Hub and inspect existing branches and PRs.
2. Keep one coherent task in one repository and use a dedicated feature branch.
3. Do not push directly to `main`.
4. Review the complete diff, read back changed files and run relevant checks.
5. Open a focused PR with exact test results, limitations, privacy review and evidence.
6. Abu Taher reviews and approves every merge. The AI must not self-approve or merge without the exact separate Owner authorization allowed by TheRules.
7. Deployment, repository creation, token use, branch deletion and other privileged operations require their own explicit Owner authorization.

**HUMAN LEADS. AI ASSISTS. GITHUB PROVES.**

© 2026 TRTT VOYAGE. Third-party materials remain subject to their own licences and terms.
