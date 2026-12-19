import unittest
from control_plane.t25.graph_snapshot_sorter import sort_graph_snapshot
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(sort_graph_snapshot({'nodes':[{'repository':'O/B'},{'repository':'O/A'}],'edges':[]}))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): sort_graph_snapshot([])
