"""Strict eligibility gate for the finite T-26 delegated merge batch."""
import re

REQUIRED_WORKFLOWS = (
    "GUP Spider Web Quality Gates",
    "Master Trigger Partitioner",
    "Child PR SHA Integrity",
)
STATUS_CONTEXTS = {
    "head": "diamond-king/gup-quality-gates",
    "master": "diamond-king/master-trigger-merge-candidate",
    "child": "diamond-king/child-pr-merge-candidate",
}
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
REPOSITORY = "TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB"


def validate_manifest(manifest):
    if not isinstance(manifest, dict):
        raise ValueError("manifest must be an object")
    if manifest.get("schema_version") != "1.0.0" or manifest.get("batch_id") != "T26-2026-12-19":
        raise ValueError("unsupported T-26 manifest identity")
    if manifest.get("owner_batch_authorized") is not True or manifest.get("authorized_by") != "ABU TAHER":
        raise ValueError("explicit Owner batch authorization is required")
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
        if isinstance(number, bool) or not isinstance(number, int) or number <= 0 or number in numbers:
            raise ValueError("invalid or duplicate PR number")
        if not isinstance(branch, str) or not branch or branch in branches:
            raise ValueError("invalid or duplicate branch")
        if not isinstance(sha, str) or not SHA_RE.fullmatch(sha):
            raise ValueError("invalid expected head SHA")
        numbers.add(number)
        branches.add(branch)
    return True


def validate_refreshed_head(original_sha, current_sha, current_main_sha,
                            original_compare, base_compare):
    """Allow only the pinned head or a non-destructive merge of current main into it."""
    if not all(isinstance(x, str) and SHA_RE.fullmatch(x) for x in
               (original_sha, current_sha, current_main_sha)):
        return False
    original_ok = (
        current_sha == original_sha
        or (
            original_compare.get("status") in ("ahead", "identical")
            and original_compare.get("behind_by") == 0
        )
    )
    base_ok = (
        base_compare.get("status") in ("ahead", "identical")
        and base_compare.get("behind_by") == 0
    )
    return original_ok and base_ok


def latest_status(statuses, context):
    candidates = [s for s in statuses if isinstance(s, dict) and s.get("context") == context]
    if not candidates:
        return None
    latest = max(candidates, key=lambda s: str(s.get("created_at", "")))
    return latest.get("state")


def evaluate_candidate(pr, expected, current_main_sha, merge_candidate_sha,
                       merge_candidate_parents, head_statuses, merge_statuses):
    """Only exact PR identity, current merge parents and three PASS statuses qualify."""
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
    if pr.get("head", {}).get("ref") != branch:
        reasons.append("BRANCH_MISMATCH")
    if pr.get("head", {}).get("sha") != head_sha:
        reasons.append("HEAD_SHA_MISMATCH")
    if pr.get("mergeable") is not True:
        reasons.append("NOT_MERGEABLE")
    if not isinstance(current_main_sha, str) or not SHA_RE.fullmatch(current_main_sha):
        reasons.append("INVALID_CURRENT_MAIN_SHA")
    if not isinstance(merge_candidate_sha, str) or not SHA_RE.fullmatch(merge_candidate_sha):
        reasons.append("INVALID_MERGE_CANDIDATE_SHA")
    if merge_candidate_parents != [current_main_sha, head_sha]:
        reasons.append("MERGE_CANDIDATE_NOT_CURRENT_BASE_PLUS_EXACT_HEAD")

    required = (
        (head_statuses, STATUS_CONTEXTS["head"]),
        (merge_statuses, STATUS_CONTEXTS["master"]),
        (merge_statuses, STATUS_CONTEXTS["child"]),
    )
    for source, context in required:
        state = latest_status(source, context)
        checks[context] = "PASS" if state == "success" else str(state or "MISSING").upper()
        if state != "success":
            reasons.append("STATUS_NOT_PASS:" + context)
    return {
        "eligible": not reasons, "pr_number": number, "head_sha": head_sha,
        "merge_candidate_sha": merge_candidate_sha, "checks": checks, "reasons": reasons,
    }
