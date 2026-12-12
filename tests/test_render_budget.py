import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from white_rose.render_budget import main, plan_render_budget


def fixture():
    profile = "cpu/cycles/1080p/32-samples"
    return {"budget_ms": 83, "overhead_ms": 3, "profile": profile,
            "shots": [{"id": "لقطة", "first": 1, "last": 5,
                       "samples": [{"frame": f, "ms": ms, "profile": profile}
                                   for f, ms in [(1, 5), (3, 13), (5, 8)]]}]}


class RenderBudgetTests(TestCase):
    def test_uses_slowest_sample_rounded_up_and_all_frames(self):
        job = fixture()
        first = job["shots"][0]
        second = dict(first, id="single", last=1, samples=first["samples"][:1])
        job["shots"].append(second)
        report = plan_render_budget(job)
        self.assertEqual(report["estimated_ms"], 3 + 5 * 17 + 7)
        self.assertFalse(report["fits_budget"])
        self.assertTrue(report["estimate_only"])

    def test_rejects_incomplete_and_different_profile_samples(self):
        job = fixture()
        job["shots"][0]["samples"][1]["frame"] = 2
        with self.assertRaisesRegex(ValueError, "first, middle and last"):
            plan_render_budget(job)
        job["shots"][0]["samples"][1]["profile"] = "preview"
        with self.assertRaisesRegex(ValueError, "render profile"):
            plan_render_budget(job)

    def test_cli_emits_report_even_over_budget_without_overwrite(self):
        job = fixture()
        with TemporaryDirectory() as tmp:
            source, output = Path(tmp) / "job.json", Path(tmp) / "report.json"
            source.write_text(json.dumps(job), encoding="utf-8")
            self.assertEqual(main([str(source), str(output)]), 1)
            report = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(report["remaining_budget_ms"], -5)
            self.assertEqual(report["shots"][0]["id"], "لقطة")
            job["budget_ms"] = 88
            self.assertTrue(plan_render_budget(job)["fits_budget"])
