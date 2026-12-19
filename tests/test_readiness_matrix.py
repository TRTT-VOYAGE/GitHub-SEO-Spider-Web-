import unittest
from datetime import datetime, timezone

from control_plane.readiness_matrix import ReadinessMatrixError, build_readiness_matrix

NOW = datetime(2026, 12, 19, 2, 0, tzinfo=timezone.utc)


def evidence(repository, evidence_id, *, status="DISCOVERED", observed_at="2026-12-19T01:00:00Z"):
    return {
        "schema_version": "1.0.0", "evidence_id": evidence_id,
        "repository": repository, "visibility": "PUBLIC",
        "claim_type": "REPOSITORY_IDENTITY", "status": status,
        "source": {
            "kind": "GITHUB_CONTENT_READBACK", "locator": "README.md",
            "observed_at": observed_at, "sha256": None,
        },
        "verification": {
            "method": "NONE", "outcome": "NOT_TESTED",
            "verifier": None, "verified_at": None, "artifact_sha256": None,
        },
    }


class ReadinessMatrixTests(unittest.TestCase):
    def test_groups_claims_without_promoting_or_ranking(self):
        records = [
            evidence("TRTT-VOYAGE/Beta", "E-2"),
            evidence("TRTT-VOYAGE/Alpha", "E-1"),
            evidence("TRTT-VOYAGE/Alpha", "E-3"),
        ]
        first = build_readiness_matrix(records, now=NOW)
        second = build_readiness_matrix(list(reversed(records)), now=NOW)
        self.assertEqual(first, second)
        self.assertEqual(first["summary"]["repositories"], 2)
        alpha = first["repositories"][0]
        self.assertEqual(alpha["repository"], "TRTT-VOYAGE/Alpha")
        self.assertEqual(alpha["evidence_records"], 2)
        self.assertEqual(alpha["claimed_statuses"], ["DISCOVERED"])
        self.assertFalse(alpha["operational_readiness_assessed"])
        self.assertFalse(first["policy"]["status_promotion"])

    def test_stale_evidence_is_explicitly_flagged(self):
        result = build_readiness_matrix(
            [evidence("TRTT-VOYAGE/Alpha", "E-1", observed_at="2026-11-01T01:00:00Z")],
            now=NOW,
        )
        self.assertEqual(result["repositories"][0]["review_state"], "STALE_EVIDENCE_PRESENT")
        self.assertEqual(result["summary"]["stale_evidence_records"], 1)

    def test_rejects_duplicate_ids_and_private_records(self):
        with self.assertRaisesRegex(ReadinessMatrixError, "duplicate evidence_id"):
            build_readiness_matrix(
                [evidence("TRTT-VOYAGE/Alpha", "E-1"), evidence("TRTT-VOYAGE/Beta", "E-1")],
                now=NOW,
            )
        private = evidence("TRTT-VOYAGE/Alpha", "E-2")
        private["visibility"] = "PRIVATE"
        with self.assertRaisesRegex(ReadinessMatrixError, "invalid"):
            build_readiness_matrix([private], now=NOW)

    def test_empty_and_oversized_batches_fail_closed(self):
        with self.assertRaisesRegex(ReadinessMatrixError, "non-empty list"):
            build_readiness_matrix([], now=NOW)
        with self.assertRaisesRegex(ReadinessMatrixError, "cannot exceed"):
            build_readiness_matrix([evidence("TRTT-VOYAGE/A", f"E-{i}") for i in range(1001)], now=NOW)


if __name__ == "__main__":
    unittest.main()
