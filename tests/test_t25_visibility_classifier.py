import unittest
from control_plane.t25.visibility_classifier import classify_visibility
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertEqual(classify_visibility(False),'PUBLIC')
 def test_private_input(self): self.assertEqual(classify_visibility(True),'PRIVATE')
 def test_invalid_input(self):
  with self.assertRaises(ValueError): classify_visibility('unknown')
