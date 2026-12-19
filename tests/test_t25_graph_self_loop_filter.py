import unittest
from control_plane.t25.graph_self_loop_filter import filter_graph_self_loops
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(filter_graph_self_loops([{'source':'O/A','target':'O/A'},{'source':'O/A','target':'O/B'}]))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): filter_graph_self_loops('bad')
