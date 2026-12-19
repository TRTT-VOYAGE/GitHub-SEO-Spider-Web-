import unittest
from control_plane.t25.graph_path_finder import find_graph_path
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(find_graph_path({'nodes':['A','B'],'edges':[{'source':'A','target':'B'}],'start':'A','goal':'B'}))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): find_graph_path({'nodes':['A'],'edges':[],'start':'B','goal':'A'})
