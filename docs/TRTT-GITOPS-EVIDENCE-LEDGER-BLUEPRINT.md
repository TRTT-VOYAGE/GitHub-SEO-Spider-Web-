# TRTT GitOps Evidence Ledger — Repository Blueprint

## Decision

Create one focused public repository: trtt-gitops-evidence-ledger.

## Why this repository exists

The Spider Web remains the master repository directory and TheRules remains the constitution. The new Evidence Ledger has one narrower responsibility: preserve source-linked records of what was actually changed, tested, approved, merged, and deployed across TRTT projects.

It complements trtt-github-gitops-pr-governance; it does not duplicate PR policy or act as a second master control plane.

## Initial scope

- Repository / branch / commit / PR identifiers.
- Actions workflow run and job references.
- Test command and concise test outcome.
- Owner review, approval, and merge state.
- Deployment URL only after a real verification.
- Blockers and limitations.

## Exclusions

- No secrets, tokens, credentials, private customer data, private repository content, or unredacted logs.
- No automatic monitoring, API, dashboard, or immutable audit claims at creation.
- No deployment or production access.
- No changes to existing repositories or Forks.

## Initial acceptance criteria

1. Owner token identity must be verified without displaying the token.
2. Create exactly one public repository with the fixed name.
3. Never change an existing private or unexpected repository.
4. Initialize a README with the evidence model, honest status vocabulary, privacy boundaries, and links to related TRTT projects.
5. Read back repository owner, public visibility, and README status.
6. Report workflow run and repository URL.

## Relationship map

- Master directory: https://github.com/TRTT-VOYAGE/GitHub-SEO-Spider-Web-
- Constitution: https://github.com/TRTT-VOYAGE/TheRules
- GitOps governance: https://github.com/TRTT-VOYAGE/trtt-github-gitops-pr-governance
- Headless publishing: https://github.com/TRTT-VOYAGE/trtt-headless-content-publishing-pipeline
- OS-AI: https://github.com/TRTT-VOYAGE/DR-DK-SOVEREIGN-AI-OS

## Google discovery note

The repository name and README are descriptive, but they do not guarantee indexing or ranking. Any future public pages must provide useful original content and remain crawlable without exposing sensitive data.

**Status:** blueprint prepared; actual repository creation waits for Owner merge and successful Actions verification.
