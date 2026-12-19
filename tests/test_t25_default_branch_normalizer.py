import unittest
from control_plane.t25.default_branch_normalizer import normalize_default_branch
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(normalize_default_branch('main'))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): normalize_default_branch('../main')
