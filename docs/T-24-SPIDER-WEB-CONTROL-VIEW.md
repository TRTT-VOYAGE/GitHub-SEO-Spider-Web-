# T-24 — Static Spider Web Control View

**Work ID:** `T-24-SPIDER-WEB-CONTROL-VIEW`  
**Repository:** `TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB`  
**Historical coordination anchor:** [Mother PR #56](https://github.com/TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB/pull/56) — merged  
**Base:** `main` · **Mode:** Static snapshot only · **Owner:** ABU TAHER

## Objective

Provide a safe, self-contained view model and HTML renderer for the public repository registry, with optional graph and evidence-matrix snapshots supplied by callers.

## Delivered

- `control_plane/control_view.py` — `build_control_view(registry, graph, readiness)` and `render_control_view_html(view)`.
- `tests/test_control_view.py` — public-only validation, graph/readiness cross-reference checks, HTML escaping and no-external-resource assertions.

## View semantics

- Registry rows are the public non-fork snapshot, not a live health check.
- Graph degree counts supplied relationship assertions; it does not prove technical dependencies.
- Readiness rows show claimed evidence statuses and review state only.
- Missing graph/readiness inputs are shown as absent, not inferred.
- The HTML output is static, self-contained, and has no JavaScript or external assets.

## Safety boundary

Private records are excluded. No network, GitHub API, file access, crawler, scripts, external resources, workflow dispatch, repository writes, status promotion, deployment or release. The rendered page states that live status is NOT TESTED.

## Acceptance criteria

1. Registry, graph and readiness inputs must all remain in the public lane.
2. Graph and readiness references outside the registry are rejected.
3. Repository rows are stable and sorted.
4. HTML text is escaped and the output has no scripts or external assets.
5. The view makes no live, operational-readiness or technical-dependency claim.

## Verification

- Feature branch and file read-back: record exact commit SHAs in the PR.
- Local tests: NOT RUN in authoring environment.
- Automatic PR checks: pending exact-head readback.
- Live dashboard hosting, crawler, network and deployment: NOT TESTED.

**Owner action:** Review and merge only if accepted. No merge, release or deployment is performed by the assistant.
