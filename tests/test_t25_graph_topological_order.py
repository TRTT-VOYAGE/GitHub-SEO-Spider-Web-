import unittest
from control_plane.t25.graph_topological_order import topological_graph_order
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(topological_graph_order({'nodes':['A','B'],'edges':[{'source':'A','target':'B'}]}))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): topological_graph_order({'nodes':['A','B'],'edges':[{'source':'A','target':'B'},{'source':'B','target':'A'}]})
