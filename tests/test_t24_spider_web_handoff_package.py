import unittest
from control_plane.t24.spider_web_handoff_package import build_spider_web_handoff
class T(unittest.TestCase):
 def test_handoff_never_claims_production(self):
  r=build_spider_web_handoff(snapshot_status='NOT_TESTED',coverage={'connected':25},private_count=15,check_all_state='BLOCKED',pr_batch={'open':40}); self.assertFalse(r['production_ready']); self.assertFalse(r['private_identities_included'])
 def test_rejects_invalid_snapshot_state(self):
  with self.assertRaises(ValueError): build_spider_web_handoff(snapshot_status='READY',coverage={},private_count=15,check_all_state='BLOCKED',pr_batch={})
