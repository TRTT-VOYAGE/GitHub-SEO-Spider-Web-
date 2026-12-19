import hashlib
import unittest

from control_plane.dependency_evidence import DependencyEvidenceError, verify_dependency_evidence_batch


PAYLOAD = "This public architecture document references TRTT-VOYAGE/Beta."
REF = "source:docs/architecture.md"


def dependency(payload=PAYLOAD, **overrides):
    value = {
        "source": "TRTT-VOYAGE/Alpha",
        "target": "TRTT-VOYAGE/Beta",
        "relationship_type": "DOCUMENTED_REFERENCE",
        "evidence_ref": REF,
        "expected_sha256": hashlib.sha256(payload.encode("utf-8")).hexdigest(),
    }
    value.update(overrides)
    return value


class DependencyEvidenceTests(unittest.TestCase):
    def test_matching_payload_reports_integrity_only(self):
        result = verify_dependency_evidence_batch([dependency()], {REF: PAYLOAD})
        item = result["dependencies"][0]
        self.assertEqual(result["status"], "DIGESTS_MATCH_RELATIONSHIPS_UNVERIFIED")
        self.assertEqual(item["evidence_integrity"]["state"], "DIGEST_MATCH")
        self.assertTrue(item["evidence_integrity"]["integrity_verified"])
        self.assertFalse(item["relationship_verified"])
        self.assertFalse(item["source_authenticated"])
        self.assertEqual(result["summary"]["relationships_verified"], 0)

    def test_mismatch_and_missing_payload_are_not_accepted(self):
        mismatch = verify_dependency_evidence_batch([dependency()], {REF: "different payload"})
        self.assertEqual(mismatch["status"], "INTEGRITY_MISMATCH")
        self.assertEqual(mismatch["dependencies"][0]["evidence_integrity"]["state"], "DIGEST_MISMATCH")
        missing = verify_dependency_evidence_batch([dependency()], {})
        self.assertEqual(missing["status"], "EVIDENCE_INCOMPLETE")
        self.assertEqual(missing["dependencies"][0]["evidence_integrity"]["state"], "PAYLOAD_NOT_SUPPLIED")

    def test_bytes_are_hashed_exactly(self):
        payload = b"line one\r\nline two\n"
        item = dependency(payload=payload.decode("utf-8"))
        item["expected_sha256"] = hashlib.sha256(payload).hexdigest()
        result = verify_dependency_evidence_batch([item], {REF: payload})
        self.assertEqual(result["dependencies"][0]["evidence_integrity"]["state"], "DIGEST_MATCH")

    def test_rejects_duplicate_edges_self_edges_and_bad_paths(self):
        item = dependency()
        with self.assertRaisesRegex(DependencyEvidenceError, "duplicate dependency"):
            verify_dependency_evidence_batch([item, item], {REF: PAYLOAD})
        with self.assertRaisesRegex(DependencyEvidenceError, "different repositories"):
            verify_dependency_evidence_batch([dict(item, target=item["source"])], {REF: PAYLOAD})
        with self.assertRaisesRegex(DependencyEvidenceError, "normalized"):
            verify_dependency_evidence_batch([dict(item, evidence_ref="source:../secret.md")], {})

    def test_rejects_invalid_relationship_digest_and_payload_type(self):
        item = dependency()
        with self.assertRaisesRegex(DependencyEvidenceError, "unsupported relationship"):
            verify_dependency_evidence_batch([dict(item, relationship_type="UNKNOWN")], {REF: PAYLOAD})
        with self.assertRaisesRegex(DependencyEvidenceError, "lowercase SHA-256"):
            verify_dependency_evidence_batch([dict(item, expected_sha256="bad")], {REF: PAYLOAD})
        with self.assertRaisesRegex(DependencyEvidenceError, "payload is invalid"):
            verify_dependency_evidence_batch([item], {REF: 7})


if __name__ == "__main__":
    unittest.main()
