"""اختبارات بوابة film.contmem (ذاكرة استمرارية، run153).

مراجع وقواعد ولقطات وتصحيحات وتعليقات إثبات القلم
الحي نفسها (contmem-demo: مرجعان، 5 قواعد، 6 لقطات،
تصحيح واحد، 12 ثانية)؛ حقائق الإثبات معاد إنتاجها:
فحوص 27/27، مطابقة 1.0، تعليقات 100%. التجميع
ce266bac… والجيدة eecd7b71… والسيئة a82f5d6b…
(رخصة MIT وتعليقات فارغة، خطآن) والتحذيرية
5d5ee02f… (مراجع بلا عناوين) وat(sh4) ‏d506fac8…
وSVG ‏92ae6f68… والفصول acefdf93… والبيان
4ffe6568… وقواعد JSON ‏f08c3f74… وCSV ‏1ec1cd8f…
وتقرير القلم cc222d4c… وdemo القلم b8baf8ac… كلها
مطابقة للقلم. PNG الخام 275a21f3… وورقة القلم
المنشورة مركّبة fab1e2fc….
"""
import copy
import hashlib
import json
import unittest

from white_rose import contmem, core

GOOD_SHA = ("eecd7b71fea536c095199af066b37e653f1472"
            "59837864f84f959349c8580c7b")
BAD_SHA = ("a82f5d6befbdda6b7d2ffe15d7bd1db4b0c5435"
           "4a4d88f0346ad4fd9bbb5a10d")
WARN_SHA = ("5d5ee02f295856d5d7e990c1a7359dc377e736"
            "e63a3d7ae8183473902f31c83f")
COMPILE_SHA = ("ce266bace7eb952e68301cbe91456b9d8af0"
               "cd76e1efd21ee27e0d4a671e5efc")
AT_SHA = ("d506fac8f7bf181841193d1e8d80ec0ac61b374c"
          "047d0b9fef072b232b91b1fd")
MEMORY_SHA = ("28261bdc39d024553401633c5f302318d9969"
              "f61071038801ed411f2b5fbf292")
SVG_SHA = ("92ae6f689fc898185062da6e81f8ea72a4452550"
           "72403315bd011166af45e943")
CHAPTERS_SHA = ("acefdf9346e7d71bd5c7d54603a9eaeb2c14"
                "dec9c6214e8f404279ac00e2eb62")
MANIFEST_SHA = ("4ffe6568853627e395d9bf4c82345692f9b4"
                "e6082e0015c7e188243e5edd5603")
RULES_JSON_SHA = ("f08c3f7459abc749bc8a1b550f500d065a"
                  "3697d7572f7057cf274e82d21d7af3")
RULES_CSV_SHA = ("1ec1cd8f10c158215ef599c265f5866c5d6"
                 "7d5da1c7cb43d391164a53f09d5d9")
PNG_SHA = ("275a21f3981440878fd521c958671e4db5fd5c53"
           "c4f5c8a790f23a422587af7f")


def references():
    return [
        {"id": "ref-ana", "label": "ana reference",
         "subject": "ana",
         "attributes": {"ring_hand": "right",
                        "coat": "burgundy",
                        "braid": "left-shoulder"}},
        {"id": "ref-omar", "label": "omar reference",
         "subject": "omar",
         "attributes": {"scarf": "maroon",
                        "glasses": "black"}}]


def rules():
    rows = [
        ("r1", "ring stays right", "ana", "ring_hand",
         "right", "reference", 1),
        ("r2", "burgundy coat", "ana", "coat",
         "burgundy", "reference", 1),
        ("r3", "maroon scarf", "omar", "scarf",
         "maroon", "reference", 1),
        ("r4", "black glasses", "omar", "glasses",
         "black", "reference", 1),
        ("r5", "braid left shoulder", "ana", "braid",
         "left-shoulder", "correction", 4)]
    return [{"id": rid, "label": label,
             "subject": subject, "attribute": attribute,
             "expected": expected, "source": source,
             "from_order": from_order}
            for rid, label, subject, attribute,
            expected, source, from_order in rows]


