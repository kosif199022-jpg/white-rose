"""اختبارات بوابة film.pincel (الوسوم
والبينغ-بونغ، run 132).

إطارات ووسوم وقائمة وتعليقات إثبات القلم الحي
نفسها (عرض حركة: 8 إطارات ب250ms، وسم idle
بينغ-بونغ وwave أمامي، لفتان لكلٍّ، 5 ثوانٍ)؛
حقائق الإثبات معاد إنتاجها: 8 إطارات، وسمان،
20 نبضة، 4 لفات، جدول 5.0ث، تغطية وسوم 1.0،
تغطية تعليقات 1.0، at(1.6) نبضة 6 إطار f0 وسم
idle لفة 2 تقدم 0.4. التجميع 32007b43…
والجيدة 377a5fac… والسيئة fdb0ee5f… (رخصة
MIT وتعليقات فارغة، خطآن) والتحذيرية
f38174ac… (إطارات ووسوم بلا عناوين). PNG
الخام 02f7e464… وورقة القلم المنشورة مركّبة.
"""
import hashlib
import json
import unittest

from white_rose import core, pincel

GOOD_SHA = ("377a5fac313c23f6a65deb87ac856319e6cf6"
            "b039aadec403a0dfc822255a665")
BAD_SHA = ("fdb0ee5f7500e6024e0fd082e2fd38ddd5426"
           "73a640905f0f6efdad120373369")
WARN_SHA = ("f38174ac4012722552e4e7410173fa4a1fe6e6"
            "7e7309caa1c451909e48d0b214")
COMPILE_SHA = ("32007b431ecd38b8e4b2d49ff78f98b6a87"
               "00ec5f0016e9ca14b9569b6796b15")
AT_SHA = ("9f81885404815a9987017c91d616ad09018a3008"
          "c68ad41c36edce090b5e580b")
SVG_SHA = ("3c630bb4d22ae6fdc279e936c6c348ad94dc9ad"
           "1143a23326d24c3e421abd0c7")
CHAPTERS_SHA = ("facb248a65eec62837dff86b089e4fb8cb"
                "8f0bbe9222f29fe4768edcf29b2d95")
MANIFEST_SHA = ("8e9a998f2936f7ba0f1e57e357854a8daa"
                "07491c214c449e39a614305659dac7")
PNG_SHA = ("02f7e46476b845c89b78fffc72c6c740f435df"
           "f81ff514b1acdfd36b233baf16")


def frames():
    return [{"id": "f%d" % i, "label": "frame %d" % i,
             "duration_ms": 250} for i in range(8)]


def tags():
    return [{"name": "idle", "label": "idle sway",
             "from": 0, "to": 3, "mode": "pingpong"},
            {"name": "wave", "label": "wave hello",
             "from": 4, "to": 7, "mode": "forward"}]


def playlist():
    return [{"tag": "idle", "loops": 2},
            {"tag": "wave", "loops": 2}]


def captions():
    return [{"start_s": 0, "end_s": 2.5,
             "text": "idle sway ping pong"},
            {"start_s": 2.5, "end_s": 5,
             "text": "wave forward twice now"}]


