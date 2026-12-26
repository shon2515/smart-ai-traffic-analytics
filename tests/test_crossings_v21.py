import unittest

from src.counter import ObjectCounter


def track(x, y, identity=1):
    return dict(track_id=identity, center=(x, y), class_name="Car", confidence=0.9)


class CrossingTests(unittest.TestCase):
    def setUp(self):
        self.counter = ObjectCounter(line_position=100, orientation="horizontal", margin=8)

    def feed(self, *points):
        for time, obj in enumerate(points):
            self.counter.update([obj], float(time))
        return [e["direction"] for e in self.counter.get_events()]

    def test_first_observation(self):
        self.assertEqual(self.feed(track(30, 130)), [])

    def test_margin_and_repeat_frames(self):
        self.assertEqual(self.feed(*(track(30, y) for y in (75, 92, 106, 98, 108, 120, 130))), ["IN"])

    def test_return_crossing(self):
        self.assertEqual(self.feed(track(40, 140), track(40, 70), track(40, 130)), ["OUT", "IN"])
        self.assertEqual(self.counter.get_total(), 2)

    def test_distinct_ids(self):
        self.assertEqual(self.feed(track(20, 50, 1), track(20, 150, 2)), [])

    def test_vertical(self):
        self.counter = ObjectCounter(line_position=100, orientation="vertical", margin=8)
        self.assertEqual(self.feed(track(70, 120), track(125, 120), track(60, 120)), ["IN", "OUT"])


if __name__ == "__main__":
    unittest.main()
