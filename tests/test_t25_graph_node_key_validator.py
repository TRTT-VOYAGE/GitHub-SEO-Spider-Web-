import unittest
from control_plane.t25.graph_node_key_validator import validate_graph_node_key
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(validate_graph_node_key('O/Repo'))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): validate_graph_node_key('O//Repo')
