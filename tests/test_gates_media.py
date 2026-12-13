"""اختبارات بوابات الوسائط (white_rose.gates_media) — شريحة C.

أربع اختبارات على الأقل لكل قدرة من التسع، بمدخلات اصطناعية
معلومة الأرضية: جيب معلوم RMS، بكسلات معلومة الحصص، SVG
معلوم التوفير، شبكة ARAP بإزاحة صلبة strainها صفر بالبناء.
"""
import math
import unittest

from white_rose import gates_media as gm


def codes(report):
    return {f["code"] for f in report["findings"]}


class AudioHealthTests(unittest.TestCase):
    def test_declared_healthy_mix_passes(self):
        r = gm.audio_health({
            "film": "reel", "duration_s": 30, "sample_rate": 48000,
            "channels": 2, "loudness_lufs": -15.0,
            "true_peak_db": -2.0, "clipped_samples": 0,
            "dc_offset": 0.001, "longest_silence_s": 0.5,
            "channel_balance_db": 1.0,
            "bounce": {"loudness_lufs": -15.2, "true_peak_db": -2.1}})
        self.assertTrue(r["ok"], r["text"])
        self.assertEqual(r["errors"], 0)

    def test_samples_measured_here(self):
        amp = 10 ** (-15 / 20) * math.sqrt(2)
        samples = [amp * math.sin(2 * math.pi * 440 * i / 48000)
                   for i in range(48000)]
        r = gm.audio_health({"film": "reel", "sample_rate": 48000,
                             "samples": samples})
        self.assertAlmostEqual(r["measured"]["rms_dbfs"], -15.0,
                               delta=0.1)
        self.assertAlmostEqual(r["measured"]["duration_s"], 1.0)
        self.assertIn("audio-loudness-proxy", codes(r))
        self.assertTrue(r["ok"], r["text"])

    def test_clipping_and_peak_block(self):
        r = gm.audio_health({
            "film": "reel", "duration_s": 10, "sample_rate": 44100,
            "channels": 1, "loudness_lufs": -10.0,
            "true_peak_db": -0.2, "clipped_samples": 12})
        self.assertFalse(r["ok"])
        self.assertIn("audio-clipping", codes(r))
        self.assertIn("audio-peak-high", codes(r))
        self.assertIn("audio-loudness-band", codes(r))

    def test_silence_dc_balance_block(self):
        samples = [[0.2, 0.01]] * 48000 * 6
        r = gm.audio_health({"film": "reel", "sample_rate": 48000,
                             "samples": samples})
        self.assertIn("audio-dc-offset", codes(r))
        self.assertIn("audio-balance", codes(r))
        quiet = gm.audio_health({
            "film": "reel", "duration_s": 20, "sample_rate": 48000,
            "channels": 1, "loudness_lufs": -15.0,
            "true_peak_db": -2.0, "longest_silence_s": 6.0})
        self.assertIn("audio-silence-long", codes(quiet))

    def test_bounce_mismatch_blocks(self):
        r = gm.audio_health({
            "film": "reel", "duration_s": 10, "sample_rate": 48000,
            "channels": 2, "loudness_lufs": -15.0,
            "true_peak_db": -2.0,
            "bounce": {"loudness_lufs": -12.0, "true_peak_db": -2.0}})
        self.assertIn("audio-bounce-mismatch", codes(r))
        self.assertFalse(r["ok"])


def tokens(words, conf=0.95, step=1.0):
    return [{"w": w, "start_s": 0.5 + i * step,
             "end_s": 0.9 + i * step, "confidence": conf}
            for i, w in enumerate(words)]


