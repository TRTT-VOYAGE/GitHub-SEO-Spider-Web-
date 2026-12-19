import unittest
from control_plane.t25.proof_status_labeler import label_proof_status
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(label_proof_status('OWNER_ATTESTED'))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): label_proof_status('DONE')
