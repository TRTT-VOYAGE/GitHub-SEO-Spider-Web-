"""Offline recovery and reconciliation planner for GUP Mother/Child PR evidence.

The planner compares caller-supplied PR snapshots and proposes append-only
recovery actions. It never edits branches, reopens/closes PRs, rewrites history,
calls GitHub, or performs network/filesystem operations.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping, Sequence
from typing import Any


RECONCILER_VERSION = "1.0.0"
ZERO_SHA256 = "0" * 64
_SHA40 = re.compile(r"^[0-9a-f]{40}$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_REPOSITORY = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
_ALLOWED_STATES = {"open", "closed"}


class ReconciliationError(ValueError):
    """Raised when supplied Mother/Child or audit evidence is inconsistent."""


def _object(value: Any, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ReconciliationError(f"{label} must be an object")
    return value


def _text(value: Any, label: str, maximum: int = 255) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > maximum:
        raise ReconciliationError(f"{label} must be a non-empty bounded string")
    if any(ord(char) < 32 for char in value):
        raise ReconciliationError(f"{label} contains control characters")
    return value.strip()


def _positive_int(value: Any, label: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ReconciliationError(f"{label} must be a positive integer")
    return value


def _sha(value: Any, pattern: re.Pattern[str], label: str) -> str:
    if not isinstance(value, str) or pattern.fullmatch(value) is None:
        raise ReconciliationError(f"{label} must be a canonical lowercase SHA")
    return value


def _sequence(value: Any, label: str, maximum: int) -> Sequence[Any]:
    if isinstance(value, (str, bytes)) or not isinstance(value, Sequence):
        raise ReconciliationError(f"{label} must be a sequence")
    if len(value) > maximum:
        raise ReconciliationError(f"{label} exceeds its configured limit")
    return value


def _canonical_digest(record: Mapping[str, Any]) -> str:
    payload = {key: value for key, value in record.items() if key != "digest_sha256"}
    encoded = json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def validate_append_only_ledger(
    ledger: Sequence[Mapping[str, Any]],
) -> list[dict[str, Any]]:
    """Validate a bounded hash-chained ledger without mutating its input."""
    records = _sequence(ledger, "ledger", 10000)
    validated: list[dict[str, Any]] = []
    previous = ZERO_SHA256
    for index, raw in enumerate(records, start=1):
        item = _object(raw, f"ledger[{index - 1}]")
        expected_fields = {
            "sequence",
            "event",
            "details",
            "previous_digest_sha256",
            "digest_sha256",
        }
        if set(item) != expected_fields:
            raise ReconciliationError("ledger record has missing or unsupported fields")
        if item["sequence"] != index:
            raise ReconciliationError("ledger sequence must be contiguous and append-only")
        event = _text(item["event"], f"ledger[{index - 1}].event", 120)
        details = _object(item["details"], f"ledger[{index - 1}].details")
        prior = _sha(
            item["previous_digest_sha256"],
            _SHA256,
            f"ledger[{index - 1}].previous_digest_sha256",
        )
        digest = _sha(
            item["digest_sha256"],
            _SHA256,
            f"ledger[{index - 1}].digest_sha256",
        )
        if prior != previous:
            raise ReconciliationError("ledger hash-chain predecessor does not match")
        candidate = {
            "sequence": index,
            "event": event,
            "details": dict(details),
            "previous_digest_sha256": prior,
        }
        if _canonical_digest(candidate) != digest:
            raise ReconciliationError("ledger record digest mismatch")
        validated.append({**candidate, "digest_sha256": digest})
        previous = digest
    return validated


def append_audit_event(
    ledger: Sequence[Mapping[str, Any]],
    *,
    event: str,
    details: Mapping[str, Any],
) -> list[dict[str, Any]]:
    """Return a new ledger with one hash-chained event; never edit prior entries."""
    validated = validate_append_only_ledger(ledger)
    if len(validated) >= 10000:
        raise ReconciliationError("ledger has reached its configured record limit")
    event_name = _text(event, "event", 120)
    event_details = dict(_object(details, "details"))
    previous = validated[-1]["digest_sha256"] if validated else ZERO_SHA256
    candidate = {
        "sequence": len(validated) + 1,
        "event": event_name,
        "details": event_details,
        "previous_digest_sha256": previous,
    }
    return [*validated, {**candidate, "digest_sha256": _canonical_digest(candidate)}]


def _validate_mother(mother: Any) -> dict[str, Any]:
    record = _object(mother, "mother")
    repository = _text(record.get("repository"), "mother.repository")
    if _REPOSITORY.fullmatch(repository) is None:
        raise ReconciliationError("mother.repository must be owner/name")
    state = record.get("state")
    if state not in _ALLOWED_STATES:
        raise ReconciliationError("mother.state must be open or closed")
    if record.get("merged") is not False:
        raise ReconciliationError("Mother PR must remain unmerged in this recovery planner")
    return {
        "pr_number": _positive_int(record.get("pr_number"), "mother.pr_number"),
        "repository": repository,
        "state": state,
        "feature_branch": _text(record.get("feature_branch"), "mother.feature_branch"),
        "head_sha": _sha(record.get("head_sha"), _SHA40, "mother.head_sha"),
    }


def _validate_child(raw: Any, index: int, mother: Mapping[str, Any]) -> dict[str, Any]:
    record = _object(raw, f"children[{index}]")
    repository = _text(record.get("repository"), f"children[{index}].repository")
    if repository != mother["repository"]:
        raise ReconciliationError("child repository must match the Mother repository")
    state = record.get("state")
    if state not in _ALLOWED_STATES:
        raise ReconciliationError(f"children[{index}].state must be open or closed")
    merged = record.get("merged")
    if not isinstance(merged, bool) or (merged and state != "closed"):
        raise ReconciliationError("merged Child PRs must be closed; merged must be boolean")
    merge_sha = record.get("merge_commit_sha")
    if merged:
        merge_sha = _sha(merge_sha, _SHA40, f"children[{index}].merge_commit_sha")
    elif merge_sha is not None:
        raise ReconciliationError("unmerged Child PR cannot declare a merge commit SHA")
    return {
        "child_id": _text(record.get("child_id"), f"children[{index}].child_id", 40),
        "pr_number": _positive_int(record.get("pr_number"), f"children[{index}].pr_number"),
        "repository": repository,
        "parent_pr_number": _positive_int(
            record.get("parent_pr_number"), f"children[{index}].parent_pr_number"
        ),
        "base_branch": _text(record.get("base_branch"), f"children[{index}].base_branch"),
        "base_sha": _sha(record.get("base_sha"), _SHA40, f"children[{index}].base_sha"),
        "head_sha": _sha(record.get("head_sha"), _SHA40, f"children[{index}].head_sha"),
        "state": state,
        "merged": merged,
        "merge_commit_sha": merge_sha,
    }


def build_recovery_plan(
    *,
    mother: Mapping[str, Any],
    children: Sequence[Mapping[str, Any]],
    mother_ancestor_shas: Sequence[str] = (),
) -> dict[str, Any]:
    """Detect stale parent/head references and propose non-destructive recovery.

    Ancestor SHAs are caller-supplied evidence. A matching merge SHA is labelled
    caller-asserted ancestry, not independently verified Git ancestry.
    """
    parent = _validate_mother(mother)
    child_records = _sequence(children, "children", 256)
    ancestors_raw = _sequence(mother_ancestor_shas, "mother_ancestor_shas", 10000)
    ancestors = {
        _sha(value, _SHA40, f"mother_ancestor_shas[{index}]")
        for index, value in enumerate(ancestors_raw)
    }

    findings: list[dict[str, Any]] = []
    actions: list[dict[str, Any]] = []
    seen_prs: set[int] = set()
    for index, raw in enumerate(child_records):
        child = _validate_child(raw, index, parent)
        if child["pr_number"] in seen_prs:
            raise ReconciliationError("duplicate Child PR number")
        seen_prs.add(child["pr_number"])

        if child["parent_pr_number"] != parent["pr_number"]:
            findings.append({
                "child_id": child["child_id"],
                "pr_number": child["pr_number"],
                "status": "BLOCKED_WRONG_PARENT_REFERENCE",
            })
            actions.append({
                "child_id": child["child_id"],
                "action": "OWNER_REVIEW_PARENT_REFERENCE",
                "mutation": "NONE",
                "reason": "Child PR points to a different Mother PR.",
            })
            continue

        if child["base_branch"] != parent["feature_branch"]:
            findings.append({
                "child_id": child["child_id"],
                "pr_number": child["pr_number"],
                "status": "BLOCKED_WRONG_BASE_BRANCH",
            })
            actions.append({
                "child_id": child["child_id"],
                "action": "OWNER_REVIEW_BASE_BRANCH",
                "mutation": "NONE",
                "reason": "Child PR base branch is not the current Mother feature branch.",
            })
            continue

        if child["merged"]:
            integrated = child["merge_commit_sha"] in ancestors
            findings.append({
                "child_id": child["child_id"],
                "pr_number": child["pr_number"],
                "status": (
                    "MERGE_SHA_PRESENT_IN_CALLER_ASSERTED_MOTHER_ANCESTRY"
                    if integrated
                    else "MERGED_BUT_ANCESTRY_NOT_VERIFIED"
                ),
            })
            actions.append({
                "child_id": child["child_id"],
                "action": "PRESERVE_MERGED_HISTORY",
                "mutation": "NONE",
                "reason": (
                    "Merge SHA appears in caller-supplied Mother ancestry."
                    if integrated
                    else "Do not infer integration without ancestry evidence."
                ),
            })
            continue

        if child["state"] == "closed":
            findings.append({
                "child_id": child["child_id"],
                "pr_number": child["pr_number"],
                "status": "CLOSED_UNMERGED_HISTORY_PRESERVED",
            })
            actions.append({
                "child_id": child["child_id"],
                "action": "PRESERVE_CLOSED_PR_AND_PREPARE_NEW_CORRECTION_ONLY_IF_OWNER_REQUESTS",
                "mutation": "NONE",
                "reason": "Do not silently reopen, close, delete, or rewrite existing history.",
            })
            continue

        if child["base_sha"] != parent["head_sha"]:
            findings.append({
                "child_id": child["child_id"],
                "pr_number": child["pr_number"],
                "status": "STALE_MOTHER_HEAD_REFERENCE",
                "recorded_base_sha": child["base_sha"],
                "current_mother_head_sha": parent["head_sha"],
            })
            actions.append({
                "child_id": child["child_id"],
                "action": "PROPOSE_NEW_CORRECTIVE_CHILD_BRANCH_FROM_CURRENT_MOTHER_HEAD",
                "mutation": "NONE",
                "source_mother_head_sha": parent["head_sha"],
                "reason": "Preserve the stale branch; prepare a new scoped PR from the current Mother head.",
            })
        else:
            findings.append({
                "child_id": child["child_id"],
                "pr_number": child["pr_number"],
                "status": "CURRENT_MOTHER_HEAD_REFERENCE",
            })
            actions.append({
                "child_id": child["child_id"],
                "action": "NO_RECOVERY_REQUIRED",
                "mutation": "NONE",
                "reason": "Child PR base SHA matches the supplied current Mother head.",
            })

    return {
        "reconciler_version": RECONCILER_VERSION,
        "decision": "RECOVERY_PLAN_ONLY",
        "mother": parent,
        "findings": findings,
        "proposed_actions": actions,
        "execution": {
            "mode": "PLAN_ONLY",
            "github_api_access": False,
            "branch_creation": False,
            "branch_update": False,
            "pr_reopen_or_close": False,
            "force_push": False,
            "history_rewrite": False,
            "branch_deletion": False,
            "merge": False,
            "deployment": False,
        },
        "evidence_limits": [
            "All Mother, Child, merge, and ancestry fields are caller-supplied assertions.",
            "A merge SHA in the supplied ancestry list is not independently verified by this module.",
            "A stale base reference produces a proposal only; no branch or PR is changed.",
            "Audit append operations return a new hash-chained list and do not mutate prior records.",
            "This plan is not Owner approval, merge authorization, or production recovery execution.",
        ],
    }
