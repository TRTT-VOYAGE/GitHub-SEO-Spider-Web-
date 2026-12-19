import unittest
from control_plane.t25.proof_gap_counter import calculate_proof_gap
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(calculate_proof_gap({'expected':104,'proven':25}))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): calculate_proof_gap({'expected':10,'proven':11})
