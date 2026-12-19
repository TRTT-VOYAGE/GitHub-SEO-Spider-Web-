import unittest
from control_plane.t24.api_rate_limit_parser import parse_rate_limit_headers
class T(unittest.TestCase):
 def test_detects_exhausted(self): self.assertEqual(parse_rate_limit_headers({'x-ratelimit-remaining':'0'})['rate_limit_state'],'EXHAUSTED')
 def test_rejects_negative(self):
  with self.assertRaises(ValueError): parse_rate_limit_headers({'x-ratelimit-remaining':'-1'})
