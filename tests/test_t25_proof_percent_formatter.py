import unittest
from control_plane.t25.proof_percent_formatter import format_proof_percentage
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(format_proof_percentage({'done':25,'total':89}))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): format_proof_percentage({'done':90,'total':89})
