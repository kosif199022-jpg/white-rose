"""اختبارات بوابة film.spookygroup (مجموعات
التحريك الإجرائية، run 134).

أجزاء ومجموعات وتعليقات إثبات القلم الحي نفسها
(عرض شبح: 5 أجزاء، 5 مجموعات، 6 ثوانٍ @30)؛
حقائق الإثبات معاد إنتاجها: 181 إطارًا، أجزاء
متحركة 5/5، تعارضات 0، تغطية نوافذ وتعليقات
1.0، at(1.0) إطار 30 وbody دوران 6.0 وdy ‏-10.
التجميع fed6dca9… والجيدة 249e8dbf… والسيئة
e06f23b1… (رخصة MIT وتعليقات فارغة، خطآن)
والتحذيرية 031f22a6… (أجزاء بلا عناوين). PNG
الخام 4e30ee84… وورقة القلم المنشورة مركّبة.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, spookygroup

GOOD_SHA = ("249e8dbf13d192010e557a0628ae7ba3ae0bd8"
            "c89da575fa775d0e6bf445dcab")
BAD_SHA = ("e06f23b15748908e284e0a1e0a213ea3333bec"
           "459511ae76bdac8307738490ae")
WARN_SHA = ("031f22a62a41a00d1a3a3e0886ea813ffcb04f"
            "0e760ea035d1f5595d4abde26f")
COMPILE_SHA = ("fed6dca953e85b063c1390d0b413e9fe3af"
               "ae4e2cf8bbde5aaab02e1607b5fde")
AT_SHA = ("4bc5c2509d5994fd32552bbdb66269fa67a5d4b"
          "bf86c6fa3ac50388f3c8d1ece")
SVG_SHA = ("35f8ac443c59b5073a8ad5b3ef0d6b104cffdc"
           "98a6ed51d5acc4fe23dbf4a4a2")
CHAPTERS_SHA = ("62231d3a36f54b1461853414e251982e0e"
                "9fcdfa5babb2d14422180ab25216c8")
MANIFEST_SHA = ("8963ed30d5521927eb681f4592cbad4be06"
                "ef26e36e37e3f953de594948c02cf")
PNG_SHA = ("4e30ee8469c534441f0550a83929472374e739e"
           "b8eab2e7d63e11dcfd2c794b5")


def parts():
    return [
        {"id": "body", "label": "body", "parent": None,
         "pivot": [0, 0]},
        {"id": "head", "label": "head", "parent": "body",
         "pivot": [0, -40]},
        {"id": "arm-left", "label": "left arm",
         "parent": "body", "pivot": [-30, 0]},
        {"id": "arm-right", "label": "right arm",
         "parent": "body", "pivot": [30, 0]},
        {"id": "scarf", "label": "scarf",
         "parent": "head", "pivot": [0, 10]}]


def groups():
    return [
        {"id": "g-sway", "label": "body sway",
         "kind": "sway", "targets": ["body"],
         "amplitude": 6, "period_s": 3, "phase": 0,
         "start_s": 0, "end_s": 6, "easing": "sine"},
        {"id": "g-bob", "label": "gentle bob",
         "kind": "bob", "targets": ["body", "head"],
         "amplitude": 10, "period_s": 2, "phase": 0.25,
         "start_s": 0, "end_s": 6, "easing": "linear"},
        {"id": "g-wave", "label": "arm wave",
         "kind": "sway",
         "targets": ["arm-left", "arm-right"],
         "amplitude": 18, "period_s": 1.5, "phase": 0.5,
         "start_s": 0, "end_s": 6,
         "easing": "smoothstep"},
        {"id": "g-pulse", "label": "head pulse",
         "kind": "pulse", "targets": ["head"],
         "amplitude": 0.06, "period_s": 2, "phase": 0,
         "start_s": 0, "end_s": 6, "easing": "linear"},
        {"id": "g-drift", "label": "scarf drift",
         "kind": "drift", "targets": ["scarf"],
         "amplitude": 14, "period_s": 4, "phase": 0.125,
         "start_s": 0, "end_s": 6,
         "easing": "smoothstep"}]


def captions():
    return [{"start_s": 0, "end_s": 3,
             "text": "sway bob wave"},
            {"start_s": 3, "end_s": 6,
             "text": "pulse drift settle"}]


def bundle(**over):
    data = {"board": {"name": "ghost-demo"},
            "licence": "contract-only",
            "title": "ghost-demo",
            "parts": parts(), "groups": groups(),
            "duration_s": 6.0, "captions": captions(),
            "fps": 30,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            spookygroup.spookygroup_compile(
                data["title"], data["parts"],
                data["groups"], data["duration_s"],
                captions=data["captions"],
                fps=data["fps"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def codes(report):
    return [f["code"] for f in report["findings"]]


def report_of(data):
    return spookygroup.spookygroup_report(
        spookygroup.spookygroup_plan(data))


class SpookygroupCompileTests(unittest.TestCase):
    def compile(self, **kw):
        return spookygroup.spookygroup_compile(
            "ghost-demo", parts(), groups(), 6.0,
            captions=captions(), fps=30, **kw)

    def test_compile_sha_and_stats(self):
        out = self.compile()
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["parts"], 5)
        self.assertEqual(st["groups"], 5)
        self.assertEqual(st["frames"], 181)
        self.assertEqual(st["animated_parts"],
                         ["arm-left", "arm-right",
                          "body", "head", "scarf"])
        self.assertEqual(st["conflict_count"], 0)
        self.assertEqual(st["static_parts"], [])
        self.assertEqual(st["window_coverage"], 1.0)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(st["part_coverage"], 1.0)
        self.assertEqual(st["roots"], ["body"])
        self.assertEqual(st["max_depth"], 2)

    def test_peaks(self):
        peaks = self.compile()["stats"]["peaks"]
        self.assertEqual(peaks["body"]["rotation_deg"],
                         6.0)
        self.assertEqual(peaks["body"]["dy"], 10.0)
        self.assertEqual(peaks["head"]["scale_deviation"],
                         0.06)
        self.assertEqual(
            peaks["arm-left"]["rotation_deg"], 17.989527)
        self.assertEqual(peaks["scarf"]["dx"], 13.999123)

    def test_at_one_second(self):
        at = spookygroup.spookygroup_at(
            "ghost-demo", parts(), groups(), 6.0, 1.0,
            captions=captions(), fps=30)
        self.assertEqual(report_sha(at), AT_SHA)
        self.assertEqual(at["frame"], 30)
        self.assertEqual(at["active_groups"],
                         ["g-sway", "g-bob", "g-wave",
                          "g-pulse", "g-drift"])
        body = at["transforms"]["body"]
        self.assertEqual(body["rotation_deg"], 6.0)
        self.assertEqual(body["dy"], -10.0)
        head = at["transforms"]["head"]
        self.assertEqual(head["world_rotation_deg"], 6.0)
        self.assertEqual(head["world_dy"], -20.0)
        self.assertEqual(
            at["transforms"]["arm-left"]["rotation_deg"],
            8.078385)
        self.assertEqual(
            at["transforms"]["scarf"]["dx"], 12.798937)

    def test_at_out_of_range(self):
        with self.assertRaises(ValueError):
            spookygroup.spookygroup_at(
                "ghost-demo", parts(), groups(), 6.0,
                6.5, captions=captions(), fps=30)
        with self.assertRaises(ValueError):
            spookygroup.spookygroup_at(
                "ghost-demo", parts(), groups(), 6.0,
                -0.1, captions=captions(), fps=30)

    def test_spin_accumulates(self):
        out = spookygroup.spookygroup_compile(
            "spin", parts()[:1],
            [{"id": "g", "label": "spin", "kind": "spin",
              "targets": ["body"], "amplitude": 360,
              "period_s": 2, "phase": 0, "start_s": 0,
              "end_s": 4, "easing": "linear"}],
            4.0, captions=captions())
        last = out["frames"][-1]["transforms"]["body"]
        self.assertEqual(last["rotation_deg"], 720.0)

    def test_defaults_applied(self):
        out = spookygroup.spookygroup_compile(
            "d", parts()[:1],
            [{"id": "g", "label": "x", "target": "body"}],
            2.0, captions=captions())
        group = out["groups"][0]
        self.assertEqual(group["kind"], "sway")
        self.assertEqual(group["amplitude"], 6.0)
        self.assertEqual(group["period_s"], 2.0)
        self.assertEqual(group["known_targets"], ["body"])

    def test_structural_refusals(self):
        bad_calls = [
            ("", parts(), groups(), 6.0),
            ("t", parts(), groups(), 0),
            ("t", parts(), groups(), "6"),
            ("t", [{"label": "x"}], groups(), 6.0),
            ("t", parts(), [{"label": "x"}], 6.0),
            ("t", parts(),
             [dict(groups()[0], period_s=0)], 6.0),
            ("t", parts(),
             [dict(groups()[0], start_s=5, end_s=5)],
             6.0),
            ("t", [dict(parts()[0], pivot=[1])],
             groups(), 6.0),
        ]
        for args in bad_calls:
            with self.assertRaises(ValueError):
                spookygroup.spookygroup_compile(
                    *args, captions=captions())
        with self.assertRaises(ValueError):
            spookygroup.spookygroup_compile(
                "t", parts(), groups(), 6.0, fps=0)
        with self.assertRaises(ValueError):
            spookygroup.spookygroup_compile(
                "t", parts(), groups(), 6.0, fps=300)

    def test_render_text_hashes(self):
        args = ("ghost-demo", parts(), groups(), 6.0)
        kw = {"captions": captions(), "fps": 30}
        self.assertEqual(text_sha(
            spookygroup.spookygroup_svg_text(*args, **kw)),
            SVG_SHA)
        self.assertEqual(text_sha(
            spookygroup.spookygroup_chapters_text(
                *args, **kw)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            spookygroup.spookygroup_manifest_text(
                *args, **kw)), MANIFEST_SHA)

    def test_png_bytes(self):
        png = spookygroup.spookygroup_png_bytes(
            "ghost-demo", parts(), groups(), 6.0,
            captions=captions(), fps=30)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class SpookygroupGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["ok"])
        self.assertTrue(report["spookygroup_ready"])
        self.assertEqual(report["facts"]["frames"], 181)
        self.assertEqual(report["facts"]["sha256"],
                         COMPILE_SHA)

    def test_bad_report(self):
        report = report_of(bundle(licence="MIT",
                                  captions=[]))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertFalse(report["ok"])
        self.assertEqual(codes(report),
                         ["spookygroup-licence",
                          "spookygroup-caption-coverage"])

    def test_warn_report(self):
        unlabelled = [dict(p, label="") for p in parts()]
        report = report_of(bundle(parts=unlabelled))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertTrue(report["ok"])
        self.assertEqual(codes(report),
                         ["spookygroup-unlabelled"])

    def test_board_undeclared(self):
        report = report_of(bundle(board={}))
        self.assertIn("spookygroup-board-undeclared",
                      codes(report))
        self.assertFalse(report["ok"])

    def test_no_parts_no_groups(self):
        report = report_of(bundle(parts=[], groups=[]))
        self.assertIn("spookygroup-no-parts",
                      codes(report))
        self.assertIn("spookygroup-no-groups",
                      codes(report))

    def test_duplicate_ids(self):
        dup = parts() + [dict(parts()[0])]
        report = report_of(bundle(parts=dup))
        self.assertIn("spookygroup-duplicate-id",
                      codes(report))

    def test_unknown_kind_easing(self):
        bad = [dict(groups()[0], kind="wobble",
                    easing="bounce")] + groups()[1:]
        report = report_of(bundle(groups=bad))
        self.assertIn("spookygroup-unknown-kind",
                      codes(report))

    def test_unknown_part_and_parent(self):
        bad_g = [dict(groups()[0],
                      targets=["ghost"])] + groups()[1:]
        self.assertIn(
            "spookygroup-unknown-part",
            codes(report_of(bundle(groups=bad_g))))
        bad_p = [dict(parts()[1], parent="ghost")] \
            + parts()[:1] + parts()[2:]
        self.assertIn(
            "spookygroup-unknown-parent",
            codes(report_of(bundle(parts=bad_p))))

    def test_parent_cycle(self):
        cyc = [dict(parts()[0], parent="head")] \
            + parts()[1:]
        report = report_of(bundle(parts=cyc))
        self.assertIn("spookygroup-parent-cycle",
                      codes(report))

    def test_property_conflict(self):
        clash = groups() + [
            {"id": "g-clash", "label": "clash",
             "kind": "spin", "targets": ["body"],
             "amplitude": 90, "period_s": 3, "phase": 0,
             "start_s": 0, "end_s": 6,
             "easing": "linear"}]
        report = report_of(bundle(groups=clash))
        self.assertIn("spookygroup-property-conflict",
                      codes(report))
        self.assertEqual(
            report["facts"]["conflict_count"], 1)

    def test_non_overlapping_no_conflict(self):
        split = [dict(groups()[0], end_s=3),
                 dict(groups()[0], id="g-sway-2",
                      label="sway again", start_s=3)]
        out = spookygroup.spookygroup_compile(
            "t", parts(), split + groups()[1:], 6.0,
            captions=captions())
        self.assertEqual(out["stats"]["conflict_count"],
                         0)

    def test_invalid_amplitude_and_aliasing(self):
        bad = [dict(groups()[0], amplitude=-1,
                    period_s=0.01)] + groups()[1:]
        found = codes(report_of(bundle(groups=bad)))
        self.assertIn("spookygroup-invalid-amplitude",
                      found)
        self.assertIn("spookygroup-period-aliasing",
                      found)

    def test_timeline_outside(self):
        bad = [dict(groups()[0], end_s=7)] + groups()[1:]
        self.assertIn(
            "spookygroup-timeline-outside",
            codes(report_of(bundle(groups=bad))))

    def test_warnings_static_unused_large(self):
        extra_p = parts() + [
            {"id": "hat", "label": "hat",
             "parent": "head", "pivot": [0, -10]}]
        extra_g = groups() + [
            {"id": "g-none", "label": "none",
             "kind": "bob", "targets": [],
             "amplitude": 200, "period_s": 2,
             "phase": 1.5, "start_s": 0, "end_s": 6,
             "easing": "linear"}]
        found = codes(report_of(bundle(
            parts=extra_p, groups=extra_g)))
        for code in ("spookygroup-static-part",
                     "spookygroup-unused-group",
                     "spookygroup-large-amplitude",
                     "spookygroup-phase-wrap"):
            self.assertIn(code, found)

    def test_warnings_fast_slow_window_fastcaption(self):
        slow = [dict(g, period_s=9) for g in groups()]
        fast_caps = [{"start_s": 0, "end_s": 6,
                      "text": " ".join(["word"] * 30)}]
        found = codes(report_of(bundle(
            groups=[dict(groups()[0], period_s=0.2,
                         end_s=2)] + slow[1:],
            captions=fast_caps)))
        self.assertIn("spookygroup-fast-period", found)
        self.assertIn("spookygroup-slow-period", found)
        self.assertIn("spookygroup-fast-caption", found)

    def test_duplicate_target_and_label(self):
        bad = [dict(groups()[0],
                    targets=["body", "body"],
                    label="body")] + groups()[1:]
        found = codes(report_of(bundle(groups=bad)))
        self.assertIn("spookygroup-duplicate-target",
                      found)
        self.assertIn("spookygroup-duplicate-label",
                      found)

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = copy.deepcopy(data["rendered"])
        data["rendered"]["title"] = "tampered"
        report = report_of(data)
        self.assertIn("spookygroup-rendered-mismatch",
                      codes(report))
        self.assertFalse(report["spookygroup_ready"])

    def test_missing_rendered_not_ready(self):
        data = bundle()
        del data["rendered"]
        report = report_of(data)
        self.assertFalse(report["complete"])
        self.assertFalse(report["spookygroup_ready"])

    def test_status_failed_and_unknown(self):
        self.assertIn(
            "spookygroup-output-failed",
            codes(report_of(bundle(status="failed"))))
        self.assertIn(
            "spookygroup-status-unknown",
            codes(report_of(bundle(status="done"))))

    def test_invalid_input_finding(self):
        data = bundle()
        data["duration_s"] = -1
        data["rendered"] = {"stale": True}
        self.assertIn("spookygroup-invalid-input",
                      codes(report_of(data)))

    def test_waiver_exact_code(self):
        unlabelled = [dict(p, label="") for p in parts()]
        data = bundle(
            parts=unlabelled,
            accepted=[{"code": "spookygroup-unlabelled",
                       "reason": "ids are the labels"}])
        report = report_of(data)
        self.assertEqual(report["findings"], [])
        self.assertEqual(report["waived"],
                         ["spookygroup-unlabelled"])

    def test_waiver_unknown_code_errors(self):
        data = bundle(
            accepted=[{"code": "spookygroup-nope",
                       "reason": "x"}])
        report = report_of(data)
        self.assertFalse(report["ok"])
        self.assertIn("spookygroup-accept-unknown-code",
                      codes(report))

    def test_coverage_seven(self):
        cov = spookygroup.spookygroup_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(
            cov["guarantees"],
            ["declared", "parts", "groups", "compiled",
             "timed", "captioned", "rendered"])

    def test_text_summary(self):
        text = spookygroup.spookygroup_text(
            spookygroup.spookygroup_plan(bundle()))
        self.assertIn("spookygroup_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_rederives(self):
        plan = spookygroup.spookygroup_plan(bundle())
        plan["findings"] = []
        check = spookygroup.spookygroup_check(plan)
        self.assertTrue(check["ok"])


class SpookygroupHandlerTests(unittest.TestCase):
    def test_handler_measure_mode(self):
        out = spookygroup.HANDLERS["film.spookygroup"](
            {"board": {"name": "ghost-demo"},
             "licence": "contract-only",
             "title": "ghost-demo", "parts": parts(),
             "groups": groups(), "duration_s": 6.0,
             "captions": captions(), "fps": 30})
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["ok"])
        self.assertEqual(out["rendered"]["sha256"],
                         COMPILE_SHA)

    def test_handler_declared_mode(self):
        out = spookygroup.HANDLERS["film.spookygroup"](
            bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertTrue(out["ok"])

    def test_handler_rejects_non_dict(self):
        with self.assertRaises(ValueError):
            spookygroup.HANDLERS["film.spookygroup"](
                "not-a-dict")
        with self.assertRaises(ValueError):
            spookygroup.HANDLERS["film.spookygroup"](
                {"title": "only"})

    def test_demo_file_hash(self):
        with open("examples/spookygroup_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 256)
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
            report_sha(demo["spookygroup_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["spookygroup_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["spookygroup_failure"]),
            BAD_SHA)


class SpookygroupRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.spookygroup",
                      spookygroup.HANDLERS)
        self.assertIn("film.spookygroup",
                      spookygroup.INFO)
        if "film.spookygroup" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 295)
            plan = core.plan(
                "مجموعات إجرائية أجزاء محور تمايل "
                "spookygroup procedural sway pivot")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.spookygroup", ids)


if __name__ == "__main__":
    unittest.main()
