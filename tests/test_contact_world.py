import unittest
from white_rose.contact_track import audit


class WorldContactTests(unittest.TestCase):
    def job(self):
        return {
            "space": "world", "first_frame": 20,
            "tracks": {"grip": [[1, 2, 3], [7, 8, 9], [8, 9, 10], [9, 10, 11]],
                       "prop": [[1, 2, 3], [7, 8, 9.25], [8, 9, 10.25], None]},
            "checks": [{"id": "grip", "anchor": "grip", "follower": "prop",
                        "start": 20, "end": 24, "tolerance": 0.1}],
        }

    def test_depth_slip_is_detected_with_identical_xy(self):
        result = audit(self.job())
        self.assertEqual(result["units"], "blender_units")
        self.assertFalse(result["passed"])
        item = result["checks"][0]
        self.assertEqual(item["slip_ranges"], [[21, 22]])
        self.assertEqual(item["missing_ranges"], [[23, 23]])
        self.assertEqual(item["max_error"], 0.25)

    def test_paired_offset_is_measured_in_world_coordinates(self):
        job = self.job()
        job["checks"][0].update(start=21, end=23, offset=[0, 0, 0.25], tolerance=0)
        self.assertTrue(audit(job)["passed"])

    def test_rejects_direction_in_world_space(self):
        job = self.job()
        job["tracks"]["direction"] = list(job["tracks"]["prop"])
        job["checks"][0]["direction"] = "direction"
        with self.assertRaisesRegex(ValueError, "third marker.*2D"):
            audit(job)

    def test_rejects_ambiguous_space(self):
        job = self.job()
        job["space"] = "camera"
        with self.assertRaisesRegex(ValueError, "coordinate space"):
            audit(job)


if __name__ == "__main__":
    unittest.main()
