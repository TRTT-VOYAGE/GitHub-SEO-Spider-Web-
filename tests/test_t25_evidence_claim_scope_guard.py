import unittest
from control_plane.t25.evidence_claim_scope_guard import validate_evidence_scope
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(validate_evidence_scope('VISIBILITY'))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): validate_evidence_scope('PRIVATE_CONTENT')
