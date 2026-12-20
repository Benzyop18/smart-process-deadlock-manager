import unittest

from core.disk import DiskManager


class DiskSchedulingTests(unittest.TestCase):
    def test_current_track_requires_no_travel(self):
        disk = DiskManager()
        for schedule in (disk.calculate_scan, disk.calculate_cscan):
            for direction in ("Left", "Right"):
                with self.subTest(algorithm=schedule.__name__, direction=direction):
                    result = schedule([50, 50], 50, direction)
                    self.assertEqual(result["sequence"], [50, 50, 50])
                    self.assertEqual(result["seek_count"], 0)

    def test_current_track_precedes_left_sweep(self):
        disk = DiskManager()
        for schedule in (disk.calculate_scan, disk.calculate_cscan):
            result = schedule([10, 50, 25], 50, "Left")
            self.assertEqual(result["sequence"], [50, 50, 25, 10])
            self.assertEqual(result["seek_count"], 40)

    def test_wrap_arrival_serves_one_boundary_request(self):
        disk = DiskManager(max_tracks=100)
        for direction, start, edge, landing in (
            ("Right", 40, 99, 0),
            ("Left", 59, 0, 99),
        ):
            for count in (1, 2):
                with self.subTest(direction=direction, count=count):
                    requests = [landing] * count
                    result = disk.calculate_cscan(requests, start, direction)
                    self.assertEqual(result["sequence"], [start, edge] + requests)
                    self.assertEqual(result["seek_count"], 158)
