import unittest
from scripts.auto_merge_batch import has_active_workflow_run
from control_plane.auto_merge_gate import (
    REQUIRED_WORKFLOWS, STATUS_CONTEXTS, evaluate_candidate, latest_status,
    validate_manifest, validate_refreshed_head,
)

SHA = "a" * 40
BASE = "b" * 40
MERGE = "c" * 40
ENTRY = {"number": 165, "branch": "feat/t25-example", "head_sha": SHA}


def statuses(contexts, state="success"):
    return [{"context": context, "state": state, "created_at": "2026-12-19T04:20:00Z"} for context in contexts]


def sample_pr():
    return {
        "number": 165, "state": "open", "draft": False, "mergeable": True,
        "base": {"ref": "main", "sha": "stale-base-is-not-trusted"},
        "head": {"ref": ENTRY["branch"], "sha": SHA},
    }


def evaluate(pr=None, head_statuses=None, merge_statuses=None, parents=None):
    return evaluate_candidate(
        pr or sample_pr(), ENTRY, BASE, MERGE,
        parents if parents is not None else [BASE, SHA],
        head_statuses if head_statuses is not None else statuses([STATUS_CONTEXTS["head"]]),
        merge_statuses if merge_statuses is not None else statuses([
            STATUS_CONTEXTS["master"], STATUS_CONTEXTS["child"]
        ]),
    )


class AutoMergeGateTests(unittest.TestCase):
    def test_only_queued_or_running_dispatches_count_as_active(self):
        self.assertTrue(has_active_workflow_run([{"status": "queued"}]))
        self.assertTrue(has_active_workflow_run([{"status": "in_progress"}]))
        self.assertFalse(has_active_workflow_run([{"status": "completed", "conclusion": "action_required"}]))
        self.assertFalse(has_active_workflow_run([]))

    def test_exact_head_current_merge_ref_and_all_statuses_pass(self):
        result = evaluate()
        self.assertTrue(result["eligible"], result["reasons"])

    def test_missing_status_blocks(self):
        self.assertFalse(evaluate(head_statuses=[])["eligible"])

    def test_failed_status_blocks(self):
        rows = statuses([STATUS_CONTEXTS["master"], STATUS_CONTEXTS["child"]])
        rows[0]["state"] = "failure"
        self.assertFalse(evaluate(merge_statuses=rows)["eligible"])

    def test_stale_merge_parent_blocks(self):
        self.assertFalse(evaluate(parents=["d" * 40, SHA])["eligible"])

    def test_wrong_head_sha_blocks(self):
        pr = sample_pr()
        pr["head"]["sha"] = "d" * 40
        self.assertFalse(evaluate(pr=pr)["eligible"])

    def test_non_mergeable_pr_blocks(self):
        pr = sample_pr()
        pr["mergeable"] = False
        self.assertFalse(evaluate(pr=pr)["eligible"])

    def test_draft_pr_blocks(self):
        pr = sample_pr()
        pr["draft"] = True
        self.assertFalse(evaluate(pr=pr)["eligible"])

    def test_latest_status_wins(self):
        rows = statuses([STATUS_CONTEXTS["head"]], "success")
        rows.append({"context": STATUS_CONTEXTS["head"], "state": "failure", "created_at": "2026-12-19T04:21:00Z"})
        self.assertEqual(latest_status(rows, STATUS_CONTEXTS["head"]), "failure")

    def test_refreshed_head_must_descend_from_pinned_head_and_current_main(self):
        self.assertTrue(validate_refreshed_head(
            SHA, "c" * 40, BASE,
            {"status": "ahead", "behind_by": 0},
            {"status": "ahead", "behind_by": 0},
        ))
        self.assertFalse(validate_refreshed_head(
            SHA, "c" * 40, BASE,
            {"status": "diverged", "behind_by": 2},
            {"status": "ahead", "behind_by": 0},
        ))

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
