"""Create review-only remediation plans from public audit and readiness reports.

This tool proposes review tasks. It never edits repositories or creates PRs.
"""
import argparse
import json
from pathlib import Path

VALID_CLASSES = {
    "READY_FOR_NEXT_STAGE", "PARTIAL", "NOT_READY", "BLOCKED", "NOT_VERIFIED"
}


def _index(rows, label):
    if not isinstance(rows, list):
        raise ValueError(f"{label} repositories must be a list")
    indexed = {}
    for row in rows:
        if not isinstance(row, dict) or not row.get("repository"):
            raise ValueError(f"{label} contains an invalid repository row")
        name = row["repository"]
        if name in indexed:
            raise ValueError(f"{label} contains duplicate repository: {name}")
        indexed[name] = row
    return indexed


def _validate_pair(audit, classification):
    if not isinstance(audit, dict) or not isinstance(classification, dict):
        raise ValueError("Both inputs must be JSON objects")
    if audit.get("schema_version") != 1 or classification.get("schema_version") != 1:
        raise ValueError("Unsupported input schema; expected schema_version 1")
    if audit.get("scope") != "public_repositories_only" or audit.get("mode") != "read_only":
        raise ValueError("Audit input must be explicitly public-only and read-only")
    if classification.get("scope") != "public_repositories_only":
        raise ValueError("Classification input must be explicitly public-only")
    if classification.get("mode") != "classification_only":
        raise ValueError("Classification input must use classification_only mode")
    if classification.get("classification_policy") != "core-readiness-v1":
        raise ValueError("Unsupported classification policy")
    if audit.get("owner") != classification.get("owner"):
        raise ValueError("Audit and classification owners do not match")

    audit_rows = _index(audit.get("repositories"), "Audit")
    class_rows = _index(classification.get("repositories"), "Classification")
    if set(audit_rows) != set(class_rows):
        raise ValueError("Audit and classification repository sets do not match")

    for name, source in audit_rows.items():
        classified = class_rows[name]
        for field in ("readme_status", "pages_configuration_status", "caller_workflow_status", "archived"):
            if source.get(field) != classified.get(field):
                raise ValueError(f"Classification source mismatch for {name}: {field}")
        if classified.get("readiness_class") not in VALID_CLASSES:
            raise ValueError(f"Unknown readiness class for {name}")
    return audit_rows, class_rows


def _actions(row):
    actions = []
    readme = row.get("readme_status")
    pages = row.get("pages_configuration_status")
    caller = row.get("caller_workflow_status")

    if readme == "BLOCK_NOT_PRESENT":
        actions.append({
            "action": "REVIEW_README_AND_PREPARE_ROLE_SPECIFIC_IDENTITY_CAPTION",
            "status": "OWNER_REVIEW_REQUIRED",
            "detail": (
                "Inspect the existing README and prepare the six required identity fields "
                "(Repo Name, Job, Connects To, Input, Output, Rule) with verified, "
                "repository-specific values. Preserve existing content; do not paste "
                "generic or unverified claims."
            ),
        })
    elif readme in ("MISSING", "AMBIGUOUS_MARKERS", "NOT_VERIFIED"):
        actions.append({
            "action": "INSPECT_README_STATE",
            "status": "MANUAL_INSPECTION_REQUIRED",
            "detail": "Resolve the README evidence state before proposing an edit.",
        })

    if pages == "CONFIGURED":
        actions.append({
            "action": "PRESERVE_EXISTING_PAGES_CONFIGURATION",
            "status": "NO_CHANGE_PROPOSED",
            "detail": "Pages is already marked CONFIGURED by the source audit; do not change it solely to improve readiness classification.",
        })
    elif pages != "CONFIGURED":
        actions.append({
            "action": "REVIEW_PAGES_CONFIGURATION",
            "status": "OWNER_REVIEW_REQUIRED",
            "detail": "Inspect the repository's deployment model before proposing any Pages change.",
        })

    if caller == "NOT_INSTALLED":
        actions.append({
            "action": "REVIEW_CALLER_WORKFLOW_COMPATIBILITY",
            "status": "OWNER_REVIEW_REQUIRED",
            "detail": (
                "Inspect existing workflows, framework/build commands, Pages source, "
                "permissions and deployment ownership. Add the shared caller workflow "
                "only if compatible and separately approved; never overwrite existing workflows."
            ),
        })
    elif caller == "NOT_VERIFIED":
        actions.append({
            "action": "VERIFY_CALLER_WORKFLOW_STATE",
            "status": "MANUAL_INSPECTION_REQUIRED",
            "detail": "The caller workflow state is not verified; inspect before proposing a change.",
        })

    return actions


