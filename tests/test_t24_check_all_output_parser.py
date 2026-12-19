import unittest
from control_plane.t24.check_all_output_parser import parse_check_all_output
class T(unittest.TestCase):
 def test_parses_rows(self): self.assertEqual(parse_check_all_output('O/A\tPASS\tok')[0]['status'],'PASS')
 def test_rejects_bad_row(self):
  with self.assertRaises(ValueError): parse_check_all_output('O/A PASS')
