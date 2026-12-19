import unittest
import hashlib

from control_plane.evidence_integrity import EvidenceDigestError, verify_sha256_payload


class EvidenceDigestTests(unittest.TestCase):
    def test_matching_utf8_string_digest_passes(self):
        payload = "TRTT VOYAGE evidence"
        digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        result = verify_sha256_payload(payload, digest)
        self.assertEqual(result["result"], "MATCH")
        self.assertTrue(result["integrity_verified"])
        self.assertFalse(result["source_authenticated"])
        self.assertEqual(result["mode"], "OFFLINE")

    def test_matching_bytes_digest_passes(self):
        payload = b"\x00\x01evidence\xff"
        digest = hashlib.sha256(payload).hexdigest()
        result = verify_sha256_payload(payload, digest)
        self.assertEqual(result["result"], "MATCH")
        self.assertEqual(result["payload_bytes"], len(payload))

    def test_mismatch_is_explicit_fail_not_exception(self):
        result = verify_sha256_payload("actual", hashlib.sha256(b"expected").hexdigest())
        self.assertEqual(result["result"], "MISMATCH")
        self.assertFalse(result["integrity_verified"])

    def test_string_is_hashed_as_exact_utf8_without_normalization(self):
        composed = "é"
        decomposed = "e\u0301"
        composed_digest = hashlib.sha256(composed.encode("utf-8")).hexdigest()
        result = verify_sha256_payload(decomposed, composed_digest)
        self.assertEqual(result["result"], "MISMATCH")

    def test_invalid_expected_digest_is_rejected(self):
        with self.assertRaisesRegex(EvidenceDigestError, "lowercase SHA-256"):
            verify_sha256_payload("payload", "NOT-A-DIGEST")

    def test_non_string_and_non_bytes_payload_is_rejected(self):
        with self.assertRaisesRegex(EvidenceDigestError, "bytes or a UTF-8 string"):
            verify_sha256_payload({"payload": "value"}, "a" * 64)

    def test_uppercase_digest_is_rejected(self):
        with self.assertRaisesRegex(EvidenceDigestError, "lowercase SHA-256"):
            verify_sha256_payload("payload", "A" * 64)


if __name__ == "__main__":
    unittest.main()
