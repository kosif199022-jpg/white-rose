import unittest

from white_rose import frame_clearance


def sample():
    return {
        "fps": 24, "first_frame": 10, "frame_count": 5,
        "spheres": {"eye": 0.25, "shell": 1},
        "checks": [{"id":"eye-shell","a":"eye","b":"shell","min_gap":0.05}],
        "frames": [
            {"frame":10,"positions":{"eye":[1.5,0,0],"shell":[0,0,0]}},
            {"frame":11,"positions":{"eye":[1.2,0,0],"shell":[0,0,0]}},
            {"frame":12,"positions":{"eye":[2.0,0,0],"shell":[0.8,0,0]}},
            {"frame":13,"positions":{"eye":[1.4,0,0],"shell":[0,0,0]}},
            {"frame":14,"positions":{"eye":[0,0,1.28],"shell":[0,0,0]}},
        ],
    }


class FrameClearanceTests(unittest.TestCase):
    def test_reports_inclusive_ranges_minimum_and_actual_overlap(self):
        report = frame_clearance.audit(sample())
        self.assertFalse(report["passed"])
        self.assertEqual(report["frames_checked"], 5)
        self.assertEqual(report["checks"][0]["failed_ranges"], [[11, 12], [14, 14]])
        self.assertEqual(report["checks"][0]["overlap_ranges"], [[11, 12]])
        self.assertEqual(report["checks"][0]["worst_frame"], 11)
        self.assertAlmostEqual(report["checks"][0]["min_measured_gap"], -0.05)

    def test_tangent_is_valid_at_zero_clearance(self):
        job = sample()
        job["checks"][0]["min_gap"] = 0
        job["frames"] = [{"frame":10,"positions":{"eye":[1.25,0,0],"shell":[0,0,0]}}]
        job["frame_count"] = 1
        report = frame_clearance.audit(job)
        self.assertTrue(report["passed"])
        self.assertEqual(report["checks"][0]["overlap_ranges"], [])

    def test_missing_samples_and_non_finite_positions_do_not_pass(self):
        job = sample()
        del job["frames"][1]
        job["frame_count"] = 4
        with self.assertRaisesRegex(ValueError, "contiguous"):
            frame_clearance.audit(job)
        job = sample()
        del job["frames"][2]["positions"]["shell"]
        with self.assertRaisesRegex(ValueError, "positions"):
            frame_clearance.audit(job)
        job = sample()
        job["frames"][2]["positions"]["shell"][0] = float("nan")
        with self.assertRaisesRegex(ValueError, "finite"):
            frame_clearance.audit(job)


    def test_actual_sampled_subframes_report_fractional_ranges(self):
        job = sample()
        job.update(first_frame=1, frame_count=2, steps_per_frame=4)
        job["frames"] = [
            {"frame": 1 + i // 4, "substep": i % 4,
             "positions": {"eye": [x, 0, 0], "shell": [0, 0, 0]}}
            for i, x in enumerate([-2, -1, 0, 1, 2])
        ]
        report = frame_clearance.audit(job)
        self.assertFalse(report["passed"])
        self.assertEqual(report["frames_checked"], 2)
        self.assertEqual(report["samples_checked"], 5)
        self.assertEqual(report["checks"][0]["overlap_ranges"], [[1.25, 1.75]])
        self.assertEqual(report["checks"][0]["worst_frame"], 1.5)

    def test_subframe_requires_exact_complete_timeline(self):
        job = sample()
        job["steps_per_frame"] = 4
        with self.assertRaisesRegex(ValueError, "no missing samples"):
            frame_clearance.audit(job)
        job["steps_per_frame"] = True
        with self.assertRaisesRegex(ValueError, "steps_per_frame"):
            frame_clearance.audit(job)

        job = sample()
        job.update(first_frame=1, frame_count=2, steps_per_frame=2)
        job["frames"] = [
            {"frame": frame, "substep": 0,
             "positions": {"eye": [2, 0, 0], "shell": [0, 0, 0]}}
            for frame in (1, 1, 2)
        ]
        with self.assertRaisesRegex(ValueError, "subframe samples"):
            frame_clearance.audit(job)
