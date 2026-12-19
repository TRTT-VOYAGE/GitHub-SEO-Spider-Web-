import unittest
from control_plane.t25.checkall_skip_reason import validate_checkall_skip_reason
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(validate_checkall_skip_reason('PRIVATE_LANE_EXCLUDED'))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): validate_checkall_skip_reason('SKIP')
