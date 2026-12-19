import unittest
from control_plane.t25.repository_key_normalizer import normalize_repository_key
class Test(unittest.TestCase):
 def test_valid_input(self):
  result=normalize_repository_key(TRTT-VOYAGE/Discovery-Hub)
  self.assertIsNotNone(result)
 def test_invalid_input(self):
  with self.assertRaises(ValueError): normalize_repository_key(owner/)
