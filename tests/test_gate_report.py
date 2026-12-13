"""اختبارات جسم تقرير البوابة المشترك (تدقيق
2026-12-10 مقابل شريحة القلم gate-report audit
collapse 79 reports into _gate_report حتى
57d5f77): 51 جسم ``*_report`` مطابقًا عبر وحدات
البوابات طُوي في ``gate_report`` المشترك،
والتقارير ذات الحقول الخاصة بقيت منفصلة."""
import pathlib
import unittest

from white_rose import feedback, film_qa, gate_report, openscreen, scatter, vad_gate


class GateReportTests(unittest.TestCase):
    def test_counts_and_text_synthetic(self):
        def check(plan):
            return {"ok": False, "errors": 2, "warnings": 1,
                    "findings": [{"code": "a"}, {"code": "a"},
                                 {"code": "b"}]}
        out = gate_report.gate_report(
            check, lambda plan: "txt:" + plan, "dawn")
        self.assertEqual(out["by_code"], {"a": 2, "b": 1})
        self.assertEqual(out["text"], "txt:dawn")
        self.assertEqual(out["errors"], 2)

    def test_feedback_delegate_exact(self):
        bundle = {"film": {"name": "dawn-feedback"},
                  "licence": "GPL-3.0",
                  "canvas": {"width": 720, "height": 1280},
                  "items": [], "resolutions": [],
                  "status": "completed", "accepted": []}
        bundle["rendered"] = feedback.feedback_compile(
            bundle["canvas"], [], [])
        report = feedback.feedback_report(
            feedback.feedback_plan(bundle))
        self.assertEqual(report["by_code"],
                         {"feedback-licence": 1,
                          "feedback-none": 1})
        self.assertIn("BLOCKED", report["text"])

    def test_scatter_delegate_exact(self):
        bundle = {"film": {"name": "dawn-scatter"},
                  "licence": "MIT",
                  "canvas": {"width": 720, "height": 1280},
                  "count": 10, "seed": 7,
                  "status": "completed", "accepted": []}
        bundle["rendered"] = scatter.scatter_compile(
            bundle["canvas"], count=10, seed=7)
        report = scatter.scatter_report(
            scatter.scatter_plan(bundle))
        self.assertEqual(report["by_code"],
                         {"scatter-no-exclusions": 1})
        self.assertIn("SHIPS", report["text"])

    def test_single_implementation(self):
        # Audit run 192 fold: the 167 delegating
        # *_report bodies are factory bindings now.
        root = pathlib.Path("white_rose")
        delegates = 0
        bindings = 0
        for path in root.glob("*.py"):
            src = path.read_text(encoding="utf-8")
            delegates += src.count("return _gate_report(")
            bindings += src.count("_report = _gate_report_fn(")
        self.assertEqual(delegates, 0)
        self.assertEqual(bindings, 231)
        shared = (root / "gate_report.py").read_text(
            encoding="utf-8")
        self.assertEqual(
            shared.count("def gate_report_fn("), 1)
        self.assertEqual(
            shared.count('by_code[finding["code"]]'), 1)

    def test_gate_report_fn_factory_exact(self):
        # Check/text resolve by name at call time in
        # the gate module (text defined after report).
        import sys
        import types
        module = types.ModuleType("demo_gate_mod")
        sys.modules["demo_gate_mod"] = module
        try:
            def demo_check(plan):
                return {"ok": True, "errors": 0,
                        "warnings": 0, "demo_ready": True,
                        "findings": [{"code": "a"}]}
            demo_check.__module__ = "demo_gate_mod"
            module.demo_check = demo_check
            fn = gate_report.gate_report_fn(
                "demo", demo_check)
            self.assertEqual(fn.__name__, "demo_report")
            self.assertEqual(fn.__qualname__,
                             "demo_report")
            self.assertEqual(
                fn.__doc__,
                "Gate result + per-code counts "
                "for one job.")
            self.assertEqual(fn.__module__,
                             "demo_gate_mod")
            with self.assertRaises(NameError):
                fn({})
            module.demo_text = lambda plan: "demo text"
            out = fn({})
            self.assertEqual(out["by_code"], {"a": 1})
            self.assertEqual(out["text"], "demo text")
            bare = gate_report.gate_report_fn(
                "demo", demo_check, doc=None)
            self.assertIsNone(bare.__doc__)
            arabic = gate_report.gate_report_fn(
                "demo", demo_check,
                doc="نتيجة البوابة + عدّات لكل كود.")
            self.assertEqual(
                arabic.__doc__,
                "نتيجة البوابة + عدّات لكل كود.")
            self.assertEqual(arabic({}), fn({}))
        finally:
            del sys.modules["demo_gate_mod"]

    def test_gate_report_fn_bindings_preserve_identity(self):
        # Bound gates keep name/doc/module exactly as
        # their delegating bodies had them (English,
        # Arabic and no-doc flavours).
        import white_rose.acctree as accttree
        import white_rose.a11ytarget as a11ytarget
        import white_rose.basmastamp as basmastamp
        self.assertEqual(
            a11ytarget.a11ytarget_report.__name__,
            "a11ytarget_report")
        self.assertEqual(
            a11ytarget.a11ytarget_report.__doc__,
            "Gate result + per-code counts "
            "for one job.")
        self.assertEqual(
            a11ytarget.a11ytarget_report.__module__,
            "white_rose.a11ytarget")
        self.assertEqual(
            accttree.accttree_report.__doc__,
            "نتيجة البوابة + عدّات لكل كود.")
        self.assertIsNone(
            basmastamp.basmastamp_report.__doc__)
        with self.assertRaises(ValueError):
            a11ytarget.a11ytarget_report({})

    def test_gate_text_synthetic(self):
        def check(plan):
            return {"ok": False, "errors": 1,
                    "warnings": 1, "demo_ready": False,
                    "findings": [
                        {"code": "a", "message": "m1"},
                        {"code": "b", "message": "m2"}]}
        self.assertEqual(
            gate_report.gate_text("demo", check, {}),
            "demo: 1 error(s), 1 warning(s), "
            "demo_ready=False — BLOCKED\n"
            "[a] m1\n[b] m2")

    def test_gate_text_single_implementation(self):
        # Audit run 186 fold: the 158 delegating
        # *_text bodies are factory bindings now.
        root = pathlib.Path("white_rose")
        delegates = 0
        bindings = 0
        for path in root.glob("*.py"):
            src = path.read_text(encoding="utf-8")
            delegates += src.count("return _gate_text(")
            bindings += src.count('= _gate_text_fn("')
        self.assertEqual(delegates, 0)
        self.assertEqual(bindings, 168)
        shared = (root / "gate_report.py").read_text(
            encoding="utf-8")
        self.assertEqual(
            shared.count("def gate_text_fn("), 1)
        self.assertEqual(
            shared.count('error(s), %d warning(s)'), 1)
        self.assertEqual(
            shared.count('result[kind + "_ready"]'), 1)

    def test_gate_text_fn_factory_exact(self):
        def check(plan):
            return {"ok": True, "errors": 0,
                    "warnings": 0, "demo_ready": True,
                    "findings": []}
        fn = gate_report.gate_text_fn("demo", check)
        self.assertEqual(fn.__name__, "demo_text")
        self.assertEqual(fn.__qualname__, "demo_text")
        self.assertEqual(
            fn.__doc__,
            "One-line summary + one line per finding.")
        self.assertEqual(fn.__module__, check.__module__)
        self.assertEqual(
            fn({}),
            "demo: 0 error(s), 0 warning(s), "
            "demo_ready=True — SHIPS")
        bare = gate_report.gate_text_fn(
            "demo", check, doc=None)
        self.assertIsNone(bare.__doc__)
        arabic = gate_report.gate_text_fn(
            "demo", check,
            doc="سطر ملخص + سطر لكل نتيجة.")
        self.assertEqual(
            arabic.__doc__, "سطر ملخص + سطر لكل نتيجة.")
        self.assertEqual(arabic({}), fn({}))

    def test_gate_text_fn_bindings_preserve_identity(self):
        # Bound gates keep name/doc/module exactly as
        # their delegating bodies had them (English,
        # Arabic and no-doc flavours).
        from white_rose import audiofeat, font_qa, htmltl
        self.assertEqual(htmltl.htmltl_text.__name__,
                         "htmltl_text")
        self.assertEqual(
            htmltl.htmltl_text.__doc__,
            "ملخص سطر واحد + سطر لكل نتيجة.")
        self.assertEqual(htmltl.htmltl_text.__module__,
                         "white_rose.htmltl")
        self.assertEqual(
            font_qa.font_qa_text.__doc__,
            "سطر ملخص + سطر لكل ملاحظة.")
        self.assertIsNone(audiofeat.audiofeat_text.__doc__)
        self.assertEqual(
            openscreen.openscreen_text.__doc__,
            "One-line summary + one line per finding.")
        with self.assertRaises(ValueError):
            htmltl.htmltl_text({})

    def test_gate_plan_synthetic(self):
        def normalise(d):
            return {"kind": "unset", "value": d["value"]}
        def evaluate(plan):
            findings = [{"code": "x", "severity": "warning"}]
            return findings, [], True, True, {"n": 1}
        out = gate_report.gate_plan(
            "demo", normalise, evaluate, {"value": 7})
        self.assertEqual(out["kind"], "demo")
        self.assertEqual(out["errors"], 0)
        self.assertEqual(out["warnings"], 1)
        self.assertTrue(out["ok"])
        self.assertTrue(out["demo_ready"])
        self.assertTrue(out["demo_verified"])
        self.assertEqual(out["facts"], {"n": 1})
        self.assertEqual(out["value"], 7)

    def test_gate_plan_ready_prefix(self):
        # vad gate: kind vad_gate, ready key vad_ready.
        plan = vad_gate.vad_plan(
            {"film": {"name": "dawn"},
             "source": {"audio": "a.wav"},
             "measured": None, "accepted": []})
        self.assertEqual(plan["kind"], "vad_gate")
        self.assertIn("vad_ready", plan)
        self.assertIn("vad_verified", plan)
        self.assertNotIn("vad_gate_ready", plan)

    def test_gate_plan_single_implementation(self):
        root = pathlib.Path("white_rose")
        delegates = 0
        for path in root.glob("*.py"):
            src = path.read_text(encoding="utf-8")
            delegates += src.count("return _gate_plan(")
        self.assertEqual(delegates, 227)
        shared = (root / "gate_report.py").read_text(
            encoding="utf-8")
        self.assertEqual(
            shared.count("normalised.update({"), 1)

    def test_gate_check_synthetic(self):
        def evaluate(plan):
            return ([{"code": "x", "severity": "warning"}],
                    [], True, True, {"n": 1})
        out = gate_report.gate_check(
            "demo", "a", evaluate,
            lambda: {"enforced": 6}, {"kind": "demo"})
        self.assertTrue(out["ok"])
        self.assertEqual(out["warnings"], 1)
        self.assertTrue(out["demo_ready"])
        self.assertTrue(out["demo_verified"])
        self.assertEqual(out["coverage"], {"enforced": 6})
        with self.assertRaises(ValueError) as ctx:
            gate_report.gate_check(
                "demo", "a", evaluate, lambda: {},
                {"kind": "other"})
        self.assertEqual(str(ctx.exception),
                         "not a demo_plan dict")

    def test_gate_check_delegate_exact(self):
        plan = openscreen.openscreen_plan(
            {"board": {"name": "dawn-edit"},
             "licence": "MIT", "title": "dawn-edit",
             "clips": [], "accepted": []})
        result = openscreen.openscreen_check(plan)
        self.assertIn("openscreen-invalid-input",
                      [f["code"] for f in result["findings"]])
        with self.assertRaises(ValueError) as ctx:
            openscreen.openscreen_check({"kind": "autokast"})
        self.assertEqual(str(ctx.exception),
                         "not an openscreen_plan dict")

    def test_gate_check_ready_prefix(self):
        # vad gate: kind vad_gate, ready key vad_ready,
        # plan message vad_plan.
        plan = vad_gate.vad_plan(
            {"film": {"name": "dawn"},
             "source": {"audio": "a.wav"},
             "measured": None, "accepted": []})
        result = vad_gate.vad_check(plan)
        self.assertIn("vad_ready", result)
        self.assertIn("vad_verified", result)
        with self.assertRaises(ValueError) as ctx:
            vad_gate.vad_check({"kind": "other"})
        self.assertEqual(str(ctx.exception),
                         "not a vad_plan dict")

    def test_gate_check_single_implementation(self):
        root = pathlib.Path("white_rose")
        delegates = 0
        for path in root.glob("*.py"):
            src = path.read_text(encoding="utf-8")
            delegates += src.count("return _gate_check(")
        self.assertEqual(delegates, 0)
        bindings = 0
        for path in root.glob("*.py"):
            bindings += path.read_text(
                encoding="utf-8").count(
                    " = _gate_check_fn(")
        # Audit run 198 fold: 169 delegating
        # *_check bodies + showreel at birth.
        self.assertEqual(bindings, 229)
        shared = (root / "gate_report.py").read_text(
            encoding="utf-8")
        self.assertEqual(
            shared.count("def gate_check_fn("), 1)
        self.assertEqual(
            shared.count('"coverage": coverage()}'), 1)

    def test_gate_waiver_default_shape(self):
        raw = [{"code": "z-last", "severity": "warning"},
               {"code": "a-first", "severity": "error"}]
        final, waived = gate_report.gate_apply_accepted(
            "demo", raw,
            [{"code": "z-last", "reason": "ok"},
             {"code": "a-first", "reason": "ok"},
             {"code": "z-last", "reason": "again"}])
        self.assertEqual(final, [])
        # waived keeps accepted order, de-duplicated.
        self.assertEqual(waived, ["z-last", "a-first"])

    def test_gate_waiver_default_bad_waivers(self):
        raw = [{"code": "a-first", "severity": "error"}]
        final, waived = gate_report.gate_apply_accepted(
            "demo", raw,
            [{"code": "a-first"},
             {"code": "nope", "reason": "x"}, "junk"])
        self.assertEqual(waived, [])
        # waiver errors come after remaining findings.
        self.assertEqual(
            [f["code"] for f in final],
            ["a-first", "demo-accept-no-reason",
             "demo-accept-unknown-code",
             "demo-accept-no-reason"])
        self.assertEqual(
            final[1]["message"],
            "finding 'a-first' is accepted with no reason")
        self.assertEqual(
            final[1]["hint"],
            "accept only with exact code + reason")
        self.assertEqual(
            final[2]["message"],
            "accepted code 'nope' matches no finding")
        self.assertEqual(
            final[2]["hint"],
            "accept only a finding actually raised")
        self.assertEqual(final[1]["guarantee"], "accepted")
        self.assertEqual(final[1]["severity"], "error")

    def test_gate_waiver_errors_first_shape(self):
        raw = [{"code": "z-last", "severity": "warning"},
               {"code": "a-first", "severity": "error"}]
        final, waived = gate_report.gate_apply_accepted(
            "demo", raw,
            [{"code": "z-last", "reason": "ok"},
             {"code": "a-first", "reason": "ok"}],
            errors_first=True)
        self.assertEqual(final, [])
        # waived is sorted in this shape.
        self.assertEqual(waived, ["a-first", "z-last"])

    def test_gate_waiver_errors_first_bad_waivers(self):
        raw = [{"code": "a-first", "severity": "error"}]
        final, waived = gate_report.gate_apply_accepted(
            "demo", raw,
            [{"code": "a-first"},
             {"code": "nope", "reason": "x"}, "junk"],
            errors_first=True)
        self.assertEqual(waived, [])
        # waiver errors come before remaining findings.
        self.assertEqual(
            [f["code"] for f in final],
            ["demo-accept-no-reason",
             "demo-accept-unknown-code",
             "demo-accept-no-reason", "a-first"])
        self.assertEqual(
            final[0]["message"],
            "accepted finding without a reason")
        self.assertEqual(
            final[0]["hint"],
            "give a reason for every waiver")
        self.assertEqual(
            final[1]["message"],
            "accepted unknown code 'nope'")
        self.assertEqual(
            final[1]["hint"],
            "waive only findings that exist")
        self.assertEqual(final[0]["guarantee"], "accepted")

    def test_gate_waiver_delegate_exact(self):
        # openscreen is an errors_first delegate,
        # vad_gate a default-shape delegate.
        raw = [{"code": "openscreen-x",
                "severity": "error"}]
        final, waived = openscreen._apply_accepted(
            raw, [{"code": "openscreen-x"}])
        self.assertEqual(
            final[0]["code"],
            "openscreen-accept-no-reason")
        self.assertEqual(waived, [])
        raw = [{"code": "vad-x", "severity": "error"}]
        final, waived = vad_gate._apply_accepted(
            raw, [{"code": "vad-x", "reason": "ok"}])
        self.assertEqual(final, [])
        self.assertEqual(waived, ["vad-x"])

    def test_gate_waiver_single_implementation(self):
        root = pathlib.Path("white_rose")
        delegates = 0
        for path in root.glob("*.py"):
            src = path.read_text(encoding="utf-8")
            delegates += src.count(
                "return _gate_apply_accepted(")
        # Run-126 fold: the last 7 legacy Arabic
        # apply-accepted bodies (font_qa, cue/cinema,
        # delivery, sheet/sprite, motion _waive,
        # morph and project-bible inline) delegate
        # via the wording parameter; deadcode and
        # tinyvoca already delegated errors_first.
        self.assertEqual(delegates, 175)
        shared = (root / "gate_report.py").read_text(
            encoding="utf-8")
        self.assertEqual(
            shared.count('"-accept-no-reason"'), 3)
        self.assertEqual(
            shared.count('"-accept-unknown-code"'), 3)

    def test_gate_waiver_legacy_wording_exact(self):
        # Run-126: legacy Arabic wording preserved
        # byte-for-byte through the wording tuple.
        from white_rose import gates_delivery
        raw = [{"code": "a-code", "severity": "error"}]
        final, waived = gates_delivery._apply_accepted(
            raw,
            [{"code": "zz", "reason": "ok"},
             {"code": "a-code"}],
            "ship")
        self.assertEqual(waived, [])
        self.assertEqual(
            [f["code"] for f in final],
            ["a-code", "ship-accept-unknown-code",
             "ship-accept-no-reason"])
        self.assertEqual(
            final[1]["message"],
            "الكود المقبول 'zz' لا يطابق ملاحظة")
        self.assertEqual(
            final[1]["hint"],
            "اقبل فقط ما رفعته هذه البوابة فعلًا")
        self.assertEqual(
            final[2]["message"],
            "قُبلت ملاحظة 'a-code' بلا سبب")
        self.assertEqual(
            final[2]["hint"],
            "اقبل بكود دقيق وسبب مكتوب")

    def test_gate_waiver_legacy_battery_identical(self):
        # 7 folded legacy bodies x 7 cases,
        # byte-identical to the pre-fold battery
        # captured for the run-126 transfer.
        import copy
        import hashlib
        import json
        from white_rose import (
            font_qa, gates_cue_cinema, gates_delivery,
            gates_morph, gates_motion,
            gates_sheet_sprite, gates_story)
        raw0 = [
            {"code": "a-code", "severity": "error",
             "message": "m1", "hint": "h1",
             "guarantee": "g"},
            {"code": "b-code", "severity": "warning",
             "message": "m2", "hint": "h2",
             "guarantee": "g"},
            {"code": "c-code", "severity": "error",
             "message": "m3", "hint": "h3",
             "guarantee": "g"}]
        cases = [None, [], "junk", 123,
                 [{"code": "b-code", "reason": "ok"},
                  {"code": "a-code", "reason": "ok"},
                  {"code": "b-code", "reason": "dup"},
                  {"code": "zz", "reason": "ok"},
                  {"code": "c-code"}, "junk", None],
                 [{"code": "zz"},
                  {"code": None, "reason": "  "},
                  {"reason": "ok"}, 123,
                  {"code": "a-code", "reason": 5}],
                 [{"code": "c-code",
                   "reason": " yes "}]]

        def run(fn):
            out = []
            for c in cases:
                try:
                    out.append(repr(fn(
                        copy.deepcopy(raw0),
                        copy.deepcopy(c))))
                except Exception as exc:
                    out.append(type(exc).__name__
                               + ":" + str(exc))
            return out

        blob = {
            "font_qa": run(
                lambda r, a: font_qa._apply_accepted(
                    r, a)),
            "cue_cinema": run(
                lambda r, a:
                gates_cue_cinema._apply_accepted(
                    r, a, "cue")),
            "delivery": run(
                lambda r, a:
                gates_delivery._apply_accepted(
                    r, a, "ship")),
            "sheet_sprite": run(
                lambda r, a:
                gates_sheet_sprite._apply_accepted(
                    r, a, "sheet")),
            "motion_waive": run(
                lambda r, a: gates_motion._waive(
                    r, a, "motion")),
        }
        morph_out, bible_out = [], []
        for c in cases:
            try:
                morph_out.append(repr(
                    gates_morph._evaluate(
                        {"accepted":
                         copy.deepcopy(c)})))
            except Exception as exc:
                morph_out.append(
                    type(exc).__name__ + ":" + str(exc))
            try:
                norm = gates_story._bible_normalise(
                    {"accepted": copy.deepcopy(c)})
                bible_out.append(repr(
                    gates_story._bible_evaluate(norm)))
            except Exception as exc:
                bible_out.append(
                    type(exc).__name__ + ":" + str(exc))
        blob["morph_evaluate"] = morph_out
        blob["bible_evaluate"] = bible_out
        data = json.dumps(
            blob, sort_keys=True,
            ensure_ascii=False).encode("utf-8")
        self.assertEqual(
            hashlib.sha256(data).hexdigest(),
            "08489029838b1e4c6e0140830231460cec597b"
            "723a25124b44d2cc7f48981d9f")

    def test_gate_evaluate_single_implementation(self):
        # Run-102 fold: 73 templated *_evaluate bodies
        # plus activeregion/edgesettle delegates to gate_evaluate;
        # different-tuple/Arabic bodies stay separate.
        root = pathlib.Path("white_rose")
        delegates = 0
        for path in root.glob("*.py"):
            src = path.read_text(encoding="utf-8")
            delegates += src.count(
                "return _gate_evaluate(")
        self.assertEqual(delegates, 172)
        shared = (root / "gate_report.py").read_text(
            encoding="utf-8")
        self.assertEqual(
            shared.count("def gate_evaluate("), 1)


    def test_gate_coverage_single_implementation(self):
        # Run-108 fold: 88 templated *_coverage bodies
        # plus gates_sheet_sprite's 2 and the
        # lookspring/clickcluster delegates to
        # gate_coverage; different-key (gates_story)
        # and special-table (gates_delivery) bodies
        # stay separate.
        root = pathlib.Path("white_rose")
        delegates = 0
        for path in root.glob("*.py"):
            src = path.read_text(encoding="utf-8")
            delegates += src.count(
                "return _gate_coverage(")
        self.assertEqual(delegates, 242)
        shared = (root / "gate_report.py").read_text(
            encoding="utf-8")
        self.assertEqual(
            shared.count("def gate_coverage("), 1)

    def test_gate_finding_adder_flavours(self):
        # Run-114 fold: required-guarantee flavour
        # and declared-default flavour are not
        # interchangeable.
        findings = []
        add = gate_report.gate_finding_adder(findings)
        add("x-code", "error", "msg", "hint", "tracked")
        self.assertEqual(
            findings,
            [{"code": "x-code", "severity": "error",
              "message": "msg", "hint": "hint",
              "guarantee": "tracked"}])
        with self.assertRaises(TypeError):
            add("y-code", "error", "msg", "hint")
        declared = []
        add = gate_report.gate_finding_adder_declared(
            declared)
        add("x-code", "warning", "msg", "hint")
        add("y-code", "error", "msg", "hint", "seamed")
        self.assertEqual(
            [f["guarantee"] for f in declared],
            ["declared", "seamed"])

    def test_gate_findings_single_implementation(self):
        # Run-114 fold: 39 required + 46 declared
        # copied add closures plus the cursorloop/
        # textzoom/inkstudio/tooncraft declared
        # delegates; Arabic _finding-builder
        # closures stay separate.
        root = pathlib.Path("white_rose")
        required = declared = 0
        for path in root.glob("*.py"):
            src = path.read_text(encoding="utf-8")
            required += src.count(
                "add = _gate_finding_adder(findings)")
            declared += src.count(
                "add = _gate_finding_adder_declared"
                "(findings)")
        self.assertEqual(required, 39)
        self.assertEqual(declared, 130)
        shared = (root / "gate_report.py").read_text(
            encoding="utf-8")
        self.assertEqual(
            shared.count("def gate_finding_adder("), 1)
        self.assertEqual(
            shared.count(
                "def gate_finding_adder_declared("), 1)

    def test_gate_normalise_synthetic(self):
        out = gate_report.gate_normalise(
            {"board": {"name": "dawn"},
             "licence": "contract-only",
             "fps": 10, "extra": "dropped",
             "rendered": {"sha256": "x"}},
            "demo", ("board", "licence"),
            lambda d: {"fps": d.get("fps", 30)})
        self.assertEqual(
            out,
            {"board": {"name": "dawn"},
             "licence": "contract-only", "fps": 10,
             "rendered": {"sha256": "x"},
             "status": "completed", "accepted": []})
        with self.assertRaises(ValueError) as ctx:
            gate_report.gate_normalise(
                None, "demo", (), lambda d: {})
        self.assertEqual(str(ctx.exception),
                         "demo bundle must be a dict")

    def test_gate_normalise_single_implementation(self):
        # Run-114 fold: 37 templated _normalise
        # bodies plus the cursorloop/textzoom/
        # inkstudio/tooncraft delegates;
        # differently-shaped bodies stay separate.
        root = pathlib.Path("white_rose")
        delegates = 0
        for path in root.glob("*.py"):
            src = path.read_text(encoding="utf-8")
            delegates += src.count(
                "return _gate_normalise(")
        self.assertEqual(delegates, 125)
        shared = (root / "gate_report.py").read_text(
            encoding="utf-8")
        self.assertEqual(
            shared.count("def gate_normalise("), 1)

    def test_gate_accepted_list_synthetic(self):
        # Run-120 fold: entries reduce to exact
        # code/reason, non-dicts become two Nones,
        # extra keys drop, order survives.
        out = gate_report.gate_accepted_list(
            [{"code": "x", "reason": "r", "extra": 1},
             None, 42, {"code": "y"}])
        self.assertEqual(
            out,
            [{"code": "x", "reason": "r"},
             {"code": None, "reason": None},
             {"code": None, "reason": None},
             {"code": "y", "reason": None}])
        self.assertEqual(
            gate_report.gate_accepted_list(None), [])
        self.assertEqual(
            gate_report.gate_accepted_list([]), [])

    def test_gate_accepted_single_implementation(self):
        # Run-120 fold: 40 templated _normalise
        # accepted loops plus the two Arabic
        # _accepted_of bodies delegate here;
        # keylib keeps its list-only guard at the
        # call site. Snapshot of 42 modules x
        # accepted variants identical before/after
        # (sha 84a74cd9).
        root = pathlib.Path("white_rose")
        delegates = 0
        for path in root.glob("*.py"):
            src = path.read_text(encoding="utf-8")
            delegates += src.count(
                "_gate_accepted_list(")
        self.assertEqual(delegates, 42)
        shared = (root / "gate_report.py").read_text(
            encoding="utf-8")
        self.assertEqual(
            shared.count("def gate_accepted_list("), 1)


    def test_gate_bundle_findings_exact(self):
        # Run-168 fold: None bundles skip, present
        # bundles dispatch in table order, findings
        # keep code/severity/hint verbatim with the
        # gate name as rule and "[code]: message".
        findings = [{"rule": "seed"}]
        out = gate_report.gate_bundle_findings(
            findings, (
                ("alpha", None,
                 lambda plan: {"findings": []}),
                ("beta", {"plan": {"x": 1}},
                 lambda plan: {"findings": [
                     {"code": "b-one",
                      "severity": "warning",
                      "message": "careful",
                      "hint": "fix it"}]}),
                ("gamma", {"plan": {}},
                 lambda plan: {"findings": [
                     {"code": "g-one",
                      "severity": "error",
                      "message": "broken",
                      "hint": "repair"}]}),
            ))
        self.assertIs(out, findings)
        self.assertEqual(findings[1], {
            "rule": "beta", "code": "b-one",
            "severity": "warning", "start_s": 0.0,
            "end_s": 0.0, "node": "",
            "message": "[b-one]: careful",
            "hint": "fix it"})
        self.assertEqual(findings[2]["rule"], "gamma")
        self.assertEqual(findings[2]["severity"], "error")
        with self.assertRaises(ValueError) as caught:
            gate_report.gate_bundle_findings(
                [], (("delta", {"nope": 1},
                      lambda plan: {"findings": []}),))
        self.assertEqual(
            str(caught.exception),
            "delta must be a dict with a plan")
        with self.assertRaises(ValueError) as caught:
            gate_report.gate_bundle_findings(
                [], (("epsilon", [],
                      lambda plan: {"findings": []}),))
        self.assertEqual(
            str(caught.exception),
            "epsilon must be a dict with a plan")

    def test_gate_bundle_dispatch_wired_equivalent(self):
        # A real gate dispatched through the table
        # yields exactly the manual block's findings.
        bundle = {"film": {"name": "dawn-feedback"},
                  "licence": "GPL-3.0",
                  "canvas": {"width": 720,
                             "height": 1280},
                  "items": [], "resolutions": [],
                  "status": "completed", "accepted": []}
        bundle["rendered"] = feedback.feedback_compile(
            bundle["canvas"], [], [])
        plan = feedback.feedback_plan(bundle)
        manual = []
        for finding in feedback.feedback_check(
                plan)["findings"]:
            manual.append({
                "rule": "feedback",
                "code": finding["code"],
                "severity": finding["severity"],
                "start_s": 0.0, "end_s": 0.0,
                "node": "",
                "message": "[%s]: %s"
                           % (finding["code"],
                              finding["message"]),
                "hint": finding["hint"]})
        table = gate_report.gate_bundle_findings(
            [], (("feedback", {"plan": plan},
                  feedback.feedback_check),))
        self.assertEqual(table, manual)
        self.assertEqual(
            [f["code"] for f in table],
            ["feedback-licence", "feedback-none"])
        self.assertEqual(table[0]["severity"], "error")

    def test_gate_bundle_single_implementation(self):
        # Run-168 fold: the bundle error wording and
        # dispatch live once in gate_report; White
        # Rose has no storyboard aggregator copying
        # per-gate blocks (Pen collapsed 165 there).
        root = pathlib.Path("white_rose")
        shared = (root / "gate_report.py").read_text(
            encoding="utf-8")
        self.assertEqual(
            shared.count("def gate_bundle_findings("), 1)
        self.assertEqual(
            shared.count("must be a dict with a plan"), 1)
        copies = 0
        for path in root.glob("*.py"):
            if path.name == "gate_report.py":
                continue
            copies += path.read_text(
                encoding="utf-8").count(
                    "must be a dict with a plan")
        self.assertEqual(copies, 0)

    def test_gate_forward_equivalence(self):
        # Run-174 fold: a report bound to the check's
        # own parameter list yields exactly the
        # hand-forwarded report over combined gates,
        # empty and positional calls included.
        def check(plan, alpha=None, beta=None,
                  gamma=None, delta=None, epsilon=None,
                  zeta=None, eta=None, theta=None):
            findings = []
            for name, bundle in (
                    ("alpha", alpha), ("beta", beta),
                    ("gamma", gamma), ("delta", delta),
                    ("epsilon", epsilon), ("zeta", zeta),
                    ("eta", eta), ("theta", theta)):
                if bundle:
                    findings.append({
                        "code": name + "-bad",
                        "severity": "error",
                        "message": name, "hint": "fix"})
            return {"plan": plan, "findings": findings,
                    "errors": len(findings),
                    "warnings": 0}

        def hand_report(plan, alpha=None, beta=None,
                        gamma=None, delta=None,
                        epsilon=None, zeta=None,
                        eta=None, theta=None):
            result = check(plan, alpha=alpha, beta=beta,
                           gamma=gamma, delta=delta,
                           epsilon=epsilon, zeta=zeta,
                           eta=eta, theta=theta)
            result["text"] = "%d error(s)" % result["errors"]
            return result

        def build(plan, alpha=None, beta=None,
                  gamma=None, delta=None, epsilon=None,
                  zeta=None, eta=None, theta=None):
            result = check(plan, alpha=alpha, beta=beta,
                           gamma=gamma, delta=delta,
                           epsilon=epsilon, zeta=zeta,
                           eta=eta, theta=theta)
            result["text"] = "%d error(s)" % result["errors"]
            return result

        report = gate_report.gate_forward(check, build)
        combined = {"alpha": 1, "gamma": 1, "theta": 1}
        self.assertEqual(report("dawn", **combined),
                         hand_report("dawn", **combined))
        self.assertEqual(report("dawn")["errors"], 0)
        self.assertEqual(report("dawn", 1, None, 1),
                         hand_report("dawn", 1, None, 1))
        import inspect
        self.assertEqual(inspect.signature(report),
                         inspect.signature(check))
        self.assertEqual(
            [param.default for param in
             inspect.signature(report).parameters.values()],
            [param.default for param in
             inspect.signature(check).parameters.values()])

    def test_gate_forward_error_wording(self):
        # Unknown, duplicate, missing and too-many
        # arguments word TypeError exactly as a
        # native call to the check would.
        def check(plan, critic, *, strict):
            return plan

        report = gate_report.gate_forward(
            check, lambda plan, critic, strict: plan)
        cases = [
            (lambda fn: fn(), "missing"),
            (lambda fn: fn("p"), "missing"),
            (lambda fn: fn("p", "c"), "missing"),
            (lambda fn: fn("p", "c", strict=True,
                           bogus=1), "unexpected"),
            (lambda fn: fn("p", plan="q", critic="c",
                           strict=True), "multiple"),
            (lambda fn: fn("p", "c", True), "too many"),
        ]
        for call, _kind in cases:
            with self.assertRaises(TypeError) as native:
                call(check)
            with self.assertRaises(TypeError) as folded:
                call(report)
            self.assertEqual(str(folded.exception),
                             str(native.exception))

    def test_gate_forward_wired_film_qa(self):
        # The public film report is bound through
        # gate_forward: same signature, native
        # wording under its public name.
        import inspect
        self.assertEqual(
            str(inspect.signature(
                film_qa.film_check_report)),
            "(plan, critic=None)")
        self.assertEqual(
            film_qa.film_check_report.__name__,
            "film_check_report")
        with self.assertRaises(TypeError) as caught:
            film_qa.film_check_report()
        self.assertEqual(
            str(caught.exception),
            "film_check_report() missing 1 required "
            "positional argument: 'plan'")
        with self.assertRaises(TypeError) as caught:
            film_qa.film_check_report({}, bogus=1)
        self.assertEqual(
            str(caught.exception),
            "film_check_report() got an unexpected "
            "keyword argument 'bogus'")

    def test_gate_forward_single_implementation(self):
        # Run-174 fold: signature binding lives once
        # in gate_report; no module re-declares a
        # hand-forwarded report parameter list.
        root = pathlib.Path("white_rose")
        shared = (root / "gate_report.py").read_text(
            encoding="utf-8")
        self.assertEqual(
            shared.count("def gate_forward("), 1)
        self.assertEqual(
            shared.count("__signature__ = signature"), 1)
        copies = 0
        for path in root.glob("*.py"):
            if path.name == "gate_report.py":
                continue
            copies += path.read_text(
                encoding="utf-8").count("__signature__")
        self.assertEqual(copies, 0)

    def test_no_capability_registered(self):
        self.assertFalse(hasattr(gate_report, "HANDLERS"))
        self.assertFalse(hasattr(gate_report, "INFO"))


    def test_gate_num_finite_named_synthetic(self):
        self.assertEqual(
            gate_report.gate_num_finite_named(2, "x"),
            2.0)
        for bad in (True, "2", None, float("inf"),
                    float("nan"), 10 ** 400, -(10 ** 400)):
            with self.assertRaises(ValueError):
                gate_report.gate_num_finite_named(
                    bad, "x")

    def test_gate_num_single_implementation(self):
        # Audit run 180 fold: 77 identical _num bodies
        # are aliases of gate_num_finite_named.
        root = pathlib.Path("white_rose")
        delegates = 0
        for path in root.glob("*.py"):
            src = path.read_text(encoding="utf-8")
            delegates += src.count(
                " = _gate_num_finite_named")
        self.assertEqual(delegates, 117)
        shared = (root / "gate_report.py").read_text(
            encoding="utf-8")
        self.assertEqual(
            shared.count("must be a finite number"), 4)

if __name__ == "__main__":
    unittest.main()
