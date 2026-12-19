import unittest
from control_plane.t25.evidence_digest_validator import validate_evidence_digest
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(validate_evidence_digest('aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa'))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): validate_evidence_digest('xyz')
