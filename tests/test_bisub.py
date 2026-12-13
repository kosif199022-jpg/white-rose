"""اختبارات بوابة film.bisub (مراجعة الترجمة
ثنائية اللغة، run 121).

مسارا إشارات ومسرد وتعليقات إثبات القلم الحي
نفسها (عرض فجر: تحية ووعد وختام، مسرد
qalam/pen)؛ قاموس التجميع وهاشه والتقرير
الجيد والتحذيري وSVG والفصول والبيان معاد
إنتاجها حرفيًا: التجميع 6dd9ed57… والجيدة
4f1a5d23… والتحذيرية d3312272… (مصدر بلا
عناوين). السيئة (رخصة MIT وهدف t3 خارج
الخط) خطآن وتحذير إزاحة بنفس الأكواد
والرسائل، لكن هاش حقائقها عندنا ca5c682b…
مقابل 83ee0cee… عند القلم: متغير الحالة
السيئة الدقيق غير قابل للاشتقاق من ملفات
الإثبات المنشورة وحدها. PNG الخام
808b0150… وورقة القلم المنشورة مركّبة.
"""
import hashlib
import json
import unittest

from white_rose import bisub, core

PEN_GOOD_SHA = ("4f1a5d23a83024ddba08eadcd7d1bdb0a"
                "e9d5bc2e970bf5bb60868ebfc33d0d7")
PEN_WARN_SHA = ("d3312272c8ac4f3db0cf1f609aa760f49"
                "e344fab9d83bfe2520c4908ee40c514")
PEN_COMPILE_SHA = ("6dd9ed575da28342eb795385d05fccbc"
                   "bcd704707bf5e4cb01b940cf8ab39f63")
PEN_WARN_FACTS_SHA = ("8b4fa40ef66a454b6a13050b49bbdc9"
                      "b9674d0d46658e756d7a8f8a7528fca0f")
BAD_FACTS_SHA = ("ca5c682b8a03f992a898784d4221213cc"
                 "8ed4836f5a3886dcc59d51d940413fa")
PEN_SVG_SHA = ("68eba4114e364789fab3b44c7a4e5f954d"
               "db47cc4721ca046a47924b39b868dd")
PEN_CHAPTERS_SHA = ("265a46ab16c8594118d4f58ae60dcd1e"
                    "c22f59dd6e77af3e593a0353602d4d64")
PEN_MANIFEST_SHA = ("98263dc1f2881b07383a74b5495476b"
                    "196361bee1a74e035dda48e33e49af363")
PNG_SHA = ("808b01506cfeb3e3a3044a1bdeabfb975974b5"
           "5b4ec841cb9282d3d08b952ce3")


def source_cues():
    return [{"id": "s1", "label": "greeting",
             "text": "sabah al-khayr, ya sadiqi",
             "start_s": 0, "end_s": 3},
            {"id": "s2", "label": "promise",
             "text": "sa-ataallam 3 khutuwat "
                     "bi-l-qalam",
             "start_s": 3, "end_s": 5.5},
            {"id": "s3", "label": "close",
             "text": "ila al-liqa ghadan",
             "start_s": 5.5, "end_s": 8}]


def target_cues():
    return [{"id": "t1", "label": "greeting",
             "text": "Good morning, my friend",
             "start_s": 0, "end_s": 3},
            {"id": "t2", "label": "promise",
             "text": "I will learn 3 steps with "
                     "the pen",
             "start_s": 3, "end_s": 5.5},
            {"id": "t3", "label": "close",
             "text": "See you tomorrow",
             "start_s": 5.5, "end_s": 8}]


def glossary():
    return [{"source": "qalam", "target": "pen"}]


def captions():
    return [{"start_s": 0, "end_s": 4,
             "text": "good morning friend"},
            {"start_s": 4, "end_s": 8,
             "text": "learn steps see you"}]