def shots():
    rows = []
    scenes = ["s1", "s1", "s1", "s2", "s2", "s2"]
    for order in range(1, 7):
        braid = ("right-shoulder" if order == 3
                 else "left-shoulder")
        prompt = ["r1", "r2", "r3", "r4"]
        if order >= 4:
            prompt = prompt + ["r5"]
        rows.append({
            "id": "sh%d" % order,
            "label": "shot %d" % order,
            "order": order,
            "scene": scenes[order - 1],
            "observations": {
                "ana": {"ring_hand": "right",
                        "coat": "burgundy",
                        "braid": braid},
                "omar": {"scarf": "maroon",
                         "glasses": "black"}},
            "prompt_rules": prompt})
    return rows


def corrections():
    return [{"id": "c1", "label": "braid side fix",
             "shot": "sh3", "subject": "ana",
             "attribute": "braid",
             "observed": "right-shoulder",
             "expected": "left-shoulder",
             "rule_id": "r5"}]


def captions():
    return [{"start_s": 0, "end_s": 6,
             "text": "confirmed details stay consistent"},
            {"start_s": 6, "end_s": 12,
             "text": "correction saved for next shots"}]


def bundle(**over):
    data = {"memory": {"name": "contmem-demo"},
            "licence": "contract-only",
            "title": "contmem-demo",
            "references": references(), "rules": rules(),
            "shots": shots(),
            "corrections": corrections(),
            "duration_s": 12.0,
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = contmem.contmem_compile(
            data["title"], data["references"],
            data["rules"], data["shots"],
            data["corrections"], data["duration_s"],
            captions=data["captions"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    return (("contmem-demo", references(), rules(),
             shots(), corrections(), 12.0),
            {"captions": captions()})


def report_of(data):
    return contmem.contmem_report(
        contmem.contmem_plan(data))


def codes_of(data):
    return {f["code"] for f in
            contmem.contmem_check(
                contmem.contmem_plan(data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class ContmemCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = contmem.contmem_compile(*args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["references"], 2)
        self.assertEqual(st["rules"], 5)
        self.assertEqual(st["shots"], 6)
        self.assertEqual(st["corrections"], 1)
        self.assertEqual(st["subjects"], 2)
        self.assertEqual(st["checks"], 27)
        self.assertEqual(st["passed"], 27)
        self.assertEqual(st["match_score"], 1.0)
        self.assertEqual(st["closed_corrections"], 1)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(st["violations"], [])

    def test_lanes_and_mixes(self):
        args, kwargs = args_kwargs()
        out = contmem.contmem_compile(*args, **kwargs)
        st = out["stats"]
        self.assertEqual(st["source_mix"],
                         {"correction": 1,
                          "reference": 4})
        self.assertEqual(st["scene_mix"],
                         {"s1": 3, "s2": 3})
        self.assertEqual(out["references"][0]["rule_ids"],
                         ["r1", "r2", "r5"])
        self.assertEqual(
            out["references"][0]["observed_in"],
            ["sh1", "sh2", "sh3", "sh4", "sh5", "sh6"])
        self.assertEqual(out["rules"][4]["checked"], 3)
        self.assertEqual(out["rules"][4]["applied_in"],
                         ["sh4", "sh5", "sh6"])
        self.assertEqual(out["shots"][2]["checked"], 4)
        self.assertEqual(out["shots"][3]["checked"], 5)
        self.assertEqual(out["subjects"][0]["checked"],
                         15)
        self.assertTrue(out["corrections"][0]["closed"])

    def test_pre_activation_drift_not_violation(self):
        # sh3 braid is right-shoulder but r5 activates
        # from order 4: measured, not a violation.
        args, kwargs = args_kwargs()
        out = contmem.contmem_compile(*args, **kwargs)
        self.assertEqual(out["shots"][2]["violations"],
                         [])
        self.assertEqual(out["stats"]["violation_count"],
                         0)

    def test_at_lookup_and_memory(self):
        args, kwargs = args_kwargs()
        row = contmem.contmem_at(*args, "sh4", **kwargs)
        self.assertEqual(report_sha(row), AT_SHA)
        self.assertEqual(row["shot"]["label"], "shot 4")
        self.assertEqual(row["corrections"], [])
        mem = contmem.contmem_at(*args, "memory",
                                 **kwargs)
        self.assertEqual(report_sha(mem), MEMORY_SHA)
        self.assertEqual(mem["shot_count"], 6)
        self.assertEqual(mem["rule_count"], 5)

    def test_at_unknown(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            contmem.contmem_at(*args, "z9", **kwargs)

    def test_structural_refusals(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            contmem.contmem_compile(
                "", *args[1:], **kwargs)
        with self.assertRaises(ValueError):
            contmem.contmem_compile(
                "x", references(), rules(), shots(),
                corrections(), 0)
        with self.assertRaises(ValueError):
            contmem.contmem_compile(
                "x", "nope", rules(), shots(),
                corrections(), 12.0)
        with self.assertRaises(ValueError):
            contmem.contmem_compile(
                "x", [42], rules(), shots(),
                corrections(), 12.0)
        with self.assertRaises(ValueError):
            contmem.contmem_compile(
                "x", references(), rules(), shots(),
                corrections(), True)
        with self.assertRaises(ValueError):
            contmem.contmem_compile(
                *args, captions=[{"start_s": 5,
                                  "end_s": 5,
                                  "text": "bad"}])

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            contmem.contmem_svg_text(*args, **kwargs)),
            SVG_SHA)
        self.assertEqual(text_sha(
            contmem.contmem_chapters_text(*args,
                                          **kwargs)),
            CHAPTERS_SHA)
        self.assertEqual(text_sha(
            contmem.contmem_manifest_text(*args,
                                          **kwargs)),
            MANIFEST_SHA)

    def test_rules_sheet_contents(self):
        args, kwargs = args_kwargs()
        text = contmem.contmem_rules_json_text(
            *args, **kwargs)
        self.assertEqual(text_sha(text), RULES_JSON_SHA)
        payload = json.loads(text)
        self.assertEqual(payload["checks"], 27)
        self.assertEqual(payload["match_score"], 1.0)
        self.assertEqual(len(payload["rule_rows"]), 5)
        csv_text = contmem.contmem_rules_csv_text(
            *args, **kwargs)
        self.assertEqual(text_sha(csv_text),
                         RULES_CSV_SHA)
        self.assertIn("r5,ana,braid,left-shoulder,"
                      "correction,4,3,3,0",
                      csv_text)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = contmem.contmem_png_bytes(*args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class ContmemGateTests(unittest.TestCase):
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
            {"contmem-licence",
             "contmem-caption-coverage"})
        self.assertEqual(report_sha(report), BAD_SHA)

    def test_warn_report(self):
        refs = references()
        for row in refs:
            row["label"] = ""
        report = report_of(bundle(references=refs))
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report_sha(report), WARN_SHA)

    def test_violation_blocks(self):
        rows = shots()
        rows[4]["observations"]["ana"]["coat"] = "black"
        codes = codes_of(bundle(shots=rows))
        self.assertIn("contmem-violation", codes)
        self.assertFalse(report_of(
            bundle(shots=rows))["ok"])

    def test_unclosed_correction_blocks(self):
        rows = corrections()
        rows[0]["rule_id"] = ""
        self.assertIn("contmem-unclosed-correction",
                      codes_of(bundle(
                          corrections=rows)))
        rows = corrections()
        rows[0]["expected"] = "right-shoulder"
        self.assertIn("contmem-unclosed-correction",
                      codes_of(bundle(
                          corrections=rows)))

    def test_rule_not_applied_blocks(self):
        rows = shots()
        for row in rows:
            row["prompt_rules"] = [
                r for r in row["prompt_rules"]
                if r != "r5"]
        self.assertIn("contmem-rule-not-applied",
                      codes_of(bundle(shots=rows)))
        rows = shots()
        rows[0]["prompt_rules"] = ["r2", "r3", "r4"]
        self.assertIn("contmem-rule-not-applied",
                      codes_of(bundle(shots=rows)))

    def test_unknown_refs_block(self):
        srows, crows = shots(), corrections()
        srows[0]["prompt_rules"] = srows[0][
            "prompt_rules"] + ["r99"]
        srows[1]["observations"]["layla"] = {
            "coat": "red"}
        crows[0]["shot"] = "sh99"
        codes = codes_of(bundle(shots=srows,
                                corrections=crows))
        self.assertIn("contmem-unknown-rule", codes)
        self.assertIn("contmem-unknown-subject", codes)
        self.assertIn("contmem-unknown-shot", codes)

    def test_duplicate_and_empty_block(self):
        rows = rules()
        rows.append(dict(rows[0]))
        self.assertIn("contmem-duplicate-id",
                      codes_of(bundle(rules=rows)))
        self.assertIn("contmem-empty",
                      codes_of(bundle(references=[])))
        srows = shots()
        srows[1]["order"] = 1
        self.assertIn("contmem-duplicate-order",
                      codes_of(bundle(shots=srows)))

    def test_bad_input_blocks(self):
        rrows, srows = rules(), shots()
        rrows[0]["source"] = "guess"
        rrows[1]["from_order"] = 0
        srows[0]["scene"] = ""
        self.assertIn(
            "contmem-bad-input",
            codes_of(bundle(rules=rrows, shots=srows)))

    def test_timeline_outside_blocks(self):
        caps = captions() + [{
            "start_s": 11, "end_s": 13,
            "text": "outside the piece"}]
        self.assertIn("contmem-timeline-outside",
                      codes_of(bundle(captions=caps)))

    def test_memory_warnings(self):
        refs = references() + [{
            "id": "ref-extra", "label": "extra ref",
            "subject": "extra",
            "attributes": {"hat": "blue"}}]
        rrows = rules() + [{
            "id": "r9", "label": "hat rule",
            "subject": "extra", "attribute": "hat",
            "expected": "blue", "source": "reference",
            "from_order": 1}]
        # extra is ruled but never observed: rule never
        # checked; drop the rule and it is unused + no
        # rule for its attribute instead.
        codes = codes_of(bundle(references=refs,
                                rules=rrows))
        self.assertIn("contmem-rule-never-checked",
                      codes)
        codes = codes_of(bundle(references=refs))
        self.assertIn("contmem-unused-reference", codes)
        self.assertIn("contmem-no-rule-for-reference",
                      codes)
        self.assertTrue(report_of(
            bundle(references=refs))["ok"])

    def test_duplicate_label_fast_caption_warn(self):
        rrows = rules()
        rrows[1]["label"] = rrows[0]["label"]
        caps = [{"start_s": 0, "end_s": 1,
                 "text": "one two three four five six"},
                {"start_s": 1, "end_s": 12,
                 "text": "slow enough caption here"}]
        codes = codes_of(bundle(rules=rrows,
                                captions=caps))
        self.assertIn("contmem-duplicate-label", codes)
        self.assertIn("contmem-fast-caption", codes)

    def test_memory_and_status_block(self):
        self.assertIn("contmem-memory-undeclared",
                      codes_of(bundle(memory={})))
        self.assertIn(
            "contmem-output-failed",
            codes_of(bundle(status="failed")))
        self.assertIn(
            "contmem-status-unknown",
            codes_of(bundle(status="shipped")))

    def test_invalid_input_blocks(self):
        self.assertIn(
            "contmem-invalid-input",
            codes_of(bundle(duration_s=-1)))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn("contmem-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        data = bundle(licence="MIT", accepted=[{
            "code": "contmem-licence",
            "reason": "owner accepted contract lead"}])
        report = report_of(data)
        self.assertTrue(report["ok"])
        self.assertEqual(report["waived"],
                         ["contmem-licence"])

    def test_coverage_seven(self):
        cov = contmem.contmem_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(
            cov["guarantees"],
            ["declared", "references", "rules",
             "monitor", "corrections", "memory",
             "captioned"])

    def test_text_and_check(self):
        plan = contmem.contmem_plan(bundle())
        checked = contmem.contmem_check(plan)
        self.assertTrue(checked["ok"])
        text = contmem.contmem_text(plan)
        self.assertIn("contmem", text)
        self.assertIn("SHIPS", text)

    def test_handler_measure_and_declared(self):
        handler = contmem.HANDLERS["film.contmem"]
        measured = handler({
            "memory": {"name": "contmem-demo"},
            "licence": "contract-only",
            "title": "contmem-demo",
            "references": references(),
            "rules": rules(), "shots": shots(),
            "corrections": corrections(),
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
        handler = contmem.HANDLERS["film.contmem"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "only"})

    def test_demo_file_hash(self):
        with open("examples/contmem_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 275)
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
            report_sha(demo["contmem_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["contmem_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["contmem_failure"]),
            BAD_SHA)


class ContmemRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.contmem", contmem.HANDLERS)
        self.assertIn("film.contmem", contmem.INFO)
        if "film.contmem" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 279)
            plan = core.plan(
                "ذاكرة استمرارية إنتاج مراجع خصائص "
                "مؤكدة قواعد تصحيح مراقب مطابقة مطالبة "
                "contmem continuity memory production "
                "reference confirmed attributes rule "
                "prompt monitor match correction "
                "reusable")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.contmem", ids)


class ContmemExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, _ = args_kwargs()
        out = contmem.contmem_compile(
            *args, captions=captions()[:1])
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_scene_and_shot_aliases(self):
        srows, crows = shots(), corrections()
        for row in srows:
            row["scene_id"] = row.pop("scene")
        crows[0]["shot_id"] = crows[0].pop("shot")
        out = contmem.contmem_compile(
            "contmem-demo", references(), rules(),
            srows, crows, 12.0, captions=captions())
        self.assertEqual(out["sha256"], COMPILE_SHA)

    def test_prompt_rules_string_form(self):
        srows = shots()
        srows[0]["prompt_rules"] = "r1"
        out = contmem.contmem_compile(
            "contmem-demo", references(), rules(),
            srows, corrections(), 12.0,
            captions=captions())
        self.assertEqual(out["shots"][0]["prompt_rules"],
                         ["r1"])
        self.assertIn("sh1:r2",
                      out["stats"]
                      ["missing_prompt_rules"])

    def test_match_score_partial(self):
        srows = shots()
        srows[5]["observations"]["omar"]["scarf"] = \
            "blue"
        out = contmem.contmem_compile(
            "contmem-demo", references(), rules(),
            srows, corrections(), 12.0,
            captions=captions())
        self.assertEqual(out["shots"][5]["match_score"],
                         0.8)
        self.assertEqual(out["stats"]["violations"],
                         ["sh6:r3:scarf=blue!=maroon"])

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data)
        report_of(data)
        self.assertEqual(data, snapshot)

    def test_unobserved_attribute_not_checked(self):
        srows = shots()
        del srows[0]["observations"]["ana"]["coat"]
        out = contmem.contmem_compile(
            "contmem-demo", references(), rules(),
            srows, corrections(), 12.0,
            captions=captions())
        self.assertEqual(out["shots"][0]["checked"], 3)
        self.assertEqual(out["stats"]["checks"], 26)
        self.assertEqual(out["stats"]["match_score"],
                         1.0)

    def test_correction_rule_source_mismatch(self):
        rrows = rules()
        rrows[4]["source"] = "reference"
        codes = codes_of(bundle(rules=rrows))
        self.assertIn("contmem-unclosed-correction",
                      codes)


if __name__ == "__main__":
    unittest.main()
