# Spider Web — Repository Origin Classification

## Corrected GitHub search result (18 Dec 2026)

The earlier `is:fork` query was not a reliable discriminator in this connector response. Its 367 result count must not be used as the fork count. The corrected inventory uses `fork:only` and `fork:false` separately.

| GitHub filter | Count | Interpretation |
|---|---:|---|
| `user:TRTT-VOYAGE is:public` | 352 | All public repositories |
| `user:TRTT-VOYAGE is:public fork:only` | 263 | Public forks |
| `user:TRTT-VOYAGE is:public fork:false` | 89 | Public non-forks |
| `user:TRTT-VOYAGE is:private fork:only` | 0 | Private forks |
| `user:TRTT-VOYAGE is:private fork:false` | 15 | Private non-forks, represented opaquely |

**Corrected total: 263 forks + 104 non-forks = 367 repositories.** The 104 non-forks are 89 public plus 15 private, matching the Owner's stated count of self-created repositories. GitHub's fork metadata verifies non-fork status; personal authorship is based on the Owner's statement, not independently inferred from this filter.

## Private privacy boundary

Private repositories remain represented only by opaque IDs. No private names, URLs, actual IDs, branches, descriptions, source code or secrets are published here.

## Scope

This is classification/inventory only. No target repository was modified; no Child PRs, workflows, secrets, webhooks, agents, settings or deployments were created. Live status remains NOT_TESTED and proposed GUP roles remain NOT_CODE_VERIFIED.

## Validation

    python tools/validate_public_repository_fleet.py
    python -m unittest tests.test_public_repository_fleet -v
