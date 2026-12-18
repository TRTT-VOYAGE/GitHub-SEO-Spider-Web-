"""Fail-closed SHA identity checks for Child PR CI.

This module deliberately validates immutable Git object identities only.
It does not call GitHub, create PRs, or mutate repositories.
"""
from __future__ import annotations

import argparse
import re
import sys

_SHA_RE = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$", re.IGNORECASE)


def _require_sha(value: str, label: str) -> str:
    normalized = value.strip().lower()
    if not _SHA_RE.fullmatch(normalized):
        raise ValueError(f"{label} is missing or is not a full Git object SHA")
    return normalized


def verify_exact_sha(expected: str, actual: str) -> None:
    expected_sha = _require_sha(expected, "Expected SHA")
    actual_sha = _require_sha(actual, "Actual SHA")
    if expected_sha != actual_sha:
        raise ValueError(
            f"SHA mismatch: expected {expected_sha}, checked out {actual_sha}"
        )


def verify_merge_parents(
    expected_base: str, expected_head: str, actual_parents: str
) -> None:
    base_sha = _require_sha(expected_base, "Expected base SHA")
    head_sha = _require_sha(expected_head, "Expected PR head SHA")
    parents = actual_parents.split()
    if len(parents) != 2:
        raise ValueError(
            f"Expected a two-parent PR merge commit; found {len(parents)} parents"
        )
    actual_base = _require_sha(parents[0], "Actual first parent")
    actual_head = _require_sha(parents[1], "Actual second parent")
    if (actual_base, actual_head) != (base_sha, head_sha):
        raise ValueError(
            "Merge parent mismatch: expected ordered base/head "
            f"{base_sha} {head_sha}, found {actual_base} {actual_head}"
        )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    exact = subparsers.add_parser("exact", help="compare expected and actual HEAD")
    exact.add_argument("--expected", required=True)
    exact.add_argument("--actual", required=True)

    merge = subparsers.add_parser(
        "merge-parents", help="verify PR merge commit parent order"
    )
    merge.add_argument("--expected-base", required=True)
    merge.add_argument("--expected-head", required=True)
    merge.add_argument("--actual-parents", required=True)

    args = parser.parse_args()
    try:
        if args.command == "exact":
            verify_exact_sha(args.expected, args.actual)
            print("PASS: checked-out HEAD exactly matches the expected SHA")
        else:
            verify_merge_parents(
                args.expected_base, args.expected_head, args.actual_parents
            )
            print("PASS: merge commit parents match expected base then PR head")
    except ValueError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
