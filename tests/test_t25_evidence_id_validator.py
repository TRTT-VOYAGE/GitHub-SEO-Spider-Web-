import unittest
from control_plane.t25.evidence_id_validator import validate_evidence_id
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(validate_evidence_id('FLEET-1491147427-DISCOVERED'))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): validate_evidence_id('!bad!')
