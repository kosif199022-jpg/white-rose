"""اختبارات بوابة film.onianvil (استيراد الإطارات
وحذف تكرار الأطلس، run 135).

إطارات ووسوم وتعليقات إثبات القلم الحي نفسها
(عرض سندان: 8 إطارات، 4 ثوانٍ، أطلس 128×128)؛
حقائق الإثبات معاد إنتاجها: 5 فريدة، 3 بدائل،
موفّر 2304 بكسل/9216 بايت، رفّان، إشغال
0.265625، at(0.75) إطار f1 بديل f0 تقدم 0.5.
التجميع 86a692ed… والجيدة 52915022… والسيئة
d30b56e4… (رخصة MIT وتعليقات فارغة، خطآن)
والتحذيرية e931db04… (إطارات بلا عناوين). PNG
الخام 91322a39… وورقة القلم المنشورة مركّبة.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, onianvil

GOOD_SHA = ("52915022dcf83a54faaea83ca7d4eaf1ae390"
            "fa0de03a9eac0308005d84872d4")
BAD_SHA = ("d30b56e46fd33b33fa171b2db2a705253296f4"
           "9c53a2560f2c0d38d084ff4f88")
WARN_SHA = ("e931db046f115a9703a3bd3940191a58f278dc"
            "e0c7094b134680237624dcde16")
COMPILE_SHA = ("86a692ed6b3c702fd7416a8dea6339d6ede"
               "d2817cda842bc04bd7b20aa204ae1")
AT_SHA = ("c8409fbe19cba8c02cb90aff119a1871565ed367"
          "640c2783b18035e5f212e449")
SVG_SHA = ("4595a935d292da7c744d5e7a559dad1b3b4253"
           "13de6ce45e202016d1980c5537")
CHAPTERS_SHA = ("6565cef6f059962dd85d30f5dc21339e99"
                "51fd87b9ad150e416c39454ab72e27")
MANIFEST_SHA = ("f224830762f658f127e1a042e8fe84e00b"
                "23679972807277ed7b1f75495fe01d")
PNG_SHA = ("91322a39330c72370722fe237d9f478697c8d9"
           "ce91a77e6fabbc6064731fc0e9")
ATLAS = {"width": 128, "height": 128, "padding": 2}


def frames():
    return [
        {"id": "f0", "label": "idle a",
         "hash": "1111111111111111", "width": 32,
         "height": 32, "hold_s": 0.5, "tags": ["idle"],
         "slices": [{"id": "hitbox", "label": "hit box",
                     "x": 4, "y": 4, "width": 24,
                     "height": 24}]},
        {"id": "f1", "label": "idle b",
         "hash": "1111111111111111", "width": 32,
         "height": 32, "hold_s": 0.5, "tags": ["idle"]},
        {"id": "f2", "label": "step a",
         "hash": "2222222222222222", "width": 32,
         "height": 32, "hold_s": 0.5, "tags": ["step"]},
        {"id": "f3", "label": "step b",
         "hash": "2222222222222222", "width": 32,
         "height": 32, "hold_s": 0.5, "tags": ["step"]},
        {"id": "f4", "label": "spark a",
         "hash": "3333333333333333", "width": 16,
         "height": 16, "hold_s": 0.5, "tags": ["fx"],
         "trim": {"x": 2, "y": 2, "width": 12,
                  "height": 12}},
        {"id": "f5", "label": "spark b",
         "hash": "3333333333333333", "width": 16,
         "height": 16, "hold_s": 0.5, "tags": ["fx"]},
        {"id": "f6", "label": "cape a",
         "hash": "4444444444444444", "width": 32,
         "height": 32, "hold_s": 0.5, "tags": ["cape"]},
        {"id": "f7", "label": "cape b",
         "hash": "5555555555555555", "width": 32,
         "height": 32, "hold_s": 0.5, "tags": ["cape"]}]


def tags():
    return [
        {"id": "idle", "label": "idle tag",
         "from": 0, "to": 1},
        {"id": "step", "label": "step tag",
         "from": 2, "to": 3},
        {"id": "fx", "label": "fx tag",
         "from": 4, "to": 5},
        {"id": "cape", "label": "cape tag",
         "from": 6, "to": 7}]


def captions():
    return [{"start_s": 0, "end_s": 2,
             "text": "idle step spark"},
            {"start_s": 2, "end_s": 4,
             "text": "cape settles down"}]


def bundle(**over):
    data = {"board": {"name": "anvil-demo"},
            "licence": "contract-only",
            "title": "anvil-demo",
            "frames": frames(), "duration_s": 4.0,
            "captions": captions(),
            "atlas": dict(ATLAS), "tags": tags(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = onianvil.onianvil_compile(
            data["title"], data["frames"],
            data["duration_s"],
            captions=data["captions"],
            atlas=data["atlas"], tags=data["tags"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def codes(report):
    return [f["code"] for f in report["findings"]]


def report_of(data):
    return onianvil.onianvil_report(
        onianvil.onianvil_plan(data))


class OnianvilCompileTests(unittest.TestCase):
    def compile(self, **kw):
        return onianvil.onianvil_compile(
            "anvil-demo", frames(), 4.0,
            captions=captions(), atlas=dict(ATLAS),
            tags=tags(), **kw)

    def test_compile_sha_and_stats(self):
        out = self.compile()
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["frames"], 8)
        self.assertEqual(st["unique_frames"], 5)
        self.assertEqual(st["aliases"], 3)
        self.assertEqual(st["alias_ids"],
                         ["f1", "f3", "f5"])
        self.assertEqual(st["saved_pixels"], 2304)
        self.assertEqual(st["saved_bytes"], 9216)
        self.assertEqual(st["dedup_ratio"], 0.375)
        self.assertEqual(st["shelves"], 2)
        self.assertEqual(st["atlas_occupancy"], 0.265625)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(st["tag_coverage"], 1.0)
        self.assertEqual(out["alias_map"]["f5"], "f4")
        self.assertEqual(out["placements"]["f7"],
                         {"x": 0, "y": 34, "width": 32,
                          "height": 32})

    def test_at_three_quarters(self):
        at = onianvil.onianvil_at(
            "anvil-demo", frames(), 4.0, 0.75,
            captions=captions(), atlas=dict(ATLAS),
            tags=tags())
        self.assertEqual(report_sha(at), AT_SHA)
        self.assertEqual(at["frame"], "f1")
        self.assertEqual(at["canonical"], "f0")
        self.assertTrue(at["is_alias"])
        self.assertEqual(at["progress"], 0.5)

    def test_at_out_of_range(self):
        with self.assertRaises(ValueError):
            onianvil.onianvil_at(
                "anvil-demo", frames(), 4.0, 4.5,
                captions=captions(), atlas=dict(ATLAS),
                tags=tags())

    def test_same_hash_different_dims_not_alias(self):
        rows = frames()[:1] + [
            dict(frames()[1], width=16, height=16)]
        out = onianvil.onianvil_compile(
            "t", rows, 1.0, captions=captions())
        self.assertEqual(out["stats"]["unique_frames"], 2)
        self.assertEqual(out["stats"]["aliases"], 0)

    def test_default_hold_and_atlas(self):
        rows = [dict(frames()[0])]
        del rows[0]["hold_s"]
        out = onianvil.onianvil_compile(
            "t", rows, 2.0, captions=captions())
        self.assertEqual(out["frames"][0]["hold_s"], 2.0)
        self.assertEqual(out["atlas"]["width"], 256)

    def test_structural_refusals(self):
        for args in [("", frames(), 4.0),
                     ("t", frames(), 0),
                     ("t", [{"label": "x"}], 4.0),
                     ("t", [dict(frames()[0], width=0)],
                      4.0)]:
            with self.assertRaises(ValueError):
                onianvil.onianvil_compile(
                    *args, captions=captions())
        with self.assertRaises(ValueError):
            onianvil.onianvil_compile(
                "t", frames(), 4.0,
                atlas={"width": 0})

    def test_render_text_hashes(self):
        args = ("anvil-demo", frames(), 4.0)
        kw = {"captions": captions(),
              "atlas": dict(ATLAS), "tags": tags()}
        self.assertEqual(text_sha(
            onianvil.onianvil_svg_text(*args, **kw)),
            SVG_SHA)
        self.assertEqual(text_sha(
            onianvil.onianvil_chapters_text(*args, **kw)),
            CHAPTERS_SHA)
        self.assertEqual(text_sha(
            onianvil.onianvil_manifest_text(*args, **kw)),
            MANIFEST_SHA)

    def test_png_bytes(self):
        png = onianvil.onianvil_png_bytes(
            "anvil-demo", frames(), 4.0,
            captions=captions(), atlas=dict(ATLAS),
            tags=tags())
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class OnianvilGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["onianvil_ready"])
        self.assertEqual(report["facts"]["aliases"], 3)

    def test_bad_report(self):
        report = report_of(bundle(licence="MIT",
                                  captions=[]))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(codes(report),
                         ["onianvil-licence",
                          "onianvil-caption-coverage"])

    def test_warn_report(self):
        report = report_of(bundle(
            frames=[dict(f, label="") for f in frames()]))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertEqual(codes(report),
                         ["onianvil-unlabelled"])

    def test_board_and_no_frames(self):
        self.assertIn("onianvil-board-undeclared",
                      codes(report_of(bundle(board={}))))
        self.assertIn("onianvil-no-frames",
                      codes(report_of(bundle(frames=[]))))

    def test_duplicate_and_bad_hash(self):
        dup = frames() + [dict(frames()[0])]
        self.assertIn("onianvil-duplicate-id",
                      codes(report_of(bundle(frames=dup))))
        bad = [dict(frames()[0], hash="zz")] + frames()[1:]
        self.assertIn("onianvil-bad-hash",
                      codes(report_of(bundle(frames=bad))))

    def test_bad_trim_and_slice(self):
        bad = [dict(frames()[0],
                    trim={"x": 30, "y": 0, "width": 8,
                          "height": 8},
                    slices=[{"id": "s", "x": 40, "y": 0,
                             "width": 4, "height": 4}])] \
            + frames()[1:]
        found = codes(report_of(bundle(frames=bad)))
        self.assertIn("onianvil-bad-trim", found)
        self.assertIn("onianvil-bad-slice", found)

    def test_atlas_overflow(self):
        report = report_of(bundle(
            atlas={"width": 64, "height": 32,
                   "padding": 2}))
        self.assertIn("onianvil-atlas-overflow",
                      codes(report))

    def test_unknown_tag_range_and_ref(self):
        bad_tags = tags() + [{"id": "x", "label": "x",
                              "from": 0, "to": 99}]
        self.assertIn(
            "onianvil-unknown-tag-range",
            codes(report_of(bundle(tags=bad_tags))))
        bad_frames = [dict(frames()[0], tags=["nope"])] \
            + frames()[1:]
        self.assertIn(
            "onianvil-unknown-tag-range",
            codes(report_of(bundle(frames=bad_frames))))

    def test_invalid_hold_and_timeline_outside(self):
        bad = [dict(f, hold_s=0) for f in frames()]
        self.assertIn("onianvil-invalid-hold",
                      codes(report_of(bundle(frames=bad))))
        long = [dict(f, hold_s=1.0) for f in frames()]
        self.assertIn(
            "onianvil-timeline-outside",
            codes(report_of(bundle(frames=long))))

    def test_warnings(self):
        rows = [dict(f, hash="%016d" % (i + 1))
                for i, f in enumerate(frames())]
        self.assertIn("onianvil-no-dedup",
                      codes(report_of(bundle(frames=rows))))
        same = [dict(f, hash="1111111111111111",
                     width=32, height=32)
                for f in frames()]
        self.assertIn(
            "onianvil-high-duplicate",
            codes(report_of(bundle(frames=same))))
        zero = [dict(frames()[0],
                     hash="0000000000000000")] \
            + frames()[1:]
        self.assertIn("onianvil-empty-frame",
                      codes(report_of(bundle(frames=zero))))
        extra = tags() + [{"id": "unused",
                           "label": "unused tag",
                           "from": 0, "to": 0}]
        self.assertIn("onianvil-unused-tag",
                      codes(report_of(bundle(tags=extra))))

    def test_rendered_mismatch_and_missing(self):
        data = bundle()
        data["rendered"] = copy.deepcopy(data["rendered"])
        data["rendered"]["title"] = "tampered"
        self.assertIn("onianvil-rendered-mismatch",
                      codes(report_of(data)))
        data = bundle()
        del data["rendered"]
        self.assertFalse(report_of(data)["onianvil_ready"])

    def test_status_and_invalid_input(self):
        self.assertIn(
            "onianvil-output-failed",
            codes(report_of(bundle(status="failed"))))
        self.assertIn(
            "onianvil-status-unknown",
            codes(report_of(bundle(status="done"))))
        data = bundle()
        data["duration_s"] = -1
        data["rendered"] = {"stale": True}
        self.assertIn("onianvil-invalid-input",
                      codes(report_of(data)))

    def test_waiver(self):
        data = bundle(
            frames=[dict(f, label="") for f in frames()],
            accepted=[{"code": "onianvil-unlabelled",
                       "reason": "ids are labels"}])
        report = report_of(data)
        self.assertEqual(report["waived"],
                         ["onianvil-unlabelled"])
        bad = bundle(accepted=[
            {"code": "onianvil-nope", "reason": "x"}])
        self.assertIn("onianvil-accept-unknown-code",
                      codes(report_of(bad)))

    def test_coverage_seven(self):
        cov = onianvil.onianvil_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(
            cov["guarantees"],
            ["declared", "frames", "dedup", "atlas",
             "timed", "captioned", "rendered"])

    def test_text_and_check(self):
        plan = onianvil.onianvil_plan(bundle())
        self.assertIn("SHIPS",
                      onianvil.onianvil_text(plan))
        self.assertTrue(
            onianvil.onianvil_check(plan)["ok"])


class OnianvilHandlerTests(unittest.TestCase):
    def test_handler_measure_and_declared(self):
        out = onianvil.HANDLERS["film.onianvil"](
            {"board": {"name": "anvil-demo"},
             "licence": "contract-only",
             "title": "anvil-demo", "frames": frames(),
             "duration_s": 4.0, "captions": captions(),
             "atlas": dict(ATLAS), "tags": tags()})
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["ok"])
        self.assertEqual(out["rendered"]["sha256"],
                         COMPILE_SHA)
        out = onianvil.HANDLERS["film.onianvil"](bundle())
        self.assertEqual(out["mode"], "declared")

    def test_handler_rejects(self):
        with self.assertRaises(ValueError):
            onianvil.HANDLERS["film.onianvil"]("x")
        with self.assertRaises(ValueError):
            onianvil.HANDLERS["film.onianvil"](
                {"title": "only"})

    def test_demo_file_hash(self):
        with open("examples/onianvil_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 257)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"],
            COMPILE_SHA)
        self.assertEqual(
            report_sha(demo["onianvil_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["onianvil_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["onianvil_failure"]),
            BAD_SHA)


class OnianvilRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.onianvil", onianvil.HANDLERS)
        self.assertIn("film.onianvil", onianvil.INFO)
        if "film.onianvil" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 294)
            plan = core.plan(
                "استيراد إطارات حذف تكرار أطلس "
                "onianvil aseprite atlas dedup")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.onianvil", ids)


if __name__ == "__main__":
    unittest.main()
