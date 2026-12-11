"""اختبارات بوابة film.particles (محاكاة الجسيمات).

مؤثر إثبات القلم الحي نفسه (شرر فجر 720×1280،
باعث ارتداد ببذرة 7)؛ قاموس التقرير وهاشاته وSVG
وPNG معاد إنتاجها حرفيًا: الجيدة sha fb1abe62…
والسيئة 77248f69… (خطآن) والتحذيرية b9fb5ede…
"""
import hashlib
import json
import unittest

from white_rose import core, particles

PEN_GOOD_SHA = ("fb1abe6278b01068954009b8693da5dd38927"
                "0a4b646aa3679ac7fe6a3ebd6dc")
PEN_BAD_SHA = ("77248f69d9155cae2374d465224f84df8697b1"
               "558ac34e048e7eb9fccfbaee77")
PEN_WARN_SHA = ("b9fb5ede40d561c776132abe2c597730955637"
                "b5142773d797b505dae686c433")
PEN_SVG_SHA = ("bbf5482801e7b1e75988eaee2ce41bd358517b"
               "ad680e59740b0c25ac2f1c62de")
PEN_PNG_SHA = ("6f381779a9c0b325dad347db60644bbaac5b943"
               "b701baea2888485a116f5827e")


def canvas():
    return {"width": 720, "height": 1280}


def emitter():
    return {"x": 0.5, "y": 0.82, "rate": 90, "burst": 20,
            "speed": [160, 320], "angle_deg": -90,
            "spread_deg": 35, "life": [1.2, 2.0],
            "size": [3, 7], "gravity": 420,
            "wind": [12, 0], "drag": 0.4,
            "colour_start": "#ffd27f",
            "colour_end": "#e5484d", "opacity": [1, 0],
            "bounds": "bounce", "restitution": 0.45}


