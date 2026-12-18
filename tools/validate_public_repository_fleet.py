"""Validate the public-only Spider Web fleet registry."""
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
        errors.append("scope must be public_repositories_only")
    if data.get("mode") != "registry_only":
        errors.append("mode must be registry_only")
    governance = data.get("governance", {})
    for key, expected in REQUIRED_GOVERNANCE.items():
        if governance.get(key) is not expected:
            errors.append(f"governance.{key} must be {expected}")

    nodes = data.get("nodes")
    if not isinstance(nodes, list):
        errors.append("nodes must be a list")
        nodes = []
    names = []
    for node in nodes:
        if not isinstance(node, dict):
            errors.append("each node must be an object")
            continue
        name = node.get("repository")
        names.append(name)
        if not isinstance(name, str) or not name.startswith("TRTT-VOYAGE/"):
            errors.append(f"invalid repository owner/name: {name}")
        if node.get("visibility") != "public":
            errors.append(f"{name}: only public repositories may be registered")
        if "private" in node and node.get("private") is not False:
            errors.append(f"{name}: private repository metadata is forbidden")
        if not isinstance(node.get("repository_id"), int):
            errors.append(f"{name}: repository_id must be an integer")
        if not isinstance(node.get("default_branch"), str) or not node.get("default_branch"):
            errors.append(f"{name}: default_branch is required")
        if not isinstance(node.get("archived"), bool):
            errors.append(f"{name}: archived must be boolean")
        if node.get("fork_status") != "NOT_VERIFIED":
            errors.append(f"{name}: fork status must remain NOT_VERIFIED")
        if node.get("fleet_status") != "DISCOVERED":
            errors.append(f"{name}: fleet_status must be DISCOVERED")
        if node.get("role_implementation_status") != "NOT_CODE_VERIFIED":
            errors.append(f"{name}: role implementation must remain unverified")
        if node.get("live_status") != "NOT_TESTED":
            errors.append(f"{name}: live_status must remain NOT_TESTED")
        if node.get("target_repository_modified") is not False:
            errors.append(f"{name}: target_repository_modified must be false")
        if node.get("child_pr_created") is not False:
            errors.append(f"{name}: child_pr_created must be false")
    if len(names) != len(set(names)):
        errors.append("repository names must be unique")

    summary = data.get("summary", {})
    if summary.get("public_repositories_registered") != len(nodes):
        errors.append("summary public repository count must match nodes")
    if summary.get("target_repositories_modified") != 0:
        errors.append("target repository modifications must be zero")
    if summary.get("child_prs_created") != 0:
        errors.append("Child PR count must be zero")
    if summary.get("live_verified") != 0:
        errors.append("live verified count must be zero")
    return errors

def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("config/public_repository_fleet.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    errors = validate_registry(data)
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        raise SystemExit(1)
    print(f"PASS: {len(data['nodes'])} public repositories registered; private scope excluded; registry-only mode.")

if __name__ == "__main__":
    main()
