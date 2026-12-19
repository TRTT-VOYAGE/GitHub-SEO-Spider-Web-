import unittest
from control_plane.t25.owner_name_validator import validate_owner_name
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertEqual(validate_owner_name('TRTT-VOYAGE'),'TRTT-VOYAGE')
 def test_invalid_input(self):
  with self.assertRaises(ValueError): validate_owner_name('bad owner')
