import copy
import unittest
from datetime import datetime, timezone

from control_plane.evidence_batch import evaluate_evidence_batch
from control_plane.evidence_batch_integrity import verify_evidence_batch_fingerprint


NOW = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)
DIGEST = "a" * 64


def record():
    return {
        "schema_version": "1.0.0",
        "evidence_id": "EV-T19-001",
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
            "verifier": "offline-test",
            "verified_at": "2026-12-19T10:05:00Z",
            "artifact_sha256": DIGEST,
        },
    }


class EvidenceBatchFingerprintVerifierTests(unittest.TestCase):
    def make_batch(self):
        return evaluate_evidence_batch([record()], now=NOW)

    def test_valid_fingerprint_matches(self):
        batch = self.make_batch()
        result = verify_evidence_batch_fingerprint(batch)
        self.assertEqual(result["state"], "MATCH")
        self.assertTrue(result["integrity_verified"])
        self.assertFalse(result["authenticity_proof"])

    def test_modified_assessment_is_detected(self):
        batch = self.make_batch()
        batch["claims"][0]["disposition"] = "OWNER_APPROVED"
        result = verify_evidence_batch_fingerprint(batch)
        self.assertEqual(result["state"], "MISMATCH")
        self.assertFalse(result["integrity_verified"])

    def test_missing_fingerprint_is_malformed(self):
        batch = self.make_batch()
        del batch["batch_fingerprint"]
        result = verify_evidence_batch_fingerprint(batch)
        self.assertEqual(result["state"], "MALFORMED_FINGERPRINT")

    def test_invalid_digest_format_is_malformed(self):
        batch = self.make_batch()
        batch["batch_fingerprint"]["digest"] = "not-a-digest"
        result = verify_evidence_batch_fingerprint(batch)
        self.assertEqual(result["state"], "MALFORMED_FINGERPRINT")

    def test_changed_fingerprint_contract_metadata_is_malformed(self):
        batch = self.make_batch()
        batch["batch_fingerprint"]["authenticity_proof"] = True
        result = verify_evidence_batch_fingerprint(batch)
        self.assertEqual(result["state"], "MALFORMED_FINGERPRINT")

    def test_input_is_not_mutated(self):
        batch = self.make_batch()
        before = copy.deepcopy(batch)
        verify_evidence_batch_fingerprint(batch)
        self.assertEqual(batch, before)

    def test_non_mapping_input_is_malformed(self):
        result = verify_evidence_batch_fingerprint(["not", "a", "mapping"])
        self.assertEqual(result["state"], "MALFORMED_INPUT")

    def test_non_json_value_is_malformed(self):
        batch = self.make_batch()
        batch["unexpected"] = object()
        result = verify_evidence_batch_fingerprint(batch)
        self.assertEqual(result["state"], "MALFORMED_INPUT")


if __name__ == "__main__":
    unittest.main()
