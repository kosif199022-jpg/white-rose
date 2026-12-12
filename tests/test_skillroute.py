"""اختبارات بوابة film.skillroute (كتالوج مهارات وتوجيه).

مقطع إثبات القلم الحي نفسه (skillroute-demo: خمس
مهارات مؤهل منها 4، بحث «extract pdf tables» نتيجته
pdf-analyzer ثم excel-processor، وخطة دنيا
data-visualizer + pdf-analyzer لقدرتي dashboards و
pdf-extract، وتثبيت لأداتين بأربعة مسارات)؛ حقائق
الإثبات معاد إنتاجها بالهاش: التجميع والجيدة
والسيئة (رخصة Apache-2.0 وفهرس فيه شبح) وSVG
والبيان وتصدير JSON/CSV ولوحة PNG كلها مطابقة
لتشغيل وحدة القلم وملف لوحته المنشور. التحذيرية
خاصة بالوردة (تثبيت لأداة واحدة؛ القلم لا تحذير
عنده) وموثّقة. عدّاد HANDLERS لا يوضع هنا —
الوالد يحدّث العدّادات مركزيًا بعد الشرائح.
"""
import copy
import hashlib
import json
import unittest

from white_rose import skillroute

GOOD_SHA = "30b907615e79209639efc530078d5f8666f3d34add78bd00906598c242c46dbd"
BAD_SHA = "3db236df4ed7204b3d579169c4d10b8db1d7771ada35ff20ba9075bc15a69a2e"
WARN_SHA = "8f65cf4fb11774b8b448b0bfdd3edaba647297fd5136ef267ec0c97051757f93"
COMPILE_SHA = "c09fea9cbc562ad05222bccb7fae8dbf9ad5cbc101b40240cdab158c527cda22"
SVG_SHA = "09e9e3a5"
MANIFEST_SHA = "f54398aa"
EXPORT_JSON_SHA = "a5dc960a"
EXPORT_CSV_SHA = "97fae34b"
PNG_SHA = "271c024915fd38c3d5e831ed71abf0f8c7ee11ed3bd85b1eb8fd46e9847a1c23"


def entry(name, category, description, triggers,
          capabilities, score):
    return {"name": name, "category": category,
            "description": description,
            "triggers": triggers,
            "capabilities": capabilities,
            "tools": ["claude-code", "codex"],
            "licence": "Apache-2.0",
            "path": "skills/%s/SKILL.md" % name,
            "files": ["SKILL.md"], "score": score}


def catalog():
    return [
        entry("pdf-analyzer", "Documents",
              "Extract text and tables from PDF files",
              ["pdf", "extract"], ["pdf-extract", "tables"],
              88),
        entry("excel-processor", "Data",
              "Read and generate Excel files",
              ["excel", "spreadsheet"], ["tables", "charts"],
              82),
        entry("data-visualizer", "Data",
              "Build charts and dashboards",
              ["chart", "visualize"],
              ["charts", "dashboards"], 91),
        entry("code-reviewer", "Development",
              "Review code changes", ["review", "code"],
              ["code-review"], 95),
        entry("whisper-transcriber", "Media",
              "Transcribe audio to text",
              ["transcribe", "audio"], ["transcription"],
              40)]


INDEX = ["code-reviewer", "data-visualizer",
         "excel-processor", "pdf-analyzer",
         "whisper-transcriber"]
SEARCH = {"query": "extract pdf tables", "limit": 5,
          "results": ["pdf-analyzer", "excel-processor"]}
TASK = {"required": ["pdf-extract", "dashboards"],
        "plan": ["data-visualizer", "pdf-analyzer"]}
INSTALL = {
    "tools": ["claude-code", "cursor"],
    "paths": [".claude/skills/data-visualizer/SKILL.md",
              ".claude/skills/pdf-analyzer/SKILL.md",
              ".cursor/skills/data-visualizer/SKILL.md",
              ".cursor/skills/pdf-analyzer/SKILL.md"]}


