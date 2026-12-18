import json
import unittest
from pathlib import Path

from tools.validate_public_repository_fleet import validate_registry

REGISTRY_PATH = Path(__file__).resolve().parents[1] / "config" / "public_repository_fleet.json"


class PublicRepositoryFleetTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))

    def test_public_only_registry_is_valid(self):
        self.assertEqual(len(self.data["nodes"]), 89)
        self.assertNotIn("private_inventory", self.data)
        self.assertNotIn("total_repositories_represented", self.data["summary"])
        self.assertNotIn("total_non_fork_repositories_verified", self.data["summary"])
        self.assertNotIn("total_forks_verified", self.data["summary"])
        self.assertEqual(self.data["summary"]["public_non_fork_repositories_verified"], 89)
        self.assertEqual(validate_registry(self.data), [])

    def test_private_inventory_and_opaque_placeholders_are_rejected(self):
        self.data["private_inventory"] = {
            "mode": "opaque_enrollment_only",
            "nodes": [{"opaque_node_id": "PRIVATE-OPAQUE-001"}],
        }
        self.assertTrue(validate_registry(self.data))

    def test_private_specific_aggregate_counts_are_rejected(self):
        self.data["summary"]["private_non_fork_repositories_verified"] = 7
        self.assertTrue(validate_registry(self.data))

    def test_private_search_query_is_rejected(self):
        self.data["source"]["private_query"] = "user:TRTT-VOYAGE is:private fork:false"
        self.assertTrue(validate_registry(self.data))

    def test_public_source_query_explicitly_excludes_forks(self):
        source = self.data["source"]
        self.assertEqual(source["query"], "user:TRTT-VOYAGE is:public fork:false")
        self.assertEqual(source["pages_read"], len(source["result_counts_by_page"]))
        self.assertEqual(sum(source["result_counts_by_page"]), len(self.data["nodes"]))

    def test_source_pagination_mismatch_is_rejected(self):
        self.data["source"]["pages_read"] += 1
        self.assertTrue(validate_registry(self.data))

    def test_source_page_total_mismatch_is_rejected(self):
        self.data["source"]["result_counts_by_page"] = [88]
        self.assertTrue(validate_registry(self.data))

    def test_source_page_count_outside_github_limit_is_rejected(self):
        self.data["source"]["result_counts_by_page"] = [101]
        self.assertTrue(validate_registry(self.data))

    def test_onboarding_summary_matches_node_states(self):
        statuses = [node["onboarding_status"] for node in self.data["nodes"]]
        self.assertEqual(statuses.count("PILOT_SELECTED"), 9)
        self.assertEqual(statuses.count("NOT_STARTED"), 80)
        self.assertEqual(self.data["summary"]["pilot_selected"], 9)
        self.assertEqual(self.data["summary"]["onboarding_not_started"], 80)

    def test_incorrect_onboarding_summary_is_rejected(self):
        self.data["summary"]["onboarding_not_started"] = 343
        self.assertTrue(validate_registry(self.data))

    def test_broad_source_query_is_rejected(self):
        self.data["source"]["query"] = "user:TRTT-VOYAGE is:public"
        self.assertTrue(validate_registry(self.data))

    def test_public_scope_only_is_required(self):
        self.data["governance"]["public_scope_only"] = False
        self.assertTrue(validate_registry(self.data))

    def test_unrecognized_non_public_identity_field_is_rejected(self):
        self.data["nodes"][0]["non_public_repository_name"] = "SYNTHETIC-FORBIDDEN-IDENTITY"
        self.assertTrue(validate_registry(self.data))

    def test_private_visibility_is_rejected_in_named_public_nodes(self):
        self.data["nodes"][0]["visibility"] = "private"
        self.assertTrue(validate_registry(self.data))

    def test_duplicate_public_repository_is_rejected(self):
        self.data["nodes"][1]["repository"] = self.data["nodes"][0]["repository"]
        self.assertTrue(validate_registry(self.data))

    def test_fork_status_must_be_verified(self):
        self.data["nodes"][0]["fork_status"] = "FORK"
        self.assertTrue(validate_registry(self.data))

    def test_fork_and_non_fork_partition_is_exact(self):
        self.assertEqual(sum(n["fork_status"] == "FORK" for n in self.data["nodes"]), 0)
        self.assertEqual(sum(n["fork_status"] == "NOT_FORK" for n in self.data["nodes"]), 89)
        self.assertEqual(self.data["summary"]["public_non_fork_repositories_verified"], 89)

    def test_forks_are_referenced_in_pr34_not_in_spider_web_fleet(self):
        self.assertEqual(self.data["excluded_fork_index"]["pull_request"], 34)
        self.assertEqual(self.data["excluded_fork_index"]["public_forks_moved_to_reference_index"], 263)
        self.assertFalse(self.data["excluded_fork_index"]["github_repositories_deleted"])

    def test_live_cannot_be_promoted_by_registry(self):
        self.data["nodes"][0]["live_status"] = "LIVE"
        self.assertTrue(validate_registry(self.data))

    def test_registry_cannot_write_or_create_child_prs(self):
        self.data["nodes"][0]["target_repository_modified"] = True
        self.assertTrue(validate_registry(self.data))

    def test_all_public_roles_remain_unverified(self):
        self.data["nodes"][0]["role_implementation_status"] = "VERIFIED"
        self.assertTrue(validate_registry(self.data))


if __name__ == "__main__":
    unittest.main()
