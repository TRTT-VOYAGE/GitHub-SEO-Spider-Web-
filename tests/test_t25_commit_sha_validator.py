import unittest
from control_plane.t25.commit_sha_validator import validate_commit_sha
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(validate_commit_sha('AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): validate_commit_sha('abc')
