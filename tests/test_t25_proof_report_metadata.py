import unittest
from control_plane.t25.proof_report_metadata import build_proof_report_metadata
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(build_proof_report_metadata({'report_id':'PROOF-104','generated_at':'2026-12-19T00:00:00Z','source_snapshot':'registry/public.json','private_identities_included':False}))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): build_proof_report_metadata({'report_id':'x'})
