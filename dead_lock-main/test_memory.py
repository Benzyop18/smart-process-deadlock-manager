import unittest

from core.memory import MemoryManager, parse_memory_inputs


class BuddyPoolTests(unittest.TestCase):
    def test_oversized_request_cannot_use_padding(self):
        manager = MemoryManager()
        manager.allocate_buddy_system([{"pid": "p", "size": 900}], 768)
        self.assertEqual(manager.total_free_space(), 768)
        self.assertFalse(any(block["allocated"] for block in manager.blocks))

    def test_all_capacity_remains_usable_after_splitting(self):
        manager = MemoryManager()
        requests = [{"pid": i, "size": n} for i, n in enumerate([128, 512, 128])]
        manager.allocate_buddy_system(requests, 768)
        self.assertEqual(manager.total_free_space(), 0)
        layout = [(b["address"], b["size"]) for b in manager.blocks]
        self.assertEqual(layout, [(0, 512), (512, 128), (640, 128)])


class MemoryInputTests(unittest.TestCase):
    def test_spaces_and_order(self):
        blocks, requests = parse_memory_inputs(" 64, 128", "a:16, b : 32")
        self.assertEqual(blocks, [64, 128])
        self.assertEqual(requests, [{"pid": "a", "size": 16}, {"pid": "b", "size": 32}])

    def test_bad_partition_is_not_skipped(self):
        for value in ("", "0", "-1", "abc"):
            with self.assertRaisesRegex(ValueError, "Partition 2"):
                parse_memory_inputs(f"64,{value},128", "p:1")

    def test_bad_request_is_not_skipped(self):
        for entry in ("", "p", ":4", "p:0", "p:-1", "p:1:2"):
            with self.assertRaisesRegex(ValueError, "Request 2"):
                parse_memory_inputs("64", f"a:1,{entry},b:2")
