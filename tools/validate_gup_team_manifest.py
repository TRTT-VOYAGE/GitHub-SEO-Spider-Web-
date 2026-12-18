"""Validate the static GUP Spider Web pilot team manifest."""
import json
import sys
from pathlib import Path

REQUIRED_MEMBER_COUNT = 9
REQUIRED_SIGNALS = {
    "readme_status": "BLOCK_NOT_PRESENT",
    "pages_configuration_status": "CONFIGURED",
    "caller_workflow_status": "NOT_INSTALLED",
    "live_status": "NOT_TESTED",
}


def validate_manifest(data):
    errors = []
    if data.get("schema_version") != 1:
        errors.append("schema_version must be 1")
    if data.get("team_id") != "GUP-SPIDER-PILOT-09":
        errors.append("unexpected team_id")
    if data.get("owner") != "TRTT-VOYAGE":
        errors.append("owner must remain TRTT-VOYAGE")
    if data.get("governance", {}).get("owner_approval_required_for_target_changes") is not True:
        errors.append("target changes must require Owner approval")
    if data.get("governance", {}).get("direct_main_writes") is not False:
        errors.append("direct main writes must be disabled")
    if data.get("governance", {}).get("private_repositories_in_scope") is not False:
        errors.append("private repositories must be excluded")

    members = data.get("members")
    if not isinstance(members, list) or len(members) != REQUIRED_MEMBER_COUNT:
        errors.append(f"members must contain exactly {REQUIRED_MEMBER_COUNT} entries")
        members = members if isinstance(members, list) else []

    repositories = [m.get("repository") for m in members if isinstance(m, dict)]
    roles = [m.get("role") for m in members if isinstance(m, dict)]
    if len(repositories) != len(set(repositories)):
        errors.append("member repositories must be unique")
    if len(roles) != len(set(roles)):
        errors.append("member roles must be unique")

    for member in members:
        if not isinstance(member, dict):
            errors.append("member entries must be objects")
            continue
        if not str(member.get("repository", "")).startswith("TRTT-VOYAGE/"):
            errors.append(f"member repository must belong to TRTT-VOYAGE: {member.get('repository')}")
        for key, expected in REQUIRED_SIGNALS.items():
            if member.get(key) != expected:
                errors.append(f"{member.get('repository')}: {key} must be {expected}")
        if member.get("target_repo_modified") is not False:
            errors.append(f"{member.get('repository')}: target_repo_modified must be false")
        if member.get("child_pr_created") is not False:
            errors.append(f"{member.get('repository')}: child_pr_created must be false")
        if member.get("role_implementation_status") != "NOT_CODE_VERIFIED":
            errors.append(f"{member.get('repository')}: role implementation must remain unverified")

    summary = data.get("summary", {})
    if summary.get("selected_members") != REQUIRED_MEMBER_COUNT:
        errors.append("summary.selected_members must be 9")
    if summary.get("target_repositories_changed") != 0:
        errors.append("summary must report zero target repository changes")
    if summary.get("child_prs_created") != 0:
        errors.append("summary must report zero Child PRs")
    if summary.get("live_verified") != 0:
        errors.append("summary must report zero live-verified repositories")
    return errors


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("config/gup_team_nine_repo.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    errors = validate_manifest(data)
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        raise SystemExit(1)
    print("PASS: GUP nine-repository manifest is valid and Owner-gated.")


if __name__ == "__main__":
    main()
