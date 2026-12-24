import unittest

from core.virtual_memory import VirtualMemoryManager


class FrameCapacityTests(unittest.TestCase):
    def setUp(self):
        vm = VirtualMemoryManager()
        self.algorithms = (vm.calculate_fifo, vm.calculate_lru,
                           vm.calculate_optimal, vm.calculate_clock)

    def test_invalid_capacity_is_rejected_before_processing(self):
        for run in self.algorithms:
            for frames in (0, -1, 1.5, True):
                for pages in ([], [1]):
                    with self.subTest(algorithm=run.__name__, frames=frames, pages=pages):
                        with self.assertRaisesRegex(ValueError, "positive integer"):
                            run(pages, frames)

    def test_one_frame_allows_hits_and_evictions(self):
        for run in self.algorithms:
            with self.subTest(algorithm=run.__name__):
                result = run([1, 1, 2, 1], 1)
                self.assertEqual(result["hits"], 1)
                self.assertEqual(result["faults"], 3)

    def test_optimal_looks_past_repeated_pages(self):
        pages = [1, 2, 1, 3, 2, 1]
        result = VirtualMemoryManager().calculate_optimal(iter(pages), 2)
        self.assertEqual(result["steps"][3]["Frames"], [2, 3])
        self.assertEqual(result["hits"], 2)
        self.assertEqual(result["faults"], 4)
