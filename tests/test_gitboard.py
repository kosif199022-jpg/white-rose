"""اختبارات بوابة film.gitboard (لوحة Git، run147).

لقطات ومحاولات وتعليقات إثبات القلم الحي نفسها
(board-demo: 3 لقطات، 6 محاولات، 12 ثانية عند
24fps)؛ حقائق الإثبات معاد إنتاجها: 288 إطارًا،
مطبوعة 3، جاهزة للطباعة، تكلفة مطبوع 31.0 وكلي
46.0 ومتوسط مطبوع 0.916667، تغطية تعليقات
100%، at(5) لقطة s2 ومطبوعة t3. التجميع
19d03d62… والجيدة b6f83e07… والسيئة
c24a544b… (رخصة MIT وتعليقات فارغة، خطآن)
والتحذيرية a87db478… (لقطات بلا عناوين) وat(5)
0fbfb8b9… وSVG 63cce561… والفصول 0dc2499a…
والبيان 608433d6… وسجل JSON ‏7ecd91a4…
وCSV ‏f7a22382… كلها مطابقة للقلم. PNG الخام
170a6194… وورقة القلم المنشورة مركّبة
0a253671….
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, gitboard

GOOD_SHA = ("b6f83e0754208faaa60daf4fbd7c5de93dbd67a6d"
            "92555c67da5a299a30a01be")
BAD_SHA = ("c24a544be90115b73c2db130a4083cce90ce64404"
           "de07d6fac6ab6e5907a33e3")
WARN_SHA = ("a87db4781e27348b50d842d7ba29ced32f1b4e8b"
            "173e250c1bab9e7859b6536b")
COMPILE_SHA = ("19d03d6210540776a070362d947f6ce68f111a"
               "266f7a27769e6f3fd6909c6a4a")
AT_SHA = ("0fbfb8b9f3bd5b948a363e7ea118ef7b727c27066"
          "4f7002823a759e9e0f94bf3")
SVG_SHA = ("63cce56144b35b1e63e49c4e3758d80a8ce35dc20"
           "b324165c2bd12810dcacc6f")
CHAPTERS_SHA = ("0dc2499a20fcf1dea8e9c53ea0051ae01acf"
                "2e6757e3ec683f0408be5ecb4976")
MANIFEST_SHA = ("608433d6cdd95b2097338fa24855f707c26f1"
                "fc5310de360519094e9a137f2d7")
LEDGER_JSON_SHA = ("7ecd91a4704d4122f669f40ae2081f2a59"
                   "f0cd9bcb588e106c6802a09435f5e5")
LEDGER_CSV_SHA = ("f7a22382089830c98b7c0a85dcda8acf2a1"
                  "e9fd931153d3b9cb775c5b6a2154d")
PNG_SHA = ("170a61947a7e7e00ac1d3cdd4c8133763deae5488"
           "b82c6e4710f228753c855fe")


def shots():
    return [
        {"id": "s1", "label": "opening",
         "start_s": 0, "end_s": 4},
        {"id": "s2", "label": "crossing",
         "start_s": 4, "end_s": 8},
        {"id": "s3", "label": "arrival",
         "start_s": 8, "end_s": 12}]


def takes():
    return [
        {"id": "t1", "label": "s1 hero", "shot": "s1",
         "branch": "cell/s1/take-1", "score": 0.92,
         "continuity": 0.95, "status": "printed",
         "cost": 10},
        {"id": "t2", "label": "s1 alt", "shot": "s1",
         "branch": "cell/s1/take-2", "score": 0.8,
         "continuity": True, "status": "candidate",
         "cost": 6},
        {"id": "t3", "label": "s2 hero", "shot": "s2",
         "branch": "cell/s2/take-1", "score": 0.88,
         "continuity": 0.9, "status": "printed",
         "cost": 12},
        {"id": "t4", "label": "s2 alt", "shot": "s2",
         "branch": "cell/s2/take-2", "score": 0.75,
         "continuity": 0.8, "status": "candidate",
         "cost": 5},
        {"id": "t5", "label": "s3 hero", "shot": "s3",
         "branch": "cell/s3/take-1", "score": 0.95,
         "continuity": True, "status": "printed",
         "cost": 9},
        {"id": "t6", "label": "s3 alt", "shot": "s3",
         "branch": "cell/s3/take-2", "score": 0.7,
         "continuity": 0.6, "status": "candidate",
         "cost": 4}]


def captions():
    return [{"start_s": 0, "end_s": 6,
             "text": "hero crosses the quiet square"},
            {"start_s": 6, "end_s": 12,
             "text": "lantern light follows them home"}]


def bundle(**over):
    data = {"board": {"name": "board-demo"},
            "licence": "contract-only",
            "title": "board-demo",
            "shots": shots(), "takes": takes(),
            "duration_s": 12.0, "fps": 24,
            "captions": captions(),
            "min_score": 0.5, "min_continuity": 0.5,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = gitboard.gitboard_compile(
            data["title"], data["shots"], data["takes"],
            data["duration_s"], fps=data["fps"],
            captions=data["captions"],
            min_score=data["min_score"],
            min_continuity=data["min_continuity"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    return (("board-demo", shots(), takes(), 12.0),
            {"fps": 24, "captions": captions(),
             "min_score": 0.5, "min_continuity": 0.5})


def report_of(data):
    return gitboard.gitboard_report(
        gitboard.gitboard_plan(data))


def codes_of(data):
    return {f["code"] for f in
            gitboard.gitboard_check(
                gitboard.gitboard_plan(data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class GitboardCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = gitboard.gitboard_compile(*args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["shots"], 3)
        self.assertEqual(st["takes"], 6)
        self.assertEqual(st["total_frames"], 288)
        self.assertEqual(st["printed"], 3)
        self.assertEqual(st["candidates"], 3)
        self.assertTrue(st["print_ready"])
        self.assertEqual(st["printed_cost"], 31.0)
        self.assertEqual(st["total_cost"], 46.0)
        self.assertEqual(st["mean_printed_score"],
                         0.916667)
        self.assertEqual(st["caption_coverage"], 1.0)

    def test_board_and_ledger_rows(self):
        args, kwargs = args_kwargs()
        out = gitboard.gitboard_compile(*args, **kwargs)
        self.assertEqual(
            [r["printed_take"] for r in out["board"]],
            ["t1", "t3", "t5"])
        self.assertEqual(
            [r["best_take"] for r in out["board"]],
            ["t1", "t3", "t5"])
        self.assertEqual(
            [j["state"] for j in out["ledger"]],
            ["printed", "open"] * 3)
        self.assertEqual(out["ledger"][0]["job"],
                         "JOB-001")
        self.assertTrue(out["ledger"][0]["is_best"])

    def test_at_lookup(self):
        args, kwargs = args_kwargs()
        out = gitboard.gitboard_at(*args, 5.0, **kwargs)
        self.assertEqual(report_sha(out), AT_SHA)
        self.assertEqual(out["shot"], "s2")
        self.assertEqual(out["printed_take"], "t3")
        self.assertEqual(out["frame"], 120)
        self.assertEqual(out["candidates"], ["t3", "t4"])

    def test_at_range(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            gitboard.gitboard_at(*args, 12.5, **kwargs)
        with self.assertRaises(ValueError):
            gitboard.gitboard_at(*args, -1, **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            gitboard.gitboard_compile(
                "", shots(), takes(), 12.0)
        with self.assertRaises(ValueError):
            gitboard.gitboard_compile(
                "x", shots(), takes(), 0)
        with self.assertRaises(ValueError):
            gitboard.gitboard_compile(
                "x", shots(), takes(), 12.0, fps=0)
        with self.assertRaises(ValueError):
            gitboard.gitboard_compile(
                "x", "nope", takes(), 12.0)
        with self.assertRaises(ValueError):
            gitboard.gitboard_compile(
                "x", shots(),
                [{"id": "a", "score": "high"}], 12.0)
        with self.assertRaises(ValueError):
            gitboard.gitboard_compile(
                "x", shots(), takes(), 12.0,
                min_score=1.5)
        with self.assertRaises(ValueError):
            gitboard.gitboard_compile(
                "x", shots(), takes(), 12.0,
                captions=[{"start_s": 2, "end_s": 1,
                           "text": "bad"}])

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            gitboard.gitboard_svg_text(*args, **kwargs)),
            SVG_SHA)
        self.assertEqual(text_sha(
            gitboard.gitboard_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            gitboard.gitboard_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)

    def test_ledger_contents(self):
        args, kwargs = args_kwargs()
        sheet = gitboard.gitboard_ledger_json_text(
            *args, **kwargs)
        self.assertEqual(text_sha(sheet), LEDGER_JSON_SHA)
        payload = json.loads(sheet)
        self.assertTrue(payload["print_ready"])
        self.assertEqual(len(payload["ledger"]), 6)
        csv_text = gitboard.gitboard_ledger_csv_text(
            *args, **kwargs)
        self.assertEqual(text_sha(csv_text),
                         LEDGER_CSV_SHA)
        self.assertTrue(csv_text.splitlines()[1].startswith(
            "JOB-001,t1,s1,cell/s1/take-1,printed"))

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = gitboard.gitboard_png_bytes(*args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class GitboardGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertTrue(report["ok"])
        self.assertTrue(report["gitboard_ready"])
        self.assertEqual(report_sha(report), GOOD_SHA)

    def test_bad_report(self):
        report = report_of(bundle(licence="MIT",
                                  captions=[]))
        self.assertFalse(report["ok"])
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            set(report["by_code"]),
            {"gitboard-licence",
             "gitboard-caption-coverage"})
        self.assertEqual(report_sha(report), BAD_SHA)

    def test_warn_report(self):
        rows = shots()
        for row in rows:
            row["label"] = ""
        report = report_of(bundle(shots=rows))
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report_sha(report), WARN_SHA)

    def test_double_print_blocks(self):
        rows = takes()
        rows[1]["status"] = "printed"
        self.assertIn("gitboard-double-print",
                      codes_of(bundle(takes=rows)))

    def test_unprinted_blocks(self):
        rows = takes()
        rows[0]["status"] = "candidate"
        self.assertIn("gitboard-unprinted",
                      codes_of(bundle(takes=rows)))

    def test_continuity_fail_blocks(self):
        rows = takes()
        rows[0]["continuity"] = False
        self.assertIn("gitboard-continuity-fail",
                      codes_of(bundle(takes=rows)))

    def test_unknown_shot_blocks(self):
        rows = takes()
        rows[1]["shot"] = "s9"
        rows[1]["branch"] = "cell/s9/take-2"
        self.assertIn("gitboard-unknown-shot",
                      codes_of(bundle(takes=rows)))

    def test_duplicate_and_empty_blocks(self):
        rows = takes()
        rows[1]["id"] = "t1"
        rows[1]["branch"] = "cell/s1/take-1"
        self.assertIn("gitboard-duplicate-id",
                      codes_of(bundle(takes=rows)))
        self.assertIn("gitboard-empty",
                      codes_of(bundle(shots=[])))

    def test_bad_take_blocks(self):
        rows = takes()
        rows[1]["score"] = 1.4
        rows[3]["cost"] = -2
        self.assertIn("gitboard-bad-take",
                      codes_of(bundle(takes=rows)))

    def test_tiling_gap_blocks(self):
        rows = shots()
        rows[1]["start_s"] = 5
        self.assertIn("gitboard-tiling",
                      codes_of(bundle(shots=rows)))

    def test_not_best_warns(self):
        rows = takes()
        rows[0]["status"] = "candidate"
        rows[1]["status"] = "printed"
        codes = codes_of(bundle(takes=rows))
        self.assertIn("gitboard-printed-not-best", codes)

    def test_rejected_best_warns(self):
        rows = takes()
        rows[1]["score"] = 0.99
        rows[1]["status"] = "rejected"
        codes = codes_of(bundle(takes=rows))
        self.assertIn("gitboard-rejected-best", codes)
        self.assertIn("gitboard-unused", codes)

    def test_branch_name_warns(self):
        rows = takes()
        rows[1]["branch"] = "feature/alt"
        self.assertIn("gitboard-branch-name",
                      codes_of(bundle(takes=rows)))

    def test_below_min_score_blocks(self):
        rows = takes()
        rows[0]["score"] = 0.4
        rows[1]["score"] = 0.3
        self.assertIn("gitboard-below-min-score",
                      codes_of(bundle(takes=rows)))

    def test_fast_caption_warns(self):
        caps = [{"start_s": 0, "end_s": 6,
                 "text": " ".join(["word"] * 25)},
                {"start_s": 6, "end_s": 12,
                 "text": "lantern light follows them home"}]
        self.assertIn("gitboard-fast-caption",
                      codes_of(bundle(captions=caps)))

    def test_board_and_status_block(self):
        self.assertIn("gitboard-board-undeclared",
                      codes_of(bundle(board={})))
        self.assertIn("gitboard-status-unknown",
                      codes_of(bundle(status="shipped")))
        self.assertIn("gitboard-output-failed",
                      codes_of(bundle(status="failed")))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn("gitboard-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        rows = shots()
        for row in rows:
            row["label"] = ""
        data = bundle(shots=rows, accepted=[{
            "code": "gitboard-unlabelled",
            "reason": "labels in host sheet"}])
        report = report_of(data)
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        coverage = gitboard.gitboard_coverage()
        self.assertEqual(coverage["total"], 7)
        self.assertEqual(coverage["enforced"], 7)
        self.assertEqual(
            coverage["guarantees"],
            ["declared", "shots", "takes", "print",
             "continuity", "ledger", "captioned"])

    def test_text_and_check(self):
        plan = gitboard.gitboard_plan(bundle())
        check = gitboard.gitboard_check(plan)
        self.assertTrue(check["ok"])
        self.assertIn("SHIPS", gitboard.gitboard_text(plan))

    def test_handler_measure_and_declared(self):
        handler = gitboard.HANDLERS["film.gitboard"]
        measured = handler({
            "board": {"name": "board-demo"},
            "licence": "contract-only",
            "title": "board-demo",
            "shots": shots(), "takes": takes(),
            "duration_s": 12.0, "captions": captions()})
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["ok"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        self.assertTrue(declared["ok"])

    def test_handler_rejects(self):
        handler = gitboard.HANDLERS["film.gitboard"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "only"})

    def test_demo_file_hash(self):
        with open("examples/gitboard_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 269)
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
            report_sha(demo["gitboard_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["gitboard_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["gitboard_failure"]), BAD_SHA)


class GitboardRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.gitboard", gitboard.HANDLERS)
        self.assertIn("film.gitboard", gitboard.INFO)
        if "film.gitboard" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 270)
            plan = core.plan(
                "لوحة لقطات محاولات فروع طباعة "
                "gitboard git board shots takes branch "
                "print continuity ledger storyboard")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.gitboard", ids)


class GitboardExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, _ = args_kwargs()
        out = gitboard.gitboard_compile(
            *args, captions=captions()[:1])
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_at_end_and_gap(self):
        args, kwargs = args_kwargs()
        out = gitboard.gitboard_at(*args, 12.0, **kwargs)
        self.assertEqual(out["shot"], "s3")

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data)
        report_of(data)
        self.assertEqual(data, snapshot)


if __name__ == "__main__":
    unittest.main()
