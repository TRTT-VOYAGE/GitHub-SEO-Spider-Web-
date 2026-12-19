import unittest
from control_plane.t25.inventory_json_canonicalizer import canonicalize_inventory_json
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(canonicalize_inventory_json([{'full_name':'O/B','visibility':'public'},{'full_name':'O/A','visibility':'public'}]))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): canonicalize_inventory_json('bad')
