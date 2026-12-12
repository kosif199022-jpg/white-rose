"""اختبارات بوابة film.coedit (تحرير مشترك إنسان+وكيل).

مقطع إثبات القلم الحي نفسه (coedit-demo: فاعلان
owner إنسان وagent وكيل، 5 أفعال منها clip.delete
مدمّر مؤكد، 4 أسطح timeline/text/rest/mcp ببصمة
سجل c7156115564aa777، 5 عمليات بسلسلة بصمات
رأسها e3f5ed40ffd6bb66 منها عمليتا إنسان و3
وكيل، 3 مقاطع تبلّط 12 ثانية منسوبة لآخر
عملية، تسجيل محلي rec1، تصدير e-mp4 متحقق
288 إطارًا، تعليقات تغطية 100%، مجسّات 2/2)؛
حقائق الإثبات معاد إنتاجها: عند 1.5 ثانية إطار
36 ومقطع open وآخر فاعل agent بفعل clip.trim
وتعليق The harbour wakes، جاهز للشحن. التجميع
a60f7a0d… والجيدة 09c7c1ff… والسيئة
d3054198… (رخصة MIT وتعليقات فارغة، خطآن)
والتحذيرية d6ddbb15… (owner بلا وسم) وat
‏1.5s ‏9010a311… وSVG ‏79d4076d… والفصول
ff72df62… والبيان 9e23c785… وتصدير JSON
‏d9fdd1df… وCSV ‏7fb001a5… كلها مطابقة لملفات
إثبات القلم المنشورة حرفيًا. ورقة PNG هنا
037480db… بينما ورقة القلم المنشورة
fa46a74a… — ورقته مركّبة (شريط 1100×420 فوق
كتلة ضمانات حتى 636)، وشريطنا مطابق لشريطه
بكسلًا ببكسل؛ اختلاف الملف من الكتلة المركّبة
فقط، موثّق بصدق ولا يُدّعى تطابق الملفين.
"""
import copy
import hashlib
import json
import unittest

from white_rose import coedit, core

GOOD_SHA = ("09c7c1ff8ee54f4463204234a0c27af68f5f"
            "23a591ae48220f92581042ca38be")
BAD_SHA = ("d305419829154913e97acb0cfd4762dab86cd"
           "8f39e889835c0cfe01448e4c635")
WARN_SHA = ("d6ddbb152ffebe323841b21ee1b26f9dbe56"
            "8c30e9d51def06d0d32c6a121f48")
COMPILE_SHA = ("a60f7a0d1500f15cd703e0e43aa8b54ea6"
               "a7a5507e69d7042c62438dcdb1fc7f")
AT_SHA = ("9010a311e8ba72c81f289f10fdfbc47807e7f08"
          "47dd15f8d630e65ca61bc0bd6")
SVG_SHA = ("79d4076d3078f19b9a0e77adcf5499c22c92644"
           "0c47e0de88a5233eba710be9b")
CHAPTERS_SHA = ("ff72df6226178a41e8ad5fcd76f7a2ea15"
                "5032608ed74831a9ee310bf8bbbac4")
MANIFEST_SHA = ("9e23c7854ed067ed4b7b288ea4c9b68dd26"
                "90fdd1f3237ea75a4442dfaae39ab")
EXPORT_JSON_SHA = ("d9fdd1df11232f4fd3289ed47b835364"
                   "536760c83f180f243923808858cd3ae1")
EXPORT_CSV_SHA = ("7fb001a59646711b7c9fb0404c27b64407"
                  "3aca65728ec2ae52044ea4b21e8f20")
PNG_SHA = ("037480db10640b4029dbc34d72d0504dff9d9b7"
           "bf95b84d434052d9a4cdd8964")


def actors():
    return [{"id": "owner", "kind": "human",
             "label": "Owner"},
            {"id": "agent", "kind": "agent",
             "label": "Coding agent"}]


def verbs():
    return [{"verb": "clip.trim",
             "domain": "timeline"},
            {"verb": "clip.add",
             "domain": "timeline"},
            {"verb": "caption.set",
             "domain": "captions"},
            {"verb": "clip.delete",
             "domain": "timeline",
             "destructive": True, "confirm": True},
            {"verb": "render.export",
             "domain": "render"}]


