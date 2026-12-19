import unittest
from control_plane.t25.checkall_duration_aggregator import aggregate_checkall_durations
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(aggregate_checkall_durations([1.5,2]))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): aggregate_checkall_durations([-1])
