import unittest
from control_plane.t25.graph_reverse_edges import reverse_graph_edges
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(reverse_graph_edges([{'source':'A','target':'B'}]))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): reverse_graph_edges([None])
