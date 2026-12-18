import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


class GupOperatingModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = json.loads((ROOT / "config/gup_104_repository_operating_model.json").read_text())
        cls.schema = json.loads((ROOT / "schemas/gup-104-repository-operating-model.schema.json").read_text())

    def test_inventory_contains_public_scope_only(self):
        inventory = self.model["inventory"]
        self.assertEqual(inventory["public_non_fork_count"], 89)
        self.assertEqual(inventory["public_fork_count"], 263)
        self.assertFalse(inventory["forks_in_operating_portfolio"])
        self.assertFalse(inventory["non_public_data_included"])
        self.assertEqual(inventory["source_queries"], {"public_non_fork": "user:TRTT-VOYAGE is:public fork:false"})
        self.assertNotIn("private_non_fork_count", inventory)
        self.assertNotIn("total_non_fork_count", inventory)
        self.assertNotIn("private_registry_path", inventory)

    def test_operating_model_schema_rejects_non_public_inventory_fields(self):
        Draft202012Validator.check_schema(self.schema)
        self.assertEqual(list(Draft202012Validator(self.schema).iter_errors(self.model)), [])
        invalid = json.loads(json.dumps(self.model))
        invalid["inventory"]["private_non_fork_count"] = 15
        self.assertTrue(list(Draft202012Validator(self.schema).iter_errors(invalid)))

    def test_gup_roles_have_unique_ids_and_complete_contracts(self):
        roles = self.model["gup_roles"]
        self.assertEqual(len(roles), 9)
        self.assertEqual(len({role["id"] for role in roles}), 9)
        for role in roles:
            with self.subTest(role=role["id"]):
                self.assertTrue(role["responsibility"])
                self.assertTrue(role["inputs"])
                self.assertTrue(role["outputs"])
                self.assertTrue(role["forbidden"])

    def test_one_million_namespace_matches_canonical_code_contract(self):
        namespace = self.model["trigger_namespace"]
        self.assertEqual(namespace["formula"], [20, 10, 10, 500])
        self.assertEqual(20 * 10 * 10 * 500, namespace["canonical_target"])
        self.assertEqual(namespace["canonical_target"], 1_000_000)
        self.assertEqual(namespace["code_capacity"], 1_000_000)
        self.assertEqual(namespace["conflict"]["historical_spider_web_capacity"], 1_000_000_000)
        self.assertEqual(namespace["reconciliation_status"], "ALIGNED_WITH_THE_RULES")
        self.assertFalse(namespace["execution_enabled"])

    def test_no_automation_or_cross_repository_writes_are_enabled(self):
        architecture = self.model["architecture"]
        execution = self.model["execution_policy"]
        self.assertFalse(architecture["automation_enabled"])
        self.assertFalse(architecture["dispatch_enabled"])
        self.assertFalse(architecture["cross_repository_writes_enabled"])
        self.assertFalse(execution["automation_enabled"])
        self.assertFalse(execution["workflow_dispatch_added"])
        self.assertTrue(execution["workflows_changed"])
        self.assertIn("test workflows only", execution["workflow_change_scope"])
        self.assertFalse(execution["secrets_changed"])
        self.assertFalse(execution["permissions_changed"])
        self.assertFalse(execution["target_repositories_modified"])
        self.assertFalse(execution["child_prs_created"])
        self.assertTrue(execution["owner_approval_required_before_future_rollout"])
        self.assertTrue(execution["owner_merges"])

    def test_gup_json_schemas_are_parseable_and_plan_only(self):
        run_schema = json.loads((ROOT / "schemas/gup-run-plan.schema.json").read_text())
        self.assertEqual(self.schema["properties"]["status"]["const"], "GUP_PLAN_ONLY_CONTROLLER_IMPLEMENTED")
        self.assertEqual(run_schema["properties"]["mode"]["const"], "PLAN_ONLY")
        self.assertFalse(run_schema["properties"]["execution_policy"]["properties"]["github_api_access"]["const"])

    def test_memory_boundaries_are_explicit(self):
        memory = self.model["memory_policy"]
        self.assertFalse(memory["public_memory_sensitive_data_allowed"])
        self.assertFalse(memory["raw_private_conversations_allowed"])
        self.assertFalse(memory["chatgpt_memory_is_github_ledger"])
        self.assertFalse(memory["git_sqlite_cloud_memory_are_fully_synchronized"])


if __name__ == "__main__":
    unittest.main()
