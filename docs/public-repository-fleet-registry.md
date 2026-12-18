# Spider Web — Public Repository Fleet Registry

## Scope

This registry adds every public repository returned by the GitHub search query `user:TRTT-VOYAGE is:public` on 18 Dec 2026. The four search pages returned 352 unique public repositories. Only records whose owner is exactly `TRTT-VOYAGE` and whose visibility is `public` were retained. Private repositories are excluded by construction and by validator.

This is a **registry-level connection**: repositories become known nodes in the Spider Web inventory. It does not install code, workflows, secrets, webhooks, agents, or settings in those repositories.

## Registry files

- `config/public_repository_fleet.json` — public-only node inventory and conservative state.
- `tools/validate_public_repository_fleet.py` — fail-closed schema and governance validator.
- `tests/test_public_repository_fleet.py` — scope, uniqueness, live-claim and write-boundary tests.

## State model

- `DISCOVERED`: public repository metadata was found.
- `PILOT_SELECTED`: one of the existing nine GUP pilot repositories.
- `NOT_STARTED`: no onboarding or source-code role audit has been performed.
- `NOT_CODE_VERIFIED`: repository code has not been inspected to prove any proposed role.
- `NOT_TESTED`: live HTTP, build, deployment and runtime were not tested.

The registry captures the default branch and archived flag from search metadata. Fork status is explicitly `NOT_VERIFIED`; no fork classification is inferred. Archived public repositories remain registered because the request was to include all public repositories, not only active repositories.

## Safety boundary

- Private repositories are out of scope.
- No target repository was changed.
- No Child PR was created.
- No target workflow, branch, secret, webhook, setting, or deployment was changed.
- No repository is described as LIVE from registry metadata.
- Any future target-repository change requires separate Owner approval and a focused review path.
- The existing nine-repository GUP pilot remains a logical pilot cohort; the wider fleet is an inventory, not 352 active agents.

## Validation

```bash
python tools/validate_public_repository_fleet.py
python -m unittest tests.test_public_repository_fleet -v
```

Expected output includes the exact registry node count and confirms public-only, registry-only mode.