class WordAlignmentTests(unittest.TestCase):
    def test_clean_alignment_passes(self):
        words = "سلام عليكم يا وردة".split()
        r = gm.word_alignment({"transcript": " ".join(words),
                               "tokens": tokens(words),
                               "duration_s": 4.5, "sample_rate": 16000})
        self.assertTrue(r["ok"], r["text"])
        self.assertAlmostEqual(r["mean_confidence"], 0.95)
        self.assertEqual(r["words"], 4)

    def test_text_mismatch_blocks(self):
        r = gm.word_alignment({"transcript": "سلام عليكم",
                               "tokens": tokens(["سلام", "يا"]),
                               "duration_s": 3})
        self.assertIn("words-mismatch", codes(r))
        self.assertFalse(r["ok"])

    def test_overlap_and_outside_block(self):
        bad = [{"w": "أ", "start_s": 0.0, "end_s": 1.0,
                "confidence": 0.9},
               {"w": "ب", "start_s": 0.5, "end_s": 9.0,
                "confidence": 0.9}]
        r = gm.word_alignment({"transcript": ["أ", "ب"], "tokens": bad,
                               "duration_s": 4})
        self.assertIn("words-overlap", codes(r))
        self.assertIn("words-outside-audio", codes(r))

    def test_low_confidence_blocks_mean(self):
        words = ["أ", "ب", "ج"]
        r = gm.word_alignment({"transcript": words,
                               "tokens": tokens(words, conf=0.6),
                               "duration_s": 4})
        self.assertIn("words-mean-confidence", codes(r))
        self.assertFalse(r["ok"])

    def test_long_gap_blocks(self):
        toks = [{"w": "أ", "start_s": 0.1, "end_s": 0.5,
                 "confidence": 0.95},
                {"w": "ب", "start_s": 7.0, "end_s": 7.4,
                 "confidence": 0.95}]
        r = gm.word_alignment({"transcript": ["أ", "ب"], "tokens": toks,
                               "duration_s": 8})
        self.assertIn("words-gap-long", codes(r))
        self.assertAlmostEqual(r["max_gap_s"], 6.5)


MEASURED = {"input_i": -20.0, "input_tp": -9.0, "input_lra": 8.0,
            "input_thresh": -30.0}
