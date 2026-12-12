"""اختبارات بوابة film.inklayer (طبقة حبر مشتركة).

ضربات إثبات القلم الحي نفسها (فانوس: 3 بشرية + 3
وكيل)؛ قاموس التقرير وهاشاته معاد إنتاجها حرفيًا:
الجيدة sha 0ff25065… والتحذيرية ff55b04f…
والسيئة خطآن بنفس الأكواد والرسائل والحقائق،
وقاموس الطبقة مطابق.
"""
import hashlib
import json
import unittest

from white_rose import core, inklayer

PEN_GOOD_SHA = ("0ff25065d73c10ddc7dbc122ff6d1fc2eb54d01"
                "26bb7e0144af94adac172f70e")
PEN_WARN_SHA = ("ff55b04fa7bb83d70e8ca63ea2060bd647b0a9c"
                "2702bd69a7e52879b60964b4f")


def existing():
    return [
        {"id": "human-top", "author": "human",
         "points": [[380, 220, 0.8], [580, 220, 0.85],
                    [620, 300, 0.8]], "width": 4},
        {"id": "human-body", "author": "human",
         "points": [[340, 300, 0.8], [340, 760, 0.75],
                    [620, 760, 0.8], [620, 300, 0.8]],
         "width": 4},
        {"id": "human-base", "author": "human",
         "points": [[380, 760, 0.7], [580, 760, 0.7],
                    [560, 840, 0.7], [400, 840, 0.7]],
         "width": 4},
    ]


def agent(warn=False):
    strokes = [
        {"id": "agent-flame", "author": "agent",
         "points": [[480, 640, 0.6], [440, 520, 0.75],
                    [480, 420, 0.9], [520, 520, 0.75],
                    [480, 640, 0.6]], "width": 3},
        {"id": "agent-ray-l", "author": "agent",
         "points": [[300, 480, 0.5], [200, 440, 0.4]],
         "width": 3},
        {"id": "agent-ray-r", "author": "agent",
         "points": [[660, 480, 0.5], [760, 440, 0.4]],
         "width": 3},
    ]
    if warn:
        strokes[1] = {"id": "agent-ray-l",
                      "author": "agent",
                      "points": [[300, 480], [200, 440]],
                      "width": 3}
    return strokes


def bundle(agent_in=None, rendered=None, **over):
    out = {"film": {"name": "lantern-ink"},
           "licence": "MIT", "existing": existing(),
           "agent_strokes": agent() if agent_in is None
           else agent_in,
           "canvas": [960, 1080], "snapshot": True,
           "live_bridge": True, "status": "completed",
           "accepted": []}
    out.update(over)
    if rendered is None:
        try:
            rendered = inklayer.inklayer_compile(
                out["existing"], out["agent_strokes"],
                canvas=out["canvas"],
                snapshot=out["snapshot"],
                live_bridge=out["live_bridge"])
        except ValueError:
            rendered = {"stale": True}
    out["rendered"] = rendered
    return out


def report(**kw):
    return inklayer.inklayer_report(
        inklayer.inklayer_plan(bundle(**kw)))


def codes(result):
    return {f["code"] for f in result["findings"]}


class InklayerCompileTests(unittest.TestCase):
    def test_pen_facts(self):
        r = inklayer.inklayer_compile(
            existing(), agent(), canvas=[960, 1080])
        self.assertEqual(
            (r["existing_count"], r["human_count"],
             r["agent_count"], r["merged_count"]),
            (3, 3, 3, 6))
        self.assertTrue(r["human_preserved"])
        self.assertEqual(r["ctrl_z_steps"], 3)
        self.assertIs(r["host_embedded"], False)
        self.assertEqual(r["sha256"], PEN_GOOD_SHA)
        self.assertEqual(
            [u["stroke_id"] for u in r["undo_receipt"]],
            ["agent-ray-r", "agent-ray-l", "agent-flame"])

    def test_human_byte_identical_and_first(self):
        r = inklayer.inklayer_compile(
            existing(), agent(), canvas=[960, 1080])
        self.assertEqual([st["id"] for st in r["strokes"]], [
            "human-top", "human-body", "human-base",
            "agent-flame", "agent-ray-l", "agent-ray-r"])
        self.assertEqual(r["human_sha256"],
                         r["snapshot_sha256"])

    def test_add_only_raises(self):
        bad = agent()
        bad[0] = dict(bad[0], id="human-body")
        with self.assertRaisesRegex(ValueError, "add-only"):
            inklayer.inklayer_compile(
                existing(), bad, canvas=[960, 1080])
        dup = agent()
        dup[1] = dict(dup[1], id="agent-flame")
        with self.assertRaisesRegex(ValueError, "add-only"):
            inklayer.inklayer_compile(
                existing(), dup, canvas=[960, 1080])

    def test_snapshot_required(self):
        with self.assertRaisesRegex(ValueError, "snapshot"):
            inklayer.inklayer_compile(
                existing(), agent(), canvas=[960, 1080],
                snapshot=False)

    def test_rollback_and_undo(self):
        r = inklayer.inklayer_compile(
            existing(), agent(), canvas=[960, 1080])
        restored = inklayer.inklayer_rollback(r)
        self.assertEqual([st["id"] for st in restored], [
            "human-top", "human-body", "human-base"])
        undone = inklayer.inklayer_undo(r, steps=2)
        self.assertEqual(undone["removed_ids"],
                         ["agent-ray-l", "agent-ray-r"])
        self.assertTrue(undone["human_preserved"])
        with self.assertRaises(ValueError):
            inklayer.inklayer_undo(r, steps=4)

    def test_bad_strokes_raise(self):
        outside = agent()
        outside[0] = dict(
            outside[0],
            points=[[2000, 10, 0.5], [10, 10, 0.5]])
        with self.assertRaisesRegex(ValueError, "outside"):
            inklayer.inklayer_compile(
                existing(), outside, canvas=[960, 1080])
        with self.assertRaisesRegex(ValueError, "existing"):
            inklayer.inklayer_compile(
                [], agent(), canvas=[960, 1080])

    def test_png_sheet(self):
        png = inklayer.inklayer_png_bytes(
            existing(), agent(), canvas=[960, 1080])
        self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")


