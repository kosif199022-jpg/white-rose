"""اختبارات تشغيل المهام مع إعادة المحاولة (white_rose.job_retry)."""
import json
import os
import tempfile
import unittest

from white_rose import job_retry


def flaky(fail_times):
    """دالة تركيبية تفشل ``fail_times`` مرات ثم تنجح."""
    state = {"calls": 0}

    def run():
        state["calls"] += 1
        if state["calls"] <= fail_times:
            raise RuntimeError("فشل تركيبي في المحاولة %d"
                               % state["calls"])
        return "done"

    run.calls = lambda: state["calls"]
    return run


class FlakyStepTests(unittest.TestCase):
    def test_flaky_step_succeeds_on_second_attempt(self):
        fn = flaky(1)
        plan = job_retry.job_retry_plan(
            [{"name": "render", "func": fn, "max_attempts": 3}])
        run = job_retry.run_job(plan, sleep=lambda s: None)
        self.assertTrue(run["ok"])
        self.assertEqual(run["attempts"], {"render": 2})
        self.assertEqual(fn.calls(), 2)
        self.assertEqual(run["completed"], ["render"])
        self.assertIsNone(run["failed_step"])

    def test_delay_is_waited_between_attempts_only(self):
        waits = []
        fn = flaky(2)
        plan = job_retry.job_retry_plan(
            [{"name": "render", "func": fn, "max_attempts": 3,
              "delay_s": 0.5}])
        job_retry.run_job(plan, sleep=waits.append)
        self.assertEqual(waits, [0.5, 0.5])
        self.assertEqual(fn.calls(), 3)

    def test_no_delay_after_final_failure(self):
        waits = []
        plan = job_retry.job_retry_plan(
            [{"name": "render",
              "func": flaky(99), "max_attempts": 2, "delay_s": 1.0}])
        run = job_retry.run_job(plan, sleep=waits.append)
        self.assertFalse(run["ok"])
        self.assertEqual(waits, [1.0])


class PermanentFailureTests(unittest.TestCase):
    def test_permanent_failure_stops_after_limit(self):
        later = flaky(0)
        plan = job_retry.job_retry_plan([
            {"name": "render", "func": flaky(99), "max_attempts": 2},
            {"name": "package", "func": later, "max_attempts": 1},
        ])
        run = job_retry.run_job(plan, sleep=lambda s: None)
        self.assertFalse(run["ok"])
        self.assertEqual(run["failed_step"], "render")
        self.assertEqual(run["attempts"], {"render": 2})
        self.assertEqual(run["completed"], [])
        self.assertIn("RuntimeError", run["error"])
        self.assertEqual(later.calls(), 0)

    def test_report_and_text_describe_failure(self):
        plan = job_retry.job_retry_plan([
            {"name": "render", "func": flaky(99), "max_attempts": 2},
        ])
        run = job_retry.run_job(plan, sleep=lambda s: None)
        report = job_retry.job_retry_report(plan, run)
        self.assertEqual(report["capability"], "render.job_retry")
        self.assertEqual(report["status"], "failed")
        self.assertFalse(report["ok"])
        self.assertEqual(report["failed_step"], "render")
        self.assertIn("فشلت عند 'render' بعد 2 محاولة",
                      report["text"])


