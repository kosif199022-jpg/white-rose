"""اختبارات بوابة film.htmltl (الخط الزمني HTML).

مقطع إثبات القلم الحي نفسه (htmltl-demo: صفحة
index.html ببصمة page1 مقاس 1080x1920 حتمية،
3 مشاهد تبلط 12 ثانية، 4 عناصر موقّتة، أصلان
محليان مبصومان منهما خط، تعليقات تغطية 100%،
مجسّات 2/2)؛ حقائق الإثبات معاد إنتاجها: عند
ثانية واحدة إطار 30 ومشهد s1 وعنصران bg وtitle
وتعليق The harbour wakes، جاهز للشحن.
التجميع cca68e42… والجيدة 3293504d… والسيئة
0c05808a… (رخصة MIT وتعليقات فارغة، خطآن)
والتحذيرية 507a9944… (مشهد بلا وسم) وat ‏1s
‏68ac9f3a… وSVG ‏6b7ee9a0… والفصول e8ebd80d…
والبيان 4c41763a… وتصدير JSON ‏179e71ed…
وCSV ‏d0e82ecc… وتقرير القلم afef3a7e… وdemo
القلم 08efeb46… كلها مطابقة للقلم. ورقة القلم
المنشورة 769b6ea7….
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, htmltl

GOOD_SHA = ("3293504d9dc2d5c8f8ec35a916c50e11ddd1"
            "42ca4763ae5f0899a611fe61bf4f")
BAD_SHA = ("0c05808aebf7464accc03155bf321477b1b6e"
           "eed2eb855f5d65703588c5bdd75")
WARN_SHA = ("507a99444991d6bdcc62162a1caf565dd2017"
            "de567f4d5dcd0c84169c16b14dc")
COMPILE_SHA = ("cca68e4294fe2b54cb33b2b62db97fd4629"
               "cee3b8f1a90d795a471b12ef6a16b")
AT_SHA = ("68ac9f3a6d4763df4f800fad82ceffff3479ae"
          "8fe7d83e5a6a70fc0968ce27b1")
SVG_SHA = ("6b7ee9a0c3fb342ff9e5ce938c7661f55328d3"
           "b0aba973b4ccfc4459a94a2350")
CHAPTERS_SHA = ("e8ebd80df3f9c352cfce82913bb32b2fd0"
                "aa8baea845763294c77b04d14e111f")
MANIFEST_SHA = ("4c41763a462309a7aabe3d55f0b72433d7"
                "a7c7b2cbab792c2ef79e5cb57bf7dc")
EXPORT_JSON_SHA = ("179e71ede46d6b4743694f6b067a6733"
                   "33fe5d2ada54c85df97876f6fd7db30e")
EXPORT_CSV_SHA = ("d0e82ecc92e701c9b8282b239c4176189"
                  "a3f6e3874a97d8b367fe59063799e58")
PNG_SHA = ("720c146dc3a93cab5ecb41e60019e8f00c82b4"
           "7b07801a4217b55d0c31409d83")


def page():
    return {"file": "index.html", "hash": "page1",
            "width": 1080, "height": 1920,
            "deterministic": True}


def scenes():
    return [
        {"id": "s1", "label": "Open", "start_s": 0,
         "end_s": 4, "copy": "The harbour wakes"},
        {"id": "s2", "label": "Drift", "start_s": 4,
         "end_s": 8, "copy": "Boats drift out"},
        {"id": "s3", "label": "Light", "start_s": 8,
         "end_s": 12, "copy": "Light on water"}]


def bundle(**over):
    data = {"board": {"name": "htmltl-demo"},
            "licence": "contract-only",
            "title": "htmltl-demo",
            "page": page(), "scenes": scenes(),
            "duration_s": 12.0, "fps": 30,
            "elements": [
                {"id": "bg", "label": "Backdrop",
                 "scene": "s1", "kind": "image",
                 "start_s": 0, "end_s": 4, "z": 0,
                 "animation": "scale",
                 "easing": "linear"},
                {"id": "title", "label": "Title",
                 "scene": "s1", "kind": "text",
                 "start_s": 0.5, "end_s": 3.5,
                 "z": 2, "animation": "fade",
                 "easing": "ease_out"},
                {"id": "card", "label": "Card",
                 "scene": "s2", "kind": "shape",
                 "start_s": 4, "end_s": 8, "z": 1,
                 "animation": "slide",
                 "easing": "ease_in_out"},
                {"id": "outro", "label": "Outro",
                 "scene": "s3", "kind": "text",
                 "start_s": 8.5, "end_s": 11.5,
                 "z": 2, "animation": "fade",
                 "easing": "ease_in"}],
            "assets": [
                {"id": "font1", "label": "Amiri",
                 "kind": "font",
                 "src": "fonts/amiri.woff2",
                 "hash": "f1"},
                {"id": "img1", "label": "Harbour",
                 "kind": "image",
                 "src": "img/harbour.png",
                 "hash": "i1"}],
            "captions": [
                {"start_s": i * 2, "end_s": i * 2 + 2,
                 "text": t}
                for i, t in enumerate([
                    "The harbour wakes",
                    "Boats drift out",
                    "Light on water",
                    "Morning tide rises",
                    "Sails catch wind",
                    "Day begins now"])],
            "exports": [
                {"id": "e1", "label": "Reel",
                 "kind": "mp4", "fps": 30,
                 "width": 1080, "height": 1920},
                {"id": "e2", "label": "Subs",
                 "kind": "srt", "fps": 30}],
            "probes": [
                {"t_s": 1.0, "expect_scene": "s1",
                 "expect_element": "title"},
                {"t_s": 6.0, "expect_scene": "s2",
                 "expect_element": "card"}],
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = htmltl.htmltl_compile(
            data["title"], data["page"],
            data["scenes"],
            **htmltl._htmltl_kwargs(data))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    data = bundle()
    return ((data["title"], data["page"],
             data["scenes"]),
            htmltl._htmltl_kwargs(data))


def report_of(data):
    return htmltl.htmltl_report(
        htmltl.htmltl_plan(data))


def codes_of(data):
    return {f["code"] for f in htmltl.htmltl_check(
        htmltl.htmltl_plan(data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class HtmltlCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = htmltl.htmltl_compile(*args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["scenes"], 3)
        self.assertEqual(st["elements"], 4)
        self.assertEqual(st["assets"], 2)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(out["frames"], 360)
        self.assertTrue(st["ship_ready"])

    def test_at_1s_state(self):
        args, kwargs = args_kwargs()
        at = htmltl.htmltl_at(*args, 1.0, **kwargs)
        self.assertEqual(report_sha(at), AT_SHA)
        self.assertEqual(at["frame"], 30)
        self.assertEqual(at["scene"], "s1")
        self.assertEqual(
            [r["id"] for r in at["elements"]],
            ["bg", "title"])
        self.assertEqual(at["caption"],
                         "The harbour wakes")

    def test_at_pure_and_deterministic(self):
        args, kwargs = args_kwargs()
        self.assertEqual(
            htmltl.htmltl_at(*args, 1.0, **kwargs),
            htmltl.htmltl_at(*args, 1.0, **kwargs))

    def test_at_outside_refused(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            htmltl.htmltl_at(*args, 12.0, **kwargs)
        with self.assertRaises(ValueError):
            htmltl.htmltl_at(*args, -1.0, **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            htmltl.htmltl_compile("", page(), scenes())
        with self.assertRaises(ValueError):
            htmltl.htmltl_compile("x", "no", scenes())
        with self.assertRaises(ValueError):
            htmltl.htmltl_compile("x", page(), "no")
        with self.assertRaises(ValueError):
            htmltl.htmltl_compile(
                "x", page(), scenes(), fps="fast")

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            htmltl.htmltl_svg_text(*args, **kwargs)),
            SVG_SHA)
        self.assertEqual(text_sha(
            htmltl.htmltl_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            htmltl.htmltl_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)

    def test_export_contents(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            htmltl.htmltl_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        csv = htmltl.htmltl_export_csv_text(
            *args, **kwargs)
        self.assertEqual(text_sha(csv), EXPORT_CSV_SHA)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = htmltl.htmltl_png_bytes(*args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)

    def test_good_report(self):
        report = report_of(bundle())
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["htmltl_ready"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)

    def test_bad_report(self):
        report = report_of(bundle(licence="MIT",
                                  captions=[]))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            set(report["by_code"]),
            {"htmltl-licence",
             "htmltl-caption-coverage"})

    def test_warn_report(self):
        rows = scenes()
        rows[0]["label"] = ""
        report = report_of(bundle(scenes=rows))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertEqual(report["warnings"], 1)
        self.assertTrue(report["ok"])

    def test_remote_page_block(self):
        data = page()
        data["file"] = "https://example.com/index.html"
        self.assertIn("htmltl-page",
                      codes_of(bundle(page=data)))

    def test_nondeterministic_block(self):
        data = page()
        data["uses_random"] = True
        self.assertIn("htmltl-page",
                      codes_of(bundle(page=data)))
        data = page()
        data["uses_wallclock"] = True
        self.assertIn("htmltl-page",
                      codes_of(bundle(page=data)))

    def test_unhashed_page_block(self):
        data = page()
        data["hash"] = ""
        self.assertIn("htmltl-page",
                      codes_of(bundle(page=data)))

    def test_tiling_gap_block(self):
        rows = scenes()
        rows[1]["start_s"] = 5
        self.assertIn("htmltl-scenes",
                      codes_of(bundle(scenes=rows)))

    def test_missing_copy_block(self):
        rows = scenes()
        rows[0]["copy"] = ""
        self.assertIn("htmltl-scenes",
                      codes_of(bundle(scenes=rows)))

    def test_duplicate_scene_block(self):
        rows = scenes()
        rows[1]["id"] = "s1"
        self.assertIn("htmltl-scenes",
                      codes_of(bundle(scenes=rows)))

    def test_short_scene_warns(self):
        rows = scenes()
        rows[0]["end_s"] = 0.5
        rows[1]["start_s"] = 0.5
        self.assertIn("htmltl-short-scene",
                      codes_of(bundle(scenes=rows)))

    def test_element_unknown_scene_block(self):
        data = bundle()
        data["elements"][0]["scene"] = "s99"
        self.assertIn("htmltl-elements", codes_of(
            bundle(elements=data["elements"])))

    def test_element_outside_scene_block(self):
        data = bundle()
        data["elements"][1]["end_s"] = 5
        self.assertIn("htmltl-elements", codes_of(
            bundle(elements=data["elements"])))

    def test_element_bad_kind_block(self):
        data = bundle()
        data["elements"][0]["kind"] = "hologram"
        self.assertIn("htmltl-elements", codes_of(
            bundle(elements=data["elements"])))

    def test_z_clash_block(self):
        data = bundle()
        data["elements"][1]["z"] = 0
        self.assertIn("htmltl-elements", codes_of(
            bundle(elements=data["elements"])))

    def test_remote_asset_block(self):
        data = bundle()
        data["assets"][1]["src"] = \
            "https://example.com/harbour.png"
        self.assertIn("htmltl-assets", codes_of(
            bundle(assets=data["assets"])))

    def test_missing_font_block(self):
        data = bundle()
        assets = [a for a in data["assets"]
                  if a["kind"] != "font"]
        self.assertIn("htmltl-assets",
                      codes_of(bundle(assets=assets)))

    def test_asset_missing_hash_block(self):
        data = bundle()
        data["assets"][0]["hash"] = ""
        self.assertIn("htmltl-assets", codes_of(
            bundle(assets=data["assets"])))

    def test_big_chunk_block(self):
        caps = [{"start_s": 0, "end_s": 12,
                 "text": " ".join(["word"] * 40)}]
        self.assertIn("htmltl-caption-chunk",
                      codes_of(bundle(captions=caps)))

    def test_export_fps_mismatch_block(self):
        data = bundle()
        data["exports"][0]["fps"] = 24
        self.assertIn("htmltl-exports", codes_of(
            bundle(exports=data["exports"])))

    def test_export_size_mismatch_block(self):
        data = bundle()
        data["exports"][0]["width"] = 720
        self.assertIn("htmltl-exports", codes_of(
            bundle(exports=data["exports"])))

    def test_missing_mp4_block(self):
        data = bundle()
        self.assertIn("htmltl-exports",
                      codes_of(bundle(
                          exports=data["exports"][1:])))

    def test_probe_mismatch_and_unknown_block(self):
        probes = [{"t_s": 1.0, "expect_scene": "s3",
                   "expect_element": "outro"},
                  {"t_s": 99.0, "expect_scene": "s1"}]
        codes = codes_of(bundle(probes=probes))
        self.assertIn("htmltl-probe-mismatch", codes)
        self.assertIn("htmltl-unknown-probe", codes)

    def test_format_and_empty_block(self):
        self.assertIn("htmltl-format",
                      codes_of(bundle(fps=13)))
        self.assertIn("htmltl-empty",
                      codes_of(bundle(scenes=[])))

    def test_timeline_and_fast_caption(self):
        caps = [{"start_s": 0, "end_s": 30,
                 "text": " ".join(["word"] * 200)}]
        codes = codes_of(bundle(captions=caps))
        self.assertIn("htmltl-timeline-outside", codes)
        self.assertIn("htmltl-fast-caption", codes)

    def test_board_and_status_block(self):
        self.assertIn("htmltl-board-undeclared",
                      codes_of(bundle(board={})))
        self.assertIn("htmltl-status-unknown",
                      codes_of(bundle(status="weird")))
        self.assertIn("htmltl-output-failed",
                      codes_of(bundle(status="failed")))

    def test_invalid_input_blocks(self):
        self.assertIn("htmltl-invalid-input",
                      codes_of(bundle(page="no")))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                title="other")
        self.assertIn("htmltl-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        rows = scenes()
        rows[0]["label"] = ""
        data = bundle(scenes=rows, accepted=[
            {"code": "htmltl-unlabelled",
             "reason": "open label in credits"}])
        report = report_of(data)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        cov = htmltl.htmltl_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(
            cov["guarantees"],
            ["declared", "page", "scenes",
             "elements", "assets", "captions",
             "totals"])

    def test_text_and_check(self):
        plan = htmltl.htmltl_plan(bundle())
        self.assertTrue(htmltl.htmltl_check(plan)["ok"])
        self.assertIn("SHIPS", htmltl.htmltl_text(plan))

    def test_handler_measure_and_declared(self):
        handler = htmltl.HANDLERS["film.htmltl"]
        data = bundle()
        del data["rendered"]
        measured = handler(data)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["htmltl_ready"])
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = htmltl.HANDLERS["film.htmltl"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})

    def test_demo_file_hash(self):
        with open("examples/htmltl_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 313)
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
            report_sha(demo["htmltl_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["htmltl_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["htmltl_failure"]), BAD_SHA)


class HtmltlRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.htmltl", htmltl.HANDLERS)
        self.assertIn("film.htmltl", htmltl.INFO)
        if "film.htmltl" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 408)
            plan_dict = core.plan(
                "خط زمني صفحة مشاهد عناصر موقتة "
                "أصول محلية حتمي htmltl OpenMotion")
            ids = [s["id"] for s in plan_dict["steps"]]
            self.assertIn("film.htmltl", ids)


class HtmltlExtraTests(unittest.TestCase):
    def test_no_probes(self):
        args, kwargs = args_kwargs()
        kwargs["probes"] = []
        out = htmltl.htmltl_compile(*args, **kwargs)
        self.assertEqual(len(out["probes"]), 0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        rows = scenes()
        snapshot = copy.deepcopy(rows)
        htmltl.htmltl_compile(
            "htmltl-demo", page(), rows,
            **htmltl._htmltl_kwargs(bundle()))
        self.assertEqual(rows, snapshot)

    def test_probe_scenes(self):
        args, kwargs = args_kwargs()
        out = htmltl.htmltl_compile(*args, **kwargs)
        self.assertTrue(all(r["passed"]
                            for r in out["probes"]))

    def test_unlabelled_asset_warns(self):
        data = bundle()
        data["assets"][0]["label"] = ""
        self.assertIn("htmltl-unlabelled", codes_of(
            bundle(assets=data["assets"])))


if __name__ == "__main__":
    unittest.main()
