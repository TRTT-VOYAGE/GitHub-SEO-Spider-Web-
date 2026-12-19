import unittest

from control_plane.t25.private_field_tripwire import assert_no_private_identity_fields


class PrivateFieldTripwireTests(unittest.TestCase):
    def test_aggregate_private_count_is_safe_when_identities_are_excluded(self):
        result = assert_no_private_identity_fields(
            {"private_count": 15, "identities_included": False}
        )
        self.assertTrue(result["safe"])

    def test_private_identity_field_is_rejected(self):
        with self.assertRaises(ValueError):
            assert_no_private_identity_fields({"private_repository": "hidden"})

    def test_private_count_requires_non_negative_integer_and_exclusion_flag(self):
        for payload in (
            {"private_count": "15", "identities_included": False},
            {"private_count": -1, "identities_included": False},
            {"private_count": 15, "identities_included": True},
        ):
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                assert_no_private_identity_fields(payload)


if __name__ == "__main__":
    unittest.main()
