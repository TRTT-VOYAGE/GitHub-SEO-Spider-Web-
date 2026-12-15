# Master Trigger Control Plane — Foundation Plan

**Status:** FOUNDATION SPECIFICATION — OWNER REVIEW REQUIRED  
**Control-plane repository:** `TRTT-VOYAGE/GitHub-SEO-Spider-Web-`  
**Canonical governance:** [TheRules](https://github.com/TRTT-VOYAGE/TheRules)  
**Factory / execution home:** [DR-DK SOVEREIGN AI OS](https://github.com/TRTT-VOYAGE/DR-DK-SOVEREIGN-AI-OS)

> HUMAN LEADS. AI ASSISTS. GITHUB PROVES.

## 1. Objective

Define one governed orchestration surface for coordinating work across the Owner's intended repository network. The target operating model is **20 Master Triggers** coordinating a **planning target of 104 repositories**.

These are design targets, not verified live counts. The current public inventory evidence is incomplete; the exact 104-repository manifest must be reconciled before any target repository is assigned or changed.

## 2. System boundaries

| Component | Responsibility | Must not do |
|---|---|---|
| Spider Web Control Plane | Public repository registry, target selection, partition planning, orchestration status and evidence links | Claim runtime integration from links alone |
| Master Trigger 00 | Validate request, resolve policy, create a run manifest, dispatch eligible partitions | Bypass policy or Owner approval |
| Master Triggers 01–19 | Execute bounded, idempotent work batches against explicitly allow-listed repositories | Discover arbitrary write targets or merge PRs |
| DR-DK SOVEREIGN AI OS | Prepare scoped changes, tests, evidence and per-repository PR payloads | Become the registry's source of truth without a contract |
| TheRules | Canonical governance, security, privacy, licensing and Owner authority | Store credentials or private inventory in public files |
| Repository Owner | Approve consequential scope and review/merge PRs | Delegate merge authority to the automation |

## 3. Target partition model

- Master Triggers MT-00 through MT-19 are the 20 Master Triggers.
- MT-00 is the coordinator; MT-01 through MT-19 are the 19 stable worker partitions.
- The intended 104-repository target is distributed by registry data, not hard-coded assumptions.
- A balanced worker partition will normally contain five or six repositories; the actual assignment is generated only after the inventory is verified.
- A repository may be excluded, read-only, blocked or deferred based on visibility, permissions, archive state, fork/upstream status, policy and project-specific safety.
- No repository is changed merely to fill a batch.

## 4. Run lifecycle

1. **REQUESTED** — a user/Owner-approved work request is received.
2. **POLICY_CHECK** — validate scope, TheRules version, target allowlist and approval requirements.
3. **INVENTORY_CHECK** — resolve canonical repository identity, default branch, visibility and current evidence.
4. **PLAN_ONLY** — produce per-repository proposed file changes and dependency ordering without writing.
5. **OWNER_GATE** — pause where approval is required; approval must be explicit and scoped to the run.
6. **PREPARE_BRANCH** — create one feature branch per eligible target repository.
7. **PREPARE_COMMIT** — commit only meaningful, reviewed changes; no empty or contribution-farming commits.
8. **OPEN_PR** — open a separate PR in each changed target repository.
9. **VERIFY** — read back branch, commit, PR, checks and changed-file evidence.
10. **RECONCILE** — append final per-target status to the run evidence; never infer success from an API request alone.

Allowed terminal statuses: `PASS`, `FAIL`, `BLOCKED`, `SKIPPED_NO_CHANGE`, `NOT_TESTED`.

## 5. Safety and permissions

- Default mode is **PLAN_ONLY**. Write mode must be explicitly enabled by an Owner-approved workflow policy.
- Use a GitHub App installed only on approved target repositories, with least-privilege contents and pull-request permissions. Prefer short-lived installation tokens.
- Never put PATs, App private keys, installation tokens or other secrets in source files, workflow inputs, logs, PR bodies or chat.
- The control-plane repository's `GITHUB_TOKEN` must not be assumed to have write access to other repositories.
- Enforce an exact repository allowlist from the verified registry. Reject wildcard owners, arbitrary URLs and user-controlled shell fragments.
- Never push to a target default branch, force-push, merge, delete branches, change visibility, rename/archive repositories, deploy, publish or change external services.
- Each target repository gets its own branch, commit, PR and evidence record. A control-plane commit does not update other repositories.
- Respect rate limits, concurrency caps, retry budgets and idempotency keys. Do not retry non-idempotent writes blindly.
- Public registry output must not disclose private repository names, URLs, source details or sensitive metadata.

## 6. Idempotency and recovery

A run key is derived from the approved request identifier, policy revision, target repository and normalized change plan. Before writing, check whether the same run key already has a branch, commit or open PR. Reuse/update only when the existing artifact is demonstrably owned by that run; otherwise stop for review.

Record each target's state transitions and GitHub URLs. On partial failure, preserve successful PRs, mark unresolved targets accurately, and resume only the failed or pending targets. Never roll back by force-pushing or deleting Owner-visible work.

## 7. Required registry fields

Each target record must include:
- canonical `owner/name` and repository URL;
- verified visibility, archived/fork status and default branch;
- declared role and approved operational scope;
- permission capability status (read/write/PR) without exposing credentials;
- assigned Master Trigger partition;
- last verification timestamp and source evidence;
- target status and exclusion reason, if any.

Unknown fields remain `NOT_VERIFIED`; do not infer them.

## 8. Acceptance gates

| Gate | Required evidence | Initial status |
|---|---|---|
| 104-target inventory | Complete, de-duplicated, Owner-authorized manifest with visibility/fork metadata | BLOCKED — current evidence is incomplete |
| 20-partition assignment | Deterministic generated assignment from verified inventory | NOT TESTED |
| Policy enforcement | Tests proving disallowed repos/actions are rejected | NOT TESTED |
| Idempotency | Repeat-run tests proving no duplicate branch/PR | NOT TESTED |
| Cross-repository authorization | GitHub App installation and least-privilege permission audit | BLOCKED — not configured/verified |
| PR preparation | Per-repo branch/commit/PR read-back | NOT TESTED |
| Owner-only merge | Workflow and repository settings demonstrate no automation merge path | NOT TESTED |
| Recovery | Partial-failure and resume tests | NOT TESTED |

## 9. Delivery sequence

**Phase A — Registry truth:** reconcile the complete target inventory and publish only approved public metadata.  
**Phase B — Planner:** implement deterministic partitioning, plan manifests, schema validation and dry-run reports.  
**Phase C — Permission proof:** configure and audit a GitHub App on a small, Owner-approved pilot set.  
**Phase D — Pilot PRs:** prepare meaningful changes in a small set of repositories; verify every PR and check.  
**Phase E — Controlled expansion:** expand partition-by-partition only after the previous phase passes.

Do not jump from this specification directly to 104 write operations.

## 10. Current truth boundary

This PR adds the architecture contract and registry schema only. It does **not** implement a live orchestrator, install a GitHub App, verify 104 repositories, dispatch 20 active workflows, create target-repository PRs, or execute automations. Those remain future implementation gates.

**Owner review and merge required. No merge, deployment or cross-repository write is performed by this PR.**
