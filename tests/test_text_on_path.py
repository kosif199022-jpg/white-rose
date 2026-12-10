"""اختبارات بوابة النص على مسار film.text_on_path
(دلتا القلم بعد d4160c6 حتى 13f6ec7)."""

import hashlib
import json
import math
import unittest

from white_rose import core, text_on_path


def words():
    return "اللهم اني اسالك العفو والعافية".split()


def widths():
    # عروض مقاسة من خط القلم كما نُشرت مدوّرة في اختباراته
    return [78.14, 49.45, 104.61, 77.0, 119.84]


def arc(width=900, height=170):
    return [(40 + width * t, 340 - height * math.sin(math.pi * t))
            for t in (i / 60 for i in range(61))]


def bundle(measured=None, **over):
    base = {"film": {"name": "dua-reel-v3"},
            "source": {"words": words(), "path": "dawn-arc"},
            "measured": measured if measured is not None
            else text_on_path.text_on_path_layout(
                words(), arc(), widths_px=widths(), font_px=52)}
    base.update(over)
    return base


def codes(plan):
    return [f["code"] for f in plan["findings"]]


class LayoutTests(unittest.TestCase):
    def test_rtl_arc_facts_match_pen_demo(self):
        m = bundle()["measured"]
        self.assertEqual(m["status"], "completed")
        self.assertEqual(m["word_count"], 5)
        self.assertEqual(m["path_length_px"], 974.63)
        # 501.84 لا 501.85: العروض المنشورة مدوّرة لخانتين
        self.assertEqual(m["text_width_px"], 501.84)
        self.assertEqual(m["overflow_px"], 0.0)
        self.assertEqual(m["coverage"], 0.5149)
        self.assertEqual(m["max_angle_deg"], 21.07)
        self.assertEqual(m["max_turn_deg"], 12.32)
        self.assertEqual(m["direction"], "rtl")
        self.assertEqual([p["word"] for p in m["placements"]],
                         words())

    def test_rtl_first_word_furthest_along_path(self):
        m = bundle()["measured"]
        self.assertGreater(m["placements"][0]["s_start"],
                           m["placements"][-1]["s_start"])
        by_path = sorted(m["placements"],
                         key=lambda p: p["s_start"])
        self.assertEqual([p["word"] for p in by_path],
                         list(reversed(words())))
        for prev, nxt in zip(by_path, by_path[1:]):
            self.assertAlmostEqual(
                nxt["s_start"] - prev["s_end"], 18.2, places=1)

    def test_ltr_flat_path(self):
        m = text_on_path.text_on_path_layout(
            ["a", "b"], [(0, 0), (500, 0)],
            widths_px=[50, 50], direction="ltr")
        self.assertLess(m["placements"][0]["s_start"],
                        m["placements"][1]["s_start"])
        self.assertEqual(m["max_angle_deg"], 0.0)
        self.assertEqual(m["max_turn_deg"], 0.0)

    def test_angle_normalised_never_upside_down(self):
        # مسار راجع لليسار: المماس ~180 يجب أن يُطبَّع لقرب 0
        m = text_on_path.text_on_path_layout(
            ["يا", "رب"], [(500, 100), (0, 110)],
            widths_px=[60, 60])
        for p in m["placements"]:
            self.assertGreater(p["angle_deg"], -90.0)
            self.assertLessEqual(p["angle_deg"], 90.0)
            self.assertLess(abs(p["angle_deg"]), 5.0)

    def test_align_start_and_center(self):
        centered = bundle()["measured"]
        started = text_on_path.text_on_path_layout(
            words(), arc(), widths_px=widths(), font_px=52,
            align="start")
        last = min(p["s_start"] for p in started["placements"])
        self.assertEqual(last, 0.0)
        self.assertGreater(
            min(p["s_start"] for p in centered["placements"]), 0.0)

    def test_estimated_widths_ignore_diacritics(self):
        plain = text_on_path.text_on_path_layout(
            ["اسالك"], [(0, 0), (500, 0)], font_px=52)
        vocalised = text_on_path.text_on_path_layout(
            ["أَسْأَلُكَ"], [(0, 0), (500, 0)], font_px=52)
        self.assertEqual(plain["placements"][0]["width_px"],
                         vocalised["placements"][0]["width_px"])
        self.assertEqual(plain["placements"][0]["width_px"],
                         round(5 * 0.55 * 52, 2))

    def test_words_as_string_and_dict_points(self):
        m = text_on_path.text_on_path_layout(
            "يا رب العالمين",
            [{"x": 0, "y": 0}, {"x": 600, "y": 0}], font_px=40)
        self.assertEqual(m["word_count"], 3)
        self.assertEqual(m["status"], "completed")

    def test_overflow_measured_not_hidden(self):
        m = text_on_path.text_on_path_layout(
            words(), [(0, 0), (300, 0)],
            widths_px=widths(), font_px=52)
        self.assertEqual(m["status"], "completed")
        self.assertGreater(m["overflow_px"], 0.0)
        self.assertGreater(m["coverage"], 1.0)

    def test_sha_pins_placements_and_deterministic(self):
        m = bundle()["measured"]
        canonical = json.dumps(m["placements"], sort_keys=True,
                               separators=(",", ":"),
                               ensure_ascii=False)
        self.assertEqual(m["sha256"], hashlib.sha256(
            canonical.encode("utf-8")).hexdigest())
        self.assertEqual(bundle()["measured"], m)

    def test_empty_short_and_zero_path_failed(self):
        self.assertEqual(text_on_path.text_on_path_layout(
            [], [(0, 0), (1, 1)])["status"], "failed")
        self.assertEqual(text_on_path.text_on_path_layout(
            words(), [(0, 0)])["status"], "failed")
        self.assertEqual(text_on_path.text_on_path_layout(
            words(), [(5, 5), (5, 5)])["status"], "failed")

    def test_bad_inputs_rejected(self):
        with self.assertRaises(ValueError):
            text_on_path.text_on_path_layout(
                words(), arc(), widths_px=[10, 10])
        with self.assertRaises(ValueError):
            text_on_path.text_on_path_layout(
                words(), arc(), widths_px=[0] * 5)
        with self.assertRaises(ValueError):
            text_on_path.text_on_path_layout(
                words(), [(0, 0), ("x", 1)])
        with self.assertRaises(ValueError):
            text_on_path.text_on_path_layout(
                words(), arc(), direction="sideways")
        with self.assertRaises(ValueError):
            text_on_path.text_on_path_layout(
                words(), arc(), font_px=float("nan"))
        with self.assertRaises(ValueError):
            text_on_path.text_on_path_layout(
                words(), arc(), gap_px=-1)


