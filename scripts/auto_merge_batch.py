"""GitHub Actions runner for the T-26 finite auto-merge batch."""
import json
import os
import subprocess
import sys
from pathlib import Path

# Running a script by path sets sys.path[0] to scripts/, not the repository root.
REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
if str(REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT))

from control_plane.auto_merge_gate import REQUIRED_WORKFLOWS, evaluate_candidate, validate_manifest


def gh_json(endpoint):
    return json.loads(subprocess.check_output(["gh", "api", endpoint], text=True))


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

    number, head_sha = entry["number"], entry["head_sha"]
    pr = gh_json(f"repos/{repo}/pulls/{number}")
    main = gh_json(f"repos/{repo}/branches/{manifest['target_base']}")
    current_main_sha = main["commit"]["sha"]
    try:
        merge_ref = gh_json(f"repos/{repo}/git/ref/pull/{number}/merge")
        merge_candidate_sha = merge_ref["object"]["sha"]
        merge_commit = gh_json(f"repos/{repo}/git/commits/{merge_candidate_sha}")
    except subprocess.CalledProcessError:
        print("HOLD: GitHub has not produced a readable merge candidate.")
        return 0

    parents = [parent["sha"] for parent in merge_commit.get("parents", [])]
    runs = gh_json(
        f"repos/{repo}/actions/runs?head_sha={head_sha}&event=pull_request&per_page=100"
    ).get("workflow_runs", [])
    head_statuses = gh_json(f"repos/{repo}/commits/{head_sha}/statuses?per_page=100")
    merge_statuses = gh_json(f"repos/{repo}/commits/{merge_candidate_sha}/statuses?per_page=100")

    decision = evaluate_candidate(
        pr, runs, entry, current_main_sha, merge_candidate_sha, parents,
        head_statuses, merge_statuses,
    )
    print(json.dumps(decision, sort_keys=True))
    if not decision["eligible"]:
        print("HOLD: exact-head, current merge-ref and all three workflow proofs are not PASS.")
        return 0

    gh_command("pr", "merge", str(number), "--squash",
               "--match-head-commit", head_sha, "--repo", repo)
    after = gh_json(f"repos/{repo}/pulls/{number}")
    if not after.get("merged"):
        raise RuntimeError("GitHub did not confirm the PR merge")
    print(json.dumps({
        "merged": True, "pr_number": number, "head_sha": head_sha,
        "merge_commit_sha": after.get("merge_commit_sha"),
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
