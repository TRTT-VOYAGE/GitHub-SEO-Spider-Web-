# Public Repository Directory

**Repository:** \`TRTT-VOYAGE/GitHub-SEO-Spider-Web-\`  
**Registry source:** [TheRules public Spider Web graph](https://github.com/TRTT-VOYAGE/TheRules/blob/main/registry/public-spider-web-graph.json)  
**Runtime source URL:** \`https://raw.githubusercontent.com/TRTT-VOYAGE/TheRules/main/registry/public-spider-web-graph.json\`

## Purpose

The Spider Web page loads the public-only registry from TheRules and presents a searchable, filterable repository directory. It does not call the GitHub API from the visitor's browser, request credentials, or mutate any repository.

## Data boundary

- Only records with \`visibility: public\`, a valid \`owner/repository\` identifier and a canonical \`https://github.com/owner/repository\` URL are rendered.
- The source registry intentionally excludes private repository identifiers, URLs, metadata and counts.
- The page displays project category and hub labels only when supplied by the registry; missing labels remain visibly unclassified or unassigned.
- The current registry source records its own observation date. The page displays that date rather than implying real-time synchronization.
- The registry source states that 104 non-fork records were returned and 89 public records were included in its 2026-12-16 snapshot. This is a source snapshot, not a guarantee of the current complete account inventory.

## Evidence labels

The directory is metadata-only. A repository appearing in the list does not prove that its code, dependencies, security posture, tests, runtime, deployment or business readiness have been audited. The registry's README-derived category is not a code review.

## Browser safety

- Repository links are validated against the canonical GitHub URL for the record identifier.
- Registry values are inserted with DOM \`textContent\`, not interpreted as HTML.
- External repository links open with \`noopener noreferrer\`.
- If the public registry cannot be fetched, the page displays a fallback message and retains the curated directory links.
- The browser makes one read-only request to the public raw registry file; no token or private account data is used.

## Tests

\`tests/public-repository-directory.test.cjs\` covers public-record validation, malformed registry rejection, search filtering, category/hub filtering and deterministic sorting. GitHub Actions runs this suite with Node's built-in test runner.

## Not provided

This directory does not provide repository code scanning, live GitHub account inventory, dependency analysis, branch protection verification, automated issue/PR creation, remote writes, crawler scheduling, GPU execution or search-ranking claims.
