"""Kiểm tra nhanh bộ lọc landmark và nhận diện đòn đánh, không cần webcam."""
import statistics
import unittest
from types import SimpleNamespace

from tracker import GestureTracker, LandmarkSmoother, OneEuroFilter


def make_pose(dx=0.0, left_wrist_y=0.52):
    points = [
        SimpleNamespace(x=0.5 + dx, y=0.5, z=0.0, visibility=0.95, presence=0.95)
        for _ in range(33)
    ]

    def set_point(index, x, y):
        points[index] = SimpleNamespace(
            x=x + dx, y=y, z=0.0, visibility=0.95, presence=0.95
        )

    set_point(0, 0.50, 0.20)
    set_point(11, 0.45, 0.35)
    set_point(12, 0.55, 0.35)
    set_point(13, 0.41, 0.42)
    set_point(14, 0.59, 0.42)
    set_point(15, 0.40, left_wrist_y)
    set_point(16, 0.60, 0.52)
    set_point(23, 0.46, 0.63)
    set_point(24, 0.54, 0.63)
    set_point(25, 0.46, 0.76)
    set_point(26, 0.54, 0.76)
    set_point(27, 0.45, 0.90)
    set_point(28, 0.55, 0.90)
    return points


class TrackingTests(unittest.TestCase):
    def test_one_euro_filter_reduces_stationary_jitter(self):
        filt = OneEuroFilter()
        raw, filtered = [], []
        for index in range(120):
            timestamp = index / 30.0
            value = 0.5 + (0.004 if index % 2 else -0.004)
            raw.append(value)
            filtered.append(filt.filter(value, timestamp))
        self.assertLess(
            statistics.pstdev(filtered[10:]),
            statistics.pstdev(raw[10:]),
        )

    def test_smoother_keeps_33_landmarks(self):
        smoother = LandmarkSmoother()
        points = smoother.process(make_pose(), 1.0)
        self.assertEqual(len(points), 33)
        self.assertAlmostEqual(points[11].x, 0.45)
        self.assertGreater(points[11].visibility, 0.9)

    def test_punch_works_while_player_is_moving(self):
        tracker = GestureTracker()
        for index in range(75):
            timestamp = index / 30.0
            walking_offset = min(0.12, max(0.0, (index - 30) * 0.002))
            wrist_y = 0.28 if 42 <= index <= 49 else 0.52
            landmarks = tracker.smooth_landmarks(
                make_pose(walking_offset, wrist_y), timestamp
            )
            tracker.update(landmarks, timestamp)
        snapshot = tracker.snapshot()
        self.assertTrue(snapshot["is_moving"])
        self.assertGreaterEqual(snapshot["punches"], 1)


if __name__ == "__main__":
    unittest.main()
