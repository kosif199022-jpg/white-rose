"""اختبارات بوابة film.keeplist (قائمة حفظ ورقة
السبرايت، run169).

ورقة إثبات القلم الحي نفسها (keeplist-demo:
6 علامات وجه أولًا، 24 إطارًا، 12fps، ثانيتان،
فقد 4/144 خلية 2.8%، إصلاح 3 إطارات من أقرب
محتفظ، غير ملموس أدنى 0.96، مجسّات 3/3،
تعليقات 100%)؛ حقائق الإثبات معاد إنتاجها: عند
0.42 الإطار f5 فاقد cheek_mole مُصلح من f4،
جاهز للشحن. التجميع 67f65ba3… والجيدة
0c1e713b… والسيئة 16d0c65e… (رخصة MIT
وتعليقات فارغة، خطآن) والتحذيرية da5362e5…
(إطار أخير بلا وسم) وat 0.42 ‏b39f4043… وSVG
‏1c1c0ce1… والفصول 1219b5d3… والبيان
5cb1adc4… وتصدير JSON ‏a5483f8c… وCSV
‏7baa199f… وتقرير القلم a30665e9… وdemo
القلم 266deb0a… كلها مطابقة للقلم. PNG الخام
dce58f01… وورقة القلم المنشورة مركّبة
b0d40b7b….
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, keeplist

GOOD_SHA = ("0c1e713b0431767e39891318b452ff52a0d"
            "3228a84c61d91826889967e65f4a0")
BAD_SHA = ("16d0c65ec1ece7fec086d091e9d9f517fdd1"
           "699466a82db323bf4a615c3e177d")
WARN_SHA = ("da5362e515e117fc6a1063a2799cb6eb8f1a"
            "4d382785b988f8dca697fd250442")
COMPILE_SHA = ("67f65ba3d8f6f3e724a6ef06166c00c8fe"
               "aa03e4a0c014cde3270edd2856fee9")
AT_SHA = ("b39f40437c8878a7df11b94b04a9673e1475b"
          "a7d52d5bab90ee82e1e958d1675")
SVG_SHA = ("1c1c0ce15bab56096cbbc44a2321e210f7dbd"
           "b3f0d0f1d87867bb52b37bde715")
CHAPTERS_SHA = ("1219b5d3a53621e9b84305573116d625b"
                "da68b4ca404caa01e2863262ae7b9ea")
MANIFEST_SHA = ("5cb1adc4a2d715d48d40f0b349994f49b"
                "f638de6dfc9334479aff75c0be0975a")
EXPORT_JSON_SHA = ("a5483f8ce6dcb744442bee6d78ff4f0"
                   "8f3ec6bbb3732ffd9c6f40e04e148b6e3")
EXPORT_CSV_SHA = ("7baa199fd037e9e3756d38cf9c264fc9"
                  "3ebbab6b0bed616b2aec0bfdc69f5f4d")
PNG_SHA = ("dce58f01a367b799bb1cccf991a179e9e06f"
           "88238ed16d958cfa631e98d0e4f1")


def marks():
    return [
        {"id": "brow_mark", "label": "Brow mark",
         "kind": "face"},
        {"id": "cheek_mole", "label": "Cheek mole",
         "kind": "face"},
        {"id": "braid_tip", "label": "Braid tip",
         "kind": "body"},
        {"id": "boot_stripe", "label": "Boot stripe",
         "kind": "body"},
        {"id": "satchel_clasp",
         "label": "Satchel clasp", "kind": "prop"},
        {"id": "coat_red", "label": "Coat red",
         "kind": "colour"}]


def frames():
    ids = [m["id"] for m in marks()]
    rows = []
    for i in range(24):
        present = list(ids)
        repaired, untouched = "", 1.0
        if i == 5:
            present.remove("cheek_mole")
            repaired, untouched = "f4", 0.97
        if i == 11:
            present.remove("boot_stripe")
            present.remove("satchel_clasp")
            repaired, untouched = "f10", 0.96
        if i == 17:
            present.remove("braid_tip")
            repaired, untouched = "f16", 0.98
        rows.append({
            "id": "f%d" % i, "label": "Frame %d" % i,
            "t_s": round(i / 12.0, 6),
            "present": present, "foot_x": 100,
            "foot_y": 200, "ground_y": 200,
            "repaired_from": repaired,
            "untouched_share": untouched})
    return rows


def probes():
    return [{"t_s": 0.0, "expect_mark": "brow_mark",
             "expect_present": True},
            {"t_s": round(5 / 12.0, 6),
             "expect_mark": "cheek_mole",
             "expect_present": False},
            {"t_s": round(11 / 12.0, 6),
             "expect_mark": "boot_stripe",
             "expect_present": False}]


def captions():
    return [{"start_s": 0, "end_s": 1,
             "text": "every mark stays put"},
            {"start_s": 1, "end_s": 2,
             "text": "nothing lost between frames"}]


def bundle(**over):
    data = {"board": {"name": "keeplist-demo"},
            "licence": "contract-only",
            "title": "keeplist-demo",
            "marks": marks(), "frames": frames(),
            "duration_s": 2.0, "probes": probes(),
            "captions": captions(), "fps": 12,
            "confirmed": True, "loop": True,
            "max_foot_slide_px": 2.0,
            "min_untouched": 0.85,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            keeplist.keeplist_compile(
                data["title"], data["marks"],
                data["frames"], data["duration_s"],
                **keeplist._keeplist_kwargs(data))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    return (("keeplist-demo", marks(), frames(), 2.0),
            {"probes": probes(),
             "captions": captions(), "fps": 12,
             "confirmed": True, "loop": True,
             "max_foot_slide_px": 2.0,
             "min_untouched": 0.85})


def report_of(data):
    return keeplist.keeplist_report(
        keeplist.keeplist_plan(data))


def codes_of(data):
    return {f["code"] for f in
            keeplist.keeplist_check(
                keeplist.keeplist_plan(
                    data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class KeeplistCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = keeplist.keeplist_compile(*args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["marks"], 6)
        self.assertEqual(st["frames"], 24)
        self.assertEqual(st["cells"], 144)
        self.assertEqual(st["lost_cells"], 4)
        self.assertEqual(st["loss_share"], 0.027778)
        self.assertEqual(st["repaired_frames"], 3)
        self.assertEqual(st["probes_passed"], 3)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertTrue(st["ship_ready"])

    def test_kind_mix_and_face_loss(self):
        args, kwargs = args_kwargs()
        st = keeplist.keeplist_compile(
            *args, **kwargs)["stats"]
        self.assertEqual(st["kind_mix"],
                         {"face": 2, "body": 2,
                          "prop": 1, "colour": 1})
        self.assertEqual(st["face_lost_cells"], 1)
        self.assertEqual(st["frames_with_loss"], 3)
        self.assertEqual(st["untouched_min"], 0.96)
        self.assertTrue(st["face_first"])
        self.assertFalse(st["seam_mismatch"])

    def test_at_042_state(self):
        args, kwargs = args_kwargs()
        hit = keeplist.keeplist_at(*args, 0.42, **kwargs)
        self.assertEqual(report_sha(hit), AT_SHA)
        self.assertEqual(hit["frame"], "f5")
        self.assertEqual(hit["lost"], ["cheek_mole"])
        self.assertEqual(hit["repaired_from"], "f4")

    def test_at_pure_and_deterministic(self):
        args, kwargs = args_kwargs()
        first = keeplist.keeplist_at(
            *args, 1.37, **kwargs)
        keeplist.keeplist_at(*args, 0.1, **kwargs)
        again = keeplist.keeplist_at(
            *args, 1.37, **kwargs)
        self.assertEqual(first, again)

    def test_at_outside_refused(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            keeplist.keeplist_at(*args, 3.0, **kwargs)
        with self.assertRaises(ValueError):
            keeplist.keeplist_at(*args, -1.0, **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            keeplist.keeplist_compile("", marks(),
                                      frames(), 2.0)
        with self.assertRaises(ValueError):
            keeplist.keeplist_compile(
                "t", marks(), frames(), 0)
        with self.assertRaises(ValueError):
            keeplist.keeplist_compile(
                "t", "nope", frames(), 2.0)
        with self.assertRaises(ValueError):
            keeplist.keeplist_compile(
                "t", marks(), ["nope"], 2.0)

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            keeplist.keeplist_svg_text(
                *args, **kwargs)), SVG_SHA)
        self.assertEqual(text_sha(
            keeplist.keeplist_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            keeplist.keeplist_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)
        self.assertEqual(text_sha(
            keeplist.keeplist_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        self.assertEqual(text_sha(
            keeplist.keeplist_export_csv_text(
                *args, **kwargs)), EXPORT_CSV_SHA)

    def test_export_sheet_contents(self):
        args, kwargs = args_kwargs()
        payload = json.loads(
            keeplist.keeplist_export_json_text(
                *args, **kwargs))
        self.assertEqual(payload["frames"], 24)
        self.assertEqual(payload["lost_cells"], 4)
        self.assertTrue(payload["ship_ready"])
        self.assertEqual(
            len(payload["by_state"]["repaired"]), 3)
        csv_text = keeplist.keeplist_export_csv_text(
            *args, **kwargs)
        self.assertIn("f5,Frame 5,0.416667", csv_text)
        svg = keeplist.keeplist_svg_text(*args, **kwargs)
        self.assertIn('id="cell-f5-cheek_mole"', svg)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = keeplist.keeplist_png_bytes(*args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class KeeplistGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["ok"])
        self.assertTrue(report["keeplist_ready"])

    def test_bad_report(self):
        report = report_of(bundle(
            licence="MIT", captions=[]))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertFalse(report["keeplist_ready"])

    def test_warn_report(self):
        rows = frames()
        rows[-1]["label"] = ""
        report = report_of(bundle(frames=rows))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertEqual(report["warnings"], 1)
        self.assertTrue(report["keeplist_ready"])

    def test_unconfirmed_blocks(self):
        self.assertIn("keeplist-unconfirmed",
                      codes_of(bundle(confirmed=False)))

    def test_unrepaired_and_wrong_source_block(self):
        rows = frames()
        rows[5]["repaired_from"] = ""
        self.assertIn("keeplist-loss-unrepaired",
                      codes_of(bundle(frames=rows)))
        rows = frames()
        rows[5]["repaired_from"] = "f0"
        self.assertIn("keeplist-repair-source",
                      codes_of(bundle(frames=rows)))

    def test_untouched_low_blocks_and_warns(self):
        rows = frames()
        rows[5]["untouched_share"] = 0.5
        self.assertIn("keeplist-untouched-low",
                      codes_of(bundle(frames=rows)))
        rows = frames()
        rows[5]["untouched_share"] = 0.9
        self.assertIn("keeplist-untouched-warn",
                      codes_of(bundle(frames=rows)))

    def test_foot_slide_severe_blocks_any_warns(self):
        rows = frames()
        rows[10]["foot_x"] = 120
        self.assertIn("keeplist-foot-slide",
                      codes_of(bundle(frames=rows)))
        rows = frames()
        for row in rows[12:]:
            row["foot_x"] = 103
        codes = codes_of(bundle(frames=rows))
        self.assertIn("keeplist-foot-slide", codes)

    def test_loop_seam_blocks(self):
        rows = frames()
        rows[-1]["present"] = [
            m for m in rows[-1]["present"]
            if m != "coat_red"]
        rows[-1]["repaired_from"] = "f22"
        self.assertIn("keeplist-loop-seam",
                      codes_of(bundle(frames=rows)))

    def test_probe_mismatch_and_unknown_block(self):
        bad = [{"t_s": 0.0, "expect_mark": "brow_mark",
                "expect_present": False}]
        self.assertIn("keeplist-probe-mismatch",
                      codes_of(bundle(probes=bad)))
        unknown = [{"t_s": 0.0, "expect_mark": "nope",
                    "expect_present": True}]
        self.assertIn("keeplist-unknown-ref",
                      codes_of(bundle(probes=unknown)))

    def test_bad_marks_and_frames_block(self):
        bad_marks = marks()
        bad_marks[0]["kind"] = "hat"
        self.assertIn("keeplist-bad-input",
                      codes_of(bundle(marks=bad_marks)))
        rows = frames()
        rows[1]["present"] = rows[1]["present"] + ["nope"]
        self.assertIn("keeplist-bad-input",
                      codes_of(bundle(frames=rows)))

    def test_duplicate_and_outside_block(self):
        rows = frames()
        rows[8]["id"] = "f0"
        self.assertIn("keeplist-duplicate-id",
                      codes_of(bundle(frames=rows)))
        rows = frames()
        rows[8]["t_s"] = 0.0
        self.assertIn("keeplist-duplicate-time",
                      codes_of(bundle(frames=rows)))
        rows = frames()
        rows[8]["t_s"] = 99.0
        self.assertIn("keeplist-outside",
                      codes_of(bundle(frames=rows)))

    def test_format_and_empty_block(self):
        self.assertIn("keeplist-format",
                      codes_of(bundle(fps=0)))
        self.assertIn("keeplist-format", codes_of(
            bundle(min_untouched=2.0)))
        self.assertIn("keeplist-empty",
                      codes_of(bundle(frames=[])))
        self.assertIn("keeplist-empty",
                      codes_of(bundle(marks=[])))

    def test_warnings(self):
        rows = frames()
        rows[1]["label"] = "Frame 0"
        self.assertIn("keeplist-duplicate-label",
                      codes_of(bundle(frames=rows)))
        rows = list(reversed(frames()))
        self.assertIn("keeplist-unsorted",
                      codes_of(bundle(frames=rows)))
        shuffled = marks()[2:] + marks()[:2]
        self.assertIn("keeplist-face-not-first",
                      codes_of(bundle(marks=shuffled)))

    def test_dropped_and_loss_share_warn(self):
        rows = frames()[::6]
        self.assertIn("keeplist-dropped",
                      codes_of(bundle(frames=rows)))
        rows = frames()
        for row in rows:
            row["present"] = row["present"][:2]
            row["repaired_from"] = "f0"
        self.assertIn("keeplist-loss-share-high",
                      codes_of(bundle(frames=rows)))

    def test_timeline_and_fast_caption(self):
        caps = [{"start_s": 1, "end_s": 99,
                 "text": "late"}]
        self.assertIn("keeplist-timeline-outside",
                      codes_of(bundle(captions=caps)))
        fast = [{"start_s": 0, "end_s": 2,
                 "text": "word " * 50}]
        self.assertIn("keeplist-fast-caption",
                      codes_of(bundle(captions=fast)))

    def test_board_and_status_block(self):
        self.assertIn("keeplist-board-undeclared",
                      codes_of(bundle(board={})))
        self.assertIn("keeplist-output-failed",
                      codes_of(bundle(status="failed")))

    def test_invalid_input_blocks(self):
        self.assertIn("keeplist-invalid-input",
                      codes_of(bundle(duration_s=0)))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn("keeplist-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        data = bundle(licence="MIT")
        data["accepted"] = [{
            "code": "keeplist-licence",
            "reason": "owner accepted"}]
        report = report_of(data)
        self.assertTrue(report["ok"])
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        cov = keeplist.keeplist_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(cov["guarantees"], [
            "declared", "marks", "frames", "losses",
            "repair", "loop", "exports"])

    def test_text_and_check(self):
        plan = keeplist.keeplist_plan(bundle())
        text = keeplist.keeplist_text(plan)
        self.assertIn("SHIPS", text)
        check = keeplist.keeplist_check(plan)
        self.assertTrue(check["keeplist_ready"])
        self.assertTrue(check["complete"])
        self.assertTrue(check["keeplist_verified"])

    def test_handler_measure_and_declared(self):
        handler = keeplist.HANDLERS["film.keeplist"]
        measured = handler({
            "board": {"name": "keeplist-demo"},
            "licence": "contract-only",
            "title": "keeplist-demo",
            "marks": marks(), "frames": frames(),
            "duration_s": 2.0, "probes": probes(),
            "captions": captions(), "fps": 12})
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["keeplist_ready"])
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        self.assertEqual(declared["capability"],
                         "film.keeplist")

    def test_handler_rejects(self):
        handler = keeplist.HANDLERS["film.keeplist"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})

    def test_demo_file_hash(self):
        with open("examples/keeplist_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 290)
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
            report_sha(demo["keeplist_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["keeplist_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["keeplist_failure"]),
            BAD_SHA)


class KeeplistRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.keeplist", keeplist.HANDLERS)
        self.assertIn("film.keeplist", keeplist.INFO)
        if "film.keeplist" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 329)
            plan = core.plan(
                "قائمة حفظ علامات ورقة سبرايت وجه "
                "أولًا مؤكدة فقد إصلاح أقرب محتفظ "
                "بكسلات غير ملموسة انزلاق قدم ختم "
                "حلقة keeplist sprite sheet keep "
                "list marks face first confirmed "
                "loss repair nearest keeper "
                "untouched foot slide loop seam")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.keeplist", ids)


class KeeplistExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = captions()[:1]
        out = keeplist.keeplist_compile(*args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_no_captions_zero_coverage(self):
        args, kwargs = args_kwargs()
        kwargs["captions"] = []
        out = keeplist.keeplist_compile(*args, **kwargs)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.0)

    def test_no_probes(self):
        args, kwargs = args_kwargs()
        kwargs["probes"] = []
        out = keeplist.keeplist_compile(*args, **kwargs)
        self.assertEqual(out["stats"]["probes"], 0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        rows = frames()
        snapshot = copy.deepcopy(rows)
        keeplist.keeplist_compile(
            "keeplist-demo", marks(), rows, 2.0,
            probes=probes(), captions=captions())
        self.assertEqual(rows, snapshot)

    def test_status_unknown_blocks(self):
        self.assertIn(
            "keeplist-status-unknown",
            codes_of(bundle(status="shipped")))

    def test_repair_tie_goes_earlier(self):
        rows = frames()
        rows[5]["repaired_from"] = "f6"
        self.assertIn("keeplist-repair-source",
                      codes_of(bundle(frames=rows)))


if __name__ == "__main__":
    unittest.main()
