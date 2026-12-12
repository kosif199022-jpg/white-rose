"""اختبارات بوابة film.stepbill (فاتورة خطوات، run154).

مراحل وخطوات ومسارات وتعليقات إثبات القلم الحي
نفسها (stepbill-demo: 6 مراحل، 9 خطوات، 3 مسارات،
ميزانية 200، 12 ثانية)؛ حقائق الإثبات معاد
إنتاجها: محاولات 14، مجموع 136.0، هدر إعادات
45.0، باقٍ 64.0، تعليقات 100%. التجميع
5c56ceb3… والجيدة d92614f3… والسيئة 17cbdef0…
(رخصة MIT وتعليقات فارغة، خطآن) والتحذيرية
5b1630a9… (مراحل بلا عناوين) وat(clip)
‏f3912903… وSVG ‏c77797b6… والفصول fdc5868b…
والبيان e998128e… ودفتر JSON ‏a620c742… وCSV
‏b426e102… وتقرير القلم 5cdf75dc… وdemo القلم
d06c359f… كلها مطابقة للقلم. PNG الخام
c64e4eb0… وورقة القلم المنشورة مركّبة
bd93ef3a….
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, stepbill

GOOD_SHA = ("d92614f3cf81baaf9f308af6ab62366d9c01a"
            "5d0b7c2de755e69b41b164fd0a6")
BAD_SHA = ("17cbdef0e107ba56f35f6c79cdf14ab930aff"
           "ecd52d73d5cf824fc9d82dcacfa")
WARN_SHA = ("5b1630a92a00df8085f23f7bafeb9a4859f6b"
            "af11312dc1f85ae0e4f80a4fb46")
COMPILE_SHA = ("5c56ceb31d0d74d973994d8f34cc978ac39c"
               "1271472923d4e36c6eb143117c46")
AT_SHA = ("f39129039b4efc0dbaa2c07f7a5269390cbd5bf"
          "b64de3f6629c3833eff7dd98f")
LEDGER_SHA = ("95366dfa1f6ebbb4283abeee837af0e0829e6"
              "e1540766536ba2b8f640f9016b2")
SVG_SHA = ("c77797b6c78522679c0e1b54d5152b073b693a4"
           "f7be5c4b46be03feca15ae725")
CHAPTERS_SHA = ("fdc5868b24cc81a700c2509b283116c006b"
                "4193bb9a7e8c33436fd4d5623ccd5")
MANIFEST_SHA = ("e998128ef1afba2533024417acd11b56d9d"
                "5ba207fd4014bf9a4a35b579e4d3f")
LEDGER_JSON_SHA = ("a620c742ff4eaef17b5cfe4e816a1e67c"
                   "16452b740341812af158c45bbe71e5d")
LEDGER_CSV_SHA = ("b426e1020d4cac8733d27666e721218800"
                  "251a79d4c696bf8bf9e1dc39ec03d6")
PNG_SHA = ("c64e4eb0490601508d20a88ac617b3ada9e0a7"
           "aa43671a03ce2453e33a1db552")


def stages():
    rows = [
        ("script", "script stage", "script", 1, 20),
        ("character", "character stage",
         "character", 2, 40),
        ("scene", "scene stage", "scene", 3, 30),
        ("frame", "frame stage", "frame", 4, 60),
        ("clip", "clip stage", "clip", 5, 120),
        ("export", "export stage", "export", 6, 10)]
    return [{"id": sid, "label": label, "kind": kind,
             "order": order, "cap": cap}
            for sid, label, kind, order, cap in rows]


def steps():
    rows = [
        ("s1", "write script", "script", "script",
         1, 5),
        ("c1", "cast ana", "character", "ana", 2, 8),
        ("c2", "cast omar", "character", "omar",
         1, 8),
        ("sc1", "build home", "scene", "home", 1, 10),
        ("f1", "frame one", "frame", "shot1", 3, 4),
        ("f2", "frame two", "frame", "shot2", 2, 4),
        ("v1", "clip one", "clip", "clip1", 2, 25),
        ("v2", "clip two", "clip", "clip2", 1, 25),
        ("e1", "export draft", "export", "draft",
         1, 2)]
    return [{"id": sid, "label": label,
             "stage": stage, "asset": asset,
             "attempts": attempts, "unit_cost": unit,
             "status": "completed"}
            for sid, label, stage, asset, attempts,
            unit in rows]


def tracks():
    return [
        {"id": "t-video", "label": "video track",
         "kind": "video", "editable": True,
         "steps": ["v1", "v2"]},
        {"id": "t-audio", "label": "audio track",
         "kind": "audio", "editable": True,
         "steps": ["e1"]},
        {"id": "t-caption", "label": "caption track",
         "kind": "caption", "editable": True,
         "steps": ["f1", "f2"]}]


def captions():
    return [{"start_s": 0, "end_s": 6,
             "text": "every step shows its bill"},
            {"start_s": 6, "end_s": 12,
             "text": "draft stays editable after "
                     "export"}]


def bundle(**over):
    data = {"ledger": {"name": "stepbill-demo"},
            "licence": "contract-only",
            "title": "stepbill-demo",
            "stages": stages(), "steps": steps(),
            "tracks": tracks(),
            "duration_s": 12.0, "budget": 200,
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = stepbill.stepbill_compile(
            data["title"], data["stages"],
            data["steps"], data["tracks"],
            data["duration_s"],
            captions=data["captions"],
            budget=data["budget"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    return (("stepbill-demo", stages(), steps(),
             tracks(), 12.0),
            {"captions": captions(), "budget": 200})


def report_of(data):
    return stepbill.stepbill_report(
        stepbill.stepbill_plan(data))


def codes_of(data):
    return {f["code"] for f in
            stepbill.stepbill_check(
                stepbill.stepbill_plan(data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class StepbillCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = stepbill.stepbill_compile(*args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["stages"], 6)
        self.assertEqual(st["steps"], 9)
        self.assertEqual(st["tracks"], 3)
        self.assertEqual(st["attempts"], 14)
        self.assertEqual(st["total_cost"], 136.0)
        self.assertEqual(st["retry_cost"], 45.0)
        self.assertEqual(st["budget_remaining"], 64.0)
        self.assertEqual(st["budget_use"], 0.68)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertFalse(st["over_budget"])

    def test_stage_and_track_mixes(self):
        args, kwargs = args_kwargs()
        out = stepbill.stepbill_compile(*args, **kwargs)
        st = out["stats"]
        self.assertEqual(
            st["kind_mix"],
            {"character": 1, "clip": 1, "export": 1,
             "frame": 1, "scene": 1, "script": 1})
        self.assertEqual(st["status_mix"],
                         {"completed": 9})
        self.assertEqual(
            st["track_mix"],
            {"audio": 1, "caption": 1, "video": 1})
        clip = out["stages"][4]
        self.assertEqual(clip["cost"], 75.0)
        self.assertEqual(clip["cap_use"], 0.625)
        self.assertEqual(out["tracks"][0]["cost"],
                         75.0)

    def test_retries_never_free(self):
        args, kwargs = args_kwargs()
        out = stepbill.stepbill_compile(*args, **kwargs)
        v1 = [r for r in out["steps"]
              if r["id"] == "v1"][0]
        self.assertEqual(v1["cost"], 50.0)
        self.assertEqual(v1["retry_cost"], 25.0)
        self.assertEqual(out["stats"]["retry_share"],
                         0.330882)

    def test_at_lookup_and_ledger(self):
        args, kwargs = args_kwargs()
        row = stepbill.stepbill_at(*args, "clip",
                                   **kwargs)
        self.assertEqual(report_sha(row), AT_SHA)
        self.assertEqual(row["stage"]["cost"], 75.0)
        self.assertEqual(len(row["steps"]), 2)
        led = stepbill.stepbill_at(*args, "ledger",
                                   **kwargs)
        self.assertEqual(report_sha(led), LEDGER_SHA)

    def test_at_unknown(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            stepbill.stepbill_at(*args, "z9", **kwargs)

    def test_structural_refusals(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            stepbill.stepbill_compile(
                "", *args[1:], **kwargs)
        with self.assertRaises(ValueError):
            stepbill.stepbill_compile(
                "x", stages(), steps(), tracks(), 0)
        with self.assertRaises(ValueError):
            stepbill.stepbill_compile(
                "x", "nope", steps(), tracks(), 12.0)
        with self.assertRaises(ValueError):
            stepbill.stepbill_compile(
                "x", [42], steps(), tracks(), 12.0)
        with self.assertRaises(ValueError):
            stepbill.stepbill_compile(
                "x", stages(), steps(), tracks(), True)
        with self.assertRaises(ValueError):
            stepbill.stepbill_compile(
                *args, captions=[{"start_s": 5,
                                  "end_s": 5,
                                  "text": "bad"}])

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            stepbill.stepbill_svg_text(*args, **kwargs)),
            SVG_SHA)
        self.assertEqual(text_sha(
            stepbill.stepbill_chapters_text(
                *args, **kwargs)),
            CHAPTERS_SHA)
        self.assertEqual(text_sha(
            stepbill.stepbill_manifest_text(
                *args, **kwargs)),
            MANIFEST_SHA)

    def test_ledger_sheet_contents(self):
        args, kwargs = args_kwargs()
        text = stepbill.stepbill_ledger_json_text(
            *args, **kwargs)
        self.assertEqual(text_sha(text),
                         LEDGER_JSON_SHA)
        payload = json.loads(text)
        self.assertEqual(payload["total_cost"], 136.0)
        csv_text = stepbill.stepbill_ledger_csv_text(
            *args, **kwargs)
        self.assertEqual(text_sha(csv_text),
                         LEDGER_CSV_SHA)
        self.assertIn("v1", csv_text)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = stepbill.stepbill_png_bytes(*args,
                                          **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class StepbillGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report_sha(report), GOOD_SHA)

    def test_bad_report(self):
        report = report_of(bundle(licence="MIT",
                                  captions=[]))
        self.assertFalse(report["ok"])
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            set(report["by_code"]),
            {"stepbill-licence",
             "stepbill-caption-coverage"})
        self.assertEqual(report_sha(report), BAD_SHA)

    def test_warn_report(self):
        rows = stages()
        for row in rows:
            row["label"] = ""
        report = report_of(bundle(stages=rows))
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report_sha(report), WARN_SHA)

    def test_over_budget_blocks(self):
        self.assertIn("stepbill-over-budget",
                      codes_of(bundle(budget=100)))
        self.assertFalse(report_of(
            bundle(budget=100))["ok"])

    def test_no_budget_blocks(self):
        data = bundle()
        data["budget"] = None
        data["rendered"] = stepbill.stepbill_compile(
            data["title"], data["stages"],
            data["steps"], data["tracks"],
            data["duration_s"],
            captions=data["captions"])
        self.assertIn("stepbill-over-budget",
                      codes_of(data))

    def test_stage_over_cap_blocks(self):
        rows = stages()
        rows[4]["cap"] = 50
        self.assertIn("stepbill-stage-over-cap",
                      codes_of(bundle(stages=rows)))

    def test_failed_in_draft_blocks(self):
        rows = steps()
        rows[6]["status"] = "failed"
        codes = codes_of(bundle(steps=rows))
        self.assertIn("stepbill-draft-blocked", codes)
        self.assertIn("stepbill-failed-charged",
                      codes)

    def test_non_editable_track_blocks(self):
        rows = tracks()
        rows[0]["editable"] = False
        self.assertIn("stepbill-draft-blocked",
                      codes_of(bundle(tracks=rows)))

    def test_unknown_refs_block(self):
        srows, trows = steps(), tracks()
        srows[0]["stage"] = "nowhere"
        trows[0]["steps"] = ["v1", "v99"]
        codes = codes_of(bundle(steps=srows,
                                tracks=trows))
        self.assertIn("stepbill-unknown-stage", codes)
        self.assertIn("stepbill-unknown-step", codes)

    def test_duplicate_and_empty_block(self):
        rows = stages()
        rows.append(dict(rows[0]))
        self.assertIn("stepbill-duplicate-id",
                      codes_of(bundle(stages=rows)))
        self.assertIn("stepbill-empty",
                      codes_of(bundle(stages=[])))
        srows = stages()
        srows[1]["order"] = 1
        self.assertIn("stepbill-duplicate-order",
                      codes_of(bundle(stages=srows)))

    def test_bad_input_blocks(self):
        srows, prows = stages(), steps()
        srows[0]["kind"] = "guess"
        prows[0]["attempts"] = 0
        self.assertIn(
            "stepbill-bad-input",
            codes_of(bundle(stages=srows, steps=prows)))

    def test_timeline_outside_blocks(self):
        caps = captions() + [{
            "start_s": 11, "end_s": 13,
            "text": "outside the piece"}]
        self.assertIn("stepbill-timeline-outside",
                      codes_of(bundle(captions=caps)))

    def test_ledger_warnings(self):
        rows = stages() + [{
            "id": "edit", "label": "edit stage",
            "kind": "edit", "order": 7, "cap": 10}]
        codes = codes_of(bundle(stages=rows))
        self.assertIn("stepbill-empty-stage", codes)
        self.assertTrue(report_of(
            bundle(stages=rows))["ok"])

    def test_budget_tight_warns(self):
        codes = codes_of(bundle(budget=140))
        self.assertIn("stepbill-budget-tight", codes)
        self.assertTrue(report_of(
            bundle(budget=140))["ok"])

    def test_duplicate_label_fast_caption_warn(self):
        rows = stages()
        rows[1]["label"] = rows[0]["label"]
        caps = [{"start_s": 0, "end_s": 1,
                 "text": "one two three four five six"},
                {"start_s": 1, "end_s": 12,
                 "text": "slow enough caption here"}]
        codes = codes_of(bundle(stages=rows,
                                captions=caps))
        self.assertIn("stepbill-duplicate-label",
                      codes)
        self.assertIn("stepbill-fast-caption", codes)

    def test_ledger_and_status_block(self):
        self.assertIn("stepbill-ledger-undeclared",
                      codes_of(bundle(ledger={})))
        self.assertIn(
            "stepbill-output-failed",
            codes_of(bundle(status="failed")))
        self.assertIn(
            "stepbill-status-unknown",
            codes_of(bundle(status="shipped")))

    def test_invalid_input_blocks(self):
        self.assertIn(
            "stepbill-invalid-input",
            codes_of(bundle(duration_s=-1)))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn("stepbill-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        data = bundle(licence="MIT", accepted=[{
            "code": "stepbill-licence",
            "reason": "owner accepted contract lead"}])
        report = report_of(data)
        self.assertTrue(report["ok"])
        self.assertEqual(report["waived"],
                         ["stepbill-licence"])

    def test_coverage_seven(self):
        cov = stepbill.stepbill_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(
            cov["guarantees"],
            ["declared", "stages", "steps", "budget",
             "retries", "draft", "captioned"])

    def test_text_and_check(self):
        plan = stepbill.stepbill_plan(bundle())
        checked = stepbill.stepbill_check(plan)
        self.assertTrue(checked["ok"])
        text = stepbill.stepbill_text(plan)
        self.assertIn("stepbill", text)
        self.assertIn("SHIPS", text)

    def test_handler_measure_and_declared(self):
        handler = stepbill.HANDLERS["film.stepbill"]
        measured = handler({
            "ledger": {"name": "stepbill-demo"},
            "licence": "contract-only",
            "title": "stepbill-demo",
            "stages": stages(), "steps": steps(),
            "tracks": tracks(),
            "duration_s": 12.0, "budget": 200,
            "captions": captions()})
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["ok"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        self.assertTrue(declared["ok"])

    def test_handler_rejects(self):
        handler = stepbill.HANDLERS["film.stepbill"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "only"})

    def test_demo_file_hash(self):
        with open("examples/stepbill_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 276)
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
            report_sha(demo["stepbill_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["stepbill_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["stepbill_failure"]),
            BAD_SHA)


class StepbillRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.stepbill",
                      stepbill.HANDLERS)
        self.assertIn("film.stepbill", stepbill.INFO)
        if "film.stepbill" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 301)
            plan = core.plan(
                "فاتورة خطوات إنتاج دفتر مراحل سقوف "
                "محاولات تكلفة وحدة هدر إعادات "
                "ميزانية باقي مسودة قابلة تحرير "
                "مسارات stepbill production ledger "
                "stage cap step attempts unit cost "
                "retry waste budget remainder "
                "editable draft track")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.stepbill", ids)


class StepbillExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, _ = args_kwargs()
        out = stepbill.stepbill_compile(
            *args, captions=captions()[:1], budget=200)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_stage_id_and_clips_aliases(self):
        prows, trows = steps(), tracks()
        for row in prows:
            row["stage_id"] = row.pop("stage")
        for row in trows:
            row["clips"] = row.pop("steps")
        out = stepbill.stepbill_compile(
            "stepbill-demo", stages(), prows, trows,
            12.0, captions=captions(), budget=200)
        self.assertEqual(out["sha256"], COMPILE_SHA)

    def test_track_steps_string_form(self):
        trows = tracks()
        trows[1]["steps"] = "e1"
        out = stepbill.stepbill_compile(
            "stepbill-demo", stages(), steps(), trows,
            12.0, captions=captions(), budget=200)
        self.assertEqual(out["sha256"], COMPILE_SHA)

    def test_high_retries_warn(self):
        prows = steps()
        prows[6]["attempts"] = 9
        codes = codes_of(bundle(steps=prows,
                                budget=1000))
        self.assertIn("stepbill-high-retries", codes)

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data)
        report_of(data)
        self.assertEqual(data, snapshot)

    def test_zero_cost_and_no_export_warn(self):
        prows = steps()
        prows[8]["unit_cost"] = 0
        codes = codes_of(bundle(steps=prows))
        self.assertIn("stepbill-ledger-gap", codes)

    def test_skipped_step_not_billed_as_failed(self):
        prows = steps()
        prows[8]["status"] = "skipped"
        prows[8]["attempts"] = 0
        out = stepbill.stepbill_compile(
            "stepbill-demo", stages(), prows, tracks(),
            12.0, captions=captions(), budget=200)
        self.assertEqual(out["stats"]["failed_steps"],
                         [])


if __name__ == "__main__":
    unittest.main()