class GateTests(unittest.TestCase):
    def test_good_bundle_ready(self):
        plan = text_on_path.text_on_path_plan(bundle())
        self.assertEqual(plan["errors"], 0)
        self.assertEqual(plan["warnings"], 0)
        self.assertIs(plan["text_on_path_ready"], True)
        self.assertIs(plan["text_on_path_verified"], True)
        self.assertEqual(plan["facts"]["word_count"], 5)
        self.assertEqual(plan["facts"]["coverage"], 0.5149)

    def test_undeclared_film_path_words(self):
        plan = text_on_path.text_on_path_plan(bundle(
            film={"name": ""},
            source={"words": [], "path": ""}))
        self.assertIn("text-path-film-undeclared", codes(plan))
        self.assertIn("text-path-path-undeclared", codes(plan))
        self.assertIn("text-path-words-undeclared", codes(plan))
        self.assertIs(plan["complete"], False)
        self.assertIs(plan["text_on_path_ready"], False)

    def test_synthetic_failure_eight_errors(self):
        measured = {
            "status": "failed", "word_count": 5,
            "path_length_px": 300.0, "text_width_px": 520.0,
            "overflow_px": 220.0, "coverage": 1.73,
            "max_angle_deg": 80.0, "max_turn_deg": 70.0,
            "direction": "rtl",
            "placements": [{"word": "شيء", "index": 0, "x": 10,
                            "y": 10, "angle_deg": 80.0,
                            "s_start": 0, "s_end": 90,
                            "width_px": 90}],
            "sha256": "0" * 64}
        plan = text_on_path.text_on_path_plan(bundle(
            measured=measured, film={"name": ""},
            source={"words": words(), "path": ""}))
        self.assertEqual(plan["errors"], 8)
        self.assertEqual(plan["warnings"], 0)
        self.assertIs(plan["ok"], False)
        self.assertIs(plan["complete"], False)

    def test_coverage_tight_warning_pulls_readiness(self):
        measured = text_on_path.text_on_path_layout(
            words(), arc(width=520, height=60),
            widths_px=widths(), font_px=52)
        self.assertEqual(measured["coverage"], 0.9351)
        self.assertEqual(measured["path_length_px"], 536.68)
        plan = text_on_path.text_on_path_plan(
            bundle(measured=measured))
        self.assertEqual(codes(plan),
                         ["text-path-coverage-tight"])
        self.assertIs(plan["ok"], True)
        self.assertIs(plan["text_on_path_ready"], False)
        self.assertIs(plan["complete"], True)

    def test_angle_and_turn_warnings_and_errors(self):
        measured = dict(bundle()["measured"])
        measured["max_angle_deg"] = 40.0
        measured["max_turn_deg"] = 30.0
        plan = text_on_path.text_on_path_plan(
            bundle(measured=measured))
        self.assertIn("text-path-angle", codes(plan))
        self.assertIn("text-path-turn", codes(plan))
        measured["max_angle_deg"] = 61.0
        measured["max_turn_deg"] = 46.0
        plan = text_on_path.text_on_path_plan(
            bundle(measured=measured))
        self.assertIn("text-path-angle-steep", codes(plan))
        self.assertIn("text-path-turn-sharp", codes(plan))

    def test_overlap_error(self):
        measured = dict(bundle()["measured"])
        placements = [dict(p) for p in measured["placements"]]
        placements[1]["s_start"] = placements[2]["s_start"] + 1
        measured["placements"] = placements
        measured["sha256"] = text_on_path._placements_hash(
            placements)
        plan = text_on_path.text_on_path_plan(
            bundle(measured=measured))
        self.assertIn("text-path-overlap", codes(plan))

    def test_verbatim_mismatch(self):
        measured = dict(bundle()["measured"])
        placements = [dict(p) for p in measured["placements"]]
        placements[0]["word"] = "شيء"
        measured["placements"] = placements
        measured["sha256"] = text_on_path._placements_hash(
            placements)
        plan = text_on_path.text_on_path_plan(
            bundle(measured=measured))
        self.assertIn("text-path-verbatim-mismatch", codes(plan))
        self.assertIs(plan["complete"], False)

    def test_sha_tamper_blocked(self):
        measured = dict(bundle()["measured"])
        placements = [dict(p) for p in measured["placements"]]
        placements[0]["x"] = 0.0
        measured["placements"] = placements
        plan = text_on_path.text_on_path_plan(
            bundle(measured=measured))
        self.assertEqual(codes(plan), ["text-path-sha-mismatch"])

    def test_status_unknown(self):
        measured = dict(bundle()["measured"])
        measured["status"] = "running"
        plan = text_on_path.text_on_path_plan(
            bundle(measured=measured))
        self.assertIn("text-path-status-unknown", codes(plan))

    def test_accepted_waives_but_not_verified(self):
        measured = text_on_path.text_on_path_layout(
            words(), arc(width=520, height=60),
            widths_px=widths(), font_px=52)
        plan = text_on_path.text_on_path_plan(bundle(
            measured=measured,
            accepted=[{"code": "text-path-coverage-tight",
                       "reason": "checked on sheet"}]))
        self.assertEqual(plan["waived"],
                         ["text-path-coverage-tight"])
        self.assertEqual(plan["warnings"], 0)
        self.assertIs(plan["text_on_path_ready"], False)

    def test_accepted_needs_reason_and_known_code(self):
        plan = text_on_path.text_on_path_plan(bundle(accepted=[
            {"code": "text-path-coverage-tight", "reason": ""},
            {"code": "text-path-nope", "reason": "سبب"}]))
        self.assertIn("text-path-accept-no-reason", codes(plan))
        self.assertIn("text-path-accept-unknown-code", codes(plan))

    def test_check_rederives_and_coverage(self):
        plan = text_on_path.text_on_path_plan(bundle())
        result = text_on_path.text_on_path_check(plan)
        self.assertIs(result["text_on_path_ready"], True)
        self.assertEqual(result["coverage"]["total"], 6)
        self.assertEqual(result["coverage"]["enforced"], 6)
        self.assertEqual(result["coverage"]["guarantees"],
                         ["declared", "fit", "spacing", "angle",
                          "verbatim", "output"])
        with self.assertRaises(ValueError):
            text_on_path.text_on_path_check({"kind": "other"})

    def test_report_and_text(self):
        report = text_on_path.text_on_path_report(
            text_on_path.text_on_path_plan(bundle()))
        self.assertEqual(report["by_code"], {})
        self.assertIn("SHIPS", report["text"])


