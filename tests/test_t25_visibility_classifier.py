import unittest
from control_plane.t25.visibility_classifier import classify_visibility
class Test(unittest.TestCase):
 def test_valid_input(self):
  result=classify_visibility(false)
  self.assertIsNotNone(result)
 def test_invalid_input(self):
  with self.assertRaises(ValueError): classify_visibility(unknown)
