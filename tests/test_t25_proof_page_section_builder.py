import unittest
from control_plane.t25.proof_page_section_builder import build_proof_page_sections
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(build_proof_page_sections({'total':104,'public_registered':89,'public_connected':25,'private_count_only':15,'not_yet_proven':79,'private_identities_included':False}))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): build_proof_page_sections({'total':104})
