"""اختبارات بوابة film.isostory (قصة المخطط
الأيزومتري، run171).

مقطع إثبات القلم الحي نفسه (isostory-demo:
4 ممثلين user/service/store/queue على أرضية
أيزومترية، 4 خطوات تُبلّط 12 ثانية رسائلها
تسافر بسرد ومقاييس مصدرية، flowchart وصولية
4/4، تخطيط phone، مجسّات 3/3، تعليقات
100%)؛ حقائق الإثبات معاد إنتاجها: عند 7.5
الخطوة s3 بتقدم 0.5 وموضع [0.0, 1.5]، جاهز
للشحن. التجميع 960097c7… والجيدة 7870ea40…
والسيئة 9f691878… (رخصة MIT وتعليقات فارغة،
خطآن) والتحذيرية 6941659f… (ممثل أخير بلا
وسم) وat 7.5 ‏7defead8… وSVG ‏2d48e340…
والفصول 8c9fb787… والبيان c7327f12… وتصدير
JSON ‏0b80bf68… وCSV ‏2d6caa98… وتقرير القلم
da22b52b… وdemo القلم 9c13a955… كلها مطابقة
للقلم. PNG الخام 845a1176… وورقة القلم
المنشورة مركّبة 13714200….
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, isostory

GOOD_SHA = ("7870ea40bf05c5c9900881cb92f48d5fccab6"
            "139babf34249b6c58984bd5c411")
BAD_SHA = ("9f6918786ee9ff986781365a26adc7249938b8"
           "6e68e2d13fd61e84bcb69ef176")
WARN_SHA = ("6941659f8b267a452b18205eb4af8169cffd3"
            "a8539a2dc10a6493cd19467cf8b")
COMPILE_SHA = ("960097c73c53aeca74de016e0cd28f2f77a3"
               "06ca4f5b042f807567d6b928e822")
AT_SHA = ("7defead812cac62c6eab6329090e0b53360f9d8"
          "071fee093d07405f2728d507e")
SVG_SHA = ("2d48e340d118297d5783e89909fc30a495b3bf"
           "e76c8c7e2342f43c03493cce2d")
CHAPTERS_SHA = ("8c9fb787adf3f798aca01387884be33ec3"
                "9700755ad1752db3494c711dc5063e")
MANIFEST_SHA = ("c7327f12d762c48e6a65ce42865a8d93f2"
                "12405b43ce90127e85d22f5d6c6cf1")
EXPORT_JSON_SHA = ("0b80bf68657a8bd2910ed7de2ff93855"
                   "affb62cdc57f7bd1fb1696c04db3e768")
EXPORT_CSV_SHA = ("2d6caa986caa2c89d123fdcad6143ea79"
                  "1b59f1da131603cef0ca3e3a0a5ece2")
PNG_SHA = ("845a117672663b1ca8776db6fb629400d05371"
           "c10f5b0fadda224d903ea838a3")


def actors():
    return [
        {"id": "user", "label": "User", "kind": "user",
         "gx": 0, "gy": 1, "height": 0},
        {"id": "api", "label": "API", "kind": "service",
         "gx": 2, "gy": 1, "height": 1},
        {"id": "db", "label": "Store", "kind": "store",
         "gx": 4, "gy": 1, "height": 0},
        {"id": "jobs", "label": "Queue", "kind": "queue",
         "gx": 2, "gy": 3, "height": 0}]


def steps():
    rows = [
        ("s1", 1, 0, 3, "user", "api", "request"),
        ("s2", 2, 3, 6, "api", "db", "query"),
        ("s3", 3, 6, 9, "api", "jobs", "enqueue"),
        ("s4", 4, 9, 12, "jobs", "api", "done")]
    return [{"id": sid, "label": msg, "order": order,
             "start_s": start, "end_s": end,
             "from": src, "to": dst, "message": msg,
             "narration": "the " + msg + " travels",
             "metric": "12ms",
             "metric_source": "demo trace",
             "motion": "animated"}
            for sid, order, start, end, src, dst, msg
            in rows]


def probes():
    return [{"t_s": 1.5, "expect_step": "s1"},
            {"t_s": 7.5, "expect_step": "s3"},
            {"t_s": 12.0, "expect_step": "s4"}]


def captions():
    return [{"start_s": 0, "end_s": 6,
             "text": "a request travels to the store"},
            {"start_s": 6, "end_s": 12,
             "text": "the queue answers when done"}]


def bundle(**over):
    data = {"board": {"name": "isostory-demo"},
            "licence": "contract-only",
            "title": "isostory-demo",
            "actors": actors(), "steps": steps(),
            "duration_s": 12.0, "diagram": "flowchart",
            "view": "iso", "layout": "phone",
            "reduced_motion": False, "flows": [],
            "probes": probes(), "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = isostory.isostory_compile(
            data["title"], data["actors"],
            data["steps"], data["duration_s"],
            **isostory._isostory_kwargs(data))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    return (("isostory-demo", actors(), steps(), 12.0),
            {"diagram": "flowchart", "view": "iso",
             "layout": "phone", "reduced_motion": False,
             "flows": [], "probes": probes(),
             "captions": captions()})


def report_of(data):
    return isostory.isostory_report(
        isostory.isostory_plan(data))


def codes_of(data):
    return {f["code"] for f in
            isostory.isostory_check(
                isostory.isostory_plan(
                    data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class IsostoryCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = isostory.isostory_compile(*args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["actors"], 4)
        self.assertEqual(st["steps"], 4)
        self.assertEqual(st["messages"], 4)
        self.assertEqual(st["narration"], 4)
        self.assertEqual(st["reachable"], 4)
        self.assertEqual(st["coverage"], 1.0)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertTrue(st["ship_ready"])

    def test_kind_mix_and_projection(self):
        args, kwargs = args_kwargs()
        out = isostory.isostory_compile(*args, **kwargs)
        self.assertEqual(
            out["stats"]["kind_mix"],
            {"user": 1, "service": 1, "store": 1,
             "queue": 1, "external": 0})
        api = out["actors"][1]
        self.assertEqual((api["px"], api["py"]),
                         (0.866025, 0.5))
        self.assertEqual(out["stats"]["floor_w"], 285.702)
        self.assertEqual(out["stats"]["layout_w"], 390)
        self.assertFalse(out["stats"]["layout_overflow"])

    def test_flat_projection(self):
        args, kwargs = args_kwargs()
        kwargs["view"] = "flat"
        out = isostory.isostory_compile(*args, **kwargs)
        self.assertEqual(
            [(a["px"], a["py"]) for a in out["actors"]],
            [(0.0, 1.0), (2.0, 1.0), (4.0, 1.0),
             (2.0, 3.0)])

    def test_at_7_5_state(self):
        args, kwargs = args_kwargs()
        hit = isostory.isostory_at(*args, 7.5, **kwargs)
        self.assertEqual(report_sha(hit), AT_SHA)
        self.assertEqual(hit["step"], "s3")
        self.assertEqual(hit["progress"], 0.5)
        self.assertEqual(hit["pos"], [0.0, 1.5])

    def test_at_exact_end_is_last_step(self):
        args, kwargs = args_kwargs()
        hit = isostory.isostory_at(*args, 12.0, **kwargs)
        self.assertEqual(hit["step"], "s4")
        self.assertEqual(hit["progress"], 1.0)

    def test_at_pure_and_deterministic(self):
        args, kwargs = args_kwargs()
        first = isostory.isostory_at(*args, 4.5, **kwargs)
        isostory.isostory_at(*args, 1.0, **kwargs)
        again = isostory.isostory_at(*args, 4.5, **kwargs)
        self.assertEqual(first, again)

    def test_at_outside_refused(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            isostory.isostory_at(*args, 13.0, **kwargs)
        with self.assertRaises(ValueError):
            isostory.isostory_at(*args, -1.0, **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            isostory.isostory_compile(
                "", actors(), steps(), 12.0)
        with self.assertRaises(ValueError):
            isostory.isostory_compile(
                "t", actors(), steps(), 0)
        with self.assertRaises(ValueError):
            isostory.isostory_compile(
                "t", "nope", steps(), 12.0)
        with self.assertRaises(ValueError):
            isostory.isostory_compile(
                "t", ["nope"], steps(), 12.0)
        with self.assertRaises(ValueError):
            isostory.isostory_compile(
                "t", actors(), ["nope"], 12.0)

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            isostory.isostory_svg_text(
                *args, **kwargs)), SVG_SHA)
        self.assertEqual(text_sha(
            isostory.isostory_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            isostory.isostory_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)
        self.assertEqual(text_sha(
            isostory.isostory_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        self.assertEqual(text_sha(
            isostory.isostory_export_csv_text(
                *args, **kwargs)), EXPORT_CSV_SHA)

    def test_export_contents(self):
        args, kwargs = args_kwargs()
        payload = json.loads(
            isostory.isostory_export_json_text(
                *args, **kwargs))
        self.assertEqual(payload["actors"], 4)
        self.assertEqual(payload["reachable"], 4)
        self.assertTrue(payload["ship_ready"])
        self.assertEqual(
            len(payload["by_motion"]["animated"]), 4)
        csv_text = isostory.isostory_export_csv_text(
            *args, **kwargs)
        self.assertIn("s3,enqueue,3,api,jobs", csv_text)
        svg = isostory.isostory_svg_text(*args, **kwargs)
        self.assertIn('id="actor-api"', svg)
        self.assertIn('id="step-s3"', svg)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = isostory.isostory_png_bytes(*args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class IsostoryGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["ok"])
        self.assertTrue(report["isostory_ready"])

    def test_bad_report(self):
        report = report_of(bundle(
            licence="MIT", captions=[]))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertFalse(report["isostory_ready"])

    def test_warn_report(self):
        rows = actors()
        rows[-1]["label"] = ""
        report = report_of(bundle(actors=rows))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertEqual(report["warnings"], 1)
        self.assertTrue(report["isostory_ready"])

    def test_shared_cell_and_duplicate_block(self):
        rows = actors()
        rows[3]["gx"], rows[3]["gy"] = 4, 1
        self.assertIn("isostory-shared-cell",
                      codes_of(bundle(actors=rows)))
        rows = actors()
        rows[3]["id"] = "db"
        self.assertIn("isostory-duplicate-id",
                      codes_of(bundle(actors=rows)))

    def test_bad_actor_and_step_block(self):
        rows = actors()
        rows[0]["kind"] = "robot"
        self.assertIn("isostory-bad-input",
                      codes_of(bundle(actors=rows)))
        rows = steps()
        rows[0]["motion"] = "spin"
        self.assertIn("isostory-bad-input",
                      codes_of(bundle(steps=rows)))

    def test_overlap_and_outside_block(self):
        rows = steps()
        rows[1]["start_s"] = 2.0
        self.assertIn("isostory-overlap",
                      codes_of(bundle(steps=rows)))
        rows = steps()
        rows[-1]["end_s"] = 13.0
        self.assertIn("isostory-outside",
                      codes_of(bundle(steps=rows)))

    def test_order_break_blocks(self):
        rows = steps()
        rows[1]["order"], rows[2]["order"] = 3, 2
        self.assertIn("isostory-order",
                      codes_of(bundle(steps=rows)))

    def test_unknown_ref_and_no_message_block(self):
        rows = steps()
        rows[0]["to"] = "ghost"
        self.assertIn("isostory-unknown-ref",
                      codes_of(bundle(steps=rows)))
        rows = steps()
        rows[0]["message"] = ""
        self.assertIn("isostory-no-message",
                      codes_of(bundle(steps=rows)))

    def test_unreachable_blocks(self):
        rows = actors()
        rows.append({"id": "iso", "label": "Iso",
                     "kind": "external", "gx": 6,
                     "gy": 3, "height": 0})
        self.assertIn("isostory-unreachable",
                      codes_of(bundle(actors=rows,
                                      layout="wide")))

    def test_sankey_conservation(self):
        flows = [{"from": "user", "to": "api",
                  "value": 10},
                 {"from": "api", "to": "db",
                  "value": 4}]
        self.assertIn(
            "isostory-sankey",
            codes_of(bundle(diagram="sankey",
                            flows=flows)))
        self.assertIn(
            "isostory-sankey",
            codes_of(bundle(diagram="sankey",
                            flows=[])))
        balanced = flows + [{"from": "api",
                             "to": "jobs", "value": 6}]
        self.assertNotIn(
            "isostory-sankey",
            codes_of(bundle(diagram="sankey",
                            flows=balanced)))

    def test_layout_overflow_blocks(self):
        rows = actors()
        rows[2]["gx"] = 12
        self.assertIn("isostory-layout",
                      codes_of(bundle(actors=rows)))

    def test_reduced_motion_blocks(self):
        self.assertIn(
            "isostory-reduced-motion",
            codes_of(bundle(reduced_motion=True)))
        rows = steps()
        for row in rows:
            row["motion"] = "static"
        self.assertNotIn(
            "isostory-reduced-motion",
            codes_of(bundle(steps=rows,
                            reduced_motion=True)))

    def test_probe_mismatch_and_unknown_block(self):
        self.assertIn(
            "isostory-probe-mismatch",
            codes_of(bundle(probes=[
                {"t_s": 1.5, "expect_step": "s2"}])))
        self.assertIn(
            "isostory-unknown-probe",
            codes_of(bundle(probes=[
                {"t_s": 1.5, "expect_step": "ghost"}])))

    def test_format_and_empty_block(self):
        self.assertIn("isostory-format",
                      codes_of(bundle(diagram="pie")))
        self.assertIn("isostory-empty",
                      codes_of(bundle(actors=[])))
        self.assertIn("isostory-empty",
                      codes_of(bundle(steps=[])))

    def test_warnings(self):
        rows = steps()
        rows[0]["narration"] = ""
        rows[1]["metric_source"] = ""
        rows[2]["to"] = rows[2]["from"]
        codes = codes_of(bundle(steps=rows))
        self.assertIn("isostory-no-narration", codes)
        self.assertIn("isostory-metric-unsourced", codes)
        self.assertIn("isostory-self-message", codes)

    def test_gap_and_unsorted_warn(self):
        rows = steps()
        rows[1]["start_s"] = 3.5
        self.assertIn("isostory-gap",
                      codes_of(bundle(steps=rows)))
        rows = steps()
        rows[0], rows[1] = rows[1], rows[0]
        self.assertIn("isostory-unsorted",
                      codes_of(bundle(steps=rows)))

    def test_duplicate_label_warns(self):
        rows = actors()
        rows[3]["label"] = "Store"
        self.assertIn("isostory-duplicate-label",
                      codes_of(bundle(actors=rows)))

    def test_timeline_and_fast_caption(self):
        caps = captions()
        caps[1]["end_s"] = 13
        self.assertIn("isostory-timeline-outside",
                      codes_of(bundle(captions=caps)))
        caps = [{"start_s": 0, "end_s": 6,
                 "text": "one two three four five six "
                         "seven eight nine ten eleven "
                         "twelve thirteen fourteen "
                         "fifteen sixteen seventeen "
                         "eighteen nineteen twenty "
                         "twentyone twentytwo "
                         "twentythree twentyfour "
                         "twentyfive"},
                {"start_s": 6, "end_s": 12,
                 "text": "the queue answers when done"}]
        self.assertIn("isostory-fast-caption",
                      codes_of(bundle(captions=caps)))

    def test_board_and_status_block(self):
        self.assertIn("isostory-board-undeclared",
                      codes_of(bundle(board={})))
        self.assertIn("isostory-status-unknown",
                      codes_of(bundle(status="lost")))
        self.assertIn("isostory-output-failed",
                      codes_of(bundle(status="failed")))

    def test_invalid_input_blocks(self):
        self.assertIn("isostory-invalid-input",
                      codes_of(bundle(duration_s=0)))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn("isostory-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        data = bundle(licence="MIT", captions=[],
                      accepted=[
                          {"code": "isostory-licence",
                           "reason": "owner waived"},
                          {"code":
                           "isostory-caption-coverage",
                           "reason": "owner waived"}])
        report = report_of(data)
        self.assertEqual(report["errors"], 0)
        self.assertEqual(len(report["waived"]), 2)

    def test_coverage_seven(self):
        cov = isostory.isostory_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(
            cov["guarantees"],
            ["declared", "actors", "steps", "messages",
             "diagram", "access", "totals"])

    def test_text_and_check(self):
        plan = isostory.isostory_plan(bundle())
        self.assertIn("SHIPS",
                      isostory.isostory_text(plan))
        checked = isostory.isostory_check(plan)
        self.assertTrue(checked["ok"])

    def test_handler_measure_and_declared(self):
        handler = isostory.HANDLERS["film.isostory"]
        measured = handler({
            "board": {"name": "isostory-demo"},
            "licence": "contract-only",
            "title": "isostory-demo",
            "actors": actors(), "steps": steps(),
            "duration_s": 12.0, "diagram": "flowchart",
            "view": "iso", "layout": "phone",
            "flows": [], "probes": probes(),
            "captions": captions()})
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["isostory_ready"])
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        self.assertEqual(declared["capability"],
                         "film.isostory")

    def test_handler_rejects(self):
        handler = isostory.HANDLERS["film.isostory"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})

    def test_demo_file_hash(self):
        with open("examples/isostory_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 292)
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
            report_sha(demo["isostory_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["isostory_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["isostory_failure"]),
            BAD_SHA)


class IsostoryRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.isostory", isostory.HANDLERS)
        self.assertIn("film.isostory", isostory.INFO)
        if "film.isostory" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 298)
            plan = core.plan(
                "أيزومتري مخطط قصة ممثلون أرضية إسقاط "
                "رسائل مسافرة سرد مقاييس flowchart "
                "architecture sankey وصولية حفظ تدفق "
                "تخطيط هاتف تقليل حركة معينات "
                "isostory isometric diagram story "
                "actors floor projection travelling "
                "message narration reachable "
                "conservation layout reduced motion")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.isostory", ids)


class IsostoryExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = captions()[:1]
        out = isostory.isostory_compile(*args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_no_captions_zero_coverage(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = []
        out = isostory.isostory_compile(*args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.0)

    def test_no_probes(self):
        args, kwargs = args_kwargs()
        kwargs["probes"] = []
        out = isostory.isostory_compile(*args, **kwargs)
        self.assertEqual(out["stats"]["probes_passed"]
                         if "probes_passed" in
                         out["stats"] else
                         len(out["probes"]), 0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        rows = actors()
        snapshot = copy.deepcopy(rows)
        isostory.isostory_compile(
            "isostory-demo", rows, steps(), 12.0,
            diagram="flowchart", probes=probes(),
            captions=captions())
        self.assertEqual(rows, snapshot)

    def test_story_diagram_no_reachability_block(self):
        rows = actors()
        rows.append({"id": "iso", "label": "Iso",
                     "kind": "external", "gx": 6,
                     "gy": 3, "height": 0})
        codes = codes_of(bundle(actors=rows,
                                diagram="story",
                                layout="wide"))
        self.assertNotIn("isostory-unreachable", codes)

    def test_architecture_reachability(self):
        self.assertNotIn(
            "isostory-unreachable",
            codes_of(bundle(diagram="architecture")))


if __name__ == "__main__":
    unittest.main()
