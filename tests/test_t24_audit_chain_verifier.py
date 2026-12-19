import unittest
from control_plane.t24.audit_chain_verifier import verify_audit_chain
from control_plane.t24.audit_event_builder import build_audit_event
class T(unittest.TestCase):
 def test_verifies_chain(self):
  a=build_audit_event(event_id='1',event_type='A',observed_at='t',subject='s',result='r'); b=build_audit_event(event_id='2',event_type='B',observed_at='t',subject='s',result='r',previous_digest=a['event_digest']); self.assertTrue(verify_audit_chain([a,b])['valid'])
 def test_detects_mutation(self):
  a=build_audit_event(event_id='1',event_type='A',observed_at='t',subject='s',result='r'); a['result']='changed'; self.assertFalse(verify_audit_chain([a])['valid'])
