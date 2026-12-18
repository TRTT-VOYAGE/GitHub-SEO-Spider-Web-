import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, ValidationError

from control_plane.gup import build_gup_plan, MAX_PORTFOLIO_TARGETS
from control_plane.gup_benchmark import run_benchmark


ROOT = Path(__file__).resolve().parents[1]


def pub(name):
    return {"repository": name, "visibility": "PUBLIC", "eligibility": "ALLOWLISTED", "evidence_status": "VERIFIED"}


TASK = {
    "task_id": "GUP-READINESS-001",
    "objective": "Prepare public portfolio readiness plan",
    "scope": "Public-only audit",
    "acceptance_criteria": ["Verified public identity", "No non-public data in public output"],
    "mode": "PLAN_ONLY",
}


class GupControllerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.run_plan_schema = json.loads((ROOT / "schemas/gup-run-plan.schema.json").read_text())
        Draft202012Validator.check_schema(cls.run_plan_schema)
        cls.run_plan_validator = Draft202012Validator(cls.run_plan_schema)

    def test_non_public_records_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "accepts PUBLIC records only"):
            build_gup_plan(TASK, [{"visibility": "PRIVATE"}])

    def test_unverified_public_target_rejected(self):
        row = pub("TRTT-VOYAGE/a")
        row["evidence_status"] = "NOT_VERIFIED"
        with self.assertRaisesRegex(ValueError, "VERIFIED"):
            build_gup_plan(TASK, [row])

    def test_dependency_order_and_evidence(self):
        plan = build_gup_plan(
            TASK,
            [pub("TRTT-VOYAGE/b"), pub("TRTT-VOYAGE/a")],
            [{
                "repository": "TRTT-VOYAGE/b",
                "depends_on": "TRTT-VOYAGE/a",
                "relationship_type": "source_verified_dependency",
                "evidence_ref": "source:pyproject.toml",
            }],
        )
        self.assertLess(
            plan["dependency_order"].index("TRTT-VOYAGE/a"),
            plan["dependency_order"].index("TRTT-VOYAGE/b"),
        )

    def test_dependency_evidence_pointer_must_include_a_source_path(self):
        for evidence_ref in ("source:", "https://github.com/TRTT-VOYAGE/b/"):
            with self.subTest(evidence_ref=evidence_ref):
                edge = {
                    "repository": "TRTT-VOYAGE/b",
                    "depends_on": "TRTT-VOYAGE/a",
                    "relationship_type": "source_verified_dependency",
                    "evidence_ref": evidence_ref,
                }
                with self.assertRaisesRegex(ValueError, "non-empty, normalized source path"):
                    build_gup_plan(TASK,[pub("TRTT-VOYAGE/a"),pub("TRTT-VOYAGE/b")],[edge])

    def test_dependency_cycle_rejected(self):
        edges = [
            {"repository":"TRTT-VOYAGE/a","depends_on":"TRTT-VOYAGE/b","relationship_type":"source_verified_dependency","evidence_ref":"source:module-a"},
            {"repository":"TRTT-VOYAGE/b","depends_on":"TRTT-VOYAGE/a","relationship_type":"source_verified_dependency","evidence_ref":"source:module-b"},
        ]
        with self.assertRaisesRegex(ValueError,"cycle"):
            build_gup_plan(TASK,[pub("TRTT-VOYAGE/a"),pub("TRTT-VOYAGE/b")],edges)

    def test_stable_plan_and_no_write_path(self):
        rows=[pub(f"TRTT-VOYAGE/repo-{i:03d}") for i in range(89)]
        a=build_gup_plan(TASK,rows)
        b=build_gup_plan(TASK,list(reversed(rows)))
        self.assertEqual(a["run_id"],b["run_id"])
        self.assertEqual(a["public_tasks"],b["public_tasks"])
        self.assertEqual(a["mode"],"PLAN_ONLY")
        self.assertFalse(a["execution_policy"]["github_api_access"])
        self.assertFalse(a["execution_policy"]["cross_repository_writes"])
        self.assertFalse(a["execution_policy"]["auto_merge"])
        self.assertNotIn("private_tasks",a)
        self.assertNotIn("private_opaque_targets",a["summary"])

    def test_write_mode_and_write_authorization_are_rejected(self):
        with self.assertRaisesRegex(ValueError,"PLAN_ONLY"):
            build_gup_plan({**TASK,"mode":"WRITE"},[])
        with self.assertRaisesRegex(ValueError,"cannot accept write authorization"):
            build_gup_plan({**TASK,"write_authorized":True},[])

    def test_public_only_inventory_is_planned(self):
        rows=[pub(f"TRTT-VOYAGE/repo-{i:03d}") for i in range(89)]
        plan=build_gup_plan(TASK,rows)
        self.assertEqual(plan["summary"]["portfolio_targets"],89)
        self.assertEqual(plan["summary"]["public_verified_targets"],89)
        self.assertEqual(plan["summary"]["public_tasks_planned"],89)
        self.assertNotIn("private_tasks",plan)
        self.assertNotIn("private_tasks_blocked",plan["summary"])

    def test_synthetic_benchmark_is_deterministic_and_public_only(self):
        result=run_benchmark(iterations=5,warmup=1)
        self.assertEqual(result["portfolio"]["public_synthetic_targets"],64)
        self.assertEqual(set(result["portfolio"]),{"public_synthetic_targets"})
        self.assertEqual(result["mode"],"PLAN_ONLY")
        self.assertFalse(result["github_api_access"])
        self.assertFalse(result["cross_repository_writes"])
        self.assertFalse(result["gpu_hardware_measured"])
        self.assertGreater(result["throughput_plans_per_second"],0)
        self.assertLessEqual(result["latency_ms"]["median"],result["latency_ms"]["max"])

    def test_generated_plan_validates_against_json_schema(self):
        plan=build_gup_plan(TASK,[pub("TRTT-VOYAGE/a")])
        self.run_plan_validator.validate(plan)
        self.assertEqual(plan["summary"]["public_tasks_planned"],1)
        self.assertNotIn("private_tasks",plan)

    def test_schema_rejects_plan_with_privileged_execution_flag(self):
        plan=build_gup_plan(TASK,[pub("TRTT-VOYAGE/a")])
        plan["execution_policy"]["github_api_access"]=True
        with self.assertRaises(ValidationError):
            self.run_plan_validator.validate(plan)

    def test_planner_limit_is_a_generic_safety_bound(self):
        self.assertEqual(MAX_PORTFOLIO_TARGETS,256)


if __name__ == "__main__":
    unittest.main()
