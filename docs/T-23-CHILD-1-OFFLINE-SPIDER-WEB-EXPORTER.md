# T-23 Child PR 1 — Offline Spider Web Snapshot Exporter

## Delivered build

- Adds `control_plane/spider_web_build.py`, a local CLI that reads a supplied public registry JSON file.
- Runs the T-23 integrated validator and exports a complete JSON evidence report plus a self-contained static HTML control view.
- Rejects source/output path collisions and requires output directories to exist.
- Adds synthetic tests for successful export, overwrite protection and rejection of private-lane data.
- Adds the Owner's NO GHURANO execution contract to the README.

## Run locally

```bash
python -m control_plane.spider_web_build \
  --registry config/public_repository_fleet.json \
  --json-out build/spider-web-audit.json \
  --html-out build/spider-web-control-view.html
```

Create the `build/` directory before running. The CLI uses local files only.

## Safety and evidence

- Offline / PLAN_ONLY; no network, GitHub API, repository writes, workflow dispatch or deployment.
- Public-only input; private records are rejected.
- Dependency relationships remain assertions; evidence is not authenticated or promoted.
- The HTML view explicitly labels live status NOT_TESTED.
- Synthetic unit tests are added; local execution is NOT RUN in the authoring environment.
- GitHub Actions results must be checked against the exact PR head.
