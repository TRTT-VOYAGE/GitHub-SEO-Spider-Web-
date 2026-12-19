import unittest
from control_plane.t25.graph_orphan_detector import find_graph_orphans
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(find_graph_orphans({'nodes':['O/A','O/B'],'edges':[{'source':'O/A','target':'O/B'}]}))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): find_graph_orphans([])
