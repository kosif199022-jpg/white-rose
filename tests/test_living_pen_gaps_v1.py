import base64
import hashlib
import io
import math
import unittest

from PIL import Image
from white_rose import core, agent_index


def run(name, payload):
    return core.execute(name, payload)["result"]


def png(field):
    raw = base64.b64decode(field["base64"])
    assert hashlib.sha256(raw).hexdigest() == field["sha256"]
    return Image.open(io.BytesIO(raw))


class OpticsTests(unittest.TestCase):
    def test_fresnel_known_values(self):
        r = run("look.optics_fresnel", {"n1": 1.0, "n2": 1.5, "samples": 11})
        self.assertAlmostEqual(r["normal_reflectance"], 0.04, places=6)       # ((1-1.5)/(2.5))^2
        self.assertGreater(r["grazing_reflectance"], .9)
        self.assertLess(r["max_schlick_error"], .05)
        self.assertLess(r["snell_residual_30deg"], 1e-12)
        self.assertIsNone(r["critical_angle_deg"])
        self.assertAlmostEqual(r["irradiance_w_m2"], 100 / (4 * math.pi * 9))

    def test_total_internal_reflection(self):
        r = run("look.optics_fresnel", {"n1": 1.333, "n2": 1.0, "samples": 90})
        self.assertAlmostEqual(r["critical_angle_deg"], math.degrees(math.asin(1 / 1.333)))
        beyond = [t for t in r["table"] if t["incidence_deg"] > r["critical_angle_deg"]]
        self.assertTrue(beyond and all(t["exact"] == 1.0 for t in beyond))

    def test_wet_reflection_changes_only_the_road(self):
        r = run("visual.wet_reflection", {"width": 96, "height": 120, "horizon_row": 60, "seed": 3})
        a, b = png(r["before_png"]), png(r["after_png"])
        self.assertEqual(a.size, b.size)
        self.assertEqual(a.crop((0, 0, 96, 60)).tobytes(), b.crop((0, 0, 96, 60)).tobytes())
        self.assertNotEqual(a.crop((0, 60, 96, 120)).tobytes(), b.crop((0, 60, 96, 120)).tobytes())
        self.assertTrue(r["monotonic_falloff"])
        self.assertGreater(r["reflectance_near_horizon"], r["reflectance_at_bottom"])
        dry = run("visual.wet_reflection", {"width": 96, "height": 120, "horizon_row": 60, "seed": 3, "wetness": 0})
        self.assertEqual(png(dry["before_png"]).tobytes(), png(dry["after_png"]).tobytes())
        self.assertEqual(r, run("visual.wet_reflection", {"width": 96, "height": 120, "horizon_row": 60, "seed": 3}))

    def test_wet_reflection_accepts_png(self):
        im = Image.new("RGB", (40, 40), (200, 30, 30)); buf = io.BytesIO(); im.save(buf, format="PNG")
        r = run("visual.wet_reflection", {"png_base64": base64.b64encode(buf.getvalue()).decode(), "horizon_row": 20})
        self.assertEqual(png(r["after_png"]).size, (40, 40))

    def test_lamp_glow(self):
        r = run("visual.lamp_glow", {"width": 64, "height": 64, "fog_sigma": .05})
        self.assertTrue(r["falls_off"]); self.assertAlmostEqual(r["centre_intensity"], 1.0)
        thick = run("visual.lamp_glow", {"width": 64, "height": 64, "fog_sigma": .5})
        self.assertLess(thick["edge_intensity"], r["edge_intensity"])


class ActingTests(unittest.TestCase):
    def test_blink_hides_gaze_and_holds(self):
        r = run("motion.acting_beats", {"fps": 30, "frames": 60, "look_at": 15, "direction": 1})
        self.assertGreater(r["gaze_hidden_by_blink"], .5)
        self.assertTrue(r["ends_in_hold"]); self.assertTrue(r["head_lags_eyes"])
        self.assertEqual(r["frames"][0]["lid"], 0.0)

    def test_exact_beats_do_not_drift(self):
        r = run("motion.acting_beats", {"fps": 30, "frames": 1800, "bpm": 64.6})
        self.assertLessEqual(r["beat_drift_frames"], .5)
        self.assertEqual(r["beat_step_frames"], "9000/323")
        steps = {b - a for a, b in zip(r["beat_frames"], r["beat_frames"][1:])}
        self.assertTrue(steps <= {27, 28})


class GrainTests(unittest.TestCase):
    def test_measured_slope_matches(self):
        for slope in (-1.0, -2.5):
            r = run("visual.spectral_grain", {"size": 128, "slope": slope, "seed": 4})
            self.assertLess(r["slope_error"], .25, slope)
            self.assertEqual(png(r["png"]).size, (128, 128))
        with self.assertRaises(ValueError):
            run("visual.spectral_grain", {"size": 100})


class ConstellationTests(unittest.TestCase):
    def good(self):
        return {"frames": 408, "lines": [{"a": 5, "b": 35, "text": "ربي اغفر لي"}, {"a": 37, "b": 65, "text": "وارحمني"},
                                         {"a": 276, "b": 328, "text": "يجمع الله عز وجل"}],
                "stars": [{"line": 0, "icon": "droplet"}, {"line": 1, "icon": "crescent"}],
                "gather": {"start": 276, "end": 306}, "title_start": 289}

    def test_good_timeline(self):
        r = run("film.constellation_timeline", self.good())
        self.assertTrue(r["ok"], r["issues"])
        self.assertEqual(r["stars"][1]["pop"], [43, 52]); self.assertEqual(r["lines"][1]["gap_before"], 1)

    def test_rejections(self):
        bad = self.good(); bad["lines"][1]["a"] = 30
        self.assertIn("overlaps", " ".join(run("film.constellation_timeline", bad)["issues"]))
        bad = self.good(); bad["handle"] = "fb/someone"
        self.assertFalse(run("film.constellation_timeline", bad)["ok"])
        bad = self.good(); bad["title_start"] = 200
        self.assertFalse(run("film.constellation_timeline", bad)["ok"])
        bad = self.good(); bad["stars"][0]["icon"] = "rocket"
        self.assertFalse(run("film.constellation_timeline", bad)["ok"])

    def test_registration(self):
        for cid, mod in (("look.optics_fresnel", "pen_optics"), ("motion.acting_beats", "acting_beats"),
                         ("visual.spectral_grain", "spectral_grain"), ("film.constellation_timeline", "constellation")):
            self.assertEqual(agent_index.describe(cid)["module"], "white_rose." + mod)


if __name__ == "__main__":
    unittest.main()
