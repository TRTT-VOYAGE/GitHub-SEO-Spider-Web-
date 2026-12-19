import unittest
from control_plane.t25.public_export_scrubber import scrub_public_export
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(scrub_public_export({'visibility':'public','full_name':'O/A','private_notes':'x','token':'x'}))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): scrub_public_export([])