def bundle(**over):
    data = {"board": {"name": "anim-demo"},
            "licence": "contract-only",
            "title": "anim-demo",
            "frames": frames(), "tags": tags(),
            "duration_s": 5.0, "captions": captions(),
            "playlist": playlist(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = pincel.pincel_compile(
            data["title"], data["frames"],
            data["tags"], data["duration_s"],
            captions=data["captions"],
            playlist=data["playlist"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class PincelCompileTests(unittest.TestCase):
    def compile(self, **kw):
        return pincel.pincel_compile(
            "anim-demo", frames(), tags(), 5.0,
            captions=captions(), playlist=playlist(),
            **kw)

    def test_compile_sha_and_stats(self):
        out = self.compile()
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["frames"], 8)
        self.assertEqual(st["tags"], 2)
        self.assertEqual(st["ticks"], 20)
        self.assertEqual(st["loops_total"], 4)
        self.assertEqual(st["schedule_s"], 5.0)
        self.assertEqual(st["tag_coverage"], 1.0)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(st["pingpong_tags"], ["idle"])
        self.assertEqual(
            [t["frame"] for t in out["ticks"]],
            ["f0", "f1", "f2", "f3", "f2", "f1",
             "f0", "f1", "f2", "f3", "f2", "f1",
             "f4", "f5", "f6", "f7",
             "f4", "f5", "f6", "f7"])
        self.assertEqual(out["ticks"][6]["start_s"], 1.5)
        self.assertEqual(out["ticks"][-1]["end_s"], 5.0)

    def test_at_tick_and_range(self):
        args = ("anim-demo", frames(), tags(), 5.0)
        kw = {"captions": captions(),
              "playlist": playlist()}
        at = pincel.pincel_at(*args, 1.6, **kw)
        self.assertEqual(report_sha(at), AT_SHA)
        self.assertEqual(at["frame"], "f0")
        self.assertEqual(at["tag"], "idle")
        self.assertEqual(at["loop"], 2)
        self.assertEqual(at["tick"], 6)
        self.assertEqual(at["progress"], 0.4)
        self.assertEqual(
            pincel.pincel_at(*args, 5.0, **kw)["frame"],
            "f7")
        for bad_t in (-0.1, 5.1, 99.0):
            with self.assertRaises(ValueError):
                pincel.pincel_at(*args, bad_t, **kw)

    def test_svg_chapters_manifest_hashes(self):
        args = ("anim-demo", frames(), tags(), 5.0)
        kw = {"captions": captions(),
              "playlist": playlist()}
        self.assertEqual(
            text_sha(pincel.pincel_svg_text(*args, **kw)),
            SVG_SHA)
        self.assertEqual(
            text_sha(pincel.pincel_chapters_text(
                *args, **kw)), CHAPTERS_SHA)
        self.assertEqual(
            text_sha(pincel.pincel_manifest_text(
                *args, **kw)), MANIFEST_SHA)

    def test_png_bytes_hash(self):
        data = pincel.pincel_png_bytes(
            "anim-demo", frames(), tags(), 5.0,
            captions=captions(), playlist=playlist())
        self.assertEqual(
            hashlib.sha256(data).hexdigest(), PNG_SHA)

    def test_reverse_and_default_playlist(self):
        odd = tags()
        odd[1] = dict(odd[1], mode="reverse")
        out = pincel.pincel_compile(
            "anim-demo", frames(), odd, 2.5,
            captions=captions())
        self.assertEqual(
            [t["frame"] for t in out["ticks"][6:]],
            ["f7", "f6", "f5", "f4"])
        self.assertEqual(out["stats"]["ticks"], 10)
        self.assertFalse(out["playlist_declared"])

    def test_title_required(self):
        with self.assertRaises(ValueError):
            pincel.pincel_compile("", frames(), tags(), 5.0)

    def test_zero_hold_and_loops_raise(self):
        odd = frames()
        odd[0] = dict(odd[0], duration_ms=0)
        with self.assertRaises(ValueError):
            pincel.pincel_compile(
                "x", odd, tags(), 5.0)
        with self.assertRaises(ValueError):
            pincel.pincel_compile(
                "x", frames(), tags(), 5.0,
                playlist=[{"tag": "idle", "loops": 0}])


class PincelGateTests(unittest.TestCase):
    def test_good_report(self):
        report = pincel.pincel_report(
            pincel.pincel_plan(bundle()))
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 0)

    def test_bad_report_two_errors(self):
        report = pincel.pincel_report(
            pincel.pincel_plan(
                bundle(licence="MIT", captions=[])))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            set(report["by_code"]),
            {"pincel-licence", "pincel-caption-coverage"})

    def test_warn_report_unlabelled(self):
        report = pincel.pincel_report(
            pincel.pincel_plan(bundle(
                frames=[dict(x, label="")
                        for x in frames()],
                tags=[dict(x, label="")
                      for x in tags()])))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertTrue(report["ok"])
        self.assertEqual(report["by_code"],
                         {"pincel-unlabelled": 1})

    def test_board_undeclared_blocks(self):
        report = pincel.pincel_report(
            pincel.pincel_plan(bundle(board={})))
        self.assertIn("pincel-board-undeclared",
                      report["by_code"])

    def test_bad_range_and_unknown_mode_block(self):
        odd = tags()
        odd[0] = dict(odd[0], to=99)
        odd[1] = dict(odd[1], mode="zigzag")
        report = pincel.pincel_report(
            pincel.pincel_plan(bundle(tags=odd)))
        self.assertIn("pincel-bad-range",
                      report["by_code"])
        self.assertIn("pincel-unknown-mode",
                      report["by_code"])

    def test_unknown_playlist_tag_blocks(self):
        report = pincel.pincel_report(
            pincel.pincel_plan(bundle(
                playlist=[{"tag": "ghost", "loops": 1}])))
        self.assertIn("pincel-unknown-tag",
                      report["by_code"])
        self.assertIn("pincel-no-playlist",
                      report["by_code"])

    def test_duplicate_and_caption_block(self):
        odd = frames()
        odd[1] = dict(odd[1], id="f0")
        report = pincel.pincel_report(
            pincel.pincel_plan(
                bundle(frames=odd, captions=[])))
        self.assertIn("pincel-duplicate-id",
                      report["by_code"])
        self.assertIn("pincel-caption-coverage",
                      report["by_code"])

    def test_untagged_overlap_unused_warn(self):
        odd = tags()
        odd[0] = dict(odd[0], to=2)
        odd.append({"name": "extra", "label": "extra",
                    "from": 4, "to": 5, "mode": "forward"})
        report = pincel.pincel_report(
            pincel.pincel_plan(bundle(tags=odd)))
        self.assertTrue(report["ok"])
        self.assertIn("pincel-untagged-frames",
                      report["by_code"])
        self.assertIn("pincel-overlapping-tags",
                      report["by_code"])
        self.assertIn("pincel-unused-tag",
                      report["by_code"])

    def test_timeline_outside_blocks(self):
        report = pincel.pincel_report(
            pincel.pincel_plan(bundle(
                playlist=[{"tag": "idle", "loops": 9}])))
        self.assertIn("pincel-timeline-outside",
                      report["by_code"])

    def test_tick_budget_blocks(self):
        data = bundle()
        data["max_ticks"] = 10
        data["rendered"] = pincel.pincel_compile(
            data["title"], data["frames"], data["tags"],
            data["duration_s"], captions=data["captions"],
            playlist=data["playlist"], max_ticks=10)
        report = pincel.pincel_report(
            pincel.pincel_plan(data))
        self.assertIn("pincel-tick-budget",
                      report["by_code"])
        self.assertEqual(data["rendered"]["ticks"], [])

    def test_adjacent_repeat_and_slow_warn(self):
        odd = frames()
        odd[0] = dict(odd[0], duration_ms=1500)
        hold_tags = [
            {"name": "hold", "label": "hold",
             "from": 0, "to": 0, "mode": "pingpong"},
            {"name": "wave", "label": "wave hello",
             "from": 4, "to": 7, "mode": "forward"}]
        report = pincel.pincel_report(
            pincel.pincel_plan(bundle(
                frames=odd, tags=hold_tags,
                playlist=[{"tag": "hold", "loops": 2},
                          {"tag": "wave", "loops": 1}],
                duration_s=4.0)))
        self.assertIn("pincel-adjacent-repeat",
                      report["by_code"])
        self.assertIn("pincel-single-frame-tag",
                      report["by_code"])
        self.assertIn("pincel-slow-frame",
                      report["by_code"])

    def test_tampered_rendered_blocks(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                title="tampered")
        report = pincel.pincel_report(
            pincel.pincel_plan(data))
        self.assertIn("pincel-rendered-mismatch",
                      report["by_code"])

    def test_failed_status_blocks(self):
        report = pincel.pincel_report(
            pincel.pincel_plan(bundle(status="failed")))
        self.assertIn("pincel-output-failed",
                      report["by_code"])

    def test_accepted_waiver_needs_reason(self):
        data = bundle(licence="MIT")
        data["accepted"] = [
            {"code": "pincel-licence",
             "reason": "owner reviewed"}]
        report = pincel.pincel_report(
            pincel.pincel_plan(data))
        self.assertNotIn("pincel-licence",
                         report["by_code"])

    def test_coverage_seven_guarantees(self):
        cov = pincel.pincel_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)

    def test_text_first_line(self):
        text = pincel.pincel_text(
            pincel.pincel_plan(bundle()))
        self.assertIn("pincel", text.splitlines()[0])
        self.assertIn("SHIPS", text)


class PincelHandlerTests(unittest.TestCase):
    def test_handler_measure_mode(self):
        data = bundle()
        del data["rendered"]
        out = pincel.HANDLERS["film.pincel"](data)
        self.assertEqual(out["capability"], "film.pincel")
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["ok"])
        self.assertEqual(out["rendered"]["sha256"],
                         COMPILE_SHA)

    def test_handler_declared_mode(self):
        out = pincel.HANDLERS["film.pincel"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertTrue(out["ok"])

    def test_handler_rejects_non_dict(self):
        with self.assertRaises(ValueError):
            pincel.HANDLERS["film.pincel"]("not-a-dict")

    def test_demo_file_hash(self):
        with open("examples/pincel_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 254)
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
            report_sha(demo["pincel_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["pincel_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["pincel_failure"]), BAD_SHA)


class PincelRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.pincel", pincel.HANDLERS)
        self.assertIn("film.pincel", pincel.INFO)
        if "film.pincel" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 267)
            plan = core.plan(
                "وسوم بينغ بونغ قائمة تشغيل "
                "pincel tag pingpong playlist")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.pincel", ids)


if __name__ == "__main__":
    unittest.main()
