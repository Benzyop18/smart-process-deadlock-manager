import unittest

from core.memory import MemoryManager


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
