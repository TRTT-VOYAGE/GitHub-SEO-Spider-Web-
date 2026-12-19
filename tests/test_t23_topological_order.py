import unittest
from control_plane.t23_topological_order import topological_order
class Tests(unittest.TestCase):
 def test_order(self): self.assertEqual(topological_order(["b","a","c"],[("a","c"),("b","c")]),["a","b","c"])
 def test_cycle(self):
  with self.assertRaises(ValueError): topological_order(["a","b"],[("a","b"),("b","a")])
if __name__=="__main__": unittest.main()
