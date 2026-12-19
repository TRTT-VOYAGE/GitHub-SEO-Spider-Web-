import unittest
from control_plane.t25.iso_timestamp_validator import validate_iso_timestamp
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(validate_iso_timestamp('2026-12-19T10:00:00Z'))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): validate_iso_timestamp('2026-12-19')
