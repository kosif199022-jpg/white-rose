import unittest

from white_rose.contact_track import audit


def scene():
    return {"first_frame": 12, "tracks": {
        "hand": [[100, 90], [119, 89], [138, 87], [160, 84], [180, 80], [200, 73]],
        "prop": [[84, 90], [122, 92], [141, 90], [163, 87], [183, 83], [400, 62]]},
        "checks": [{"id": "grip", "anchor": "hand", "follower": "prop",
                    "start": 13, "end": 17, "offset": [3, 3], "tolerance": .5}]}


class ContactTrackTests(unittest.TestCase):
    def test_tracks_may_move_together(self):
        report = audit(scene())
        self.assertTrue(report["passed"])
        self.assertEqual(report["checks"][0]["max_error"], 0)
        self.assertEqual(report["checks"][0]["checked_frames"], 4)

    def test_contiguous_slips_and_missing_data_are_distinct(self):
        job = scene()
        job["tracks"]["prop"][2][0] += .6
        job["tracks"]["prop"][3][0] += .8
        job["tracks"]["prop"][4] = None
        report = audit(job)
        self.assertFalse(report["passed"])
        self.assertEqual(report["checks"][0]["slip_ranges"], [[14, 15]])
        self.assertEqual(report["checks"][0]["missing_ranges"], [[16, 16]])
        self.assertEqual(report["checks"][0]["worst_frame"], 15)

    def test_invalid_numeric_and_empty_window_are_rejected(self):
        for value in (float("nan"), True):
            job = scene()
            job["tracks"]["hand"][1][0] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                audit(job)
        job = scene()
        job["checks"][0]["end"] = 13
        with self.assertRaises(ValueError):
            audit(job)

    def test_rotation_does_not_create_sliding(self):
        job = self.rotating()
        self.assertTrue(audit(job)["passed"])
        del job["checks"][0]["direction"]
        self.assertFalse(audit(job)["passed"])

    def test_degenerate_direction_and_slip_are_distinct(self):
        job = self.rotating()
        job["tracks"]["knuckle"][2] = job["tracks"]["hand"][2]
        job["tracks"]["prop"][3][0] += 3
        row = audit(job)["checks"][0]
        self.assertEqual(row["missing_ranges"], [[14, 14]])
        self.assertEqual(row["slip_ranges"], [[15, 15]])
        self.assertEqual(row["checked_frames"], 3)
        self.assertEqual(row["offset_space"], "anchor_local")

    def test_direction_must_be_a_distinct_existing_track(self):
        for direction in (None, [], "hand", "prop", "unknown"):
            job = self.rotating()
            job["checks"][0]["direction"] = direction
            with self.subTest(direction=direction), self.assertRaises(ValueError):
                audit(job)

    @staticmethod
    def rotating():
        job = scene()
        job["tracks"]["knuckle"] = [None, [129, 89], [138, 107],
                                     [130, 84], [180, 40], None]
        job["tracks"]["prop"][1:5] = [[123, 92], [135, 91], [156, 81], [183, 76]]
        job["checks"][0].update(offset=[4, 3], direction="knuckle")
        return job
