"""اختبارات بوابة تحوّل الشكل (white_rose.gates_morph)."""
import json
import math
import unittest

from white_rose import gates_morph as gm


def moon():
    """هلال رفيع: قوس خارجي r=38 وقوس داخلي مزاح (تقاطع دائرتين)."""
    R, ri, d = 38.0, 36.0, 28.0
    a = (R * R - ri * ri + d * d) / (2 * d)
    h = math.sqrt(R * R - a * a)
    ao = math.degrees(math.atan2(h, a))
    ai = math.degrees(math.atan2(h, a - d))
    pts = []
    for i in range(25):
        t = math.radians(ao + (360 - 2 * ao) * i / 24)
        pts.append([50 + R * math.cos(t), 50 + R * math.sin(t)])
    for i in range(1, 24):
        t = math.radians(-ai - (360 - 2 * ai) * i / 24)
        pts.append([50 + d + ri * math.cos(t), 50 + ri * math.sin(t)])
    return pts


def star(R=40.0, r=22.0):
    return [[50 + (R if i % 2 == 0 else r)
             * math.cos(math.radians(-90 + i * 36)),
             50 + (R if i % 2 == 0 else r)
             * math.sin(math.radians(-90 + i * 36))]
            for i in range(10)]


def circle(cx=50.0, cy=50.0, r=35.0, n=24):
    return [[cx + r * math.cos(2 * math.pi * i / n),
             cy + r * math.sin(2 * math.pi * i / n)] for i in range(n)]


def square(x0=15.0, y0=15.0, side=70.0):
    return [[x0, y0], [x0 + side, y0], [x0 + side, y0 + side],
            [x0, y0 + side]]


def plan_with(frames, status="completed", accepted=None):
    return gm.morph_plan({
        "film": {"name": "فيلم تجريبي"},
        "morph": {"name": "قمر-نجمة", "from": moon(), "to": star()},
        "frames": frames, "measured": {"status": status},
        "accepted": accepted or []})


class ResampleTests(unittest.TestCase):
    def test_resample_same_count_and_even_arcs(self):
        out = gm.resample_outline(square(), 40)
        self.assertEqual(len(out), 40)
        gaps = [math.hypot(out[(i + 1) % 40][0] - out[i][0],
                           out[(i + 1) % 40][1] - out[i][1])
                for i in range(40)]
        # محيط 280/40 = 7 لكل خطوة على الحواف المستقيمة
        self.assertTrue(all(abs(g - 7.0) < 0.01 for g in gaps))

    def test_resample_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            gm.resample_outline([[0, 0], [1, 1]], 16)
        with self.assertRaises(ValueError):
            gm.resample_outline(square(), 2)
        with self.assertRaises(ValueError):
            gm.morph_outlines(moon(), star(), points=4)
        with self.assertRaises(ValueError):
            gm.morph_outlines(moon(), star(), frames=2)


class MorphTests(unittest.TestCase):
    def test_moon_to_star_succeeds(self):
        result = gm.HANDLERS["motion.shape_morph"]({
            "from": moon(), "to": star(), "points": 48, "frames": 13,
            "name": "قمر-نجمة", "film": "فيلم تجريبي"})
        self.assertTrue(result["ok"], result["findings"])
        self.assertTrue(result["morph_ready"], result["findings"])
        self.assertEqual(result["facts"]["self_intersections"], 0)
        self.assertEqual(result["facts"]["endpoint_error"], 0.0)
        self.assertGreaterEqual(result["facts"]["area_ratio_min"],
                                gm.AREA_WARN)
        self.assertLessEqual(result["facts"]["step_max"], gm.STEP_WARN)
        self.assertEqual(len(result["frames"]), 13)
        self.assertTrue(all(len(f) == 48 for f in result["frames"]))
        json.dumps(result)  # قابل لـJSON

    def test_circle_to_square_interpolates(self):
        gen = gm.morph_outlines(circle(), square(), points=32, frames=9)
        self.assertEqual(gen["frames"][0], gen["source"])
        self.assertEqual(gen["frames"][-1], gen["target"])
        mid = gen["frames"][4]
        self.assertNotEqual(mid, gen["source"])
        self.assertNotEqual(mid, gen["target"])
        self.assertEqual(gen["facts"]["self_intersections"], 0)

    def test_reversed_winding_is_aligned(self):
        gen = gm.morph_outlines(circle(), square()[::-1],
                                points=32, frames=9)
        self.assertEqual(gen["facts"]["self_intersections"], 0)
        self.assertGreater(gen["facts"]["area_ratio_min"], gm.AREA_MIN)


