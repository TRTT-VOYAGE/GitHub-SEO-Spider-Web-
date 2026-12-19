"""Dispatch missing exact-commit checks and merge only the first eligible batch PR."""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from control_plane.auto_merge_gate import (
    REQUIRED_WORKFLOWS, STATUS_CONTEXTS, evaluate_candidate,
    validate_manifest, validate_refreshed_head,
)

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


def latest_context_state(rows, context):
    candidates = [x for x in rows if x.get("context") == context]
    if not candidates:
        return None
    return max(candidates, key=lambda x: str(x.get("created_at", ""))).get("state")


def has_active_workflow_run(runs):
    """Return true only while a workflow-dispatch run is queued or running."""
    return any(run.get("status") in ("queued", "in_progress") for run in runs)


def workflow_dispatch_is_active(repo, workflow_file):
    workflow = gh_json(f"repos/{repo}/actions/workflows/{workflow_file}")
    runs = gh_json(
        f"repos/{repo}/actions/workflows/{workflow['id']}/runs"
        "?branch=main&event=workflow_dispatch&per_page=50"
    )
    return has_active_workflow_run(runs.get("workflow_runs", []))


def queue_missing_proofs(repo, entry, merge_sha, head_statuses, merge_statuses):
    number, head_sha = entry["number"], entry["head_sha"]
    sources = {
        STATUS_CONTEXTS["head"]: (head_sha, head_statuses),
        STATUS_CONTEXTS["master"]: (merge_sha, merge_statuses),
        STATUS_CONTEXTS["child"]: (merge_sha, merge_statuses),
    }
    queued = []
    for context, (sha, rows) in sources.items():
        state = latest_context_state(rows, context)
        if state == "success":
            continue
        if state in ("failure", "error"):
            print(f"HOLD: {context} is {state}; repair the PR before retry.")
            continue
        workflow_file = WORKFLOWS[context]
        if state == "pending" and workflow_dispatch_is_active(repo, workflow_file):
            continue
        # A stale pending status from a pull_request run with conclusion
        # action_required is not proof that the required workflow_dispatch ran.
        post_status(repo, sha, context, "pending", f"T-26 queued exact proof for PR #{number}")
        dispatch_workflow(repo, workflow_file, number, head_sha)
        queued.append(context)
    if queued:
        print(json.dumps({"queued": queued, "pr_number": number, "head_sha": head_sha}, sort_keys=True))
    return queued


def get_first_open_entry(repo, manifest):
    open_prs = gh_json(f"repos/{repo}/pulls?state=open&per_page=100")
    open_numbers = {item["number"] for item in open_prs}
    return next((entry for entry in manifest["prs"] if entry["number"] in open_numbers), None)


def prepare_entry(repo, entry):
    number = entry["number"]
    pr = gh_json(f"repos/{repo}/pulls/{number}")
    if (pr.get("state") != "open" or pr.get("draft") is True
            or pr.get("base", {}).get("ref") != "main"
            or pr.get("head", {}).get("ref") != entry["branch"]):
        raise RuntimeError("PR state, draft, base or branch does not match the batch contract")

    for attempt in range(5):
        main_sha = gh_json(f"repos/{repo}/branches/main")["commit"]["sha"]
        current_head = pr["head"]["sha"]
        original_compare = gh_json(f"repos/{repo}/compare/{entry['head_sha']}...{current_head}")
        if not (
            original_compare.get("status") in ("ahead", "identical")
            and original_compare.get("behind_by") == 0
        ):
            raise RuntimeError("current PR head is not a descendant of the Owner-pinned head")

        merge_ref = None
        merge_commit = None
        for _ in range(5):
            try:
                merge_ref = gh_json(f"repos/{repo}/git/ref/pull/{number}/merge")
                merge_commit = gh_json(f"repos/{repo}/git/commits/{merge_ref['object']['sha']}")
                break
            except subprocess.CalledProcessError:
                time.sleep(2)
        if merge_ref is None or merge_commit is None:
            raise RuntimeError("GitHub current merge candidate is not available")

        merge_sha = merge_ref["object"]["sha"]
        parents = [parent["sha"] for parent in merge_commit.get("parents", [])]
        if parents != [main_sha, current_head]:
            # GitHub can retain a merge ref from the previous PR head after a
            # fast-forward update. Reopen the same PR and wait for exact parents.
            gh_command("pr", "close", str(number), "--repo", repo)
            gh_command("pr", "reopen", str(number), "--repo", repo)
            refreshed = False
            for _ in range(10):
                time.sleep(2)
                pr = gh_json(f"repos/{repo}/pulls/{number}")
                if (pr.get("state") != "open"
                        or pr.get("head", {}).get("ref") != entry["branch"]):
                    raise RuntimeError("PR identity changed during merge-ref refresh")
                main_sha = gh_json(f"repos/{repo}/branches/main")["commit"]["sha"]
                current_head = pr["head"]["sha"]
                original_compare = gh_json(f"repos/{repo}/compare/{entry['head_sha']}...{current_head}")
                if not (
                    original_compare.get("status") in ("ahead", "identical")
                    and original_compare.get("behind_by") == 0
                ):
                    raise RuntimeError("refreshed PR head no longer descends from the pinned head")
                merge_ref = gh_json(f"repos/{repo}/git/ref/pull/{number}/merge")
                merge_sha = merge_ref["object"]["sha"]
                merge_commit = gh_json(f"repos/{repo}/git/commits/{merge_sha}")
                parents = [parent["sha"] for parent in merge_commit.get("parents", [])]
                if parents == [main_sha, current_head]:
                    refreshed = True
                    break
            if not refreshed:
                raise RuntimeError("GitHub did not refresh the merge ref to current main and PR head")

        base_compare = gh_json(f"repos/{repo}/compare/{main_sha}...{current_head}")
        base_current = (
            base_compare.get("status") in ("ahead", "identical")
            and base_compare.get("behind_by") == 0
        )
        if base_current:
            # GitHub recalculates mergeability asynchronously after a branch ref
            # update or PR reopen. Wait briefly; a persistent conflict remains HOLD.
            for _ in range(10):
                if pr.get("mergeable") is True:
                    break
                time.sleep(2)
                pr = gh_json(f"repos/{repo}/pulls/{number}")
                if (pr.get("state") != "open"
                        or pr.get("head", {}).get("sha") != current_head
                        or pr.get("head", {}).get("ref") != entry["branch"]):
                    raise RuntimeError("PR identity changed during mergeability refresh")
            if pr.get("mergeable") is not True:
                raise RuntimeError("GitHub does not report the current PR mergeable after refresh")
            effective = dict(entry)
            effective["head_sha"] = current_head
            head_statuses = gh_json(f"repos/{repo}/commits/{current_head}/statuses?per_page=100")
            merge_statuses = gh_json(f"repos/{repo}/commits/{merge_sha}/statuses?per_page=100")
            return pr, effective, main_sha, merge_sha, parents, head_statuses, merge_statuses

        # The synthetic merge commit has current PR head as a parent. Move the
        # branch ref to it with force=false: a fast-forward only, never a rewrite.
        gh_command(
            "api", "-X", "PATCH",
            f"repos/{repo}/git/refs/heads/{entry['branch']}",
            "-f", f"sha={merge_sha}", "-F", "force=false",
        )
        previous_head = current_head
        for _ in range(5):
            time.sleep(2)
            pr = gh_json(f"repos/{repo}/pulls/{number}")
            if pr.get("head", {}).get("sha") != previous_head:
                break
        if pr.get("head", {}).get("sha") == previous_head:
            raise RuntimeError("non-force fast-forward branch update did not advance the PR head")

    raise RuntimeError("PR branch did not converge to the current main base")