def bundle(**over):
    data = {"board": {"name": "dawn-demo"},
            "licence": "contract-only",
            "title": "dawn-demo",
            "source_cues": source_cues(),
            "target_cues": target_cues(),
            "glossary": glossary(),
            "duration_s": 8.0,
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = bisub.bisub_compile(
            data["title"], data["source_cues"],
            data["target_cues"], data["glossary"],
            data["duration_s"],
            captions=data["captions"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class BisubCompileTests(unittest.TestCase):
    def compile(self, src=None, tgt=None, gloss=None,
                **kw):
        kw.setdefault("captions", captions())
        return bisub.bisub_compile(
            "dawn-demo",
            source_cues() if src is None else src,
            target_cues() if tgt is None else tgt,
            glossary() if gloss is None else gloss,
            8.0, **kw)

    def test_pen_compile_sha(self):
        self.assertEqual(self.compile()["sha256"],
                         PEN_COMPILE_SHA)

    def test_stats(self):
        st = self.compile()["stats"]
        self.assertEqual(
            (st["source_cues"], st["target_cues"],
             st["pairs"], st["glossary_hits"]),
            (3, 3, 3, 1))
        self.assertEqual(st["paired_source_coverage"],
                         1.0)
        self.assertEqual(st["source_coverage"], 1.0)
        self.assertEqual(st["max_source_cps"], 13.2)
        self.assertEqual(st["duplicate_starts"], 0)

    def test_pair_measurement(self):
        pair = self.compile()["pairs"][1]
        self.assertEqual(
            (pair["source"], pair["target"]),
            ("s2", "t2"))
        self.assertEqual(pair["overlap_ratio"], 1.0)
        self.assertEqual(pair["char_ratio"], 1.0)
        self.assertEqual(pair["source_numbers"], ["3"])
        self.assertTrue(pair["numbers_match"])
        self.assertEqual(pair["glossary_hits"],
                         ["qalam"])

    def test_pairing_by_largest_overlap(self):
        tgt = target_cues()
        tgt[1] = dict(tgt[1], start_s=4.5, end_s=7)
        pair = self.compile(tgt=tgt)["pairs"][1]
        self.assertEqual(pair["target"], "t2")
        self.assertEqual(pair["overlap_s"], 1.0)
        self.assertEqual(pair["start_offset_s"], 1.5)

    def test_at_pair(self):
        hit = bisub.bisub_at(
            "dawn-demo", source_cues(), target_cues(),
            glossary(), 8.0, 4.0, captions=captions())
        self.assertEqual(
            (hit["source"], hit["target"]), ("s2", "t2"))
        self.assertEqual(hit["char_ratio"], 1.0)

    def test_at_out_of_range(self):
        for bad_t in (8.0, -1.0):
            with self.assertRaises(ValueError):
                bisub.bisub_at(
                    "dawn-demo", source_cues(),
                    target_cues(), glossary(), 8.0,
                    bad_t, captions=captions())

    def test_unpaired_empty_untranslated_stats(self):
        tgt = target_cues()[:2]
        tgt[0] = dict(tgt[0],
                      text=source_cues()[0]["text"])
        tgt[1] = dict(tgt[1], text="")
        st = self.compile(tgt=tgt)["stats"]
        self.assertEqual(st["unpaired_source"], ["s3"])
        self.assertEqual(st["untranslated"], ["s1"])
        self.assertEqual(st["empty_target"], ["s2"])

    def test_number_glossary_char_stats(self):
        tgt = target_cues()
        tgt[1] = dict(tgt[1],
                      text="I will learn many steps")
        st = self.compile(tgt=tgt)["stats"]
        self.assertEqual(st["number_mismatch"], ["s2"])
        self.assertEqual(st["glossary_misses"], ["s2"])
        self.assertEqual(st["glossary_hits"], 0)

    def test_offset_fast_overlap_stats(self):
        tgt = target_cues()
        tgt[2] = dict(tgt[2], start_s=6.5, end_s=9)
        tgt[0] = dict(tgt[0], text="x" * 90)
        st = self.compile(tgt=tgt)["stats"]
        self.assertEqual(st["offset_pairs"], ["s3"])
        self.assertEqual(st["outside_target"], ["t3"])
        self.assertIn("t1", st["fast_target"])

    def test_empty_stats(self):
        st = self.compile(src=[], tgt=[], gloss=[],
                          captions=[])["stats"]
        self.assertTrue(st["no_source"])
        self.assertTrue(st["no_target"])
        self.assertTrue(st["no_pairs"])
        self.assertEqual(st["caption_coverage"], 0.0)

    def test_invalid_inputs(self):
        bad_calls = [
            (("", source_cues(), target_cues(),
              glossary(), 8.0), {}),
            (("t", source_cues(), target_cues(),
              glossary(), 0), {}),
            (("t", "nope", target_cues(), glossary(),
              8.0), {}),
            (("t", [{"label": "x"}], target_cues(),
              glossary(), 8.0), {}),
            (("t", source_cues(), target_cues(),
              [{"source": "qalam"}], 8.0), {}),
            (("t", source_cues(), target_cues(),
              glossary(), 8.0), {"max_cps": "20"}),
            (("t", source_cues(), target_cues(),
              glossary(), 8.0),
             {"captions": [{"start_s": 0,
                            "end_s": 99}]}),
        ]
        for args, kw in bad_calls:
            with self.assertRaises(ValueError):
                bisub.bisub_compile(*args, **kw)

    def test_svg_chapters_manifest_png(self):
        kw = {"captions": captions()}
        args = ("dawn-demo", source_cues(),
                target_cues(), glossary(), 8.0)
        svg = bisub.bisub_svg_text(*args, **kw)
        self.assertEqual(hashlib.sha256(
            svg.encode()).hexdigest(), PEN_SVG_SHA)
        self.assertIn("s1-&gt;t1 ov 1.00", svg)
        chapters = bisub.bisub_chapters_text(
            *args, **kw)
        self.assertEqual(hashlib.sha256(
            chapters.encode()).hexdigest(),
            PEN_CHAPTERS_SHA)
        self.assertIn("pair 3.000..5.500 s2->t2",
                      chapters)
        manifest = bisub.bisub_manifest_text(
            *args, **kw)
        self.assertEqual(hashlib.sha256(
            manifest.encode()).hexdigest(),
            PEN_MANIFEST_SHA)
        self.assertIn("glossary 1", manifest)
        png = bisub.bisub_png_bytes(*args, **kw)
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)
        self.assertTrue(png.startswith(b"\x89PNG"))


class BisubGateTests(unittest.TestCase):
    def report(self, **over):
        return bisub.bisub_report(
            bisub.bisub_plan(bundle(**over)))

    def codes(self, **over):
        return {f["code"] for f in
                self.report(**over)["findings"]}

    def test_good_pen_sha(self):
        report = self.report()
        self.assertTrue(report["bisub_ready"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_COMPILE_SHA)
        self.assertEqual(report_sha(report),
                         PEN_GOOD_SHA)
        self.assertIn(
            "SHIPS", bisub.bisub_text(
                bisub.bisub_plan(bundle())))

    def test_bad_two_errors_one_warning(self):
        tgt = target_cues()
        tgt[-1] = dict(tgt[-1], end_s=9)
        report = self.report(licence="MIT",
                             target_cues=tgt)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report["facts"]["sha256"],
                         BAD_FACTS_SHA)
        codes = {f["code"] for f in report["findings"]}
        self.assertEqual(
            codes, {"bisub-licence", "bisub-outside",
                    "bisub-offset"})

    def test_warn_pen_sha(self):
        src = [dict(s, label="") for s in source_cues()]
        report = self.report(source_cues=src)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_FACTS_SHA)
        self.assertEqual(report_sha(report),
                         PEN_WARN_SHA)
        self.assertEqual(report["findings"][0]["code"],
                         "bisub-unlabelled")

    def test_board_status_and_failed(self):
        codes = self.codes(board={}, status="weird")
        self.assertIn("bisub-board-undeclared", codes)
        self.assertIn("bisub-status-unknown", codes)
        self.assertIn("bisub-output-failed",
                      self.codes(status="failed"))

    def test_empty_duplicate_unpaired_block(self):
        self.assertIn(
            "bisub-empty",
            self.codes(source_cues=[], target_cues=[]))
        src = source_cues() + [dict(source_cues()[0])]
        self.assertIn("bisub-duplicate-id",
                      self.codes(source_cues=src))
        self.assertIn(
            "bisub-unpaired",
            self.codes(target_cues=target_cues()[:2]))

    def test_faithful_block(self):
        tgt = target_cues()
        tgt[0] = dict(tgt[0],
                      text=source_cues()[0]["text"])
        tgt[1] = dict(tgt[1],
                      text="I will learn many steps")
        codes = self.codes(target_cues=tgt)
        self.assertIn("bisub-untranslated", codes)
        self.assertIn("bisub-number-mismatch", codes)
        self.assertIn("bisub-glossary-miss", codes)

    def test_fast_caption_invalid_errors(self):
        tgt = target_cues()
        tgt[0] = dict(tgt[0], text="x" * 90)
        self.assertIn("bisub-fast-reading",
                      self.codes(target_cues=tgt))
        self.assertIn("bisub-caption-coverage",
                      self.codes(captions=[]))
        self.assertIn(
            "bisub-invalid-input",
            self.codes(source_cues=[{"id": "x"}]))

    def test_tampered_rendered(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                title="tampered")
        report = bisub.bisub_report(
            bisub.bisub_plan(data))
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("bisub-rendered-mismatch", codes)

    def test_waiver_exact_code_reason(self):
        src = [dict(s, label="") for s in source_cues()]
        report = self.report(
            source_cues=src,
            accepted=[{"code": "bisub-unlabelled",
                       "reason": "labels not needed"}])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"],
                         ["bisub-unlabelled"])
        codes = self.codes(
            source_cues=src,
            accepted=[{"code": "bisub-unlabelled"}])
        self.assertIn("bisub-accept-no-reason", codes)

    def test_check_foreign_coverage(self):
        with self.assertRaises(ValueError):
            bisub.bisub_check({"kind": "subdub"})
        cov = bisub.bisub_coverage()
        self.assertEqual((cov["total"], cov["enforced"]),
                         (7, 7))
        self.assertEqual(
            cov["guarantees"],
            ["declared", "tracked", "paired",
             "faithful", "readable", "captioned",
             "rendered"])


class BisubHandlerTests(unittest.TestCase):
    def test_measure_mode(self):
        data = bundle()
        del data["rendered"]
        out = bisub.HANDLERS["film.bisub"](data)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["bisub_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = bisub.HANDLERS["film.bisub"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"], "film.bisub")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            bisub.HANDLERS["film.bisub"]({"board": {}})

    def test_demo_file_hash(self):
        with open("examples/bisub_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 244)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"],
            PEN_COMPILE_SHA)
        self.assertEqual(
            report_sha(demo["bisub_success"]),
            PEN_GOOD_SHA)
        self.assertEqual(
            report_sha(demo["bisub_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(demo["bisub_failure"]["errors"],
                         2)


class BisubRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertEqual(len(core.HANDLERS), 412)
        self.assertIn("film.bisub", core.HANDLERS)

    def test_plan_selects(self):
        plan = core.plan(
            "ترجمة ثنائية مراجعة مسارين إقران مسرد "
            "bisub bilingual subtitle review pair")
        ids = [s["id"] for s in plan["steps"]]
        self.assertIn("film.bisub", ids)


if __name__ == "__main__":
    unittest.main()
