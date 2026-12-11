"""اختبارات بوابة film.flabridge (جسر FLA/XFL،
run161).

عناصر إثبات القلم الحي نفسها (flabridge-demo:
10 عناصر، عدد 120، إطارات 1368، 10 أنواع،
12 ثانية، fla أصلية .ltoon)؛ حقائق الإثبات
معاد إنتاجها: مدعوم 89.166667% ومقرّب
10.833333% ومحذوف 0% بوزن العدد، لا
ActionScript ولا تدهور رحلة عودة، جاهز
للشحن، تعليقات 100%. التجميع d978d22d…
والجيدة 1b864b5a… والسيئة af6b9af9… (رخصة
MIT وتعليقات فارغة، خطآن) والتحذيرية
a6ceca04… (عنصر i10 بلا وسم) وat(i3)
‏e1d682b2… وSVG ‏eca47aad… والفصول
3c4cfb10… والبيان a2ea30bf… وتصدير JSON
‏4eb98168… وCSV ‏5fbc6bd7… وتقرير القلم
06f38700… وdemo القلم 95909ee8… كلها مطابقة
للقلم. PNG الخام 946b5a0a… وورقة القلم
المنشورة مركّبة de48daa4….
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, flabridge

GOOD_SHA = ("1b864b5a635afc08a08defebf66c50996c0"
            "6396b9ffccb5e63555a76b733ec34")
BAD_SHA = ("af6b9af9f8b781e6a487f35a0d25352f563b"
           "147bd0b3d81c33ae124d16449665")
WARN_SHA = ("a6ceca04cb50fe001dbd2753d7f3638eed1"
            "fbec63b6dec1a05d9aeb6f31381b8")
COMPILE_SHA = ("d978d22db8caa7ba93c09e50d067133fa"
               "3b82448a38358ae306d7d4640d6b505")
AT_SHA = ("e1d682b25b7f34ee12b983bc598acd3c788da7"
          "8e36d7a87506383d9366c8ec15")
SVG_SHA = ("eca47aad2b12e0f6fb905101b5b0239165c12f"
           "989865e46d8ad4b17bf6781166")
CHAPTERS_SHA = ("3c4cfb10e08d2ab4159ba7f1a323c6dfc"
                "2771a4ed38e5e72cc83fc3489c99286")
MANIFEST_SHA = ("a2ea30bf5c8cba8df2b3f52b14199cb90"
                "e2594e8be75f56970d86108b9d93b89")
EXPORT_JSON_SHA = ("4eb98168adb49fb20ee4546ba48601"
                   "033ff86ff43fc04f79eec57e87eb9"
                   "e5393")
EXPORT_CSV_SHA = ("5fbc6bd7618e9a7016bbab78c56928c3"
                  "46e2eb8cf286237b3a1da66d71b2e2"
                  "d1")
PNG_SHA = ("946b5a0a81b57d683c94be127e96b8386b6fd"
           "7ca03c0c5822bf5328a6d0a391c")


def items():
    spec = [
        ("i1", "harbour outlines", "vector", "both",
         "supported", "high", 40, 288,
         "paths kept as vectors"),
        ("i2", "painted backdrop", "bitmap", "import",
         "supported", "medium", 12, 24,
         "bitmaps embedded"),
        ("i3", "dawn sky wash", "gradient_fill",
         "both", "approximated", "medium", 8, 96,
         "gradient stops flattened to four"),
        ("i4", "lantern rim", "gradient_stroke",
         "export", "supported", "low", 6, 48,
         "stroke gradient kept"),
        ("i5", "gull symbol", "symbol", "both",
         "supported", "high", 15, 180,
         "symbol instances kept", "i1"),
        ("i6", "boat drift", "motion_tween", "both",
         "supported", "high", 20, 240,
         "tween keys kept"),
        ("i7", "coat flutter", "shape_tween",
         "export", "approximated", "low", 5, 60,
         "shape hints approximated"),
        ("i8", "braid bones", "bone", "import",
         "supported", "medium", 9, 108,
         "bone chain kept"),
        ("i9", "wide camera", "camera", "both",
         "supported", "medium", 2, 288,
         "camera moves kept"),
        ("i10", "bell sound", "sound", "export",
         "supported", "low", 3, 36,
         "sound clips kept")]
    out = []
    for row in spec:
        entry = {"id": row[0], "label": row[1],
                 "kind": row[2], "direction": row[3],
                 "status": row[4],
                 "severity": row[5],
                 "count": row[6], "frames": row[7],
                 "note": row[8]}
        if len(row) > 9:
            entry["ref"] = row[9]
        out.append(entry)
    return out


def round_trip():
    return [{"id": row["id"], "status": row["status"]}
            for row in items()
            if row["direction"] in ("export", "both")]


def captions():
    return [{"start_s": 0, "end_s": 6,
             "text": "the harbour wakes at dawn"},
            {"start_s": 6, "end_s": 12,
             "text": "every line tells a story"}]


def bundle(**over):
    data = {"board": {"name": "flabridge-demo"},
            "licence": "contract-only",
            "title": "flabridge-demo",
            "items": items(),
            "duration_s": 12.0,
            "format": "fla",
            "native_format": ".ltoon",
            "round_trip": round_trip(),
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            flabridge.flabridge_compile(
                data["title"], data["items"],
                data["duration_s"],
                format=data.get("format", "fla"),
                native_format=data.get(
                    "native_format", ".ltoon"),
                round_trip=data.get("round_trip"),
                captions=data.get("captions"))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    return (("flabridge-demo", items(), 12.0),
            {"format": "fla",
             "native_format": ".ltoon",
             "round_trip": round_trip(),
             "captions": captions()})


def report_of(data):
    return flabridge.flabridge_report(
        flabridge.flabridge_plan(data))


def codes_of(data):
    return {f["code"] for f in
            flabridge.flabridge_check(
                flabridge.flabridge_plan(
                    data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class FlabridgeCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = flabridge.flabridge_compile(
            *args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["items"], 10)
        self.assertEqual(st["total_count"], 120)
        self.assertEqual(st["total_frames"], 1368)
        self.assertEqual(st["kinds"], 10)
        self.assertEqual(st["supported_pct"],
                         89.166667)
        self.assertEqual(st["approximated_pct"],
                         10.833333)
        self.assertEqual(st["omitted_pct"], 0.0)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertTrue(st["ship_ready"])

    def test_mixes_and_rollups(self):
        args, kwargs = args_kwargs()
        st = flabridge.flabridge_compile(
            *args, **kwargs)["stats"]
        self.assertEqual(st["status_mix"], {
            "approximated": 2, "supported": 8})
        self.assertEqual(st["direction_mix"], {
            "both": 5, "export": 3, "import": 2})
        self.assertEqual(st["severity_mix"], {
            "high": 3, "low": 3, "medium": 4})
        self.assertEqual(
            st["kind_rollup"]["vector"]["count"], 40)
        self.assertEqual(
            st["direction_rollup"]["both"]
            ["supported_pct"], 90.588235)
        self.assertEqual(st["actionscript_items"], [])
        self.assertEqual(st["round_trip_missing"], [])

    def test_at_item_kind_direction_summary(self):
        args, kwargs = args_kwargs()
        hit = flabridge.flabridge_at(
            *args, "i3", **kwargs)
        self.assertEqual(hit["item"]["id"], "i3")
        self.assertEqual(report_sha(hit), AT_SHA)
        kind = flabridge.flabridge_at(
            *args, "vector", **kwargs)
        self.assertEqual(kind["kind"], "vector")
        direction = flabridge.flabridge_at(
            *args, "import", **kwargs)
        self.assertEqual(
            [r["id"] for r in direction["items"]],
            ["i2", "i8"])
        summary = flabridge.flabridge_at(
            *args, "summary", **kwargs)
        self.assertTrue(
            summary["summary"]["ship_ready"])
        self.assertEqual(summary["item_count"], 10)
        self.assertEqual(summary["total_count"], 120)

    def test_at_unknown(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            flabridge.flabridge_at(
                *args, "z9", **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            flabridge.flabridge_compile(
                "", items(), 12.0)
        with self.assertRaises(ValueError):
            flabridge.flabridge_compile(
                "t", items(), -1)
        with self.assertRaises(ValueError):
            flabridge.flabridge_compile(
                "t", "nope", 12.0)
        with self.assertRaises(ValueError):
            flabridge.flabridge_compile(
                "t", items(), "soon")

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            flabridge.flabridge_svg_text(
                *args, **kwargs)), SVG_SHA)
        self.assertEqual(text_sha(
            flabridge.flabridge_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            flabridge.flabridge_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)
        self.assertEqual(text_sha(
            flabridge.flabridge_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        self.assertEqual(text_sha(
            flabridge.flabridge_export_csv_text(
                *args, **kwargs)), EXPORT_CSV_SHA)

    def test_export_sheet_contents(self):
        args, kwargs = args_kwargs()
        self.assertIn('id="item-i1"',
                      flabridge.flabridge_svg_text(
                          *args, **kwargs))
        chapters = flabridge.flabridge_chapters_text(
            *args, **kwargs)
        self.assertIn(
            "## vector (1 items, count 40, "
            "supported 100%)", chapters)
        self.assertIn('- [x] i1 harbour outlines',
                      chapters)
        self.assertIn(
            "# flabridge flabridge-demo",
            flabridge.flabridge_manifest_text(
                *args, **kwargs))
        payload = json.loads(
            flabridge.flabridge_export_json_text(
                *args, **kwargs))
        self.assertEqual(payload["items"], 10)
        self.assertEqual(payload["total_count"], 120)
        self.assertEqual(
            len(payload["by_kind"]["vector"]), 1)
        csv_text = \
            flabridge.flabridge_export_csv_text(
                *args, **kwargs)
        self.assertTrue(csv_text.splitlines()[0]
                        .startswith("item,label,"))
        self.assertTrue(csv_text.splitlines()[-1]
                        .startswith("total,fla,.ltoon"))

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = flabridge.flabridge_png_bytes(
            *args, **kwargs)
        self.assertEqual(png[:8],
                         b"\x89PNG\r\n\x1a\n")
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class FlabridgeGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report_sha(report), GOOD_SHA)

    def test_bad_report(self):
        report = report_of(bundle(
            licence="MIT", captions=[]))
        self.assertFalse(report["ok"])
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            {f["code"] for f in report["findings"]},
            {"flabridge-licence",
             "flabridge-caption-coverage"})
        self.assertEqual(report_sha(report), BAD_SHA)

    def test_warn_report(self):
        data_items = items()
        data_items[-1]["label"] = ""
        report = report_of(bundle(items=data_items))
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report_sha(report), WARN_SHA)

    def test_actionscript_blocks(self):
        data_items = items()
        data_items[0]["kind"] = "actionscript"
        self.assertIn("flabridge-actionscript",
                      codes_of(bundle(
                          items=data_items)))

    def test_omitted_high_blocks_rest_warns(self):
        data_items = items()
        data_items[0]["status"] = "omitted"
        self.assertIn("flabridge-omitted-high",
                      codes_of(bundle(
                          items=data_items)))
        data_items = items()
        data_items[3]["status"] = "omitted"
        codes = codes_of(bundle(items=data_items))
        self.assertIn("flabridge-omitted", codes)
        self.assertNotIn("flabridge-omitted-high",
                         codes)

    def test_approximated_no_note_severity(self):
        data_items = items()
        data_items[0]["status"] = "approximated"
        data_items[0]["note"] = ""
        report = report_of(bundle(items=data_items))
        self.assertIn(
            "flabridge-approximated-no-note",
            {f["code"] for f in report["findings"]
             if f["severity"] == "error"})
        data_items = items()
        data_items[6]["note"] = ""
        report = report_of(bundle(items=data_items))
        self.assertIn(
            "flabridge-approximated-no-note",
            {f["code"] for f in report["findings"]
             if f["severity"] == "warning"})

    def test_roundtrip_degraded_blocks(self):
        rt = round_trip()
        rt[0]["status"] = "omitted"
        self.assertIn(
            "flabridge-roundtrip-degraded",
            codes_of(bundle(round_trip=rt)))

    def test_roundtrip_missing_warns(self):
        rt = round_trip()[:-1]
        self.assertIn("flabridge-roundtrip-missing",
                      codes_of(bundle(round_trip=rt)))

    def test_unknown_and_duplicate_block(self):
        data_items = items()
        data_items[4]["ref"] = "ghost"
        self.assertIn("flabridge-unknown-ref",
                      codes_of(bundle(
                          items=data_items)))
        data_items = items()
        data_items[1]["id"] = "i1"
        self.assertIn("flabridge-duplicate-id",
                      codes_of(bundle(
                          items=data_items)))

    def test_bad_input_format_and_empty_block(self):
        data_items = items()
        data_items[0]["kind"] = "hologram"
        self.assertIn("flabridge-bad-input",
                      codes_of(bundle(
                          items=data_items)))
        self.assertIn("flabridge-format",
                      codes_of(bundle(format="swf")))
        self.assertIn(
            "flabridge-empty",
            codes_of(bundle(items=[])))

    def test_omitted_no_note_warns(self):
        data_items = items()
        data_items[3]["status"] = "omitted"
        data_items[3]["note"] = ""
        self.assertIn("flabridge-omitted-no-note",
                      codes_of(bundle(
                          items=data_items)))

    def test_timeline_outside_and_fast_caption(self):
        caps = [{"start_s": 0, "end_s": 1,
                 "text": "one two three four five"},
                {"start_s": 6, "end_s": 13,
                 "text": "every line tells a story"}]
        codes = codes_of(bundle(captions=caps))
        self.assertIn("flabridge-timeline-outside",
                      codes)
        self.assertIn("flabridge-fast-caption",
                      codes)

    def test_board_and_status_block(self):
        self.assertIn(
            "flabridge-board-undeclared",
            codes_of(bundle(board={})))
        self.assertIn(
            "flabridge-output-failed",
            codes_of(bundle(status="failed")))

    def test_invalid_input_blocks(self):
        data = bundle()
        data["items"] = "nope"
        data["rendered"] = {"stale": True}
        self.assertIn("flabridge-invalid-input",
                      codes_of(data))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn(
            "flabridge-rendered-mismatch",
            codes_of(data))

    def test_waiver_exact_code(self):
        data_items = items()
        data_items[-1]["label"] = ""
        data = bundle(items=data_items, accepted=[{
            "code": "flabridge-unlabelled",
            "reason": "label lands in host"}])
        report = report_of(data)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        coverage = flabridge.flabridge_coverage()
        self.assertEqual(coverage["total"], 7)
        self.assertEqual(coverage["enforced"], 7)
        self.assertEqual(coverage["guarantees"], [
            "declared", "items", "kinds",
            "compatibility", "roundtrip",
            "coverage", "exports"])

    def test_text_and_check(self):
        plan = flabridge.flabridge_plan(bundle())
        text = flabridge.flabridge_text(plan)
        self.assertIn("flabridge: 0 error(s)", text)
        check = flabridge.flabridge_check(plan)
        self.assertTrue(check["ok"])
        self.assertTrue(check["flabridge_ready"])

    def test_handler_measure_and_declared(self):
        handler = flabridge.HANDLERS[
            "film.flabridge"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["ok"])
        self.assertEqual(
            measured["rendered"]["sha256"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        self.assertTrue(declared["ok"])

    def test_handler_rejects(self):
        handler = flabridge.HANDLERS[
            "film.flabridge"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "only"})

    def test_demo_file_hash(self):
        with open("examples/flabridge_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 283)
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
            report_sha(demo["flabridge_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["flabridge_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["flabridge_failure"]),
            BAD_SHA)


class FlabridgeRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.flabridge",
                      flabridge.HANDLERS)
        self.assertIn("film.flabridge",
                      flabridge.INFO)
        if "film.flabridge" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 286)
            plan = core.plan(
                "جسر توافق تبادل صيغة أصلية عناصر "
                "مدعوم مقرّب محذوف رحلة عودة "
                "flabridge fla xfl bridge "
                "compatibility interchange "
                "supported approximated omitted "
                "actionscript round trip native")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.flabridge", ids)


class FlabridgeExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = captions()[:1]
        out = flabridge.flabridge_compile(
            *args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_kind_and_severity_aliases(self):
        data_items = items()
        data_items[2]["kind"] = "gradient-fill"
        data_items[0]["severity"] = "critical"
        data_items[4]["parent"] = \
            data_items[4].pop("ref")
        out = flabridge.flabridge_compile(
            "t", data_items, 12.0, format="xfl",
            round_trip=round_trip(),
            captions=captions())
        self.assertEqual(out["format"], "xfl")
        self.assertTrue(out["stats"]["ship_ready"])

    def test_no_captions_zero_coverage(self):
        args, kwargs = args_kwargs()
        del kwargs["captions"]
        out = flabridge.flabridge_compile(
            *args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_no_round_trip_no_missing(self):
        out = flabridge.flabridge_compile(
            "t", items(), 12.0, captions=captions())
        self.assertEqual(
            out["stats"]["round_trip_missing"], [])
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data)
        report_of(data)
        self.assertEqual(data, snapshot)

    def test_duplicate_label_warns(self):
        data_items = items()
        data_items[1]["label"] = \
            data_items[0]["label"]
        self.assertIn(
            "flabridge-duplicate-label",
            codes_of(bundle(items=data_items)))

    def test_status_unknown_blocks(self):
        self.assertIn(
            "flabridge-status-unknown",
            codes_of(bundle(status="shipped")))

    def test_count_weighted_coverage(self):
        data_items = items()
        data_items[0]["status"] = "omitted"
        data_items[0]["severity"] = "low"
        st = flabridge.flabridge_compile(
            "t", data_items, 12.0,
            round_trip=round_trip(),
            captions=captions())["stats"]
        self.assertEqual(st["omitted_pct"], 33.333333)
        self.assertEqual(st["omitted_items"], 1)


if __name__ == "__main__":
    unittest.main()
