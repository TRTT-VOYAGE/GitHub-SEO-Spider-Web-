import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, ValidationError

from control_plane.gup import build_gup_plan
from control_plane.gup_benchmark import run_benchmark


ROOT = Path(__file__).resolve().parents[1]


def pub(name):
    return {"repository": name, "visibility": "PUBLIC", "eligibility": "ALLOWLISTED", "evidence_status": "VERIFIED"}


def priv(i):
    return {"placeholder": f"PRIVATE-OPAQUE-{i:03d}", "visibility": "PRIVATE", "eligibility": "BLOCKED_PRIVATE_LANE", "evidence_status": "OPAQUE_ONLY"}


TASK = {
    "task_id": "GUP-READINESS-001",
    "objective": "Prepare portfolio readiness plan",
    "scope": "Public audit; private opaque",
    "acceptance_criteria": ["Verified public identity", "No private disclosure"],
    "mode": "PLAN_ONLY",
}


class GupControllerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.run_plan_schema = json.loads((ROOT / "schemas/gup-run-plan.schema.json").read_text())
        Draft202012Validator.check_schema(cls.run_plan_schema)
        cls.run_plan_validator = Draft202012Validator(cls.run_plan_schema)

    def test_public_private_lanes(self):
        plan = build_gup_plan(TASK, [pub("TRTT-VOYAGE/a"), priv(1)])
        self.assertEqual(plan["summary"]["portfolio_targets"], 2)
        self.assertEqual(plan["summary"]["public_tasks_planned"], 1)
        self.assertEqual(plan["summary"]["private_tasks_blocked"], 1)
        self.assertNotIn("repository", plan["private_tasks"][0])

    def test_private_identity_leak_rejected(self):
        row = priv(1)
        row["repository"] = "secret/private"
        with self.assertRaisesRegex(ValueError, "must not contain"):
            build_gup_plan(TASK, [row])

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
        for evidence_ref in ("source:", "https://github.com/TRTT-VOYAGE/a/"):
            with self.subTest(evidence_ref=evidence_ref):
                edge = {
                    "repository": "TRTT-VOYAGE/b",
                    "depends_on": "TRTT-VOYAGE/a",
                    "relationship_type": "source_verified_dependency",
                    "evidence_ref": evidence_ref,
                }
                with self.assertRaisesRegex(ValueError, "non-empty, normalized source path"):
                    build_gup_plan(
                        TASK,
                        [pub("TRTT-VOYAGE/a"), pub("TRTT-VOYAGE/b")],
                        [edge],
                    )

    def test_dependency_cycle_rejected(self):
        edges = [
            {
                "repository": "TRTT-VOYAGE/a",
                "depends_on": "TRTT-VOYAGE/b",
                "relationship_type": "source_verified_dependency",
                "evidence_ref": "source:module-a",
            },
            {
                "repository": "TRTT-VOYAGE/b",
                "depends_on": "TRTT-VOYAGE/a",
                "relationship_type": "source_verified_dependency",
                "evidence_ref": "source:module-b",
            },
        ]
        with self.assertRaisesRegex(ValueError, "cycle"):
            build_gup_plan(TASK, [pub("TRTT-VOYAGE/a"), pub("TRTT-VOYAGE/b")], edges)

    def test_stable_plan_and_no_write_path(self):
        rows = [pub(f"TRTT-VOYAGE/repo-{i:03d}") for i in range(89)]
        a = build_gup_plan(TASK, rows)
        b = build_gup_plan(TASK, list(reversed(rows)))
        self.assertEqual(a["run_id"], b["run_id"])
        self.assertEqual(a["public_tasks"], b["public_tasks"])
        self.assertEqual(a["mode"], "PLAN_ONLY")
        self.assertFalse(a["execution_policy"]["github_api_access"])
        self.assertFalse(a["execution_policy"]["cross_repository_writes"])
        self.assertFalse(a["execution_policy"]["auto_merge"])

    def test_write_mode_and_write_authorization_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "PLAN_ONLY"):
            build_gup_plan({**TASK, "mode": "WRITE"}, [])
        with self.assertRaisesRegex(ValueError, "cannot accept write authorization"):
            build_gup_plan({**TASK, "write_authorized": True}, [])

    def test_full_104_snapshot(self):
        rows = [pub(f"TRTT-VOYAGE/repo-{i:03d}") for i in range(89)] + [priv(i) for i in range(1, 16)]
        plan = build_gup_plan(TASK, rows)
        self.assertEqual(plan["summary"]["portfolio_targets"], 104)
        self.assertEqual(plan["summary"]["public_verified_targets"], 89)
        self.assertEqual(plan["summary"]["private_opaque_targets"], 15)
        self.assertEqual(plan["summary"]["private_tasks_blocked"], 15)

    def test_synthetic_benchmark_is_deterministic_and_explicit_about_limits(self):
        result = run_benchmark(iterations=5, warmup=1)
        self.assertEqual(result["portfolio"]["total"], 104)
        self.assertEqual(result["portfolio"]["public_synthetic"], 89)
        self.assertEqual(result["portfolio"]["private_opaque_synthetic"], 15)
        self.assertEqual(result["mode"], "PLAN_ONLY")
        self.assertFalse(result["github_api_access"])
        self.assertFalse(result["cross_repository_writes"])
        self.assertFalse(result["gpu_hardware_measured"])
        self.assertGreater(result["throughput_plans_per_second"], 0)
        self.assertLessEqual(result["latency_ms"]["median"], result["latency_ms"]["max"])

    def test_generated_plan_validates_against_json_schema(self):
        plan = build_gup_plan(TASK, [pub("TRTT-VOYAGE/a"), priv(1)])
        self.run_plan_validator.validate(plan)
        self.assertEqual(plan["summary"]["private_tasks_blocked"], 1)

    def test_schema_rejects_plan_with_privileged_execution_flag(self):
        plan = build_gup_plan(TASK, [pub("TRTT-VOYAGE/a")])
        plan["execution_policy"]["github_api_access"] = True
        with self.assertRaises(ValidationError):
            self.run_plan_validator.validate(plan)


if __name__ == "__main__":
    unittest.main()
