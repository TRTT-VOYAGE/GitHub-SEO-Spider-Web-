import unittest
from control_plane.t24.child_pr_batch_aggregator import aggregate_child_pr_batch
class T(unittest.TestCase):
 def test_counts_open_and_merged(self):
  r=aggregate_child_pr_batch([{'number':1,'state':'open','merged':False},{'number':2,'state':'closed','merged':True}],expected_count=2); self.assertEqual(r['counts']['MERGED'],1); self.assertEqual(r['counts']['OPEN'],1)
 def test_rejects_duplicate_pr(self):
  with self.assertRaises(ValueError): aggregate_child_pr_batch([{'number':1},{'number':1}],expected_count=2)
