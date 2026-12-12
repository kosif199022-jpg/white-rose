"""اختبارات بوابة film.beatgrid (شبكة إيقاع ريل
بمحركين).

مقطع إثبات القلم الحي نفسه (beatgrid-demo:
4 لقطات footage/photo/drawn/endcard على
12 ثانية عند 120 BPM، قطع 3/3 على الشبكة،
4 طبقات منها مرسومة شفافة بألفا، صوت 9 ثوانٍ
يخفّض موسيقى 0.8 إلى 0.2 بتغطية 75%، غلاف
على s1، مجسّات 3/3، تعليقات كلمة-كلمة
بكلمتين مفتاحيتين وتغطية 100%)؛ حقائق
الإثبات معاد إنتاجها: عند 7.5 اللقطة s3
ونبضة 15 وطور 0 وكلمة layers ومخفّض بكسب
0.2، جاهز للشحن. التجميع 0912a7a9… والجيدة
afdbbbe7… والسيئة 7a8f26ad… (رخصة MIT
وتعليقات فارغة، خطآن) والتحذيرية 9dedd2f1…
(طبقة بطاقة نهاية بلا وسم) وat 7.5
‏015eab4e… وSVG ‏dfe88e2e… والفصول
8198bc2e… والبيان 63d36056… وتصدير JSON
‏c891726a… وCSV ‏93e054ea… وتقرير القلم
b97072a1… وdemo القلم 0ec442ad… كلها مطابقة
للقلم. PNG الخام 10a40662… وورقة القلم
المنشورة مركّبة 14a7eccd….
"""
import copy
import hashlib
import json
import unittest

from white_rose import beatgrid, core

GOOD_SHA = ("afdbbbe7fc08978d82dc2fb186cc9fe7acb9945"
            "f23394e65e21c79a3661ec22d")
BAD_SHA = ("7a8f26ad9e0ff4c806488a7eb477571ff4f7b084"
           "1f2d8e7007bbb3e97c99496b")
WARN_SHA = ("9dedd2f1649b15ffdff5576a44dd8bcf469cf23c"
            "ff6daf56bc5d5752ee07d8ea")
COMPILE_SHA = ("0912a7a992394eef7b9e911295cd6bb76f45c"
               "bf2968d55ded130d7df10e94b87")
AT_SHA = ("015eab4e5c57a0419a6ddf6671e5a450b5d4ce2c2"
          "0b313fce591ff1f1b905f90")
SVG_SHA = ("dfe88e2edd6ffa1404adda26c0cb3d2afcee929b"
           "428527f7c6945128a042c66b")
CHAPTERS_SHA = ("8198bc2e3f96d64876cb18a5bf30e69e18f6"
                "fd83f4185154d229ea66f4acc3e6")
MANIFEST_SHA = ("63d3605669505eadfdd37831c1f3ccf55b4a7"
                "853830c8bc3bbdd31d60210f59d")
EXPORT_JSON_SHA = ("c891726a9909997a4d2db63337e7b43ce6"
                   "75ee3b25a3b52d6be2d7d89f7bb0ca")
EXPORT_CSV_SHA = ("93e054ea6d6a93fb6852503041c857b44a9"
                  "030b23ea07cb00df734c234e821c7")
PNG_SHA = ("10a40662e83d19671538b9558e06bf2e6fa5c5897"
           "e5769e20cff17db3c9d56e7")


def shots():
    return [
        {"id": "s1", "label": "Harbour clips",
         "kind": "footage", "source": "own",
         "start_s": 0, "end_s": 3, "transition": "cut"},
        {"id": "s2", "label": "Paper harbour",
         "kind": "photo", "source": "own",
         "start_s": 3, "end_s": 6,
         "transition": "wipe"},
        {"id": "s3", "label": "Drawn skyline",
         "kind": "drawn", "source": "drawn",
         "start_s": 6, "end_s": 9, "transition": "cut"},
        {"id": "s4", "label": "End card",
         "kind": "endcard", "source": "drawn",
         "start_s": 9, "end_s": 12,
         "transition": "cut"}]


