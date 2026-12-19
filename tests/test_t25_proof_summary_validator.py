import unittest
from control_plane.t25.proof_summary_validator import validate_proof_summary
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(validate_proof_summary({'total':104,'public_registered':89,'public_connected':25,'private_count_only':15,'not_yet_proven':79}))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): validate_proof_summary({'total':1})
