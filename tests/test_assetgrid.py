"""اختبارات بوابة film.assetgrid (شبكة الأصول
والإصدارات، run159).

أصول وإصدارات ومنشور إثبات القلم الحي نفسها
(assetgrid-demo: 6 أصول، 11 إصدارًا، 6 منشورة،
12 ثانية)؛ حقائق الإثبات معاد إنتاجها: أصول
معتمدة 6، لا بائت ولا متغير بعد النشر، جاهز
للشحن، تعليقات 100%. التجميع 76c0cd8d…
والجيدة d3e95f9d… والسيئة d1675aa3… (رخصة MIT
وتعليقات فارغة، خطآن) والتحذيرية 7e95f37a…
(أصول بلا عناوين) وat(hero) ‏3a6d6c86…
وSVG ‏4358ef52… والفصول 304d7b8b… والبيان
ee76582b… وتصدير JSON ‏985685bc… وCSV
‏091a54db… وتقرير القلم c8468bd1… وdemo القلم
9d7a1992… كلها مطابقة للقلم. PNG الخام
79c9493e… وورقة القلم المنشورة مركّبة
31c7a4db….
"""
import copy
import hashlib
import json
import unittest

from white_rose import assetgrid, core

GOOD_SHA = ("d3e95f9d556e8a915abbb462ae85c636974cf"
            "4fc7e72269d01067f3019cc9751")
BAD_SHA = ("d1675aa3ed49f1f94bcedd61ddda3f0f35ee5"
           "32aa12cb48c21e5aee1df6c5a52")
WARN_SHA = ("7e95f37aeeb92df6ad0f6a9319e3a46be93aa"
            "13fb9d60f753c248177b7d1dd27")
COMPILE_SHA = ("76c0cd8d0a0a0a591ace68e6cf08c5fc576"
               "50999488f062303309507da7de407")
AT_SHA = ("3a6d6c860453b86547d3421a9941a122631fc88"
          "e707f9dba101a99546190592e")
SVG_SHA = ("4358ef52fc9311d3449d9381c2740a4271cf71"
           "e74117fa1532ef85e5fc2d2cb9")
CHAPTERS_SHA = ("304d7b8b76f96c261041ddb78998ff05f1"
                "2d08ba597a422730d5c726fa488339")
MANIFEST_SHA = ("ee76582b654d8146da5b224e60956a9589"
                "4795d6ba5570b26995d5b7efcfc2b7")
EXPORT_JSON_SHA = ("985685bcebc19c8df77fbae6967b3d3"
                   "77504333dca0f9f9210d4fa234c9dd8e4")
EXPORT_CSV_SHA = ("091a54dbb0e7d438f693c9779cefe4a7c"
                  "c47554901d0d448bf353f80a51b90c0")
PNG_SHA = ("79c9493eeacd9193f7f3765827e3cc0401e8ef"
           "2b7ae04e24dbf7b4ed8e5d4d62")


def assets():
    spec = [
        ("hero", "hero character", "character", 3,
         "mina"),
        ("boat", "fishing boat", "prop", 2, "omar"),
        ("harbour", "harbour set", "set", 2, "sara"),
        ("coat", "burgundy coat", "wardrobe", 1,
         "mina"),
        ("gull", "gull effect", "effect", 2, "omar"),
        ("theme", "theme music", "audio", 1, "sara")]
    return [{"id": aid, "label": label,
             "kind": kind,
             "current_version": current,
             "review_status": "approved",
             "assignee": assignee}
            for aid, label, kind, current, assignee
            in spec]


def versions():
    out = []
    for asset in assets():
        for version in range(
                1, asset["current_version"] + 1):
            base = 1000 + version * 100
            out.append({
                "asset": asset["id"],
                "version": version,
                "source_mtime": base,
                "export_mtime": base + 10,
                "hash": "h-%s-%d" % (asset["id"],
                                     version),
                "review_status": "approved"})
    return out


def published():
    return [{"asset": asset["id"],
             "version": asset["current_version"],
             "hash": "h-%s-%d"
                     % (asset["id"],
                        asset["current_version"])}
            for asset in assets()]


def captions():
    return [{"start_s": 0, "end_s": 6,
             "text": "the harbour wakes at dawn"},
            {"start_s": 6, "end_s": 12,
             "text": "every line tells a story"}]


