from copy import deepcopy
import unittest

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


class PublicFleetEvidenceTests(unittest.TestCase):
    def test_builds_schema_valid_discovered_records_in_stable_order(self):
        registry = registry_with(node("zeta", 20), node("Alpha", 10))

        records = build_public_fleet_evidence_records(registry)

        self.assertEqual(
            [item["repository"] for item in records],
            ["TRTT-VOYAGE/Alpha", "TRTT-VOYAGE/zeta"],
        )
        self.assertTrue(all(item["status"] == "DISCOVERED" for item in records))
        self.assertTrue(all(item["verification"]["outcome"] == "NOT_TESTED" for item in records))
        self.assertTrue(
            all(
                validate_evidence_record(item)["decision"] == "ACCEPTED_FOR_REVIEW"
                for item in records
            )
        )

    def test_same_snapshot_produces_identical_records(self):
        registry = registry_with(node("alpha", 10), node("beta", 20))
        self.assertEqual(
            build_public_fleet_evidence_records(registry),
            build_public_fleet_evidence_records(registry),
        )

    def test_private_node_is_rejected(self):
        registry = registry_with(node("alpha", 10, visibility="private"))
        with self.assertRaisesRegex(PublicFleetEvidenceError, "public evidence lane"):
            build_public_fleet_evidence_records(registry)

    def test_fork_node_is_rejected(self):
        registry = registry_with(
            node("alpha", 10, fork_status="FORK", repository_origin_status="FORK_REPOSITORY")
        )
        with self.assertRaisesRegex(PublicFleetEvidenceError, "NOT_FORK"):
            build_public_fleet_evidence_records(registry)

    def test_duplicate_repository_or_repository_id_is_rejected(self):
        duplicate_name = registry_with(node("alpha", 10), node("ALPHA", 11))
        with self.assertRaisesRegex(PublicFleetEvidenceError, "duplicate repository"):
            build_public_fleet_evidence_records(duplicate_name)

        duplicate_id = registry_with(node("alpha", 10), node("beta", 10))
        with self.assertRaisesRegex(PublicFleetEvidenceError, "duplicate repository_id"):
            build_public_fleet_evidence_records(duplicate_id)

    def test_registry_summary_must_match_node_count(self):
        registry = registry_with(node("alpha", 10))
        registry["summary"]["public_repositories_registered"] = 89
        with self.assertRaisesRegex(PublicFleetEvidenceError, "summary count"):
            build_public_fleet_evidence_records(registry)

    def test_invalid_date_and_owner_mismatch_fail_closed(self):
        bad_date = registry_with(node("alpha", 10))
        bad_date["observed_on"] = "18-12-2026"
        with self.assertRaisesRegex(PublicFleetEvidenceError, "ISO date"):
            build_public_fleet_evidence_records(bad_date)

        wrong_owner = registry_with(node("alpha", 10, repository="OTHER/alpha"))
        with self.assertRaisesRegex(PublicFleetEvidenceError, "owner does not match"):
            build_public_fleet_evidence_records(wrong_owner)

    def test_input_registry_is_not_mutated(self):
        registry = registry_with(node("alpha", 10))
        original = deepcopy(registry)
        build_public_fleet_evidence_records(registry)
        self.assertEqual(registry, original)

    def test_empty_nodes_and_non_public_registry_are_rejected(self):
        with self.assertRaisesRegex(PublicFleetEvidenceError, "non-empty list"):
            build_public_fleet_evidence_records(registry_with())

        private_scope = registry_with(node("alpha", 10))
        private_scope["scope"] = "all_repositories"
        with self.assertRaisesRegex(PublicFleetEvidenceError, "public_repositories_only"):
            build_public_fleet_evidence_records(private_scope)


if __name__ == "__main__":
    unittest.main()
