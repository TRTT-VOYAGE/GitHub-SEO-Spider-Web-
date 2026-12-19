import unittest
from control_plane.t25.inventory_csv_renderer import render_inventory_csv
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(render_inventory_csv([{'full_name':'O/A','visibility':'public'}]))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): render_inventory_csv([{'full_name':'O/A','visibility':'private'}])
