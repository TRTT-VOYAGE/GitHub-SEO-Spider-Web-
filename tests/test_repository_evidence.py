import unittest
from datetime import datetime, timezone

from jsonschema import Draft202012Validator

from control_plane.repository_evidence import EvidenceRecordError, validate_evidence_record
from control_plane.evidence_batch import evaluate_evidence_batch


NOW = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)
DIGEST = "a" * 64


def record(**overrides):
    value = {
        "schema_version": "1.0.0",
        "evidence_id": "EV-001",
        "repository": "TRTT-VOYAGE/example",
        "visibility": "PUBLIC",
        "claim_type": "REPOSITORY_IDENTITY",
        "status": "INDEPENDENTLY_VERIFIED",
        "source": {
            "kind": "GITHUB_API_METADATA",
            "locator": "https://api.github.com/repos/TRTT-VOYAGE/example",
            "observed_at": "2026-12-19T10:00:00Z",
            "sha256": None,
        },
        "verification": {
            "method": "GITHUB_API_READBACK",
            "outcome": "PASS",
            "verifier": "github-metadata-auditor",
            "verified_at": "2026-12-19T10:05:00Z",
            "artifact_sha256": DIGEST,
        },
    }
    value.update(overrides)
    return value


class RepositoryEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import json
        from pathlib import Path
        schema_path = Path(__file__).resolve().parents[1] / "schemas" / "repository-evidence-record.schema.json"
        cls.schema = json.loads(schema_path.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(cls.schema)

    def test_schema_accepts_well_formed_record(self):
        self.validator.validate(record())

    def test_private_visibility_is_rejected_by_public_lane(self):
        value = record()
        value["visibility"] = "PRIVATE"
        with self.assertRaisesRegex(EvidenceRecordError, "public evidence lane"):
            validate_evidence_record(value, now=NOW)

    def test_batch_is_deterministic_and_does_not_promote(self):
        first = record()
        second = record()
        second["evidence_id"] = "EV-002"
        result = evaluate_evidence_batch([second, first], now=NOW)
        self.assertEqual(result["status"], "READY_FOR_OWNER_REVIEW")
        self.assertEqual(result["records_valid"], 2)
        self.assertEqual(result["claims"][0]["disposition"], "MULTIPLE_RECORDS_REVIEW_REQUIRED")
        self.assertEqual(result["claims"][0]["evidence_ids"], ["EV-001", "EV-002"])
        self.assertFalse(result["claims"][0]["status_promotion"])

    def test_batch_rejects_duplicate_evidence_ids(self):
        with self.assertRaisesRegex(EvidenceRecordError, "duplicate evidence_id"):
            evaluate_evidence_batch([record(), record()], now=NOW)

    def test_batch_blocks_invalid_records_without_hiding_valid_records(self):
        valid = record()
        invalid = record()
        invalid["evidence_id"] = "EV-002"
        invalid["visibility"] = "PRIVATE"
        result = evaluate_evidence_batch([valid, invalid], now=NOW)
        self.assertEqual(result["status"], "BLOCKED_INVALID_RECORDS")
        self.assertEqual(result["records_valid"], 1)
        self.assertEqual(result["records_invalid"], 1)

    def test_batch_marks_stale_claims_for_review(self):
        stale = record()
        stale["source"]["observed_at"] = "2026-11-01T10:00:00Z"
        stale["verification"]["verified_at"] = "2026-11-01T10:05:00Z"
        result = evaluate_evidence_batch([stale], now=NOW)
        self.assertEqual(result["claims"][0]["disposition"], "STALE_EVIDENCE_PRESENT")

    def test_batch_fingerprint_is_reproducible_for_same_inputs(self):
        first = evaluate_evidence_batch([record()], now=NOW)
        second = evaluate_evidence_batch([record()], now=NOW)
        self.assertEqual(first["batch_fingerprint"], second["batch_fingerprint"])
        self.assertEqual(len(first["batch_fingerprint"]["digest"]), 64)
        self.assertFalse(first["batch_fingerprint"]["authenticity_proof"])

    def test_batch_fingerprint_changes_when_assessed_evidence_changes(self):
        original = evaluate_evidence_batch([record()], now=NOW)
        changed_record = record()
        changed_record["source"]["observed_at"] = "2026-12-19T09:00:00Z"
        changed = evaluate_evidence_batch([changed_record], now=NOW)
        self.assertNotEqual(
            original["batch_fingerprint"]["digest"],
            changed["batch_fingerprint"]["digest"],
        )

    def test_batch_fingerprint_does_not_change_claim_decision(self):
        result = evaluate_evidence_batch([record()], now=NOW)
        self.assertEqual(result["status"], "READY_FOR_OWNER_REVIEW")
        self.assertEqual(result["records"][0]["decision"], "ACCEPTED_FOR_REVIEW")
        self.assertFalse(result["policy"]["status_promotion"])

    def test_fresh_record_is_accepted_for_review_without_promotion(self):
        result = validate_evidence_record(record(), now=NOW)
        self.assertEqual(result["decision"], "ACCEPTED_FOR_REVIEW")
        self.assertEqual(result["freshness"], "FRESH")
        self.assertFalse(result["status_promotion"])
        self.assertEqual(result["verification_attestation"], "SHAPE_VALID_NOT_AUTHENTICATED")

    def test_stale_record_is_blocked(self):
        stale = record()
        stale["source"]["observed_at"] = "2026-11-01T10:00:00Z"
        stale["verification"]["verified_at"] = "2026-11-01T10:05:00Z"
        result = validate_evidence_record(stale, now=NOW)
        self.assertEqual(result["decision"], "BLOCKED_STALE")

    def test_live_evidence_has_one_day_freshness_window(self):
        live = record(claim_type="RUNTIME", status="LIVE_VERIFIED")
        live["source"]["kind"] = "LIVE_ENDPOINT"
        live["source"]["locator"] = "https://example.invalid/health"
        live["source"]["observed_at"] = "2026-12-17T10:00:00Z"
        live["verification"].update({
            "method": "LIVE_ENDPOINT_PROBE",
            "verified_at": "2026-12-17T10:05:00Z",
        })
        result = validate_evidence_record(live, now=NOW)
        self.assertEqual(result["decision"], "BLOCKED_STALE")
        self.assertEqual(result["max_age_days"], 1)

    def test_owner_attestation_cannot_claim_independent_verification(self):
        value = record()
        value["verification"]["method"] = "OWNER_ATTESTATION"
        with self.assertRaisesRegex(EvidenceRecordError, "Owner attestation"):
            validate_evidence_record(value, now=NOW)

    def test_eligible_requires_repository_metadata_readback(self):
        value = record(status="ELIGIBLE", claim_type="DEPENDENCY")
        with self.assertRaisesRegex(EvidenceRecordError, "ELIGIBLE requires"):
            validate_evidence_record(value, now=NOW)

    def test_onboarded_requires_onboarding_content_readback(self):
        value = record(status="ONBOARDED", claim_type="ONBOARDING")
        with self.assertRaisesRegex(EvidenceRecordError, "ONBOARDED requires"):
            validate_evidence_record(value, now=NOW)

    def test_live_verified_requires_runtime_probe(self):
        value = record(status="LIVE_VERIFIED", claim_type="RUNTIME")
        with self.assertRaisesRegex(EvidenceRecordError, "LIVE_VERIFIED requires"):
            validate_evidence_record(value, now=NOW)

    def test_discovered_must_not_carry_pass(self):
        value = record(status="DISCOVERED")
        with self.assertRaisesRegex(EvidenceRecordError, "DISCOVERED status"):
            validate_evidence_record(value, now=NOW)

    def test_naive_timestamp_is_rejected(self):
        value = record()
        value["source"]["observed_at"] = "2026-12-19T10:00:00"
        with self.assertRaisesRegex(EvidenceRecordError, "explicit timezone"):
            validate_evidence_record(value, now=NOW)

    def test_future_timestamp_is_rejected(self):
        value = record()
        value["source"]["observed_at"] = "2026-12-20T10:00:00Z"
        with self.assertRaisesRegex(EvidenceRecordError, "cannot be in the future"):
            validate_evidence_record(value, now=NOW)

    def test_bad_digest_is_rejected(self):
        value = record()
        value["verification"]["artifact_sha256"] = "not-a-digest"
        with self.assertRaisesRegex(EvidenceRecordError, "SHA-256"):
            validate_evidence_record(value, now=NOW)

    def test_unknown_fields_fail_closed(self):
        value = record()
        value["private_metadata"] = "must-not-be-accepted"
        with self.assertRaisesRegex(EvidenceRecordError, "unsupported"):
            validate_evidence_record(value, now=NOW)

    def test_unverified_assertion_cannot_carry_verified_digest(self):
        value = record(status="ASSERTED")
        value["verification"] = {
            "method": "NONE", "outcome": "NOT_TESTED", "verifier": None,
            "verified_at": None, "artifact_sha256": None,
        }
        value["source"]["kind"] = "OWNER_ASSERTION"
        value["source"]["sha256"] = None
        result = validate_evidence_record(value, now=NOW)
        self.assertEqual(result["claimed_status"], "ASSERTED")

    def test_future_verification_before_source_is_rejected(self):
        value = record()
        value["verification"]["verified_at"] = "2026-12-18T10:00:00Z"
        with self.assertRaisesRegex(EvidenceRecordError, "cannot precede"):
            validate_evidence_record(value, now=NOW)

    def test_max_age_must_be_positive_integer(self):
        with self.assertRaisesRegex(EvidenceRecordError, "positive integer"):
            validate_evidence_record(record(), now=NOW, max_age_days=0)


if __name__ == "__main__":
    unittest.main()
