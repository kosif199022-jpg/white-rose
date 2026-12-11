"""اختبارات بوابة film.cosprite (سجل كتابة تعاونية).

مشروع إثبات القلم الحي نفسه (فانوس 8×8: طبقة
إنسان + طبقة وكيل، 5 عمليات)؛ قاموس التقرير
وهاشاته معاد إنتاجها حرفيًا: الجيدة sha
e0d25078… والتحذيرية 599af799… والسيئة خطآن
بنفس الأكواد والرسائل والحقائق، وقاموس السجل
مطابق.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, cosprite

PEN_GOOD_SHA = ("e0d2507894f913fe2bec517c02e7ffb4bf6cf1"
                "deb13d868717c940b380641744")
PEN_WARN_SHA = ("599af799e615d9a135b5cc7d62e4b9a1e35c8"
                "dd9c65a6912ecae45258e76be4c")


def project():
    human = ["..GGGG..", ".G....G.", ".G....G.",
             ".G....G.", ".G....G.", ".G....G.",
             "..GGGG..", "........"]
    return {"width": 8, "height": 8,
            "palette": {"G": "#C9A227", "F": "#E4572E",
                        "Y": "#F2C14E"},
            "layers": [{"name": "outline",
                        "author": "human"},
                       {"name": "flame",
                        "author": "agent"}],
            "frames": [{"duration_ms": 120,
                        "cels": {"outline": human}}],
            "tags": [{"name": "idle", "from": 0, "to": 0}]}


def ops():
    return [
        {"op": "set_pixels", "name": "agent draws flame",
         "layer": "flame", "frame": 0,
         "pixels": [[3, 4, "F"], [4, 4, "F"], [3, 3, "Y"],
                    [4, 3, "F"], [3, 5, "F"], [4, 5, "F"]]},
        {"op": "add_frame",
         "name": "agent adds flicker frame",
         "after": 0, "duration_ms": 90},
        {"op": "set_pixels",
         "name": "agent shifts flame",
         "layer": "flame", "frame": 1,
         "pixels": [[3, 3, "."], [4, 2, "Y"]]},
        {"op": "set_tag", "name": "agent tags flicker",
         "tag": "idle", "from": 0, "to": 1},
        {"op": "set_duration",
         "name": "agent holds frame 0",
         "frame": 0, "duration_ms": 160},
    ]


def bundle(ops_in=None, rendered=None, **over):
    out = {"film": {"name": "lantern-sprite"},
           "licence": "MIT", "project": project(),
           "agent_ops": ops() if ops_in is None else ops_in,
           "live_review": True, "status": "completed",
           "accepted": []}
    out.update(over)
    if rendered is None:
        try:
            rendered = cosprite.cosprite_compile(
                out["project"], out["agent_ops"],
                live_review=out["live_review"])
        except ValueError:
            rendered = {"stale": True}
    out["rendered"] = rendered
    return out


def report(**kw):
    return cosprite.cosprite_report(
        cosprite.cosprite_plan(bundle(**kw)))


def codes(result):
    return {f["code"] for f in result["findings"]}


class CospriteCompileTests(unittest.TestCase):
    def test_pen_facts(self):
        r = cosprite.cosprite_compile(project(), ops())
        self.assertEqual(
            (r["layer_count"], r["human_layer_count"],
             r["frame_count"], r["tag_count"],
             r["op_count"], r["changed_pixels"],
             r["human_ink_pixels"], r["ctrl_z_steps"]),
            (2, 1, 2, 1, 5, 14, 18, 5))
        self.assertEqual(r["changed_ratio"], 0.7778)
        self.assertEqual(r["duration_ms_total"], 250.0)
        self.assertTrue(r["human_preserved"])
        self.assertIs(r["host_written"], False)
        self.assertEqual(r["sha256"], PEN_GOOD_SHA)
        self.assertEqual(
            [u["name"] for u in r["undo_receipt"]],
            ["agent holds frame 0", "agent tags flicker",
             "agent shifts flame",
             "agent adds flicker frame",
             "agent draws flame"])

    def test_journal_sha_chain(self):
        r = cosprite.cosprite_compile(project(), ops())
        self.assertEqual(r["journal"][0]["before_sha256"],
                         r["snapshot_sha256"])
        for prev, nxt in zip(r["journal"],
                             r["journal"][1:]):
            self.assertEqual(prev["after_sha256"],
                             nxt["before_sha256"])

    def test_human_and_locked_refused(self):
        bad = [{"op": "set_pixels", "layer": "outline",
                "frame": 0, "pixels": [[2, 0, "F"]]}]
        with self.assertRaisesRegex(ValueError,
                                    "never overwritten"):
            cosprite.cosprite_compile(project(), bad)
        locked = project()
        locked["layers"][1]["locked"] = True
        with self.assertRaisesRegex(ValueError, "refused"):
            cosprite.cosprite_compile(locked, ops()[:1])

    def test_rollback_and_undo(self):
        r = cosprite.cosprite_compile(project(), ops())
        restored = cosprite.cosprite_rollback(r)
        self.assertTrue(restored["snapshot_restored"])
        self.assertTrue(restored["human_preserved"])
        undone = cosprite.cosprite_undo(r, steps=2)
        self.assertEqual(undone["undone"],
                         ["agent holds frame 0",
                          "agent tags flicker"])
        self.assertEqual(undone["remaining_ops"], 3)
        self.assertTrue(undone["human_preserved"])
        with self.assertRaises(ValueError):
            cosprite.cosprite_undo(r, steps=6)

    def test_add_layer_and_new_tag_inverse(self):
        extra = [
            {"op": "add_layer", "name": "glow"},
            {"op": "set_pixels", "layer": "glow",
             "frame": 0, "pixels": [[0, 7, "Y"]]},
            {"op": "set_tag", "tag": "blink",
             "from": 0, "to": 0},
        ]
        r = cosprite.cosprite_compile(project(), extra)
        self.assertEqual((r["layer_count"],
                          r["tag_count"]), (3, 2))
        self.assertTrue(
            cosprite.cosprite_rollback(r)
            ["snapshot_restored"])

    def test_bad_project_and_ops_raise(self):
        bad = project()
        bad["palette"]["G"] = "gold"
        with self.assertRaisesRegex(ValueError, "#RRGGBB"):
            cosprite.cosprite_compile(bad, ops())
        with self.assertRaisesRegex(ValueError, "unknown"):
            cosprite.cosprite_compile(
                project(), [{"op": "erase_all"}])
        with self.assertRaisesRegex(ValueError, "outside"):
            cosprite.cosprite_compile(project(), [
                {"op": "set_pixels", "layer": "flame",
                 "frame": 0, "pixels": [[8, 0, "F"]]}])
        with self.assertRaisesRegex(ValueError, "agent_ops"):
            cosprite.cosprite_compile(project(), [])

    def test_png_sheet(self):
        png = cosprite.cosprite_png_bytes(project(), ops())
        self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")


class CospriteGateTests(unittest.TestCase):
    def test_good_ships_pen(self):
        result = report()
        self.assertTrue(result["ok"])
        self.assertEqual(result["warnings"], 0)
        self.assertTrue(result["cosprite_ready"])
        self.assertTrue(result["cosprite_verified"])
        self.assertEqual(result["facts"]["sha256"],
                         PEN_GOOD_SHA)

    def test_bad_pen_exact(self):
        bad_ops = [{"op": "set_pixels",
                    "name": "overwrite human",
                    "layer": "outline", "frame": 0,
                    "pixels": [[2, 0, "F"]]}]
        result = report(ops_in=bad_ops, licence="GPL-3.0")
        self.assertEqual(result["errors"], 2)
        self.assertEqual(codes(result), {
            "cosprite-licence", "cosprite-invalid-input"})
        self.assertEqual(result["facts"], {})

    def test_warn_pen_exact(self):
        result = report(live_review=False)
        self.assertTrue(result["ok"])
        self.assertEqual(result["warnings"], 1)
        self.assertEqual(codes(result),
                         {"cosprite-no-live-review"})
        self.assertEqual(result["facts"]["sha256"],
                         PEN_WARN_SHA)

    def test_licence_and_film(self):
        self.assertIn("cosprite-licence",
                      codes(report(licence="Apache-2.0")))
        self.assertIn("cosprite-film-undeclared",
                      codes(report(film={})))

    def test_rendered_mismatch(self):
        bad = bundle()
        bad["rendered"] = dict(bad["rendered"],
                               frame_count=99)
        result = cosprite.cosprite_report(
            cosprite.cosprite_plan(bad))
        self.assertEqual(codes(result),
                         {"cosprite-rendered-mismatch"})

    def test_status_failed_and_unknown(self):
        self.assertEqual(codes(report(status="failed")),
                         {"cosprite-output-failed"})
        self.assertEqual(codes(report(status="weird")),
                         {"cosprite-status-unknown"})

    def test_accepted_waives(self):
        result = report(
            live_review=False,
            accepted=[{"code": "cosprite-no-live-review",
                       "reason": "reviewed the journal"}])
        self.assertEqual(result["findings"], [])
        self.assertEqual(result["waived"],
                         ["cosprite-no-live-review"])

    def test_accepted_needs_reason_and_real_code(self):
        result = report(
            live_review=False,
            accepted=[{"code": "cosprite-no-live-review"},
                      {"code": "cosprite-nope",
                       "reason": "x"}])
        self.assertIn("cosprite-accept-no-reason",
                      codes(result))
        self.assertIn("cosprite-accept-unknown-code",
                      codes(result))

    def test_coverage_six(self):
        cov = cosprite.cosprite_coverage()
        self.assertEqual((cov["total"], cov["enforced"]),
                         (6, 6))
        self.assertEqual(cov["guarantees"], [
            "declared", "read-project", "human-locked",
            "journalled", "undoable", "live-export"])

    def test_plan_not_dict_and_check_kind(self):
        with self.assertRaises(ValueError):
            cosprite.cosprite_plan("nope")
        with self.assertRaises(ValueError):
            cosprite.cosprite_check({"kind": "inklayer"})

    def test_check_rederives(self):
        plan = cosprite.cosprite_plan(
            bundle(licence="GPL-3.0"))
        plan["findings"] = []
        self.assertEqual(
            cosprite.cosprite_check(plan)["errors"], 1)

    def test_no_human_layer_warns(self):
        agent_only = project()
        agent_only["layers"][0]["author"] = "agent"
        result = report(project=agent_only)
        self.assertIn("cosprite-no-human-layer",
                      codes(result))


class CospriteRegistrationTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.cosprite", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 268)

    def test_measure_mode(self):
        payload = bundle()
        del payload["rendered"]
        out = core.HANDLERS["film.cosprite"](payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["cosprite_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_GOOD_SHA)

    def test_declared_mode(self):
        out = core.HANDLERS["film.cosprite"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"], "film.cosprite")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            core.HANDLERS["film.cosprite"]({"film": {}})

    def test_demo_file_hash(self):
        with open("examples/cosprite_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 191)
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
            demo["cosprite_warnings"]["facts"]["sha256"],
            PEN_WARN_SHA)
        self.assertEqual(demo["cosprite_failure"]["errors"], 2)


if __name__ == "__main__":
    unittest.main()
