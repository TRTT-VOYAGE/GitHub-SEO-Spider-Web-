import unittest
from control_plane.t25.public_registry_count_guard import validate_public_registry_count
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(validate_public_registry_count({'nodes_count':1,'nodes':[{'visibility':'public'}]}))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): validate_public_registry_count({'nodes_count':2,'nodes':[]})
