import json
import unittest
from pathlib import Path

from tools.validate_gup_team_manifest import validate_manifest


MANIFEST_PATH = Path(__file__).resolve().parents[1] / "config" / "gup_team_nine_repo.json"


class GUPTeamManifestTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_manifest_has_nine_unique_members_and_roles(self):
        self.assertEqual(len(self.data["members"]), 9)
        self.assertEqual(len({m["repository"] for m in self.data["members"]}), 9)
        self.assertEqual(len({m["role"] for m in self.data["members"]}), 9)
        self.assertEqual(validate_manifest(self.data), [])

    def test_owner_gate_and_no_target_writes_are_mandatory(self):
        self.data["governance"]["direct_main_writes"] = True
        self.assertTrue(validate_manifest(self.data))

    def test_live_status_cannot_be_promoted_by_configuration(self):
        self.data["members"][0]["live_status"] = "LIVE"
        self.assertTrue(validate_manifest(self.data))

    def test_unverified_role_implementation_must_stay_unverified(self):
        self.data["members"][0]["role_implementation_status"] = "VERIFIED"
        self.assertTrue(validate_manifest(self.data))

    def test_private_repository_is_rejected(self):
        self.data["members"][0]["repository"] = "TRTT-VOYAGE-DIAMOND-KING-PRIVATE-VAULT"
        self.assertTrue(validate_manifest(self.data))


if __name__ == "__main__":
    unittest.main()
