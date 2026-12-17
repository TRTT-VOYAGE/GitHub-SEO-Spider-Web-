# TRTT Repository Auto-Build and Spider Web Connection

**Owner:** Abu Taher / TRTT-VOYAGE  
**AI Engineering Partner:** DIAMOND KING  
**Status:** CENTRAL TOOLING PROPOSED — WAITING FOR OWNER REVIEW AND MERGE

> HUMAN LEADS. AI ASSISTS. GITHUB PROVES.

## Goal

Provide a reusable standard for public TRTT repositories: a managed Spider Web README block, a read-only public fleet audit, a reusable static GitHub Pages build/deploy workflow, and evidence reports distinguishing source presence, configuration, successful workflow runs, and live-site verification.

This central change is delivered as one PR in this repository. It does not silently edit other repositories.

## Components

| Component | Purpose | Permission |
|---|---|---|
| `tools/sync_readme_connection.py` | Add/update only the marked README connection block | Local file write only; no GitHub API |
| `tools/repository_fleet_audit.py` | Inspect public repo README, Pages metadata, and caller workflow presence | GitHub REST GET only |
| `repository-fleet-audit.yml` | Scheduled/manual public fleet readiness report | `contents: read` |
| `reusable-pages-build.yml` | Reusable static Pages build/deploy workflow | Caller grants `pages: write` and `id-token: write` |
| `templates/trtt-pages-caller.yml` | Opt-in workflow for each target repository | Owner-reviewed per repository |

## README connection block

Run in a target repository's local working tree:

```bash
python tools/sync_readme_connection.py README.md --repo TRTT-VOYAGE/REPOSITORY_NAME --role "Short project role"
```

The updater uses exact markers `<!-- TRTT-SPIDER-WEB:START -->` and `<!-- TRTT-SPIDER-WEB:END -->`. It preserves text outside the managed block, updates idempotently, rejects invalid identifiers, and stops if markers are missing, duplicated, or out of order. It does not commit, push, or open a PR.

## Enable Pages for a target repository

For each repository that is genuinely a static website:

1. Owner confirms that the repository should publish a public site.
2. Confirm a static entry file exists in the selected output directory (normally `index.html`).
3. In repository Settings → Pages, select **GitHub Actions** as the build/deployment source.
4. Copy `templates/trtt-pages-caller.yml` to `.github/workflows/trtt-spider-pages.yml` in that repository.
5. Set `publish_dir` to the final static output directory. If needed, provide a checked-in build script path.
6. Review and merge that repository's workflow change under its normal Owner review policy.
7. Run the workflow and inspect the Actions run, deployment URL, and live response independently.

The reusable workflow checks out the calling repository, optionally runs a checked-in build script, rejects build/publish paths outside the checkout, requires `index.html`, and uses GitHub Pages artifact/deploy actions. It does not enable Pages settings, modify source files, commit, push, or create PRs. Framework-specific builds remain repository-owned.

## Public fleet audit

Run locally with Python 3.10+:

```bash
python tools/repository_fleet_audit.py --owner TRTT-VOYAGE
```

Or use the scheduled/manual **Public Repository Fleet Readiness Audit** after this PR is merged. The audit lists public repositories only, checks README marker presence, caller workflow presence, and Pages configuration, and emits JSON/Markdown reports as workflow artifacts. It uses GitHub REST GET requests only.

It does not inspect private repositories, source-code quality, branch protection, secrets, production health, or live HTTP availability. Pages API configuration is not proof of a successful deployment or a live website.

## One-PR and cross-repository boundary

One central PR can add the reusable workflow, audit, README updater, tests, and onboarding template to this Spider Web repository. A GitHub PR cannot modify files in other repositories.

Each target repository requires an Owner-reviewed caller workflow and Pages configuration. This must be a later, separately authorized rollout; it is not hidden inside this central PR or represented as already active.

The standard workflow uses the target repository's `GITHUB_TOKEN` and requests only Pages deployment permissions. It does not require a personal access token or organization-wide write token. Org policy may still restrict reusable workflow access; the Owner must resolve such a restriction.

No automation in this PR writes to a default branch, changes README files in other repositories, creates branches/PRs elsewhere, enables Pages, changes DNS/settings, accesses private repositories, or claims fleet-wide activation.

## Evidence vocabulary

| Status | Meaning |
|---|---|
| `CONNECTED_BLOCK_PRESENT` | Exact README markers exist once and are correctly ordered |
| `BLOCK_NOT_PRESENT` | README exists but the managed block is absent |
| `MISSING` | README endpoint returned not found |
| `AMBIGUOUS_MARKERS` | Markers are missing, duplicated, or incorrectly ordered |
| `CONFIGURED` | Pages API returned a configuration URL |
| `NOT_ENABLED` | Repository metadata says Pages is not enabled |
| `CONFIG_NOT_FOUND` | Pages API returned not found although metadata indicates Pages |
| `NOT_VERIFIED` | GitHub did not provide enough evidence |
| `PRESENT` / `NOT_INSTALLED` | Standard caller workflow file is present/absent |

None of these statuses means a build or live website has passed. A successful Pages workflow run and a separate live HTTP check are required.

## Acceptance criteria

- [ ] README updater is idempotent and preserves text outside its managed block.
- [ ] Ambiguous README markers fail closed.
- [ ] Fleet auditor is read-only and public-repository-only.
- [ ] Missing README, absent Pages, missing caller workflow, and denied Pages reads are distinct.
- [ ] Scheduled/manual audit workflow has read-only contents permission and uploads reports.
- [ ] Reusable Pages workflow validates output paths and requires `index.html`.
- [ ] Pages deployment requires caller-provided Pages and OIDC permissions.
- [ ] Existing Spider crawler and directory tests continue to run.
- [ ] Owner reviews and merges the single central PR.

## Current limitations

Central tooling remains proposed until merge. No target repository has been changed. The fleet audit has not yet run in GitHub Actions, and no deployment has been run through the reusable workflow. Private repositories are excluded. Reusable workflow availability depends on GitHub Actions policy. A single central PR cannot install a caller workflow or modify a README in every separate repository.

**Final rule:** one central PR for the reusable system; no fabricated fleet-wide activation.
