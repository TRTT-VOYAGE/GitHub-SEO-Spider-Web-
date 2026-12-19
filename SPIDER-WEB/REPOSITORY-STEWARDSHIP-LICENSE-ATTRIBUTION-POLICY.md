# T-27 — Repository Stewardship, Open-Source Licensing & Attribution Policy

**Owner:** ABU TAHER — TRTT-VOYAGE  
**Prepared by:** DIAMOND KING, within the Owner-authorized T-27 preparation scope  
**Status:** PROPOSED — WAITING FOR OWNER REVIEW  
**Applies to:** the verified TRTT-VOYAGE repository inventory, with public/private separation  
**Governing principle:** HUMAN LEADS. AI ASSISTS. GITHUB PROVES.

## 1. Purpose

Create one durable source of truth for repository identity, provenance, licensing, upstream respect, README attribution, and per-repository readiness. The inventory is the starting point for discovery; this policy defines how repositories may be reviewed and prepared without repeatedly searching GitHub or misrepresenting upstream work.

This document is a policy proposal. It does not itself change any repository's LICENSE, README, branch protection, visibility, settings, or code.

## 2. Repository classes

Classify every repository using live GitHub metadata and immutable repository ID:

- **ROOT / NON-FORK:** GitHub reports `fork: false`. This is a platform classification, not independent proof that every file was authored by ABU TAHER.
- **FORK:** GitHub reports `fork: true`. The upstream parent and original owner must be read from GitHub metadata; never infer them from the namespace or repository name.
- **PRIVATE:** private identifiers and metadata remain in an access-controlled private registry. Public artifacts may expose only an approved aggregate count or opaque placeholder.
- **UNKNOWN / INCOMPLETE:** missing parent, license, default branch, base SHA, or provenance evidence. No write; mark `SAFE HOLD`.

The current public snapshot contains 365 public repositories: 102 non-fork roots and 263 forks. Two additional private roots are represented only as an aggregate in public artifacts. Reconcile this dated snapshot against the live registry before any later batch.

## 3. License policy for Owner-designated ROOT repositories

### 3.1 Default recommendation

For a ROOT repository that has no existing license, whose source provenance is reviewed, and whose Owner confirms the repository is intended to be open source, use the **MIT License** as the default proposal. MIT is permissive and simple for reuse, modification, and redistribution, including commercial use, while requiring preservation of the copyright and license notice.

Suggested notice for original work actually owned by ABU TAHER:

```text
MIT License

Copyright (c) [YEAR] ABU TAHER

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

### 3.2 Do not overwrite an existing license

- If a ROOT repository already has a license, preserve it by default.
- Do not silently replace GPL, Apache-2.0, BSD, MPL, CC, custom, or any other existing license with MIT.
- If the existing license is unclear, conflicting, absent from source files, or inconsistent with included third-party material, mark `LICENSE_REVIEW_REQUIRED` and hold.
- A GitHub `NON_FORK_ROOT` classification does not prove that every file is original Owner-authored work. Review provenance, vendored code, copied templates, assets, fonts, datasets, and dependencies before adding a copyright notice.
- The year and copyright holder must be accurate. Do not invent a year or claim third-party material as Owner-authored.

## 4. Fork stewardship — respect upstream authors

A fork remains a fork. The original owner, parent repository, source history, copyright notices, license terms, and existing credits must be preserved.

Mandatory rules:

1. Fetch the exact fork metadata and verify `parent.id`, `parent.full_name`, `source.id`, and the original owner's identity from GitHub.
2. Read the upstream LICENSE and the fork's current LICENSE. Record the SPDX identifier when confidently available; otherwise use `NOASSERTION` / `LICENSE_NOT_FOUND`.
3. Never replace, delete, rewrite, or relicense the upstream LICENSE or copyright notices.
4. Never claim the original repository or its pre-existing code as authored by ABU TAHER.
5. Add an Owner-contribution credit only when a real contribution by ABU TAHER is evidenced and the upstream license/terms permit the proposed distribution and modification.
6. If the upstream license is absent, unclear, restrictive, or incompatible—or the parent cannot be verified—do not add a new license or alter attribution. Mark `SAFE HOLD`.
7. Keep original-owner credits and existing attribution intact. Add a clearly separate section; never place Owner credit above or in place of upstream authorship.
8. Keep upstream source URL, original repository name, and provenance visible where permitted.

Suggested README section (populate only from verified metadata and actual contribution evidence):

```markdown
## Upstream & Contribution Credits

- **Original project:** [VERIFIED_UPSTREAM_OWNER/REPOSITORY](VERIFIED_UPSTREAM_URL)
- **Original author / maintainer:** VERIFIED_UPSTREAM_OWNER
- **Original license:** VERIFIED_SPDX_OR_LICENSE_NAME — see the preserved upstream LICENSE.
- **Fork steward:** ABU TAHER — TRTT-VOYAGE
- **My contribution:** [Describe only the changes actually made by ABU TAHER.]
- **Attribution:** Original ownership, copyright notices, license terms, and upstream credits are preserved.
```

Do not publish placeholders as facts. Replace every placeholder with verified data or omit the field.

## 5. README identity and attribution for ROOT repositories

Where repository provenance confirms original Owner-authored work, use a concise, role-specific section:

```markdown
## Project & Ownership

