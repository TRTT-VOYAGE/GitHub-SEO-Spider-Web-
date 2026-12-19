import unittest
from control_plane.t25.graph_cycle_witness import find_graph_cycle_witness
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(find_graph_cycle_witness({'nodes':['A','B'],'edges':[{'source':'A','target':'B'}]}))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): find_graph_cycle_witness({'nodes':['A'],'edges':[{'source':'A','target':'Z'}]})
