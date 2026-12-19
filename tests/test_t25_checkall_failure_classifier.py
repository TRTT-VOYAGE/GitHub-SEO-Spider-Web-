import unittest
from control_plane.t25.checkall_failure_classifier import classify_checkall_failure
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(classify_checkall_failure('RATE_LIMITED'))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): classify_checkall_failure('MYSTERY')
