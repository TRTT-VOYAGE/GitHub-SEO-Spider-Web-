from copy import deepcopy

import pytest

from control_plane.public_fleet_evidence import (
    PublicFleetEvidenceError,
    build_public_fleet_evidence_records,
)
from control_plane.repository_evidence import validate_evidence_record


def registry_with(*nodes):
    return {
        "registry_id": "TEST-PUBLIC-FLEET",
        "owner": "TRTT-VOYAGE",
        "observed_on": "2026-12-18",
        "scope": "public_repositories_only",
        "mode": "registry_only",
        "governance": {
            "public_scope_only": True,
            "live_claims_from_configuration": False,
        },
        "summary": {"public_repositories_registered": len(nodes)},
        "nodes": list(nodes),
    }


def node(name, repository_id, **overrides):
    value = {
        "repository": f"TRTT-VOYAGE/{name}",
        "repository_id": repository_id,
        "default_branch": "main",
        "visibility": "public",
        "archived": False,
        "fork_status": "NOT_FORK",
        "repository_origin_status": "NON_FORK_REPOSITORY",
    }
    value.update(overrides)
    return value


def test_builds_schema_valid_discovered_records_in_stable_order():
    registry = registry_with(
        node("zeta", 20),
        node("Alpha", 10),
    )

    records = build_public_fleet_evidence_records(registry)

    assert [item["repository"] for item in records] == [
        "TRTT-VOYAGE/Alpha",
        "TRTT-VOYAGE/zeta",
    ]
    assert all(item["status"] == "DISCOVERED" for item in records)
    assert all(item["verification"]["outcome"] == "NOT_TESTED" for item in records)
    assert all(validate_evidence_record(item)["decision"] == "ACCEPTED_FOR_REVIEW" for item in records)


def test_same_snapshot_produces_identical_records():
    registry = registry_with(node("alpha", 10), node("beta", 20))

    assert build_public_fleet_evidence_records(registry) == build_public_fleet_evidence_records(registry)


def test_private_node_is_rejected():
    registry = registry_with(node("alpha", 10, visibility="private"))

    with pytest.raises(PublicFleetEvidenceError, match="public evidence lane"):
        build_public_fleet_evidence_records(registry)


def test_fork_node_is_rejected():
    registry = registry_with(
        node("alpha", 10, fork_status="FORK", repository_origin_status="FORK_REPOSITORY")
    )

    with pytest.raises(PublicFleetEvidenceError, match="NOT_FORK"):
        build_public_fleet_evidence_records(registry)


def test_duplicate_repository_or_repository_id_is_rejected():
    duplicate_name = registry_with(node("alpha", 10), node("ALPHA", 11))
    with pytest.raises(PublicFleetEvidenceError, match="duplicate repository"):
        build_public_fleet_evidence_records(duplicate_name)

    duplicate_id = registry_with(node("alpha", 10), node("beta", 10))
    with pytest.raises(PublicFleetEvidenceError, match="duplicate repository_id"):
        build_public_fleet_evidence_records(duplicate_id)


def test_registry_summary_must_match_node_count():
    registry = registry_with(node("alpha", 10))
    registry["summary"]["public_repositories_registered"] = 89

    with pytest.raises(PublicFleetEvidenceError, match="summary count"):
        build_public_fleet_evidence_records(registry)


def test_invalid_date_and_owner_mismatch_fail_closed():
    bad_date = registry_with(node("alpha", 10))
    bad_date["observed_on"] = "18-12-2026"
    with pytest.raises(PublicFleetEvidenceError, match="ISO date"):
        build_public_fleet_evidence_records(bad_date)

    wrong_owner = registry_with(node("alpha", 10, repository="OTHER/alpha"))
    with pytest.raises(PublicFleetEvidenceError, match="owner does not match"):
        build_public_fleet_evidence_records(wrong_owner)


def test_input_registry_is_not_mutated():
    registry = registry_with(node("alpha", 10))
    original = deepcopy(registry)

    build_public_fleet_evidence_records(registry)

    assert registry == original


def test_empty_nodes_and_non_public_registry_are_rejected():
    with pytest.raises(PublicFleetEvidenceError, match="non-empty list"):
        build_public_fleet_evidence_records(registry_with())

    private_scope = registry_with(node("alpha", 10))
    private_scope["scope"] = "all_repositories"
    with pytest.raises(PublicFleetEvidenceError, match="public_repositories_only"):
        build_public_fleet_evidence_records(private_scope)
