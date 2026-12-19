import unittest
from control_plane.t25.graph_leaf_detector import find_graph_leaves
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(find_graph_leaves({'nodes':['O/A','O/B'],'edges':[{'source':'O/A','target':'O/B'}]}))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): find_graph_leaves({'nodes':[],'edges':'bad'})
