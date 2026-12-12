"""اختبارات بوابة film.motionenergy (طاقة الحركة،
run146).

عناصر وتعليقات إثبات القلم الحي نفسها
(energy-demo: 4 عناصر، 11 إطارًا مفتاحيًا،
12 ثانية عند 24fps)؛ حقائق الإثبات معاد
إنتاجها: 288 إطارًا، متوسط طاقة 0.188483،
ذروة 0.190516، مناطق موت 0، طفرات 0، لقطات
12، تغطية تعليقات 100%، at(3) طاقة 0.190516
ولقطة تالية عند 3.5. التجميع 8d1e0c32…
والجيدة 18d98ee4… والسيئة 6dafbc59… (رخصة
MIT وتعليقات فارغة، خطآن) والتحذيرية
c681edbc… (عناصر بلا عناوين) وat(3)
d710ae0d… وSVG e796ef9a… والفصول 857d87b7…
والبيان f7d40b9c… ومسار JSON ‏b872d7e9…
وCSV ‏1cc47f51… كلها مطابقة للقلم. PNG الخام
8b794dc3… وورقة القلم المنشورة مركّبة
11de196a….
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, motionenergy

GOOD_SHA = ("18d98ee4559fc31c958b9587877f932106dbab75f"
            "79b2cdc8b004c7234499e82")
BAD_SHA = ("6dafbc5952bed2dadf61dcbd0fa6bef1dd65995f3"
           "a0956ed1f05b528f8dba381")
WARN_SHA = ("c681edbc45018081dc05b515f43d8edfe03cf75af"
            "a29943a37901048a34f38be")
COMPILE_SHA = ("8d1e0c323af7a5076c3f690674771e45ea0ffe5e"
               "a3a5c55f72336303fd976693")
AT_SHA = ("d710ae0d8302f8d78641f42ffa59cd25b5d5d70b3d"
          "ccfbdbedddb92cc5fb4e3f")
SVG_SHA = ("e796ef9aa0d5421951d76e47936251ff39ff9797dd"
           "9b4aee18446288ab2cb355")
CHAPTERS_SHA = ("857d87b7eaaa55bc261456ad1fef85ef9c4774"
                "179b12e554cc41d752e6d45e1f")
MANIFEST_SHA = ("f7d40b9c943aad5790a3f074d31c9a43b5db9e1"
                "3fa57e76e2bb2ccaaf51dc191")
TRACK_JSON_SHA = ("b872d7e9a00a1a220b16ef48324e9bce34f414"
                  "dd07f8254fda6b5277eabe1329")
TRACK_CSV_SHA = ("1cc47f51a875cb743d25c7572affe70c1052c93"
                 "f442660cdd8c05d538ce36084")
PNG_SHA = ("8b794dc32eb3e67557e2dbe7a3e63ac368d8e52958"
           "4951d9d70ec3eab37d573a")


def elements():
    return [
        {"id": "hero", "label": "hero walk",
         "weight": 1,
         "keyframes": [
             {"t": 0, "x": 0.1, "y": 0.5},
             {"t": 6, "x": 0.5, "y": 0.4, "scale": 1.2},
             {"t": 12, "x": 0.9, "y": 0.5}]},
        {"id": "companion", "label": "companion",
         "weight": 0.8,
         "keyframes": [
             {"t": 0, "x": 0.2, "y": 0.7, "scale": 0.9},
             {"t": 6, "x": 0.5, "y": 0.65, "scale": 1.1},
             {"t": 12, "x": 0.8, "y": 0.7,
              "scale": 0.9}]},
        {"id": "prop", "label": "lantern",
         "weight": 0.5,
         "keyframes": [
             {"t": 0, "x": 0.3, "y": 0.3, "scale": 0.8,
              "opacity": 0.8},
             {"t": 6, "x": 0.55, "y": 0.35, "scale": 1,
              "opacity": 1},
             {"t": 12, "x": 0.75, "y": 0.3, "scale": 0.8,
              "opacity": 0.8}]},
        {"id": "backdrop", "label": "backdrop drift",
         "weight": 0.3,
         "keyframes": [
             {"t": 0, "x": 0.5, "y": 0.5, "opacity": 0.6},
             {"t": 12, "x": 0.55, "y": 0.5,
              "scale": 1.1, "opacity": 0.7}]}]


def captions():
    return [{"start_s": 0, "end_s": 6,
             "text": "hero crosses the quiet square"},
            {"start_s": 6, "end_s": 12,
             "text": "lantern light follows them home"}]


def bundle(**over):
    data = {"board": {"name": "energy-demo"},
            "licence": "contract-only",
            "title": "energy-demo",
            "elements": elements(),
            "duration_s": 12.0, "fps": 24,
            "captions": captions(),
            "dead_threshold": 0.02,
            "dead_min_s": 1.0,
            "spike_factor": 3.0,
            "stills": 12,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            motionenergy.motionenergy_compile(
                data["title"], data["elements"],
                data["duration_s"], fps=data["fps"],
                captions=data["captions"],
                dead_threshold=data["dead_threshold"],
                dead_min_s=data["dead_min_s"],
                spike_factor=data["spike_factor"],
                stills=data["stills"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def args_kwargs():
    return (("energy-demo", elements(), 12.0),
            {"fps": 24, "captions": captions(),
             "dead_threshold": 0.02, "dead_min_s": 1.0,
             "spike_factor": 3.0, "stills": 12})


def report_of(data):
    return motionenergy.motionenergy_report(
        motionenergy.motionenergy_plan(data))


def codes_of(data):
    return {f["code"] for f in
            motionenergy.motionenergy_check(
                motionenergy.motionenergy_plan(
                    data))["findings"]}


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        ensure_ascii=False).encode()).hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class MotionenergyCompileTests(unittest.TestCase):
    def test_compile_sha_and_stats(self):
        args, kwargs = args_kwargs()
        out = motionenergy.motionenergy_compile(
            *args, **kwargs)
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertEqual(st["elements"], 4)
        self.assertEqual(st["keyframes"], 11)
        self.assertEqual(st["total_frames"], 288)
        self.assertEqual(st["mean_energy"], 0.188483)
        self.assertEqual(st["peak_energy"], 0.190516)
        self.assertEqual(st["peak_at_s"], 0.0)
        self.assertEqual(st["dead_zones"], 0)
        self.assertEqual(st["spikes"], 0)
        self.assertEqual(st["stills"], 12)
        self.assertEqual(st["caption_coverage"], 1.0)

    def test_element_energy(self):
        args, kwargs = args_kwargs()
        out = motionenergy.motionenergy_compile(
            *args, **kwargs)
        energy = out["stats"]["element_energy"]
        self.assertEqual(energy["hero"]["mean"], 0.085385)
        self.assertEqual(energy["companion"]["peak"],
                         0.053885)
        self.assertEqual(energy["prop"]["mean"], 0.044213)
        self.assertEqual(energy["backdrop"]["mean"], 0.005)
        self.assertEqual(
            [o["alpha"] for o in out["onion"]],
            [0.25, 0.5, 1.0, 0.5, 0.25])

    def test_at_lookup(self):
        args, kwargs = args_kwargs()
        out = motionenergy.motionenergy_at(
            *args, 3.0, **kwargs)
        self.assertEqual(report_sha(out), AT_SHA)
        self.assertEqual(out["frame"], 72)
        self.assertEqual(out["energy"], 0.190516)
        self.assertFalse(out["in_dead_zone"])
        self.assertEqual(out["next_still"]["t"], 3.5)

    def test_at_range(self):
        args, kwargs = args_kwargs()
        with self.assertRaises(ValueError):
            motionenergy.motionenergy_at(
                *args, 12.5, **kwargs)
        with self.assertRaises(ValueError):
            motionenergy.motionenergy_at(
                *args, -1, **kwargs)

    def test_structural_refusals(self):
        with self.assertRaises(ValueError):
            motionenergy.motionenergy_compile(
                "", elements(), 12.0)
        with self.assertRaises(ValueError):
            motionenergy.motionenergy_compile(
                "x", elements(), 0)
        with self.assertRaises(ValueError):
            motionenergy.motionenergy_compile(
                "x", elements(), 12.0, fps=0)
        with self.assertRaises(ValueError):
            motionenergy.motionenergy_compile(
                "x", "nope", 12.0)
        with self.assertRaises(ValueError):
            motionenergy.motionenergy_compile(
                "x", [{"id": "a", "weight": "heavy"}], 12.0)
        with self.assertRaises(ValueError):
            motionenergy.motionenergy_compile(
                "x", elements(), 12.0, spike_factor=1.0)
        with self.assertRaises(ValueError):
            motionenergy.motionenergy_compile(
                "x", elements(), 12.0,
                captions=[{"start_s": 2, "end_s": 1,
                           "text": "bad"}])

    def test_render_text_hashes(self):
        args, kwargs = args_kwargs()
        self.assertEqual(text_sha(
            motionenergy.motionenergy_svg_text(
                *args, **kwargs)), SVG_SHA)
        self.assertEqual(text_sha(
            motionenergy.motionenergy_chapters_text(
                *args, **kwargs)), CHAPTERS_SHA)
        self.assertEqual(text_sha(
            motionenergy.motionenergy_manifest_text(
                *args, **kwargs)), MANIFEST_SHA)

    def test_track_contents(self):
        args, kwargs = args_kwargs()
        sheet = motionenergy.motionenergy_track_json_text(
            *args, **kwargs)
        self.assertEqual(text_sha(sheet), TRACK_JSON_SHA)
        payload = json.loads(sheet)
        self.assertEqual(payload["sha256"], COMPILE_SHA)
        self.assertEqual(len(payload["track"]), 288)
        csv_text = motionenergy.motionenergy_track_csv_text(
            *args, **kwargs)
        self.assertEqual(text_sha(csv_text), TRACK_CSV_SHA)
        self.assertEqual(
            len(csv_text.strip().split("\n")), 289)

    def test_png_bytes(self):
        args, kwargs = args_kwargs()
        png = motionenergy.motionenergy_png_bytes(
            *args, **kwargs)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)


class MotionenergyGateTests(unittest.TestCase):
    def test_good_report(self):
        report = report_of(bundle())
        self.assertTrue(report["ok"])
        self.assertTrue(report["motionenergy_ready"])
        self.assertEqual(report_sha(report), GOOD_SHA)

    def test_bad_report(self):
        report = report_of(bundle(licence="MIT",
                                  captions=[]))
        self.assertFalse(report["ok"])
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            set(report["by_code"]),
            {"motionenergy-licence",
             "motionenergy-caption-coverage"})
        self.assertEqual(report_sha(report), BAD_SHA)

    def test_warn_report(self):
        rows = elements()
        for row in rows:
            row["label"] = ""
        report = report_of(bundle(elements=rows))
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report_sha(report), WARN_SHA)

    def test_bad_element_blocks(self):
        rows = elements()
        rows[0]["weight"] = 11
        self.assertIn("motionenergy-bad-element",
                      codes_of(bundle(elements=rows)))

    def test_bad_keyframe_blocks(self):
        rows = elements()
        rows[0]["keyframes"][0]["x"] = 3
        self.assertIn("motionenergy-bad-keyframe",
                      codes_of(bundle(elements=rows)))

    def test_duplicate_keyframe_time_blocks(self):
        rows = elements()
        rows[0]["keyframes"][1]["t"] = 0
        self.assertIn("motionenergy-bad-keyframe",
                      codes_of(bundle(elements=rows)))

    def test_long_dead_zone_blocks(self):
        rows = [{"id": "still", "label": "held",
                 "weight": 1,
                 "keyframes": [
                     {"t": 0, "x": 0.5, "y": 0.5},
                     {"t": 12, "x": 0.5, "y": 0.5}]}]
        codes = codes_of(bundle(elements=rows))
        self.assertIn("motionenergy-dead-zone-long", codes)
        self.assertIn("motionenergy-static", codes)

    def test_short_dead_zone_warns(self):
        rows = elements()
        for row in rows:
            row["keyframes"] = [
                dict(k, t=min(k["t"], 10.5))
                for k in row["keyframes"]]
        codes = codes_of(bundle(elements=rows))
        self.assertIn("motionenergy-dead-zone", codes)

    def test_spike_warns(self):
        rows = elements()
        rows[0]["keyframes"] = [
            {"t": 0, "x": 0.1, "y": 0.5},
            {"t": 11, "x": 0.11, "y": 0.5},
            {"t": 11.1, "x": 0.9, "y": 0.5},
            {"t": 12, "x": 0.9, "y": 0.5}]
        self.assertIn("motionenergy-spike",
                      codes_of(bundle(elements=rows)))

    def test_duplicate_and_empty_blocks(self):
        rows = elements()
        rows.append(dict(rows[0]))
        self.assertIn("motionenergy-duplicate-id",
                      codes_of(bundle(elements=rows)))
        self.assertIn("motionenergy-empty",
                      codes_of(bundle(elements=[])))

    def test_timeline_outside_blocks(self):
        rows = elements()
        rows[0]["keyframes"][-1]["t"] = 13
        self.assertIn("motionenergy-timeline-outside",
                      codes_of(bundle(elements=rows)))

    def test_warn_unused_and_static(self):
        rows = elements() + [
            {"id": "ghost", "label": "ghost", "weight": 0,
             "keyframes": [{"t": 0, "x": 0.5, "y": 0.5},
                           {"t": 12, "x": 0.6, "y": 0.5}]}]
        codes = codes_of(bundle(elements=rows))
        self.assertIn("motionenergy-unused", codes)

    def test_warn_order_and_duplicate_label(self):
        rows = elements()
        rows[0]["keyframes"] = list(
            reversed(rows[0]["keyframes"]))
        self.assertIn("motionenergy-out-of-order",
                      codes_of(bundle(elements=rows)))
        rows = elements()
        rows[1]["label"] = "hero walk"
        self.assertIn("motionenergy-duplicate-label",
                      codes_of(bundle(elements=rows)))

    def test_fast_caption_warns(self):
        caps = [{"start_s": 0, "end_s": 6,
                 "text": "one two three four five six "
                         "seven eight nine ten eleven "
                         "twelve thirteen fourteen "
                         "fifteen sixteen seventeen "
                         "eighteen nineteen twenty "
                         "twentyone twentytwo "
                         "twentythree twentyfour "
                         "twentyfive"},
                {"start_s": 6, "end_s": 12,
                 "text": "lantern light follows them home"}]
        self.assertIn("motionenergy-fast-caption",
                      codes_of(bundle(captions=caps)))

    def test_board_and_status_block(self):
        self.assertIn("motionenergy-board-undeclared",
                      codes_of(bundle(board={})))
        self.assertIn("motionenergy-status-unknown",
                      codes_of(bundle(status="shipped")))
        self.assertIn("motionenergy-output-failed",
                      codes_of(bundle(status="failed")))

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        self.assertIn("motionenergy-rendered-mismatch",
                      codes_of(data))

    def test_waiver_exact_code(self):
        rows = elements()
        for row in rows:
            row["label"] = ""
        data = bundle(elements=rows, accepted=[{
            "code": "motionenergy-unlabelled",
            "reason": "labels in host sheet"}])
        report = report_of(data)
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(len(report["waived"]), 1)

    def test_coverage_seven(self):
        coverage = motionenergy.motionenergy_coverage()
        self.assertEqual(coverage["total"], 7)
        self.assertEqual(coverage["enforced"], 7)
        self.assertEqual(
            coverage["guarantees"],
            ["declared", "elements", "keyframes",
             "energy", "deadzones", "stills",
             "captioned"])

    def test_text_and_check(self):
        plan = motionenergy.motionenergy_plan(bundle())
        check = motionenergy.motionenergy_check(plan)
        self.assertTrue(check["ok"])
        self.assertIn(
            "SHIPS", motionenergy.motionenergy_text(plan))

    def test_handler_measure_and_declared(self):
        handler = motionenergy.HANDLERS["film.motionenergy"]
        measured = handler({
            "board": {"name": "energy-demo"},
            "licence": "contract-only",
            "title": "energy-demo",
            "elements": elements(),
            "duration_s": 12.0, "captions": captions()})
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["ok"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        self.assertTrue(declared["ok"])

    def test_handler_rejects(self):
        handler = motionenergy.HANDLERS["film.motionenergy"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "only"})

    def test_demo_file_hash(self):
        with open("examples/motionenergy_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 268)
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
            report_sha(demo["motionenergy_success"]),
            GOOD_SHA)
        self.assertEqual(
            report_sha(demo["motionenergy_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["motionenergy_failure"]),
            BAD_SHA)


class MotionenergyRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.motionenergy",
                      motionenergy.HANDLERS)
        self.assertIn("film.motionenergy",
                      motionenergy.INFO)
        if "film.motionenergy" in core.HANDLERS:
            self.assertEqual(len(core.HANDLERS), 359)
            plan = core.plan(
                "طاقة حركة إطارات مفتاحية عناصر "
                "motionenergy motion energy keyframes "
                "dead zones spikes stills onion")
            ids = [s["id"] for s in plan["steps"]]
            self.assertIn("film.motionenergy", ids)


class MotionenergyExtraTests(unittest.TestCase):
    def test_caption_coverage_partial(self):
        args, _ = args_kwargs()
        out = motionenergy.motionenergy_compile(
            *args, captions=captions()[:1])
        self.assertEqual(
            out["stats"]["caption_coverage"], 0.5)

    def test_stills_timecodes(self):
        args, kwargs = args_kwargs()
        out = motionenergy.motionenergy_compile(
            *args, **kwargs)
        self.assertEqual(out["stills"][0]["timecode"],
                         "00:00:00:12")
        self.assertEqual(out["stills"][-1]["frame"], 276)

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data)
        report_of(data)
        self.assertEqual(data, snapshot)


if __name__ == "__main__":
    unittest.main()
