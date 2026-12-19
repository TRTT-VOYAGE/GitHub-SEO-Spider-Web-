import unittest
from control_plane.t25.private_count_reconciler import reconcile_private_count
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(reconcile_private_count({'public_count':89,'private_count':15}))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): reconcile_private_count({'public_count':-1,'private_count':15})
