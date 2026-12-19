# T-21 — Public Repository Graph Engine

**Work ID:** `T-21-PUBLIC-REPOSITORY-GRAPH`  
**Repository:** `TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB`  
**Historical coordination anchor:** [Mother PR #56](https://github.com/TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB/pull/56) — merged  
**Base:** `main`  
**Mode:** Offline / PLAN_ONLY  
**Owner:** ABU TAHER

## Objective

Create a deterministic graph snapshot from the existing T-14 public evidence-record contract. Group multiple evidence claims under one repository node and represent explicitly supplied relationships as graph edges.

## Delivered

- `control_plane/repository_graph.py` — `build_repository_graph(records, dependencies)`.
- `schemas/repository-graph.schema.json` — versioned public graph output contract.
- `tests/test_repository_graph.py` — deterministic output, grouping, duplicate IDs/edges, endpoint validation, malformed pointers, and public-lane rejection.
- Graph fingerprint is SHA-256 over the canonical graph payload before the fingerprint field is added.

## Evidence interpretation

- Nodes are derived from caller-supplied T-14 evidence records after the existing offline validator accepts their structure and freshness.
- Multiple claims remain visible; no “winning” or highest status is selected.
- Edges are caller-supplied relationship assertions. Each remains `ASSERTED` / `NOT_TESTED`; the engine does not inspect the referenced source file.
- A graph edge is not proof of a runtime, API, shared-data, deployment, or other technical dependency.
- Fingerprinting supports reproducibility, not authorship or authenticity.

## Safety boundary

Public evidence only. No private repository identifiers, network, GitHub API, file access, crawler, workflow dispatch, repository writes, status promotion, deployment, or release. The output is a static graph snapshot, not a live Spider Web runtime or a one-million-trigger execution system.

## Acceptance criteria

1. Valid T-14 records produce stable, sorted graph nodes.
2. Multiple claims for one repository are grouped without automatic status promotion.
3. Relationship endpoints must exist in the evidence-backed public node set.
4. Duplicate evidence IDs, duplicate edges, self-edges, unsupported relationship types and malformed source-relative references fail closed.
5. Every edge remains explicitly unverified.
6. Repeated equivalent input produces the same graph fingerprint.

## Verification

- Source read-back: PASS after commit.
- Local tests: NOT RUN in authoring environment.
- GitHub Actions: report exact outcomes for the exact PR head after they complete.
- Live repository discovery, technical dependency verification and runtime: NOT TESTED.

**Owner action:** Review and merge only if accepted. No merge, release or deployment is performed by the assistant.
