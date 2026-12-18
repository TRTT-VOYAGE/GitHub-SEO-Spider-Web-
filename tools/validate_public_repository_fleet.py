"""Validate a public-only, non-fork repository registry."""
import sys
from pathlib import Path
import json

REQUIRED_GOVERNANCE = {
    "public_scope_only": True,
    "owner_approval_required_for_target_changes": True,
    "direct_main_writes": False,
    "automatic_child_pr_creation": False,
    "workflow_installation": False,
    "deployment": False,
    "live_claims_from_configuration": False,
}
EXPECTED_TOP_LEVEL_KEYS = {
    "schema_version", "registry_id", "owner", "observed_on", "source",
    "scope", "mode", "governance", "summary", "nodes", "excluded_fork_index",
}
EXPECTED_NODE_KEYS = {
    "repository", "repository_id", "default_branch", "visibility", "archived",
    "fork_status", "fleet_status", "onboarding_status", "gup_role",
    "role_implementation_status", "live_status", "target_repository_modified",
    "child_pr_created", "repository_origin_status",
}
EXPECTED_SUMMARY_KEYS = {
    "public_repositories_registered", "pilot_selected", "onboarding_not_started",
    "archived_public_repositories", "public_forks_verified",
    "public_non_fork_repositories_verified", "fork_status_not_verified",
    "target_repositories_modified", "child_prs_created", "live_verified",
}
FORBIDDEN_KEY_MARKERS = ("private", "total_repositories_represented",
                         "total_non_fork_repositories_verified", "total_forks_verified")
FORBIDDEN_VALUE_MARKERS = (
    "PRIVATE-OPAQUE-", "user:TRTT-VOYAGE is:private", "private_inventory",
    "private_non_fork_count", "private_repositories_opaque_registered",
    "private_non_fork_repositories_verified", "private_forks_verified",
    "private_registry_path",
)


def _privacy_errors(value, path="$"):
    errors = []
    if isinstance(value, dict):
        for key, child in value.items():
            key_text = str(key).casefold()
            if any(marker in key_text for marker in FORBIDDEN_KEY_MARKERS):
                errors.append(path + "." + str(key) + ": non-public inventory field forbidden")
            errors.extend(_privacy_errors(child, path + "." + str(key)))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            errors.extend(_privacy_errors(child, path + "[" + str(index) + "]"))
    elif isinstance(value, str):
        lowered = value.casefold()
        if any(marker.casefold() in lowered for marker in FORBIDDEN_VALUE_MARKERS):
            errors.append(path + ": private inventory detail or opaque placeholder forbidden")
    return errors