def ops():
    rows = [(1, "owner", "clip.add", "a1",
             "open on the harbour", False),
            (2, "agent", "clip.trim", "a2",
             "tighten the opening", False),
            (3, "agent", "caption.set", "a3",
             "caption the bell", False),
            (4, "owner", "clip.delete", "a4",
             "drop the duplicate take", True),
            (5, "agent", "render.export", "a5",
             "verified render", False)]
    out, prev = [], "genesis"
    for seq, actor, verb, args_hash, rationale, \
            confirmed in rows:
        digest = coedit.coedit_op_hash(
            prev, seq, actor, verb, args_hash)
        out.append({
            "seq": seq, "actor": actor, "verb": verb,
            "args_hash": args_hash,
            "rationale": rationale, "undoable": True,
            "confirmed": confirmed,
            "prev_hash": prev, "hash": digest})
        prev = digest
    return out


def registry_hash():
    return hashlib.sha256(json.dumps(
        [{"verb": v["verb"], "domain": v["domain"],
          "destructive": bool(v.get("destructive")),
          "confirm": bool(v.get("confirm"))}
         for v in verbs()],
        sort_keys=True).encode()).hexdigest()[:16]


def bundle(**over):
    data = {"board": {"name": "coedit-demo"},
            "licence": "contract-only",
            "title": "coedit-demo",
            "actors": actors(), "verbs": verbs(),
            "surfaces": [
                {"kind": kind,
                 "registry_hash": registry_hash()}
                for kind in ("timeline", "text",
                             "rest", "mcp")],
            "ops": ops(),
            "clips": [
                {"id": "open", "start_s": 0,
                 "end_s": 4, "source_hash": "s1",
                 "last_op": 2},
                {"id": "bell", "start_s": 4,
                 "end_s": 8, "source_hash": "s2",
                 "last_op": 3},
                {"id": "close", "start_s": 8,
                 "end_s": 12, "source_hash": "s3",
                 "last_op": 1}],
            "duration_s": 12.0, "fps": 24,
            "recording": {"local": True,
                          "consent": True,
                          "hash": "rec1"},
            "exports": [{"id": "film", "kind": "mp4",
                         "hash": "e-mp4", "fps": 24}],
            "verification": {"verified": True,
                             "frames": 288,
                             "hash": "e-mp4"},
            "captions": [
                {"start_s": i * 3, "end_s": i * 3 + 3,
                 "text": text}
                for i, text in enumerate([
                    "The harbour wakes",
                    "The bell rings twice",
                    "We check the log",
                    "The tide turned early"])],
            "probes": [
                {"t_s": 1.5, "expect_clip": "open",
                 "expect_actor": "agent"},
                {"t_s": 10.0, "expect_clip": "close",
                 "expect_actor": "owner"}],
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = coedit.coedit_compile(
            data["title"], data["actors"],
            data["verbs"],
            **coedit._coedit_kwargs(data))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    data = bundle()
    return ((data["title"], data["actors"],
             data["verbs"]),
            coedit._coedit_kwargs(data))


def report_of(data):
    return coedit.coedit_report(
        coedit.coedit_plan(data))


def codes_of(data):
    return {f["code"] for f in coedit.coedit_check(
        coedit.coedit_plan(data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class CoeditCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = coedit.coedit_compile(*args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["actors"], 2)
        self.assertEqual(st["humans"], 1)
        self.assertEqual(st["agents"], 1)
        self.assertEqual(st["verbs"], 5)
        self.assertEqual(st["surfaces"], 4)
        self.assertEqual(st["ops"], 5)
        self.assertEqual(st["ops_by_kind"],
                         {"human": 2, "agent": 3})
        self.assertEqual(st["clips"], 3)
        self.assertEqual(st["registry_hash"],
                         "c7156115564aa777")
        self.assertEqual(st["head_hash"],
                         "e3f5ed40ffd6bb66")
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(out["frames"], 288)
        self.assertTrue(st["ship_ready"])

    def test_op_hash_chain_values(self):
        rows = ops()
        self.assertEqual(
            [r["hash"] for r in rows],
            ["66345df810f4c173", "00d2bc49c25456e6",
             "9df9662b76349cce", "47e25fa0ddabe606",
             "e3f5ed40ffd6bb66"])
        self.assertEqual(rows[0]["prev_hash"],
                         "genesis")

    def test_at_1_5s_state(self):
        args, kwargs = args_kwargs()
        at = coedit.coedit_at(*args, 1.5, **kwargs)
        self.assertEqual(report_sha(at), AT_SHA)
        self.assertEqual(at["frame"], 36)
        self.assertEqual(at["clip"], "open")
        self.assertEqual(at["last_actor"], "agent")
        self.assertEqual(at["last_verb"], "clip.trim")
        self.assertEqual(at["caption"],
                         "The harbour wakes")

    def test_at_close_clip(self):
        args, kwargs = args_kwargs()
        at = coedit.coedit_at(*args, 10.0, **kwargs)
        self.assertEqual(at["clip"], "close")
        self.assertEqual(at["last_actor"], "owner")
        self.assertEqual(at["last_verb"], "clip.add")

    def test_at_pure_and_deterministic(self):
        args, kwargs = args_kwargs()
        self.assertEqual(
            coedit.coedit_at(*args, 1.5, **kwargs),
            coedit.coedit_at(*args, 1.5, **kwargs))
        self.assertEqual(
            coedit.coedit_compile(*args, **kwargs),
            coedit.coedit_compile(*args, **kwargs))

    def test_at_outside_refused(self):
        args, kwargs = args_kwargs()
        for t_s in (-1, 12, 99):
            with self.assertRaises(ValueError):
                coedit.coedit_at(*args, t_s, **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            coedit.coedit_compile("", [], [])
        with self.assertRaises(ValueError):
            coedit.coedit_compile("t", "nope", [])
        with self.assertRaises(ValueError):
            coedit.coedit_compile(
                "t", actors(), verbs(), fps=0)
        with self.assertRaises(ValueError):
            coedit.coedit_compile(
                "t", actors(), verbs(), fps="fast")
        with self.assertRaises(ValueError):
            coedit.coedit_compile(
                "t", actors(), verbs(), duration_s=0)

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            coedit.coedit_svg_text(*args, **kwargs)),
            SVG_SHA)
        self.assertEqual(text_sha(
            coedit.coedit_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            coedit.coedit_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)

    def test_export_contents(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            coedit.coedit_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        csv = coedit.coedit_export_csv_text(
            *args, **kwargs)
        self.assertEqual(text_sha(csv), EXPORT_CSV_SHA)
        self.assertEqual(
            csv.splitlines()[4],
            "4,owner,clip.delete,47e25fa0ddabe606")

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = coedit.coedit_png_bytes(*args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)

    def test_good_report(self):
        report = report_of(bundle())
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["coedit_ready"])
        self.assertTrue(report["coedit_verified"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)

    def test_bad_report(self):
        report = report_of(bundle(
            licence="MIT", captions=[]))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            set(report["by_code"]),
            {"coedit-licence",
             "coedit-caption-coverage"})

    def test_warn_report(self):
        rows = actors()
        rows[0]["label"] = ""
        report = report_of(bundle(actors=rows))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertEqual(report["warnings"], 1)
        self.assertTrue(report["ok"])

    def test_no_human_or_agent_block(self):
        self.assertIn("coedit-no-human", codes_of(
            bundle(actors=actors()[1:])))
        self.assertIn("coedit-no-agent", codes_of(
            bundle(actors=actors()[:1])))

    def test_bad_and_duplicate_actor_block(self):
        rows = actors()
        rows[1]["id"] = "owner"
        self.assertIn("coedit-bad-actor",
                      codes_of(bundle(actors=rows)))
        rows = actors()
        rows[0]["kind"] = "bot"
        self.assertIn("coedit-bad-actor",
                      codes_of(bundle(actors=rows)))

    def test_bad_and_duplicate_verb_block(self):
        rows = verbs()
        rows[1]["verb"] = "clip.trim"
        self.assertIn("coedit-bad-verb",
                      codes_of(bundle(verbs=rows)))
        rows = verbs()
        rows[0]["domain"] = ""
        self.assertIn("coedit-bad-verb",
                      codes_of(bundle(verbs=rows)))

    def test_unconfirmed_verb_block(self):
        rows = verbs()
        rows[3]["confirm"] = False
        self.assertIn("coedit-unconfirmed-verb",
                      codes_of(bundle(verbs=rows)))

    def test_surface_blocks(self):
        data = bundle()
        self.assertIn("coedit-no-timeline", codes_of(
            bundle(surfaces=data["surfaces"][1:])))
        self.assertIn(
            "coedit-no-agent-surface", codes_of(
                bundle(surfaces=data["surfaces"][:1])))
        rows = copy.deepcopy(data["surfaces"])
        rows[0]["kind"] = "voice"
        self.assertIn("coedit-bad-surface",
                      codes_of(bundle(surfaces=rows)))
        rows = copy.deepcopy(data["surfaces"])
        rows[3]["registry_hash"] = "x"
        self.assertIn("coedit-registry-mismatch",
                      codes_of(bundle(surfaces=rows)))

    def test_cli_surface_alternative_ships(self):
        data = bundle()
        rows = [data["surfaces"][0],
                {"kind": "cli",
                 "registry_hash": registry_hash()}]
        report = report_of(bundle(surfaces=rows))
        self.assertEqual(report["errors"], 0)

    def test_bad_op_blocks(self):
        rows = ops()
        rows[4]["seq"] = 6
        self.assertIn("coedit-bad-op",
                      codes_of(bundle(ops=rows)))
        rows = ops()
        rows[4]["actor"] = "ghost"
        self.assertIn("coedit-bad-op",
                      codes_of(bundle(ops=rows)))
        rows = ops()
        rows[4]["verb"] = "clip.fly"
        self.assertIn("coedit-bad-op",
                      codes_of(bundle(ops=rows)))
        rows = ops()
        rows[4]["args_hash"] = ""
        self.assertIn("coedit-bad-op",
                      codes_of(bundle(ops=rows)))

    def test_chain_break_block(self):
        rows = ops()
        rows[2]["hash"] = "0" * 16
        self.assertIn("coedit-chain-break",
                      codes_of(bundle(ops=rows)))
        rows = ops()
        rows[1]["prev_hash"] = "genesis"
        self.assertIn("coedit-chain-break",
                      codes_of(bundle(ops=rows)))

    def test_no_rationale_block(self):
        rows = ops()
        rows[1]["rationale"] = "  "
        self.assertIn("coedit-no-rationale",
                      codes_of(bundle(ops=rows)))

    def test_unsafe_op_block(self):
        rows = ops()
        rows[3]["confirmed"] = False
        self.assertIn("coedit-unsafe-op",
                      codes_of(bundle(ops=rows)))
        rows = ops()
        rows[3]["undoable"] = False
        self.assertIn("coedit-unsafe-op",
                      codes_of(bundle(ops=rows)))

    def test_bad_and_duplicate_clip_block(self):
        data = bundle()
        rows = copy.deepcopy(data["clips"])
        rows[0]["source_hash"] = ""
        self.assertIn("coedit-bad-clip",
                      codes_of(bundle(clips=rows)))
        rows = copy.deepcopy(data["clips"])
        rows[0]["last_op"] = 99
        self.assertIn("coedit-bad-clip",
                      codes_of(bundle(clips=rows)))
        rows = copy.deepcopy(data["clips"])
        rows.append(dict(rows[0]))
        self.assertIn("coedit-bad-clip",
                      codes_of(bundle(clips=rows)))

    def test_tiling_gap_block(self):
        data = bundle()
        rows = copy.deepcopy(data["clips"])
        rows[1]["start_s"] = 4.5
        self.assertIn("coedit-tiling",
                      codes_of(bundle(clips=rows)))

    def test_bad_recording_block(self):
        for over in ({"local": False},
                     {"consent": False},
                     {"hash": ""}):
            recording = {"local": True,
                         "consent": True,
                         "hash": "rec1"}
            recording.update(over)
            self.assertIn(
                "coedit-bad-recording", codes_of(
                    bundle(recording=recording)))

    def test_recording_optional_ships(self):
        report = report_of(bundle(recording=None))
        self.assertEqual(report["errors"], 0)

    def test_bad_export_block(self):
        data = bundle()
        rows = copy.deepcopy(data["exports"])
        rows[0]["fps"] = 30
        self.assertIn("coedit-bad-export",
                      codes_of(bundle(exports=rows)))
        rows = copy.deepcopy(data["exports"])
        rows[0]["kind"] = "webm"
        self.assertIn("coedit-bad-export",
                      codes_of(bundle(exports=rows)))
        self.assertIn("coedit-bad-export",
                      codes_of(bundle(exports=[])))

    def test_unverified_render_block(self):
        for over in ({"frames": 287},
                     {"hash": "other"},
                     {"verified": False}):
            verification = {"verified": True,
                            "frames": 288,
                            "hash": "e-mp4"}
            verification.update(over)
            self.assertIn(
                "coedit-unverified-render", codes_of(
                    bundle(verification=verification)))
        self.assertIn("coedit-unverified-render",
                      codes_of(bundle(
                          verification=None)))

    def test_big_caption_block(self):
        caps = [{"start_s": 0, "end_s": 12,
                 "text": "x" * 43}]
        self.assertIn("coedit-big-caption",
                      codes_of(bundle(captions=caps)))
        caps = [{"start_s": 0, "end_s": 12,
                 "text": "x" * 42}]
        self.assertNotIn(
            "coedit-big-caption",
            codes_of(bundle(captions=caps)))

    def test_caption_outside_block(self):
        caps = [{"start_s": 0, "end_s": 13,
                 "text": "too long"}]
        self.assertIn("coedit-caption-outside",
                      codes_of(bundle(captions=caps)))

    def test_fast_caption_warns_alone(self):
        data = bundle()
        caps = copy.deepcopy(data["captions"])
        caps[0]["end_s"] = 0.5
        caps[0]["text"] = "The harbour wakes now"
        codes = codes_of(bundle(captions=caps))
        self.assertIn("coedit-fast-caption", codes)
        self.assertNotIn("coedit-caption-coverage",
                         codes)

    def test_probe_mismatch_and_unknown_block(self):
        probes = [{"t_s": 1.5, "expect_clip": "close",
                   "expect_actor": "agent"},
                  {"t_s": 99.0, "expect_clip": "open"}]
        codes = codes_of(bundle(probes=probes))
        self.assertIn("coedit-probe-mismatch", codes)
        self.assertIn("coedit-probe-unknown", codes)

    def test_board_and_status_block(self):
        self.assertIn("coedit-board-undeclared",
                      codes_of(bundle(board={})))
        self.assertIn("coedit-status-unknown",
                      codes_of(bundle(status="weird")))
        self.assertIn("coedit-output-failed",
                      codes_of(bundle(status="failed")))

    def test_licence_and_invalid_block(self):
        self.assertIn("coedit-licence",
                      codes_of(bundle(licence="MIT")))
        self.assertIn("coedit-invalid-input",
                      codes_of(bundle(actors="no")))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn("coedit-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        rows = actors()
        rows[0]["label"] = ""
        data = bundle(actors=rows, accepted=[
            {"code": "coedit-unlabelled",
             "reason": "label in credits"}])
        report = report_of(data)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        cov = coedit.coedit_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(
            cov["guarantees"],
            ["declared", "registry", "oplog",
             "clips", "recording", "render",
             "totals"])

    def test_text_and_check(self):
        plan = coedit.coedit_plan(bundle())
        self.assertTrue(coedit.coedit_check(plan)["ok"])
        self.assertIn("SHIPS", coedit.coedit_text(plan))

    def test_handler_measure_and_declared(self):
        handler = coedit.HANDLERS["film.coedit"]
        data = bundle()
        del data["rendered"]
        measured = handler(data)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["coedit_ready"])
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = coedit.HANDLERS["film.coedit"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})

    def test_demo_file_hash(self):
        with open("examples/coedit_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 326)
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
            report_sha(demo["coedit_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["coedit_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["coedit_failure"]),
            BAD_SHA)


class CoeditRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.coedit", coedit.HANDLERS)
        self.assertIn("film.coedit", coedit.INFO)
        if "film.coedit" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 349)
            plan_dict = core.plan(
                "تحرير مشترك إنسان وكيل سجل أفعال "
                "سجل عمليات سلسلة بصمات coedit "
                "shellx-cut")
            ids = [s["id"] for s in plan_dict["steps"]]
            self.assertIn("film.coedit", ids)


class CoeditExtraTests(unittest.TestCase):
    def test_no_probes(self):
        args, kwargs = args_kwargs()
        kwargs["probes"] = []
        out = coedit.coedit_compile(*args, **kwargs)
        self.assertEqual(len(out["probes"]), 0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        rows = actors()
        snapshot = copy.deepcopy(rows)
        coedit.coedit_compile(
            "coedit-demo", rows, verbs(),
            **coedit._coedit_kwargs(bundle()))
        self.assertEqual(rows, snapshot)

    def test_probe_clips(self):
        args, kwargs = args_kwargs()
        out = coedit.coedit_compile(*args, **kwargs)
        self.assertTrue(all(r["passed"]
                            for r in out["probes"]))

    def test_duration_derived_from_clips(self):
        args, kwargs = args_kwargs()
        kwargs["duration_s"] = None
        out = coedit.coedit_compile(*args, **kwargs)
        self.assertEqual(out["duration_s"], 12.0)
        self.assertTrue(out["stats"]["ship_ready"])


if __name__ == "__main__":
    unittest.main()
