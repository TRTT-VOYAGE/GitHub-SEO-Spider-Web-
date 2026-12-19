import hashlib
import unittest
from datetime import datetime, timezone

from control_plane.spider_web_validator import (
    SpiderWebValidationError,
    validate_spider_web_snapshot,
)

NOW = datetime(2026, 12, 19, 3, 0, tzinfo=timezone.utc)


def registry():
    nodes = []
    for index, name in enumerate(("Alpha", "Beta"), start=1):
        nodes.append({
            "repository": f"TRTT-VOYAGE/{name}",
            "repository_id": 100 + index,
            "default_branch": "main",
            "visibility": "public",
            "archived": False,
            "fork_status": "NOT_FORK",
            "repository_origin_status": "NON_FORK_REPOSITORY",
        })
    return {
        "registry_id": "T23-SYNTHETIC-FLEET",
        "owner": "TRTT-VOYAGE",
        "observed_on": "2026-12-19",
        "scope": "public_repositories_only",
        "mode": "registry_only",
        "governance": {
            "public_scope_only": True,
            "live_claims_from_configuration": False,
        },
        "summary": {"public_repositories_registered": len(nodes)},
        "nodes": nodes,
    }


def dependency(payload=b"synthetic dependency evidence"):
    return {
        "source": "TRTT-VOYAGE/Alpha",
        "target": "TRTT-VOYAGE/Beta",
        "relationship_type": "DOCUMENTED_REFERENCE",
        "evidence_ref": "source:docs/dependency.md",
        "expected_sha256": hashlib.sha256(payload).hexdigest(),
    }


class SpiderWebValidatorTests(unittest.TestCase):
    def test_composes_full_public_snapshot_pipeline(self):
        result = validate_spider_web_snapshot(registry(), now=NOW)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["summary"]["checks_failed"], 0)
        self.assertEqual(result["summary"]["repositories"], 2)
        self.assertEqual(result["components"]["repository_graph"]["summary"]["repositories"], 2)
        self.assertEqual(result["components"]["control_view"]["live_status"], "NOT_TESTED")
        self.assertFalse(result["policy"]["source_authentication"])
        self.assertFalse(result["policy"]["repository_writes"])

    def test_dependency_digest_match_does_not_verify_relationship(self):
        payload = b"synthetic dependency evidence"
        result = validate_spider_web_snapshot(
            registry(),
            dependencies=[dependency(payload)],
            payloads={"source:docs/dependency.md": payload},
            now=NOW,
        )
        self.assertEqual(result["status"], "PASS")
        edge = result["components"]["repository_graph"]["edges"][0]
        self.assertEqual(edge["claim_status"], "ASSERTED")
        self.assertEqual(edge["verification_status"], "NOT_TESTED")
        self.assertFalse(edge["source_authenticated"])
        self.assertFalse(
            result["components"]["dependency_evidence"]["dependencies"][0]["relationship_verified"]
        )

    def test_digest_mismatch_fails_closed(self):
        result = validate_spider_web_snapshot(
            registry(),
            dependencies=[dependency(b"expected bytes")],
            payloads={"source:docs/dependency.md": b"tampered bytes"},
            now=NOW,
        )
        self.assertEqual(result["status"], "FAIL")
        check = next(item for item in result["checks"] if item["name"] == "dependency_payload_integrity")
        self.assertEqual(check["status"], "FAIL")

    def test_rejects_naive_clock_and_private_registry(self):
        with self.assertRaisesRegex(SpiderWebValidationError, "timezone-aware"):
            validate_spider_web_snapshot(registry(), now=datetime(2026, 12, 19, 3, 0))
        private = registry()
        private["nodes"][0]["visibility"] = "private"
        with self.assertRaises(SpiderWebValidationError):
            validate_spider_web_snapshot(private, now=NOW)

    def test_deterministic_for_identical_snapshot_and_clock(self):
        first = validate_spider_web_snapshot(registry(), now=NOW)
        second = validate_spider_web_snapshot(registry(), now=NOW)
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