def bundle(**over):
    data = {"film": {"name": "dawn-sparks"},
            "licence": "MIT", "canvas": canvas(),
            "emitter": emitter(), "duration": 2.0,
            "fps": 24, "seed": 7, "max_alive": 500,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = particles.particles_compile(
            data["canvas"], data["emitter"],
            data["duration"], data["fps"], data["seed"],
            data["max_alive"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def codes(result, severity=None):
    return {f["code"] for f in result["findings"]
            if severity is None
            or f["severity"] == severity}


class ParticlesCompileTests(unittest.TestCase):
    def test_deterministic_same_seed(self):
        a = particles.particles_compile(
            canvas(), emitter(), 2.0, 24, 7, 500)
        b = particles.particles_compile(
            canvas(), emitter(), 2.0, 24, 7, 500)
        self.assertEqual(a, b)
        self.assertEqual(a["sha256"], PEN_GOOD_SHA)
        self.assertEqual(a["stats"]["spawned"], 200)
        self.assertEqual(a["stats"]["peak_alive"], 150)
        self.assertEqual(a["stats"]["alive_end"], 144)
        self.assertEqual(a["stats"]["frames"], 49)
        self.assertEqual(a["stats"]["distinct_frames"], 49)

    def test_different_seed_differs(self):
        a = particles.particles_compile(
            canvas(), emitter(), 2.0, 24, 7, 500)
        b = particles.particles_compile(
            canvas(), emitter(), 2.0, 24, 8, 500)
        self.assertNotEqual(a["sha256"], b["sha256"])

    def test_bounce_bounds_keep_inside(self):
        req = particles.particles_compile(
            canvas(), emitter(), 2.0, 24, 7, 500)
        self.assertGreater(req["stats"]["bounced"], 0)
        for frame in req["frames"]:
            for q in frame["particles"]:
                self.assertTrue(0 <= q["x"] <= 720)
                self.assertTrue(0 <= q["y"] <= 1280)

    def test_kill_and_wrap_counted(self):
        kill = dict(emitter(), bounds="kill", gravity=0,
                    rate=0, burst=30, speed=[900, 900],
                    angle_deg=0, spread_deg=0,
                    life=[5, 5], drag=0, wind=[0, 0])
        req = particles.particles_compile(
            canvas(), kill, 2.0, 24, 3, 500)
        self.assertGreater(
            req["stats"]["killed_out_of_bounds"], 0)
        wrap = dict(kill, bounds="wrap")
        req = particles.particles_compile(
            canvas(), wrap, 2.0, 24, 3, 500)
        self.assertGreater(req["stats"]["wrapped"], 0)
        self.assertEqual(req["stats"]["alive_end"], 30)

    def test_ramps_follow_age(self):
        req = particles.particles_compile(
            canvas(), emitter(), 2.0, 24, 7, 500)
        first = req["frames"][0]["particles"][0]
        self.assertEqual(first["age_frac"], 0.0)
        self.assertEqual(first["opacity"], 1.0)
        self.assertEqual(first["colour"], "#ffd27f")

    def test_invalid_inputs_refused(self):
        bad = [
            ({"width": 8, "height": 100}, emitter()),
            (canvas(), dict(emitter(), bounds="sideways")),
            (canvas(), dict(emitter(),
                            colour_start="gold")),
            (canvas(), dict(emitter(), burst=20000, rate=90)),
            (canvas(), dict(emitter(), life=[2, 1])),
            (canvas(), "nope"),
        ]
        for cv, em in bad:
            with self.assertRaises(ValueError):
                particles.particles_compile(cv, em)
        with self.assertRaises(ValueError):
            particles.particles_compile(
                canvas(), emitter(), 10.5, 60)
        with self.assertRaises(ValueError):
            particles.particles_compile(
                canvas(), emitter(), 2.0, 24, "x")
        with self.assertRaises(ValueError):
            particles.particles_compile(
                canvas(), emitter(), 2.0, 24, 7, 0)

    def test_svg_and_png_match_pen(self):
        svg = particles.particles_svg_text(
            canvas(), emitter(), 2.0, 24, 7, 500)
        self.assertEqual(
            hashlib.sha256(svg.encode()).hexdigest(),
            PEN_SVG_SHA)
        png = particles.particles_png_bytes(
            canvas(), emitter(), 2.0, 24, 7, 500)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PEN_PNG_SHA)


class ParticlesGateTests(unittest.TestCase):
    def test_good_ships(self):
        result = particles.particles_check(
            particles.particles_plan(bundle()))
        self.assertTrue(result["ok"])
        self.assertTrue(result["particles_ready"])
        self.assertEqual(result["errors"], 0)
        self.assertEqual(result["warnings"], 0)
        self.assertEqual(result["facts"]["sha256"],
                         PEN_GOOD_SHA)

    def test_bad_blocks_two_errors(self):
        result = particles.particles_check(
            particles.particles_plan(bundle(
                licence="GPL-3.0", max_alive=10)))
        self.assertFalse(result["ok"])
        self.assertEqual(result["errors"], 2)
        self.assertEqual(
            codes(result, "error"),
            {"particles-licence",
             "particles-peak-over-budget"})
        self.assertEqual(result["facts"]["sha256"],
                         PEN_BAD_SHA)

    def test_warn_seed_undeclared(self):
        result = particles.particles_check(
            particles.particles_plan(bundle(seed=None)))
        self.assertTrue(result["ok"])
        self.assertEqual(result["warnings"], 1)
        self.assertEqual(codes(result, "warning"),
                         {"particles-seed-undeclared"})
        self.assertEqual(result["facts"]["sha256"],
                         PEN_WARN_SHA)

    def test_undeclared_film_and_status(self):
        result = particles.particles_check(
            particles.particles_plan(bundle(
                film={}, status="failed")))
        self.assertIn("particles-film-undeclared",
                      codes(result, "error"))
        self.assertIn("particles-output-failed",
                      codes(result, "error"))
        result = particles.particles_check(
            particles.particles_plan(bundle(
                status="shipped")))
        self.assertIn("particles-status-unknown",
                      codes(result, "error"))

    def test_none_spawned_and_mostly_empty(self):
        quiet = dict(emitter(), rate=0, burst=0)
        result = particles.particles_check(
            particles.particles_plan(bundle(
                emitter=quiet)))
        self.assertIn("particles-none-spawned",
                      codes(result, "error"))
        brief = dict(emitter(), rate=0, burst=5,
                     life=[0.05, 0.05])
        result = particles.particles_check(
            particles.particles_plan(bundle(
                emitter=brief)))
        self.assertIn("particles-mostly-empty",
                      codes(result, "warning"))
        self.assertIn("particles-none-alive-end",
                      codes(result, "warning"))

    def test_rendered_mismatch_and_incomplete(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                seed=99)
        result = particles.particles_check(
            particles.particles_plan(data))
        self.assertIn("particles-rendered-mismatch",
                      codes(result, "error"))
        self.assertFalse(result["particles_ready"])
        data = bundle()
        del data["rendered"]
        result = particles.particles_check(
            particles.particles_plan(data))
        self.assertFalse(result["complete"])
        self.assertFalse(result["particles_ready"])

    def test_invalid_input_finding(self):
        result = particles.particles_check(
            particles.particles_plan(bundle(
                emitter=dict(emitter(), colour_start="gold"))))
        self.assertIn("particles-invalid-input",
                      codes(result, "error"))

    def test_accepted_waiver(self):
        waived = particles.particles_check(
            particles.particles_plan(bundle(
                seed=None,
                accepted=[{
                    "code": "particles-seed-undeclared",
                    "reason": "default seed pinned"}])))
        self.assertEqual(waived["warnings"], 0)
        self.assertEqual(waived["waived"],
                         ["particles-seed-undeclared"])
        bad = particles.particles_check(
            particles.particles_plan(bundle(
                seed=None,
                accepted=[{
                    "code": "particles-seed-undeclared"},
                    {"code": "particles-nope",
                     "reason": "x"}])))
        self.assertIn("particles-accept-no-reason",
                      codes(bad, "error"))
        self.assertIn("particles-accept-unknown-code",
                      codes(bad, "error"))

    def test_check_rederives_and_rejects_foreign(self):
        plan = particles.particles_plan(
            bundle(licence="GPL-3.0"))
        plan["findings"] = []
        self.assertEqual(
            particles.particles_check(plan)["errors"], 1)
        with self.assertRaises(ValueError):
            particles.particles_check({"kind": "scatter"})
        with self.assertRaises(ValueError):
            particles.particles_plan("nope")

    def test_report_and_text(self):
        plan = particles.particles_plan(bundle())
        self.assertEqual(
            particles.particles_report(plan)["by_code"],
            {})
        self.assertIn("SHIPS",
                      particles.particles_text(plan))
        coverage = particles.particles_coverage()
        self.assertEqual(coverage["enforced"], 6)
        self.assertEqual(coverage["guarantees"][0],
                         "declared")


class ParticlesRegistrationTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.particles", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 258)

    def test_measure_mode(self):
        payload = bundle()
        del payload["rendered"]
        out = core.HANDLERS["film.particles"](payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["particles_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_GOOD_SHA)

    def test_declared_mode(self):
        out = core.HANDLERS["film.particles"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.particles")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            core.HANDLERS["film.particles"]({"film": {}})

    def test_demo_file_hash(self):
        with open("examples/particles_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 204)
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
            demo["particles_warnings"]["facts"]["sha256"],
            PEN_WARN_SHA)
        self.assertEqual(
            demo["particles_failure"]["errors"], 2)
        self.assertEqual(
            demo["particles_failure"]["facts"]["sha256"],
            PEN_BAD_SHA)


if __name__ == "__main__":
    unittest.main()
