import unittest
from control_plane.t25.fork_status_classifier import classify_fork_status
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(classify_fork_status(True))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): classify_fork_status('yes')
