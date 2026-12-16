"""رحلة الوردة: requirements -> machine check -> mind map -> compose -> proposal -> revise/approve -> gate."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from white_rose import core, journey

ROOT = Path(__file__).resolve().parent.parent
WISH = "عايز ريل دعاء 20 ثانية بالحبر والقلم الحي، كلام عربي متزامن مع الصوت، وخاتمة فيها حسابي"
BEATS = [{"title": "الافتتاح", "visual": "ورقة بيضا والقلم يرسم أفق مدينة", "camera": "ثابتة", "text": "اللهم"},
         {"title": "الدعاء", "visual": "نقطة حبر تتفتح لهلال", "camera": "دفع بطيء للأمام", "text": "يا رب", "weight": 2},
         {"title": "الخاتمة", "visual": "الحبر يكتب اسم الحساب", "camera": "اقتراب", "text": "@elkosif"}]


class JourneyTests(unittest.TestCase):
    def test_registered(self):
        for cid in journey.HANDLERS:
            self.assertIn(cid, core.HANDLERS)
        self.assertEqual(len(journey.journey_map()["steps"]), 11)

    def test_requirements_and_machine_check(self):
        req = core.execute("journey.requirements", {})["result"]
        kinds = {i["kind"] for i in req["items"]}
        self.assertTrue({"runtime", "python", "program", "skill"} <= kinds)
        self.assertTrue(any(i["need"] == "owner" for i in req["items"]))
        self.assertTrue(any(i["id"] == "Pillow" and i["need"] == "required" for i in req["items"]))
        with tempfile.TemporaryDirectory() as tmp:  # empty skills dir: external/owner skills reported missing, never installed
            chk = core.execute("journey.machine_check", {"skills_dirs": [tmp]})["result"]
            self.assertTrue(chk["ready"])
            self.assertTrue(all(not s["installed"] for s in chk["owner_skills"]))
            self.assertIn("el-ragel-wel-sit", chk["install_hints_need_owner_yes"])
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_mind_map_covers_every_capability(self):
        mm = core.execute("journey.mind_map", {"full": True})["result"]
        ids = [i for t in mm["themes"] for i in t["all_ids"]]
        self.assertEqual(sorted(ids), sorted(core.HANDLERS))
        self.assertEqual(mm["total"], len(core.HANDLERS))
        self.assertTrue(all(len(c["line"]) <= 70 for t in mm["themes"] for c in t["top"]))
        self.assertIn("<svg", mm["html"])
        self.assertTrue(mm["mermaid"].startswith("mindmap"))
        # financial audit stays separate from media (AGENTS.md)
        biz = next(t for t in mm["themes"] if t["id"] == "business")
        self.assertIn("audit.trial_balance", biz["all_ids"])

    def test_compose_is_small_staged_and_follows_house_rules(self):
        mix = core.execute("journey.compose", {"wish": WISH})["result"]
        ids = [c["id"] for g in mix["stages"] for c in g["capabilities"]]
        self.assertIn("direct.production_brief", ids)
        self.assertIn("think.book_rules", ids)
        self.assertIn("edit.delivery_check", ids)
        self.assertTrue(all(len(g["capabilities"]) <= 3 for g in mix["stages"]))
        self.assertEqual(mix["stages"][0]["input"], "wish")
        for a, b in zip(mix["stages"], mix["stages"][1:]):
            self.assertEqual(b["input"], a["output"])
        self.assertEqual(mix["status"], "proposed_not_executed")
        with self.assertRaises(ValueError):
            journey.compose({"wish": ""})

    def test_proposal_revise_approve_gate(self):
        p = core.execute("journey.proposal", {"wish": WISH, "beats": BEATS, "duration_s": 20})["result"]
        self.assertEqual(p["storyboard"][-1]["end_s"], 20.0)
        self.assertEqual(p["storyboard"][1]["end_s"] - p["storyboard"][1]["start_s"], 10.0)
        self.assertFalse(p["report"]["storyboard_is_draft"])
        self.assertIn("approval_digest", p["html"].replace(p["approval_digest"], "approval_digest"))
        # no approval from vague words, or from a tampered proposal
        with self.assertRaises(ValueError):
            journey.approve({"proposal": p, "owner_words": "شكله حلو"})
        bad = json.loads(json.dumps(p)); bad["plan"][0]["capabilities"].append("render.sovereign_reel_mp4")
        with self.assertRaises(ValueError):
            journey.approve({"proposal": bad, "owner_words": "موافق"})
        a1 = journey.approve({"proposal": p, "owner_words": "موافق"})
        self.assertTrue(journey.gate({"proposal": p, "approval": a1})["open"])
        self.assertFalse(journey.gate({"proposal": p, "approval": a1, "capability": "audit.sample"})["open"])
        # changing one panel makes a new version and voids the old approval
        r = journey.revise({"proposal": p, "target": "panel:2", "change": "نجمة بدل الهلال"})
        self.assertEqual(r["version"], 2)
        self.assertEqual(r["storyboard"][1]["visual"], "نجمة بدل الهلال")
        self.assertEqual(r["storyboard"][1]["on_screen_text"], "يا رب")
        self.assertFalse(journey.gate({"proposal": r, "approval": a1})["open"])
        r2 = journey.revise({"proposal": r, "target": "other", "change": "ضيف موسيقى هادية"})
        self.assertIn("موسيقى", r2["mix"]["wish"])
        with self.assertRaises(ValueError):
            journey.revise({"proposal": r, "target": "panel:9", "change": "x"})

    def test_self_review_criticises_the_plan(self):
        p = journey.proposal({"wish": WISH, "beats": BEATS, "duration_s": 20})
        rv = p["self_review"]
        self.assertEqual(rv["approval_digest"], p["approval_digest"])
        self.assertEqual(rv["verdict"], "ready_to_show")
        self.assertTrue(any(i["code"] == "text_needs_owner" for i in rv["issues"]))
        self.assertTrue({"video", "captions"} <= {x["want"] for x in rv["premortem"]})
        self.assertIn("مراجعتي لنفسي", p["html"])
        draft = journey.proposal({"wish": WISH})["self_review"]
        self.assertTrue(any(i["code"] == "draft_storyboard" for i in draft["issues"]))
        self.assertLess(draft["score_10"], rv["score_10"])
        # a plan that drops the house rules or misses a wanted stage is "fix_first"
        bad = json.loads(json.dumps(p))
        bad["plan"] = [s for s in bad["plan"] if "think.book_rules" not in s["capabilities"]]
        bad["mix"]["stages"] = [g for g in bad["mix"]["stages"] if g["theme"] != "text"]
        bad_rv = journey.self_review({"proposal": bad})
        self.assertEqual(bad_rv["verdict"], "fix_first")
        self.assertTrue({"house_rules", "uncovered_captions"} <= {i["code"] for i in bad_rv["issues"]})

    def test_final_review_needs_evidence_and_self_critique(self):
        p = journey.proposal({"wish": WISH, "beats": BEATS, "duration_s": 20})
        a = journey.approve({"proposal": p, "owner_words": "موافق"})
        qs = [q["id"] for q in p["self_review"]["critic_questions_for_final_review"]]
        empty = journey.final_review({"proposal": p, "approval": a})
        self.assertFalse(empty["deliver"])
        no_ev = journey.final_review({"proposal": p, "approval": a, "answers": {q: {"passed": True} for q in qs},
                                      "weakest": "الخاتمة سريعة شوية", "next_time": "أطوّل الخاتمة ثانية"})
        self.assertFalse(no_ev["deliver"])
        good = {q: {"passed": True, "evidence": f"ملف qa/{q}.json اتقاس"} for q in qs}
        no_critique = journey.final_review({"proposal": p, "approval": a, "answers": good})
        self.assertFalse(no_critique["deliver"])
        self.assertLessEqual(no_critique["score_10"], 6.0)
        bad_size = journey.final_review({"proposal": p, "approval": a, "answers": good,
                                         "output": {"duration_s": 20.02, "width": 720, "height": 1280, "audio_identical": True},
                                         "weakest": "الخاتمة سريعة شوية", "next_time": "أطوّل الخاتمة ثانية"})
        self.assertFalse(bad_size["deliver"])
        ok = journey.final_review({"proposal": p, "approval": a, "answers": good,
                                   "output": {"duration_s": 20.02, "width": 1080, "height": 1920, "audio_identical": True},
                                   "weakest": "الخاتمة سريعة شوية", "next_time": "أطوّل الخاتمة ثانية"})
        self.assertTrue(ok["deliver"], ok["open_items"])
        self.assertEqual(ok["score_10"], 10.0)
        other = journey.proposal({"wish": WISH + " بسرعة", "duration_s": 20})
        stale = journey.final_review({"proposal": other, "approval": a, "answers": good,
                                      "weakest": "الخاتمة سريعة شوية", "next_time": "أطوّل الخاتمة ثانية"})
        self.assertFalse(stale["deliver"])

    def test_every_wanted_output_gets_a_stage(self):
        # regression: «فيلم 3D» once produced a plan with no 3D stage; the self-review caught it
        mix = journey.compose({"wish": "فيلم 3D في بلندر لعربية بتتفكك"})
        themes = [g["theme"] for g in mix["stages"]]
        self.assertIn("three", themes)
        three = next(g for g in mix["stages"] if g["theme"] == "three")
        self.assertEqual(three["capabilities"][0]["id"], "film.blender_connect")
        rv = journey.self_review({"proposal": journey.proposal({"mix": mix})})
        self.assertFalse(any(i["code"].startswith("uncovered_") for i in rv["issues"]))

    def test_blocking_is_per_capability_not_per_group(self):
        # regression: a missing optional program once blocked a whole group (dot -> all of think.*)
        self.assertEqual(journey._programs_used("think.book_rules", ["dot", "blender"]), [])
        self.assertEqual(journey._programs_used("film.blender_connect", ["blender"]), ["blender"])

    def test_default_storyboard_is_marked_draft(self):
        p = journey.proposal({"wish": WISH})
        self.assertTrue(p["report"]["storyboard_is_draft"])

    def test_cli_writes_new_files_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = lambda *a: subprocess.run([sys.executable, "start.py", "journey", *a, "--dir", tmp],
                                            cwd=ROOT, capture_output=True, text=True, stdin=subprocess.DEVNULL)
            self.assertEqual(run("map").returncode, 0)
            self.assertEqual(run("propose", "--wish", WISH, "--duration", "20").returncode, 0)
            self.assertEqual(run("revise", "--target", "panel:1", "--change", "فجر").returncode, 0)
            self.assertEqual(run("gate").returncode, 3)
            self.assertEqual(run("approve", "--words", "موافق").returncode, 0)
            self.assertEqual(run("gate").returncode, 0)
            self.assertNotEqual(run("approve", "--words", "موافق").returncode, 0)  # approval_v2 exists: never overwritten
            names = sorted(p.name for p in Path(tmp).iterdir())
            self.assertEqual(names, ["approval_v2.json", "mind_map_1.html", "mind_map_1.md", "proposal_v1.html",
                                     "proposal_v1.json", "proposal_v2.html", "proposal_v2.json"])


if __name__ == "__main__":
    unittest.main()
