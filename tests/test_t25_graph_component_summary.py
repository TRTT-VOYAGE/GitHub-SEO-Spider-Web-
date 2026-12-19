import unittest
from control_plane.t25.graph_component_summary import summarize_graph_components
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(summarize_graph_components([['A','B'],['C']]))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): summarize_graph_components('bad')
