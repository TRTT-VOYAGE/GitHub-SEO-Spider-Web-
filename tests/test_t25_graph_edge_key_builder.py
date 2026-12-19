import unittest
from control_plane.t25.graph_edge_key_builder import build_graph_edge_key
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(build_graph_edge_key({'source':'O/A','target':'O/B'}))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): build_graph_edge_key({'source':'O/A'})
