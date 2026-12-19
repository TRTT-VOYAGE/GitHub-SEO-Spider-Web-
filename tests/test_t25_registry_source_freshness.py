import unittest
from control_plane.t25.registry_source_freshness import classify_registry_source_age
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(classify_registry_source_age(7))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): classify_registry_source_age(-1)
