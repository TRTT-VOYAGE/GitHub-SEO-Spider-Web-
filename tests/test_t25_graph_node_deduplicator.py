import unittest
from control_plane.t25.graph_node_deduplicator import deduplicate_graph_nodes
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(deduplicate_graph_nodes(['O/A','O/a','O/B']))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): deduplicate_graph_nodes('O/A')
