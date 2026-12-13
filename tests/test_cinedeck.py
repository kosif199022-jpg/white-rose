"""اختبارات بوابة film.cinedeck (عرض دروس
سينمائي، run 130).

دروس وأصول وتعليقات إثبات القلم الحي نفسها
(عرض تجريبي: درسان، 6 نبضات، 24 ثانية)؛ حقائق
الإثبات معاد إنتاجها: خط زمني 24.0، أصول
600000 بايت، تلخيصان، تغطية تعليقات 1.0،
at(14.0) درس l2 نبضة b4 تقدم 0.5. التجميع
83d3e076… والجيدة bb1804a7… والسيئة
73c6f50d… (رخصة MIT وتعليقات فارغة، خطآن)
والتحذيرية 75f1daef… (دروس ونبضات بلا عناوين).
PNG الخام 721fb988… وورقة القلم المنشورة
مركّبة.
"""
import hashlib
import json
import unittest

from white_rose import cinedeck, core

GOOD_SHA = ("bb1804a7e502a01086ca64eb3a22f875649e4"
            "4c3c5716ae203b12082529b4aef")
BAD_SHA = ("73c6f50dff02b4b8e5d5ddded7229e97a6e070"
           "4497232c64eea9dee41968fd5b")
WARN_SHA = ("75f1daef806c69f37710fbc3344c1011334eb3"
            "ff95628fe4fa270e428e27741e")
COMPILE_SHA = ("83d3e07668bf01cabd4bf32388b1d844d281"
               "a77a6cca9be4e9860307bfb8994a")
AT_SHA = ("50e7c68b79e314edd589626157418b162a304f3"
          "b2590a5e0edc4e9a7b3bbef2c")
SVG_SHA = ("7fb63d15c6e00d5fa18161de221f4a2ab47712c"
           "947c35732936a6cdb1c1703f0")
CHAPTERS_SHA = ("a80240c422518088e9d425e62b7a1a55374"
                "fd6357c4f5e5a69b75f6089fc8e01")
MANIFEST_SHA = ("b1b9aebccb294ab23f0e727fe27de6d8e07"
                "94d5ac27d3d0fe60fc45aa7145c19")
PNG_SHA = ("721fb9885a207a3a7eabfdd6440571206548d2d"
           "0cef0bf5707a4762228720336")


def beat(bid, kind, label, narration, refs):
    return {"id": bid, "kind": kind, "label": label,
            "duration_s": 4.0, "narration": narration,
            "visual": "scene for " + bid,
            "asset_refs": refs}


def lessons():
    return [
        {"id": "l1", "label": "why decks", "beats": [
            beat("b1", "hook", "cold open",
                 "one outline becomes a short film deck",
                 ["art-hero"]),
            beat("b2", "scene", "the outline",
                 "lessons hold ordered beats with visuals",
                 ["art-hero"]),
            beat("b3", "recap", "recap one",
                 "outline first then beats then film",
                 ["font-main"])]},
        {"id": "l2", "label": "offline proof", "beats": [
            beat("b4", "scene", "local assets",
                 "every asset stays inside one file",
                 ["art-hero", "font-main"]),
            beat("b5", "recap", "recap two",
                 "offline means nothing loads from network",
                 ["font-main"]),
            beat("b6", "close", "closing line",
                 "present beat by beat or play it",
                 ["art-hero"])]}]


def assets():
    return [{"id": "art-hero", "kind": "image",
             "bytes": 420000},
            {"id": "font-main", "kind": "font",
             "bytes": 180000}]


def captions():
    return [{"start_s": 0, "end_s": 12,
             "text": "one outline becomes a film deck"},
            {"start_s": 12, "end_s": 24,
             "text": "every asset stays offline inside"}]


