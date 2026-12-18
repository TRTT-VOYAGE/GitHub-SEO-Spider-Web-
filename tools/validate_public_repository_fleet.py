"""Validate the public non-fork fleet and opaque-only private enrollment."""
import sys
from pathlib import Path
import json

REQUIRED_GOVERNANCE = {
    "private_repositories_in_scope": False,
    "owner_approval_required_for_target_changes": True,
    "direct_main_writes": False,
    "automatic_child_pr_creation": False,
    "workflow_installation": False,
    "deployment": False,
    "live_claims_from_configuration": False,
}


def validate_registry(data):
    errors = []
    if data.get("schema_version") != 1:
        errors.append("schema_version must be 1")
    if data.get("owner") != "TRTT-VOYAGE":
        errors.append("owner must be TRTT-VOYAGE")
    if data.get("scope") != "public_repositories_only":
        errors.append("scope must remain public_repositories_only")
    if data.get("mode") != "registry_only":
        errors.append("mode must remain registry_only")

    for key, expected in REQUIRED_GOVERNANCE.items():
        if data.get("governance", {}).get(key) is not expected:
            errors.append("governance." + key + " must be " + str(expected))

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

    private_inventory = data.get("private_inventory", {})
    private_nodes = private_inventory.get("nodes")
    if private_inventory.get("mode") != "opaque_enrollment_only" or not isinstance(private_nodes, list):
        errors.append("private inventory must use opaque_enrollment_only mode")
        private_nodes = []
    expected = ["PRIVATE-OPAQUE-" + str(i).zfill(3) for i in range(1, len(private_nodes) + 1)]
    actual = [n.get("opaque_node_id") for n in private_nodes if isinstance(n, dict)]
    if actual != expected:
        errors.append("private opaque IDs must be sequential and unique")

    for node in private_nodes:
        if not isinstance(node, dict):
            errors.append("each private node must be an object")
            continue
        if node.get("visibility") != "private" or node.get("enrollment_status") != "DISCOVERED_OPAQUE":
            errors.append("private nodes must remain opaque and discovered")
        if node.get("fork_status") != "NOT_FORK_OPAQUE" or node.get("repository_origin_status") != "NON_FORK_PRIVATE_OPAQUE":
            errors.append("private fork classification must remain non-fork and opaque")
        if node.get("metadata_exposed") is not False or node.get("code_accessed") is not False:
            errors.append("private metadata exposure and code access must remain false")
        if node.get("target_repository_modified") is not False or node.get("child_pr_created") is not False:
            errors.append("private target writes and Child PR creation must remain false")
        if {"repository", "repository_id", "url", "default_branch", "description"}.intersection(node):
            errors.append("private opaque node contains identifying metadata")

    summary = data.get("summary", {})
    public_non_fork_count = sum(n.get("fork_status") == "NOT_FORK" for n in nodes if isinstance(n, dict))
    private_non_fork_count = len(private_nodes)
    not_started_count = sum(n.get("onboarding_status") == "NOT_STARTED" for n in nodes if isinstance(n, dict))
    pilot_selected_count = sum(n.get("onboarding_status") == "PILOT_SELECTED" for n in nodes if isinstance(n, dict))

    expected_summary = {
        "public_repositories_registered": len(nodes),
        "pilot_selected": pilot_selected_count,
        "onboarding_not_started": not_started_count,
        "private_repositories_opaque_registered": private_non_fork_count,
        "total_repositories_represented": len(nodes) + private_non_fork_count,
        "public_forks_verified": 0,
        "private_forks_verified": 0,
        "total_forks_verified": 0,
        "public_non_fork_repositories_verified": public_non_fork_count,
        "private_non_fork_repositories_verified": private_non_fork_count,
        "total_non_fork_repositories_verified": public_non_fork_count + private_non_fork_count,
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
        "PASS: "
        + str(len(data["nodes"]))
        + " public non-forks; "
        + str(summary["pilot_selected"])
        + " pilot-selected; "
        + str(summary["onboarding_not_started"])
        + " not started; "
        + str(len(data["private_inventory"]["nodes"]))
        + " opaque private non-forks."
    )


if __name__ == "__main__":
    main()
