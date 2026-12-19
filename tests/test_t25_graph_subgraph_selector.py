import unittest
from control_plane.t25.graph_subgraph_selector import select_graph_subgraph
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(select_graph_subgraph({'nodes':['A','B'],'edges':[{'source':'A','target':'B'}],'selected':['A','B']}))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): select_graph_subgraph({'nodes':['A'],'edges':[],'selected':['Z']})
