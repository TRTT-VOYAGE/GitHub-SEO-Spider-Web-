import unittest
from control_plane.t25.rate_limit_state_classifier import classify_rate_limit_state
class Test(unittest.TestCase):
 def test_valid_input(self): self.assertIsNotNone(classify_rate_limit_state({'remaining':0}))
 def test_invalid_input(self):
  with self.assertRaises(ValueError): classify_rate_limit_state({'remaining':-1})
