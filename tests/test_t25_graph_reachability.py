import unittest
from control_plane.t25.graph_reachability import calculate_graph_reachability
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(calculate_graph_reachability({'nodes':['A','B'],'edges':[{'source':'A','target':'B'}],'start':'A'}))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): calculate_graph_reachability({'nodes':['A'],'edges':[],'start':'Z'})
