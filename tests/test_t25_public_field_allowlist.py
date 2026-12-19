import unittest
from control_plane.t25.public_field_allowlist import project_public_fields
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(project_public_fields({'visibility':'public','private':False,'full_name':'O/A','token':'secret'}))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): project_public_fields({'visibility':'private','private':True})
