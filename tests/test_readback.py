"""اختبارات بوابة film.readback (قراءة المخطط الراجعة).

نسخ إثبات القلم الحي نفسها (مخطط فجر: وكيل v1 ثم
إنسان v2 نقل/أعاد تسمية shots وأضاف publish+e4)؛
قاموس التقرير وهاشاته وSVG وPNG معاد إنتاجها
حرفيًا: الجيدة sha f7c243e8… والتحذيرية 32ca5d97…
(يتيم + منفصل) والسيئة c94bbc08… (خطآن وتحذير).
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, readback

PEN_GOOD_SHA = ("f7c243e826fc2befa860621b2f6c5a8990436"
                "725bc26e68e8415b299c47b1511")
PEN_WARN_SHA = ("32ca5d978aee7114e14fc3c8a48108d7c7343"
                "ff65fb4a4e6fe70919bd62803b2")
PEN_BAD_SHA = ("c94bbc08d8f1fb889162f1a1c207b6a9532cd"
               "c56c6010620e30abeaa4008944b")
PEN_SVG_SHA = ("f4fd0ac881e9fdf80b1adf2aa27175052578b2"
               "3571c9d2a9474698a3bc582933")
PEN_PNG_SHA = ("aa316b645dcd6a96d937ecd7fc4ca9d16b9f0f"
               "9b81ddf137354bc3a2cb80c981")


def _node(nid, label, x, y):
    return {"id": nid, "label": label, "x": x, "y": y,
            "w": 140, "h": 52}


def versions():
    agent = {
        "id": "v1", "author": "agent",
        "nodes": [_node("brief", "Brief", 40, 40),
                  _node("shots", "Shots", 260, 40),
                  _node("render", "Render", 480, 40),
                  _node("qa", "QA", 480, 180)],
        "edges": [
            {"id": "e1", "source": "brief",
             "target": "shots", "label": "plan"},
            {"id": "e2", "source": "shots",
             "target": "render"},
            {"id": "e3", "source": "render",
             "target": "qa"}]}
    human = {
        "id": "v2", "author": "human",
        "nodes": [_node("brief", "Brief", 40, 40),
                  _node("shots", "Shot list", 280, 70),
                  _node("render", "Render", 480, 40),
                  _node("qa", "QA", 480, 180),
                  _node("publish", "Publish", 700, 180)],
        "edges": agent["edges"] + [
            {"id": "e4", "source": "qa",
             "target": "publish"}]}
    return [agent, human]


def bundle(**over):
    data = {"film": {"name": "dawn-diagram"},
            "licence": "contract-only",
            "versions": versions(), "status": "completed",
            "accepted": []}
    data.update(over)
    try:
        data["rendered"] = readback.readback_compile(
            data["versions"],
            data.get("read_back_version"),
            data.get("outline_s", 3.0))
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def codes(result, severity=None):
    return {f["code"] for f in result["findings"]
            if severity is None
            or f["severity"] == severity}


class ReadbackCompileTests(unittest.TestCase):
    def test_proof_human_diff(self):
        req = readback.readback_compile(versions())
        self.assertEqual(req["sha256"], PEN_GOOD_SHA)
        st = req["stats"]
        self.assertEqual(st["read_back_version"], "v2")
        self.assertEqual(st["agent_version"], "v1")
        self.assertTrue(st["is_latest"])
        self.assertEqual((st["nodes"], st["edges"]), (5, 4))
        self.assertEqual(st["components"], 1)
        self.assertEqual(st["orphans"], [])
        self.assertEqual(st["change_count"], 3)
        self.assertEqual(st["outlined"], 3)
        self.assertEqual(st["undo_steps"], 1)
        self.assertEqual(req["diff"]["nodes_added"],
                         ["publish"])
        self.assertEqual(req["diff"]["edges_added"], ["e4"])

    def test_moved_and_relabelled_measured(self):
        req = readback.readback_compile(versions())
        moved = req["diff"]["nodes_moved"]
        self.assertEqual(len(moved), 1)
        self.assertEqual(moved[0]["id"], "shots")
        self.assertEqual(moved[0]["distance"], 36.06)
        self.assertEqual(
            req["diff"]["nodes_relabelled"],
            [{"id": "shots", "from": "Shots",
              "to": "Shot list"}])
        self.assertEqual(req["stats"]["change_bbox"],
                         [280.0, 70.0, 840.0, 232.0])

    def test_removed_and_retargeted(self):
        data = versions()
        data[1]["nodes"] = [
            n for n in data[1]["nodes"] if n["id"] != "qa"]
        data[1]["edges"] = [
            {"id": "e1", "source": "brief",
             "target": "shots", "label": "plan"},
            {"id": "e2", "source": "shots",
             "target": "render"},
            {"id": "e3", "source": "render",
             "target": "publish"}]
        req = readback.readback_compile(data)
        self.assertEqual(req["diff"]["nodes_removed"],
                         ["qa"])
        self.assertEqual(
            req["diff"]["edges_retargeted"][0]["to"],
            ["render", "publish"])

    def test_restore_pinned_to_agent(self):
        req = readback.readback_compile(versions())
        self.assertEqual(req["stats"]["restore_to"], "v1")
        self.assertEqual(req["stats"]["restore_sha256"],
                         req["versions"][0]["sha256"])
        self.assertNotEqual(req["versions"][0]["sha256"],
                            req["versions"][1]["sha256"])

    def test_invalid_inputs_refused(self):
        good = versions()
        bad_edge = versions()
        bad_edge[1]["edges"][0]["target"] = "ghost"
        dup = versions()
        dup[1]["nodes"].append(dict(dup[1]["nodes"][0]))
        for data in ([good[0]], bad_edge, dup):
            with self.assertRaises(ValueError):
                readback.readback_compile(data)
        with self.assertRaises(ValueError):
            readback.readback_compile(good, "v9")
        with self.assertRaises(ValueError):
            readback.readback_compile(good, None, 0)

    def test_svg_and_png(self):
        svg = readback.readback_svg_text(versions())
        self.assertEqual(
            hashlib.sha256(svg.encode()).hexdigest(),
            PEN_SVG_SHA)
        self.assertEqual(svg.count("<rect"), 6)
        self.assertEqual(svg.count("stroke-dasharray"), 2)
        png = readback.readback_png_bytes(versions())
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PEN_PNG_SHA)


class ReadbackGateTests(unittest.TestCase):
    def test_good_ships(self):
        result = readback.readback_check(
            readback.readback_plan(bundle()))
        self.assertTrue(result["ok"])
        self.assertTrue(result["readback_ready"])
        self.assertEqual(
            (result["errors"], result["warnings"]), (0, 0))
        self.assertEqual(result["facts"]["sha256"],
                         PEN_GOOD_SHA)

    def test_bad_blocks(self):
        result = readback.readback_check(
            readback.readback_plan(bundle(
                licence="GPL-3.0",
                read_back_version="v1")))
        self.assertFalse(result["ok"])
        self.assertEqual(result["errors"], 2)
        self.assertEqual(result["warnings"], 1)
        self.assertEqual(
            codes(result, "error"),
            {"readback-licence", "readback-stale"})
        self.assertEqual(result["facts"]["sha256"],
                         PEN_BAD_SHA)

    def test_warn_orphan_disconnected(self):
        data = versions()
        data[1]["nodes"].append(
            {"id": "idea", "label": "Idea", "x": 40,
             "y": 300, "w": 140, "h": 52})
        result = readback.readback_check(
            readback.readback_plan(bundle(versions=data)))
        self.assertTrue(result["ok"])
        self.assertEqual(
            codes(result, "warning"),
            {"readback-orphans", "readback-disconnected"})
        self.assertEqual(result["facts"]["sha256"],
                         PEN_WARN_SHA)

    def test_undeclared_film_and_status(self):
        result = readback.readback_check(
            readback.readback_plan(bundle(
                film={}, status="failed")))
        self.assertIn("readback-film-undeclared",
                      codes(result, "error"))
        self.assertIn("readback-output-failed",
                      codes(result, "error"))
        result = readback.readback_check(
            readback.readback_plan(bundle(
                status="shipped")))
        self.assertIn("readback-status-unknown",
                      codes(result, "error"))

    def test_no_human_edit_and_unlabelled(self):
        data = versions()
        data[1]["author"] = "agent"
        data[1]["nodes"][0]["label"] = ""
        result = readback.readback_check(
            readback.readback_plan(bundle(versions=data)))
        self.assertIn("readback-no-human-edit",
                      codes(result, "warning"))
        self.assertIn("readback-unlabelled",
                      codes(result, "warning"))

    def test_rendered_mismatch_and_incomplete(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                versions=[])
        result = readback.readback_check(
            readback.readback_plan(data))
        self.assertIn("readback-rendered-mismatch",
                      codes(result, "error"))
        self.assertFalse(result["readback_ready"])
        data = bundle()
        del data["rendered"]
        result = readback.readback_check(
            readback.readback_plan(data))
        self.assertFalse(result["complete"])
        self.assertFalse(result["readback_ready"])

    def test_invalid_input_finding(self):
        result = readback.readback_check(
            readback.readback_plan(bundle(
                versions=versions()[:1])))
        self.assertIn("readback-invalid-input",
                      codes(result, "error"))

    def test_accepted_waiver(self):
        data = versions()
        data[1]["nodes"].append(
            {"id": "idea", "label": "Idea", "x": 40,
             "y": 300, "w": 140, "h": 52})
        waived = readback.readback_check(
            readback.readback_plan(bundle(
                versions=data,
                accepted=[{
                    "code": "readback-orphans",
                    "reason": "idea parked"},
                    {"code": "readback-disconnected",
                     "reason": "idea parked"}])))
        self.assertEqual(waived["warnings"], 0)
        self.assertEqual(
            waived["waived"],
            ["readback-disconnected", "readback-orphans"])
        bad = readback.readback_check(
            readback.readback_plan(bundle(
                versions=data,
                accepted=[{"code": "readback-orphans"},
                          {"code": "readback-nope",
                           "reason": "x"}])))
        self.assertIn("readback-accept-no-reason",
                      codes(bad, "error"))
        self.assertIn("readback-accept-unknown-code",
                      codes(bad, "error"))

    def test_check_rederives_and_rejects_foreign(self):
        plan = readback.readback_plan(
            bundle(licence="GPL-3.0"))
        plan["findings"] = []
        self.assertEqual(
            readback.readback_check(plan)["errors"], 1)
        with self.assertRaises(ValueError):
            readback.readback_check({"kind": "snaplook"})
        with self.assertRaises(ValueError):
            readback.readback_plan("nope")

    def test_report_and_text(self):
        plan = readback.readback_plan(bundle())
        self.assertEqual(
            readback.readback_report(plan)["by_code"], {})
        self.assertIn("SHIPS", readback.readback_text(plan))
        coverage = readback.readback_coverage()
        self.assertEqual(coverage["enforced"], 6)
        self.assertEqual(coverage["guarantees"][0],
                         "declared")


class ReadbackRegistrationTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.readback", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 282)

    def test_measure_mode(self):
        payload = bundle()
        del payload["rendered"]
        out = core.HANDLERS["film.readback"](payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["readback_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_GOOD_SHA)

    def test_declared_mode(self):
        out = core.HANDLERS["film.readback"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"], "film.readback")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            core.HANDLERS["film.readback"]({"film": {}})

    def test_demo_file_hash(self):
        with open("examples/readback_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 206)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"],
            PEN_GOOD_SHA)
        self.assertEqual(
            demo["readback_warnings"]["facts"]["sha256"],
            PEN_WARN_SHA)
        self.assertEqual(demo["readback_failure"]["errors"],
                         2)
        self.assertEqual(
            demo["readback_failure"]["facts"]["sha256"],
            PEN_BAD_SHA)


if __name__ == "__main__":
    unittest.main()
