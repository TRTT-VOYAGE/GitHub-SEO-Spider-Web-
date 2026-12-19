import copy
import unittest
from datetime import datetime, timezone

from control_plane.evidence_batch import evaluate_evidence_batch
from control_plane.integration_audit import IntegrationAuditError, audit_public_evidence_pipeline
from control_plane.public_fleet_evidence import build_public_fleet_evidence_records

NOW = datetime(2026, 12, 19, 2, 0, tzinfo=timezone.utc)


def registry():
    return {
        "registry_id": "TEST-FLEET", "owner": "TRTT-VOYAGE", "observed_on": "2026-12-19",
        "scope": "public_repositories_only", "mode": "registry_only",
        "governance": {"public_scope_only": True, "live_claims_from_configuration": False},
        "summary": {"public_repositories_registered": 1},
        "nodes": [{
            "repository": "TRTT-VOYAGE/Alpha", "repository_id": 101, "default_branch": "main",
            "visibility": "public", "archived": False, "fork_status": "NOT_FORK",
            "repository_origin_status": "NON_FORK_REPOSITORY",
        }],
    }


def pipeline():
    records = build_public_fleet_evidence_records(registry())
    batch = evaluate_evidence_batch(records, now=NOW, max_age_days=30)
    return records, batch


class IntegrationAuditTests(unittest.TestCase):
    def test_complete_t14_to_t20_pipeline_passes(self):
        records, batch = pipeline()
        result = audit_public_evidence_pipeline(registry(), records, batch, now=NOW)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["summary"]["checks_passed"], 5)
        self.assertEqual(result["summary"]["checks_failed"], 0)
        self.assertFalse(result["policy"]["source_authentication"])

    def test_tampered_batch_fails_fingerprint_and_recomputation(self):
        records, batch = pipeline()
        altered = copy.deepcopy(batch)
        altered["records"][0]["decision"] = "PROMOTED"
        result = audit_public_evidence_pipeline(registry(), records, altered, now=NOW)
        self.assertEqual(result["status"], "FAIL")
        by_name = {item["name"]: item["status"] for item in result["checks"]}
        self.assertEqual(by_name["batch_fingerprint"], "FAIL")
        self.assertEqual(by_name["evidence_batch_recomputation"], "FAIL")

    def test_registry_record_mismatch_is_detected(self):
        records, batch = pipeline()
        altered_records = copy.deepcopy(records)
        altered_records[0]["source"]["locator"] = "config/other.json"
        altered_batch = evaluate_evidence_batch(altered_records, now=NOW, max_age_days=30)
        result = audit_public_evidence_pipeline(registry(), altered_records, altered_batch, now=NOW)
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["checks"][0]["status"], "FAIL")

    def test_rejects_naive_evaluation_timestamp(self):
        records, batch = pipeline()
        with self.assertRaisesRegex(IntegrationAuditError, "timezone-aware"):
            audit_public_evidence_pipeline(
                registry(), records, batch, now=datetime(2026, 12, 19, 2, 0)
            )

    def test_inputs_are_not_mutated(self):
        records, batch = pipeline()
        original_registry, original_records, original_batch = (
            copy.deepcopy(registry()), copy.deepcopy(records), copy.deepcopy(batch)
        )
        audit_public_evidence_pipeline(registry(), records, batch, now=NOW)
        self.assertEqual(registry(), original_registry)
        self.assertEqual(records, original_records)
        self.assertEqual(batch, original_batch)


if __name__ == "__main__":
    unittest.main()
