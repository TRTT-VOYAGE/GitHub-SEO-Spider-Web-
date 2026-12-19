"""Dispatch missing exact-commit checks and merge only the first eligible batch PR."""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from control_plane.auto_merge_gate import STATUS_CONTEXTS, evaluate_candidate, validate_manifest


WORKFLOWS = {
    STATUS_CONTEXTS["head"]: "gup-spider-web-quality-gates.yml",
    STATUS_CONTEXTS["master"]: "master-trigger-partitioner.yml",
    STATUS_CONTEXTS["child"]: "child-pr-sha-integrity.yml",
}


def gh_json(endpoint):
    return json.loads(subprocess.check_output(["gh", "api", endpoint], text=True))


def gh_command(*args):
    subprocess.run(["gh", *args], check=True)


def post_status(repo, sha, context, state, description):
    gh_command(
        "api", "-X", "POST", f"repos/{repo}/statuses/{sha}",
        "-f", f"state={state}", "-f", f"context={context}",
        "-f", f"description={description[:140]}",
    )


def dispatch_workflow(repo, workflow_file, number, head_sha):
    gh_command(
        "workflow", "run", workflow_file, "--repo", repo, "--ref", "main",
        "-f", f"pr_number={number}", "-f", f"expected_head_sha={head_sha}",
    )


def get_first_open_entry(repo, manifest):
    open_prs = gh_json(f"repos/{repo}/pulls?state=open&per_page=100")
    open_numbers = {item["number"] for item in open_prs}
    return next((entry for entry in manifest["prs"] if entry["number"] in open_numbers), None)


def inspect_entry(repo, entry):
    number, head_sha = entry["number"], entry["head_sha"]
    pr = gh_json(f"repos/{repo}/pulls/{number}")
    main = gh_json(f"repos/{repo}/branches/main")
    current_main_sha = main["commit"]["sha"]
    merge_ref = gh_json(f"repos/{repo}/git/ref/pull/{number}/merge")
    merge_sha = merge_ref["object"]["sha"]
    merge_commit = gh_json(f"repos/{repo}/git/commits/{merge_sha}")
    parents = [parent["sha"] for parent in merge_commit.get("parents", [])]
    head_statuses = gh_json(f"repos/{repo}/commits/{head_sha}/statuses?per_page=100")
    merge_statuses = gh_json(f"repos/{repo}/commits/{merge_sha}/statuses?per_page=100")
    return pr, current_main_sha, merge_sha, parents, head_statuses, merge_statuses


def queue_missing_proofs(repo, entry, merge_sha, head_statuses, merge_statuses):
    number, head_sha = entry["number"], entry["head_sha"]
    sources = {
        STATUS_CONTEXTS["head"]: (head_sha, head_statuses),
        STATUS_CONTEXTS["master"]: (merge_sha, merge_statuses),
        STATUS_CONTEXTS["child"]: (merge_sha, merge_statuses),
    }
    queued = []
    for context, (sha, rows) in sources.items():
        state = next((x.get("state") for x in sorted(
            [x for x in rows if x.get("context") == context],
            key=lambda x: str(x.get("created_at", "")), reverse=True
        )), None)
        if state == "success" or state == "pending":
            continue
        if state in ("failure", "error"):
            print(f"HOLD: {context} is {state}; repair the PR before retry.")
            continue
        post_status(repo, sha, context, "pending", f"T-26 queued exact proof for PR #{number}")
        dispatch_workflow(repo, WORKFLOWS[context], number, head_sha)
        queued.append(context)
    if queued:
        print(json.dumps({"queued": queued, "pr_number": number, "head_sha": head_sha}, sort_keys=True))
    return queued


def process_first_open(repo, manifest):
    entry = get_first_open_entry(repo, manifest)
    if entry is None:
        print("DONE: all 80 authorized T-26 PRs are merged or no longer open.")
        return 0
    try:
        pr, main_sha, merge_sha, parents, head_statuses, merge_statuses = inspect_entry(repo, entry)
    except subprocess.CalledProcessError:
        print(f"HOLD: PR #{entry['number']} has no readable current merge candidate.")
        return 0

    if pr.get("state") != "open" or pr.get("draft") is True:
        print("HOLD: first batch PR is not an open ready PR.")
        return 0
    if pr.get("base", {}).get("ref") != "main":
        print("HOLD: first batch PR does not target main.")
        return 0
    if pr.get("head", {}).get("ref") != entry["branch"] or pr.get("head", {}).get("sha") != entry["head_sha"]:
        print("HOLD: first batch PR branch/head differs from the pinned manifest.")
        return 0
    if pr.get("mergeable") is not True or parents != [main_sha, entry["head_sha"]]:
        print(json.dumps({
            "hold": True, "pr_number": entry["number"], "mergeable": pr.get("mergeable"),
            "current_main": main_sha, "merge_candidate": merge_sha, "parents": parents,
        }, sort_keys=True))
        return 0

    decision = evaluate_candidate(
        pr, entry, main_sha, merge_sha, parents, head_statuses, merge_statuses
    )
    print(json.dumps(decision, sort_keys=True))
    if not decision["eligible"]:
        queue_missing_proofs(repo, entry, merge_sha, head_statuses, merge_statuses)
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
        "head_sha": entry["head_sha"], "merge_commit_sha": after.get("merge_commit_sha"),
    }, sort_keys=True))

    next_entry = get_first_open_entry(repo, manifest)
    if next_entry is not None:
        try:
            pr2, main2, merge2, parents2, head2, merge_statuses2 = inspect_entry(repo, next_entry)
            if (pr2.get("mergeable") is True and
                pr2.get("head", {}).get("sha") == next_entry["head_sha"] and
                parents2 == [main2, next_entry["head_sha"]]):
                queue_missing_proofs(repo, next_entry, merge2, head2, merge_statuses2)
        except subprocess.CalledProcessError:
            print(f"HOLD: next PR #{next_entry['number']} merge candidate is not ready yet.")
    return 0


def main():
    repo = os.environ.get("GITHUB_REPOSITORY")
    event_path = os.environ.get("GITHUB_EVENT_PATH")
    if not repo or not event_path:
        raise RuntimeError("GitHub Actions repository/event context is required")
    event = json.loads(Path(event_path).read_text(encoding="utf-8"))
    completed = event.get("workflow_run", {})
    allowed_events = set(WORKFLOWS.values())
    if completed.get("conclusion") != "success":
        print("SKIP: triggering workflow did not succeed.")
        return 0

    manifest = json.loads(Path("control_plane/auto_merge_batch.json").read_text(encoding="utf-8"))
    validate_manifest(manifest)
    if repo != manifest["repository"]:
        raise RuntimeError("repository does not match the authorized batch")
    return process_first_open(repo, manifest)


if __name__ == "__main__":
    sys.exit(main())