def layers():
    return [
        {"id": "head", "label": "Headline",
         "kind": "headline", "shot": "s1", "z": 1,
         "start_s": 0, "end_s": 3},
        {"id": "boat", "label": "Drawn boat",
         "kind": "drawn_transparent", "shot": "s2",
         "z": 2, "alpha": True, "start_s": 3,
         "end_s": 6},
        {"id": "chart", "label": "Beat chart",
         "kind": "chart", "shot": "s3", "z": 1,
         "start_s": 6, "end_s": 9},
        {"id": "card", "label": "Follow card",
         "kind": "endcard", "shot": "s4", "z": 1,
         "start_s": 9, "end_s": 12}]


def voice():
    return [{"start_s": 0, "end_s": 4.5,
             "label": "Voice A"},
            {"start_s": 4.5, "end_s": 9,
             "label": "Voice B"}]


def captions():
    return [{"start_s": 0, "end_s": 6,
             "text": "cut every shot on the beat",
             "key_word": "beat"},
            {"start_s": 6, "end_s": 12,
             "text": "drawn layers float over footage",
             "key_word": "drawn"}]


def probes():
    return [{"t_s": 1.5, "expect_shot": "s1"},
            {"t_s": 4.5, "expect_shot": "s2"},
            {"t_s": 7.5, "expect_shot": "s3"}]


