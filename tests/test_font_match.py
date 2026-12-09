"""اختبارات مطابقة الخط المرجعي (white_rose.font_match)."""
import hashlib
import json
import os
import tempfile
import unittest

from PIL import Image, ImageDraw, ImageFont

from white_rose import font_match as fm
from white_rose import font_metrics


def resolve_family(family):
    """مسار أول خط للعائلة، مفضلًا وزن Regular إن وُجد."""
    fonts = [f for f in font_metrics.list_fonts()
             if f["family"] == family]
    if not fonts:
        return None
    for f in fonts:
        if "regular" in os.path.basename(f["path"]).lower():
            return f["path"]
    return fonts[0]["path"]


def candidate_paths():
    paths = []
    for fam in ("Noto Naskh Arabic", "Noto Kufi Arabic",
                "Aref Ruqaa", "DejaVu Sans"):
        p = resolve_family(fam)
        if p:
            paths.append(p)
    return paths


def render_reference(text, font_path, size, out_path):
    """ارسم نصًا مرجعيًا تركيبيًا بخط معلوم واحفظه PNG."""
    font = ImageFont.truetype(font_path, size)
    bbox = font.getbbox(text)
    img = Image.new("L", (bbox[2] - bbox[0] + 20,
                          bbox[3] - bbox[1] + 20), 255)
    ImageDraw.Draw(img).text((10 - bbox[0], 10 - bbox[1]), text,
                             font=font, fill=0)
    img.save(out_path)
    return out_path


DEMO_TEXT = "الخط العربي"
DEMO_SIZE = 96


def build_demo():
    paths = candidate_paths()
    if len(paths) < 2:
        raise unittest.SkipTest("font matching needs at least two distinct installed faces")
    ref_font = resolve_family("Noto Naskh Arabic")
    if not ref_font:
        raise unittest.SkipTest("install Noto Naskh Arabic to render this reference")
    tmp = tempfile.mkdtemp(prefix="font_match_demo_")
    ref_png = render_reference(DEMO_TEXT, ref_font, DEMO_SIZE,
                               os.path.join(tmp, "reference.png"))
    plan = fm.font_match_plan(ref_png, DEMO_TEXT, paths,
                              size=DEMO_SIZE, top=4)
    assert plan["ok"], plan["errors"]
    result = fm.font_match_solve(plan)
    check = fm.font_match_check(plan, result)
    return {
        "source": "synthetic original font match (no book/media "
                  "material): reference text rendered with Noto "
                  "Naskh Arabic Regular, ranked against four local "
                  "faces; the reference PNG is regenerated from "
                  "this recipe by the test",
        "capability": "text.font_match",
        "reference_recipe": {"text": DEMO_TEXT,
                             "font_family": "Noto Naskh Arabic",
                             "font_path": ref_font,
                             "size": DEMO_SIZE},
        "plan": plan,
        "result": result,
        "check": check,
    }


DEMO_PATH = os.path.join(os.path.dirname(__file__), "..", "examples",
                         "font_match_demo.json")


# ------------------------------------------------------------------ الخطة

class PlanTests(unittest.TestCase):
    def test_missing_reference_rejected(self):
        plan = fm.font_match_plan("/tmp/no-such-ref.png", "سلام",
                                  candidate_paths())
        self.assertFalse(plan["ok"])

    def test_empty_text_rejected(self):
        plan = fm.font_match_plan("/tmp/ref_font.png", "   ",
                                  candidate_paths())
        self.assertFalse(plan["ok"])

    def test_empty_candidates_rejected(self):
        plan = fm.font_match_plan("/tmp/ref_font.png", "سلام", [])
        self.assertFalse(plan["ok"])

    def test_bad_top_rejected(self):
        plan = fm.font_match_plan("/tmp/ref_font.png", "سلام",
                                  candidate_paths(), top=0)
        self.assertFalse(plan["ok"])


# ------------------------------------------------------------------ الحلّ

class SolveTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="font_match_test_")
        self.paths = candidate_paths()
        self.naskh = resolve_family("Noto Naskh Arabic")
        if not self.naskh or len(self.paths) < 2:
            self.skipTest("requires Noto Naskh Arabic and another installed candidate")

    def _reference(self, text, font_path, size):
        return render_reference(
            text, font_path, size,
            os.path.join(self.tmp, "ref.png"))

    def test_reference_font_recovered_top1(self):
        ref = self._reference(DEMO_TEXT, self.naskh, DEMO_SIZE)
        result = fm.match_fonts(ref, DEMO_TEXT, self.paths,
                                size=DEMO_SIZE, top=4)
        self.assertEqual(result["chosen_family"], "NotoNaskhArabic")
        self.assertEqual(result["candidates"][0]["score"], 1.0)
        self.assertEqual(result["confidence"], "high")
        self.assertTrue(result["shaped"])

    def test_scores_sorted_and_bounded(self):
        ref = self._reference(DEMO_TEXT, self.naskh, DEMO_SIZE)
        result = fm.match_fonts(ref, DEMO_TEXT, self.paths,
                                size=DEMO_SIZE, top=4)
        scores = [c["score"] for c in result["candidates"]]
        self.assertEqual(scores, sorted(scores, reverse=True))
        for c in result["candidates"]:
            self.assertGreaterEqual(c["score"], 0.0)
            self.assertLessEqual(c["score"], 1.0)
            for part in ("iou", "aspect", "stroke", "profile"):
                self.assertIn(part, c["parts"])

    def test_other_faces_score_lower(self):
        ref = self._reference(DEMO_TEXT, self.naskh, DEMO_SIZE)
        result = fm.match_fonts(ref, DEMO_TEXT, self.paths,
                                size=DEMO_SIZE, top=4)
        self.assertGreater(result["candidates"][0]["score"], 0.9)
        self.assertLess(result["candidates"][1]["score"], 0.5)

    def test_size_invariance(self):
        ref = self._reference(DEMO_TEXT, self.naskh, 64)
        result = fm.match_fonts(ref, DEMO_TEXT, self.paths,
                                size=DEMO_SIZE, top=4)
        self.assertEqual(result["chosen_family"], "NotoNaskhArabic")

    def test_latin_text(self):
        dejavu = resolve_family("DejaVu Sans")
        if not dejavu:
            self.skipTest("install DejaVu Sans to render the Latin reference")
        ref = self._reference("Hello World", dejavu, DEMO_SIZE)
        result = fm.match_fonts(ref, "Hello World", self.paths,
                                size=DEMO_SIZE, top=4)
        self.assertEqual(result["chosen_family"], "DejaVuSans")

    def test_missing_font_skipped(self):
        ref = self._reference(DEMO_TEXT, self.naskh, DEMO_SIZE)
        result = fm.match_fonts(
            ref, DEMO_TEXT,
            ["/tmp/no-such-font.ttf"] + self.paths, size=DEMO_SIZE)
        self.assertEqual(len(result["candidates"]), len(self.paths))
        self.assertEqual(len(result["skipped"]), 1)

    def test_all_fonts_missing_raises(self):
        ref = self._reference(DEMO_TEXT, self.naskh, DEMO_SIZE)
        with self.assertRaises(ValueError):
            fm.match_fonts(ref, DEMO_TEXT, ["/tmp/no-such-font.ttf"])

    def test_empty_text_raises(self):
        ref = self._reference(DEMO_TEXT, self.naskh, DEMO_SIZE)
        with self.assertRaises(ValueError):
            fm.match_fonts(ref, "   ", self.paths)

    def test_missing_reference_raises(self):
        with self.assertRaises(FileNotFoundError):
            fm.match_fonts("/tmp/no-such-ref.png", DEMO_TEXT,
                           self.paths)

    def test_deterministic(self):
        ref = self._reference(DEMO_TEXT, self.naskh, DEMO_SIZE)
        a = fm.match_fonts(ref, DEMO_TEXT, self.paths, size=DEMO_SIZE)
        b = fm.match_fonts(ref, DEMO_TEXT, self.paths, size=DEMO_SIZE)
        self.assertEqual(
            hashlib.sha256(json.dumps(
                a["candidates"], sort_keys=True).encode()).hexdigest(),
            hashlib.sha256(json.dumps(
                b["candidates"], sort_keys=True).encode()).hexdigest())

    def test_fingerprint_mismatch_raises(self):
        ref = self._reference(DEMO_TEXT, self.naskh, DEMO_SIZE)
        plan = fm.font_match_plan(ref, DEMO_TEXT, self.paths,
                                  size=DEMO_SIZE)
        plan["size"] = 48
        with self.assertRaises(ValueError):
            fm.font_match_solve(plan)


# ------------------------------------------------------------------ الفحص

class CheckTests(unittest.TestCase):
    def test_demo_scene_passes(self):
        demo = build_demo()
        self.assertTrue(demo["check"]["ok"])
        self.assertEqual(demo["check"]["errors"], 0)
        self.assertEqual(demo["result"]["chosen_family"],
                         "NotoNaskhArabic")
        self.assertEqual(demo["result"]["confidence"], "high")

    def test_handler_and_info(self):
        demo = build_demo()
        report = fm.HANDLERS["text.font_match"](demo["plan"])
        self.assertTrue(report["ok"])
        self.assertIn("text.font_match", fm.INFO)
        with self.assertRaises(ValueError):
            fm.HANDLERS["text.font_match"](
                {"reference_png": "/tmp/no-such-ref.png",
                 "text": "سلام", "font_paths": candidate_paths()})

    def test_demo_file_hash_is_stable(self):
        with open(DEMO_PATH, "rb") as fh:
            raw = fh.read()
        demo = json.loads(raw)
        # The archived receipt contains source-host paths and font versions.
        # Verify its integrity as recorded, then regenerate a separate local proof.
        canonical = json.dumps(demo["result"]["candidates"], sort_keys=True).encode("utf-8")
        self.assertEqual(hashlib.sha256(canonical).hexdigest(), demo["result"]["match_sha256"])
        self.assertTrue(demo["check"]["ok"])
        local = build_demo()
        rerun = fm.font_match_solve(local["plan"])
        self.assertEqual(rerun["match_sha256"], local["result"]["match_sha256"])
        self.assertEqual(rerun["chosen_family"], "NotoNaskhArabic")
        self.assertTrue(local["check"]["ok"])



if __name__ == "__main__":
    unittest.main()
