import unittest
from control_plane.t25.evidence_observation_order import validate_observation_order
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(validate_observation_order([1,2,3]))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): validate_observation_order([2,1])
