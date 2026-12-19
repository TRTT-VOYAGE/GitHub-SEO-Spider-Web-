import unittest
from control_plane.t25.graph_depth_calculator import calculate_graph_depth
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(calculate_graph_depth({'nodes':['A','B'],'edges':[{'source':'A','target':'B'}]}))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): calculate_graph_depth({'nodes':['A','B'],'edges':[{'source':'A','target':'B'},{'source':'B','target':'A'}]})
