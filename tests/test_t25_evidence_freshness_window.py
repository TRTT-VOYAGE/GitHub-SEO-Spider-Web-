import unittest
from control_plane.t25.evidence_freshness_window import classify_evidence_freshness
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(classify_evidence_freshness(1))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): classify_evidence_freshness(-1)
