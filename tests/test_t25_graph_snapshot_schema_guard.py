import unittest
from control_plane.t25.graph_snapshot_schema_guard import validate_graph_snapshot_shape
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(validate_graph_snapshot_shape({'schema_version':'1.0.0','scope':'public_lane_only','nodes':[],'edges':[],'private_identities_included':False}))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): validate_graph_snapshot_shape({'schema_version':'2','scope':'private','nodes':[],'edges':[]})
