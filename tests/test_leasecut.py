"""اختبارات بوابة film.leasecut (عقدة التحرير).

مقطع إثبات القلم الحي نفسه (leasecut-demo:
4 مقاطع تبلط 12 ثانية، 3 عقود بتوليين
agent-1 ثم human-1 ثم agent-1، 5 مقترحات
منها 3 مثبتة بإصدارات 2 و3 و4 وواحد مقترح
وواحد مرفوض، 4 معاينات مبصومة، 3 أدلة إطارات
ناجحة، تعليقات تغطية 100%، مجسّات 3/3)؛ حقائق
الإثبات معاد إنتاجها: عند 1.5 ثانية إطار 36
ومقطع open وعقدة L1 بحامل agent-1 وتعليق
The harbour wakes، جاهز للشحن. التجميع
8271f5ab… والجيدة 5fac7c1c… والسيئة
3590c96d… (رخصة MIT وتعليقات فارغة، خطآن)
والتحذيرية b9528ecd… (مقطع open بلا وسم)
وat ‏1.5s ‏13ba78a6… وSVG ‏5f5e371a…
والفصول 24b537b7… والبيان 489887ec… وتصدير
JSON ‏1c914873… وCSV ‏8f7d6d3b… كلها مطابقة
حرفيًا لملفات إثبات القلم المنشورة، وكذلك
demo.json ‏24b3ffd3… وreport.json ‏d270a8c6…
عند إعادة توليدهما بنفس التنسيق. ورقة PNG هنا
a2b0a91e… (1100×420) بينما ورقة القلم
المنشورة aca93ca4… (1100×636) لأن هيكل ديمو
القلم يضيف ذيل ضمانات تحت الشريط؛ بكسلات
الشريط العلوي 1100×420 متطابقة تمامًا مع
ورقتنا، موثّق بصدق ولا يُدّعى تطابق الملفين.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, leasecut

GOOD_SHA = ("5fac7c1c55c916349a93d162e8a4c2cd1469"
            "2451e53c8b8fe8fbe408f4f638e0")
BAD_SHA = ("3590c96d9010355da39f13b6946d458502455"
           "62d598257321ce38dd02c5aa552")
WARN_SHA = ("b9528ecdde0ed1e287ca26cd81cb5cc29c206"
            "4cd270d05ca25a2d2657d946f74")
COMPILE_SHA = ("8271f5abde7213a46b2b8fe886f30bd87e"
               "47d197f29b8ae996e74ca610f5d8cc")
AT_SHA = ("13ba78a6f90213ee8714a0a5843f8c59bbeb6a"
          "a61523b38fea77bc030c0602af")
SVG_SHA = ("5f5e371a6ca90de5f7549a34e95fac71a64607"
           "9555aa6d3aec7941e7a203739f")
CHAPTERS_SHA = ("24b537b740e55ec419e530a23375184ca"
                "7529bf8f721b471b0cbc54a2b1b8673")
MANIFEST_SHA = ("489887ec199c47ac3ea3c32b76f3d8957"
                "26f8fb6d3cb9d5af1a6588d65c53149")
EXPORT_JSON_SHA = ("1c914873bacaf628341156048a8566d"
                   "7a722b5596c6d790a36b1befa277542fc")
EXPORT_CSV_SHA = ("8f7d6d3bc0858903842582a74969474e"
                  "f9e25262ab4cbddae60e303d00ca03e0")
PNG_SHA = ("a2b0a91e700326f0a5e2a7ec0fe9f0797aa789"
           "c07b0c147da071827418691028")


def clips():
    return [
        {"id": "open", "track": "video",
         "start_s": 0, "end_s": 3,
         "label": "Harbour opening"},
        {"id": "bell", "track": "video",
         "start_s": 3, "end_s": 7,
         "label": "Bell rings"},
        {"id": "log", "track": "audio",
         "start_s": 7, "end_s": 10,
         "label": "Log check"},
        {"id": "tide", "track": "adjustment",
         "start_s": 10, "end_s": 12,
         "label": "Tide grade"}]


def leases():
    return [
        {"id": "L1", "holder": "agent-1",
         "holder_kind": "agent", "acquired_s": 0,
         "expires_s": 5, "taken_over_by": "human-1",
         "taken_over_at_s": 5,
         "history_available": False},
        {"id": "L2", "holder": "human-1",
         "holder_kind": "human", "acquired_s": 5,
         "expires_s": 9, "taken_over_by": "agent-1",
         "taken_over_at_s": 9,
         "history_available": False},
        {"id": "L3", "holder": "agent-1",
         "holder_kind": "agent", "acquired_s": 9,
         "expires_s": 12, "history_available": True}]


def proposals():
    return [
        {"id": "p1", "lease_id": "L1", "kind": "trim",
         "at_s": 1.0, "status": "committed",
         "approved": True, "base_version": 1,
         "version": 2, "affected_clip_ids": ["open"]},
        {"id": "p2", "lease_id": "L2",
         "kind": "caption", "at_s": 6.0,
         "status": "committed", "approved": True,
         "base_version": 2, "version": 3,
         "affected_clip_ids": ["bell"]},
        {"id": "p3", "lease_id": "L3", "kind": "grade",
         "at_s": 10.0, "status": "committed",
         "approved": True, "base_version": 3,
         "version": 4, "affected_clip_ids": ["tide"]},
        {"id": "p4", "lease_id": "L3", "kind": "move",
         "at_s": 10.5, "status": "proposed",
         "approved": False, "base_version": 4,
         "affected_clip_ids": ["log"]},
        {"id": "p5", "lease_id": "L2", "kind": "cut",
         "at_s": 7.0, "status": "rejected",
         "approved": False, "base_version": 2,
         "affected_clip_ids": ["log"]}]


def previews():
    return [{"proposal_id": p["id"],
             "affected_clip_ids":
                 p["affected_clip_ids"],
             "summary": "preview %s" % p["id"],
             "hash": leasecut.leasecut_preview_hash(
                 p["id"], p["kind"],
                 p["affected_clip_ids"],
                 p["base_version"])}
            for p in proposals() if p["id"] != "p5"]


def bundle(**over):
    data = {"board": {"name": "leasecut-demo"},
            "licence": "contract-only",
            "title": "leasecut-demo",
            "clips": clips(), "leases": leases(),
            "proposals": proposals(),
            "previews": previews(),
            "evidence": [
                {"proposal_id": "p1",
                 "frame_t_s": 1.5,
                 "image_hash": "img1",
                 "verdict": "pass"},
                {"proposal_id": "p2",
                 "frame_t_s": 5.5,
                 "image_hash": "img2",
                 "verdict": "pass"},
                {"proposal_id": "p3",
                 "frame_t_s": 11.0,
                 "image_hash": "img3",
                 "verdict": "pass"}],
            "exports": [{"kind": "mp4",
                         "hash": "e-mp4", "fps": 24}],
            "verification": {"verified": True,
                             "frames": 288,
                             "hash": "e-mp4"},
            "captions": [
                {"start_s": i * 3.0,
                 "end_s": i * 3.0 + 3.0, "text": t}
                for i, t in enumerate([
                    "The harbour wakes",
                    "The bell rings twice",
                    "We check the log",
                    "The tide turned early"])],
            "probes": [
                {"t_s": 1.5, "expect_clip": "open",
                 "expect_lease_holder": "agent-1"},
                {"t_s": 6.5, "expect_clip": "bell",
                 "expect_lease_holder": "human-1"},
                {"t_s": 11.0, "expect_clip": "tide",
                 "expect_lease_holder": "agent-1"}],
            "duration_s": 12.0, "fps": 24,
            "initial_version": 1,
            "current_version": 4,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = leasecut.leasecut_compile(
            data["title"], data["clips"],
            data["leases"],
            **leasecut._leasecut_kwargs(data))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    data = bundle()
    return ((data["title"], data["clips"],
             data["leases"]),
            leasecut._leasecut_kwargs(data))


def report_of(data):
    return leasecut.leasecut_report(
        leasecut.leasecut_plan(data))


def codes_of(data):
    return {f["code"] for f in
            leasecut.leasecut_check(
                leasecut.leasecut_plan(
                    data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class LeasecutCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = leasecut.leasecut_compile(*args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["clips"], 4)
        self.assertEqual(st["leases"], 3)
        self.assertEqual(st["takeovers"], 2)
        self.assertEqual(st["current_holder"],
                         "agent-1")
        self.assertEqual(st["proposals"], 5)
        self.assertEqual(
            st["proposals_by_status"]["committed"], 3)
        self.assertEqual(st["previews"], 4)
        self.assertEqual(st["evidence"], 3)
        self.assertEqual(st["current_version"], 4)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(out["frames"], 288)
        self.assertTrue(st["ship_ready"])

    def test_at_1_5s_state(self):
        args, kwargs = args_kwargs()
        at = leasecut.leasecut_at(*args, 1.5, **kwargs)
        self.assertEqual(report_sha(at), AT_SHA)
        self.assertEqual(at["frame"], 36)
        self.assertEqual(at["clip"], "open")
        self.assertEqual(at["lease"], "L1")
        self.assertEqual(at["lease_holder"], "agent-1")
        self.assertEqual(at["holder_kind"], "agent")
        self.assertEqual(at["caption"],
                         "The harbour wakes")

    def test_at_after_takeover(self):
        args, kwargs = args_kwargs()
        at = leasecut.leasecut_at(*args, 6.5, **kwargs)
        self.assertEqual(at["clip"], "bell")
        self.assertEqual(at["lease_holder"], "human-1")
        self.assertEqual(at["holder_kind"], "human")

    def test_at_pure_and_deterministic(self):
        args, kwargs = args_kwargs()
        self.assertEqual(
            leasecut.leasecut_at(*args, 1.5, **kwargs),
            leasecut.leasecut_at(*args, 1.5, **kwargs))
        self.assertEqual(
            leasecut.leasecut_compile(*args, **kwargs),
            leasecut.leasecut_compile(*args, **kwargs))

    def test_at_outside_refused(self):
        args, kwargs = args_kwargs()
        for t_s in (-1, 12, 99):
            with self.assertRaises(ValueError):
                leasecut.leasecut_at(*args, t_s,
                                     **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            leasecut.leasecut_compile("", [], [])
        with self.assertRaises(ValueError):
            leasecut.leasecut_compile("t", "nope", [])
        with self.assertRaises(ValueError):
            leasecut.leasecut_compile(
                "t", clips(), leases(), fps="fast")
        with self.assertRaises(ValueError):
            leasecut.leasecut_compile(
                "t", clips(), leases(), fps=0)
        with self.assertRaises(ValueError):
            leasecut.leasecut_compile(
                "t", [], leases())

    def test_preview_hash_recomputes(self):
        self.assertEqual(
            leasecut.leasecut_preview_hash(
                "p1", "trim", ["open"], 1),
            "6e62ef9774a83308")
        self.assertEqual(
            leasecut.leasecut_preview_hash(
                "p1", "trim", ["open"], 1),
            previews()[0]["hash"])

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            leasecut.leasecut_svg_text(*args, **kwargs)),
            SVG_SHA)
        self.assertEqual(text_sha(
            leasecut.leasecut_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            leasecut.leasecut_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)

    def test_export_contents(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            leasecut.leasecut_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        csv = leasecut.leasecut_export_csv_text(
            *args, **kwargs)
        self.assertEqual(text_sha(csv), EXPORT_CSV_SHA)
        self.assertEqual(csv.splitlines()[1],
                         "p1,trim,committed,1,2,L1")
        self.assertEqual(csv.splitlines()[5],
                         "p5,cut,rejected,2,None,L2")

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = leasecut.leasecut_png_bytes(*args,
                                          **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)

    def test_good_report(self):
        report = report_of(bundle())
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["leasecut_ready"])
        self.assertTrue(report["leasecut_verified"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)

    def test_bad_report(self):
        report = report_of(bundle(licence="MIT",
                                  captions=[]))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            set(report["by_code"]),
            {"leasecut-licence",
             "leasecut-caption-coverage"})

    def test_warn_report(self):
        rows = clips()
        rows[0]["label"] = ""
        report = report_of(bundle(clips=rows))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertEqual(report["warnings"], 1)
        self.assertTrue(report["ok"])

    def test_tiling_gap_block(self):
        rows = clips()
        rows[1]["start_s"] = 3.5
        self.assertIn("leasecut-tiling",
                      codes_of(bundle(clips=rows)))

    def test_bad_and_duplicate_clip_block(self):
        rows = clips()
        rows[1]["track"] = "hologram"
        self.assertIn("leasecut-bad-clip",
                      codes_of(bundle(clips=rows)))
        rows = clips()
        rows[1]["id"] = "open"
        self.assertIn("leasecut-bad-clip",
                      codes_of(bundle(clips=rows)))

    def test_lease_overlap_block(self):
        rows = leases()
        rows[1]["acquired_s"] = 4
        self.assertIn("leasecut-lease-overlap",
                      codes_of(bundle(leases=rows)))

    def test_bad_takeover_block(self):
        rows = leases()
        rows[0]["taken_over_by"] = "agent-9"
        self.assertIn("leasecut-bad-takeover",
                      codes_of(bundle(leases=rows)))
        rows = leases()
        rows[0]["taken_over_at_s"] = 4
        self.assertIn("leasecut-bad-takeover",
                      codes_of(bundle(leases=rows)))

    def test_bad_history_block(self):
        rows = leases()
        rows[0]["history_available"] = True
        self.assertIn("leasecut-bad-history",
                      codes_of(bundle(leases=rows)))
        rows = leases()
        rows[2]["history_available"] = False
        self.assertIn("leasecut-bad-history",
                      codes_of(bundle(leases=rows)))

    def test_bad_and_duplicate_lease_block(self):
        rows = leases()
        rows[1]["holder_kind"] = "robot"
        self.assertIn("leasecut-bad-lease",
                      codes_of(bundle(leases=rows)))
        rows = leases()
        rows[1]["id"] = "L1"
        self.assertIn("leasecut-bad-lease",
                      codes_of(bundle(leases=rows)))

    def test_stale_lease_proposal_block(self):
        rows = proposals()
        rows[0]["lease_id"] = "L2"
        self.assertIn("leasecut-stale-lease",
                      codes_of(bundle(proposals=rows)))
        rows = proposals()
        rows[0]["at_s"] = 6.0
        self.assertIn("leasecut-stale-lease",
                      codes_of(bundle(proposals=rows)))

    def test_bad_and_duplicate_proposal_block(self):
        rows = proposals()
        rows[0]["affected_clip_ids"] = ["ghost"]
        self.assertIn("leasecut-bad-proposal",
                      codes_of(bundle(proposals=rows)))
        rows = proposals()
        rows[1]["id"] = "p1"
        self.assertIn("leasecut-bad-proposal",
                      codes_of(bundle(proposals=rows)))
        rows = proposals()
        rows[0]["kind"] = "explode"
        self.assertIn("leasecut-bad-proposal",
                      codes_of(bundle(proposals=rows)))

    def test_unapproved_commit_block(self):
        rows = proposals()
        rows[0]["approved"] = False
        self.assertIn("leasecut-bad-commit",
                      codes_of(bundle(proposals=rows)))

    def test_rejected_with_version_block(self):
        rows = proposals()
        rows[4]["version"] = 5
        self.assertIn("leasecut-bad-commit",
                      codes_of(bundle(proposals=rows)))

    def test_version_sequence_block(self):
        rows = proposals()
        rows[1]["version"] = 9
        self.assertIn("leasecut-bad-version",
                      codes_of(bundle(proposals=rows)))
        self.assertIn(
            "leasecut-bad-version",
            codes_of(bundle(current_version=7)))

    def test_stale_approved_proposal_block(self):
        rows = proposals()
        rows[3]["status"] = "approved"
        rows[3]["base_version"] = 2
        codes = codes_of(bundle(
            proposals=rows,
            previews=previews()[:3] + [{
                "proposal_id": "p4",
                "affected_clip_ids": ["log"],
                "summary": "preview p4",
                "hash": leasecut
                .leasecut_preview_hash(
                    "p4", "move", ["log"], 2)}]))
        self.assertIn("leasecut-stale-proposal", codes)

    def test_bad_preview_block(self):
        rows = previews()
        rows[0]["hash"] = "deadbeefdeadbeef"
        self.assertIn("leasecut-bad-preview",
                      codes_of(bundle(previews=rows)))
        rows = previews()
        rows[0]["affected_clip_ids"] = ["bell"]
        self.assertIn("leasecut-bad-preview",
                      codes_of(bundle(previews=rows)))

    def test_missing_preview_block(self):
        self.assertIn(
            "leasecut-missing-preview",
            codes_of(bundle(previews=previews()[1:])))

    def test_bad_evidence_block(self):
        data = bundle()
        rows = copy.deepcopy(data["evidence"])
        rows[0]["frame_t_s"] = 11.0
        self.assertIn("leasecut-bad-evidence",
                      codes_of(bundle(evidence=rows)))
        rows = copy.deepcopy(data["evidence"])
        rows[0]["verdict"] = "fail"
        self.assertIn("leasecut-bad-evidence",
                      codes_of(bundle(evidence=rows)))
        rows = copy.deepcopy(data["evidence"])
        rows[0]["image_hash"] = ""
        self.assertIn("leasecut-bad-evidence",
                      codes_of(bundle(evidence=rows)))

    def test_missing_evidence_block(self):
        data = bundle()
        self.assertIn(
            "leasecut-missing-evidence",
            codes_of(bundle(
                evidence=data["evidence"][1:])))

    def test_export_and_verification_block(self):
        self.assertIn(
            "leasecut-missing-mp4",
            codes_of(bundle(exports=[])))
        self.assertIn(
            "leasecut-bad-export",
            codes_of(bundle(exports=[
                {"kind": "mp4", "hash": "e-mp4",
                 "fps": 30}])))
        self.assertIn(
            "leasecut-unverified",
            codes_of(bundle(verification={
                "verified": True, "frames": 287,
                "hash": "e-mp4"})))
        self.assertIn(
            "leasecut-unverified",
            codes_of(bundle(verification=None)))

    def test_probe_mismatch_and_unknown_block(self):
        probes = [
            {"t_s": 1.5, "expect_clip": "tide",
             "expect_lease_holder": "agent-1"},
            {"t_s": 99.0, "expect_clip": "open"}]
        codes = codes_of(bundle(probes=probes))
        self.assertIn("leasecut-probe-mismatch", codes)
        self.assertIn("leasecut-probe-unknown", codes)

    def test_big_and_outside_caption_block(self):
        caps = [{"start_s": 0, "end_s": 12,
                 "text": "x" * 60}]
        self.assertIn("leasecut-big-caption",
                      codes_of(bundle(captions=caps)))
        caps = [{"start_s": 0, "end_s": 30,
                 "text": "too far"}]
        self.assertIn("leasecut-caption-outside",
                      codes_of(bundle(captions=caps)))

    def test_fast_caption_warns_alone(self):
        data = bundle()
        caps = copy.deepcopy(data["captions"])
        caps[0]["end_s"] = 0.5
        codes = codes_of(bundle(captions=caps))
        self.assertIn("leasecut-fast-caption", codes)
        self.assertNotIn("leasecut-caption-coverage",
                         codes)

    def test_board_and_status_block(self):
        self.assertIn("leasecut-board-undeclared",
                      codes_of(bundle(board={})))
        self.assertIn("leasecut-status-unknown",
                      codes_of(bundle(status="weird")))
        self.assertIn("leasecut-output-failed",
                      codes_of(bundle(status="failed")))

    def test_licence_and_invalid_block(self):
        self.assertIn("leasecut-licence",
                      codes_of(bundle(licence="MIT")))
        self.assertIn("leasecut-invalid-input",
                      codes_of(bundle(clips="no")))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn("leasecut-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        rows = clips()
        rows[0]["label"] = ""
        data = bundle(clips=rows, accepted=[
            {"code": "leasecut-unlabelled",
             "reason": "label in credits"}])
        report = report_of(data)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        cov = leasecut.leasecut_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(
            cov["guarantees"],
            ["declared", "timeline", "leases",
             "proposals", "preview", "evidence",
             "ship"])

    def test_text_and_check(self):
        plan = leasecut.leasecut_plan(bundle())
        self.assertTrue(
            leasecut.leasecut_check(plan)["ok"])
        self.assertIn("SHIPS",
                      leasecut.leasecut_text(plan))

    def test_handler_measure_and_declared(self):
        handler = leasecut.HANDLERS["film.leasecut"]
        data = bundle()
        del data["rendered"]
        measured = handler(data)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["leasecut_ready"])
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = leasecut.HANDLERS["film.leasecut"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})

    def test_demo_file_hash(self):
        with open("examples/leasecut_demo.json",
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
            report_sha(demo["leasecut_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["leasecut_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["leasecut_failure"]),
            BAD_SHA)


class LeasecutRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.leasecut",
                      leasecut.HANDLERS)
        self.assertIn("film.leasecut", leasecut.INFO)
        if "film.leasecut" in core.HANDLERS:
            plan_dict = core.plan(
                "عقدة تحرير تولي مقترحات معاينة أمر "
                "دليل إطار leasecut CutVoke")
            ids = [s["id"] for s in plan_dict["steps"]]
            self.assertIn("film.leasecut", ids)


class LeasecutExtraTests(unittest.TestCase):
    def test_no_probes(self):
        args, kwargs = args_kwargs()
        kwargs["probes"] = []
        out = leasecut.leasecut_compile(*args, **kwargs)
        self.assertEqual(len(out["probes"]), 0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        rows = clips()
        snapshot = copy.deepcopy(rows)
        leasecut.leasecut_compile(
            "leasecut-demo", rows, leases(),
            **leasecut._leasecut_kwargs(bundle()))
        self.assertEqual(rows, snapshot)

    def test_probe_states(self):
        args, kwargs = args_kwargs()
        out = leasecut.leasecut_compile(*args, **kwargs)
        self.assertTrue(all(r["passed"]
                            for r in out["probes"]))

    def test_duration_derived_from_clips(self):
        args, kwargs = args_kwargs()
        kwargs["duration_s"] = None
        out = leasecut.leasecut_compile(*args, **kwargs)
        self.assertEqual(out["duration_s"], 12.0)
        self.assertTrue(out["stats"]["ship_ready"])


if __name__ == "__main__":
    unittest.main()
