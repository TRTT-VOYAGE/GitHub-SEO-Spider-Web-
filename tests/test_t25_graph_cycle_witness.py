import unittest

from control_plane.t25.graph_cycle_witness import find_graph_cycle_witness


class GraphCycleWitnessTests(unittest.TestCase):
    def test_finds_a_closed_cycle_witness(self):
        witness = find_graph_cycle_witness(
            {
                "nodes": ["A", "B"],
                "edges": [
                    {"source": "A", "target": "B"},
                    {"source": "B", "target": "A"},
                ],
            }
        )
        self.assertIsNotNone(witness)
        self.assertEqual(witness[0], witness[-1])
        self.assertEqual(set(witness), {"A", "B"})

    def test_acyclic_graph_returns_none(self):
        self.assertIsNone(
            find_graph_cycle_witness(
                {
                    "nodes": ["A", "B"],
                    "edges": [{"source": "A", "target": "B"}],
                }
            )
        )

    def test_unknown_endpoint_is_rejected(self):
        with self.assertRaises(ValueError):
            find_graph_cycle_witness(
                {
                    "nodes": ["A"],
                    "edges": [{"source": "A", "target": "Z"}],
                }
            )


if __name__ == "__main__":
    unittest.main()
