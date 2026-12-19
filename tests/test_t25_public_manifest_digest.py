import unittest
from control_plane.t25.public_manifest_digest import fingerprint_public_manifest
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(fingerprint_public_manifest({'scope':'public_non_fork_only','repositories':[]}))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): fingerprint_public_manifest([])
