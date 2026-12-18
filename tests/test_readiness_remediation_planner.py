import unittest

from tools.readiness_remediation_planner import build_plan, markdown_report


def audit_row(name="TRTT-VOYAGE/example", readme="BLOCK_NOT_PRESENT",
              pages="CONFIGURED", caller="NOT_INSTALLED", archived=False):
    return {
        "repository": name,
        "default_branch": "main",
        "archived": archived,
        "readme_status": readme,
        "pages_configuration_status": pages,
        "caller_workflow_status": caller,
    }


def classified_row(**kwargs):
    row = audit_row(**kwargs)
    row["readiness_class"] = "PARTIAL"
    row["live_status"] = "NOT_TESTED"
    return row


def inputs(rows=None):
    rows = rows or [audit_row()]
    classes = [dict(row, readiness_class="PARTIAL", live_status="NOT_TESTED") for row in rows]
    return (
        {
            "schema_version": 1,
            "owner": "TRTT-VOYAGE",
            "observed_at_utc": "2026-12-18T00:00:00+00:00",
            "scope": "public_repositories_only",
            "mode": "read_only",
            "repositories": rows,
        },
        {
            "schema_version": 1,
            "owner": "TRTT-VOYAGE",
            "scope": "public_repositories_only",
            "mode": "classification_only",
            "classification_policy": "core-readiness-v1",
            "repositories": classes,
        },
    )


class ReadinessRemediationPlannerTests(unittest.TestCase):
    def test_partial_row_gets_readme_and_workflow_review_not_automatic_changes(self):
        audit, classification = inputs()
        result = build_plan(audit, classification)
        row = result["repositories"][0]
        actions = {item["action"] for item in row["actions"]}
        self.assertIn("REVIEW_README_AND_PREPARE_ROLE_SPECIFIC_IDENTITY_CAPTION", actions)
        self.assertIn("REVIEW_CALLER_WORKFLOW_COMPATIBILITY", actions)
        self.assertIn("PRESERVE_EXISTING_PAGES_CONFIGURATION", actions)
        self.assertFalse(row["child_pr_created"])
        self.assertEqual(row["live_status"], "NOT_TESTED")

    def test_only_partial_rows_are_included(self):
        audit, classification = inputs()
        classification["repositories"][0]["readiness_class"] = "READY_FOR_NEXT_STAGE"
        result = build_plan(audit, classification)
        self.assertEqual(result["repositories"], [])
        self.assertEqual(result["summary"]["partial_repositories_reviewed"], 0)

    def test_refuses_non_public_or_non_readonly_audit(self):
        audit, classification = inputs()
        audit["scope"] = "all_repositories"
        with self.assertRaises(ValueError):
            build_plan(audit, classification)
        audit, classification = inputs()
        audit["mode"] = "write"
        with self.assertRaises(ValueError):
            build_plan(audit, classification)

    def test_refuses_mismatched_repository_sets(self):
        audit, classification = inputs()
        classification["repositories"][0]["repository"] = "TRTT-VOYAGE/other"
        with self.assertRaises(ValueError):
            build_plan(audit, classification)

    def test_refuses_source_signal_mismatch(self):
        audit, classification = inputs()
        classification["repositories"][0]["caller_workflow_status"] = "PRESENT"
        with self.assertRaises(ValueError):
            build_plan(audit, classification)

    def test_refuses_duplicate_repository_names(self):
        audit, classification = inputs([audit_row(), audit_row()])
        with self.assertRaises(ValueError):
            build_plan(audit, classification)

    def test_markdown_states_owner_gate_and_no_live_claim(self):
        audit, classification = inputs()
        result = build_plan(audit, classification)
        markdown = markdown_report(result)
        self.assertIn("Owner review/approval", markdown)
        self.assertIn("Live verification:** NOT TESTED", markdown)
        self.assertIn("no repository changes or Child PR creation", markdown)


if __name__ == "__main__":
    unittest.main()
