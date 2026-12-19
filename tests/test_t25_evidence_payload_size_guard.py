import unittest
from control_plane.t25.evidence_payload_size_guard import validate_evidence_payload_size
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(validate_evidence_payload_size(1024))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): validate_evidence_payload_size(-2)
