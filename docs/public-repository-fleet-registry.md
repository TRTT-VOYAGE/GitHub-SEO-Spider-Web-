# Spider Web — Non-Fork Repository Fleet

## Fleet boundary

Spider Web's operational fleet registry contains only verified public non-fork repositories. Public forks are separated into the dedicated name index proposed in PR #34.

| Classification | Count | Location |
|---|---:|---|
| Public non-forks | 89 | This Spider Web fleet registry |
| Private non-forks | 15 | Opaque placeholders only |
| Public forks | 263 | PR #34 fork-name index; excluded from this fleet |
| Private forks | 0 | None found in the checked GitHub search |

**Spider Web fleet scope: 89 public non-forks + 15 opaque private non-forks = 104 non-fork repositories.**

## Fork separation

All 263 public forks are removed from `config/public_repository_fleet.json` and listed by name in `config/public_fork_repository_index.json` and `docs/public-fork-repository-index.md` in PR #34. This is a registry separation only: no GitHub repository is deleted, archived, transferred, or modified.

## Private privacy boundary

Private repositories remain represented only by opaque IDs. No private names, URLs, actual IDs, branches, descriptions, source code or secrets are published here.

## Readiness and safety

This is inventory/classification only. No target repositories were modified; no Child PRs, workflows, secrets, webhooks, agents, settings or deployments were created. Live status remains NOT_TESTED and proposed GUP roles remain NOT_CODE_VERIFIED. GUP pilot members are selected from the 89 public non-fork set.

## Validation

    python tools/validate_public_repository_fleet.py
    python -m unittest tests.test_public_repository_fleet -v
