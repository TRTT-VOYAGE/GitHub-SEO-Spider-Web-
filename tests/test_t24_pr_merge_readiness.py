import unittest
from control_plane.t24.pr_merge_readiness import evaluate_owner_pr_readiness
class T(unittest.TestCase):
 def test_open_mergeable_still_owner_review(self): self.assertEqual(evaluate_owner_pr_readiness({'state':'open','merged':False,'mergeable':True,'draft':False})['readiness'],'OWNER_REVIEW_REQUIRED')
 def test_no_assistant_merge(self): self.assertFalse(evaluate_owner_pr_readiness({'state':'open','merged':False,'mergeable':True,'draft':False})['assistant_merge_authorized'])
