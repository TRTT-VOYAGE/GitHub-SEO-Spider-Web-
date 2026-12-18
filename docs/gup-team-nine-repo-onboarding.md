# GUP Spider Web — Nine-Repository Pilot Team

## Decision

This adds a logical GUP team registry to the existing Spider Web repository. It does not create a GitHub Organization Team, install code in the nine member repositories, or create Child PRs.

The selected nine repositories form a focused Spider Web component cohort. Selection is based on the 17 Dec 2026 public audit plus live repository metadata checks: all nine are public, non-archived, non-fork repositories on `main`. All nine were classified `PARTIAL` by `core-readiness-v1`.

## GUP coordination model

- **GUP coordinator:** `TRTT-VOYAGE/GitHub-SEO-Spider-Web-` — plans and sequences work, validates evidence, and reports status.
- **Owner:** TRTT-VOYAGE — final approval and merge authority.
- **Operating mode:** READ_ONLY for the pilot.
- **Concurrency:** 3 members per batch; three batches of three.
- **No direct main writes, no automatic Child PRs, no deployment, and no private repository access.**

## Nine selected members

| Member | Repository | Proposed team role |
|---|---|---|
| GUP-01 | [TRTT-Spider-Agent-Engine](https://github.com/TRTT-VOYAGE/TRTT-Spider-Agent-Engine) | Agent operations lead |
| GUP-02 | [TRTT-Spider-Graph-Engine](https://github.com/TRTT-VOYAGE/TRTT-Spider-Graph-Engine) | Graph topology lead |
| GUP-03 | [TRTT-Spider-Repo-Standards](https://github.com/TRTT-VOYAGE/TRTT-Spider-Repo-Standards) | Policy and compliance gate |
| GUP-04 | [TRTT-Spider-Web-Framework](https://github.com/TRTT-VOYAGE/TRTT-Spider-Web-Framework) | Integration contract steward |
| GUP-05 | [TRTT-Spider-API-Directory](https://github.com/TRTT-VOYAGE/TRTT-Spider-API-Directory) | API catalog steward |
| GUP-06 | [TRTT-Spider-GitHub-Insights](https://github.com/TRTT-VOYAGE/TRTT-Spider-GitHub-Insights) | GitHub evidence analyst |
| GUP-07 | [TRTT-Spider-DOM-Parser](https://github.com/TRTT-VOYAGE/TRTT-Spider-DOM-Parser) | Content parsing specialist |
| GUP-08 | [TRTT-Spider-Project-Directory](https://github.com/TRTT-VOYAGE/TRTT-Spider-Project-Directory) | Project registry steward |
| GUP-09 | [TRTT-Spider-SEO-Portal](https://github.com/TRTT-VOYAGE/TRTT-Spider-SEO-Portal) | SEO output and reporting |

### Role evidence limitation

The role assignments are proposed from repository names and portfolio intent. The current README files contain shared portfolio navigation material; the underlying source code and runtime capabilities were not audited in this task. Therefore each member's `role_implementation_status` remains `NOT_CODE_VERIFIED`. These are logical team assignments, not claims that nine autonomous agents or services are already running.

## Audit evidence common to all nine

- Visibility: `public`
- Archived: `false`
- Fork: `false`
- Default branch: `main`
- Readiness class: `PARTIAL`
- README marker: `BLOCK_NOT_PRESENT`
- Pages configuration: `CONFIGURED`
- Caller workflow: `NOT_INSTALLED`
- Live verification: `NOT_TESTED`

The Pages signal is configuration metadata only. It is not proof of HTTP availability, successful build, DNS, or deployment.

## Three-batch onboarding sequence

1. **Batch A — control and topology:** Agent Engine, Graph Engine, Repo Standards.
2. **Batch B — integration and discovery:** Web Framework, API Directory, GitHub Insights.
3. **Batch C — content and outputs:** DOM Parser, Project Directory, SEO Portal.

For each batch, GUP may perform only public metadata checks, dependency mapping, and read-only evidence collection. Any target-repository README edit or workflow installation requires separate Owner authorization and a focused change path. This task intentionally creates no Child PRs.

## Why this is a logical team, not a GitHub Team

The current `TRTT-VOYAGE` account is a GitHub User owner, not a GitHub Organization. GitHub Organization Teams are not available under a personal user namespace. This manifest therefore creates the GUP team registry inside Spider Web; it does not pretend a GitHub Organization Team was created.

## Validation

Run:

```bash
python tools/validate_gup_team_manifest.py
python -m unittest tests.test_gup_team_manifest -v
```

Expected safe-state invariants:

- Exactly nine unique public repositories and nine unique roles.
- Private repositories excluded.
- Owner approval required for any target change.
- Direct main writes disabled.
- Zero target repository changes and zero Child PRs.
- Every member remains `live_status=NOT_TESTED`.
- Role implementation remains `NOT_CODE_VERIFIED` until source inspection proves it.