def bundle(**over):
    data = {"board": {"name": "deck-demo"},
            "licence": "contract-only",
            "title": "deck-demo",
            "lessons": lessons(), "duration_s": 24.0,
            "captions": captions(), "assets": assets(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = cinedeck.cinedeck_compile(
            data["title"], data["lessons"],
            data["duration_s"],
            captions=data["captions"],
            assets=data["assets"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class CinedeckCompileTests(unittest.TestCase):
    def compile(self, **kw):
        return cinedeck.cinedeck_compile(
            "deck-demo", lessons(), 24.0,
            captions=captions(), assets=assets(), **kw)

    def test_compile_sha_and_stats(self):
        out = self.compile()
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["lessons"], 2)
        self.assertEqual(st["beats"], 6)
        self.assertEqual(st["timeline_s"], 24.0)
        self.assertEqual(st["asset_bytes"], 600000)
        self.assertEqual(st["recaps"], 2)
        self.assertEqual(st["caption_coverage"], 1.0)

    def test_beats_tile_sequentially(self):
        beats = self.compile()["beats"]
        for prev, nxt in zip(beats, beats[1:]):
            self.assertEqual(prev["end_s"], nxt["start_s"])

    def test_speaking_time_from_words(self):
        for b in self.compile()["beats"]:
            self.assertAlmostEqual(
                b["speaking_s"], b["words"] / 2.5)

    def test_at_l2_b4(self):
        at = cinedeck.cinedeck_at(
            "deck-demo", lessons(), 24.0, 14.0,
            captions=captions(), assets=assets())
        self.assertEqual(report_sha(at), AT_SHA)
        self.assertEqual(at["lesson"], "l2")
        self.assertEqual(at["beat"], "b4")
        self.assertEqual(at["progress"], 0.5)

    def test_at_out_of_range_refused(self):
        with self.assertRaises(ValueError):
            cinedeck.cinedeck_at("deck-demo", lessons(),
                                 24.0, 25.0)

    def test_svg_chapters_manifest_hashes(self):
        args = ("deck-demo", lessons(), 24.0)
        kw = {"captions": captions(), "assets": assets()}
        self.assertEqual(
            text_sha(cinedeck.cinedeck_svg_text(
                *args, **kw)), SVG_SHA)
        self.assertEqual(
            text_sha(cinedeck.cinedeck_chapters_text(
                *args, **kw)), CHAPTERS_SHA)
        self.assertEqual(
            text_sha(cinedeck.cinedeck_manifest_text(
                *args, **kw)), MANIFEST_SHA)

    def test_png_bytes_hash(self):
        data = cinedeck.cinedeck_png_bytes(
            "deck-demo", lessons(), 24.0,
            captions=captions(), assets=assets())
        self.assertEqual(
            hashlib.sha256(data).hexdigest(), PNG_SHA)

    def test_title_required(self):
        with self.assertRaises(ValueError):
            cinedeck.cinedeck_compile("", lessons(), 24.0)

    def test_asset_bytes_int(self):
        bad = assets()
        bad[0]["bytes"] = -1
        with self.assertRaises(ValueError):
            cinedeck.cinedeck_compile(
                "x", lessons(), 24.0, assets=bad)

    def test_external_asset_named(self):
        ext = assets() + [{"id": "cdn", "kind": "image",
                           "bytes": 10,
                           "url": "https://x.test/a.png"}]
        out = cinedeck.cinedeck_compile(
            "x", lessons(), 24.0, captions=captions(),
            assets=ext)
        self.assertEqual(out["stats"]["external_assets"],
                         ["cdn"])


class CinedeckGateTests(unittest.TestCase):
    def test_good_report(self):
        report = cinedeck.cinedeck_report(
            cinedeck.cinedeck_plan(bundle()))
        self.assertEqual(report_sha(report), GOOD_SHA)
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 0)

    def test_bad_report_two_errors(self):
        report = cinedeck.cinedeck_report(
            cinedeck.cinedeck_plan(
                bundle(licence="MIT", captions=[])))
        self.assertEqual(report_sha(report), BAD_SHA)
        self.assertEqual(report["errors"], 2)

    def test_warn_report_unlabelled(self):
        unlabelled = [
            dict(l, label="",
                 beats=[dict(b, label="")
                        for b in l["beats"]])
            for l in lessons()]
        report = cinedeck.cinedeck_report(
            cinedeck.cinedeck_plan(
                bundle(lessons=unlabelled)))
        self.assertEqual(report_sha(report), WARN_SHA)
        self.assertTrue(report["ok"])

    def test_board_undeclared_blocks(self):
        report = cinedeck.cinedeck_report(
            cinedeck.cinedeck_plan(bundle(board={})))
        self.assertIn("cinedeck-board-undeclared",
                      report["by_code"])

    def test_no_lessons_blocks(self):
        report = cinedeck.cinedeck_report(
            cinedeck.cinedeck_plan(bundle(lessons=[])))
        self.assertIn("cinedeck-no-lessons",
                      report["by_code"])

    def test_unknown_kind_blocks(self):
        bad = lessons()
        bad[0]["beats"][0]["kind"] = "dance"
        report = cinedeck.cinedeck_report(
            cinedeck.cinedeck_plan(bundle(lessons=bad)))
        self.assertIn("cinedeck-unknown-kind",
                      report["by_code"])

    def test_unknown_asset_blocks(self):
        bad = lessons()
        bad[0]["beats"][0]["asset_refs"] = ["ghost"]
        report = cinedeck.cinedeck_report(
            cinedeck.cinedeck_plan(bundle(lessons=bad)))
        self.assertIn("cinedeck-unknown-asset",
                      report["by_code"])

    def test_external_asset_blocks(self):
        ext = assets()
        ext[0]["url"] = "https://x.test/a.png"
        report = cinedeck.cinedeck_report(
            cinedeck.cinedeck_plan(bundle(assets=ext)))
        self.assertIn("cinedeck-external-asset",
                      report["by_code"])

    def test_over_budget_blocks(self):
        data = bundle()
        data["max_asset_bytes"] = 1000
        data["rendered"] = cinedeck.cinedeck_compile(
            data["title"], data["lessons"],
            data["duration_s"], captions=data["captions"],
            assets=data["assets"], max_asset_bytes=1000)
        report = cinedeck.cinedeck_report(
            cinedeck.cinedeck_plan(data))
        self.assertIn("cinedeck-asset-budget",
                      report["by_code"])

    def test_timeline_outside_blocks(self):
        report = cinedeck.cinedeck_report(
            cinedeck.cinedeck_plan(
                bundle(duration_s=10.0)))
        self.assertIn("cinedeck-timeline-outside",
                      report["by_code"])

    def test_tampered_rendered_blocks(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                title="tampered")
        report = cinedeck.cinedeck_report(
            cinedeck.cinedeck_plan(data))
        self.assertIn("cinedeck-rendered-mismatch",
                      report["by_code"])

    def test_failed_status_blocks(self):
        report = cinedeck.cinedeck_report(
            cinedeck.cinedeck_plan(bundle(status="failed")))
        self.assertIn("cinedeck-output-failed",
                      report["by_code"])

    def test_accepted_waiver(self):
        data = bundle(licence="MIT")
        data["accepted"] = [
            {"code": "cinedeck-licence",
             "reason": "owner reviewed"}]
        report = cinedeck.cinedeck_report(
            cinedeck.cinedeck_plan(data))
        self.assertNotIn("cinedeck-licence",
                         report["by_code"])

    def test_coverage_seven(self):
        cov = cinedeck.cinedeck_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)

    def test_text_first_line(self):
        text = cinedeck.cinedeck_text(
            cinedeck.cinedeck_plan(bundle()))
        self.assertIn("cinedeck", text.splitlines()[0])


class CinedeckHandlerTests(unittest.TestCase):
    def test_handler_measure(self):
        data = bundle()
        del data["rendered"]
        out = cinedeck.HANDLERS["film.cinedeck"](data)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["ok"])
        self.assertEqual(out["rendered"]["sha256"],
                         COMPILE_SHA)

    def test_handler_declared(self):
        out = cinedeck.HANDLERS["film.cinedeck"](bundle())
        self.assertEqual(out["mode"], "declared")

    def test_handler_rejects_non_dict(self):
        with self.assertRaises(ValueError):
            cinedeck.HANDLERS["film.cinedeck"]("nope")

    def test_demo_file_hash(self):
        with open("examples/cinedeck_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 252)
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
            report_sha(demo["cinedeck_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["cinedeck_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["cinedeck_failure"]),
            BAD_SHA)


class CinedeckRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.cinedeck", cinedeck.HANDLERS)
        self.assertIn("film.cinedeck", cinedeck.INFO)
        if "film.cinedeck" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 411)
            plan = core.plan(
                "عرض دروس سينمائي نبضات سرد "
                "cinedeck cinematic lesson deck")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.cinedeck", ids)


if __name__ == "__main__":
    unittest.main()
