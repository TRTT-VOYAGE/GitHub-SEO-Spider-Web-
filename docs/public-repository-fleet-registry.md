# Spider Web — Complete Repository Fleet Registry

## Repository and fork inventory snapshot

Authenticated GitHub repository search on 18 Dec 2026 returned:
- 352 public repositories matching `user:TRTT-VOYAGE is:public`.
- 352 public fork repositories matching `user:TRTT-VOYAGE is:fork is:public` (four pages: 100 + 100 + 100 + 52).
- 15 private repositories matching `user:TRTT-VOYAGE is:private`.
- 15 private fork repositories matching `user:TRTT-VOYAGE is:fork is:private` (one page).

**Fork inventory result: 367 repositories, all 367 matched GitHub's `is:fork` search filter.** This establishes fork status from search results; it does not mean all are active, deployed, or live.

All 352 public repositories are registered as named public nodes with `fork_status: FORK_VERIFIED`. The 15 private repositories are represented only as opaque placeholders, PRIVATE-OPAQUE-001 through PRIVATE-OPAQUE-015, with `fork_status: FORK_VERIFIED_OPAQUE`. Private names, URLs, actual IDs, branches, descriptions, source code and secrets are not stored in this public repository.

## Private privacy boundary

The actual private-to-opaque mapping remains in the Owner's Private Vault. The opaque placeholders account for private fleet membership but do not expose identity or grant access.

## Registry behavior

Inventory only. No target repository was modified; no Child PRs, workflows, secrets, webhooks, agents, settings or deployments were created. Live status remains NOT_TESTED; proposed GUP roles remain NOT_CODE_VERIFIED. Fork status is verified from GitHub search filters, not from code inspection.

## Validation

    python tools/validate_public_repository_fleet.py
    python -m unittest tests.test_public_repository_fleet -v