def bundle(**over):
    data = {"board": {"name": "assetgrid-demo"},
            "licence": "contract-only",
            "title": "assetgrid-demo",
            "assets": assets(),
            "versions": versions(),
            "published": published(),
            "duration_s": 12.0,
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            assetgrid.assetgrid_compile(
                data["title"], data["assets"],
                data["versions"], data["published"],
                data["duration_s"],
                captions=data["captions"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    return (("assetgrid-demo", assets(), versions(),
             published(), 12.0),
            {"captions": captions()})


def report_of(data):
    return assetgrid.assetgrid_report(
        assetgrid.assetgrid_plan(data))


def codes_of(data):
    return {f["code"] for f in
            assetgrid.assetgrid_check(
                assetgrid.assetgrid_plan(
                    data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class AssetgridCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = assetgrid.assetgrid_compile(
            *args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["assets"], 6)
        self.assertEqual(st["versions"], 11)
        self.assertEqual(st["published"], 6)
        self.assertEqual(st["approved_assets"], 6)
        self.assertEqual(st["stale_exports"], [])
        self.assertEqual(
            st["changed_after_publish"], [])
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertTrue(st["ship_ready"])

    def test_kind_and_review_mix(self):
        args, kwargs = args_kwargs()
        st = assetgrid.assetgrid_compile(
            *args, **kwargs)["stats"]
        self.assertEqual(st["kind_mix"], {
            "audio": 1, "character": 1, "effect": 1,
            "prop": 1, "set": 1, "wardrobe": 1})
        self.assertEqual(st["review_mix"],
                         {"approved": 6})
        self.assertEqual(st["version_gaps"], {})

    def test_current_versions(self):
        args, kwargs = args_kwargs()
        out = assetgrid.assetgrid_compile(
            *args, **kwargs)
        currents = [(r["id"], r["current_version"])
                    for r in out["assets"]]
        self.assertEqual(currents, [
            ("hero", 3), ("boat", 2), ("harbour", 2),
            ("coat", 1), ("gull", 2), ("theme", 1)])
        self.assertFalse(
            any(v["stale"] for v in out["versions"]))

    def test_at_lookup_and_summary(self):
        args, kwargs = args_kwargs()
        hit = assetgrid.assetgrid_at(
            *args, "hero", **kwargs)
        self.assertEqual(hit["asset"]["id"], "hero")
        self.assertEqual(
            [v["version"] for v in hit["versions"]],
            [1, 2, 3])
        self.assertEqual(
            hit["published"][0]["hash"], "h-hero-3")
        self.assertEqual(report_sha(hit), AT_SHA)
        summary = assetgrid.assetgrid_at(
            *args, "summary", **kwargs)
        self.assertTrue(
            summary["summary"]["ship_ready"])
        self.assertEqual(summary["asset_count"], 6)
        self.assertEqual(summary["version_count"], 11)

    def test_at_unknown(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            assetgrid.assetgrid_at(
                *args, "z9", **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            assetgrid.assetgrid_compile(
                "", assets(), versions(),
                published(), 12.0)
        with self.assertRaises(ValueError):
            assetgrid.assetgrid_compile(
                "t", assets(), versions(),
                published(), -1)
        with self.assertRaises(ValueError):
            assetgrid.assetgrid_compile(
                "t", "nope", versions(),
                published(), 12.0)
        bad = assets()
        bad[0]["current_version"] = "third"
        with self.assertRaises(ValueError):
            assetgrid.assetgrid_compile(
                "t", bad, versions(), published(), 12.0)

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            assetgrid.assetgrid_svg_text(
                *args, **kwargs)), SVG_SHA)
        self.assertEqual(text_sha(
            assetgrid.assetgrid_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            assetgrid.assetgrid_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)
        self.assertEqual(text_sha(
            assetgrid.assetgrid_export_json_text(
                *args, **kwargs)), EXPORT_JSON_SHA)
        self.assertEqual(text_sha(
            assetgrid.assetgrid_export_csv_text(
                *args, **kwargs)), EXPORT_CSV_SHA)

    def test_export_sheet_contents(self):
        args, kwargs = args_kwargs()
        self.assertIn('id="asset-hero"',
                      assetgrid.assetgrid_svg_text(
                          *args, **kwargs))
        self.assertIn(
            "asset hero character v3 approved",
            assetgrid.assetgrid_chapters_text(
                *args, **kwargs))
        self.assertIn(
            "# assetgrid assetgrid-demo",
            assetgrid.assetgrid_manifest_text(
                *args, **kwargs))
        payload = json.loads(
            assetgrid.assetgrid_export_json_text(
                *args, **kwargs))
        self.assertEqual(payload["assets"], 6)
        self.assertEqual(payload["approved_assets"], 6)
        csv_text = \
            assetgrid.assetgrid_export_csv_text(
                *args, **kwargs)
        self.assertTrue(csv_text.splitlines()[0]
                        .startswith("asset,kind,"))
        self.assertTrue(csv_text.splitlines()[-1]
                        .startswith("total,6,11,6,6"))

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = assetgrid.assetgrid_png_bytes(
            *args, **kwargs)
        self.assertEqual(png[:8],
                         b"\x89PNG\r\n\x1a\n")
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class AssetgridGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report_sha(report), GOOD_SHA)

    def test_bad_report(self):
        report = report_of(bundle(
            licence="MIT", captions=[]))
        self.assertFalse(report["ok"])
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            {f["code"] for f in report["findings"]},
            {"assetgrid-licence",
             "assetgrid-caption-coverage"})
        self.assertEqual(report_sha(report), BAD_SHA)

    def test_warn_report(self):
        data_assets = assets()
        for row in data_assets:
            row["label"] = ""
        report = report_of(bundle(assets=data_assets))
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report_sha(report), WARN_SHA)

    def test_stale_export_blocks(self):
        data_versions = versions()
        data_versions[2]["export_mtime"] = 1200
        self.assertIn("assetgrid-stale-export",
                      codes_of(bundle(
                          versions=data_versions)))

    def test_current_missing_blocks(self):
        data_assets = assets()
        data_assets[0]["current_version"] = 4
        codes = codes_of(bundle(assets=data_assets))
        self.assertIn("assetgrid-current-missing",
                      codes)
        self.assertIn("assetgrid-published-stale",
                      codes)

    def test_published_missing_and_stale_block(self):
        self.assertIn(
            "assetgrid-published-missing",
            codes_of(bundle(published=published()[:5])))
        data_published = published()
        data_published[0] = {
            "asset": "hero", "version": 2,
            "hash": "h-hero-2"}
        self.assertIn(
            "assetgrid-published-stale",
            codes_of(bundle(
                published=data_published)))

    def test_changed_after_publish_blocks(self):
        data_published = published()
        data_published[0]["hash"] = "h-hero-3-edited"
        self.assertIn(
            "assetgrid-changed-after-publish",
            codes_of(bundle(
                published=data_published)))

    def test_needs_changes_blocks(self):
        data_assets = assets()
        data_assets[1]["review_status"] = \
            "needs-changes"
        self.assertIn("assetgrid-needs-changes",
                      codes_of(bundle(
                          assets=data_assets)))
        data_versions = versions()
        data_versions[2]["review_status"] = \
            "needs_changes"
        self.assertIn("assetgrid-needs-changes",
                      codes_of(bundle(
                          versions=data_versions)))

    def test_pending_warns(self):
        data_assets = assets()
        data_assets[1]["review_status"] = "pending"
        self.assertIn("assetgrid-pending-review",
                      codes_of(bundle(
                          assets=data_assets)))
        data_versions = versions()
        data_versions[0]["review_status"] = "pending"
        self.assertIn("assetgrid-old-pending",
                      codes_of(bundle(
                          versions=data_versions)))

    def test_unknown_and_duplicate_block(self):
        data_versions = versions()
        data_versions[0]["asset"] = "ghost"
        self.assertIn("assetgrid-unknown-ref",
                      codes_of(bundle(
                          versions=data_versions)))
        data_assets = assets()
        data_assets[1]["id"] = "hero"
        self.assertIn("assetgrid-duplicate-id",
                      codes_of(bundle(
                          assets=data_assets)))

    def test_bad_input_and_empty_block(self):
        data_assets = assets()
        data_assets[0]["kind"] = "landscape"
        self.assertIn("assetgrid-bad-input",
                      codes_of(bundle(
                          assets=data_assets)))
        self.assertIn(
            "assetgrid-empty",
            codes_of(bundle(assets=[], versions=[],
                            published=[])))

    def test_gap_and_assignee_warn(self):
        data_versions = [v for v in versions()
                         if not (v["asset"] == "hero"
                                 and v["version"] == 2)]
        self.assertIn("assetgrid-version-gap",
                      codes_of(bundle(
                          versions=data_versions)))
        data_assets = assets()
        data_assets[0]["assignee"] = ""
        self.assertIn("assetgrid-no-assignee",
                      codes_of(bundle(
                          assets=data_assets)))

    def test_timeline_outside_and_fast_caption(self):
        caps = [{"start_s": 0, "end_s": 1,
                 "text": "one two three four five"},
                {"start_s": 6, "end_s": 13,
                 "text": "every line tells a story"}]
        codes = codes_of(bundle(captions=caps))
        self.assertIn("assetgrid-timeline-outside",
                      codes)
        self.assertIn("assetgrid-fast-caption",
                      codes)

    def test_board_and_status_block(self):
        self.assertIn(
            "assetgrid-board-undeclared",
            codes_of(bundle(board={})))
        self.assertIn(
            "assetgrid-output-failed",
            codes_of(bundle(status="failed")))

    def test_invalid_input_blocks(self):
        data = bundle()
        data["assets"] = "nope"
        data["rendered"] = {"stale": True}
        self.assertIn("assetgrid-invalid-input",
                      codes_of(data))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn(
            "assetgrid-rendered-mismatch",
            codes_of(data))

    def test_waiver_exact_code(self):
        data_assets = assets()
        for row in data_assets:
            row["label"] = ""
        data = bundle(assets=data_assets, accepted=[{
            "code": "assetgrid-unlabelled",
            "reason": "labels live in the host"}])
        report = report_of(data)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        coverage = assetgrid.assetgrid_coverage()
        self.assertEqual(coverage["total"], 7)
        self.assertEqual(coverage["enforced"], 7)
        self.assertEqual(coverage["guarantees"], [
            "declared", "assets", "versions",
            "stale", "published", "review",
            "exports"])

    def test_text_and_check(self):
        plan = assetgrid.assetgrid_plan(bundle())
        text = assetgrid.assetgrid_text(plan)
        self.assertIn("assetgrid: 0 error(s)", text)
        check = assetgrid.assetgrid_check(plan)
        self.assertTrue(check["ok"])
        self.assertTrue(check["assetgrid_ready"])

    def test_handler_measure_and_declared(self):
        handler = assetgrid.HANDLERS[
            "film.assetgrid"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["ok"])
        self.assertEqual(
            measured["rendered"]["sha256"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        self.assertTrue(declared["ok"])

    def test_handler_rejects(self):
        handler = assetgrid.HANDLERS[
            "film.assetgrid"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "only"})

    def test_demo_file_hash(self):
        with open("examples/assetgrid_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 281)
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
            report_sha(demo["assetgrid_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["assetgrid_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["assetgrid_failure"]),
            BAD_SHA)


class AssetgridRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.assetgrid",
                      assetgrid.HANDLERS)
        self.assertIn("film.assetgrid",
                      assetgrid.INFO)
        if "film.assetgrid" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 419)
            plan = core.plan(
                "شبكة أصول إصدارات إصدار حالي تصدير "
                "بائت منشور بصمة مراجعة مسؤول "
                "متعقّب إنتاج assetgrid asset "
                "version grid current stale export "
                "published hash review assignee "
                "production tracker")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.assetgrid", ids)


class AssetgridExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, _ = args_kwargs()
        out = assetgrid.assetgrid_compile(
            *args, captions=captions()[:1])
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_review_aliases_and_asset_id(self):
        data_assets = assets()
        data_assets[0]["review_status"] = "approve"
        data_versions = versions()
        for row in data_versions:
            row["asset_id"] = row.pop("asset")
            row["sha256"] = row.pop("hash")
        out = assetgrid.assetgrid_compile(
            "t", data_assets, data_versions,
            published(), 12.0, captions=captions())
        self.assertTrue(out["stats"]["ship_ready"])

    def test_no_captions_zero_coverage(self):
        args, _ = args_kwargs()
        out = assetgrid.assetgrid_compile(*args)
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.0)
        self.assertTrue(out["stats"]["ship_ready"])

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data)
        report_of(data)
        self.assertEqual(data, snapshot)

    def test_duplicate_version_blocks(self):
        data_versions = versions()
        data_versions.append(dict(data_versions[0]))
        self.assertIn("assetgrid-duplicate-id",
                      codes_of(bundle(
                          versions=data_versions)))

    def test_duplicate_label_warns(self):
        data_assets = assets()
        data_assets[1]["label"] = \
            data_assets[0]["label"]
        self.assertIn(
            "assetgrid-duplicate-label",
            codes_of(bundle(assets=data_assets)))

    def test_status_unknown_blocks(self):
        self.assertIn(
            "assetgrid-status-unknown",
            codes_of(bundle(status="shipped")))


if __name__ == "__main__":
    unittest.main()
