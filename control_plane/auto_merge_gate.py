"""Strict eligibility gate for the finite T-26 delegated merge batch."""
import re

REQUIRED_WORKFLOWS = (
    "GUP Spider Web Quality Gates",
    "Master Trigger Partitioner",
    "Child PR SHA Integrity",
)
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
REPOSITORY = "TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB"


def validate_manifest(manifest):
    if not isinstance(manifest, dict):
        raise ValueError("manifest must be an object")
    if manifest.get("schema_version") != "1.0.0":
        raise ValueError("unsupported manifest schema")
    if manifest.get("batch_id") != "T26-2026-12-19":
        raise ValueError("unexpected batch id")
    if manifest.get("owner_batch_authorized") is not True:
        raise ValueError("explicit Owner batch authorization is required")
    if manifest.get("authorized_by") != "ABU TAHER":
        raise ValueError("unexpected authorizer")
    if manifest.get("repository") != REPOSITORY:
        raise ValueError("repository mismatch")
    if manifest.get("target_base") != "main" or manifest.get("merge_method") != "squash":
        raise ValueError("unsupported target or merge method")
    if manifest.get("required_workflows") != list(REQUIRED_WORKFLOWS):
        raise ValueError("required workflow set mismatch")
    if manifest.get("private_repository_data_included") is not False:
        raise ValueError("private data must remain excluded")
    entries = manifest.get("prs")
    if not isinstance(entries, list) or len(entries) != 80:
        raise ValueError("T-26 manifest must contain exactly 80 PRs")
    numbers, branches = set(), set()
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError("invalid PR entry")
        number, branch, sha = entry.get("number"), entry.get("branch"), entry.get("head_sha")
        if isinstance(number, bool) or not isinstance(number, int) or number <= 0:
            raise ValueError("invalid PR number")
        if number in numbers:
            raise ValueError("duplicate PR number")
        if not isinstance(branch, str) or not branch or branch in branches:
            raise ValueError("invalid or duplicate branch")
        if not isinstance(sha, str) or not SHA_RE.fullmatch(sha):
            raise ValueError("invalid expected head SHA")
        numbers.add(number)
        branches.add(branch)
    return True


def _run_is_for_current_base(run, expected_sha, current_main_sha):
    if run.get("head_sha") != expected_sha or run.get("event") != "pull_request":
        return False
    pull_requests = run.get("pull_requests")
    if not isinstance(pull_requests, list):
        return False
    return any(
        isinstance(item, dict)
        and item.get("head", {}).get("sha") == expected_sha
        and item.get("base", {}).get("ref") == "main"
        and item.get("base", {}).get("sha") == current_main_sha
        for item in pull_requests
    )


def evaluate_candidate(pr, workflow_runs, expected, current_main_sha):
    """Return eligibility only when PR identity and all exact-base checks pass."""
    reasons, checks = [], {}
    number, branch, head_sha = expected.get("number"), expected.get("branch"), expected.get("head_sha")
    if pr.get("number") != number:
        reasons.append("PR_NUMBER_MISMATCH")
    if pr.get("state") != "open":
        reasons.append("PR_NOT_OPEN")
    if pr.get("draft") is True:
        reasons.append("PR_IS_DRAFT")
    if pr.get("base", {}).get("ref") != "main":
        reasons.append("WRONG_BASE_BRANCH")
    if pr.get("base", {}).get("sha") != current_main_sha:
        reasons.append("BASE_NOT_CURRENT")
    if pr.get("head", {}).get("ref") != branch:
        reasons.append("BRANCH_MISMATCH")
    if pr.get("head", {}).get("sha") != head_sha:
        reasons.append("HEAD_SHA_MISMATCH")
    if pr.get("mergeable") is not True:
        reasons.append("NOT_MERGEABLE")

    for name in REQUIRED_WORKFLOWS:
        candidates = [
            run for run in workflow_runs
            if isinstance(run, dict)
            and run.get("name") == name
            and run.get("head_sha") == head_sha
            and run.get("event") == "pull_request"
        ]
        if not candidates:
            checks[name] = "MISSING"
            reasons.append("CHECK_MISSING:" + name)
            continue
        latest = max(
            candidates,
            key=lambda run: (
                str(run.get("created_at", "")),
                int(run.get("run_number", 0) or 0),
                int(run.get("run_attempt", 1) or 1),
            ),
        )
        current_base = _run_is_for_current_base(latest, head_sha, current_main_sha)
        passed = latest.get("status") == "completed" and latest.get("conclusion") == "success" and current_base
        checks[name] = "PASS" if passed else (
            "STALE_BASE" if latest.get("status") == "completed" and latest.get("conclusion") == "success" and not current_base
            else str(latest.get("conclusion") or latest.get("status") or "UNKNOWN").upper()
        )
        if not passed:
            reasons.append("CHECK_NOT_PASS:" + name)
    return {"eligible": not reasons, "pr_number": number, "head_sha": head_sha, "checks": checks, "reasons": reasons}
