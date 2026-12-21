import unittest

from algorithms import (
    simulate_clock,
    simulate_fifo,
    simulate_lru,
    simulate_opt,
)
from utils.statistics import summarize


class PageReplacementTests(unittest.TestCase):
    def test_classic_reference_string_fault_counts(self) -> None:
        pages = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
        self.assertEqual(summarize(simulate_fifo(pages, 3))["faults"], 9)
        self.assertEqual(summarize(simulate_lru(pages, 3))["faults"], 10)
        self.assertEqual(summarize(simulate_opt(pages, 3))["faults"], 7)
        self.assertEqual(summarize(simulate_clock(pages, 3))["faults"], 9)

    def test_hits_do_not_change_fifo_order(self) -> None:
        steps = simulate_fifo([1, 2, 1, 3], 2)
        self.assertEqual(steps[2].frames, (1, 2))
        self.assertFalse(steps[2].page_fault)
        self.assertEqual(steps[3].frames, (3, 2))
        self.assertEqual(steps[3].evicted_page, 1)

    def test_single_frame(self) -> None:
        steps = simulate_lru([4, 4, 5], 1)
        self.assertEqual([step.page_fault for step in steps], [True, False, True])
        self.assertEqual(steps[-1].evicted_page, 4)

    def test_more_frames_than_distinct_pages(self) -> None:
        for simulator in (simulate_fifo, simulate_lru, simulate_opt, simulate_clock):
            steps = simulator([2, 2, 1, 2, 1], 3)
            self.assertEqual(summarize(steps)["faults"], 2)
            self.assertEqual(summarize(steps)["replacements"], 0)

    def test_fifo_belady_anomaly(self) -> None:
        pages = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
        faults_with_three = summarize(simulate_fifo(pages, 3))["faults"]
        faults_with_four = summarize(simulate_fifo(pages, 4))["faults"]
        self.assertGreater(faults_with_four, faults_with_three)

    def test_rejects_empty_sequence_and_invalid_capacity(self) -> None:
        for simulator in (simulate_fifo, simulate_lru, simulate_opt, simulate_clock):
            with self.subTest(simulator=simulator.__name__):
                with self.assertRaises(ValueError):
                    simulator([], 3)
                with self.assertRaises(ValueError):
                    simulator([1], 0)
                with self.assertRaises(ValueError):
                    simulator([-1], 1)

    def test_statistics_partition_references_and_replacements(self) -> None:
        summary = summarize(simulate_fifo([1, 2, 1, 3], 2))
        self.assertEqual(summary["faults"] + summary["hits"], 4)
        self.assertEqual(summary["replacements"], 1)
        self.assertAlmostEqual(summary["fault_rate"] + summary["hit_rate"], 100)


if __name__ == "__main__":
    unittest.main()
