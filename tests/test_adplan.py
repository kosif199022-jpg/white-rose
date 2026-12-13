"""اختبارات بوابة film.adplan (إعلان الجملة الواحدة).

مقطع إثبات القلم الحي نفسه (adplan-demo: جملة
«A harbour cafe wakes before the town»، سؤالا
استقبال مجابان، 4 لقطات ستوري بورد تبلط 15
ثانية بصور ثابتة رخيصة مجموعها 1.0، معاينة
وتكلفة معتمدتان 12.5، 7 أصول مولّدة مجموعها
11.0 فالكلية 12.0 وحصة الصور 8.3333%، تعليقات
تغطية 100%، مجسّات 2/2)؛ حقائق الإثبات معاد
إنتاجها: عند ثانية واحدة إطار 30 ولقطة s1 ونص
The harbour wakes وانتقال cut، جاهز للشحن.
التجميع b6fcb454… والجيدة 279b6fcc… والسيئة
fb14850c… (رخصة MIT وتعليقات فارغة، خطآن)
والتحذيرية 5fc2ee25… (لقطة بلا وسم) وat ‏1s
‏843b176b… وSVG ‏0542952a… والفصول d3df55bf…
والبيان 8e8d8de0… وتصدير JSON ‏ea7ac6d8…
وCSV ‏a0ee733e… وتقرير القلم cb162242… وdemo
القلم 5b9f4ed1… كلها مطابقة للقلم. ورقة القلم
المنشورة 14a12b9b….
"""
import copy
import hashlib
import json
import unittest

from white_rose import adplan, core

GOOD_SHA = ("279b6fcc0849b356a59b66b2457ee2fcdb0e2e3"
            "d7c69ea3674cd0182fc526688")
BAD_SHA = ("fb14850cb319336bbd481da465ac1238b58d185"
           "7e2807889f30464ecc0b7b79d")
WARN_SHA = ("5fc2ee25cbf9f3193366cfa80e9df7fb75a21ce"
            "fd32cf269fa1d135f45c3b976")
COMPILE_SHA = ("b6fcb454b8221b69d41760074a8209a96d825"
               "840eaf7542a06dc7147980d37ad")
AT_SHA = ("843b176b8b09b446922b85b72d808fd3fc3aca826"
          "9de49ae049e554d43314d59")
SVG_SHA = ("0542952a7b5b267f489fc44515391da9ec684a6a"
           "8342f7b620d60b96728f3ed3")
CHAPTERS_SHA = ("d3df55bf6b38d9d0aa8cb6f374fa99d5d92c"
                "f369864ed3702800ca010569ec84")
MANIFEST_SHA = ("8e8d8de0f5f2301deb27c593d3f7d39a7383"
                "f5d8cb3a71acd9c5a0e161baef80")
EXPORT_JSON_SHA = ("ea7ac6d8f8ed2898a87d2048dad927f97"
                   "f1d78fe74322821aef93bbf981c5b1b")
EXPORT_CSV_SHA = ("a0ee733e9d7ecb699591084a2efb24c34b"
                  "b03464abaa62dd329afd1d060af005")
PNG_SHA = ("86c42de585fc6cb7e16605223ab4f9d8373f71e1"
           "f8346538f4af4c995ac5e79c")


def brief():
    return {"sentence": "A harbour cafe wakes "
            "before the town",
            "product": "Harbour cafe",
            "audience": "early risers",
            "cta": "Visit at dawn",
            "recipe": "hook-demo-cta"}


def shots():
    return [
        {"id": "s1", "label": "Hook", "start_s": 0,
         "end_s": 4, "copy": "The harbour wakes",
         "still_hash": "still1", "still_cost": 0.25,
         "transition_in": "cut"},
        {"id": "s2", "label": "Pour", "start_s": 4,
         "end_s": 8, "copy": "First pour at dawn",
         "still_hash": "still2", "still_cost": 0.25,
         "transition_in": "fade"},
        {"id": "s3", "label": "Steam", "start_s": 8,
         "end_s": 12, "copy": "Steam over the quay",
         "still_hash": "still3", "still_cost": 0.25,
         "transition_in": "wipe"},
        {"id": "s4", "label": "CTA", "start_s": 12,
         "end_s": 15, "copy": "Visit at dawn",
         "still_hash": "still4", "still_cost": 0.25,
         "transition_in": "dissolve"}]