def process_first_open(repo, manifest):
    entry = get_first_open_entry(repo, manifest)
    if entry is None:
        print("DONE: all 80 authorized T-26 PRs are merged or no longer open.")
        return 0
    try:
        prepared = prepare_entry(repo, entry)
    except (subprocess.CalledProcessError, RuntimeError) as exc:
        print(f"HOLD: PR #{entry['number']}: {exc}")
        return 0

    pr, effective, main_sha, merge_sha, parents, head_statuses, merge_statuses = prepared
    decision = evaluate_candidate(
        pr, effective, main_sha, merge_sha, parents, head_statuses, merge_statuses
    )
    print(json.dumps(decision, sort_keys=True))
    if not decision["eligible"]:
        queue_missing_proofs(repo, effective, merge_sha, head_statuses, merge_statuses)
        return 0

    gh_command(
        "pr", "merge", str(entry["number"]), "--squash",
        "--match-head-commit", effective["head_sha"], "--repo", repo,
    )
    after = gh_json(f"repos/{repo}/pulls/{entry['number']}")
    if not after.get("merged"):
        raise RuntimeError("GitHub did not confirm the PR merge")
    print(json.dumps({
        "merged": True, "pr_number": entry["number"],
        "head_sha": effective["head_sha"], "merge_commit_sha": after.get("merge_commit_sha"),
    }, sort_keys=True))

    next_entry = get_first_open_entry(repo, manifest)
    if next_entry is not None:
        try:
            next_prepared = prepare_entry(repo, next_entry)
            _, next_effective, _, next_merge, _, next_head_statuses, next_merge_statuses = next_prepared
            queue_missing_proofs(repo, next_effective, next_merge, next_head_statuses, next_merge_statuses)
        except (subprocess.CalledProcessError, RuntimeError) as exc:
            print(f"HOLD: next PR #{next_entry['number']}: {exc}")
    return 0


def main():
    repo = os.environ.get("GITHUB_REPOSITORY")
    event_path = os.environ.get("GITHUB_EVENT_PATH")
    if not repo or not event_path:
        raise RuntimeError("GitHub Actions repository/event context is required")
    event = json.loads(Path(event_path).read_text(encoding="utf-8"))
    event_name = os.environ.get("GITHUB_EVENT_NAME", "")
    if event_name == "workflow_run":
        completed = event.get("workflow_run", {})
        if completed.get("name") not in REQUIRED_WORKFLOWS or completed.get("conclusion") != "success":
            print("SKIP: event is not a successful authorized workflow.")
            return 0
    elif event_name not in ("workflow_dispatch", "push", "pull_request"):
        print("SKIP: unsupported controller event.")
        return 0

    manifest = json.loads(Path("control_plane/auto_merge_batch.json").read_text(encoding="utf-8"))
    validate_manifest(manifest)
    if repo != manifest["repository"]:
        raise RuntimeError("repository does not match the authorized batch")
    return process_first_open(repo, manifest)


if __name__ == "__main__":
    sys.exit(main())