def bundle(**over):
    data = {"board": {"name": "beatgrid-demo"},
            "licence": "contract-only",
            "title": "beatgrid-demo",
            "shots": shots(), "layers": layers(),
            "duration_s": 12.0, "fps": 30, "bpm": 120,
            "beat_offset_s": 0, "aspect": "9:16",
            "width": 1080, "height": 1920,
            "voice": voice(),
            "music": {"gain": 0.8, "duck_gain": 0.2,
                      "label": "Music"},
            "cover_s": 1.5, "probes": probes(),
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = beatgrid.beatgrid_compile(
            data["title"], data["shots"],
            data["layers"], data["duration_s"],
            **beatgrid._beatgrid_kwargs(data))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    data = bundle()
    return (("beatgrid-demo", shots(), layers(), 12.0),
            beatgrid._beatgrid_kwargs(data))


def report_of(data):
    return beatgrid.beatgrid_report(
        beatgrid.beatgrid_plan(data))


def codes_of(data):
    return {f["code"] for f in
            beatgrid.beatgrid_check(
                beatgrid.beatgrid_plan(
                    data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class BeatgridCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = beatgrid.beatgrid_compile(*args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["shots"], 4)
        self.assertEqual(st["layers"], 4)
        self.assertEqual(out["frames"], 360)
        self.assertEqual(st["cuts_on_grid"], 3)
        self.assertEqual(st["coverage"], 1.0)
        self.assertEqual(st["duck_coverage"], 0.75)
        self.assertEqual(st["cover_shot"], "s1")
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertTrue(st["ship_ready"])

    def test_kind_mix_and_beat(self):
        args, kwargs = args_kwargs()
        out = beatgrid.beatgrid_compile(*args, **kwargs)
        self.assertEqual(
            out["stats"]["kind_mix"],
            {"footage": 1, "photo": 1, "drawn": 1,
             "chart": 0, "wipe": 0, "endcard": 1})
        self.assertEqual(out["beat_s"], 0.5)
        self.assertEqual(out["stats"]["max_deviation_s"],
                         0.0)

    def test_off_beat_deviation_measured(self):
        rows = shots()
        rows[1]["start_s"] = 3.2
        rows[0]["end_s"] = 3.2
        out = beatgrid.beatgrid_compile(
            "t", rows, layers(), 12.0,
            **beatgrid._beatgrid_kwargs(bundle()))
        self.assertIn("s2",
                      out["stats"]["off_beat_block"])

    def test_at_7_5_state(self):
        args, kwargs = args_kwargs()
        hit = beatgrid.beatgrid_at(*args, 7.5, **kwargs)
        self.assertEqual(hit["sha256"], AT_SHA)
        self.assertEqual(hit["shot_id"], "s3")
        self.assertEqual(hit["beat_index"], 15)
        self.assertEqual(hit["beat_phase"], 0.0)
        self.assertTrue(hit["ducked"])
        self.assertEqual(hit["music_gain"], 0.2)
        self.assertEqual(hit["caption"]["word"],
                         "layers")
        self.assertFalse(hit["caption"]["key_active"])

    def test_at_key_word_active(self):
        args, kwargs = args_kwargs()
        hit = beatgrid.beatgrid_at(*args, 6.5, **kwargs)
        self.assertEqual(hit["caption"]["word"],
                         "drawn")
        self.assertTrue(hit["caption"]["key_active"])

    def test_at_pure_and_deterministic(self):
        args, kwargs = args_kwargs()
        first = beatgrid.beatgrid_at(*args, 5.0,
                                     **kwargs)
        beatgrid.beatgrid_at(*args, 1.0, **kwargs)
        again = beatgrid.beatgrid_at(*args, 5.0,
                                     **kwargs)
        self.assertEqual(first, again)

    def test_at_outside_refused(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            beatgrid.beatgrid_at(*args, 13.0, **kwargs)
        with self.assertRaises(ValueError):
            beatgrid.beatgrid_at(*args, -1.0, **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            beatgrid.beatgrid_compile(
                "", shots(), layers(), 12.0)
        with self.assertRaises(ValueError):
            beatgrid.beatgrid_compile(
                "t", shots(), layers(), 0)
        with self.assertRaises(ValueError):
            beatgrid.beatgrid_compile(
                "t", "nope", layers(), 12.0)
        with self.assertRaises(ValueError):
            beatgrid.beatgrid_compile(
                "t", ["nope"], layers(), 12.0)
        with self.assertRaises(ValueError):
            beatgrid.beatgrid_compile(
                "t", shots(), ["nope"], 12.0)

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            beatgrid.beatgrid_svg_text(
                *args, **kwargs)), SVG_SHA)
        self.assertEqual(text_sha(
            beatgrid.beatgrid_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            beatgrid.beatgrid_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)
        self.assertEqual(text_sha(
            beatgrid.beatgrid_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        self.assertEqual(text_sha(
            beatgrid.beatgrid_export_csv_text(
                *args, **kwargs)), EXPORT_CSV_SHA)

    def test_export_contents(self):
        args, kwargs = args_kwargs()
        payload = json.loads(
            beatgrid.beatgrid_export_json_text(
                *args, **kwargs))
        self.assertEqual(payload["stats"]["shots"], 4)
        self.assertTrue(payload["stats"]["ship_ready"])
        csv_text = beatgrid.beatgrid_export_csv_text(
            *args, **kwargs)
        self.assertIn("s3,drawn,drawn,6.000,9.000",
                      csv_text)
        svg = beatgrid.beatgrid_svg_text(*args, **kwargs)
        self.assertIn('id="shot-s3"', svg)
        self.assertIn('id="layer-boat"', svg)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = beatgrid.beatgrid_png_bytes(*args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class BeatgridGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)

    def test_bad_report(self):
        report = report_of(
            bundle(licence="MIT", captions=[]))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            set(report["by_code"]),
            {"beatgrid-licence",
             "beatgrid-caption-coverage"})

    def test_warn_report(self):
        rows = layers()
        rows[-1]["label"] = ""
        report = report_of(bundle(layers=rows))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)

    def test_duplicate_block(self):
        rows = shots()
        rows.append(dict(rows[0]))
        self.assertIn("beatgrid-duplicate-id",
                      codes_of(bundle(shots=rows)))

    def test_bad_shot_and_layer_block(self):
        rows = shots()
        rows[0]["kind"] = "hologram"
        self.assertIn("beatgrid-bad-input",
                      codes_of(bundle(shots=rows)))

    def test_overlap_and_outside_block(self):
        rows = shots()
        rows.append({"id": "extra", "label": "Extra",
                     "kind": "footage", "source": "own",
                     "start_s": 2, "end_s": 20})
        codes = codes_of(bundle(shots=rows))
        self.assertIn("beatgrid-overlap", codes)
        self.assertIn("beatgrid-outside", codes)

    def test_nonlocal_and_upload_block(self):
        rows = shots()
        rows[0]["source"] = "ai"
        rows[1]["uploads"] = True
        self.assertIn("beatgrid-nonlocal",
                      codes_of(bundle(shots=rows)))

    def test_off_beat_block_and_warn(self):
        rows = shots()
        rows[1]["start_s"] = 3.2
        rows[0]["end_s"] = 3.2
        self.assertIn("beatgrid-off-beat",
                      codes_of(bundle(shots=rows)))
        rows = shots()
        rows[1]["start_s"] = 3.05
        rows[0]["end_s"] = 3.05
        self.assertIn("beatgrid-off-beat-warn",
                      codes_of(bundle(shots=rows)))

    def test_unknown_ref_alpha_zclash_block(self):
        rows = layers()
        rows[0]["shot"] = "nope"
        rows[1]["alpha"] = False
        rows[2]["z"] = 2
        rows[2]["start_s"] = 5
        codes = codes_of(bundle(layers=rows))
        self.assertIn("beatgrid-unknown-ref", codes)
        self.assertIn("beatgrid-alpha", codes)
        self.assertIn("beatgrid-z-clash", codes)

    def test_mix_and_cover_block(self):
        codes = codes_of(bundle(
            music={"gain": 0.2, "duck_gain": 0.8},
            cover_s=99))
        self.assertIn("beatgrid-mix", codes)
        self.assertIn("beatgrid-cover", codes)

    def test_key_word_block(self):
        caps = captions()
        caps[0]["key_word"] = "missing"
        self.assertIn("beatgrid-key-word",
                      codes_of(bundle(captions=caps)))

    def test_probe_mismatch_and_unknown_block(self):
        bad = [{"t_s": 1.5, "expect_shot": "s3"},
               {"t_s": 4.5, "expect_shot": "nope"}]
        codes = codes_of(bundle(probes=bad))
        self.assertIn("beatgrid-probe-mismatch", codes)
        self.assertIn("beatgrid-unknown-probe", codes)

    def test_format_and_empty_block(self):
        self.assertIn("beatgrid-format",
                      codes_of(bundle(fps=12)))
        self.assertIn("beatgrid-format",
                      codes_of(bundle(bpm=300)))
        self.assertIn("beatgrid-empty",
                      codes_of(bundle(shots=[],
                                      layers=[])))

    def test_gap_and_no_endcard_warn(self):
        rows = shots()
        rows[-1]["kind"] = "footage"
        rows[1]["start_s"] = 3.5
        codes = codes_of(bundle(shots=rows))
        self.assertIn("beatgrid-gap", codes)
        self.assertIn("beatgrid-no-endcard", codes)

    def test_mix_and_cover_warn(self):
        codes = codes_of(bundle(music=None,
                                cover_s=None))
        self.assertIn("beatgrid-mix-warn", codes)
        self.assertIn("beatgrid-cover-warn", codes)

    def test_timeline_and_fast_caption(self):
        caps = [{"start_s": 0, "end_s": 20,
                 "text": " ".join(["word"] * 90),
                 "key_word": "word"}]
        codes = codes_of(bundle(captions=caps))
        self.assertIn("beatgrid-timeline-outside",
                      codes)

    def test_board_and_status_block(self):
        self.assertIn("beatgrid-board-undeclared",
                      codes_of(bundle(board={})))
        self.assertIn("beatgrid-output-failed",
                      codes_of(bundle(status="failed")))
        self.assertIn("beatgrid-status-unknown",
                      codes_of(bundle(status="maybe")))

    def test_invalid_input_blocks(self):
        self.assertIn("beatgrid-invalid-input",
                      codes_of(bundle(duration_s="soon")))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn("beatgrid-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        data = bundle(licence="MIT", captions=[])
        data["accepted"] = [
            {"code": "beatgrid-licence",
             "reason": "owner accepted the licence note"},
            {"code": "beatgrid-caption-coverage",
             "reason": "silent reel by design"}]
        report = report_of(data)
        self.assertTrue(report["ok"])
        self.assertEqual(len(report["waived"]), 2)

    def test_coverage_seven(self):
        coverage = beatgrid.beatgrid_coverage()
        self.assertEqual(coverage["total"], 7)
        self.assertEqual(coverage["enforced"], 7)
        self.assertEqual(
            coverage["guarantees"],
            ["declared", "shots", "beatgrid", "layers",
             "mix", "captions", "totals"])

    def test_text_and_check(self):
        plan = beatgrid.beatgrid_plan(bundle())
        check = beatgrid.beatgrid_check(plan)
        self.assertTrue(check["ok"])
        text = beatgrid.beatgrid_text(plan)
        self.assertIn("beatgrid: 0 error(s)", text)
        self.assertIn("SHIPS", text)

    def test_handler_measure_and_declared(self):
        handler = beatgrid.HANDLERS["film.beatgrid"]
        data = bundle()
        del data["rendered"]
        measured = handler(data)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["beatgrid_ready"])
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        self.assertEqual(declared["capability"],
                         "film.beatgrid")

    def test_handler_rejects(self):
        handler = beatgrid.HANDLERS["film.beatgrid"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})

    def test_demo_file_hash(self):
        with open("examples/beatgrid_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 294)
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
            report_sha(demo["beatgrid_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["beatgrid_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["beatgrid_failure"]),
            BAD_SHA)


class BeatgridRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.beatgrid", beatgrid.HANDLERS)
        self.assertIn("film.beatgrid", beatgrid.INFO)
        if "film.beatgrid" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 375)
            plan = core.plan(
                "شبكة إيقاع ريل محركين قطع نبضة "
                "موسيقى مخفضة صوت كلمة مفتاحية غلاف "
                "طبقة مرسومة ألفا مجس beatgrid "
                "two-engine reel bpm grid cuts "
                "ducking key word cover alpha drawn "
                "layer probe invokard")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.beatgrid", ids)


class BeatgridExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = captions()[:1]
        out = beatgrid.beatgrid_compile(*args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_no_captions_zero_coverage(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = []
        out = beatgrid.beatgrid_compile(*args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.0)

    def test_no_probes(self):
        args, kwargs = args_kwargs()
        kwargs["probes"] = []
        out = beatgrid.beatgrid_compile(*args, **kwargs)
        self.assertEqual(len(out["probes"]), 0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        rows = shots()
        snapshot = copy.deepcopy(rows)
        beatgrid.beatgrid_compile(
            "beatgrid-demo", rows, layers(), 12.0,
            **beatgrid._beatgrid_kwargs(bundle()))
        self.assertEqual(rows, snapshot)

    def test_beat_offset_shifts_grid(self):
        rows = shots()
        for row in rows[1:]:
            row["start_s"] += 0.25
            row["end_s"] += 0.25
        rows[0]["end_s"] += 0.25
        out = beatgrid.beatgrid_compile(
            "t", rows, layers(), 12.25,
            beat_offset_s=0.25,
            captions=captions())
        self.assertEqual(
            out["stats"]["off_beat_block"], [])

    def test_voice_outside_and_deep_duck(self):
        codes = codes_of(bundle(
            voice=[{"start_s": 0, "end_s": 20}],
            music={"gain": 0.8, "duck_gain": 0.01}))
        self.assertIn("beatgrid-voice-outside", codes)
        self.assertIn("beatgrid-mix-warn", codes)

    def test_fast_caption_warns(self):
        caps = [{"start_s": 0, "end_s": 12,
                 "text": " ".join(["word"] * 60),
                 "key_word": "word"}]
        self.assertIn("beatgrid-fast-caption",
                      codes_of(bundle(captions=caps)))

    def test_aspect_size_mismatch_format(self):
        self.assertIn("beatgrid-format",
                      codes_of(bundle(width=1920,
                                      height=1080)))


if __name__ == "__main__":
    unittest.main()
