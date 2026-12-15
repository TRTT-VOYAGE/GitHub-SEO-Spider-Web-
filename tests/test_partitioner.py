import unittest

from control_plane.partitioner import (
    MASTER_TRIGGER_IDS,
    WORKER_TRIGGER_IDS,
    build_partition_plan,
)


def records(count):
    return [
        {
            "repository": f"TRTT-VOYAGE/repo-{index:03d}",
            "eligibility": "ALLOWLISTED",
            "evidence_status": "VERIFIED",
        }
        for index in range(count)
    ]


class BuildPartitionPlanTests(unittest.TestCase):
    def test_exactly_twenty_trigger_records(self):
        plan = build_partition_plan(records(104))
        self.assertEqual(len(plan["master_triggers"]), 20)
        self.assertEqual(
            [item["trigger_id"] for item in plan["master_triggers"]],
            list(MASTER_TRIGGER_IDS),
        )
        self.assertEqual(plan["master_triggers"][0]["repository_targets"], [])

    def test_104_targets_are_evenly_distributed_over_nineteen_workers(self):
        plan = build_partition_plan(records(104))
        sizes = [len(item["repository_targets"]) for item in plan["master_triggers"][1:]]
        self.assertEqual(sizes, [6] * 9 + [5] * 10)
        self.assertEqual(sum(sizes), 104)

    def test_all_targets_are_assigned_once_in_stable_order(self):
        source = records(37)
        first = build_partition_plan(source)
        second = build_partition_plan(list(reversed(source)))
        self.assertEqual(first, second)
        assigned = [
            target["repository"]
            for trigger in first["master_triggers"]
            for target in trigger["repository_targets"]
        ]
        self.assertEqual(len(assigned), len(set(assigned)))
        self.assertEqual(set(assigned), {item["repository"] for item in source})

    def test_empty_inventory_is_valid_plan_only(self):
        plan = build_partition_plan([])
        self.assertEqual(plan["target_count"], 0)
        self.assertEqual(plan["mode"], "PLAN_ONLY")
        self.assertEqual(len(plan["master_triggers"]), 20)

    def test_duplicate_repository_is_rejected(self):
        source = records(1)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            build_partition_plan(source + source)

    def test_noncanonical_repository_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "canonical owner/name"):
            build_partition_plan([{
                "repository": "https://github.com/TRTT-VOYAGE/repo",
                "eligibility": "ALLOWLISTED",
                "evidence_status": "VERIFIED",
            }])

    def test_unverified_or_non_allowlisted_target_fails_closed(self):
        for field, value in (("eligibility", "PENDING_VERIFICATION"),
                             ("evidence_status", "PARTIAL")):
            item = records(1)[0]
            item[field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                build_partition_plan([item])

    def test_more_than_104_targets_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "maximum"):
            build_partition_plan(records(105))

    def test_owner_only_execution_policy_is_locked(self):
        plan = build_partition_plan(records(2))
        policy = plan["execution_policy"]
        self.assertEqual(policy["default_mode"], "PLAN_ONLY")
        self.assertTrue(policy["owner_approval_required"])
        self.assertFalse(policy["auto_merge"])
        self.assertFalse(policy["default_branch_writes"])
        self.assertFalse(policy["branch_deletion"])


if __name__ == "__main__":
    unittest.main()