class InklayerGateTests(unittest.TestCase):
    def test_good_ships_pen(self):
        result = report()
        self.assertTrue(result["ok"])
        self.assertEqual(result["warnings"], 0)
        self.assertTrue(result["inklayer_ready"])
        self.assertTrue(result["inklayer_verified"])
        self.assertEqual(result["facts"]["sha256"],
                         PEN_GOOD_SHA)

    def test_bad_pen_exact(self):
        result = report(snapshot=False, licence="GPL-3.0")
        self.assertEqual(result["errors"], 2)
        self.assertEqual(codes(result), {
            "inklayer-licence", "inklayer-invalid-input"})
        self.assertEqual(result["facts"], {})

    def test_warn_pen_exact(self):
        result = report(agent_in=agent(warn=True),
                        live_bridge=False)
        self.assertTrue(result["ok"])
        self.assertEqual(result["warnings"], 2)
        self.assertEqual(codes(result), {
            "inklayer-pressure-missing",
            "inklayer-no-live-bridge"})
        self.assertEqual(result["facts"]["sha256"],
                         PEN_WARN_SHA)

    def test_licence_and_film(self):
        self.assertIn("inklayer-licence",
                      codes(report(licence="Apache-2.0")))
        self.assertIn("inklayer-film-undeclared",
                      codes(report(film={})))

    def test_rendered_mismatch(self):
        bad = bundle()
        bad["rendered"] = dict(bad["rendered"],
                               merged_count=99)
        result = inklayer.inklayer_report(
            inklayer.inklayer_plan(bad))
        self.assertEqual(codes(result),
                         {"inklayer-rendered-mismatch"})

    def test_status_failed_and_unknown(self):
        self.assertEqual(codes(report(status="failed")),
                         {"inklayer-output-failed"})
        self.assertEqual(codes(report(status="weird")),
                         {"inklayer-status-unknown"})

    def test_accepted_waives(self):
        result = report(
            live_bridge=False,
            accepted=[{"code": "inklayer-no-live-bridge",
                       "reason": "reviewed merged layer"}])
        self.assertEqual(result["findings"], [])
        self.assertEqual(result["waived"],
                         ["inklayer-no-live-bridge"])

    def test_accepted_needs_reason_and_real_code(self):
        result = report(
            live_bridge=False,
            accepted=[{"code": "inklayer-no-live-bridge"},
                      {"code": "inklayer-nope",
                       "reason": "x"}])
        self.assertIn("inklayer-accept-no-reason",
                      codes(result))
        self.assertIn("inklayer-accept-unknown-code",
                      codes(result))

    def test_coverage_six(self):
        cov = inklayer.inklayer_coverage()
        self.assertEqual((cov["total"], cov["enforced"]),
                         (6, 6))
        self.assertEqual(cov["guarantees"], [
            "declared", "read-all", "add-only",
            "preserved", "snapshot", "undo"])

    def test_plan_not_dict_and_check_kind(self):
        with self.assertRaises(ValueError):
            inklayer.inklayer_plan("nope")
        with self.assertRaises(ValueError):
            inklayer.inklayer_check({"kind": "egwhisper"})

    def test_check_rederives(self):
        plan = inklayer.inklayer_plan(
            bundle(licence="GPL-3.0"))
        plan["findings"] = []
        self.assertEqual(
            inklayer.inklayer_check(plan)["errors"], 1)


class InklayerRegistrationTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.inklayer", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 345)

    def test_measure_mode(self):
        payload = bundle()
        del payload["rendered"]
        out = core.HANDLERS["film.inklayer"](payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["inklayer_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_GOOD_SHA)

    def test_declared_mode(self):
        out = core.HANDLERS["film.inklayer"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"], "film.inklayer")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            core.HANDLERS["film.inklayer"]({"film": {}})

    def test_demo_file_hash(self):
        with open("examples/inklayer_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 190)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"],
            PEN_GOOD_SHA)
        self.assertEqual(
            demo["inklayer_warnings"]["facts"]["sha256"],
            PEN_WARN_SHA)
        self.assertEqual(demo["inklayer_failure"]["errors"], 2)


if __name__ == "__main__":
    unittest.main()
