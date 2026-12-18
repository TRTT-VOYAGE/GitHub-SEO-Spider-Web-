import unittest

from control_plane.partitioner import (
    MASTER_TRIGGER_IDS,
    WORKER_TRIGGER_IDS,
    build_partition_plan,
)
from control_plane.logical_trigger_space import (
    LOGICAL_TRIGGER_CAPACITY,
    capacity_manifest,
    iter_trigger_addresses,
    resolve_address,
    resolve_ordinal,
    worker_capacities,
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


class LogicalTriggerSpaceTests(unittest.TestCase):
    def test_manifest_declares_one_million_slots_without_materializing_records(self):
        manifest = capacity_manifest()
        self.assertEqual(manifest["logical_trigger_capacity"], 1_000_000)
        self.assertEqual(manifest["materialized_record_count"], 0)
        self.assertEqual(manifest["master_trigger_count"], 20)
        self.assertEqual(manifest["coordinator"]["trigger_id"], "MT-00")
        self.assertEqual(manifest["coordinator"]["worker_capacity"], 0)
        self.assertEqual(
            sum(worker["logical_trigger_capacity"] for worker in manifest["workers"]),
            LOGICAL_TRIGGER_CAPACITY,
        )

    def test_worker_capacities_are_balanced_and_deterministic(self):
        capacities = worker_capacities()
        values = list(capacities.values())
        self.assertEqual(len(capacities), 19)
        self.assertLessEqual(max(values) - min(values), 1)
        self.assertEqual(sum(values), LOGICAL_TRIGGER_CAPACITY)
        self.assertEqual(values[:11], [52_632] * 11)
        self.assertEqual(values[11:], [52_631] * 8)

    def test_custom_capacity_distribution_and_invalid_inputs(self):
        custom = worker_capacities(100)
        values = list(custom.values())
        self.assertEqual(values[:5], [6] * 5)
        self.assertEqual(values[5:], [5] * 14)
        self.assertEqual(sum(worker_capacities(0).values()), 0)
        for invalid in (-1, True, 1.5):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                worker_capacities(invalid)

    def test_first_and_last_global_ordinals_resolve(self):
        first = resolve_ordinal(1)
        last = resolve_ordinal(LOGICAL_TRIGGER_CAPACITY)
        self.assertEqual(first["logical_trigger_id"], "LT-0000000001")
        self.assertEqual(first["master_trigger_id"], "MT-01")
        self.assertEqual(first["worker_local_index"], 1)
        self.assertEqual(last["logical_trigger_id"], "LT-0001000000")
        self.assertEqual(last["master_trigger_id"], "MT-19")
        self.assertEqual(last["worker_local_index"], 52_631)

    def test_global_and_worker_local_addresses_round_trip_at_boundaries(self):
        for ordinal in (1, 52_632, 52_633, 500_000, LOGICAL_TRIGGER_CAPACITY):
            address = resolve_ordinal(ordinal)
            self.assertEqual(
                resolve_address(address["master_trigger_id"], address["worker_local_index"]),
                ordinal,
            )

    def test_invalid_global_and_local_addresses_are_rejected(self):
        for ordinal in (0, LOGICAL_TRIGGER_CAPACITY + 1, True, 1.5):
            with self.subTest(ordinal=ordinal), self.assertRaises(ValueError):
                resolve_ordinal(ordinal)
        with self.assertRaisesRegex(ValueError, "MT-01 through MT-19"):
            resolve_address("MT-00", 1)
        with self.assertRaises(ValueError):
            resolve_address("MT-01", 0)

    def test_range_iterator_is_bounded_and_lazy(self):
        iterator = iter_trigger_addresses(LOGICAL_TRIGGER_CAPACITY - 2, LOGICAL_TRIGGER_CAPACITY)
        self.assertEqual(
            [item["logical_trigger_id"] for item in iterator],
            ["LT-0000999998", "LT-0000999999", "LT-0001000000"],
        )

    def test_manifest_keeps_execution_disabled(self):
        policy = capacity_manifest()["execution_policy"]
        self.assertFalse(policy["dispatch_enabled"])
        self.assertFalse(policy["github_writes_enabled"])
        self.assertFalse(policy["auto_merge"])
        self.assertTrue(policy["owner_approval_required"])


if __name__ == "__main__":
    unittest.main()
