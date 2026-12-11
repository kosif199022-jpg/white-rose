"""اختبارات بوابة film.tracklay (تخطيط المسارات).

عناصر إثبات القلم الحي نفسها (عرض فجر: فيديو/
تكبير/صوتان/تعليقات/مفاتيح)؛ قاموس التقرير
وهاشاته وSVG وEDL وبيان التخطيط معاد إنتاجها
حرفيًا: الجيدة f7d1da37… والسيئة 8fcc79a5…
(خطآن) والتحذيرية 69dfd0ed… (مقطع بلا عنوان +
مسار فارغ). PNG الخام 65f3cbdc… وورقة القلم
المنشورة مركّبة.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, tracklay

PEN_GOOD_SHA = ("f7d1da3756f1c8e780c85a53dece0d0fb547"
                "4660ec28a83e70f3ce34a4776c0b")
PEN_BAD_SHA = ("8fcc79a54379dd2dc5bcd4aeb0c4ba8b3a909"
               "d2066938075827ecfbab6c1394c")
PEN_WARN_SHA = ("69dfd0ed5c6dbfc910d3803f4de1f447aae04"
                "b84093439ff8bc4a1e65ccf7965")
PEN_COMPILE_SHA = ("5cc921f590836279bddf1503fe5c1add649"
                   "5546a899fc49117b9a22811be913b")
PEN_BAD_FACTS_SHA = ("1d00b833818074d3295a5b7625f191818"
                     "c047ac131d458cfff1f9edf8364e3c6")
PEN_WARN_FACTS_SHA = ("b626dbec821db49c6059f40826432d8a"
                      "eaf7f150a4fb3e81225b71c1865b64d2")
PEN_SVG_SHA = ("a69d74eb1fdf77aff45856d1557165ad282b40"
               "fb64088b3d37a031fed5f2a83c")
PEN_EDL_SHA = ("a1226983bb1a7a48af7446ef09ff2026992b2f"
               "7f8c4ccf8f3996a9af0d76516e")
PEN_MANIFEST_SHA = ("08737b881c287088d7a327b490c09d22d6"
                    "be21dfb612f9528a930617825f189e")
PNG_SHA = ("65f3cbdc34a346dab02c8e3cde9638d8442ce7e84"
           "8508d250d0a340720ec53fb")


def tracks():
    return [
        {"id": "V1", "kind": "video", "clips": [
            {"id": "intro", "start_s": 0,
             "duration_s": 6, "label": "intro",
             "source_duration_s": 20},
            {"id": "build", "start_s": 6,
             "duration_s": 8, "label": "build",
             "source_in_s": 2,
             "source_duration_s": 20}]},
        {"id": "Z1", "kind": "zoom", "clips": [
            {"id": "zoom-search", "start_s": 5.5,
             "duration_s": 2.5,
             "label": "zoom search"}]},
        {"id": "A1", "kind": "audio", "clips": [
            {"id": "voice", "start_s": 0,
             "duration_s": 14, "label": "voice",
             "gain_db": -6}]},
        {"id": "A2", "kind": "audio", "clips": [
            {"id": "music", "start_s": 0,
             "duration_s": 14, "label": "music",
             "gain_db": -18}]},
        {"id": "C1", "kind": "caption", "clips": [
            {"id": "cap1", "start_s": 0,
             "duration_s": 4.5, "label": "cap 1",
             "caption": "open the dawn panel"},
            {"id": "cap2", "start_s": 4.5,
             "duration_s": 4.5, "label": "cap 2",
             "caption": "search the export command"},
            {"id": "cap3", "start_s": 9,
             "duration_s": 5, "label": "cap 3",
             "caption": "publish the reel now"}]},
        {"id": "K1", "kind": "keys", "clips": [
            {"id": "cmd-k", "start_s": 6,
             "duration_s": 1, "label": "Cmd+K"}]}]


def bundle(**over):
    data = {"board": {"name": "dawn-demo"},
            "licence": "MIT", "title": "dawn-demo",
            "tracks": tracks(), "fps": 30,
            "px_per_s": 60.0, "lane_height": 44.0,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = tracklay.tracklay_compile(
            data["title"], data["tracks"], data["fps"],
            data["px_per_s"], data["lane_height"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def bad_bundle():
    bad = tracks()
    bad[0]["clips"][1]["start_s"] = 5
    return bundle(licence="GPL-3.0", tracks=bad)


def warn_bundle():
    quiet = tracks()
    quiet[0]["clips"][0]["label"] = ""
    quiet.append({"id": "N1", "kind": "annotation",
                  "clips": []})
    return bundle(tracks=quiet)


def codes(result, severity=None):
    return [f["code"] for f in result["findings"]
            if severity is None
            or f["severity"] == severity]


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class TracklayCompileTests(unittest.TestCase):
    def test_pen_proof_good_exact(self):
        report = tracklay.tracklay_report(
            tracklay.tracklay_plan(bundle()))
        self.assertEqual(report_sha(report), PEN_GOOD_SHA)
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertTrue(report["tracklay_ready"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_pen_proof_bad_exact(self):
        report = tracklay.tracklay_report(
            tracklay.tracklay_plan(bad_bundle()))
        self.assertEqual(report_sha(report), PEN_BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(
            codes(report),
            ["tracklay-licence", "tracklay-overlap"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_BAD_FACTS_SHA)
        self.assertFalse(report["tracklay_ready"])

    def test_pen_proof_warn_exact(self):
        report = tracklay.tracklay_report(
            tracklay.tracklay_plan(warn_bundle()))
        self.assertEqual(report_sha(report), PEN_WARN_SHA)
        self.assertEqual(report["warnings"], 2)
        self.assertEqual(
            codes(report),
            ["tracklay-unlabelled-clip",
             "tracklay-empty-track"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_FACTS_SHA)

    def test_compile_layout_measured(self):
        req = tracklay.tracklay_compile(
            "dawn-demo", tracks())
        self.assertEqual(req["sha256"], PEN_COMPILE_SHA)
        st = req["stats"]
        self.assertEqual(st["tracks"], 6)
        self.assertEqual(st["clips"], 9)
        self.assertEqual(st["duration_s"], 14.0)
        self.assertEqual(st["frames"], 420)
        self.assertEqual(st["video_coverage"], 1.0)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(st["audio_peak_linear"], 0.62708)
        self.assertEqual(st["snap_points"], 8)
        self.assertEqual(
            req["tracks"][0]["clips"][1]["rect"],
            {"x": 360.0, "y": 0.0, "w": 480.0,
             "h": 44.0})
        again = tracklay.tracklay_compile(
            "dawn-demo", tracks())
        self.assertEqual(req, again)

    def test_at_active_top_visual(self):
        hit = tracklay.tracklay_at(
            "dawn-demo", tracks(), 6.5)
        self.assertEqual(hit["frame"], 195)
        self.assertEqual(hit["active"]["V1"], "build")
        self.assertEqual(hit["active"]["K1"], "cmd-k")
        self.assertEqual(hit["top_visual"], "cmd-k")
        self.assertEqual(hit["top_kind"], "keys")
        self.assertEqual(hit["caption"],
                         "search the export command")
        self.assertEqual(hit["audio_gain_linear"], 0.62708)

    def test_at_refuses_outside(self):
        for bad_t in (-1.0, 14.0, 99.0, "x", True):
            with self.assertRaises(ValueError):
                tracklay.tracklay_at(
                    "dawn-demo", tracks(), bad_t)

    def test_overlap_gap_and_peak_measured(self):
        shifted = tracks()
        shifted[0]["clips"][1]["start_s"] = 5
        shifted[2]["clips"][0]["gain_db"] = 0
        shifted[3]["clips"][0]["gain_db"] = 0
        req = tracklay.tracklay_compile(
            "dawn-demo", shifted)
        self.assertEqual(
            req["stats"]["overlap_total_s"], 1.0)
        self.assertEqual(
            req["stats"]["audio_peak_linear"], 2.0)
        self.assertTrue(req["stats"]["audio_clipping"])
        gapped = tracks()
        gapped[0]["clips"][1]["start_s"] = 8
        gapped[0]["clips"][1]["duration_s"] = 6
        req = tracklay.tracklay_compile(
            "dawn-demo", gapped)
        self.assertEqual(
            req["stats"]["video_gaps"][0]["gap_s"], 2.0)

    def test_lane_coverage_and_snap_points(self):
        req = tracklay.tracklay_compile(
            "dawn-demo", tracks())
        self.assertEqual(req["width_px"], 840.0)
        self.assertEqual(req["height_px"], 264.0)
        self.assertEqual(
            [t["coverage"] for t in req["tracks"]],
            [1.0, 0.178571, 1.0, 1.0, 1.0, 0.071429])
        self.assertEqual(
            req["snap_points_s"],
            [0.0, 4.5, 5.5, 6.0, 7.0, 8.0, 9.0, 14.0])
        self.assertEqual(req["stats"]["gaps"], 4)

    def test_edl_clip_lines(self):
        edl = tracklay.tracklay_edl_text(
            "dawn-demo", tracks())
        self.assertIn("001  intro", edl)
        self.assertIn("009  cmd-k", edl)
        manifest = tracklay.tracklay_manifest_text(
            "dawn-demo", tracks())
        self.assertIn("audio peak 0.627", manifest)
        self.assertIn("track V1 video", manifest)

    def test_artifacts_hashes(self):
        png = tracklay.tracklay_png_bytes(
            "dawn-demo", tracks())
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)
        for fn, want in (
                (tracklay.tracklay_svg_text,
                 PEN_SVG_SHA),
                (tracklay.tracklay_edl_text,
                 PEN_EDL_SHA),
                (tracklay.tracklay_manifest_text,
                 PEN_MANIFEST_SHA)):
            out = fn("dawn-demo", tracks())
            self.assertEqual(
                hashlib.sha256(out.encode()).hexdigest(),
                want)

    def test_structural_refusals(self):
        for bad in (("", tracks()), ("t", []),
                    ("t", [dict(tracks()[0],
                                kind="hologram")]),
                    ("t", [{"id": "V1", "kind": "video",
                            "clips": []}]),
                    ("t", [{"id": "V1", "kind": "video",
                            "clips": [{"id": "x",
                                       "start_s": -1,
                                       "duration_s": 2}]}]),
                    ("t", tracks(), 0),
                    ("t", tracks(), 30, 0),
                    ("t", tracks(), 30, 60.0, -1),
                    ("t", [{"id": "V1", "kind": "video",
                            "clips": "nope"}])):
            with self.assertRaises(ValueError):
                tracklay.tracklay_compile(*bad)

    def test_duplicate_no_video_caption_coverage(self):
        dup = tracks()
        dup[0]["clips"][1]["id"] = "intro"
        result = tracklay.tracklay_check(
            tracklay.tracklay_plan(bundle(tracks=dup)))
        self.assertIn("tracklay-duplicate-id",
                      codes(result, "error"))
        overlay = tracks()
        overlay[0]["kind"] = "overlay"
        result = tracklay.tracklay_check(
            tracklay.tracklay_plan(bundle(tracks=overlay)))
        self.assertIn("tracklay-no-video",
                      codes(result, "error"))
        quiet = tracks()
        for clip in quiet[4]["clips"]:
            clip["caption"] = ""
        result = tracklay.tracklay_check(
            tracklay.tracklay_plan(bundle(tracks=quiet)))
        self.assertIn("tracklay-caption-coverage",
                      codes(result, "error"))

    def test_overrun_and_clipping_block(self):
        over = tracks()
        over[0]["clips"][0]["source_duration_s"] = 3
        result = tracklay.tracklay_check(
            tracklay.tracklay_plan(bundle(tracks=over)))
        self.assertIn("tracklay-source-overrun",
                      codes(result, "error"))
        loud = tracks()
        loud[2]["clips"][0]["gain_db"] = 6
        result = tracklay.tracklay_check(
            tracklay.tracklay_plan(bundle(tracks=loud)))
        self.assertIn("tracklay-audio-clipping",
                      codes(result, "error"))

    def test_muted_hidden_fast_no_audio_gap_warn(self):
        dim = tracks()
        dim[3]["muted"] = True
        dim[1]["hidden"] = True
        result = tracklay.tracklay_check(
            tracklay.tracklay_plan(bundle(tracks=dim)))
        for code in ("tracklay-muted-track",
                     "tracklay-hidden-track"):
            self.assertIn(code, codes(result, "warning"))
        fast = tracks()
        fast[4]["clips"][0]["caption"] = \
            " ".join(["word"] * 20)
        result = tracklay.tracklay_check(
            tracklay.tracklay_plan(bundle(tracks=fast)))
        self.assertIn("tracklay-fast-caption",
                      codes(result, "warning"))
        silent = [t for t in tracks()
                  if t["kind"] != "audio"]
        result = tracklay.tracklay_check(
            tracklay.tracklay_plan(bundle(tracks=silent)))
        self.assertIn("tracklay-no-audio",
                      codes(result, "warning"))
        gapped = tracks()
        gapped[0]["clips"][1]["start_s"] = 8
        gapped[0]["clips"][1]["duration_s"] = 6
        result = tracklay.tracklay_check(
            tracklay.tracklay_plan(bundle(tracks=gapped)))
        self.assertIn("tracklay-video-gap",
                      codes(result, "warning"))

    def test_licence_and_board(self):
        result = tracklay.tracklay_check(
            tracklay.tracklay_plan(
                bundle(board={}, licence="GPL-3.0")))
        self.assertEqual(codes(result, "error")[:2],
                         ["tracklay-board-undeclared",
                          "tracklay-licence"])

    def test_status(self):
        for status, code in (
                ("failed", "tracklay-output-failed"),
                ("running", "tracklay-status-unknown")):
            result = tracklay.tracklay_check(
                tracklay.tracklay_plan(
                    bundle(status=status)))
            self.assertIn(code, codes(result, "error"))

    def test_rendered_mismatch_and_missing(self):
        data = bundle()
        data["rendered"] = copy.deepcopy(data["rendered"])
        data["rendered"]["sha256"] = "0" * 64
        result = tracklay.tracklay_check(
            tracklay.tracklay_plan(data))
        self.assertIn("tracklay-rendered-mismatch",
                      codes(result, "error"))
        data = bundle()
        del data["rendered"]
        result = tracklay.tracklay_check(
            tracklay.tracklay_plan(data))
        self.assertFalse(result["complete"])
        self.assertFalse(result["tracklay_ready"])

    def test_invalid_input_finding(self):
        result = tracklay.tracklay_check(
            tracklay.tracklay_plan(bundle(tracks=[])))
        self.assertIn("tracklay-invalid-input",
                      codes(result, "error"))

    def test_accepted_waiver(self):
        data = warn_bundle()
        data["accepted"] = [{
            "code": "tracklay-unlabelled-clip",
            "reason": "label added in voiceover"}]
        result = tracklay.tracklay_check(
            tracklay.tracklay_plan(data))
        self.assertEqual(result["warnings"], 1)
        self.assertEqual(result["waived"],
                         ["tracklay-unlabelled-clip"])
        data["accepted"] = [{
            "code": "tracklay-unlabelled-clip"}]
        result = tracklay.tracklay_check(
            tracklay.tracklay_plan(data))
        self.assertIn("tracklay-accept-no-reason",
                      codes(result, "error"))
        data["accepted"] = [{
            "code": "tracklay-nope", "reason": "x"}]
        result = tracklay.tracklay_check(
            tracklay.tracklay_plan(data))
        self.assertIn("tracklay-accept-unknown-code",
                      codes(result, "error"))

    def test_check_rederives_and_rejects_foreign(self):
        plan = tracklay.tracklay_plan(bundle())
        plan["findings"] = [{"code": "fake"}]
        result = tracklay.tracklay_check(plan)
        self.assertEqual(result["findings"], [])
        with self.assertRaises(ValueError):
            tracklay.tracklay_check({"kind": "recordly"})

    def test_report_text_coverage(self):
        report = tracklay.tracklay_report(
            tracklay.tracklay_plan(bundle()))
        self.assertEqual(report["by_code"], {})
        self.assertIn(
            "tracklay_ready=True — SHIPS", report["text"])
        coverage = tracklay.tracklay_coverage()
        self.assertEqual(coverage["enforced"], 6)
        self.assertEqual(coverage["guarantees"][2],
                         "covered")


class TracklayRegistrationTests(unittest.TestCase):
    def test_registered(self):
        # Parent registers film.tracklay (and one more
        # slice) in core; 222 total after integration.
        self.assertIn("film.tracklay", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 264)

    def test_measure_mode(self):
        payload = bundle()
        del payload["rendered"]
        out = tracklay.HANDLERS["film.tracklay"](payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["tracklay_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = tracklay.HANDLERS["film.tracklay"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.tracklay")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            tracklay.HANDLERS["film.tracklay"](
                {"board": {}})

    def test_demo_file_hash(self):
        with open("examples/tracklay_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 222)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"],
            PEN_COMPILE_SHA)
        self.assertEqual(
            report_sha(demo["tracklay_success"]),
            PEN_GOOD_SHA)
        self.assertEqual(
            report_sha(demo["tracklay_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["tracklay_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(
            demo["tracklay_failure"]["errors"], 2)
        self.assertEqual(
            demo["tracklay_failure"]["warnings"], 0)


if __name__ == "__main__":
    unittest.main()
