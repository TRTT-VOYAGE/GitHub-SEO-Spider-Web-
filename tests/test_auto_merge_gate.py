import unittest
from control_plane.auto_merge_gate import REQUIRED_WORKFLOWS, evaluate_candidate, validate_manifest

SHA = "a" * 40
BASE = "b" * 40
ENTRY = {"number": 165, "branch": "feat/t25-example", "head_sha": SHA}


def passing_runs(base_sha=BASE):
    return [
        {
            "name": name, "head_sha": SHA, "event": "pull_request",
            "status": "completed", "conclusion": "success",
            "created_at": "2026-12-19T04:00:00Z", "run_number": 10, "run_attempt": 1,
            "pull_requests": [{"head": {"sha": SHA}, "base": {"ref": "main", "sha": base_sha}}],
        }
        for name in REQUIRED_WORKFLOWS
    ]


def sample_pr():
    return {
        "number": 165, "state": "open", "draft": False, "mergeable": True,
        "base": {"ref": "main", "sha": BASE},
        "head": {"ref": ENTRY["branch"], "sha": SHA},
    }


class AutoMergeGateTests(unittest.TestCase):
    def test_exact_head_and_current_base_all_checks_pass(self):
        result = evaluate_candidate(sample_pr(), passing_runs(), ENTRY, BASE)
        self.assertTrue(result["eligible"], result["reasons"])

    def test_missing_workflow_blocks(self):
        result = evaluate_candidate(sample_pr(), passing_runs()[:-1], ENTRY, BASE)
        self.assertFalse(result["eligible"])

    def test_failed_workflow_blocks(self):
        runs = passing_runs()
        runs[0]["conclusion"] = "failure"
        result = evaluate_candidate(sample_pr(), runs, ENTRY, BASE)
        self.assertFalse(result["eligible"])

    def test_stale_merge_candidate_blocks(self):
        result = evaluate_candidate(sample_pr(), passing_runs("c" * 40), ENTRY, BASE)
        self.assertFalse(result["eligible"])
        self.assertIn("STALE_BASE", result["checks"].values())

    def test_wrong_head_sha_blocks(self):
        pr = sample_pr()
        pr["head"]["sha"] = "c" * 40
        result = evaluate_candidate(pr, passing_runs(), ENTRY, BASE)
        self.assertFalse(result["eligible"])

    def test_non_mergeable_pr_blocks(self):
        pr = sample_pr()
        pr["mergeable"] = False
        result = evaluate_candidate(pr, passing_runs(), ENTRY, BASE)
        self.assertFalse(result["eligible"])

    def test_draft_pr_blocks(self):
        pr = sample_pr()
        pr["draft"] = True
        result = evaluate_candidate(pr, passing_runs(), ENTRY, BASE)
        self.assertFalse(result["eligible"])

    def test_manifest_requires_exact_eighty_unique_entries(self):
        manifest = {
            "schema_version": "1.0.0", "batch_id": "T26-2026-12-19",
            "owner_batch_authorized": True, "authorized_by": "ABU TAHER",
            "repository": "TRTT-VOYAGE/TRTT-VOYAGE-DISCOVERY-HUB",
            "target_base": "main", "merge_method": "squash",
            "required_workflows": list(REQUIRED_WORKFLOWS),
            "private_repository_data_included": False,
            "prs": [{"number": i + 1, "branch": "branch-" + str(i), "head_sha": SHA} for i in range(80)],
        }
        self.assertTrue(validate_manifest(manifest))
        manifest["prs"][1]["number"] = manifest["prs"][0]["number"]
        with self.assertRaises(ValueError):
            validate_manifest(manifest)


if __name__ == "__main__":
    unittest.main()
