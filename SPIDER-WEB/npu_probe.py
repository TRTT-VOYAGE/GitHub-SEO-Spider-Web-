#!/usr/bin/env python3
"""Read-only KING-NPU metadata reachability and evidence-triage probe."""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

DEFAULT_MANIFEST = Path(__file__).with_name("pilot-manifest.json")


def probe(full_name: str) -> dict[str, Any]:
    if full_name.count("/") != 1 or any(ch.isspace() for ch in full_name):
        return {"repository": full_name, "status": "INVALID_INPUT"}
    request = urllib.request.Request(
        f"https://api.github.com/repos/{full_name}",
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "TRTT-VOYAGE-KING-NPU-Probe",
            "X-GitHub-Api-Version": "2022-11-28",
        },
        method="GET",
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            payload = json.loads(response.read().decode("utf-8"))
            if payload.get("full_name", "").casefold() != full_name.casefold():
                return {"repository": full_name, "status": "IDENTITY_MISMATCH"}
            if payload.get("private") is not False:
                return {"repository": full_name, "status": "NOT_PUBLIC"}
            required = ("id", "default_branch", "archived")
            if not all(key in payload for key in required):
                return {"repository": full_name, "status": "INCOMPLETE_METADATA"}
            return {
                "repository": full_name,
                "repository_id": payload["id"],
                "visibility": "public",
                "default_branch": payload["default_branch"],
                "archived": payload["archived"],
                "language": payload.get("language"),
                "pushed_at": payload.get("pushed_at"),
                "status": "CONNECTED_METADATA_ONLY",
                "http_status": response.status,
            }
    except urllib.error.HTTPError as exc:
        return {"repository": full_name, "status": "API_HTTP_ERROR", "http_status": exc.code}
    except (urllib.error.URLError, TimeoutError, UnicodeError, json.JSONDecodeError) as exc:
        return {"repository": full_name, "status": "API_READ_ERROR", "error_type": type(exc).__name__}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    args = parser.parse_args()
    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        repositories = manifest["repositories"]
        if manifest.get("scope") != "public_pilot_only":
            raise ValueError("manifest scope must be public_pilot_only")
        if not isinstance(repositories, list) or not repositories:
            raise ValueError("manifest repositories must be a non-empty array")
        if any(item.get("visibility") != "public" for item in repositories):
            raise ValueError("private records are forbidden in the public NPU probe")
    except (OSError, UnicodeError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        print(json.dumps({"status": "INVALID_MANIFEST", "error": str(exc)}), file=sys.stderr)
        return 2

    results = [probe(item.get("full_name", "")) for item in repositories]
    passed = sum(item.get("status") == "CONNECTED_METADATA_ONLY" for item in results)
    print(json.dumps({
        "probe": "KING-NPU",
        "mode": "READ_ONLY_PUBLIC_METADATA",
        "repositories_checked": len(results),
        "connected_metadata_only": passed,
        "failed": len(results) - passed,
        "runtime_health": "NOT_TESTED",
        "results": results,
    }, indent=2, sort_keys=True))
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
