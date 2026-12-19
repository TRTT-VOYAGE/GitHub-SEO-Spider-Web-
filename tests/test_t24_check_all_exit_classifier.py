import unittest
from control_plane.t24.check_all_exit_classifier import classify_check_all_exit
class T(unittest.TestCase):
 def test_zero_with_pass_rows(self): self.assertEqual(classify_check_all_exit(0,[{'status':'PASS'}])['state'],'PASS')
 def test_exit_two_is_blocked(self): self.assertEqual(classify_check_all_exit(2,[])['state'],'BLOCKED_PREREQUISITE')
