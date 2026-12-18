import json
import unittest
from pathlib import Path

from tools.validate_public_repository_fleet import validate_registry

REGISTRY_PATH = Path(__file__).resolve().parents[1] / "config" / "public_repository_fleet.json"

class PublicRepositoryFleetTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))

    def test_complete_public_fleet_registry_is_valid(self):
        self.assertEqual(len(self.data["nodes"]), 352)
        self.assertEqual(validate_registry(self.data), [])

    def test_private_visibility_is_rejected(self):
        self.data["nodes"][0]["visibility"] = "private"
        self.assertTrue(validate_registry(self.data))

    def test_duplicate_repository_is_rejected(self):
        self.data["nodes"][1]["repository"] = self.data["nodes"][0]["repository"]
        self.assertTrue(validate_registry(self.data))

    def test_private_scope_cannot_be_enabled(self):
        self.data["governance"]["private_repositories_in_scope"] = True
        self.assertTrue(validate_registry(self.data))

    def test_live_cannot_be_promoted_by_registry(self):
        self.data["nodes"][0]["live_status"] = "LIVE"
        self.assertTrue(validate_registry(self.data))

    def test_registry_cannot_write_or_create_child_prs(self):
        self.data["nodes"][0]["target_repository_modified"] = True
        self.assertTrue(validate_registry(self.data))
        self.data["nodes"][0]["target_repository_modified"] = False
        self.data["nodes"][0]["child_pr_created"] = True
        self.assertTrue(validate_registry(self.data))

    def test_all_nodes_keep_role_implementation_unverified(self):
        self.data["nodes"][0]["role_implementation_status"] = "VERIFIED"
        self.assertTrue(validate_registry(self.data))

if __name__ == "__main__":
    unittest.main()
