import unittest
from control_plane.t25.evidence_locator_validator import validate_evidence_locator
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(validate_evidence_locator('source:registry/public.json#/nodes/0'))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): validate_evidence_locator('../../secret')
