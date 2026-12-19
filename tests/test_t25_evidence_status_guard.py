import unittest
from control_plane.t25.evidence_status_guard import validate_evidence_status
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(validate_evidence_status('DISCOVERED'))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): validate_evidence_status('VERIFIED')
