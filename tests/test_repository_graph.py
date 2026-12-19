import unittest
from datetime import datetime, timezone

from control_plane.repository_graph import RepositoryGraphError, build_repository_graph

NOW = datetime(2026, 12, 19, 2, 0, tzinfo=timezone.utc)


def evidence(repository, evidence_id, claim_type="REPOSITORY_IDENTITY", status="DISCOVERED"):
    return {
        "schema_version": "1.0.0", "evidence_id": evidence_id,
        "repository": repository, "visibility": "PUBLIC",
        "claim_type": claim_type, "status": status,
        "source": {
            "kind": "GITHUB_CONTENT_READBACK", "locator": "README.md",
            "observed_at": "2026-12-19T01:00:00Z", "sha256": None,
        },
        "verification": {
            "method": "NONE", "outcome": "NOT_TESTED",
            "verifier": None, "verified_at": None, "artifact_sha256": None,
        },
    }


class RepositoryGraphTests(unittest.TestCase):
    def test_builds_nodes_and_asserted_edges_deterministically(self):
        records = [
            evidence("TRTT-VOYAGE/Beta", "E-2"),
            evidence("TRTT-VOYAGE/Alpha", "E-1"),
            evidence("TRTT-VOYAGE/Alpha", "E-3", claim_type="DEFAULT_BRANCH"),
        ]
        edge = {
            "source": "TRTT-VOYAGE/Alpha", "target": "TRTT-VOYAGE/Beta",
            "relationship_type": "DOCUMENTED_REFERENCE", "evidence_ref": "source:docs/architecture.md",
        }
        first = build_repository_graph(records, [edge], now=NOW)
        second = build_repository_graph(list(reversed(records)), [edge], now=NOW)
        self.assertEqual(first, second)
        self.assertEqual(first["summary"]["repositories"], 2)
        self.assertEqual(first["summary"]["evidence_claims"], 3)
        self.assertEqual(first["edges"][0]["claim_status"], "ASSERTED")
        self.assertEqual(first["edges"][0]["verification_status"], "NOT_TESTED")
        self.assertFalse(first["edges"][0]["source_authenticated"])
        self.assertFalse(first["policy"]["status_promotion"])

    def test_multiple_claims_are_grouped_without_selecting_a_winner(self):
        result = build_repository_graph(
            [evidence("TRTT-VOYAGE/Alpha", "E-1"), evidence("TRTT-VOYAGE/Alpha", "E-2", "DEFAULT_BRANCH")],
            now=NOW,
        )
        self.assertEqual(len(result["nodes"]), 1)
        self.assertEqual(len(result["nodes"][0]["claims"]), 2)
        self.assertEqual(result["nodes"][0]["claimed_statuses"], ["DISCOVERED"])

    def test_rejects_duplicate_evidence_ids(self):
        with self.assertRaisesRegex(RepositoryGraphError, "duplicate evidence_id"):
            build_repository_graph(
                [evidence("TRTT-VOYAGE/Alpha", "E-1"), evidence("TRTT-VOYAGE/Beta", "E-1")],
                now=NOW,
            )

    def test_rejects_unknown_dependency_endpoint_and_self_edge(self):
        with self.assertRaisesRegex(RepositoryGraphError, "endpoints must exist"):
            build_repository_graph(
                [evidence("TRTT-VOYAGE/Alpha", "E-1")],
                [{
                    "source": "TRTT-VOYAGE/Alpha", "target": "TRTT-VOYAGE/Missing",
                    "relationship_type": "DOCUMENTED_REFERENCE", "evidence_ref": "source:docs/ref.md",
                }], now=NOW,
            )
        with self.assertRaisesRegex(RepositoryGraphError, "self-referential"):
            build_repository_graph(
                [evidence("TRTT-VOYAGE/Alpha", "E-1")],
                [{
                    "source": "TRTT-VOYAGE/Alpha", "target": "TRTT-VOYAGE/Alpha",
                    "relationship_type": "DOCUMENTED_REFERENCE", "evidence_ref": "source:docs/ref.md",
                }], now=NOW,
            )

    def test_rejects_duplicate_edge_and_malformed_evidence_pointer(self):
        edge = {
            "source": "TRTT-VOYAGE/Alpha", "target": "TRTT-VOYAGE/Beta",
            "relationship_type": "SOURCE_DEPENDENCY_ASSERTION", "evidence_ref": "source:docs/ref.md",
        }
        records = [evidence("TRTT-VOYAGE/Alpha", "E-1"), evidence("TRTT-VOYAGE/Beta", "E-2")]
        with self.assertRaisesRegex(RepositoryGraphError, "duplicate graph edge"):
            build_repository_graph(records, [edge, edge], now=NOW)
        with self.assertRaisesRegex(RepositoryGraphError, "normalized"):
            build_repository_graph(records, [dict(edge, evidence_ref="source:../private.md")], now=NOW)

    def test_rejects_non_public_evidence_and_unknown_relationships(self):
        private = evidence("TRTT-VOYAGE/Alpha", "E-1")
        private["visibility"] = "PRIVATE"
        with self.assertRaisesRegex(RepositoryGraphError, "invalid"):
            build_repository_graph([private], now=NOW)
        edge = {
            "source": "TRTT-VOYAGE/Alpha", "target": "TRTT-VOYAGE/Beta",
            "relationship_type": "RUNTIME_DEPENDENCY", "evidence_ref": "source:docs/ref.md",
        }
        with self.assertRaisesRegex(RepositoryGraphError, "unsupported relationship"):
            build_repository_graph(
                [evidence("TRTT-VOYAGE/Alpha", "E-1"), evidence("TRTT-VOYAGE/Beta", "E-2")],
                [edge], now=NOW,
            )


if __name__ == "__main__":
    unittest.main()
