import unittest
from control_plane.t24.workflow_check_aggregator import aggregate_authorized_checks
class T(unittest.TestCase):
 def test_ignores_unrelated_workflow(self):
  r=aggregate_authorized_checks([{'name':'GUP Spider Web Quality Gates','status':'completed','conclusion':'success'},{'name':'deploy','status':'completed','conclusion':'success'}]); self.assertEqual(len(r['checks']),1)
 def test_running_not_success(self): self.assertFalse(aggregate_authorized_checks([{'name':'Child PR SHA Integrity','status':'in_progress'}])['all_authorized_success'])
