import unittest
from control_plane.t25.checkall_status_normalizer import normalize_checkall_status
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(normalize_checkall_status('success'))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): normalize_checkall_status('done')
