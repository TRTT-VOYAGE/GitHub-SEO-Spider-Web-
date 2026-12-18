import unittest

from control_plane.gup_core_contract import (
    CONTRACT_VERSION, Decision, Evidence, PublicRecord, Visibility, evaluate_request,
)

DIGEST_A = "a" * 64
DIGEST_B = "b" * 64


def good_record(record_id="repo:alpha", digest=DIGEST_A):
    return PublicRecord(
        record_id=record_id,
        visibility=Visibility.PUBLIC,
        allowlisted=True,
        verified=True,
        evidence=(Evidence("snapshot-001", digest, True),),
    )


class CoreContractTests(unittest.TestCase):
    def test_valid_public_record_passes(self):
        result = evaluate_request(task_id="task-001", records=(good_record(),))
        self.assertEqual(result.decision, Decision.PASS)
        self.assertEqual(result.accepted_record_ids, ("repo:alpha",))
        self.assertEqual(result.evidence_digests, (DIGEST_A,))
        self.assertEqual(result.contract_version, CONTRACT_VERSION)

    def test_multiple_records_are_sorted_as_supplied_and_digests_deduplicated(self):
        result = evaluate_request(task_id="task-001", records=(good_record("repo:z", DIGEST_B), good_record("repo:a", DIGEST_A), good_record("repo:b", DIGEST_A)))
        self.assertTrue(result.passed)
        self.assertEqual(result.accepted_record_ids, ("repo:z", "repo:a", "repo:b"))
        self.assertEqual(result.evidence_digests, tuple(sorted((DIGEST_A, DIGEST_B))))

    def test_private_record_blocks(self):
        record = PublicRecord("repo:p", Visibility.PRIVATE, True, True, (Evidence("s1", DIGEST_A, True),))
        self.assertEqual(evaluate_request(task_id="task-001", records=(record,)).decision, Decision.BLOCK)

    def test_internal_record_blocks(self):
        record = PublicRecord("repo:i", Visibility.INTERNAL, True, True, (Evidence("s1", DIGEST_A, True),))
        self.assertFalse(evaluate_request(task_id="task-001", records=(record,)).passed)

    def test_unknown_visibility_blocks(self):
        record = PublicRecord("repo:u", Visibility.UNKNOWN, True, True, (Evidence("s1", DIGEST_A, True),))
        self.assertFalse(evaluate_request(task_id="task-001", records=(record,)).passed)

    def test_not_allowlisted_blocks(self):
        record = PublicRecord("repo:n", Visibility.PUBLIC, False, True, (Evidence("s1", DIGEST_A, True),))
        self.assertFalse(evaluate_request(task_id="task-001", records=(record,)).passed)

    def test_unverified_record_blocks(self):
        record = PublicRecord("repo:n", Visibility.PUBLIC, True, False, (Evidence("s1", DIGEST_A, True),))
        self.assertFalse(evaluate_request(task_id="task-001", records=(record,)).passed)

    def test_missing_evidence_blocks(self):
        record = PublicRecord("repo:n", Visibility.PUBLIC, True, True, ())
        self.assertFalse(evaluate_request(task_id="task-001", records=(record,)).passed)

    def test_unverified_evidence_blocks(self):
        record = PublicRecord("repo:n", Visibility.PUBLIC, True, True, (Evidence("s1", DIGEST_A, False),))
        self.assertFalse(evaluate_request(task_id="task-001", records=(record,)).passed)

    def test_bad_digest_blocks(self):
        record = PublicRecord("repo:n", Visibility.PUBLIC, True, True, (Evidence("s1", "not-a-hash", True),))
        self.assertFalse(evaluate_request(task_id="task-001", records=(record,)).passed)

    def test_bad_source_id_blocks(self):
        record = PublicRecord("repo:n", Visibility.PUBLIC, True, True, (Evidence("bad source", DIGEST_A, True),))
        self.assertFalse(evaluate_request(task_id="task-001", records=(record,)).passed)

    def test_duplicate_record_ids_block_whole_request(self):
        result = evaluate_request(task_id="task-001", records=(good_record(), good_record()))
        self.assertEqual(result.decision, Decision.BLOCK)
        self.assertEqual(result.accepted_record_ids, ())
        self.assertEqual(result.evidence_digests, ())

    def test_invalid_task_id_blocks(self):
        self.assertFalse(evaluate_request(task_id="bad task", records=(good_record(),)).passed)

    def test_empty_records_block(self):
        self.assertFalse(evaluate_request(task_id="task-001", records=()).passed)

    def test_non_record_input_blocks(self):
        self.assertFalse(evaluate_request(task_id="task-001", records=(object(),)).passed)

    def test_any_requested_side_effect_blocks(self):
        result = evaluate_request(task_id="task-001", records=(good_record(),), requested_actions=("github_write",))
        self.assertEqual(result.decision, Decision.BLOCK)
        self.assertTrue(any("side-effect" in reason for reason in result.reasons))

    def test_multiple_side_effects_block(self):
        result = evaluate_request(task_id="task-001", records=(good_record(),), requested_actions=("create_branch", "merge", "deploy"))
        self.assertEqual(result.decision, Decision.BLOCK)
        self.assertEqual(len(result.reasons), 3)

    def test_string_action_list_is_rejected(self):
        result = evaluate_request(task_id="task-001", records=(good_record(),), requested_actions="merge")
        self.assertFalse(result.passed)

    def test_invalid_action_container_blocks(self):
        result = evaluate_request(task_id="task-001", records=(good_record(),), requested_actions=None)
        self.assertFalse(result.passed)

    def test_invalid_records_container_blocks(self):
        result = evaluate_request(task_id="task-001", records=None)
        self.assertFalse(result.passed)

    def test_action_text_is_not_echoed_into_public_result(self):
        secret_like = "token-private-value"
        result = evaluate_request(task_id="task-001", records=(good_record(),), requested_actions=(secret_like,))
        self.assertNotIn(secret_like, str(result.to_dict()))

    def test_private_record_identifier_is_not_echoed_on_block(self):
        private_id = "private-repo-internal-identifier"
        record = PublicRecord(private_id, Visibility.PRIVATE, True, True, (Evidence("s1", DIGEST_A, True),))
        result = evaluate_request(task_id="task-001", records=(record,))
        self.assertNotIn(private_id, str(result.to_dict()))

    def test_result_dict_has_no_input_attributes_or_private_payload(self):
        result = evaluate_request(task_id="task-001", records=(good_record(),))
        self.assertEqual(set(result.to_dict()), {"decision", "contract_version", "accepted_record_ids", "reasons", "evidence_digests"})

    def test_block_result_never_returns_partial_accepted_records(self):
        bad = PublicRecord("repo:private", Visibility.PRIVATE, True, True, (Evidence("s2", DIGEST_B, True),))
        result = evaluate_request(task_id="task-001", records=(good_record(), bad))
        self.assertEqual(result.decision, Decision.BLOCK)
        self.assertEqual(result.accepted_record_ids, ())
        self.assertEqual(result.evidence_digests, ())


if __name__ == "__main__":
    unittest.main()
