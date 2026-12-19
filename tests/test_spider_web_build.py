import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from control_plane.spider_web_build import SpiderWebBuildError, build_and_export_snapshot

NOW = datetime(2026, 12, 19, 3, 0, tzinfo=timezone.utc)


def registry():
    return {
        "registry_id": "T23-CLI-SYNTHETIC",
        "owner": "TRTT-VOYAGE",
        "observed_on": "2026-12-19",
        "scope": "public_repositories_only",
        "mode": "registry_only",
        "governance": {"public_scope_only": True, "live_claims_from_configuration": False},
        "summary": {"public_repositories_registered": 1},
        "nodes": [{
            "repository": "TRTT-VOYAGE/Alpha",
            "repository_id": 1001,
            "default_branch": "main",
            "visibility": "public",
            "archived": False,
            "fork_status": "NOT_FORK",
            "repository_origin_status": "NON_FORK_REPOSITORY",
        }],
    }


class SpiderWebBuildTests(unittest.TestCase):
    def test_exports_json_audit_and_static_html(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "registry.json"
            json_out = root / "snapshot.json"
            html_out = root / "index.html"
            source.write_text(json.dumps(registry()), encoding="utf-8")

            result = build_and_export_snapshot(source, json_out, html_out, now=NOW)

            self.assertEqual(result["status"], "PASS")
            self.assertEqual(result["repositories"], 1)
            self.assertEqual(result["live_status"], "NOT_TESTED")
            report = json.loads(json_out.read_text(encoding="utf-8"))
            self.assertEqual(report["mode"], "OFFLINE_PLAN_ONLY")
            self.assertIn("Static public metadata snapshot only", html_out.read_text(encoding="utf-8"))

    def test_rejects_output_overwriting_source(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "registry.json"
            source.write_text(json.dumps(registry()), encoding="utf-8")
            with self.assertRaisesRegex(SpiderWebBuildError, "different paths"):
                build_and_export_snapshot(source, source, root / "view.html", now=NOW)

    def test_rejects_private_registry_without_exporting(self):
        private = registry()
        private["nodes"][0]["visibility"] = "private"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, json_out, html_out = root / "registry.json", root / "snapshot.json", root / "view.html"
            source.write_text(json.dumps(private), encoding="utf-8")
            with self.assertRaises(ValueError):
                build_and_export_snapshot(source, json_out, html_out, now=NOW)
            self.assertFalse(json_out.exists())
            self.assertFalse(html_out.exists())


if __name__ == "__main__":
    unittest.main()
