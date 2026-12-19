import hashlib
import unittest
from datetime import datetime, timezone

from control_plane.evidence_record_integrity import verify_evidence_record_payloads


NOW = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)


def digest(payload):
    raw = payload.encode("utf-8") if isinstance(payload, str) else payload
    return hashlib.sha256(raw).hexdigest()


def evidence_record(source_payload=None, artifact_payload=b"verification artifact"):
    return {
        "schema_version": "1.0.0",
        "evidence_id": "EV-T17-001",
        "repository": "TRTT-VOYAGE/example",
        "visibility": "PUBLIC",
        "claim_type": "REPOSITORY_IDENTITY",
        "status": "INDEPENDENTLY_VERIFIED",
        "source": {
            "kind": "GITHUB_API_METADATA",
            "locator": "https://api.github.com/repos/TRTT-VOYAGE/example",
            "observed_at": "2026-12-19T10:00:00Z",
            "sha256": digest(source_payload) if source_payload is not None else None,
        },
        "verification": {
            "method": "GITHUB_API_READBACK",
            "outcome": "PASS",
            "verifier": "offline-test",
            "verified_at": "2026-12-19T10:05:00Z",
            "artifact_sha256": digest(artifact_payload),
        },
    }


class EvidenceRecordIntegrityTests(unittest.TestCase):
    def test_both_declared_digests_match(self):
        source = b"repository metadata snapshot"
        artifact = b"verification artifact"
        result = verify_evidence_record_payloads(
            evidence_record(source, artifact),
            source_payload=source,
            artifact_payload=artifact,
            now=NOW,
        )
        self.assertEqual(result["integrity_status"], "INTEGRITY_CHECKED")
        self.assertEqual([item["state"] for item in result["checks"]], ["MATCH", "MATCH"])
        self.assertFalse(result["status_promotion"])
        self.assertFalse(result["source_authenticated"])

    def test_source_digest_mismatch_fails(self):
        source = b"expected source"
        result = verify_evidence_record_payloads(
            evidence_record(source),
            source_payload=b"tampered source",
            artifact_payload=b"verification artifact",
            now=NOW,
        )
        self.assertEqual(result["integrity_status"], "INTEGRITY_FAIL")
        self.assertEqual(result["checks"][0]["state"], "MISMATCH")

    def test_missing_declared_artifact_payload_is_incomplete(self):
        result = verify_evidence_record_payloads(
            evidence_record(),
            artifact_payload=None,
            now=NOW,
        )
        self.assertEqual(result["integrity_status"], "INCOMPLETE")
        self.assertEqual(result["checks"][1]["state"], "PAYLOAD_NOT_SUPPLIED")

    def test_undeclared_source_digest_does_not_require_payload(self):
        result = verify_evidence_record_payloads(
            evidence_record(source_payload=None),
            artifact_payload=b"verification artifact",
            now=NOW,
        )
        self.assertEqual(result["integrity_status"], "INTEGRITY_CHECKED")
        self.assertEqual(result["checks"][0]["state"], "NOT_DECLARED")

    def test_record_validation_fails_closed_before_digest_check(self):
        invalid = evidence_record()
        invalid["visibility"] = "PRIVATE"
        with self.assertRaisesRegex(ValueError, "public evidence lane"):
            verify_evidence_record_payloads(
                invalid,
                artifact_payload=b"verification artifact",
                now=NOW,
            )

    def test_artifact_digest_mismatch_fails(self):
        result = verify_evidence_record_payloads(
            evidence_record(),
            artifact_payload=b"changed artifact",
            now=NOW,
        )
        self.assertEqual(result["integrity_status"], "INTEGRITY_FAIL")
        self.assertEqual(result["checks"][1]["state"], "MISMATCH")


if __name__ == "__main__":
    unittest.main()
