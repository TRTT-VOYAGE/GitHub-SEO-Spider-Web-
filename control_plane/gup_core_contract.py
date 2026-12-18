"""GUP Core Contract: offline, deterministic, fail-closed validation only.

This module accepts caller-supplied public records and evidence assertions.
It does not fetch or independently verify those assertions, access GitHub,
perform I/O, execute plans, dispatch workflows, or mutate repositories.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import re
from typing import Sequence

CONTRACT_VERSION = "1.0.0"
_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")


class Decision(str, Enum):
    PASS = "PASS"
    BLOCK = "BLOCK"


class Visibility(str, Enum):
    PUBLIC = "PUBLIC"
    PRIVATE = "PRIVATE"
    INTERNAL = "INTERNAL"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True, slots=True)
class Evidence:
    """Caller-supplied evidence metadata; this object never fetches its source."""
    source_id: str
    digest_sha256: str
    verified: bool


@dataclass(frozen=True, slots=True)
class PublicRecord:
    """Minimal record contract; intentionally has no arbitrary attributes map."""
    record_id: str
    visibility: Visibility
    allowlisted: bool
    verified: bool
    evidence: tuple[Evidence, ...]


@dataclass(frozen=True, slots=True)
class GateResult:
    decision: Decision
    contract_version: str
    accepted_record_ids: tuple[str, ...]
    reasons: tuple[str, ...]
    evidence_digests: tuple[str, ...]

    @property
    def passed(self) -> bool:
        return self.decision is Decision.PASS

    def to_dict(self) -> dict[str, object]:
        """Return the bounded public result shape; never serialize input objects."""
        return {
            "decision": self.decision.value,
            "contract_version": self.contract_version,
            "accepted_record_ids": list(self.accepted_record_ids),
            "reasons": list(self.reasons),
            "evidence_digests": list(self.evidence_digests),
        }


def _valid_id(value: object) -> bool:
    return isinstance(value, str) and _ID_RE.fullmatch(value) is not None


def _validate_record(record: object, index: int, reasons: list[str]) -> str | None:
    """Validate one record without echoing caller-supplied identifiers on failure."""
    prefix = f"records[{index}]"
    if not isinstance(record, PublicRecord):
        reasons.append(f"{prefix}: expected PublicRecord")
        return None

    rid = record.record_id
    if not _valid_id(rid):
        reasons.append(f"{prefix}: invalid record_id")
        return None

    if record.visibility is not Visibility.PUBLIC:
        reasons.append(f"{prefix}: visibility must be PUBLIC")
    if record.allowlisted is not True:
        reasons.append(f"{prefix}: record must be ALLOWLISTED")
    if record.verified is not True:
        reasons.append(f"{prefix}: record must be VERIFIED")
    if not isinstance(record.evidence, tuple) or not record.evidence:
        reasons.append(f"{prefix}: evidence must be a non-empty tuple")
        return rid

    for e_index, item in enumerate(record.evidence):
        ep = f"{prefix}: evidence[{e_index}]"
        if not isinstance(item, Evidence):
            reasons.append(f"{ep}: expected Evidence")
            continue
        if not _valid_id(item.source_id):
            reasons.append(f"{ep}: invalid source_id")
        if not isinstance(item.digest_sha256, str) or not _SHA256_RE.fullmatch(item.digest_sha256):
            reasons.append(f"{ep}: invalid SHA-256 digest")
        if item.verified is not True:
            reasons.append(f"{ep}: evidence is not VERIFIED")
    return rid


def evaluate_request(
    *,
    task_id: str,
    records: Sequence[PublicRecord],
    requested_actions: Sequence[str] = (),
) -> GateResult:
    """Return deterministic PASS/BLOCK; never execute requested actions.

    A PASS means only that caller-supplied assertions satisfy this local schema.
    It does not independently prove repository visibility, allowlist membership,
    evidence provenance, or digest correspondence. Any failure blocks the
    entire request and suppresses partial IDs and evidence digests.
    """
    reasons: list[str] = []
    accepted: list[str] = []
    digests: set[str] = set()

    if not _valid_id(task_id):
        reasons.append("invalid task_id")
    if isinstance(records, (str, bytes)) or not isinstance(records, Sequence):
        reasons.append("records must be a sequence of PublicRecord")
        records = ()
    elif not records:
        reasons.append("no input records supplied")

    if isinstance(requested_actions, (str, bytes)) or not isinstance(requested_actions, Sequence):
        reasons.append("requested_actions must be a sequence of strings")
        requested_actions = ("<invalid-action-list>",)

    seen: set[str] = set()
    for index, record in enumerate(records):
        before = len(reasons)
        rid = _validate_record(record, index, reasons)
        if rid is None:
            continue
        if rid in seen:
            reasons.append(f"records[{index}]: duplicate record_id")
            continue
        seen.add(rid)
        if len(reasons) == before:
            accepted.append(rid)
            digests.update(item.digest_sha256 for item in record.evidence)

    for index, action in enumerate(requested_actions):
        if not isinstance(action, str) or not action.strip():
            reasons.append(f"requested_actions[{index}]: invalid action")
        else:
            # Do not echo arbitrary action text: it may contain private data.
            reasons.append(f"requested_actions[{index}]: side-effect action is not permitted")

    decision = Decision.PASS if not reasons and accepted else Decision.BLOCK
    if decision is Decision.BLOCK:
        accepted = []
        digests.clear()
    return GateResult(
        decision=decision,
        contract_version=CONTRACT_VERSION,
        accepted_record_ids=tuple(accepted),
        reasons=tuple(reasons),
        evidence_digests=tuple(sorted(digests)),
    )