- **Project steward:** ABU TAHER — TRTT-VOYAGE
- **Repository:** OWNER/REPOSITORY
- **License:** [Exact existing or Owner-approved license]
- **Original work:** Describe only the source/materials verified as Owner-authored.
- **Third-party materials:** Retain their original notices and license terms.
```

Do not claim ownership of imported libraries, generated assets with separate terms, third-party templates, or contributions from other authors. Keep credit distinct from the legal license grant.

## 6. Important distinction: license notice vs. README credit

A standard MIT license requires preservation of the copyright and permission notice in copies or substantial portions of the software. It does **not** make a separate README credit paragraph technically non-removable, and it does not guarantee that a repository's display name or README will never be edited by a later maintainer.

Do not add non-removal language to standard MIT and call it MIT. If the Owner wants a contractual, non-removable attribution condition, that is a different licensing/legal design and must receive separate review; it must not be presented as standard open-source MIT.

## 7. Canonical registry — no repeated repository hunting

Maintain one machine-readable registry keyed by immutable GitHub repository ID. The public registry may include public repository records only. Private records belong in an access-controlled private registry and must never leak through public exports, logs, PR descriptions, or generated pages.

Required fields for each repository record:

| Field | Requirement |
|---|---|
| `repository_id` | Exact numeric GitHub ID; primary identity key |
| `full_name` / `html_url` | Exact canonical name and URL |
| `visibility` | public/private, read live |
| `default_branch` / `base_sha` | Exact branch and observed base commit SHA |
| `fork` | Exact GitHub boolean |
| `parent_id` / `parent_full_name` / `parent_url` | Required for forks; fetched from GitHub |
| `source_id` / `source_full_name` | Upstream source identity when available |
| `license_spdx_id` / `license_name` | Exact GitHub license metadata plus file-level review |
| `license_path` / `license_blob_sha` | Existing license path and blob SHA, or explicit absent status |
| `readme_path` / `readme_blob_sha` | Existing README path and blob SHA |
| `provenance_status` | VERIFIED / PARTIAL / UNKNOWN |
| `upstream_review_status` | VERIFIED / SAFE_HOLD / NOT_APPLICABLE |
| `attribution_status` | PRESENT / PROPOSED / NOT_ALLOWED / NOT_NEEDED / SAFE_HOLD |
| `proposed_paths` | Exact paths only; never wildcard |
| `expected_base_sha` | Must match at execution time |
| `grant_id` | Exact Owner-approved grant reference |
| `approval_status` | WAITING_FOR_OWNER / APPROVED / REVOKED / EXPIRED |
| `observed_at` | ISO-8601 timestamp for source freshness |

The registry is metadata and evidence, not proof of code quality, authorship, runtime integration, or deployment.

## 8. Per-repository change authorization envelope

No repository write is allowed merely because it appears in the inventory or because the GitHub App can see it.

Every write-ready row must carry:

- Exact repository ID and full name.
- Exact action allowlist (for example: create branch, create/update specified file, create PR).
- Exact feature branch.
- Exact allowed file paths.
- Exact expected base SHA.
- Exact scope/change ID and policy version.
- Verified Owner approval evidence and timestamp.
- Expiry, revocation, and one-time consumption state.
- Confirmed App installation coverage and repository permissions.
- Repository-specific branch-protection/ruleset status.

No wildcard repository, branch, path, action, or base SHA. Any changed SHA, path, action, or scope requires a fresh grant. Missing or stale evidence means `SAFE HOLD`.

## 9. Execution sequence

1. Read the canonical public inventory; do not recount from memory.
2. Refresh the live repository metadata and reconcile by immutable ID.
3. For each fork, fetch and record parent/source metadata and both upstream/fork license evidence.
4. For each root, inspect README, LICENSE, provenance, dependencies, and third-party materials.
5. Produce a read-only readiness report; do not edit target repositories during discovery.
6. Prepare one focused PR per repository only after that repository's exact grant is verified.
7. Use a feature branch; never write directly to the default branch.
8. Run repository-appropriate checks and inspect the exact diff and resulting files.
9. Wait for Owner review and approval. Merge requires separate exact authorization under TheRules.
10. After merge, read back the resulting files and update the registry evidence.

A batch may group Owner review of many exact rows, but it does not remove row-level scope or per-repository checks.

## 10. Stop conditions

Set `SAFE HOLD` when any of the following occurs:

- Repository ID/name mismatch, inaccessible or archived repository, or uncertain owner.
- Fork parent/source metadata missing or inconsistent.
- Upstream or current license absent, ambiguous, or incompatible.
- Existing copyright or attribution would be removed, overwritten, or misrepresented.
- README or LICENSE path/blob SHA changed after approval.
- Default branch/base SHA changed after grant creation.
- No exact per-repository grant or Owner approval evidence.
- Required branch protection, checks, review, or installation permission is absent.
- Private identifiers appear in a public artifact.
- Duplicate/open PR or branch already exists for the same task.
- Any test, license, provenance, or privacy result is unverified.

## 11. Status vocabulary

Use only evidence-backed states:

- `PASS` — the defined check ran and passed.
- `FAIL` — the defined check ran and failed.
- `NOT TESTED` — the check was not run.
- `NOT VERIFIED` — evidence is incomplete.
- `BLOCKED` — a required permission, source, or decision is missing.
- `SAFE HOLD` — no write or merge until the named issue is resolved.
- `WAITING FOR OWNER` — Owner review/approval/merge is required.

## 12. Current T-27 boundary

This policy and the dated inventory PR prepare the governance foundation. They do not authorize mass README or LICENSE writes across the fleet. The public inventory currently has 365 public nodes; private identifiers remain excluded. Parent-owner/license verification for every fork, file-level provenance review for roots, exact per-repository grants, and live branch-protection checks remain separate gates.

**HUMAN LEADS. AI ASSISTS. GITHUB PROVES.**
