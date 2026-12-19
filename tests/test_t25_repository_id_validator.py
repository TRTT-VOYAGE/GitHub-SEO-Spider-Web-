import unittest
from control_plane.t25.repository_id_validator import validate_repository_id
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertEqual(validate_repository_id(1491147427)['repository_id'],1491147427)
 def test_invalid_input(self):
  with self.assertRaises(ValueError): validate_repository_id(0)
