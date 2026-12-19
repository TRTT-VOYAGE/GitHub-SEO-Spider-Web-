# Spider Web Control Plane — Pilot Dashboard

**Owner:** ABU TAHER — ASHES KING  
**Snapshot:** 2026-12-19 UTC  
**Scope:** five public pilot repositories.

## Fleet pulse

| Signal | Result | Meaning |
|---|---:|---|
| Pilot repositories | 5 | Five selected public repositories |
| Metadata API reads | 5 / 5 PASS | Valid repository JSON returned |
| Public visibility | 5 / 5 PASS | All five are public |
| Not archived | 5 / 5 PASS | GitHub metadata reports archived=false |
| Latest commit metadata | 5 / 5 PASS | A latest commit record was returned |
| Runtime / website health | 0 verified | NOT TESTED |
| Deployment health | 0 verified | NOT TESTED |
| Technical dependency edges | 0 verified | Directory links are not dependencies |
| Full 104-repository reconciliation | BLOCKED / NOT VERIFIED | This pilot covers five only |

## Repository health table

| Repository | Role | Language | Latest commit (UTC) | Metadata | Runtime |
|---|---|---|---|---|---|
| [ABU-TAHER](https://github.com/TRTT-VOYAGE/ABU-TAHER) | Founder profile | Python | 2026-12-17 01:33:37 | <span>PUBLIC · ACTIVE · API_OK</span> | NOT_TESTED |
| [Publishing Website](https://github.com/TRTT-VOYAGE/TRTT-Voyage-Publishing-Website) | Publishing | HTML | 2026-12-18 21:06:36 | PUBLIC · ACTIVE · API_OK | NOT_TESTED |
| [TRTT-CLIENTFLOW](https://github.com/TRTT-VOYAGE/TRTT-CLIENTFLOW) | CRM product | JavaScript | 2026-12-18 21:06:19 | PUBLIC · ACTIVE · API_OK | NOT_TESTED |
| [DR-DK-SOVEREIGN-AI-OS](https://github.com/TRTT-VOYAGE/DR-DK-SOVEREIGN-AI-OS) | Factory / OS | HTML | 2026-12-18 21:05:17 | PUBLIC · ACTIVE · API_OK | NOT_TESTED |
| [Discovery Hub](https://github.com/TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB) | Discovery | Python | 2026-12-19 02:24:39 | PUBLIC · ACTIVE · API_OK | NOT_TESTED |

## Companion deliverables

The companion artifacts are maintained in their own independent Child PRs:
- [Inventory and public manifest — PR #78](https://github.com/TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB/pull/78)
- [Evidence-labelled graph — PR #79](https://github.com/TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB/pull/79)
- [KING-NPU test — PR #81](https://github.com/TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB/pull/81)
- [One-command checker — PR #82](https://github.com/TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB/pull/82)

## Status semantics

- **API_OK:** a read-only GitHub repository metadata request and latest-commit request returned parseable data.
- **ACTIVE:** GitHub metadata reports `archived=false`; it does not mean the app is online.
- **NOT_TESTED:** no HTTP application probe, workflow execution, deployment check or production test was performed.
- **NOT_VERIFIED:** no source/configuration evidence supports a technical dependency claim.

## Fleet boundary

TheRules' canonical public registry snapshot lists 89 public non-fork repositories observed on 2026-12-18. The Owner-stated 104-repository target is not reconciled by this five-repository pilot. Private identities and metadata are excluded from this public dashboard. A future full-fleet run must use a separate Owner-controlled private manifest stored outside this repository.

**Human Leads. AI Assists. GitHub Proves.**
