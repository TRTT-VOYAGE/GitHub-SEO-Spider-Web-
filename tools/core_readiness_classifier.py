"""Classify public repository readiness from a read-only fleet audit JSON report.

This classifies configuration readiness only. It never proves a live deployment.
"""
import argparse
import json
from pathlib import Path

README_READY = "CONNECTED_BLOCK_PRESENT"
PAGES_READY = "CONFIGURED"
CALLER_READY = "PRESENT"
VALID_README = {README_READY, "BLOCK_NOT_PRESENT", "MISSING", "NOT_VERIFIED", "AMBIGUOUS_MARKERS"}
VALID_PAGES = {PAGES_READY, "NOT_ENABLED", "CONFIG_NOT_FOUND", "NOT_VERIFIED"}
VALID_CALLER = {CALLER_READY, "NOT_INSTALLED", "NOT_VERIFIED"}

CLASSES = ("READY_FOR_NEXT_STAGE", "PARTIAL", "NOT_READY", "BLOCKED", "NOT_VERIFIED")


def classify_repository(row):
    """Return a new classified row without mutating the source audit row."""
    if not isinstance(row, dict) or not row.get("repository"):
        raise ValueError("Each repository row must be an object with a repository name")

    readme = row.get("readme_status")
    pages = row.get("pages_configuration_status")
    caller = row.get("caller_workflow_status")

    if readme not in VALID_README or pages not in VALID_PAGES or caller not in VALID_CALLER:
        readiness = "NOT_VERIFIED"
        reason = "One or more required audit signals are missing or outside the known schema."
    elif row.get("archived") is True:
        readiness = "BLOCKED"
        reason = "Repository is archived; Owner review is required before any remediation."
    else:
        signals = (
            readme == README_READY,
            pages == PAGES_READY,
            caller == CALLER_READY,
        )
        passed = sum(signals)
        if passed == 3:
            readiness = "READY_FOR_NEXT_STAGE"
            reason = "README marker, Pages configuration, and caller workflow are all present."
        elif passed > 0:
            readiness = "PARTIAL"
            reason = "At least one readiness signal is present; remaining gaps need review."
        else:
            readiness = "NOT_READY"
            reason = "None of the three readiness signals is currently present."

    result = dict(row)
    result["readiness_class"] = readiness
    result["readiness_signals"] = {
        "readme_marker": readme == README_READY,
        "pages_configuration": pages == PAGES_READY,
        "caller_workflow": caller == CALLER_READY,
    }
    result["readiness_reason"] = reason
    result["live_status"] = "NOT_TESTED"
    return result


def classify_report(report):
    if not isinstance(report, dict):
        raise ValueError("Audit report must be a JSON object")
    if report.get("schema_version") != 1:
        raise ValueError("Unsupported audit schema_version; expected 1")
    if report.get("scope") != "public_repositories_only" or report.get("mode") != "read_only":
        raise ValueError("Refusing input that is not explicitly public-only and read-only")
    rows = report.get("repositories")
    if not isinstance(rows, list):
        raise ValueError("Audit report repositories must be a list")

    classified = [classify_repository(row) for row in rows]
    counts = {name: sum(row["readiness_class"] == name for row in classified) for name in CLASSES}
    return {
        "schema_version": 1,
        "owner": report.get("owner"),
        "source_observed_at_utc": report.get("observed_at_utc"),
        "scope": "public_repositories_only",
        "mode": "classification_only",
        "classification_policy": "core-readiness-v1",
        "live_verification": "NOT_TESTED",
        "summary": {"public_repositories_classified": len(classified), **counts},
        "repositories": classified,
    }


def markdown_report(result):
    lines = [
        f"# Core readiness classification — {result.get('owner') or 'unknown owner'}",
        "",
        f"- **Source audit (UTC):** {result.get('source_observed_at_utc') or 'not supplied'}",
        "- **Scope:** public repositories only.",
        "- **Mode:** classification only; no repository writes or settings changes.",
        "- **Live verification:** NOT TESTED. Configuration readiness is not deployment proof.",
        f"- **Policy:** {result['classification_policy']}",
        "",
        "## Summary",
        "",
    ]
    for key, value in result["summary"].items():
        lines.append(f"- **{key.replace('_', ' ')}:** {value}")
    lines += ["", "## Repository classifications", "", "| Repository | Class | README | Pages | Caller | Live |", "|---|---|---|---|---|---|"]
    for row in result["repositories"]:
        lines.append(
            f"| {row['repository']} | {row['readiness_class']} | {row['readme_status']} | "
            f"{row['pages_configuration_status']} | {row['caller_workflow_status']} | NOT_TESTED |"
        )
    lines += [
        "",
        "## Classification rules",
        "",
        "- READY_FOR_NEXT_STAGE: all three configuration signals are present and the repository is not archived.",
        "- PARTIAL: one or two configuration signals are present.",
        "- NOT_READY: none of the three configuration signals is present.",
        "- BLOCKED: repository is archived.",
        "- NOT_VERIFIED: required signal data is missing or unrecognized.",
        "- No class in this report means LIVE. HTTP availability, successful build, and deployment remain separate checks.",
        "",
    ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="repository-fleet-audit.json")
    parser.add_argument("--json-out", default="core-readiness-classification.json")
    parser.add_argument("--markdown-out", default="core-readiness-classification.md")
    args = parser.parse_args()
    report = json.loads(Path(args.input).read_text(encoding="utf-8"))
    result = classify_report(report)
    Path(args.json_out).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    Path(args.markdown_out).write_text(markdown_report(result) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], indent=2, sort_keys=True))
    print("PASS: core readiness classification reports written")


if __name__ == "__main__":
    main()
