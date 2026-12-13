undefined

## Operational Contract — Repository Registry & Discovery

**System role:** privacy-safe repository directory and relationship map. This repository records verified metadata and navigation; it is not proof that listed projects are implemented, connected, deployed or production-ready.

### Registry record contract
For each approved public repository, record only verified public fields: canonical repository URL, display name, declared role, visibility-safe category, default branch, fork/upstream relationship when confirmed, relevant dependencies, latest evidence date and status. Never expose private repository names, URLs, source details, credentials or personal data in public registry output.

### GitOps workflow
Inspect repository metadata and source evidence → plan the registry update → create a feature branch → update records and links → validate schema/links/duplicates where tools exist → review diff → open PR → wait for Owner merge → read back merged state.

### Evidence and status
Use VERIFIED, PARTIAL, NOT VERIFIED, NOT TESTED or BLOCKED for registry facts. A link existing is not proof that the destination works. A repository being listed is not proof of ownership of all upstream code. Record source URL, checked date and evidence for claims about branch, status or integration.

### Quality gates and privacy
Check link targets, canonical names, duplicate records, schema consistency, stale metadata and public/private boundaries. Do not publish private inventory or infer live integration from a dependency diagram. No automated cross-repository writes or deployment are implied by this README.

### Owner approval
Owner approval is required before exposing new repository relationships, changing repository identity/visibility, or modifying external navigation and deployment settings.