class GateFailureTests(unittest.TestCase):
    def test_too_few_frames_step_jump_fails(self):
        result = gm.HANDLERS["motion.shape_morph"]({
            "from": moon(), "to": star(), "points": 48, "frames": 3,
            "name": "قمر-نجمة", "film": "فيلم تجريبي"})
        codes = [f["code"] for f in result["findings"]]
        self.assertFalse(result["morph_ready"])
        self.assertTrue(any(c.startswith("morph-step") for c in codes),
                        codes)

    def test_self_intersecting_target_rejected(self):
        bowtie = [[10, 10], [90, 90], [90, 10], [10, 90]]
        plan = gm.morph_plan({
            "film": {"name": "فيلم"},
            "morph": {"name": "فاسد", "from": moon(), "to": bowtie},
            "frames": gm.morph_outlines(moon(), star(), 32, 9)["frames"],
            "measured": {"status": "completed"}})
        codes = [f["code"] for f in plan["findings"]]
        self.assertIn("morph-bad-to-shape", codes)
        self.assertFalse(plan["ok"])

    def test_collapsed_middle_frame_fails(self):
        gen = gm.morph_outlines(moon(), star(), points=32, frames=9)
        frames = [list(f) for f in gen["frames"]]
        frames[4] = circle(r=0.5, n=32)  # انهيار شبه كامل للمساحة
        plan = plan_with(frames)
        codes = [f["code"] for f in plan["findings"]]
        self.assertIn("morph-area-collapse", codes)
        self.assertFalse(plan["morph_ready"])

    def test_endpoint_miss_and_bad_frames_and_status(self):
        gen = gm.morph_outlines(moon(), star(), points=32, frames=9)
        frames = [list(f) for f in gen["frames"]]
        frames[-1] = [[x + 30.0, y] for x, y in frames[-1]]
        plan = plan_with(frames, status="failed")
        codes = [f["code"] for f in plan["findings"]]
        self.assertIn("morph-endpoint-miss", codes)
        self.assertIn("morph-job-failed", codes)

        short = plan_with(gen["frames"][:2])
        self.assertIn("morph-bad-frames",
                      [f["code"] for f in short["findings"]])
        unknown = plan_with(gen["frames"], status="running")
        self.assertIn("morph-status-unknown",
                      [f["code"] for f in unknown["findings"]])

    def test_missing_declaration_and_accepted_rules(self):
        gen = gm.morph_outlines(moon(), star(), points=32, frames=9)
        plan = gm.morph_plan({"frames": gen["frames"],
                              "measured": {"status": "completed"}})
        codes = [f["code"] for f in plan["findings"]]
        self.assertIn("morph-no-film", codes)
        self.assertIn("morph-no-name", codes)

        # إعفاء بلا سبب أو بكود مجهول = خطأ؛ بكود وسبب = يُعفى
        bad = plan_with(gen["frames"][:2],
                        accepted=[{"code": "morph-bad-frames"}])
        self.assertIn("morph-accept-no-reason",
                      [f["code"] for f in bad["findings"]])
        unknown = plan_with(
            gen["frames"],
            accepted=[{"code": "morph-nope", "reason": "تجربة"}])
        self.assertIn("morph-accept-unknown-code",
                      [f["code"] for f in unknown["findings"]])
        waived = plan_with(
            gen["frames"][:2],
            accepted=[{"code": "morph-bad-frames",
                       "reason": "معاينة سريعة لا تسليم"}])
        self.assertEqual(waived["waived"], ["morph-bad-frames"])
        self.assertNotIn("morph-bad-frames",
                         [f["code"] for f in waived["findings"]])
        self.assertFalse(waived["morph_ready"])  # الإعفاء لا يصنع جاهزية

    def test_check_rederives_and_coverage(self):
        gen = gm.morph_outlines(moon(), star(), points=48, frames=13)
        plan = plan_with(gen["frames"])
        plan["findings"] = []  # حكم مخزن كاذب لا يُوثق به
        plan["frames"][4] = circle(r=0.5, n=48)
        check = gm.morph_check(plan)
        self.assertFalse(check["ok"])
        self.assertIn("morph-area-collapse",
                      [f["code"] for f in check["findings"]])
        cov = gm.morph_coverage()
        self.assertEqual(cov["total"], 6)
        self.assertEqual(cov["enforced"], 6)
        fresh = gm.morph_outlines(moon(), star(), points=48, frames=13)
        report = gm.morph_report(plan_with(fresh["frames"]))
        self.assertIn("morph_ready=True", report["text"])
        with self.assertRaises(ValueError):
            gm.morph_check({"kind": "other"})

    def test_handler_plan_mode_and_bad_payload(self):
        gen = gm.morph_outlines(moon(), star(), points=48, frames=13)
        result = gm.HANDLERS["motion.shape_morph"]({
            "film": {"name": "فيلم"},
            "morph": {"name": "قمر-نجمة", "from": moon(), "to": star()},
            "frames": gen["frames"],
            "measured": {"status": "completed"}})
        self.assertTrue(result["ok"])
        self.assertEqual(result["capability"], "motion.shape_morph")
        with self.assertRaises(ValueError):
            gm.HANDLERS["motion.shape_morph"]({"from": moon()})
        self.assertIn("motion.shape_morph", gm.INFO)


if __name__ == "__main__":
    unittest.main()
