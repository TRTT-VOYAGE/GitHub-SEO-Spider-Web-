import unittest
from control_plane.t25.registry_delta_classifier import classify_registry_delta
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(classify_registry_delta({'before':['O/A'],'after':['O/A','O/B']}))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): classify_registry_delta({'before':[],'after':'bad'})
