import unittest

from tools.core_readiness_classifier import classify_report, classify_repository


def row(readme="CONNECTED_BLOCK_PRESENT", pages="CONFIGURED", caller="PRESENT", archived=False):
    return {
        "repository": "TRTT-VOYAGE/example",
        "readme_status": readme,
        "pages_configuration_status": pages,
        "caller_workflow_status": caller,
        "archived": archived,
        "fork": False,
    }


def report(rows):
    return {
        "schema_version": 1,
        "owner": "TRTT-VOYAGE",
        "observed_at_utc": "2026-12-18T00:00:00+00:00",
        "scope": "public_repositories_only",
        "mode": "read_only",
        "repositories": rows,
    }


class CoreReadinessClassifierTests(unittest.TestCase):
    def test_all_signals_ready_but_live_not_tested(self):
        result = classify_repository(row())
        self.assertEqual(result["readiness_class"], "READY_FOR_NEXT_STAGE")
        self.assertEqual(result["live_status"], "NOT_TESTED")

    def test_partial_when_some_signals_exist(self):
        result = classify_repository(row(pages="NOT_ENABLED"))
        self.assertEqual(result["readiness_class"], "PARTIAL")

    def test_not_ready_when_no_signals_exist(self):
        result = classify_repository(row("MISSING", "NOT_ENABLED", "NOT_INSTALLED"))
        self.assertEqual(result["readiness_class"], "NOT_READY")

    def test_archived_is_blocked(self):
        result = classify_repository(row(archived=True))
        self.assertEqual(result["readiness_class"], "BLOCKED")

    def test_unknown_signal_is_not_verified(self):
        result = classify_repository(row(readme="FUTURE_UNKNOWN"))
        self.assertEqual(result["readiness_class"], "NOT_VERIFIED")

    def test_report_refuses_non_public_or_non_readonly_scope(self):
        source = report([row()])
        source["scope"] = "all_repositories"
        with self.assertRaises(ValueError):
            classify_report(source)

    def test_summary_counts_are_complete(self):
        result = classify_report(report([
            row(),
            row(pages="NOT_ENABLED"),
            row("MISSING", "NOT_ENABLED", "NOT_INSTALLED"),
            row(archived=True),
            row(readme="UNKNOWN"),
        ]))
        self.assertEqual(result["summary"]["public_repositories_classified"], 5)
        self.assertEqual(result["summary"]["READY_FOR_NEXT_STAGE"], 1)
        self.assertEqual(result["summary"]["PARTIAL"], 1)
        self.assertEqual(result["summary"]["NOT_READY"], 1)
        self.assertEqual(result["summary"]["BLOCKED"], 1)
        self.assertEqual(result["summary"]["NOT_VERIFIED"], 1)
        self.assertEqual(result["live_verification"], "NOT_TESTED")


if __name__ == "__main__":
    unittest.main()
