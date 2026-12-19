import unittest
from control_plane.t25.checkall_row_validator import validate_checkall_row
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(validate_checkall_row({'repository':'O/A','status':'PASS'}))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): validate_checkall_row({'repository':'O/A','status':'DONE'})
