import unittest
from control_plane.t25.graph_degree_distribution import summarize_degree_distribution
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(summarize_degree_distribution([0,1,1,2]))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): summarize_degree_distribution([1,-1])
