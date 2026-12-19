import unittest

from control_plane.control_view import ControlViewError, build_control_view, render_control_view_html


def registry(*nodes):
    return {
        "owner": "TRTT-VOYAGE", "scope": "public_repositories_only", "mode": "registry_only",
        "governance": {"public_scope_only": True, "live_claims_from_configuration": False},
        "summary": {"public_repositories_registered": len(nodes)}, "nodes": list(nodes),
    }


def node(name, **overrides):
    value = {
        "repository": f"TRTT-VOYAGE/{name}", "default_branch": "main",
        "visibility": "public", "fork_status": "NOT_FORK", "archived": False,
    }
    value.update(overrides)
    return value


class ControlViewTests(unittest.TestCase):
    def test_builds_public_snapshot_with_graph_and_readiness(self):
        source = registry(node("Alpha"), node("Beta"))
        graph = {
            "public_lane_only": True,
            "nodes": [
                {"repository": "TRTT-VOYAGE/Alpha", "visibility": "PUBLIC"},
                {"repository": "TRTT-VOYAGE/Beta", "visibility": "PUBLIC"},
            ],
            "edges": [{"source": "TRTT-VOYAGE/Alpha", "target": "TRTT-VOYAGE/Beta"}],
        }
        readiness = {
            "public_lane_only": True,
            "repositories": [{
                "repository": "TRTT-VOYAGE/Alpha",
                "claimed_statuses": ["DISCOVERED"],
                "review_state": "REVIEW_REQUIRED_NOT_AUTHENTICATED",
            }],
        }
        view = build_control_view(source, graph=graph, readiness=readiness)
        self.assertEqual(view["summary"]["repositories_in_registry"], 2)
        self.assertEqual(view["summary"]["graph_relationship_assertions"], 1)
        self.assertEqual(view["rows"][0]["graph_degree"], 1)
        self.assertEqual(view["rows"][1]["evidence_review_state"], "NOT_PROVIDED")
        self.assertEqual(view["live_status"], "NOT_TESTED")

    def test_static_html_escapes_values_and_has_no_script_or_external_assets(self):
        view = build_control_view(registry(node("Alpha", default_branch="<script>alert(1)</script>")))
        page = render_control_view_html(view)
        self.assertIn("&lt;script&gt;", page)
        self.assertNotIn("<script>", page)
        self.assertNotIn("https://", page)
        self.assertIn("Static public metadata snapshot only", page)

    def test_rejects_private_or_duplicate_registry_nodes(self):
        with self.assertRaisesRegex(ControlViewError, "public non-fork lane"):
            build_control_view(registry(node("Alpha", visibility="private")))
        with self.assertRaisesRegex(ControlViewError, "duplicate repository"):
            build_control_view(registry(node("Alpha"), node("ALPHA")))

    def test_rejects_graph_or_readiness_references_outside_registry(self):
        source = registry(node("Alpha"))
        with self.assertRaisesRegex(ControlViewError, "not present in the registry"):
            build_control_view(source, graph={
                "public_lane_only": True,
                "nodes": [{"repository": "TRTT-VOYAGE/Other", "visibility": "PUBLIC"}],
                "edges": [],
            })
        with self.assertRaisesRegex(ControlViewError, "not present in the registry"):
            build_control_view(source, readiness={
                "public_lane_only": True,
                "repositories": [{
                    "repository": "TRTT-VOYAGE/Other",
                    "claimed_statuses": [],
                    "review_state": "REVIEW_REQUIRED_NOT_AUTHENTICATED",
                }],
            })


if __name__ == "__main__":
    unittest.main()
