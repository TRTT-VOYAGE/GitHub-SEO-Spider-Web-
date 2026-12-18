import unittest
from control_plane.logical_trigger_space import LOGICAL_TRIGGER_CAPACITY, WORKER_TRIGGER_IDS, capacity_manifest, iter_trigger_addresses, resolve_address, resolve_ordinal, worker_capacities

class LogicalTriggerSpaceTests(unittest.TestCase):
    def test_canonical_capacity(self):
        self.assertEqual(20*10*10*500,LOGICAL_TRIGGER_CAPACITY)
        self.assertEqual(LOGICAL_TRIGGER_CAPACITY,1_000_000)

    def test_balanced_workers(self):
        caps=worker_capacities()
        self.assertEqual(set(caps),set(WORKER_TRIGGER_IDS))
        self.assertEqual(sum(caps.values()),1_000_000)
        self.assertLessEqual(max(caps.values())-min(caps.values()),1)
        self.assertEqual(capacity_manifest()["materialized_record_count"],0)

    def test_first_last_and_round_trip(self):
        first,last=resolve_ordinal(1),resolve_ordinal(1_000_000)
        self.assertEqual(first["logical_trigger_id"],"LT-0000000001")
        self.assertEqual(last["logical_trigger_id"],"LT-0001000000")
        self.assertEqual(resolve_address(first["master_trigger_id"],first["worker_local_index"]),1)
        self.assertEqual(resolve_address(last["master_trigger_id"],last["worker_local_index"]),1_000_000)

    def test_bounded_iterator(self):
        rows=list(iter_trigger_addresses(999_998,1_000_000))
        self.assertEqual(len(rows),3)
        self.assertEqual(rows[-1]["logical_trigger_id"],"LT-0001000000")

    def test_invalid_ordinals(self):
        for value in (0,1_000_001,True,1.5):
            with self.subTest(value=value),self.assertRaises(ValueError): resolve_ordinal(value)

    def test_coordinator_has_no_capacity(self):
        manifest=capacity_manifest()
        self.assertEqual(manifest["coordinator"]["trigger_id"],"MT-00")
        self.assertEqual(manifest["coordinator"]["worker_capacity"],0)
        self.assertEqual(len(manifest["workers"]),19)
        self.assertFalse(manifest["execution_policy"]["dispatch_enabled"])

if __name__=="__main__": unittest.main()