class CheckpointTests(unittest.TestCase):
    def test_checkpoint_written_after_each_success(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "job.json")
            plan = job_retry.job_retry_plan([
                {"name": "a", "func": flaky(0)},
                {"name": "b", "func": flaky(0)},
            ], checkpoint_path=path)
            run = job_retry.run_job(plan, sleep=lambda s: None)
            self.assertTrue(run["ok"])
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
            self.assertEqual(data["kind"],
                             job_retry.CHECKPOINT_KIND)
            self.assertEqual(data["completed"], ["a", "b"])
            self.assertEqual(data["attempts"], {"a": 1, "b": 1})

    def test_resume_skips_completed_steps(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "job.json")
            first = flaky(0)
            plan = job_retry.job_retry_plan([
                {"name": "a", "func": first},
                {"name": "b", "func": flaky(99), "max_attempts": 1},
            ], checkpoint_path=path)
            run = job_retry.run_job(plan, sleep=lambda s: None)
            self.assertFalse(run["ok"])
            self.assertEqual(first.calls(), 1)
            # استئناف بدالة جديدة للخطوة الفاشلة فقط.
            second = flaky(0)
            plan2 = job_retry.job_retry_plan([
                {"name": "a", "func": flaky(0)},
                {"name": "b", "func": second},
            ], checkpoint_path=path)
            self.assertEqual(plan2["completed"], ["a"])
            run2 = job_retry.run_job(plan2, sleep=lambda s: None)
            self.assertTrue(run2["ok"])
            self.assertEqual(run2["attempts"], {"a": 0, "b": 1})
            self.assertEqual(run2["log"][0]["status"], "skipped")
            self.assertEqual(second.calls(), 1)

    def test_checkpoint_with_unknown_step_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "job.json")
            with open(path, "w", encoding="utf-8") as fh:
                json.dump({"kind": job_retry.CHECKPOINT_KIND,
                           "completed": ["ghost"],
                           "attempts": {}}, fh)
            with self.assertRaises(ValueError):
                job_retry.job_retry_plan(
                    [{"name": "a", "func": flaky(0)}],
                    checkpoint_path=path)

    def test_missing_checkpoint_file_starts_fresh(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "no-such.json")
            plan = job_retry.job_retry_plan(
                [{"name": "a", "func": flaky(0)}],
                checkpoint_path=path)
            self.assertEqual(plan["completed"], [])


class PlanCheckTests(unittest.TestCase):
    def test_empty_steps_rejected(self):
        with self.assertRaises(ValueError):
            job_retry.job_retry_plan([])

    def test_duplicate_names_rejected(self):
        with self.assertRaises(ValueError):
            job_retry.job_retry_plan([
                {"name": "a", "func": flaky(0)},
                {"name": "a", "func": flaky(0)},
            ])

    def test_zero_max_attempts_rejected(self):
        with self.assertRaises(ValueError):
            job_retry.job_retry_plan(
                [{"name": "a", "func": flaky(0), "max_attempts": 0}])

    def test_negative_delay_rejected(self):
        with self.assertRaises(ValueError):
            job_retry.job_retry_plan(
                [{"name": "a", "func": flaky(0), "delay_s": -1}])

    def test_non_callable_rejected(self):
        with self.assertRaises(ValueError):
            job_retry.job_retry_plan(
                [{"name": "a", "func": "not-a-function"}])

    def test_check_flags_completed_step_as_warning(self):
        plan = job_retry.job_retry_plan(
            [{"name": "a", "func": flaky(0)}])
        plan["completed"] = ["a"]
        check = job_retry.job_retry_check(plan)
        self.assertTrue(check["ok"])
        self.assertEqual(check["warnings"], 1)
        self.assertEqual(check["findings"][0]["code"],
                         "checkpoint-error")

    def test_run_refuses_plan_without_callable(self):
        plan = job_retry.job_retry_plan(
            [{"name": "a", "func": flaky(0)}])
        plan["funcs"]["a"] = None
        with self.assertRaises(ValueError):
            job_retry.run_job(plan, sleep=lambda s: None)


class HandlerTests(unittest.TestCase):
    def test_handler_plans_and_checks_from_json(self):
        result = job_retry.HANDLERS["render.job_retry"](
            {"steps": [{"name": "render", "max_attempts": 2,
                        "delay_s": 0.5},
                       {"name": "package"}]})
        self.assertEqual(result["capability"], "render.job_retry")
        self.assertEqual(result["status"], "planned")
        self.assertTrue(result["ok"])
        self.assertEqual([s["name"] for s in result["steps"]],
                         ["render", "package"])
        self.assertEqual(result["steps"][1]["max_attempts"], 3)

    def test_handler_bad_payload_rejected(self):
        with self.assertRaises(ValueError):
            job_retry.HANDLERS["render.job_retry"]({})
        with self.assertRaises(ValueError):
            job_retry.HANDLERS["render.job_retry"](
                {"steps": [{"max_attempts": 2}]})
        with self.assertRaises(ValueError):
            job_retry.HANDLERS["render.job_retry"](
                {"steps": "render"})

    def test_info_names_capability(self):
        self.assertIn("render.job_retry", job_retry.INFO)
        purpose, inputs = job_retry.INFO["render.job_retry"]
        self.assertIn("تصيير", purpose)
        self.assertEqual(inputs, "steps")


if __name__ == "__main__":
    unittest.main()
