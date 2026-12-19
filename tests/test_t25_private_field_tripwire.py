import unittest
from control_plane.t25.private_field_tripwire import assert_no_private_identity_fields
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(assert_no_private_identity_fields({'private_count':15,'identities_included':False}))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): assert_no_private_identity_fields({'private_repository':'hidden'})
