"""Offline adapter for caller-supplied public GitHub repository metadata snapshots.

This module performs no network access, GitHub API calls, filesystem reads, or writes.
It validates a bounded snapshot against an explicit caller-supplied allowlist.
Its output is evidence packaging, not independent proof of source authenticity.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Mapping, Sequence


SNAPSHOT_VERSION = "1.0.0"
MAX_PAGES = 100
MAX_RECORDS = 256
_ALLOWED_REPOSITORY_FIELDS = {
    "full_name",
    "repository_id",
    "visibility",
    "fork",
    "default_branch",
    "archived",
}
_ALLOWED_PAGE_FIELDS = {"page_number", "repositories", "error"}
_ALLOWED_SNAPSHOT_FIELDS = {"snapshot_version", "source", "observed_at", "pages"}


class InventoryAdapterError(ValueError):
    """Raised when a supplied inventory snapshot fails closed validation."""


def _is_nonempty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _valid_timestamp(value: Any) -> bool:
    if not _is_nonempty_string(value):
        return False
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    return True


def _require_exact_fields(
    value: Mapping[str, Any],
    allowed: set[str],
    required: set[str],
    label: str,
) -> None:
    keys = set(value)
    missing = required - keys
    unexpected = keys - allowed
    if missing:
        raise InventoryAdapterError(f"{label} is missing required fields")
    if unexpected:
        raise InventoryAdapterError(f"{label} contains unsupported fields")


def ingest_public_inventory_snapshot(
    snapshot: Mapping[str, Any],
    *,
    allowed_repositories: Sequence[str],
) -> dict[str, Any]:
    """Convert a supplied public-metadata snapshot into a deterministic evidence pack.

    The caller must supply both the snapshot and the exact allowlist. No source
    is fetched or independently authenticated. Any malformed page, source
    error, duplicate identity, private/fork record, or out-of-allowlist record
    blocks the entire snapshot; partial acceptance is never returned.
    """
    if not isinstance(snapshot, Mapping):
        raise InventoryAdapterError("snapshot must be a mapping")
    _require_exact_fields(
        snapshot,
        _ALLOWED_SNAPSHOT_FIELDS,
        _ALLOWED_SNAPSHOT_FIELDS,
        "snapshot",
    )

    if snapshot["snapshot_version"] != SNAPSHOT_VERSION:
        raise InventoryAdapterError("unsupported snapshot version")
    if snapshot["source"] != "github_public_repository_metadata":
        raise InventoryAdapterError("unsupported snapshot source")
    if not _valid_timestamp(snapshot["observed_at"]):
        raise InventoryAdapterError("observed_at must be an ISO-8601 timestamp")

    if isinstance(allowed_repositories, (str, bytes)) or not isinstance(
        allowed_repositories, Sequence
    ):
        raise InventoryAdapterError("allowlist must be a sequence of repository names")

    allowlist: set[str] = set()
    for name in allowed_repositories:
        if not _is_nonempty_string(name) or name.count("/") != 1:
            raise InventoryAdapterError("allowlist contains an invalid repository name")
        owner, repository = name.split("/", 1)
        if not owner or not repository or name != name.strip():
            raise InventoryAdapterError("allowlist contains an invalid repository name")
        if name in allowlist:
            raise InventoryAdapterError("allowlist contains duplicate repository names")
        allowlist.add(name)

    pages = snapshot["pages"]
    if not isinstance(pages, list) or not pages or len(pages) > MAX_PAGES:
        raise InventoryAdapterError("pages must be a non-empty bounded list")

    accepted: list[dict[str, Any]] = []
    seen_names: set[str] = set()
    seen_ids: set[int] = set()
    record_count = 0

    for expected_page, page in enumerate(pages, start=1):
        if not isinstance(page, Mapping):
            raise InventoryAdapterError("page entry must be an object")
        _require_exact_fields(
            page,
            _ALLOWED_PAGE_FIELDS,
            _ALLOWED_PAGE_FIELDS,
            "page",
        )
        if page["page_number"] != expected_page:
            raise InventoryAdapterError("page sequence is incomplete or out of order")
        if page["error"] is not None:
            raise InventoryAdapterError("source page reports an ingestion error")

        records = page["repositories"]
        if not isinstance(records, list):
            raise InventoryAdapterError("page repositories must be a list")

        for record in records:
            record_count += 1
            if record_count > MAX_RECORDS:
                raise InventoryAdapterError("snapshot exceeds the bounded record limit")
            if not isinstance(record, Mapping):
                raise InventoryAdapterError("repository record must be an object")
            _require_exact_fields(
                record,
                _ALLOWED_REPOSITORY_FIELDS,
                _ALLOWED_REPOSITORY_FIELDS,
                "repository record",
            )

            name = record["full_name"]
            repository_id = record["repository_id"]
            if not _is_nonempty_string(name) or name != name.strip() or name.count("/") != 1:
                raise InventoryAdapterError("repository identity is malformed")
            if isinstance(repository_id, bool) or not isinstance(repository_id, int) or repository_id <= 0:
                raise InventoryAdapterError("repository id must be a positive integer")
            if record["visibility"] != "public":
                raise InventoryAdapterError("non-public repository record is blocked")
            if record["fork"] is not False:
                raise InventoryAdapterError("fork or unverified fork status is blocked")
            if not _is_nonempty_string(record["default_branch"]):
                raise InventoryAdapterError("default branch is missing")
            if "/" in record["default_branch"] or record["default_branch"] in {".", ".."}:
                raise InventoryAdapterError("default branch value is malformed")
            if not isinstance(record["archived"], bool):
                raise InventoryAdapterError("archived must be an explicit boolean")
            if name not in allowlist:
                raise InventoryAdapterError("repository is outside the explicit allowlist")
            if name in seen_names or repository_id in seen_ids:
                raise InventoryAdapterError("duplicate repository identity detected")

            seen_names.add(name)
            seen_ids.add(repository_id)
            accepted.append(
                {
                    "full_name": name,
                    "repository_id": repository_id,
                    "default_branch": record["default_branch"],
                    "archived": record["archived"],
                    "visibility": "public",
                    "fork": False,
                    "evidence_status": "CALLER_SUPPLIED_NOT_INDEPENDENTLY_VERIFIED",
                }
            )

    accepted.sort(key=lambda item: item["full_name"].casefold())
    return {
        "adapter_version": SNAPSHOT_VERSION,
        "decision": "ACCEPTED_FOR_OFFLINE_PLANNING",
        "observed_at": snapshot["observed_at"],
        "source": "github_public_repository_metadata",
        "record_count": len(accepted),
        "repositories": accepted,
        "evidence_limits": [
            "Snapshot content and source authenticity are caller-supplied and not independently verified.",
            "Public visibility and non-fork status are accepted as source assertions, not live rechecked.",
            "No repository source code, issues, pull requests, workflows, secrets, or private metadata are ingested.",
            "No network request, GitHub API call, filesystem operation, or repository write is performed.",
            "This output does not establish technical dependencies, runtime readiness, or deployment status.",
        ],
        "execution": {
            "mode": "PLAN_ONLY",
            "network_execution": False,
            "github_api_calls": False,
            "repository_writes": False,
        },
    }
