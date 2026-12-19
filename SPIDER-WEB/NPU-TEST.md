# KING-NPU Test — Five-Repository Connectivity Pilot

**Owner:** ABU TAHER — ASHES KING  
**Observed:** 2026-12-19 UTC  
**Purpose:** demonstrate read-only GitHub repository metadata connectivity and evidence triage for five public repositories.

## Terminology

The canonical DR-DK architecture calls this role **KING-NPU**: fast evidence triage, pattern checks, contradiction detection and next-check recommendations. It is a conceptual reasoning/triage role—not dedicated NPU hardware, a network accelerator or an autonomous approval authority.

## Test method

For each pilot repository, a read-only GitHub REST API request was made to:

`GET https://api.github.com/repos/{owner}/{repo}`

A separate read-only request fetched the latest commit:

`GET https://api.github.com/repos/{owner}/{repo}/commits?per_page=1`

The connected GitHub integration returned valid JSON for all five requests of each type. The evidence is limited to repository metadata access; it does not test clone, push, Actions, application HTTP, production runtime or cross-repository writes.

## Results

| Repository | Metadata GET | Latest commit GET | Evidence triage |
|---|---|---|---|
| ABU-TAHER | PASS | PASS | CONNECTED_METADATA_ONLY |
| Publishing Website | PASS | PASS | CONNECTED_METADATA_ONLY |
| TRTT-CLIENTFLOW | PASS | PASS | CONNECTED_METADATA_ONLY |
| DR-DK-SOVEREIGN-AI-OS | PASS | PASS | CONNECTED_METADATA_ONLY |
| Discovery Hub | PASS | PASS | CONNECTED_METADATA_ONLY |

**Pilot result: 5/5 metadata connections returned valid repository and commit records.**

## KING-NPU triage rules

1. Confirm repository identity and stable GitHub repository ID.
2. Confirm `visibility=public` and `archived=false` for this public pilot.
3. Confirm default branch, primary language and latest commit metadata exist.
4. Keep metadata connectivity separate from application/runtime health.
5. Mark technical dependency relationships NOT_VERIFIED unless source/configuration evidence proves them.

## Repeat the probe

```bash
python3 SPIDER-WEB/npu_probe.py --manifest SPIDER-WEB/pilot-manifest.json
```

The script performs read-only public GitHub API requests. It does not require a token for public repositories and does not write to any target repository.

## Limits

- Script execution in the authoring environment: **NOT RUN**.
- Live API readback through the connected GitHub integration: **PASS, 5/5**.
- Clone/push permissions, Actions, website uptime, deployment and product runtime: **NOT TESTED**.
- Private repositories are excluded. Never add private repository identifiers to the public pilot manifest.
