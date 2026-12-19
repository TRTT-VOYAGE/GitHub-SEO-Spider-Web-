import unittest
from control_plane.t25.language_normalizer import normalize_primary_language
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(normalize_primary_language('Python'))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): normalize_primary_language('')