def build_plan(audit, classification):
    audit_rows, class_rows = _validate_pair(audit, classification)
    planned = []
    for name in sorted(class_rows, key=str.casefold):
        row = class_rows[name]
        if row.get("readiness_class") != "PARTIAL":
            continue
        source = audit_rows[name]
        actions = _actions(source)
        planned.append({
            "repository": name,
            "default_branch": source.get("default_branch"),
            "readiness_class": "PARTIAL",
            "readme_status": source.get("readme_status"),
            "pages_configuration_status": source.get("pages_configuration_status"),
            "caller_workflow_status": source.get("caller_workflow_status"),
            "actions": actions,
            "live_status": "NOT_TESTED",
            "child_pr_created": False,
        })

    action_counts = {}
    for item in planned:
        for action in item["actions"]:
            key = action["action"]
            action_counts[key] = action_counts.get(key, 0) + 1

    return {
        "schema_version": 1,
        "owner": audit.get("owner"),
        "source_observed_at_utc": audit.get("observed_at_utc"),
        "classification_policy": classification.get("classification_policy"),
        "scope": "public_repositories_only",
        "mode": "remediation_plan_only",
        "target_class": "PARTIAL",
        "summary": {
            "partial_repositories_reviewed": len(planned),
            "action_counts": action_counts,
            "child_prs_created": 0,
            "repository_changes_made": False,
            "live_verification": "NOT_TESTED",
        },
        "repositories": planned,
        "owner_gate": (
            "Every proposed repository change requires repository-specific inspection, "
            "a focused PR, and Owner review/approval before merge."
        ),
    }


def markdown_report(result):
    lines = [
        f"# Owner-gated remediation plan — {result.get('owner') or 'unknown owner'}",
        "",
        f"- **Source audit (UTC):** {result.get('source_observed_at_utc') or 'not supplied'}",
        "- **Scope:** public repositories only.",
        "- **Mode:** plan only; no repository changes or Child PR creation.",
        "- **Target:** PARTIAL repositories.",
        "- **Live verification:** NOT TESTED.",
        "",
        "## Summary",
        "",
        f"- **PARTIAL repositories reviewed:** {result['summary']['partial_repositories_reviewed']}",
        f"- **Child PRs created:** {result['summary']['child_prs_created']}",
        f"- **Repository changes made:** {result['summary']['repository_changes_made']}",
        "",
        "## Action totals",
        "",
    ]
    for action, count in sorted(result["summary"]["action_counts"].items()):
        lines.append(f"- **{action}:** {count}")
    lines += [
        "",
        "## Repository plan",
        "",
        "| Repository | README | Pages | Caller | Proposed review actions | Live |",
        "|---|---|---|---|---|---|",
    ]
    for row in result["repositories"]:
        actions = "; ".join(action["action"] for action in row["actions"]) or "NO_ACTION_GENERATED"
        lines.append(
            f"| {row['repository']} | {row['readme_status']} | "
            f"{row['pages_configuration_status']} | {row['caller_workflow_status']} | "
            f"{actions} | NOT_TESTED |"
        )
    lines += [
        "",
        "## Owner gate and safety boundaries",
        "",
        result["owner_gate"],
        "",
        "- README edits must use verified, repository-specific values for all six TheRules identity fields.",
        "- Existing workflows must be inspected; compatibility must not be inferred from a missing caller file.",
        "- Existing Pages configuration is preserved when the audit reports CONFIGURED.",
        "- No repository is modified and no Child PR is created by this planner.",
        "- A merge does not prove a live deployment; HTTP/build/deployment checks remain separate.",
        "",
    ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", default="repository-fleet-audit.json")
    parser.add_argument("--classification", default="core-readiness-classification.json")
    parser.add_argument("--json-out", default="readiness-remediation-plan.json")
    parser.add_argument("--markdown-out", default="readiness-remediation-plan.md")
    args = parser.parse_args()
    audit = json.loads(Path(args.audit).read_text(encoding="utf-8"))
    classification = json.loads(Path(args.classification).read_text(encoding="utf-8"))
    result = build_plan(audit, classification)
    Path(args.json_out).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    Path(args.markdown_out).write_text(markdown_report(result) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], indent=2, sort_keys=True))
    print("PASS: owner-gated remediation plan written")


if __name__ == "__main__":
    main()