def validate_registry(data):
    errors = _privacy_errors(data)
    if set(data) != EXPECTED_TOP_LEVEL_KEYS:
        errors.append("top-level keys must match the public-only registry contract")
    if data.get("schema_version") != 1:
        errors.append("schema_version must be 1")
    if data.get("owner") != "TRTT-VOYAGE":
        errors.append("owner must be TRTT-VOYAGE")
    if data.get("scope") != "public_repositories_only":
        errors.append("scope must remain public_repositories_only")
    if data.get("mode") != "registry_only":
        errors.append("mode must remain registry_only")

    governance = data.get("governance", {})
    for key, expected in REQUIRED_GOVERNANCE.items():
        if governance.get(key) is not expected:
            errors.append("governance." + key + " must be " + str(expected))
    if set(governance) != set(REQUIRED_GOVERNANCE):
        errors.append("governance keys must match the public-only contract")

    source = data.get("source", {})
    if source.get("query") != "user:TRTT-VOYAGE is:public fork:false":
        errors.append("source query must explicitly select public non-forks")
    page_counts = source.get("result_counts_by_page")
    if not isinstance(page_counts, list) or not page_counts:
        errors.append("source result_counts_by_page must be a non-empty list")
        page_counts = []
    elif any(type(count) is not int or not 1 <= count <= 100 for count in page_counts):
        errors.append("source page counts must be integers from 1 through 100")
    if type(source.get("pages_read")) is not int or source.get("pages_read") != len(page_counts):
        errors.append("source pagination count does not match result_counts_by_page")

    nodes = data.get("nodes")
    if not isinstance(nodes, list):
        errors.append("nodes must be a list")
        nodes = []
    if page_counts and all(type(count) is int and 1 <= count <= 100 for count in page_counts):
        if sum(page_counts) != len(nodes):
            errors.append("source page result total must match the public node count")

    names = []
    for node in nodes:
        if not isinstance(node, dict):
            errors.append("each public node must be an object")
            continue
        if set(node) != EXPECTED_NODE_KEYS:
            errors.append("node keys must match the strict public-only repository contract")
        name = node.get("repository")
        names.append(name)
        if not isinstance(name, str) or not name.startswith("TRTT-VOYAGE/"):
            errors.append("invalid repository owner/name: " + str(name))
        if node.get("visibility") != "public":
            errors.append(str(name) + ": named nodes must be public")
        if "private" in node and node.get("private") is not False:
            errors.append(str(name) + ": private metadata forbidden")
        if not isinstance(node.get("repository_id"), int):
            errors.append(str(name) + ": repository_id must be integer")
        if not isinstance(node.get("default_branch"), str) or not node.get("default_branch"):
            errors.append(str(name) + ": default_branch required")
        if not isinstance(node.get("archived"), bool):
            errors.append(str(name) + ": archived must be boolean")
        if node.get("fork_status") != "NOT_FORK":
            errors.append(str(name) + ": Spider Web fleet may contain only verified non-forks")
        if node.get("repository_origin_status") != "NON_FORK_REPOSITORY":
            errors.append(str(name) + ": repository origin status mismatch")
        if node.get("fleet_status") != "DISCOVERED":
            errors.append(str(name) + ": fleet_status must be DISCOVERED")
        if node.get("onboarding_status") not in {"NOT_STARTED", "PILOT_SELECTED"}:
            errors.append(str(name) + ": onboarding_status is invalid")
        if node.get("role_implementation_status") != "NOT_CODE_VERIFIED":
            errors.append(str(name) + ": role implementation must remain unverified")
        if node.get("live_status") != "NOT_TESTED":
            errors.append(str(name) + ": live_status must remain NOT_TESTED")
        if node.get("target_repository_modified") is not False:
            errors.append(str(name) + ": target writes forbidden")
        if node.get("child_pr_created") is not False:
            errors.append(str(name) + ": Child PR creation forbidden")

    if len(names) != len(set(names)):
        errors.append("public repository names must be unique")

    summary = data.get("summary", {})
    if set(summary) != EXPECTED_SUMMARY_KEYS:
        errors.append("summary keys must match the public-only contract")
    public_non_fork_count = sum(n.get("fork_status") == "NOT_FORK" for n in nodes if isinstance(n, dict))
    not_started_count = sum(n.get("onboarding_status") == "NOT_STARTED" for n in nodes if isinstance(n, dict))
    pilot_selected_count = sum(n.get("onboarding_status") == "PILOT_SELECTED" for n in nodes if isinstance(n, dict))
    archived_count = sum(n.get("archived") is True for n in nodes if isinstance(n, dict))
    expected_summary = {
        "public_repositories_registered": len(nodes),
        "pilot_selected": pilot_selected_count,
        "onboarding_not_started": not_started_count,
        "archived_public_repositories": archived_count,
        "public_forks_verified": 0,
        "public_non_fork_repositories_verified": public_non_fork_count,
        "fork_status_not_verified": 0,
        "target_repositories_modified": 0,
        "child_prs_created": 0,
        "live_verified": 0,
    }
    for key, expected_value in expected_summary.items():
        if summary.get(key) != expected_value:
            errors.append("summary." + key + " must equal " + str(expected_value))

    if data.get("excluded_fork_index", {}).get("pull_request") != 34:
        errors.append("PR #34 fork index reference missing")
    if data.get("excluded_fork_index", {}).get("public_forks_moved_to_reference_index") != 263:
        errors.append("PR #34 public fork snapshot count mismatch")
    return errors


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("config/public_repository_fleet.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    errors = validate_registry(data)
    if errors:
        for error in errors:
            print("FAIL: " + error)
        raise SystemExit(1)
    summary = data["summary"]
    print(
        "PASS: " + str(len(data["nodes"])) + " public non-forks; "
        + str(summary["pilot_selected"]) + " pilot-selected; "
        + str(summary["onboarding_not_started"]) + " not started."
    )


if __name__ == "__main__":
    main()
