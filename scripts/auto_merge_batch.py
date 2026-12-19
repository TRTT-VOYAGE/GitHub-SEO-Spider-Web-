"""GitHub Actions runner for the T-26 finite auto-merge batch.

Only the first still-open PR in the signed-off manifest can be merged per event.
The runner never executes PR code; it reads GitHub metadata and checks only.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

from control_plane.auto_merge_gate import REQUIRED_WORKFLOWS, evaluate_candidate, validate_manifest


def gh_json(endpoint):
    raw = subprocess.check_output(["gh", "api", endpoint], text=True)
    return json.loads(raw)


def gh_command(*args):
    subprocess.run(["gh", *args], check=True)


def main():
    repo = os.environ.get("GITHUB_REPOSITORY")
    event_path = os.environ.get("GITHUB_EVENT_PATH")
    if not repo or not event_path:
        raise RuntimeError("GitHub Actions repository/event context is required")
    event = json.loads(Path(event_path).read_text(encoding="utf-8"))
    completed = event.get("workflow_run", {})
    if completed.get("name") not in REQUIRED_WORKFLOWS or completed.get("conclusion") != "success":
        print("SKIP: event is not a successful authorized workflow.")
        return 0

    manifest = json.loads(Path("control_plane/auto_merge_batch.json").read_text(encoding="utf-8"))
    validate_manifest(manifest)
    if repo != manifest["repository"]:
        raise RuntimeError("repository does not match the authorized batch")

    open_prs = gh_json(f"repos/{repo}/pulls?state=open&per_page=100")
    open_by_number = {item["number"]: item for item in open_prs}
    entry = next((item for item in manifest["prs"] if item["number"] in open_by_number), None)
    if entry is None:
        print("DONE: no open PR remains in the T-26 batch.")
        return 0

    pr = gh_json(f"repos/{repo}/pulls/{entry['number']}")
    main = gh_json(f"repos/{repo}/branches/{manifest['target_base']}")
    current_main_sha = main["commit"]["sha"]
    runs = gh_json(
        f"repos/{repo}/actions/runs?head_sha={entry['head_sha']}&event=pull_request&per_page=100"
    ).get("workflow_runs", [])

    decision = evaluate_candidate(pr, runs, entry, current_main_sha)
    print(json.dumps(decision, sort_keys=True))
    if not decision["eligible"]:
        print("HOLD: no merge performed; exact-head/current-base gates are not all PASS.")
        return 0

    gh_command(
        "pr", "merge", str(entry["number"]), "--squash",
        "--match-head-commit", entry["head_sha"], "--repo", repo,
    )
    after = gh_json(f"repos/{repo}/pulls/{entry['number']}")
    if not after.get("merged"):
        raise RuntimeError("GitHub did not confirm the PR merge")
    print(json.dumps({
        "merged": True, "pr_number": entry["number"],
        "head_sha": entry["head"]["sha"] if isinstance(entry.get("head"), dict) else entry["head_sha"],
        "merge_commit_sha": after.get("merge_commit_sha"),
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
