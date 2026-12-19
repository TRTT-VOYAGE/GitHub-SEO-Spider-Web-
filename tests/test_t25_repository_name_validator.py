import unittest
from control_plane.t25.repository_name_validator import validate_repository_name
class Test(unittest.TestCase):
 def test_valid_input(self):
  self.assertEqual(validate_repository_name('TRTT-VOYAGE/Discovery-Hub'),'TRTT-VOYAGE/Discovery-Hub')
 def test_invalid_input(self):
  with self.assertRaises(ValueError): validate_repository_name('bad/name/extra')
