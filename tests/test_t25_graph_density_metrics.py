import unittest
from control_plane.t25.graph_density_metrics import calculate_graph_density
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(calculate_graph_density({'node_count':3,'edge_count':2}))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): calculate_graph_density({'node_count':1,'edge_count':1})
