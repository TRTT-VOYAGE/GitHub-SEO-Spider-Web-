import base64
import unittest
from tools.repository_fleet_audit import audit_repository, summarize

def enc(text):
    return {"encoding":"base64","content":base64.b64encode(text.encode()).decode()}

class FleetAuditTests(unittest.TestCase):
    def test_readme_pages_and_caller(self):
        repo={"full_name":"TRTT-VOYAGE/example","default_branch":"main","has_pages":True}
        def get(path):
            if path.endswith("/readme?ref=main"):
                return enc("README\n<!-- TRTT-SPIDER-WEB:START -->\nx\n<!-- TRTT-SPIDER-WEB:END -->")
            if "/contents/.github/workflows/trtt-spider-pages.yml" in path:
                return {"name":"trtt-spider-pages.yml"}
            if path.endswith("/pages"):
                return {"html_url":"https://example.github.io","build_type":"workflow"}
            raise AssertionError(path)
        row=audit_repository(repo,get_json=get)
        self.assertEqual(row["readme_status"],"CONNECTED_BLOCK_PRESENT")
        self.assertEqual(row["caller_workflow_status"],"PRESENT")
        self.assertEqual(row["pages_configuration_status"],"CONFIGURED")
    def test_missing_and_disabled(self):
        row=audit_repository({"full_name":"TRTT-VOYAGE/no-pages","has_pages":False},get_json=lambda path:None)
        self.assertEqual(row["readme_status"],"MISSING")
        self.assertEqual(row["caller_workflow_status"],"NOT_INSTALLED")
        self.assertEqual(row["pages_configuration_status"],"NOT_ENABLED")
    def test_denied_pages_is_not_verified(self):
        def get(path):
            if path.endswith("/readme?ref=main"): return enc("# README")
            if "/contents/" in path: return None
            return {"_error":403}
        row=audit_repository({"full_name":"TRTT-VOYAGE/limited","has_pages":True},get_json=get)
        self.assertEqual(row["pages_configuration_status"],"NOT_VERIFIED")
    def test_summary(self):
        rows=[{"readme_status":"CONNECTED_BLOCK_PRESENT","pages_configuration_status":"CONFIGURED","caller_workflow_status":"PRESENT"},
              {"readme_status":"BLOCK_NOT_PRESENT","pages_configuration_status":"NOT_ENABLED","caller_workflow_status":"NOT_INSTALLED"}]
        s=summarize(rows)
        self.assertEqual(s["public_repositories_audited"],2)
        self.assertEqual(s["pages_configured"],1)
        self.assertEqual(s["readme_block_not_present"],1)

if __name__=="__main__":
    unittest.main()
