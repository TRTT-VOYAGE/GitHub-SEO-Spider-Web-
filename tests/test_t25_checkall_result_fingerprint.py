import unittest
from control_plane.t25.checkall_result_fingerprint import fingerprint_checkall_results
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(fingerprint_checkall_results([{'repository':'O/A','status':'PASS'}]))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): fingerprint_checkall_results('bad')