def bundle(**over):
    data = {"board": {"name": "skillroute-demo"},
            "licence": "contract-only",
            "title": "skillroute-demo",
            "catalog": catalog(), "index": list(INDEX),
            "search": copy.deepcopy(SEARCH),
            "task": copy.deepcopy(TASK),
            "install": copy.deepcopy(INSTALL),
            "status": "completed", "accepted": []}
    data.update(over)
    data["rendered"] = skillroute.skillroute_compile(
        data["title"], data["catalog"], data["index"],
        data["search"], data["task"], data["install"])
    return data


def compile_args():
    return ("skillroute-demo", catalog(), list(INDEX),
            copy.deepcopy(SEARCH), copy.deepcopy(TASK),
            copy.deepcopy(INSTALL))


def report_of(data):
    return skillroute.skillroute_report(
        skillroute.skillroute_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class SkillrouteCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = skillroute.skillroute_compile(*compile_args())
        self.assertEqual(out["sha256"], COMPILE_SHA)
        self.assertEqual(out["render_sha256"], PNG_SHA)
        self.assertEqual(out["stats"]["skills"], 5)
        self.assertEqual(out["stats"]["eligible"], 4)
        self.assertEqual(out["stats"]["plan"],
                         ["data-visualizer", "pdf-analyzer"])
        self.assertTrue(out["stats"]["route_ready"])

    def test_search_plan_install_units(self):
        self.assertEqual(skillroute.skillroute_search(
            catalog(), "extract pdf tables"),
            ["pdf-analyzer", "excel-processor"])
        plan, uncovered = skillroute.skillroute_minimal_plan(
            catalog(), ["pdf-extract", "dashboards"])
        self.assertEqual(plan,
                         ["data-visualizer", "pdf-analyzer"])
        self.assertEqual(uncovered, [])
        plan, uncovered = skillroute.skillroute_minimal_plan(
            catalog(), ["transcription"])
        self.assertEqual(plan, [])
        self.assertEqual(uncovered, ["transcription"])
        self.assertEqual(
            skillroute.skillroute_install_paths(
                ["pdf-analyzer"], ["codex"]),
            [".codex/skills/pdf-analyzer/SKILL.md"])

    def test_exports_proof(self):
        cases = (
            (skillroute.skillroute_svg_text, SVG_SHA),
            (skillroute.skillroute_manifest_text,
             MANIFEST_SHA),
            (skillroute.skillroute_export_json_text,
             EXPORT_JSON_SHA),
            (skillroute.skillroute_export_csv_text,
             EXPORT_CSV_SHA))
        for fn, want in cases:
            digest = hashlib.sha256(
                fn(*compile_args()).encode()).hexdigest()
            self.assertTrue(digest.startswith(want), fn)

    def test_png_board(self):
        png = skillroute.skillroute_png_bytes(*compile_args())
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            skillroute.skillroute_compile("", catalog())
        with self.assertRaises(ValueError):
            skillroute.skillroute_compile("x", [])
        with self.assertRaises(ValueError):
            skillroute.skillroute_compile(
                "x", catalog(), width=100, height=100)

    def test_deepcopy_isolation(self):
        cat = catalog()
        snapshot = copy.deepcopy(cat)
        skillroute.skillroute_compile(
            "skillroute-demo", cat, list(INDEX),
            copy.deepcopy(SEARCH), copy.deepcopy(TASK),
            copy.deepcopy(INSTALL))
        self.assertEqual(cat, snapshot)


class SkillrouteGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["skillroute_ready"])

        bad = report_of(bundle(
            licence="Apache-2.0",
            index=["pdf-analyzer", "ghost-skill"]))
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn = report_of(bundle(install={
            "tools": ["claude-code"],
            "paths": [
                ".claude/skills/data-visualizer/SKILL.md",
                ".claude/skills/pdf-analyzer/SKILL.md"]}))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("skillroute-single-tool",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_catalog_and_index_block(self):
        cat = catalog()
        cat[0]["path"] = "skills/pdf/SKILL.md"
        cat[1]["files"] = ["SKILL.md", "run.py"]
        cat[2]["licence"] = "GPL-3.0"
        self.assertIn("skillroute-catalog",
                      report_of(bundle(catalog=cat))["by_code"])
        self.assertIn(
            "skillroute-index",
            report_of(bundle(
                index=["pdf-analyzer",
                       "ghost-skill"]))["by_code"])
        self.assertIn(
            "skillroute-licence",
            report_of(bundle(licence="Apache-2.0"))["by_code"])

    def test_search_and_plan_block(self):
        search = {"query": "extract pdf tables", "limit": 5,
                  "results": ["excel-processor",
                              "pdf-analyzer"]}
        self.assertIn(
            "skillroute-search",
            report_of(bundle(search=search))["by_code"])
        task = {"required": ["pdf-extract", "dashboards"],
                "plan": ["data-visualizer",
                         "excel-processor",
                         "pdf-analyzer"]}
        self.assertIn("skillroute-plan",
                      report_of(bundle(task=task))["by_code"])
        task = {"required": ["transcription"],
                "plan": ["whisper-transcriber"]}
        rep = report_of(bundle(task=task))
        self.assertIn("skillroute-plan", rep["by_code"])
        self.assertIn("skillroute-scores", rep["by_code"])

    def test_install_block(self):
        install = {"tools": ["claude-code"],
                   "paths": [
                       ".claude/skills/pdf-analyzer/SKILL.md",
                       ".claude/skills/code-reviewer/"
                       "SKILL.md"]}
        self.assertIn(
            "skillroute-install",
            report_of(bundle(install=install))["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        rep = report_of(data)
        self.assertIn("skillroute-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["skillroute_verified"])

    def test_accepted_waiver(self):
        data = bundle(install={
            "tools": ["claude-code"],
            "paths": [
                ".claude/skills/data-visualizer/SKILL.md",
                ".claude/skills/pdf-analyzer/SKILL.md"]})
        data["accepted"] = [{
            "code": "skillroute-single-tool",
            "reason": "single-tool install accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{"code": "skillroute-single-tool"}]
        rep = report_of(data)
        self.assertIn("skillroute-accept-no-reason",
                      rep["by_code"])

    def test_coverage_nine(self):
        cov = skillroute.skillroute_coverage()
        self.assertEqual(cov["total"], 9)
        self.assertEqual(cov["enforced"], 9)
        self.assertEqual(cov["guarantees"],
                         ["declared", "catalog", "index",
                          "scores", "search", "plan",
                          "install", "rendered", "ship"])

    def test_text_and_check(self):
        plan = skillroute.skillroute_plan(bundle())
        check = skillroute.skillroute_check(plan)
        self.assertTrue(check["ok"])
        text = skillroute.skillroute_text(plan)
        self.assertIn("skillroute_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            skillroute.skillroute_check({})
        self.assertEqual(str(ctx.exception),
                         "not a skillroute_plan dict")

    def test_handler_measure_and_declared(self):
        handler = skillroute.HANDLERS["film.skillroute"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["skillroute_ready"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = skillroute.HANDLERS["film.skillroute"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class SkillrouteRegistryTests(unittest.TestCase):
    def test_registered(self):
        # عدّاد core.HANDLERS لا يُفحص هنا؛ الوالد
        # يحدّث العدّادات مركزيًا (355 بعد الشرائح).
        self.assertIn("film.skillroute", skillroute.HANDLERS)
        self.assertIn("film.skillroute", skillroute.INFO)

    def test_factory_binding(self):
        self.assertEqual(skillroute.skillroute_check.__name__,
                         "skillroute_check")
        self.assertEqual(
            skillroute.skillroute_check.__module__,
            "white_rose.skillroute")
        self.assertIn("skillroute_plan",
                      skillroute.skillroute_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/skillroute_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 355)
        body = {k: v for k, v in demo.items() if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(demo["sample_application"]["sha256"],
                         COMPILE_SHA)
        self.assertEqual(report_sha(demo["skillroute_success"]),
                         GOOD_SHA)
        self.assertEqual(
            report_sha(demo["skillroute_warnings"]), WARN_SHA)
        self.assertEqual(report_sha(demo["skillroute_failure"]),
                         BAD_SHA)


if __name__ == "__main__":
    unittest.main()
