import unittest

from tools.child_pr_sha_guard import verify_exact_sha, verify_merge_parents


BASE = "1" * 40
HEAD = "2" * 40
OTHER = "3" * 40


class ChildPrShaGuardTests(unittest.TestCase):
    def test_exact_sha_passes(self):
        verify_exact_sha(HEAD, HEAD)

    def test_exact_sha_accepts_case_insensitive_hex(self):
        verify_exact_sha("A" * 40, "a" * 40)

    def test_exact_sha_rejects_mismatch(self):
        with self.assertRaisesRegex(ValueError, "SHA mismatch"):
            verify_exact_sha(HEAD, OTHER)

    def test_exact_sha_rejects_short_or_abbreviated_sha(self):
        with self.assertRaisesRegex(ValueError, "full Git object SHA"):
            verify_exact_sha(HEAD, HEAD[:12])

    def test_exact_sha_accepts_sha256_length(self):
        sha256 = "a" * 64
        verify_exact_sha(sha256, sha256)

    def test_merge_parent_order_passes(self):
        verify_merge_parents(BASE, HEAD, f"{BASE} {HEAD}")

    def test_merge_parent_order_is_enforced(self):
        with self.assertRaisesRegex(ValueError, "Merge parent mismatch"):
            verify_merge_parents(BASE, HEAD, f"{HEAD} {BASE}")

    def test_wrong_merge_parent_fails(self):
        with self.assertRaisesRegex(ValueError, "Merge parent mismatch"):
            verify_merge_parents(BASE, HEAD, f"{BASE} {OTHER}")

    def test_missing_merge_parent_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "two-parent"):
            verify_merge_parents(BASE, HEAD, BASE)

    def test_invalid_merge_sha_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "full Git object SHA"):
            verify_merge_parents(BASE, HEAD, f"{BASE} not-a-sha")


if __name__ == "__main__":
    unittest.main()
