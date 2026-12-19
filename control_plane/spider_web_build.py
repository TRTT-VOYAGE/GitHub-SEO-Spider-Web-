"""Offline CLI to export the public Spider Web validator snapshot."""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from control_plane.spider_web_validator import validate_spider_web_snapshot
from control_plane.control_view import render_control_view_html


class SpiderWebBuildError(ValueError):
    """Raised when local snapshot export paths or inputs are invalid."""


def build_and_export_snapshot(
    registry_path: str | Path,
    json_output: str | Path,
    html_output: str | Path,
    *,
    now: datetime | None = None,
    max_age_days: int = 30,
) -> dict[str, Any]:
    """Read one local public registry and export its offline audit + HTML view."""
    source = Path(registry_path)
    json_path = Path(json_output)
    html_path = Path(html_output)
    resolved = [path.resolve() for path in (source, json_path, html_path)]
    if len(set(resolved)) != 3:
        raise SpiderWebBuildError("registry, JSON output and HTML output must be different paths")
    if not source.is_file():
        raise SpiderWebBuildError("registry_path must point to an existing file")
    if not json_path.parent.is_dir() or not html_path.parent.is_dir():
        raise SpiderWebBuildError("output parent directories must already exist")

    try:
        registry = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise SpiderWebBuildError(f"could not read registry JSON: {exc}") from exc
    if not isinstance(registry, dict):
        raise SpiderWebBuildError("registry JSON root must be an object")

    evaluation_time = now or datetime.now(timezone.utc)
    result = validate_spider_web_snapshot(registry, now=evaluation_time, max_age_days=max_age_days)
    html = render_control_view_html(result["components"]["control_view"])
    json_text = json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False) + "\n"

    try:
        json_path.write_text(json_text, encoding="utf-8")
        html_path.write_text(html, encoding="utf-8")
    except OSError as exc:
        raise SpiderWebBuildError(f"could not write snapshot outputs: {exc}") from exc

    return {
        "status": result["status"],
        "json_output": str(json_path),
        "html_output": str(html_path),
        "repositories": result["summary"]["repositories"],
        "checks_passed": result["summary"]["checks_passed"],
        "checks_failed": result["summary"]["checks_failed"],
        "live_status": result["components"]["control_view"]["live_status"],
        "mode": result["mode"],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", required=True, help="Local public fleet registry JSON")
    parser.add_argument("--json-out", required=True, help="Output path for the audit JSON")
    parser.add_argument("--html-out", required=True, help="Output path for the static HTML view")
    parser.add_argument("--max-age-days", type=int, default=30)
    args = parser.parse_args(argv)
    try:
        result = build_and_export_snapshot(
            args.registry, args.json_out, args.html_out, max_age_days=args.max_age_days
        )
    except (SpiderWebBuildError, ValueError) as exc:
        parser.exit(2, f"Spider Web build failed: {exc}\n")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
