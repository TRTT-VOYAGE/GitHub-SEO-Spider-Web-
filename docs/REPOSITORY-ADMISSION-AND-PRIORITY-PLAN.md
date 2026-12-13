# TRTT Voyage — Repository Admission & Priority Plan

**Status:** PROPOSED OPERATING PLAN — OWNER REVIEW REQUIRED  
**Owner:** Abu Taher / TRTT-VOYAGE  
**Snapshot:** 2026-12-13  
**Related catalog:** [400-Repository Architecture Blueprint](400-REPOSITORY-ARCHITECTURE-BLUEPRINT.md)  
**Constitution:** [TheRules](https://github.com/TRTT-VOYAGE/TheRules)

> **HUMAN LEADS. AI ASSISTS. GITHUB PROVES.**

## 1. Executive decision

The 400 names are a candidate catalogue, not a repository-creation target or quota.

**Default decision: build inside the existing canonical repository first.** Create a separate repository only when a real capability has a bounded responsibility and a demonstrated need for independent ownership, versioning, release cadence, reuse, security isolation or deployment.

No empty repositories, placeholder commits, bulk creation, contribution farming, spam-detection evasion or unnecessary forks. Repository count, stars and contribution volume are not business outcomes.

## 2. System boundaries

| System | Owns | Must not become |
|---|---|---|
| **DR-DK SOVEREIGN AI OS** | Software-factory governance, orchestration, GitOps, source/provenance checks, tests, security gates, evidence and recovery | The customer-facing CRM or a second ClientFlow runtime |
| **TRTT-CLIENTFLOW** | Customer-facing CRM product, UI, domain logic, data contracts and approved product workflows | A collection of unrelated factory tools |
| **TRTT Voyage Publishing Website** | Website, editorial/news, travel content, digital tools and publishing handoff | An unreviewed autonomous publisher |
| **TRTT Blog Growth / Publishing candidates** | Two separately scoped proposals for organic search growth and controlled headless publishing | A reason to split every blog task into a repository |
| **GitHub SEO Spider Web** | Read-only repository/site discovery and evidence map, registry, ownership, upstream/provenance, dependency and status links | A source-of-truth for unverified claims or permission to crawl/modify third-party sites |
| **TheRules** | Constitution, owner authority, security, privacy, licensing, cost and contribution policy | A public vault for private plans, credentials or sensitive source |

The systems remain separate sources of truth. Links and contracts are preferable to blind code copying or shared runtime coupling.

## 3. Evidence baseline used for this proposal

The following public repository evidence was read on 2026-12-13:

- `TRTT-CLIENTFLOW` is public and its README describes a static, browser-local CRM/front-end preview. It explicitly says server authentication, authorization, tenant isolation, durable storage, audit persistence, billing, integrations and production monitoring are not implemented or verified.
- `DR-DK-SOVEREIGN-AI-OS` is public. Its README documents six existing responsibility areas: `apps/`, `engine/`, `integrations/`, `resources/`, `governance/` and `operations/`. This plan does not infer that every listed capability is executable or live.
- `TRTT-Voyage-Publishing-Website` is public. Its README describes website/editorial/content-pipeline responsibilities and says autonomous end-to-end publishing, Blogger changes, Vercel production deployment, DNS changes and external integrations are NOT TESTED unless separately evidenced.
- The Spider Web README still contains the historical “13 Repos” description. Do not treat that number or this 400-name catalogue as a verified live inventory.

This is a documentation-level evidence snapshot, not a complete code, security, deployment, traffic or revenue audit.

## 4. Priority roadmap

### P0 — Establish the real inventory before expanding

**Goal:** know what already exists and avoid duplicate repositories.

1. Reconcile Owner-designated repositories, existing first-party repositories, forks, archived repositories and private repositories without exposing private contents.
2. Record each verified repository's canonical URL, owner, visibility, fork/upstream status, default branch, purpose, license, last verified commit, status and dependency links.
3. Compare all 400 candidate names against the live inventory, including case-insensitive collisions. Name availability is currently **NOT VERIFIED**.
4. Mark each candidate as one of: `EXISTS`, `EXISTING MODULE`, `PROPOSED`, `DUPLICATE`, `BLOCKED`, or `REJECTED`.
5. Do not publish private repository names or private source details in the public Spider Web map unless the Owner explicitly approves a safe metadata entry.

**Exit evidence:** dated inventory with source links and explicit unknowns. No new repository is required for this phase.

### P1 — Make ClientFlow safe and useful as a real product

**Goal:** turn the existing CRM product into a reliable customer workflow before extracting modules.

1. Re-audit the current main branch and existing PR history; do not assume old roadmap items remain open or unmerged.
2. Verify the current local-first customer, lead, pipeline, follow-up, segment and relationship-history workflows with repeatable tests and browser QA.
3. Define and review the backend/data architecture before connecting real customer data: authentication, authorization, tenant boundaries, data ownership, audit requirements, backup/restore and migration strategy.
4. Treat tenant isolation, access control, input/output safety, privacy and backup/restore as release gates—not optional future modules.
5. Add external integrations only after the Owner approves the provider, data scope, permissions, cost and failure behavior.
6. Keep ERP and Smart Invoice as planned workspaces until their code and acceptance checks prove otherwise.

**Initial implementation home:** existing `TRTT-CLIENTFLOW` repository.  
**Candidate families to evaluate as internal modules first:** Core Platform, Customer & Contacts, Leads & Sales, Workflow & Tasks, Data & Integration, Security & Compliance, Reporting & Analytics, UX & Accessibility.

**Do not create separate ClientFlow repositories during P1** unless a specific module passes the admission gate in Section 5.

### P2 — Improve the website's organic discovery and customer conversion

**Reserved blog allocation: 2 of the 400 candidates.** These are proposals, not existing repositories or approved creation requests:

- `TRTT-BLOG-SEO-GROWTH` — technical SEO audit tooling, structured-data and sitemap validation, internal-link analysis, Search Console evidence reporting and content-quality checklists. It must not promise rankings or use manipulative SEO tactics.
- `TRTT-BLOG-HEADLESS-PUBLISHING` — reviewed content intake, editorial approval, media/provenance checks, Blogger-compatible publishing handoff and publish-status evidence. It must not auto-publish or alter production without explicit Owner approval.

Both candidates should first be evaluated as modules within `TRTT-Voyage-Publishing-Website`; a separate repository is justified only by independent release, reuse, ownership or security requirements.

**Goal:** convert useful search traffic into qualified visitors and customer actions.

1. Audit the existing publishing website and live public pages before changing the theme, navigation or content pipeline.
2. Prioritize mobile usability, page speed, crawlability, indexability, canonical URLs, sitemap/robots correctness, structured data and internal linking.
3. Improve editorial quality: original useful content, clear author/source/date information, citations where appropriate, image rights and human editorial review.
4. Make navigation and calls to action understandable; route visitors to relevant TRTT products and useful tools without deceptive SEO tactics.
5. Measure search impressions/clicks, qualified visits, useful engagement and conversion using approved analytics evidence. Do not invent traffic or revenue figures.
6. Keep Blogger, Vercel, DNS and other production changes separately approval-gated.

**Initial implementation home:** existing `TRTT-Voyage-Publishing-Website` and its approved publishing workflow. No new repository is required for theme, menu, SEO or editorial improvements by default. The two blog candidates remain module-first until the repository admission gate is satisfied.

### P3 — Build the minimum useful AI-OS factory inside the existing OS-AI repository

**Goal:** make the factory repeatable and evidence-led before splitting it into many repositories.

Implement and verify these capabilities in the existing six-folder structure, reusing current code and documents:

1. Repository registry and inventory schema.
2. Source/fork intake, provenance and license review records.
3. Scoped Git branch and PR preparation workflow.
4. Reproducible test/quality gate and honest check status.
5. Least-privilege security and owner-authorization gates.
6. Commit, PR, test and workflow evidence records.
7. Backup/restore manifest and recovery verification.

**Initial candidate families to prioritize as internal OS-AI modules:** Repository Registry, GitOps, Source & Provenance, Test & Quality, Security & Policy, Evidence & Observability, Backup & Recovery.

The existing `engine/`, `governance/`, `operations/` and `integrations/` folders are the first places to inspect. Do not create a duplicate framework if a working implementation already exists.

### P4 — Extract only proven independent modules

After P1–P3, evaluate whether a module genuinely needs its own repository. Examples for future assessment—not approvals—include:

- A reusable GitHub API adapter with independent versioning and tests.
- A provenance/license scanner used by multiple authorized projects.
- A ClientFlow integration connector with a clear contract and independent release lifecycle.
- A separately maintained UI component library only if reuse and versioning justify it.

Extraction must preserve history/provenance where practical, maintain license notices, document the API contract, migrate tests and callers, and include rollback steps. If a folder/package is sufficient, keep it in the parent repository.

## 5. Mandatory repository admission gate

Every item below is required before requesting creation of a new repository:

- [ ] A real user or business problem and a named Owner-approved maintainer.
- [ ] One bounded responsibility, with explicit non-goals.
- [ ] Live inventory confirms no existing repository/module already owns it.
- [ ] Written reason a separate repository is better than a folder/package.
- [ ] Upstream, creator, source commit, license, attribution and commercial-use review for all third-party material.
- [ ] Data classification, threat model, secrets boundary and least-privilege permissions.
- [ ] README, license decision, SECURITY.md, contribution guidance and maintenance owner.
- [ ] API/dependency contract, versioning/release strategy and rollback/retirement plan.
- [ ] Reproducible build/test instructions and at least one acceptance check.
- [ ] Expected free-tier/resource cost and any external-service dependency documented.
- [ ] Explicit Owner approval for repository creation and separate approval for Actions, secrets, paid services, deployment or publication.

**Fail any mandatory item = do not create the repository.** A candidate name alone is never sufficient.

### Separation test

Keep the capability inside its parent repository unless at least one strong reason is demonstrated:

- independent release/version lifecycle;
- reuse by multiple approved projects;
- distinct maintainer/ownership boundary;
- security or data-isolation boundary;
- independent deployment/runtime boundary;
- dependency management that materially benefits from isolation.

Convenience, naming symmetry, contribution counts or the desire to reach 400 repositories are not sufficient reasons.

## 6. Candidate scoring after all mandatory gates pass

Use this lightweight prioritization score only after the hard admission gate passes:

| Criterion | Score |
|---|---:|
| Direct customer/business or factory impact | 0–5 |
| Reuse across multiple approved projects | 0–5 |
| Clear independent ownership/version/security need | 0–5 |
| Low ongoing maintenance and operating cost | 0–5 |
| **Maximum** | **20** |

- **15–20:** recommend for Owner review as a separate-repository candidate.
- **10–14:** keep as a module/package for now; revisit when evidence changes.
- **0–9:** defer or reject.
- A high score never overrides a failed mandatory gate or Owner refusal.

Scores are proposed decision aids, not objective measurements or automatic approvals.

## 7. First-wave work queue

| Order | Work item | Home | Priority | New repo? |
|---:|---|---|---|---|
| 1 | Verify repository inventory, fork/upstream and duplicate map | Spider Web | P0 | No |
| 2 | Re-audit ClientFlow current workflows, tests and open PRs | ClientFlow | P1 | No |
| 3 | Define ClientFlow backend, auth, tenant and data-safety gates | ClientFlow | P1 | No |
| 4 | Verify ClientFlow customer/lead/follow-up acceptance flows | ClientFlow | P1 | No |
| 5 | Audit publishing website theme, navigation, technical SEO and conversion paths | Publishing Website | P2 | No |
| 5a | Scope `TRTT-BLOG-SEO-GROWTH` as a module-first candidate | Publishing Website | P2 | No by default |
| 5b | Scope `TRTT-BLOG-HEADLESS-PUBLISHING` as a module-first candidate | Publishing Website | P2 | No by default |
| 6 | Audit OS-AI existing registry/GitOps/provenance/test/security/evidence modules | AI-OS | P3 | No |
| 7 | Record verified repository relationships and statuses | Spider Web | P0/P3 | No |
| 8 | Evaluate first independent module only after real reuse/ownership evidence | Parent + Spider Web | P4 | Maybe, Owner approval required |

**Recommended sequence:** P0 inventory → P1 ClientFlow safety and product value → P2 publishing discovery/conversion → P3 minimum OS-AI factory → P4 selective extraction. Work can be parallelized only when dependencies and Owner-approved scope allow it.

## 8. Spider Web registry record standard

For every public registry entry, record only verified and non-sensitive fields:

- canonical repository URL and exact name;
- verified owner and public/private visibility (do not expose private contents);
- first-party/fork/mirror status and upstream URL where public and license-compatible;
- purpose and system boundary;
- default branch and last verified commit/date;
- license status and provenance status;
- dependency links and direction;
- implementation status: `VERIFIED`, `PARTIAL`, `PLANNED`, `BLOCKED`, or `NOT VERIFIED`;
- evidence URL and next review date.

A registry entry is metadata, not proof of runtime operation. Refresh stale data before presenting it as current. Do not crawl a third-party website or alter a target system without explicit target authorization; obey robots.txt, terms and conservative rate limits.

## 9. Stop conditions and owner decisions

Stop and request Owner review when work requires:

- creating, transferring, renaming, archiving or deleting a repository;
- copying or commercially reusing third-party source;
- real customer data, external API credentials or new data processing;
- paid services, trials, usage commitments or purchases;
- Actions with write permissions, secrets, production deployment, publication, DNS or account/security changes;
- a material change to ClientFlow/AI-OS ownership or architecture boundaries.

The assistant may prepare a scoped proposal or PR. The Owner reviews and merges. No automatic creation, merge, deployment or publication is authorized by this plan.

## 10. Validation and limitations

- Repository READMEs and TheRules governance documents were read on 2026-12-13.
- This document is a proposal; it does not implement software, create repositories, enable workflows, connect services, crawl websites, deploy, publish or change production settings.
- The 400 candidate names have **NOT** been collision-checked against the complete live repository inventory. The allocation is 200 AI-OS + 198 ClientFlow + 2 Blog; the two blog names are proposals only.
- ClientFlow backend/security/deployment readiness has **NOT** been independently audited by this planning document; the current README's stated limitations are used as the planning baseline.
- SEO traffic, rankings, customer conversion and revenue have **NOT** been measured here.
- No build or runtime tests apply to this documentation-only change.

---

**TRTT VOYAGE · TRUTH FIRST · EVIDENCE BEFORE CLAIMS**  
**HUMAN LEADS. AI ASSISTS. GITHUB PROVES.**


## 11. Initial live inventory probe — 2026-12-13

A read-only GitHub connector inventory probe was performed after this plan was drafted:

- `list_repositories(owner=TRTT-VOYAGE, page_size=100, page_offset=0)` returned 100 repository records.
- The same query at offsets 100, 200 and 300 returned 0 records each.
- `list_repositories_by_affiliation(affiliation=owner, page_size=100, page_offset=0)` also returned 100 records; offsets 100 and 200 returned 0.
- These results are a connector-visible sample, **not a complete GitHub inventory**. The two endpoints returned different 100-item sets, so they must not be added together as a unique count.
- The connector response did not provide sufficient fork/private/archived metadata for a complete ownership and provenance classification in this probe.
- Therefore total repository count, first-party versus fork counts, private repository inventory, and 400-name collision status remain **NOT VERIFIED**.

**P0 outcome:** inventory reconciliation is **BLOCKED / INCOMPLETE** pending a complete, paginated, owner-authorized source. No repository was created, changed, or classified from this partial sample. Do not publish the sample as a complete inventory or use it to claim all 400 names are available.
