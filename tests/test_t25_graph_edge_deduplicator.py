import unittest
from control_plane.t25.graph_edge_deduplicator import deduplicate_graph_edges
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(deduplicate_graph_edges([{'source':'O/A','target':'O/B'}]))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): deduplicate_graph_edges([1])
