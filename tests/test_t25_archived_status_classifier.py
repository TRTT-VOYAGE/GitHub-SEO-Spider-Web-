import unittest
from control_plane.t25.archived_status_classifier import classify_archived_status
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(classify_archived_status(False))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): classify_archived_status(0)