def bundle(**over):
    data = {"board": {"name": "adplan-demo"},
            "licence": "contract-only",
            "title": "adplan-demo",
            "brief": brief(), "shots": shots(),
            "duration_s": 15.0, "fps": 30,
            "questions": [
                {"question": "Who is it for?",
                 "answer": "early risers"},
                {"question": "What action?",
                 "answer": "visit at dawn"}],
            "approvals": {
                "preview_approved": True,
                "cost_approved": True,
                "approved_cost": 12.5},
            "assets": [
                {"id": "a1", "label": "Shot one",
                 "kind": "shot", "hash": "h1",
                 "cost": 2.0, "shot": "s1",
                 "generated": True},
                {"id": "a2", "label": "Shot two",
                 "kind": "shot", "hash": "h2",
                 "cost": 2.0, "shot": "s2",
                 "generated": True},
                {"id": "a3", "label": "Shot three",
                 "kind": "shot", "hash": "h3",
                 "cost": 2.0, "shot": "s3",
                 "generated": True},
                {"id": "a4", "label": "Shot four",
                 "kind": "shot", "hash": "h4",
                 "cost": 2.0, "shot": "s4",
                 "generated": True},
                {"id": "m1", "label": "Music",
                 "kind": "music", "hash": "hm",
                 "cost": 1.5, "shot": None,
                 "generated": True},
                {"id": "v1", "label": "Voiceover",
                 "kind": "voice", "hash": "hv",
                 "cost": 1.0, "shot": None,
                 "generated": True},
                {"id": "x1", "label": "Cup clink",
                 "kind": "sfx", "hash": "hx",
                 "cost": 0.5, "shot": "s2",
                 "generated": True}],
            "captions": [
                {"start_s": 0, "end_s": 4,
                 "text": "The harbour wakes"},
                {"start_s": 4, "end_s": 8,
                 "text": "First pour at dawn"},
                {"start_s": 8, "end_s": 12,
                 "text": "Steam over the quay"},
                {"start_s": 12, "end_s": 15,
                 "text": "Visit at dawn"}],
            "exports": [
                {"id": "e1", "label": "Reel",
                 "kind": "mp4", "fps": 30},
                {"id": "e2", "label": "Subs",
                 "kind": "srt", "fps": 30}],
            "probes": [
                {"t_s": 1.0, "expect_shot": "s1"},
                {"t_s": 13.0, "expect_shot": "s4"}],
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = adplan.adplan_compile(
            data["title"], data["brief"],
            data["shots"],
            **adplan._adplan_kwargs(data))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    data = bundle()
    return ((data["title"], data["brief"],
             data["shots"]),
            adplan._adplan_kwargs(data))


def report_of(data):
    return adplan.adplan_report(
        adplan.adplan_plan(data))


def codes_of(data):
    return {f["code"] for f in adplan.adplan_check(
        adplan.adplan_plan(data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class AdplanCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = adplan.adplan_compile(*args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["shots"], 4)
        self.assertEqual(st["questions"], 2)
        self.assertEqual(st["assets"], 7)
        self.assertEqual(st["still_cost"], 1.0)
        self.assertEqual(st["generated_cost"], 11.0)
        self.assertEqual(st["total_cost"], 12.0)
        self.assertEqual(st["approved_cost"], 12.5)
        self.assertEqual(st["still_share"], 0.083333)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(out["frames"], 450)
        self.assertTrue(st["ship_ready"])

    def test_at_1s_state(self):
        args, kwargs = args_kwargs()
        at = adplan.adplan_at(*args, 1.0, **kwargs)
        self.assertEqual(report_sha(at), AT_SHA)
        self.assertEqual(at["frame"], 30)
        self.assertEqual(at["shot"], "s1")
        self.assertEqual(at["copy"], "The harbour wakes")
        self.assertEqual(at["transition_in"], "cut")
        self.assertEqual(at["total_cost"], 12.0)

    def test_at_pure_and_deterministic(self):
        args, kwargs = args_kwargs()
        self.assertEqual(
            adplan.adplan_at(*args, 1.0, **kwargs),
            adplan.adplan_at(*args, 1.0, **kwargs))

    def test_at_outside_refused(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            adplan.adplan_at(*args, 15.0, **kwargs)
        with self.assertRaises(ValueError):
            adplan.adplan_at(*args, -1.0, **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            adplan.adplan_compile("", brief(), shots())
        with self.assertRaises(ValueError):
            adplan.adplan_compile("x", "no", shots())
        with self.assertRaises(ValueError):
            adplan.adplan_compile("x", brief(), "no")
        with self.assertRaises(ValueError):
            adplan.adplan_compile(
                "x", brief(), shots(), fps="fast")

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            adplan.adplan_svg_text(*args, **kwargs)),
            SVG_SHA)
        self.assertEqual(text_sha(
            adplan.adplan_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            adplan.adplan_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)

    def test_export_contents(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            adplan.adplan_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        csv = adplan.adplan_export_csv_text(
            *args, **kwargs)
        self.assertEqual(text_sha(csv), EXPORT_CSV_SHA)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = adplan.adplan_png_bytes(*args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)

    def test_good_report(self):
        report = report_of(bundle())
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["adplan_ready"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)

    def test_bad_report(self):
        report = report_of(bundle(licence="MIT",
                                  captions=[]))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            set(report["by_code"]),
            {"adplan-licence",
             "adplan-caption-coverage"})

    def test_warn_report(self):
        rows = shots()
        rows[0]["label"] = ""
        report = report_of(bundle(shots=rows))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertEqual(report["warnings"], 1)
        self.assertTrue(report["ok"])

    def test_missing_brief_field_block(self):
        data = brief()
        data["cta"] = ""
        self.assertIn("adplan-brief",
                      codes_of(bundle(brief=data)))

    def test_unanswered_question_block(self):
        data = bundle()
        data["questions"][0]["answer"] = ""
        self.assertIn("adplan-brief",
                      codes_of(bundle(
                          questions=data["questions"])))

    def test_question_count_block(self):
        self.assertIn("adplan-brief",
                      codes_of(bundle(questions=[])))

    def test_tiling_gap_block(self):
        rows = shots()
        rows[1]["start_s"] = 5
        self.assertIn("adplan-storyboard",
                      codes_of(bundle(shots=rows)))

    def test_missing_still_block(self):
        rows = shots()
        rows[0]["still_hash"] = ""
        self.assertIn("adplan-storyboard",
                      codes_of(bundle(shots=rows)))

    def test_duplicate_shot_block(self):
        rows = shots()
        rows[1]["id"] = "s1"
        self.assertIn("adplan-storyboard",
                      codes_of(bundle(shots=rows)))

    def test_short_shot_warns(self):
        rows = shots()
        rows[0]["end_s"] = 0.5
        rows[1]["start_s"] = 0.5
        self.assertIn("adplan-short-shot",
                      codes_of(bundle(shots=rows)))

    def test_unapproved_generation_block(self):
        data = bundle()
        data["approvals"]["preview_approved"] = False
        self.assertIn("adplan-approval",
                      codes_of(bundle(
                          approvals=data["approvals"])))

    def test_over_budget_block(self):
        data = bundle()
        data["approvals"]["approved_cost"] = 10.0
        self.assertIn("adplan-approval",
                      codes_of(bundle(
                          approvals=data["approvals"])))

    def test_stills_not_cheap_warns(self):
        rows = shots()
        for row in rows:
            row["still_cost"] = 2.0
        data = bundle()
        data["approvals"]["approved_cost"] = 30.0
        self.assertIn("adplan-stills-not-cheap",
                      codes_of(bundle(
                          shots=rows,
                          approvals=data["approvals"])))

    def test_missing_music_block(self):
        data = bundle()
        assets = [a for a in data["assets"]
                  if a["kind"] != "music"]
        self.assertIn("adplan-assets",
                      codes_of(bundle(assets=assets)))

    def test_asset_unknown_shot_block(self):
        data = bundle()
        data["assets"][0]["shot"] = "s99"
        self.assertIn("adplan-assets",
                      codes_of(bundle(
                          assets=data["assets"])))

    def test_asset_missing_hash_block(self):
        data = bundle()
        data["assets"][0]["hash"] = ""
        self.assertIn("adplan-assets",
                      codes_of(bundle(
                          assets=data["assets"])))

    def test_big_chunk_block(self):
        caps = [{"start_s": 0, "end_s": 15,
                 "text": " ".join(["word"] * 40)}]
        self.assertIn("adplan-caption-chunk",
                      codes_of(bundle(captions=caps)))

    def test_export_fps_mismatch_block(self):
        data = bundle()
        data["exports"][0]["fps"] = 24
        self.assertIn("adplan-exports",
                      codes_of(bundle(
                          exports=data["exports"])))

    def test_missing_mp4_block(self):
        data = bundle()
        self.assertIn("adplan-exports",
                      codes_of(bundle(
                          exports=data["exports"][1:])))

    def test_probe_mismatch_and_unknown_block(self):
        probes = [{"t_s": 1.0, "expect_shot": "s4"},
                  {"t_s": 99.0, "expect_shot": "s1"}]
        codes = codes_of(bundle(probes=probes))
        self.assertIn("adplan-probe-mismatch", codes)
        self.assertIn("adplan-unknown-probe", codes)

    def test_format_and_empty_block(self):
        self.assertIn("adplan-format",
                      codes_of(bundle(fps=13)))
        self.assertIn("adplan-empty",
                      codes_of(bundle(shots=[])))

    def test_timeline_and_fast_caption(self):
        caps = [{"start_s": 0, "end_s": 30,
                 "text": " ".join(["word"] * 200)}]
        codes = codes_of(bundle(captions=caps))
        self.assertIn("adplan-timeline-outside", codes)
        self.assertIn("adplan-fast-caption", codes)

    def test_board_and_status_block(self):
        self.assertIn("adplan-board-undeclared",
                      codes_of(bundle(board={})))
        self.assertIn("adplan-status-unknown",
                      codes_of(bundle(status="weird")))
        self.assertIn("adplan-output-failed",
                      codes_of(bundle(status="failed")))

    def test_invalid_input_blocks(self):
        self.assertIn("adplan-invalid-input",
                      codes_of(bundle(brief="no")))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                title="other")
        self.assertIn("adplan-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        rows = shots()
        rows[0]["label"] = ""
        data = bundle(shots=rows, accepted=[
            {"code": "adplan-unlabelled",
             "reason": "hook label in credits"}])
        report = report_of(data)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        cov = adplan.adplan_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(
            cov["guarantees"],
            ["declared", "brief", "storyboard",
             "approval", "assets", "captions",
             "totals"])

    def test_text_and_check(self):
        plan = adplan.adplan_plan(bundle())
        self.assertTrue(adplan.adplan_check(plan)["ok"])
        self.assertIn("SHIPS", adplan.adplan_text(plan))

    def test_handler_measure_and_declared(self):
        handler = adplan.HANDLERS["film.adplan"]
        data = bundle()
        del data["rendered"]
        measured = handler(data)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["adplan_ready"])
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = adplan.HANDLERS["film.adplan"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})

    def test_demo_file_hash(self):
        with open("examples/adplan_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 303)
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
            report_sha(demo["adplan_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["adplan_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["adplan_failure"]), BAD_SHA)


class AdplanRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.adplan", adplan.HANDLERS)
        self.assertIn("film.adplan", adplan.INFO)
        if "film.adplan" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 399)
            plan_dict = core.plan(
                "إعلان جملة واحدة موجز أسئلة استقبال "
                "ستوري بورد صور ثابتة اعتماد معاينة "
                "تكلفة adplan cutkit")
            ids = [s["id"] for s in plan_dict["steps"]]
            self.assertIn("film.adplan", ids)


class AdplanExtraTests(unittest.TestCase):
    def test_no_probes(self):
        args, kwargs = args_kwargs()
        kwargs["probes"] = []
        out = adplan.adplan_compile(*args, **kwargs)
        self.assertEqual(len(out["probes"]), 0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        rows = shots()
        snapshot = copy.deepcopy(rows)
        adplan.adplan_compile(
            "adplan-demo", brief(), rows,
            **adplan._adplan_kwargs(bundle()))
        self.assertEqual(rows, snapshot)

    def test_probe_shots(self):
        args, kwargs = args_kwargs()
        out = adplan.adplan_compile(*args, **kwargs)
        self.assertTrue(all(r["passed"]
                            for r in out["probes"]))

    def test_unlabelled_asset_warns(self):
        data = bundle()
        data["assets"][0]["label"] = ""
        self.assertIn("adplan-unlabelled",
                      codes_of(bundle(
                          assets=data["assets"])))


if __name__ == "__main__":
    unittest.main()
