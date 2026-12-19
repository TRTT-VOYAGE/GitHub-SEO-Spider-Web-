import unittest
from control_plane.t24.check_all_coverage_reconciler import reconcile_check_all_coverage
class T(unittest.TestCase):
 def test_reports_missing(self): self.assertEqual(reconcile_check_all_coverage(['O/A','O/B'],[{'repository':'O/A'}])['missing'],['O/B'])
 def test_reports_complete(self): self.assertTrue(reconcile_check_all_coverage(['O/A'],[{'repository':'O/A'}])['complete'])
