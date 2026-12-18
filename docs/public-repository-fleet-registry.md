# Spider Web — Public Non-Fork Repository Registry

## Public registry boundary

The operational registry contains only public repositories verified as non-forks in the recorded GitHub search snapshot. It does not publish non-public inventory, opaque placeholders, visibility-specific counts, or an overall cross-visibility total.

| Classification | Snapshot count | Location |
|---|---:|---|
| Public non-forks | 89 | This Spider Web public registry |
| Public forks | 263 | [PR #34 public fork-name index](config/public_fork_repository_index.json) |

The public registry is not a complete account inventory. Other visibility classes are excluded entirely and are not represented by records, placeholders, or aggregate totals.

## Source query and pagination

The public fleet source query is:

```text
user:TRTT-VOYAGE is:public fork:false
```

The recorded snapshot returned 89 results on one page. The validator checks that each recorded page contains 1–100 results, the number of page records matches `pages_read`, and the sum of page results equals the number of public registry nodes. This allows future public-only snapshots to span multiple GitHub search pages without weakening the evidence check.

The separate public fork inventory is maintained in the PR #34 index using:

```text
user:TRTT-VOYAGE is:public fork:only
```

These counts are dated public search snapshots, not permanent live totals. Refresh GitHub search and inspect all result pages before publishing a newer count. GitHub's fork metadata verifies classification; it does not prove personal authorship, source-code capability, maintenance, deployment, or live operation.

## Onboarding summary reconciliation

The public non-fork nodes currently contain:
- 9 nodes marked `PILOT_SELECTED`;
- 80 nodes marked `NOT_STARTED`.

The summary fields are derived from the actual public node states and validated by `tools/validate_public_repository_fleet.py`. Pilot selection is not completed onboarding, code verification, or proof of a live agent.

## Privacy boundary

- This public registry stores only public repository records and approved public-fork references.
- Non-public repository identities, source, metadata, placeholders, and visibility-specific or cross-visibility counts are excluded.
- Private source inspection or changes require a separate Owner-authorized workflow in an appropriate private environment; this public registry grants no such access.

## Safety and evidence limits

- This registry is inventory and classification metadata only.
- Public forks are excluded from the operational fleet and retained in the dedicated PR #34 name index.
- No repository is deleted, archived, transferred, renamed, or modified by registry separation.
- GUP roles remain proposed and `NOT_CODE_VERIFIED`; live status remains `NOT_TESTED`.
- Registry membership is not proof of an active agent, running service, API connection, deployment, production readiness, or runtime integration.

## Validation

```bash
python tools/validate_public_repository_fleet.py
python -m unittest tests.test_public_repository_fleet -v
```

The validator checks the public-only source query, page-count integrity, public non-fork membership, onboarding summary reconciliation, exclusion of non-public inventory and aggregate counts, PR #34 separation reference, and no-write / no-live-claim boundaries.
