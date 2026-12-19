import unittest
from control_plane.auto_merge_gate import (
    REQUIRED_WORKFLOWS, STATUS_CONTEXTS, evaluate_candidate, validate_manifest,
)

SHA = "a" * 40
BASE = "b" * 40
MERGE = "c" * 40
ENTRY = {"number": 165, "branch": "feat/t25-example", "head_sha": SHA}


def passing_runs():
    return [
        {"name": name, "head_sha": SHA, "event": "pull_request",
         "status": "completed", "conclusion": "success",
         "created_at": "2026-12-19T04:00:00Z", "run_number": 10, "run_attempt": 1}
        for name in REQUIRED_WORKFLOWS
    ]


def statuses(contexts, state="success"):
    return [{"context": context, "state": state, "created_at": "2026-12-19T04:01:00Z"} for context in contexts]


def sample_pr():
    return {
        "number": 165, "state": "open", "draft": False, "mergeable": True,
        "base": {"ref": "main", "sha": "stale-base-is-not-trusted"},
        "head": {"ref": ENTRY["branch"], "sha": SHA},
    }


def candidate(runs=None, head_statuses=None, merge_statuses=None, parents=None, pr=None):
    return evaluate_candidate(
        pr or sample_pr(), runs if runs is not None else passing_runs(), ENTRY, BASE,
        MERGE, parents if parents is not None else [BASE, SHA],
        head_statuses if head_statuses is not None else statuses([STATUS_CONTEXTS["head"]]),
        merge_statuses if merge_statuses is not None else statuses([
            STATUS_CONTEXTS["merge_master"], STATUS_CONTEXTS["merge_child"]
        ]),
    )


class AutoMergeGateTests(unittest.TestCase):
    def test_exact_head_current_merge_ref_and_all_proofs_pass(self):
        result = candidate()
        self.assertTrue(result["eligible"], result["reasons"])

    def test_missing_workflow_blocks(self):
        self.assertFalse(candidate(runs=passing_runs()[:-1])["eligible"])

    def test_failed_workflow_blocks(self):
        runs = passing_runs()
        runs[0]["conclusion"] = "failure"
        self.assertFalse(candidate(runs=runs)["eligible"])

    def test_stale_merge_parent_blocks(self):
        self.assertFalse(candidate(parents=["d" * 40, SHA])["eligible"])

    def test_missing_head_status_blocks(self):
        self.assertFalse(candidate(head_statuses=[])["eligible"])

    def test_failed_merge_status_blocks(self):
        rows = statuses([STATUS_CONTEXTS["merge_master"], STATUS_CONTEXTS["merge_child"]])
        rows[0]["state"] = "failure"
        self.assertFalse(candidate(merge_statuses=rows)["eligible"])

    def test_wrong_head_sha_blocks(self):
        pr = sample_pr()
        pr["head"]["sha"] = "d" * 40
        self.assertFalse(candidate(pr=pr)["eligible"])

    def test_non_mergeable_pr_blocks(self):
        pr = sample_pr()
        pr["mergeable"] = False
        self.assertFalse(candidate(pr=pr)["eligible"])

    def test_draft_pr_blocks(self):
        pr = sample_pr()
        pr["draft"] = True
        self.assertFalse(candidate(pr=pr)["eligible"])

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