class HandlerTests(unittest.TestCase):
    def test_handler_layout_mode(self):
        result = core.execute("film.text_on_path", {
            "film": {"name": "dua-reel-v3"},
            "source": {"words": words(), "path": "dawn-arc"},
            "path_points": arc(), "widths_px": widths(),
            "font_px": 52})
        self.assertEqual(result["capability"], "film.text_on_path")
        body = result["result"]
        self.assertEqual(body["mode"], "layout")
        self.assertIs(body["text_on_path_ready"], True)
        self.assertEqual(len(body["placements"]), 5)
        self.assertEqual(body["placements"][0]["word"], "اللهم")

    def test_handler_layout_from_words_string(self):
        result = core.execute("film.text_on_path", {
            "film": {"name": "dua-reel-v3"},
            "source": {"path": "dawn-arc"},
            "words": " ".join(words()),
            "path_points": arc(), "widths_px": widths(),
            "font_px": 52})
        self.assertIs(result["result"]["text_on_path_ready"], True)

    def test_handler_declared_mode(self):
        result = core.execute("film.text_on_path", bundle())
        self.assertEqual(result["result"]["mode"], "declared")
        self.assertIs(result["result"]["text_on_path_ready"], True)

    def test_handler_rejects_empty(self):
        with self.assertRaises(ValueError):
            core.execute("film.text_on_path",
                         {"film": {"name": "x"}})

    def test_registered_and_planned(self):
        self.assertIn("film.text_on_path", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 155)
        plan = core.plan("نص الدعاء على قوس منحنى")
        self.assertIn("film.text_on_path",
                      [s["id"] for s in plan["steps"]])
        plan = core.plan("text on path arc layout")
        self.assertIn("film.text_on_path",
                      [s["id"] for s in plan["steps"]])


if __name__ == "__main__":
    unittest.main()