TARGET = {"lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0}


class LoudnormTests(unittest.TestCase):
    def test_linear_decision_and_filter(self):
        r = gm.loudnorm_job({"measured": MEASURED, "target": TARGET})
        self.assertTrue(r["ok"], r["text"])
        self.assertEqual(r["mode"], "linear")
        self.assertEqual(r["gain_db"], 6.0)
        self.assertEqual(r["predicted_true_peak_db"], -3.0)
        self.assertIn("linear=true", r["ffmpeg_filter"])
        self.assertIn("measured_I=-20.00", r["ffmpeg_filter"])

    def test_skip_when_at_target(self):
        measured = dict(MEASURED, input_i=-14.2, input_tp=-2.0)
        r = gm.loudnorm_job({"measured": measured, "target": TARGET})
        self.assertEqual(r["mode"], "skip")
        self.assertIsNone(r["ffmpeg_filter"])

    def test_dynamic_when_linear_would_clip(self):
        measured = dict(MEASURED, input_tp=-3.0)
        r = gm.loudnorm_job({"measured": measured, "target": TARGET})
        self.assertEqual(r["mode"], "dynamic")
        self.assertIn("linear=false", r["ffmpeg_filter"])

    def test_declared_gain_and_mode_checked(self):
        r = gm.loudnorm_job({
            "measured": MEASURED, "target": TARGET,
            "declared": {"mode": "skip", "gain_db": 2.0}})
        self.assertIn("loudnorm-mode-mismatch", codes(r))
        self.assertIn("loudnorm-gain-mismatch", codes(r))
        self.assertFalse(r["ok"])

    def test_output_remeasured(self):
        good = gm.loudnorm_job({
            "measured": MEASURED, "target": TARGET,
            "output": {"measured_lufs": -14.1, "true_peak_db": -1.6}})
        self.assertTrue(good["ok"], good["text"])
        bad = gm.loudnorm_job({
            "measured": MEASURED, "target": TARGET,
            "output": {"measured_lufs": -11.0, "true_peak_db": -0.5}})
        self.assertIn("loudnorm-output-off", codes(bad))
        self.assertIn("loudnorm-output-peak", codes(bad))

    def test_unmeasured_first_pass_blocks(self):
        r = gm.loudnorm_job({"measured": {"input_i": -20},
                             "target": TARGET})
        self.assertIn("loudnorm-unmeasured", codes(r))


class TiledUpscaleTests(unittest.TestCase):
    def test_grid_computed_and_covers(self):
        r = gm.tiled_upscale({
            "source": {"width": 512, "height": 384}, "scale": 2,
            "tile": 256, "tile_pad": 16,
            "measured": {"tiles": 4, "seam_max": 1.0}})
        self.assertTrue(r["ok"], r["text"])
        self.assertEqual(r["output"], {"width": 1024, "height": 768})
        self.assertEqual(r["tile_count"], 4)
        self.assertEqual(r["uncovered_pixels"], 0)
        self.assertEqual(r["coverage"], 1.0)
        # قلب البلاطة الثانية يبدأ عند 256 وإدخالها يمتد بالحشو
        self.assertEqual(r["tiles"][1]["core"][0], 256)
        self.assertEqual(r["tiles"][1]["input"][0], 240)

    def test_uneven_source_still_covers(self):
        tiles = gm.tile_grid(500, 300, 256, 16)
        covered = sum(t["core"][2] * t["core"][3] for t in tiles)
        self.assertEqual(covered, 500 * 300)
        self.assertEqual(len(tiles), 4)

    def test_output_geometry_mismatch_blocks(self):
        r = gm.tiled_upscale({
            "source": {"width": 512, "height": 512}, "scale": 2,
            "tile": 256, "tile_pad": 16,
            "output": {"width": 1000, "height": 1024}})
        self.assertIn("tiled-output-geometry", codes(r))

    def test_pad_and_scale_limits(self):
        r = gm.tiled_upscale({
            "source": {"width": 512, "height": 512}, "scale": 8,
            "tile": 128, "tile_pad": 64})
        self.assertIn("tiled-scale-max", codes(r))
        self.assertIn("tiled-pad-half", codes(r))

    def test_seam_measured(self):
        r = gm.tiled_upscale({
            "source": {"width": 256, "height": 256}, "scale": 2,
            "tile": 128, "tile_pad": 16,
            "measured": {"seam_max": 20.0, "uncovered_pixels": 5}})
        self.assertIn("tiled-seam-broken", codes(r))
        self.assertIn("tiled-uncovered", codes(r))


PIXELS = ([[250, 245, 235]] * 600 + [[30, 30, 40]] * 250
          + [[180, 30, 50]] * 100 + [[70, 120, 180]] * 50)


class PaletteTests(unittest.TestCase):
    def test_extract_from_pixels_exact_shares(self):
        palette = gm.extract_palette(PIXELS, 4)
        self.assertEqual(len(palette), 4)
        self.assertEqual(palette[0]["hex"], "#faf5eb")
        self.assertAlmostEqual(palette[0]["share"], 0.6)
        self.assertAlmostEqual(sum(c["share"] for c in palette), 1.0,
                               delta=0.001)

    def test_extracted_palette_passes_gate(self):
        r = gm.palette_gate({"pixels": PIXELS, "count": 4})
        self.assertTrue(r["ok"], r["text"])
        self.assertTrue(r["extracted_from_pixels"])
        roles = {c["role"] for c in r["colors"]}
        self.assertTrue({"background", "text", "accent"} <= roles)
        self.assertGreaterEqual(
            r["contrasts"]["text_on_background"], 4.5)

    def test_declared_palette_passes(self):
        r = gm.palette_gate({"colors": [
            {"name": "paper", "hex": "#faf5eb", "role": "background",
             "share": 0.6},
            {"name": "ink", "hex": "#1e1e28", "role": "text",
             "share": 0.25},
            {"name": "rose", "hex": "#b41e32", "role": "accent",
             "share": 0.15}],
            "measured": {"paper": 0.61, "ink": 0.24, "rose": 0.15}})
        self.assertTrue(r["ok"], r["text"])

    def test_close_colours_and_low_contrast_block(self):
        r = gm.palette_gate({"colors": [
            {"name": "a", "hex": "#808080", "role": "background",
             "share": 0.5},
            {"name": "b", "hex": "#858585", "role": "text",
             "share": 0.3},
            {"name": "c", "hex": "#8a8a8a", "role": "accent",
             "share": 0.2}]})
        self.assertIn("palette-too-close", codes(r))
        self.assertIn("palette-text-contrast", codes(r))
        self.assertFalse(r["ok"])

    def test_measured_drift_blocks(self):
        r = gm.palette_gate({"colors": [
            {"name": "paper", "hex": "#faf5eb", "role": "background",
             "share": 0.6},
            {"name": "ink", "hex": "#1e1e28", "role": "text",
             "share": 0.25},
            {"name": "rose", "hex": "#b41e32", "role": "accent",
             "share": 0.15}],
            "measured": {"paper": 0.3, "ink": 0.4, "rose": 0.3}})
        self.assertIn("palette-measured-off", codes(r))

    def test_oklab_and_contrast_known_values(self):
        white = gm.oklab((255, 255, 255))
        black = gm.oklab((0, 0, 0))
        self.assertAlmostEqual(white[0], 1.0, delta=0.01)
        self.assertAlmostEqual(black[0], 0.0, delta=0.01)
        self.assertAlmostEqual(
            gm.contrast_ratio((255, 255, 255), (0, 0, 0)), 21.0,
            delta=0.1)


class StitchTests(unittest.TestCase):
    def test_auto_placement_and_coverage(self):
        sources = [{"name": n, "width": 1000, "height": 800}
                   for n in ("a", "b", "c")]
        r = gm.panorama_stitch({
            "sources": sources, "overlap_fraction": 0.3,
            "seams": [{"reproj_px": 0.5, "seam_diff": 2.0,
                       "blend_px": 32}] * 2})
        self.assertTrue(r["ok"], r["text"])
        self.assertEqual(r["plate"], {"width": 2400.0,
                                       "height": 800.0})
        self.assertEqual(r["coverage"], 1.0)
        self.assertEqual(r["overlaps"], [0.3, 0.3])

    def test_union_area_exact(self):
        # مستطيلان متداخلان 50×100: الاتحاد 150×100
        area = gm.rect_union_area([[0, 0, 100, 100],
                                   [50, 0, 100, 100]])
        self.assertEqual(area, 15000)

    def test_low_overlap_blocks(self):
        r = gm.panorama_stitch({
            "sources": [{"name": "a", "width": 1000, "height": 800},
                        {"name": "b", "width": 1000, "height": 800}],
            "overlap_fraction": 0.05})
        self.assertIn("stitch-overlap-low", codes(r))
        self.assertFalse(r["ok"])

    def test_uncovered_plate_blocks(self):
        r = gm.panorama_stitch({
            "sources": [
                {"name": "a", "width": 500, "height": 500,
                 "x": 0, "y": 0},
                {"name": "b", "width": 500, "height": 500,
                 "x": 400, "y": 0}],
            "plate": {"width": 1200, "height": 500}})
        self.assertIn("stitch-uncovered", codes(r))
        self.assertLess(r["coverage"], 0.999)

    def test_bad_seam_measurements_block(self):
        r = gm.panorama_stitch({
            "sources": [{"name": "a", "width": 1000, "height": 800},
                        {"name": "b", "width": 1000, "height": 800}],
            "overlap_fraction": 0.3,
            "seams": [{"reproj_px": 5.0, "seam_diff": 30.0,
                       "blend_px": 2}]})
        self.assertIn("stitch-reproj-high", codes(r))
        self.assertIn("stitch-seam-diff-high", codes(r))
        self.assertIn("stitch-blend-thin", codes(r))


SVG = ('<?xml version="1.0" encoding="UTF-8"?>\n'
       '<!-- editor comment -->\n'
       '<svg xmlns="http://www.w3.org/2000/svg" '
       'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
       'viewBox="0 0 100 100" width="100.0000" height="100.0000">\n'
       '  <metadata>lots of editor junk that ships nothing</metadata>\n'
       '  <rect id="bg" x="0.0000" y="0.0000" width="100.0000" '
       'height="100.0000" fill="#ffffff" opacity="1" '
       'inkscape:label="bg"/>\n'
       '  <path id="rose" d="M 10.123456 20.654321 '
       'L 80.111111 90.999999" stroke="#aa0000" '
       'stroke-width="2.5000" fill="none"/>\n'
       '  <text id="title">سلام يا وردة</text>\n'
       '</svg>')


class SvgExportTests(unittest.TestCase):
    def test_optimizer_shrinks_and_preserves(self):
        r = gm.svg_export({"svg": SVG, "render_diff": 0.5})
        self.assertTrue(r["ok"], r["text"])
        self.assertLess(r["after_bytes"], r["before_bytes"])
        self.assertGreater(r["savings_fraction"], 0.10)
        self.assertEqual(r["view_box"], "0 0 100 100")
        self.assertTrue(r["ids_preserved"])
        self.assertTrue(r["texts_preserved"])
        self.assertIn("سلام يا وردة", r["optimized_svg"])
        self.assertNotIn("metadata", r["optimized_svg"])
        self.assertNotIn("inkscape", r["optimized_svg"])

    def test_numbers_and_colours_shortened(self):
        out = gm.optimize_svg(SVG)
        self.assertIn('d="M 10.12 20.65 L 80.11 91"', out)
        self.assertIn('fill="#fff"', out)
        self.assertIn('stroke="#a00"', out)
        # stroke-width لا تُبتلع كـ width
        self.assertIn('stroke-width="2.5000"', out)

    def test_precision_zero_keeps_integer_zeros(self):
        # Regression (pen run304): precision 0 must not eat integer
        # zeros (10.0 -> "1") or emit a bare "-" for -0.4.
        out = gm.optimize_svg(
            '<svg viewBox="0 0 100 100">'
            '<rect x="10.0" y="100.0" width="20.0" height="5.0"/>'
            '<path d="M -10.0 -0.4 L 0.0 20.5"/></svg>', 0)
        self.assertIn('x="10"', out)
        self.assertIn('y="100"', out)
        self.assertIn('width="20"', out)
        self.assertIn('d="M -10 0 L 0 20"', out)
        r = gm.svg_export({"svg": SVG, "precision": 0})
        self.assertIn('width="100"', r["optimized_svg"])
        self.assertIn('d="M 10 21 L 80 91"', r["optimized_svg"])

    def test_already_minimal_warns_or_blocks(self):
        tiny = ('<svg viewBox="0 0 10 10">'
                '<rect id="a" width="10" height="10"/></svg>')
        r = gm.svg_export({"svg": tiny})
        self.assertIn("svg-no-savings", codes(r))
        self.assertFalse(r["ok"])

    def test_missing_viewbox_blocks(self):
        r = gm.svg_export({"svg": '<svg><!-- xxxxxxxxxxxxxxxxx -->'
                                  '<rect id="a" fill="#ffffff"/></svg>'})
        self.assertIn("svg-no-viewbox", codes(r))

    def test_risky_plugin_and_render_diff(self):
        r = gm.svg_export({"svg": SVG,
                           "plugins": ["removeViewBox", "bogusPlugin"],
                           "render_diff": 9.0})
        self.assertIn("svg-risky-plugin", codes(r))
        self.assertIn("svg-unknown-plugin", codes(r))
        self.assertIn("svg-render-diff-high", codes(r))
        self.assertFalse(r["ok"])


SPRITES = [{"name": "s%d" % i, "width": w, "height": h}
           for i, (w, h) in enumerate(
               [(200, 150), (120, 120), (90, 200), (64, 64),
                (180, 90), (100, 100), (50, 50), (150, 150)])]


class TextureAtlasTests(unittest.TestCase):
    def test_maxrects_packs_all_without_overlap(self):
        placements, unplaced = gm.maxrects_pack(
            SPRITES, 512, 512, padding=2, allow_rotation=True)
        self.assertEqual(unplaced, [])
        self.assertEqual(len(placements), len(SPRITES))
        for i, a in enumerate(placements):
            self.assertLessEqual(a["x"] + a["width"], 512)
            self.assertLessEqual(a["y"] + a["height"], 512)
            for b in placements[i + 1:]:
                overlap = (a["x"] < b["x"] + b["width"] + 2
                           and b["x"] < a["x"] + a["width"] + 2
                           and a["y"] < b["y"] + b["height"] + 2
                           and b["y"] < a["y"] + a["height"] + 2)
                self.assertFalse(overlap, (a, b))

    def test_gate_report_occupancy(self):
        r = gm.texture_atlas({"sprites": SPRITES, "width": 512,
                              "height": 512, "padding": 2,
                              "allow_rotation": True,
                              "power_of_two": True})
        self.assertTrue(r["ok"], r["text"])
        self.assertTrue(r["power_of_two"])
        used = sum(s["width"] * s["height"] for s in SPRITES)
        self.assertAlmostEqual(r["occupancy"], used / 512 ** 2,
                               places=4)

    def test_rotation_lets_tall_sprite_fit(self):
        sprites = [{"name": "wide", "width": 300, "height": 100},
                   {"name": "tall", "width": 100, "height": 300}]
        placements, unplaced = gm.maxrects_pack(
            sprites, 320, 320, padding=0, allow_rotation=True)
        self.assertEqual(unplaced, [])
        self.assertTrue(any(p["rotated"] for p in placements))

    def test_unplaced_blocks(self):
        r = gm.texture_atlas({
            "sprites": [{"name": "a", "width": 400, "height": 400},
                        {"name": "b", "width": 400, "height": 400}],
            "width": 512, "height": 512})
        self.assertIn("atlas-unplaced", codes(r))
        self.assertFalse(r["ok"])

    def test_false_pot_claim_blocks(self):
        r = gm.texture_atlas({"sprites": SPRITES, "width": 500,
                              "height": 500, "power_of_two": True})
        self.assertIn("atlas-pot-false", codes(r))

    def test_deterministic_order(self):
        first, _ = gm.maxrects_pack(SPRITES, 512, 512, 2, True)
        second, _ = gm.maxrects_pack(list(reversed(SPRITES)),
                                     512, 512, 2, True)
        self.assertEqual(first, second)


class ArapTests(unittest.TestCase):
    def test_rigid_translation_zero_strain(self):
        r = gm.arap_deform({
            "grid": {"cols": 4, "rows": 3, "dx": 40, "dy": 40},
            "handles": {"0": [10, 5], "3": [130, 5],
                        "8": [10, 85], "11": [130, 85]}})
        self.assertTrue(r["ok"], r["text"])
        self.assertEqual(r["max_strain"], 0.0)
        self.assertEqual(r["flipped_triangles"], 0)
        self.assertTrue(r["converged"])
        self.assertEqual(r["deformed"][5], [50.0, 45.0])

    def test_bend_honours_handles_no_flips(self):
        r = gm.arap_deform({
            "grid": {"cols": 6, "rows": 4, "dx": 40, "dy": 40},
            "handles": {"0": [0, 0], "18": [0, 120],
                        "5": [215, 25], "23": [215, 145]}})
        self.assertEqual(r["handle_error"], 0.0)
        self.assertEqual(r["flipped_triangles"], 0)
        self.assertTrue(r["converged"], r["text"])
        self.assertLess(r["mean_strain"], 0.12)
        self.assertEqual(r["deformed"][5], [215.0, 25.0])

    def test_stretch_is_measured_not_hidden(self):
        r = gm.arap_deform({
            "grid": {"cols": 4, "rows": 3, "dx": 40, "dy": 40},
            "handles": {"0": [0, 0], "8": [0, 80],
                        "3": [300, 0], "11": [300, 80]}})
        self.assertGreater(r["max_strain"], 0.45)
        self.assertIn("arap-strain-high", codes(r))
        self.assertFalse(r["ok"])

    def test_explicit_mesh_and_handle_list(self):
        vertices, triangles = gm.grid_mesh(3, 3, 10, 10)
        r = gm.arap_deform({
            "vertices": vertices, "triangles": triangles,
            "handles": [{"index": 0, "x": 0, "y": 0},
                        {"index": 2, "x": 25, "y": 5},
                        {"index": 6, "x": 0, "y": 20},
                        {"index": 8, "x": 25, "y": 25}]})
        self.assertEqual(r["handle_error"], 0.0)
        self.assertEqual(r["flipped_triangles"], 0)

    def test_too_few_handles_warns_as_error(self):
        r = gm.arap_deform({
            "grid": {"cols": 3, "rows": 3},
            "handles": {"0": [0, 0]}})
        self.assertIn("arap-too-few-handles", codes(r))
        self.assertFalse(r["ok"])

    def test_grid_mesh_shape(self):
        vertices, triangles = gm.grid_mesh(4, 3, 40, 40)
        self.assertEqual(len(vertices), 12)
        self.assertEqual(len(triangles), 12)
        self.assertEqual(vertices[11], [120.0, 80.0])


class RegistryTests(unittest.TestCase):
    def test_nine_capabilities_registered(self):
        expected = {"audio.health", "text.word_alignment",
                    "audio.loudnorm_job", "render.tiled_upscale",
                    "look.palette_gate", "render.panorama_stitch",
                    "visual.svg_export", "render.texture_atlas",
                    "motion.arap_deform"}
        self.assertEqual(set(gm.HANDLERS), expected)
        self.assertEqual(set(gm.INFO), expected)
        for purpose, inputs in gm.INFO.values():
            self.assertTrue(purpose and inputs)


if __name__ == "__main__":
    unittest.main()
