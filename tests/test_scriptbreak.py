"""اختبارات بوابة film.scriptbreak (تفكيك سيناريو، run151).

مشاهد وشخصيات ومواقع وتغطية وتعليقات إثبات
القلم الحي نفسها (scriptbreak-demo: 6 مشاهد،
12 ثانية)؛ حقائق الإثبات معاد إنتاجها: صفحات
17.0، أثمان 136.0، عناصر 13، لقطات تغطية 9،
تعليقات 100%، at(s3) مطاردة سوق 4.0 صفحات.
التجميع a47251f9… والجيدة 4c6f8d0d… والسيئة
2d6cc96d… (رخصة MIT وتعليقات فارغة، خطآن)
والتحذيرية e6ff61ad… (مشاهد بلا عناوين)
وat(s3) ‏e576eda1… وSVG ‏8a0eeb09… والفصول
6f598a9d… والبيان d5dc1d3f… ومشاهد JSON
‏0e288035… وCSV ‏c0c93b24… وتقرير القلم
b161639a… وdemo القلم eb61d428… كلها مطابقة
للقلم. PNG الخام e5ce71b2… وورقة القلم
المنشورة مركّبة 66536319….
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, scriptbreak

GOOD_SHA = ("4c6f8d0da5bfbb7c4f713254078766c107f6bdd8"
            "55616bb3ad651d8faae5f9c5")
BAD_SHA = ("2d6cc96def330f9adebe48dbf15e9c47be7b944e7"
           "8a7daed1c5ac8719fff2aa1")
WARN_SHA = ("e6ff61adc5fd3d3279fb61bb75104b6b059ba897a"
            "383bd1bdbcef5cb3e29149e")
COMPILE_SHA = ("a47251f995a8b07f45ca74b8f1ef456f1405b7ab"
               "e44836859d23f50815d9928e")
AT_SHA = ("e576eda1822b8befa977689db8cdc493afb493e020b"
          "e7c9c1181d4dc1b1db194")
SVG_SHA = ("8a0eeb094aa21ae53f55c3dc0e7aad5598b802cd26"
           "70ba7de52428082177ab5c")
CHAPTERS_SHA = ("6f598a9d3ec7615b10aa8f0c94588de8c6ce9a9"
                "3e7a3581277ea48a8c695fa5a")
MANIFEST_SHA = ("d5dc1d3f8e821f720fb2bb2d60a83e57a24b9933"
                "fd6f761840f861cff2a04148")
SCENES_JSON_SHA = ("0e2880355e3c7f0966671385f2965be8adc2f"
                   "eccb221e972ed6abd88794478a8")
SCENES_CSV_SHA = ("c0c93b24ca2df138d0aad90041c4b19aede41b1"
                  "cce90f87ba73381c40827ae88")
PNG_SHA = ("e5ce71b251c6ca26f11b880bc0e4acb3f85e3dc3233"
           "d60368349cc50e505cc09")

SCENES = [{'id': 's1',
  'label': 'dawn arrival',
  'int_ext': 'EXT',
  'location': 'river_bank',
  'day_night': 'DAWN',
  'pages': 2.5,
  'cast': ['ana', 'omar'],
  'elements': [{'id': 'brass_key',
                'category': 'prop',
                'label': 'brass key',
                'evidence': 'Ana lifts the brass key',
                'hero': True},
               {'id': 'rain_coat',
                'category': 'wardrobe',
                'label': 'rain coat',
                'evidence': 'her rain coat drips',
                'hero': False},
               {'id': 'river_mist',
                'category': 'background',
                'label': 'river mist',
                'evidence': 'mist over the river',
                'hero': False}]},
 {'id': 's2',
  'label': 'river crossing',
  'int_ext': 'EXT',
  'location': 'river_bank',
  'day_night': 'DAY',
  'pages': 3.0,
  'cast': ['ana'],
  'elements': [{'id': 'rowboat',
                'category': 'vehicle',
                'label': 'rowboat',
                'evidence': 'the rowboat pushes off',
                'hero': False},
               {'id': 'rising_water',
                'category': 'vfx',
                'label': 'rising water',
                'evidence': 'water rises fast',
                'hero': False},
               {'id': 'brass_key',
                'category': 'prop',
                'label': 'brass key',
                'evidence': 'key clenched in her fist',
                'hero': True}]},
 {'id': 's3',
  'label': 'market chase',
  'int_ext': 'EXT',
  'location': 'market',
  'day_night': 'DAY',
  'pages': 4.0,
  'cast': ['omar', 'layla'],
  'elements': [{'id': 'market_shawl',
                'category': 'wardrobe',
                'label': 'market shawl',
                'evidence': 'shawl snags on a hook',
                'hero': False},
               {'id': 'market_crowd',
                'category': 'background',
                'label': 'market crowd',
                'evidence': 'crowd parts',
                'hero': False},
               {'id': 'hand_cart',
                'category': 'vehicle',
                'label': 'hand cart',
                'evidence': 'cart tips over',
                'hero': False}]},
 {'id': 's4',
  'label': 'stall bargain',
  'int_ext': 'INT',
  'location': 'market',
  'day_night': 'DAY',
  'pages': 2.0,
  'cast': ['layla'],
  'elements': [{'id': 'ledger',
                'category': 'prop',
                'label': 'ledger',
                'evidence': 'ledger slams shut',
                'hero': False},
               {'id': 'stall',
                'category': 'set_dressing',
                'label': 'stall',
                'evidence': 'stall awning flaps',
                'hero': False}]},
 {'id': 's5',
  'label': 'garden tea',
  'int_ext': 'INT',
  'location': 'garden_house',
  'day_night': 'DAY',
  'pages': 2.5,
  'cast': ['ana', 'layla'],
  'elements': [{'id': 'teapot',
                'category': 'prop',
                'label': 'teapot',
                'evidence': 'teapot steams',
                'hero': False},
               {'id': 'garden_dress',
                'category': 'wardrobe',
                'label': 'garden dress',
                'evidence': 'dress hem in the dew',
                'hero': False}]},
 {'id': 's6',
  'label': 'sunset farewell',
  'int_ext': 'EXT',
  'location': 'garden_house',
  'day_night': 'DUSK',
  'pages': 3.0,
  'cast': ['ana', 'layla'],
  'elements': [{'id': 'brass_key',
                'category': 'prop',
                'label': 'brass key',
                'evidence': 'she returns the key',
                'hero': True},
               {'id': 'sunset',
                'category': 'background',
                'label': 'sunset',
                'evidence': 'sun drops behind hedge',
                'hero': False}]}]

CHARACTERS = [{'id': 'ana', 'label': 'Ana lead', 'bible': True},
 {'id': 'omar', 'label': 'Omar second', 'bible': True},
 {'id': 'layla', 'label': 'Layla third', 'bible': True}]

LOCATIONS = [{'id': 'river_bank', 'label': 'river bank', 'bible': True},
 {'id': 'market', 'label': 'market street', 'bible': True},
 {'id': 'garden_house', 'label': 'garden house', 'bible': True}]

HERO_PROPS = [{'id': 'brass_key', 'label': 'hero brass key', 'bible': True}]

COVERAGE = [{'id': 'c1',
  'label': 's1 wide',
  'scene': 's1',
  'source': 'script',
  'shot': 'wide',
  'elements': []},
 {'id': 'c2',
  'label': 's1 key close',
  'scene': 's1',
  'source': 'starter',
  'shot': 'close-up',
  'elements': []},
 {'id': 'c3',
  'label': 's2 boat wide',
  'scene': 's2',
  'source': 'script',
  'shot': 'wide',
  'elements': []},
 {'id': 'c4',
  'label': 's3 chase tracking',
  'scene': 's3',
  'source': 'script',
  'shot': 'tracking',
  'elements': []},
 {'id': 'c5',
  'label': 's3 crowd insert',
  'scene': 's3',
  'source': 'starter',
  'shot': 'insert',
  'elements': []},
 {'id': 'c6',
  'label': 's4 bargain two-shot',
  'scene': 's4',
  'source': 'script',
  'shot': 'two-shot',
  'elements': []},
 {'id': 'c7',
  'label': 's5 tea close',
  'scene': 's5',
  'source': 'script',
  'shot': 'close-up',
  'elements': []},
 {'id': 'c8',
  'label': 's6 farewell wide',
  'scene': 's6',
  'source': 'script',
  'shot': 'wide',
  'elements': []},
 {'id': 'c9',
  'label': 's6 key insert',
  'scene': 's6',
  'source': 'starter',
  'shot': 'insert',
  'elements': []}]

CAPTIONS = [{'start_s': 0.0,
  'end_s': 6.0,
  'text': 'six scenes broken down by slugline'},
 {'start_s': 6.0,
  'end_s': 12.0,
  'text': 'coverage ready for every scene'}]


def scenes():
    return copy.deepcopy(SCENES)


def characters():
    return copy.deepcopy(CHARACTERS)


def locations():
    return copy.deepcopy(LOCATIONS)


def hero_props():
    return copy.deepcopy(HERO_PROPS)


def coverage():
    return copy.deepcopy(COVERAGE)


def captions():
    return copy.deepcopy(CAPTIONS)


def bundle(**over):
    data = {"breakdown": {"name": "scriptbreak-demo"},
            "licence": "contract-only",
            "title": "scriptbreak-demo",
            "scenes": scenes(),
            "characters": characters(),
            "locations": locations(),
            "hero_props": hero_props(),
            "coverage": coverage(),
            "duration_s": 12.0,
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            scriptbreak.scriptbreak_compile(
                data["title"], data["scenes"],
                data["characters"], data["locations"],
                data["hero_props"], data["coverage"],
                data["duration_s"],
                captions=data["captions"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    return (("scriptbreak-demo", scenes(), characters(),
             locations(), hero_props(), coverage(), 12.0),
            {"captions": captions()})


def report_of(data):
    return scriptbreak.scriptbreak_report(
        scriptbreak.scriptbreak_plan(data))


def codes_of(data):
    return {f["code"] for f in
            scriptbreak.scriptbreak_check(
                scriptbreak.scriptbreak_plan(data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class ScriptbreakCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = scriptbreak.scriptbreak_compile(*args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["scenes"], 6)
        self.assertEqual(st["total_pages"], 17.0)
        self.assertEqual(st["total_eighths"], 136.0)
        self.assertEqual(st["elements"], 13)
        self.assertEqual(st["coverage_shots"], 9)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(st["no_coverage"], [])

    def test_slugline_and_mix(self):
        args, kwargs = args_kwargs()
        out = scriptbreak.scriptbreak_compile(*args, **kwargs)
        self.assertEqual(out["scenes"][0]["slugline"],
                         "EXT. river_bank - DAWN")
        self.assertEqual(out["stats"]["int_ext_mix"],
                         {"EXT": 4, "INT": 2})
        self.assertEqual(out["stats"]["day_night_mix"],
                         {"DAWN": 1, "DAY": 4, "DUSK": 1})

    def test_presence_lanes_and_categories(self):
        args, kwargs = args_kwargs()
        out = scriptbreak.scriptbreak_compile(*args, **kwargs)
        lanes = {row["id"]: row for row in out["lanes"]}
        self.assertEqual(lanes["ana"]["scene_ids"],
                         ["s1", "s2", "s5", "s6"])
        self.assertEqual(
            out["stats"]["category_counts"]["prop"], 5)
        self.assertEqual(
            out["stats"]["scenes_per_element"]
            ["prop:brass_key"], 3)

    def test_at_lookup(self):
        args, kwargs = args_kwargs()
        row = scriptbreak.scriptbreak_at(
            *args, "s3", **kwargs)
        self.assertEqual(report_sha(row), AT_SHA)
        self.assertEqual(row["scene"]["label"],
                         "market chase")
        self.assertEqual(row["scene"]["pages"], 4.0)

    def test_at_unknown(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            scriptbreak.scriptbreak_at(
                *args, "s9", **kwargs)

    def test_structural_refusals(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            scriptbreak.scriptbreak_compile(
                "", *args[1:], **kwargs)
        with self.assertRaises(ValueError):
            scriptbreak.scriptbreak_compile(
                "x", scenes(), characters(), locations(),
                hero_props(), coverage(), 0)
        with self.assertRaises(ValueError):
            scriptbreak.scriptbreak_compile(
                "x", "nope", characters(), locations(),
                hero_props(), coverage(), 12.0)
        bad = scenes()
        bad[0]["pages"] = "many"
        with self.assertRaises(ValueError):
            scriptbreak.scriptbreak_compile(
                "x", bad, characters(), locations(),
                hero_props(), coverage(), 12.0)
        with self.assertRaises(ValueError):
            scriptbreak.scriptbreak_compile(
                *args, captions=[{"start_s": 2, "end_s": 1,
                                  "text": "bad"}])

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            scriptbreak.scriptbreak_svg_text(*args, **kwargs)),
            SVG_SHA)
        self.assertEqual(text_sha(
            scriptbreak.scriptbreak_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            scriptbreak.scriptbreak_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)

    def test_scenes_sheet_contents(self):
        args, kwargs = args_kwargs()
        sheet = scriptbreak.scriptbreak_scenes_json_text(
            *args, **kwargs)
        self.assertEqual(text_sha(sheet), SCENES_JSON_SHA)
        payload = json.loads(sheet)
        self.assertEqual(payload["scenes"], 6)
        self.assertEqual(payload["total_pages"], 17.0)
        csv_text = scriptbreak.scriptbreak_scenes_csv_text(
            *args, **kwargs)
        self.assertEqual(text_sha(csv_text),
                         SCENES_CSV_SHA)
        lines = csv_text.splitlines()
        self.assertTrue(lines[0].startswith("scene,"))
        self.assertEqual(len(lines), 8)
        self.assertTrue(lines[-1].startswith("total,"))

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = scriptbreak.scriptbreak_png_bytes(
            *args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class ScriptbreakGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertTrue(report["ok"])
        self.assertTrue(report["scriptbreak_ready"])
        self.assertEqual(report_sha(report), GOOD_SHA)

    def test_bad_report(self):
        report = report_of(bundle(licence="MIT",
                                  captions=[]))
        self.assertFalse(report["ok"])
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            set(report["by_code"]),
            {"scriptbreak-licence",
             "scriptbreak-caption-coverage"})
        self.assertEqual(report_sha(report), BAD_SHA)

    def test_warn_report(self):
        rows = scenes()
        for row in rows:
            row["label"] = ""
        report = report_of(bundle(scenes=rows))
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report_sha(report), WARN_SHA)

    def test_unknown_cast_blocks(self):
        rows = scenes()
        rows[0]["cast"] = ["ana", "ghost"]
        self.assertIn("scriptbreak-unknown-cast",
                      codes_of(bundle(scenes=rows)))

    def test_unknown_location_blocks(self):
        rows = scenes()
        rows[0]["location"] = "nowhere"
        self.assertIn("scriptbreak-unknown-location",
                      codes_of(bundle(scenes=rows)))

    def test_unknown_scene_and_element_block(self):
        rows = coverage()
        rows[0]["scene"] = "s9"
        self.assertIn("scriptbreak-unknown-scene",
                      codes_of(bundle(coverage=rows)))
        rows = coverage()
        rows[0]["elements"] = ["prop:nope"]
        self.assertIn("scriptbreak-unknown-element",
                      codes_of(bundle(coverage=rows)))

    def test_double_cast_blocks(self):
        rows = scenes()
        rows[0]["cast"] = ["ana", "ana"]
        self.assertIn("scriptbreak-double-cast",
                      codes_of(bundle(scenes=rows)))

    def test_no_coverage_blocks(self):
        rows = [r for r in coverage()
                if r["scene"] != "s2"]
        self.assertIn("scriptbreak-no-coverage",
                      codes_of(bundle(coverage=rows)))

    def test_bad_input_and_element_block(self):
        rows = scenes()
        rows[0]["pages"] = -1
        self.assertIn("scriptbreak-bad-input",
                      codes_of(bundle(scenes=rows)))
        rows = scenes()
        rows[0]["elements"][0]["category"] = "spaceship"
        self.assertIn("scriptbreak-bad-element",
                      codes_of(bundle(scenes=rows)))

    def test_duplicate_and_empty_block(self):
        rows = scenes()
        rows[1]["id"] = "s1"
        self.assertIn("scriptbreak-duplicate-id",
                      codes_of(bundle(scenes=rows)))
        self.assertIn("scriptbreak-empty",
                      codes_of(bundle(scenes=[])))

    def test_timeline_outside_blocks(self):
        caps = [{"start_s": 0, "end_s": 13,
                 "text": "too long caption here"}]
        self.assertIn("scriptbreak-timeline-outside",
                      codes_of(bundle(captions=caps)))

    def test_bible_warnings(self):
        rows = characters()
        rows[0]["bible"] = False
        self.assertIn("scriptbreak-missing-bible",
                      codes_of(bundle(characters=rows)))
        rows = characters() + [{"id": "zed",
                                "label": "Zed",
                                "bible": True}]
        self.assertIn("scriptbreak-unused-bible",
                      codes_of(bundle(characters=rows)))

    def test_starter_and_evidence_warnings(self):
        rows = coverage()
        for row in rows:
            if row["scene"] == "s2":
                row["source"] = "starter"
        self.assertIn("scriptbreak-starter-only",
                      codes_of(bundle(coverage=rows)))
        rows = scenes()
        rows[0]["elements"][0]["evidence"] = ""
        self.assertIn("scriptbreak-evidence-missing",
                      codes_of(bundle(scenes=rows)))

    def test_no_cast_no_elements_warn(self):
        rows = scenes()
        rows[1]["cast"] = []
        self.assertIn("scriptbreak-no-cast",
                      codes_of(bundle(scenes=rows)))
        rows = scenes()
        rows[1]["elements"] = []
        self.assertIn("scriptbreak-no-elements",
                      codes_of(bundle(scenes=rows)))

    def test_duplicate_label_and_fast_caption_warn(self):
        rows = scenes()
        rows[1]["label"] = rows[0]["label"]
        self.assertIn("scriptbreak-duplicate-label",
                      codes_of(bundle(scenes=rows)))
        caps = [{"start_s": 0, "end_s": 1,
                 "text": "one two three four five six"}]
        self.assertIn("scriptbreak-fast-caption",
                      codes_of(bundle(captions=caps)))

    def test_breakdown_and_status_block(self):
        self.assertIn(
            "scriptbreak-breakdown-undeclared",
            codes_of(bundle(breakdown={})))
        self.assertIn("scriptbreak-status-unknown",
                      codes_of(bundle(status="weird")))
        self.assertIn("scriptbreak-output-failed",
                      codes_of(bundle(status="failed")))

    def test_invalid_input_blocks(self):
        data = bundle()
        data["scenes"] = "nope"
        data["rendered"] = {"stale": True}
        self.assertIn("scriptbreak-invalid-input",
                      codes_of(data))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                sha256="0" * 64)
        self.assertIn("scriptbreak-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        rows = scenes()
        for row in rows:
            row["label"] = ""
        data = bundle(scenes=rows, accepted=[{
            "code": "scriptbreak-unlabelled",
            "reason": "labels in the sheet"}])
        report = report_of(data)
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 0)

    def test_coverage_seven(self):
        cov = scriptbreak.scriptbreak_coverage()
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(
            cov["guarantees"],
            ["declared", "scenes", "cast", "elements",
             "bibles", "coverage", "captioned"])

    def test_text_and_check(self):
        plan = scriptbreak.scriptbreak_plan(bundle())
        checked = scriptbreak.scriptbreak_check(plan)
        self.assertTrue(checked["ok"])
        text = scriptbreak.scriptbreak_text(plan)
        self.assertIn("scriptbreak", text)

    def test_handler_measure_and_declared(self):
        handler = scriptbreak.HANDLERS["film.scriptbreak"]
        measured = handler({
            "breakdown": {"name": "scriptbreak-demo"},
            "licence": "contract-only",
            "title": "scriptbreak-demo",
            "scenes": scenes(),
            "characters": characters(),
            "locations": locations(),
            "hero_props": hero_props(),
            "coverage": coverage(),
            "duration_s": 12.0,
            "captions": captions()})
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["ok"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        self.assertTrue(declared["ok"])

    def test_handler_rejects(self):
        handler = scriptbreak.HANDLERS["film.scriptbreak"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "only"})

    def test_demo_file_hash(self):
        with open("examples/scriptbreak_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 273)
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
            report_sha(demo["scriptbreak_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["scriptbreak_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["scriptbreak_failure"]),
            BAD_SHA)


class ScriptbreakRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.scriptbreak",
                      scriptbreak.HANDLERS)
        self.assertIn("film.scriptbreak", scriptbreak.INFO)
        if "film.scriptbreak" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 339)
            plan = core.plan(
                "تفكيك سيناريو سطر موقع عناصر أدلة "
                "scriptbreak screenplay breakdown "
                "slugline elements bible coverage")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.scriptbreak", ids)


class ScriptbreakExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, _ = args_kwargs()
        out = scriptbreak.scriptbreak_compile(
            *args, captions=captions()[:1])
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_page_eighths_input(self):
        rows = scenes()
        rows[0].pop("pages")
        rows[0]["eighths"] = 20
        out = scriptbreak.scriptbreak_compile(
            "scriptbreak-demo", rows, characters(),
            locations(), hero_props(), coverage(), 12.0,
            captions=captions())
        self.assertEqual(out["scenes"][0]["pages"], 2.5)
        self.assertEqual(out["stats"]["total_pages"], 17.0)

    def test_hero_bible_coverage(self):
        args, kwargs = args_kwargs()
        out = scriptbreak.scriptbreak_compile(*args, **kwargs)
        self.assertEqual(out["stats"]["hero_without_bible"],
                         [])
        self.assertEqual(out["hero_props"][0]["scene_ids"],
                         ["s1", "s2", "s6"])

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data)
        report_of(data)
        self.assertEqual(data, snapshot)


if __name__ == "__main__":
    unittest.main()
