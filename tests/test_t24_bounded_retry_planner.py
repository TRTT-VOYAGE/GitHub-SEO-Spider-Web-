import unittest
from control_plane.t24.bounded_retry_planner import plan_bounded_retry
class T(unittest.TestCase):
 def test_backoff_is_bounded(self): self.assertEqual(plan_bounded_retry(5,max_attempts=8,max_delay=10)['delay_seconds'],10)
 def test_stops_after_limit(self): self.assertFalse(plan_bounded_retry(4,max_attempts=4)['retry'])
