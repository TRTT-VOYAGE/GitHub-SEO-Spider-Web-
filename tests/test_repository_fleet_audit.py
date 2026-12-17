import base64
import unittest
import urllib.parse
from tools.repository_fleet_audit import GitHubAPIError, audit_repository, list_public_repositories, summarize

def enc(text):
    return {"encoding":"base64","content":base64.b64encode(text.encode()).decode()}

class FleetAuditTests(unittest.TestCase):
    def test_user_owner_uses_user_endpoint_and_excludes_private(self):
        calls = []
        def get(path):
            calls.append(path)
            if path == "/users/TRTT-VOYAGE":
                return {"type": "User"}
            if "/users/TRTT-VOYAGE/repos?" in path:
                return [
                    {"full_name": "TRTT-VOYAGE/public-a", "private": False},
                    {"full_name": "TRTT-VOYAGE/private-b", "private": True},
                ]
            raise AssertionError(path)

        rows = list_public_repositories("TRTT-VOYAGE", get_json=get)
        self.assertEqual([row["full_name"] for row in rows], ["TRTT-VOYAGE/public-a"])
        self.assertIn("type=owner", calls[1])

    def test_organization_owner_uses_org_endpoint(self):
        calls = []
        def get(path):
            calls.append(path)
            if path == "/users/TRTT-VOYAGE":
                return {"type": "Organization"}
            if "/orgs/TRTT-VOYAGE/repos?" in path:
                return [{"full_name": "TRTT-VOYAGE/public-a", "private": False}]
            raise AssertionError(path)

        rows = list_public_repositories("TRTT-VOYAGE", get_json=get)
        self.assertEqual(len(rows), 1)
        self.assertIn("/orgs/TRTT-VOYAGE/repos?type=public", calls[1])

    def test_user_repository_listing_paginates(self):
        calls = []
        page_one = [{"full_name": f"TRTT-VOYAGE/repo-{index:03d}", "private": False} for index in range(100)]
        page_two = [{"full_name": "TRTT-VOYAGE/repo-100", "private": False}]
        def get(path):
            calls.append(path)
            if path == "/users/TRTT-VOYAGE":
                return {"type": "User"}
            page = urllib.parse.parse_qs(urllib.parse.urlsplit(path).query).get("page", [None])[0]
            if page == "1":
                return page_one
            if page == "2":
                return page_two
            raise AssertionError(path)

        rows = list_public_repositories("TRTT-VOYAGE", get_json=get)
        self.assertEqual(len(rows), 101)
        self.assertIn("page=2", calls[-1])

    def test_unknown_owner_type_fails_closed(self):
        with self.assertRaises(GitHubAPIError):
            list_public_repositories("unknown", get_json=lambda path: {"type": "Bot"})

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
