import unittest
from control_plane.t25.pushed_at_age_classifier import classify_push_age
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(classify_push_age(30))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): classify_push_age(-1)
