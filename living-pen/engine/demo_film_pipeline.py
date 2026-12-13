"""Demo: film_pipeline — storyboard, animatic, whiteboard draw-on render,
scene-JSON deterministic render, paper-collage layered render.

Run:  python3 demo_film_pipeline.py
Out:  film_demo_out/pipeline_plan.json, whiteboard_input.png,
      whiteboard_drawon.mp4 + whiteboard_drawon_report.json,
      scene_json.mp4 + scene_json_report.json,
      paper_collage.mp4 + paper_collage_report.json,
      diary_master.png, diary_reveal.mp4 + diary_reveal_report.json,
      thread_video.mp4 + thread_video_report.json,
      motion_ir.mp4 + motion_ir_report.json,
      walkthrough.mp4 + walkthrough_report.json,
      launch_film.mp4 + launch_film_report.json,
      animatic.mp4 + animatic_report.json,
      style_piece.mp4 + style_piece_report.json,
      scrub_piece.mp4 + scrub_piece_report.json,
      graph_countup.mp4 + graph_contact_sheet.jpg
      + graph_countup_report.json,
      math_explainer.mp4 + math_last_frame.png
      + math_explainer_report.json,
      taste_reel.mp4 + taste_last_frame.png
      + taste_reel_report.json,
      taste_qc_report.json + taste_qc_sheet.png,
      launch_pack.mp4 + launch_pack_qa_sheet.png
      + launch_pack_report.json,
      style_batch/ + style_batch_report.json,
      workprint/workprint.mp4 + workprint_report.json,
      workprint_audio/workprint.mp4 + workprint_audio_report.json,
      flip_compare/flip_compare.mp4 + flip_compare_report.json,
      scene_graph/scene_graph.mp4 + scene_graph_report.json,
      lower_third/lower_third.mp4 + lower_third_report.json,
      render_budget/glow/lower_third.mp4
      + render_budget_report.json,
      delivery/instagram_reel.mp4 + delivery_report.json,
      loudness/loudness_demo.mp4 + loudness_report.json,
      wireframe_reveal/wireframe_reveal.mp4
      + wireframe_reveal_report.json,
      reel_manifest/reel_manifest.mp4
      + reel_manifest.json + reel_manifest_report.json,
      brief_direction.json + brief_report.json.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from film_pipeline import (animatic_plan, audiobook_timings_plan,
                           anatomy_figure_plan,
                           beat_grid_plan,
                           brief_manifest_plan,
                           causal_arc_plan, check_audiobook_timings,
                           check_word_alignment,
                           concept_contract_plan,
                           continuity_compare_plan,
                           delivery_approval_plan,
                           delivery_preset_plan, doubt_proof_plan,
                           cel_story_frame_hash,
                           doodle_draw_plan,
                           doodle_frame_hash,
                           draw_anatomy_frame,
                           draw_doodle_frame,
                           draw_evidence_wall_frame,
                           draw_handdraw_frame,
                           draw_painting_reveal_frame,
                           handdraw_narration_plan,
                           draw_papercraft_frame,
                           papercraft_frame_hash,
                           papercraft_scene_plan,
                           render_anatomy_reel,
                           render_doodle_reel,
                           render_evidence_wall_reel,
                           render_handdraw_reel,
                           render_painting_reveal_reel,
                           render_papercraft_reel,
                           cel_story_plan,
                           draw_cel_story_frame,
                           evidence_wall_frame_hash,
                           evidence_wall_plan,
                           painting_reveal_frame_hash,
                           painting_reveal_plan,
                           draw_flip_frame,
                           draw_green_screen_captions_frame,
                           draw_lower_third_frame,
                           draw_pov_shot_frame,
                           draw_read_timing_frame,
                           draw_reading_frame,
                           draw_scene_graph_frame,
                           draw_split_talking_head_frame,
                           draw_stage_story_frame,
                           draw_wireframe_reveal_frame,
                           dual_master_audio_plan,
                           flip_transition_plan, graph_countup_plan,
                           green_screen_captions_frame_hash,
                           green_screen_captions_plan,
                           launch_film_structure_plan, launch_pack_plan,
                           load_reel_manifest,
                           lower_third_plan, make_shot, make_storyboard,
                           math_explainer_plan, probe_media,
                           probe_media_matches, pov_shot_frame_hash,
                           pov_shot_plan, qa_sheet_gate_plan,
                           qc_rendered_video, render_animatic,
                           render_budget_plan, render_budget_report,
                           render_diary_page_reveal, render_delivery,
                           render_flip_reel, render_graph_countup,
                           render_green_screen_captions_reel,
                           render_launch_film, render_launch_pack_piece,
                           render_lower_third, render_math_explainer, render_motion_ir,
                           render_paper_collage_scene, render_qc_plan,
                           render_reading_reel,
                           render_reads_sheet_reel,
                           render_read_timing_reel,
                           render_cel_story_reel,
                           render_pov_shot_reel,
                           render_review_sheet,
                           render_rhythm_reel,
                           render_scene_graph, render_scene_json,
                           render_scrub_piece,
                           render_split_talking_head_reel,
                           render_stage_story_reel,
                           render_story_short_reel,
                           render_style_batch, render_style_piece,
                           render_taste_reel,
                           render_template_pack_reel,
                           render_thread_video, render_turntable,
                           render_walkthrough,
                           render_whiteboard_drawon,
                           render_wireframe_reveal, render_with_budget,
                           render_word_timeline_reel,
                           render_workprint,
                           reading_reel_plan,
                           reading_reel_plan_from_text,
                           read_timing_plan,
                           reads_sheet_plan,
                           reel_manifest_fingerprint,
                           reel_manifest_mark_stage,
                           reel_manifest_plan,
                           reel_manifest_resume,
                           review_sheet_plan,
                           rig_calibration_plan,
                           rhythm_sheet_plan,
                           run_pipeline, scene_graph_plan,
                           save_reel_manifest,
                           safe_area_contact_sheet_plan, scrub_timeline_plan,
                           split_talking_head_plan,
                           stage_story_plan,
                           story_short_plan,
                           story_grammar_plan, style_batch_plan,
                           style_kit_plan,
                           taste_dials_plan, template_pack_plan,
                           text_preflight_plan,
                           total_duration,
                           upgrade_manifest_plan, validate_storyboard,
                           verify_delivery, vo_word_budget_plan,
                           watch_plan,
                           wireframe_reveal_plan,
                           word_timeline_reel_plan,
                           word_timeline_spine_plan)

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "film_demo_out")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    board = make_storyboard("Sunrise walk", [
        make_shot("s1", "Sunrise over layered hills", 3.0, "crossfade",
                  {"kind": "push-in", "zoom": 0.12}),
        make_shot("s2", "Walker crosses the hill", 3.0, "fade-black",
                  {"kind": "pan", "dx": 0.15}),
    ], fps=24, width=1080, height=1920)
    print("valid:", validate_storyboard(board))
    print("total duration:", total_duration(board), "s")
    plan = animatic_plan(board)
    for p in plan:
        print(p["shot_id"], p["start_frame"], "->", p["end_frame"],
              p["transition_out"])

    def storyboard_stage(ctx):
        ctx["plan"] = plan
        return {"shots": len(plan), "frames": sum(p["frames"] for p in plan)}

    def animatic_stage(ctx):
        return {"frames": sum(p["frames"] for p in ctx["plan"])}

    def export_stage(ctx):
        return {"format": "1080x1920 24fps"}

    report = run_pipeline([
        ("storyboard", storyboard_stage),
        ("animatic", animatic_stage),
        ("export", export_stage),
    ])
    print("pipeline ok:", report["ok"])
    for s in report["stages"]:
        print(" ", s["stage"], s["status"], s["detail"])
    # Whiteboard draw-on: a finished line drawing rendered stroke by
    # stroke into a real MP4 (the executable ink-component path).
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (540, 960), (255, 255, 255))
    d = ImageDraw.Draw(img)
    ink = (30, 30, 90)
    d.ellipse([380, 70, 480, 170], outline=(200, 120, 20), width=7)
    for x1, y1, x2, y2 in [(430, 30, 430, 55), (495, 120, 520, 120),
                           (365, 120, 340, 120), (480, 55, 500, 35),
                           (380, 55, 360, 35)]:
        d.line([x1, y1, x2, y2], fill=(200, 120, 20), width=7)
    d.arc([60, 110, 240, 210], start=180, end=360, fill=ink, width=7)
    d.line([60, 160, 240, 160], fill=ink, width=7)
    d.rectangle([140, 480, 400, 760], outline=ink, width=8)
    d.line([110, 480, 270, 340], fill=(160, 40, 40), width=9)
    d.line([270, 340, 430, 480], fill=(160, 40, 40), width=9)
    d.rectangle([235, 610, 305, 760], outline=ink, width=7)
    d.ellipse([255, 680, 270, 695], fill=ink)
    d.rectangle([165, 530, 225, 590], outline=ink, width=6)
    d.line([90, 760, 90, 620], fill=(40, 110, 50), width=9)
    d.ellipse([35, 500, 145, 625], outline=(40, 110, 50), width=7)
    d.line([40, 800, 500, 800], fill=ink, width=8)
    for x in range(70, 500, 55):
        d.line([x, 800, x - 14, 845], fill=(40, 110, 50), width=6)
    input_png = os.path.join(OUT_DIR, "whiteboard_input.png")
    img.save(input_png)
    drawon = render_whiteboard_drawon(
        input_png, os.path.join(OUT_DIR, "whiteboard_drawon.mp4"),
        duration=4.0, fps=24, hold_seconds=1.0, overwrite=True)
    print("whiteboard draw-on:", drawon["component_count"], "components,",
          drawon["ink_pixels"], "ink px,", drawon["frames"], "frames")
    print("wrote", drawon["out_mp4"], drawon["sha256"][:16])
    with open(os.path.join(OUT_DIR, "whiteboard_drawon_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(drawon, fh, indent=2)

    # Scene-JSON deterministic render (tmd-anim model): an agent-written
    # scene JSON project rendered by one pure drawFrame(project, t) path
    # shared by preview and export.
    project = {
        "width": 540, "height": 960, "background": [245, 235, 215],
        "scenes": [
            {"id": "title", "start": 0.0, "end": 2.0, "elements": [
                {"kind": "ellipse", "x": 220, "y": 120, "w": 100,
                 "h": 100, "fill": [200, 120, 20]},
                {"kind": "text", "x": 150, "y": 300, "text": "SUNRISE",
                 "size": 64, "fill": [30, 30, 90]},
                {"kind": "line", "x1": 60, "y1": 400, "x2": 480, "y2": 400,
                 "fill": [160, 40, 40], "width": 6},
            ]},
            {"id": "walk", "start": 2.0, "end": 4.0, "elements": [
                {"kind": "rect", "x": 0, "y": 700, "w": 540, "h": 260,
                 "fill": [40, 110, 50]},
                {"kind": "ellipse", "x": 220, "y": 120, "w": 100,
                 "h": 100, "fill": [200, 120, 20]},
                {"kind": "text", "x": 170, "y": 500, "text": "WALK",
                 "size": 64, "fill": [30, 30, 90]},
            ]},
        ],
    }
    scene_json = render_scene_json(
        project, os.path.join(OUT_DIR, "scene_json.mp4"),
        fps=24, overwrite=True)
    print("scene JSON render:", scene_json["scenes"], "scenes,",
          scene_json["elements"], "elements,", scene_json["frames"],
          "frames, deterministic:", scene_json["deterministic"])
    print("wrote", scene_json["out_mp4"], scene_json["sha256"][:16])
    with open(os.path.join(OUT_DIR, "scene_json_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(scene_json, fh, indent=2)

    # Paper-collage layered render (paper-collage-video model): torn
    # paper pieces with cream fringe and soft shadow, slow push-in
    # with depth parallax, drawn by one pure drawFrame(t) path.
    collage = {
        "width": 540, "height": 960, "background": "#F5EBD7",
        "duration": 3.0,
        "layers": [
            {"name": "sky", "z": 0, "depth": 0.1,
             "box": [0, 0, 540, 960], "fill": "#E8D9B0"},
            {"name": "hill", "z": 1, "depth": 0.5,
             "box": [0, 640, 540, 320], "fill": "#286E32"},
            {"name": "sun", "z": 2, "depth": 0.9,
             "box": [380, 80, 120, 120], "fill": "#C87820",
             "enter_seconds": 0.5},
        ],
    }
    paper_collage = render_paper_collage_scene(
        collage, os.path.join(OUT_DIR, "paper_collage.mp4"),
        fps=24, overwrite=True)
    print("paper collage:", paper_collage["layers"], "layers,",
          paper_collage["frames"], "frames, deterministic:",
          paper_collage["deterministic"])
    print("wrote", paper_collage["out_mp4"], paper_collage["sha256"][:16])
    with open(os.path.join(OUT_DIR, "paper_collage_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(paper_collage, fh, indent=2)

    # Diary-page layered reveal (story-to-handdrawn-video model): one
    # finished master page (text + illustration) revealed text ->
    # locally derived grayscale -> full colour by one pure
    # drawFrame(t) path shared by preview and export.
    from PIL import ImageFont
    master_img = Image.new("RGB", (540, 960), (245, 235, 215))
    md = ImageDraw.Draw(master_img)
    md.rectangle([0, 140, 540, 640], fill=(178, 208, 232))
    md.ellipse([360, 190, 480, 310], fill=(200, 120, 20))
    md.rectangle([0, 640, 540, 960], fill=(40, 110, 50))
    md.rectangle([60, 200, 300, 560], outline=(30, 30, 90), width=8)
    md.line([60, 380, 300, 380], fill=(30, 30, 90), width=6)
    md.line([180, 200, 180, 560], fill=(30, 30, 90), width=6)
    # Cat silhouette sitting on the sill.
    md.ellipse([330, 700, 470, 830], fill=(30, 30, 90))
    md.polygon([(350, 720), (365, 660), (385, 715)], fill=(30, 30, 90))
    md.polygon([(425, 715), (445, 660), (460, 720)], fill=(30, 30, 90))
    md.arc([440, 760, 520, 860], start=270, end=90,
           fill=(30, 30, 90), width=10)
    try:
        title_font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 44)
    except (OSError, IOError):
        title_font = ImageFont.load_default()
    md.text((36, 30), "THE CAT SITS", font=title_font, fill=(30, 30, 90))
    md.text((36, 82), "BY THE WINDOW", font=title_font,
            fill=(30, 30, 90))
    master_png = os.path.join(OUT_DIR, "diary_master.png")
    master_img.save(master_png)
    diary_reveal = render_diary_page_reveal(
        master_png, os.path.join(OUT_DIR, "diary_reveal.mp4"),
        fps=24, overwrite=True, text_band_height=140,
        text_seconds=1.0, grayscale_seconds=1.0, colour_seconds=1.0,
        style_id="HS-128")
    print("diary reveal:", diary_reveal["frames"], "frames, style",
          diary_reveal["style_id"], ", deterministic:",
          diary_reveal["deterministic"])
    print("wrote", diary_reveal["out_mp4"], diary_reveal["sha256"][:16])
    with open(os.path.join(OUT_DIR, "diary_reveal_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(diary_reveal, fh, indent=2)

    # Thread video: a local thread dict becomes a 9:16 card video.
    thread = {"title": "The cat who learned to knock on the door",
              "subreddit": "cats", "author": "window_watcher",
              "upvotes": 1234,
              "comments": [
                  {"author": "sunbeam_fan",
                   "text": "The cat naps in the sun and dreams of birds",
                   "upvotes": 87},
                  {"author": "night_owl",
                   "text": "Mine does the same every afternoon",
                   "upvotes": 12}]}
    thread_video = render_thread_video(
        thread, os.path.join(OUT_DIR, "thread_video.mp4"),
        fps=24, overwrite=True, wpm=300.0)
    print("thread video:", thread_video["frames"], "frames,",
          thread_video["segments"], "segments, deterministic:",
          thread_video["deterministic"])
    print("wrote", thread_video["out_mp4"], thread_video["sha256"][:16])
    with open(os.path.join(OUT_DIR, "thread_video_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(thread_video, fh, indent=2)

    # Motion IR: a declarative vector-motion timeline (panel slides in,
    # title fades in, slow camera zoom, pointer lands on its hotspot)
    # rendered with the 11 anti-flop gates and 3-subframe motion blur.
    motion_ir = {
        "width": 540, "height": 960, "background": "#F5EBD7",
        "duration": 3.0,
        "tracks": [
            {"id": "panel", "kind": "rect", "fill": "#1E78C8",
             "keyframes": [
                 {"t": 0.0, "x": -160, "y": 400, "w": 200, "h": 120,
                  "opacity": 1.0, "scale": 1.0},
                 {"t": 1.0, "x": 40, "y": 400, "w": 200, "h": 120,
                  "opacity": 1.0, "scale": 1.0},
                 {"t": 3.0, "x": 40, "y": 400, "w": 200, "h": 120,
                  "opacity": 1.0, "scale": 1.0}]},
            {"id": "sun", "kind": "ellipse", "fill": "#E8A020",
             "keyframes": [
                 {"t": 0.0, "x": 400, "y": 150, "w": 90, "h": 90,
                  "opacity": 1.0, "scale": 1.0},
                 {"t": 3.0, "x": 400, "y": 150, "w": 90, "h": 90,
                  "opacity": 1.0, "scale": 1.0}]},
            {"id": "title", "kind": "text", "fill": "#202020",
             "text": "MOTION IR", "size": 64,
             "keyframes": [{"t": 0.0, "x": 60, "y": 120, "opacity": 0.0},
                           {"t": 1.0, "x": 60, "y": 120, "opacity": 1.0},
                           {"t": 3.0, "x": 60, "y": 120, "opacity": 1.0}]},
            {"id": "cam", "kind": "camera",
             "keyframes": [{"t": 0.0, "cx": 270, "cy": 480, "zoom": 1.0},
                           {"t": 3.0, "cx": 270, "cy": 480, "zoom": 1.08}]},
            {"id": "cursor", "kind": "pointer",
             "keyframes": [{"t": 0.0, "x": 60, "y": 800},
                           {"t": 1.5, "x": 140, "y": 480},
                           {"t": 3.0, "x": 140, "y": 480}],
             "hotspots": [{"t": 1.5, "x": 140, "y": 480,
                           "label": "panel"}]},
        ],
    }
    motion_ir_video = render_motion_ir(
        motion_ir, os.path.join(OUT_DIR, "motion_ir.mp4"),
        fps=24, overwrite=True, motion_blur=True)
    print("motion IR:", motion_ir_video["frames"], "frames, gates",
          motion_ir_video["gates_passed"], ", deterministic:",
          motion_ir_video["deterministic"])
    print("wrote", motion_ir_video["out_mp4"],
          motion_ir_video["sha256"][:16])
    with open(os.path.join(OUT_DIR, "motion_ir_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(motion_ir_video, fh, indent=2)

    # Phone walkthrough: a code-drawn place (gate, tower, old tree,
    # bench, sign) walked through a simulated phone camera — gait bob
    # tied to the distance walked, deterministic hand shake, a
    # stabilizer that trails the walker, focus settling on each stop's
    # look target.
    walkthrough = {
        "world": {
            "width": 2160, "height": 1920, "background": "#EAD9B8",
            "ground": "#B99B6B", "ground_y": 1200,
            "landmarks": [
                {"id": "gate", "kind": "arch", "x": 180, "y": 850,
                 "w": 240, "h": 350, "fill": "#8A5A3B", "label": "Gate"},
                {"id": "tower", "kind": "rect", "x": 700, "y": 700,
                 "w": 200, "h": 500, "fill": "#7A6A9A",
                 "label": "Tower"},
                {"id": "tree", "kind": "circle", "x": 1200, "y": 800,
                 "w": 180, "h": 180, "fill": "#3E7A3E",
                 "label": "Old tree"},
                {"id": "bench", "kind": "rect", "x": 1330, "y": 1100,
                 "w": 260, "h": 80, "fill": "#5A4632", "label": "Bench"},
                {"id": "sign", "kind": "rect", "x": 1850, "y": 900,
                 "w": 160, "h": 300, "fill": "#C82828", "label": "Sign"},
            ],
        },
        "stops": [
            {"x": 300, "y": 1300, "dwell": 0.8, "look": "gate"},
            {"x": 700, "y": 1300, "dwell": 0.8, "look": "tower"},
            {"x": 1400, "y": 1300, "dwell": 1.0, "look": "bench"},
        ],
    }
    walkthrough_video = render_walkthrough(
        walkthrough, os.path.join(OUT_DIR, "walkthrough.mp4"),
        fps=24, overwrite=True, walk_speed=250.0)
    print("walkthrough:", walkthrough_video["frames"], "frames,",
          walkthrough_video["stops"], "stops,",
          walkthrough_video["legs"], "legs, deterministic:",
          walkthrough_video["deterministic"])
    print("wrote", walkthrough_video["out_mp4"],
          walkthrough_video["sha256"][:16])
    with open(os.path.join(OUT_DIR, "walkthrough_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(walkthrough_video, fh, indent=2)

    # Launch film: six slots, one Lens shot each (lieflat-code-video
    # model) — Hook dolly-in, Ask pan, Work tracking, Proof orbit,
    # Handoff crane-up, Close end lockup.
    launch_slots = [
        {"slot": "Hook", "shot": "dolly_in", "duration": 1.5,
         "title": "Hook"},
        {"slot": "Ask", "shot": "pan", "duration": 1.5, "title": "Ask",
         "params": {"dx": 0.2}},
        {"slot": "Work", "shot": "tracking", "duration": 2.0,
         "title": "Work", "params": {"dx": -0.2, "zoom": 0.05}},
        {"slot": "Proof", "shot": "orbit", "duration": 2.0,
         "title": "Proof", "params": {"dx": 0.15, "zoom": 0.05}},
        {"slot": "Handoff", "shot": "crane_up", "duration": 1.5,
         "title": "Handoff", "params": {"dy": -0.12}},
        {"slot": "Close", "shot": "end_lockup", "duration": 1.5,
         "title": "Close"},
    ]
    launch_plan = launch_film_structure_plan(launch_slots, fps=24)
    assert launch_plan["ok"], launch_plan["errors"]
    launch_film_video = render_launch_film(
        launch_plan, os.path.join(OUT_DIR, "launch_film.mp4"),
        fps=24, overwrite=True)
    print("launch film:", launch_film_video["frames"], "frames,",
          launch_film_video["duration"], "s, shots",
          ", ".join(launch_film_video["shots"]), ", deterministic:",
          launch_film_video["deterministic"])
    print("wrote", launch_film_video["out_mp4"],
          launch_film_video["sha256"][:16])
    with open(os.path.join(OUT_DIR, "launch_film_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(launch_film_video, fh, indent=2)

    # Greybox animatic: brief gate + upgrade manifest (video-studio
    # model) — the word budget refuses an over-long script, the middle
    # shot stays a greybox placeholder until it is upgraded.
    animatic_script = ("The Living Pen draws every frame in code. "
                       "No camera, no footage, just Python. "
                       "Light and timing.")
    budget = vo_word_budget_plan(animatic_script, 8.0, aspect="9:16")
    assert budget["ok"], budget["errors"]
    print("animatic budget:", budget["word_count"], "words of",
          budget["word_budget"], "at", budget["wpm"], "wpm")
    animatic_manifest = upgrade_manifest_plan([
        {"id": "hook", "prompt": "A pen draws a sunrise in code",
         "say": "The Living Pen draws every frame in code.",
         "camera_intent": "Slow push-in on the drawing hand.",
         "duration": 3.0, "upgrade": False,
         "first_keyframe": "hook_first.png",
         "last_keyframe": "hook_last.png"},
        {"id": "craft", "prompt": "Code lines become hills and light",
         "say": "No camera, no footage, just Python.",
         "camera_intent": "Gentle pan left across the scene.",
         "duration": 2.5, "upgrade": True},
        {"id": "close", "prompt": "The finished film holds on screen",
         "say": "Light and timing.",
         "camera_intent": "Static lockup, hold the frame.",
         "duration": 2.5, "upgrade": False,
         "first_keyframe": "close_first.png",
         "last_keyframe": "close_last.png"},
    ], fps=24)
    assert animatic_manifest["ok"], animatic_manifest["errors"]
    animatic_video = render_animatic(
        animatic_manifest, os.path.join(OUT_DIR, "animatic.mp4"),
        fps=24, overwrite=True)
    print("animatic:", animatic_video["frames"], "frames,",
          animatic_video["duration"], "s, greybox:",
          animatic_video["greybox_count"], ", deterministic:",
          animatic_video["deterministic"])
    print("wrote", animatic_video["out_mp4"],
          animatic_video["sha256"][:16])
    with open(os.path.join(OUT_DIR, "animatic_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(animatic_video, fh, indent=2)

    # Style-kit piece: one story grammar, one drawing kit
    # (cth9191/animate model) — the spark gains a ray each beat,
    # the crosshatch ink line boils on 2s, silence sits before the
    # payoff, and the end (shining) is the start (asleep) changed.
    style_kit = style_kit_plan("crosshatch")
    assert style_kit["ok"], style_kit["errors"]
    style_grammar = story_grammar_plan("chronology", [
        {"id": "dawn", "text": "The spark wakes at dawn",
         "duration": 1.0, "silence": False, "state": "asleep"},
        {"id": "rise", "text": "The spark climbs the hill",
         "duration": 1.0, "silence": True, "state": "climbing"},
        {"id": "shine", "text": "The spark shines over the town",
         "duration": 1.0, "silence": False, "state": "shining"}],
        3.0, hero="spark", fps=24)
    assert style_grammar["ok"], style_grammar["errors"]
    style_video = render_style_piece(
        style_kit, style_grammar,
        os.path.join(OUT_DIR, "style_piece.mp4"), fps=24, overwrite=True)
    print("style piece:", style_video["style"], style_video["frames"],
          "frames,", style_video["duration"], "s, deterministic:",
          style_video["deterministic"])
    print("wrote", style_video["out_mp4"], style_video["sha256"][:16])
    with open(os.path.join(OUT_DIR, "style_piece_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(style_video, fh, indent=2)

    # Scrub-driven piece: a lantern that comes apart as you scroll
    # (oil-oil/oil-motion model) -- the contract locks the subject,
    # the keyframes are confirmed first, and the same input position
    # always shows the same frame.
    scrub_contract = concept_contract_plan(
        {"name": "Lantern",
         "identity": ["brass body", "warm glass"],
         "parts": ["cap", "glass", "ring", "base"]},
        "warm workshop", "parts separate as you scroll",
        "separate", "scroll", "scrub",
        ["brass stays brass", "glass stays warm"])
    assert scrub_contract["ok"], scrub_contract["errors"]
    scrub_timeline = scrub_timeline_plan([
        {"progress": 0.0, "state": "assembled",
         "label": "the lantern whole"},
        {"progress": 0.5, "state": "opening",
         "label": "parts lift apart"},
        {"progress": 1.0, "state": "exploded",
         "label": "every part on show"}], 3.0, fps=24)
    assert scrub_timeline["ok"], scrub_timeline["errors"]
    scrub_video = render_scrub_piece(
        scrub_contract, scrub_timeline,
        os.path.join(OUT_DIR, "scrub_piece.mp4"), fps=24, overwrite=True)
    print("scrub piece:", scrub_video["subject"], scrub_video["frames"],
          "frames,", scrub_video["duration"], "s, driver:",
          scrub_video["driver"], ", deterministic:",
          scrub_video["deterministic"])
    print("wrote", scrub_video["out_mp4"], scrub_video["sha256"][:16])
    with open(os.path.join(OUT_DIR, "scrub_piece_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(scrub_video, fh, indent=2)

    graph = graph_countup_plan([
        {"label": "Jan 26", "value": 1200},
        {"label": "Mar 26", "value": 2100},
        {"label": "May 26", "value": 3400},
        {"label": "Jul 26", "value": 5000},
        {"label": "Sep 26", "value": 9000},
        {"label": "Nov 26", "value": 24000},
        {"label": "Jan 27", "value": 51000},
        {"label": "Mar 27", "value": 78000},
        {"label": "May 27", "value": 100000}],
        4.0, fps=24, caption="0 to 100K followers in 9 months")
    assert graph["ok"], graph["errors"]
    graph_sheet = safe_area_contact_sheet_plan(
        [0.0, 1.0, 2.0, 3.0, 4.0], 4.0, fps=24, cols=3)
    assert graph_sheet["ok"], graph_sheet["errors"]
    graph_video = render_graph_countup(
        graph, graph_sheet,
        os.path.join(OUT_DIR, "graph_countup.mp4"),
        os.path.join(OUT_DIR, "graph_contact_sheet.jpg"),
        fps=24, overwrite=True)
    print("graph count-up:", graph_video["final_value"],
          graph_video["frames"], "frames,",
          graph_video["duration"], "s, deterministic:",
          graph_video["deterministic"])
    print("wrote", graph_video["out_mp4"], graph_video["sha256"][:16])
    print("wrote", graph_video["out_sheet"],
          graph_video["sheet_sha256"][:16])
    with open(os.path.join(OUT_DIR, "graph_countup_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(graph_video, fh, indent=2)

    math = math_explainer_plan(
        "x^2", -3.0, 3.0,
        ["y = x^2", "y = (x + 1)^2", "y = x^2 + 2x + 1"],
        4.0, fps=24, title="How a square grows")
    assert math["ok"], math["errors"]
    math_video = render_math_explainer(
        math, os.path.join(OUT_DIR, "math_explainer.mp4"),
        os.path.join(OUT_DIR, "math_last_frame.png"),
        fps=24, overwrite=True)
    print("math explainer:", math_video["function"],
          math_video["frames"], "frames,",
          math_video["duration"], "s, deterministic:",
          math_video["deterministic"])
    print("wrote", math_video["out_mp4"], math_video["sha256"][:16])
    print("wrote", math_video["out_png"],
          math_video["png_sha256"][:16])
    with open(os.path.join(OUT_DIR, "math_explainer_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(math_video, fh, indent=2)

    taste = taste_dials_plan(
        "high-end", 8, 6, 4, "A reel with taste",
        "Three dials, five modes, zero defaults",
        ["Asymmetric title", "Staggered cards", "Spring motion"],
        "Try the dials", 4.0, fps=24)
    assert taste["ok"], taste["errors"]
    taste_video = render_taste_reel(
        taste, os.path.join(OUT_DIR, "taste_reel.mp4"),
        os.path.join(OUT_DIR, "taste_last_frame.png"),
        fps=24, overwrite=True)
    print("taste reel:", taste_video["mode"], taste_video["easing"],
          taste_video["frames"], "frames,",
          taste_video["duration"], "s, deterministic:",
          taste_video["deterministic"])
    print("wrote", taste_video["out_mp4"], taste_video["sha256"][:16])
    print("wrote", taste_video["out_png"],
          taste_video["png_sha256"][:16])
    with open(os.path.join(OUT_DIR, "taste_reel_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(taste_video, fh, indent=2)

    # Render QC (frame-motion `pops`/`loop` model, wired in): the
    # finished taste reel is decoded and checked for pops, flashes,
    # loop seam and frozen spans, with a flagged contact sheet.
    qc = render_qc_plan(os.path.join(OUT_DIR, "taste_reel.mp4"))
    assert qc["ok"], qc["errors"]
    taste_qc = qc_rendered_video(
        qc, os.path.join(OUT_DIR, "taste_qc_report.json"),
        os.path.join(OUT_DIR, "taste_qc_sheet.png"), overwrite=True)
    print("taste QC:", "PASS" if taste_qc["ok"] else "FAIL",
          taste_qc["frames"], "frames,",
          len(taste_qc["pops"]), "pops,",
          taste_qc["flash"]["general_flashes"], "flashes,",
          len(taste_qc["frozen_spans"]), "frozen spans")
    print("wrote", taste_qc["out_json"])
    print("wrote", taste_qc["out_sheet"],
          taste_qc["sheet_sha256"][:16])

    # Commercial launch pack (codefilm-studio model, wired in):
    # one style pack, beat-locked dual-master audio, and the
    # mandatory 16-frame QA sheet gate before the full render.
    pack = launch_pack_plan(
        "kinetic-launch", "Living Pen",
        "A film made of code, frame by frame",
        ["Deterministic frames", "Beat-locked cuts"],
        "Try the Pen", 4.0, fps=24, shots=4)
    assert pack["ok"], pack["errors"]
    audio = dual_master_audio_plan(4.0, bpm=120, t_start=0.0,
                                   cuts=[2.0], rms_db=-17.4,
                                   peak_dbfs=-1.0, fps=24)
    assert audio["ok"], audio["errors"]
    gate = qa_sheet_gate_plan(pack["shots"], 4.0, fps=24, frames=16)
    assert gate["ok"], gate["errors"]
    launch_pack_video = render_launch_pack_piece(
        pack, audio, gate,
        os.path.join(OUT_DIR, "launch_pack.mp4"),
        os.path.join(OUT_DIR, "launch_pack_qa_sheet.png"),
        fps=24, overwrite=True)
    print("launch pack:", launch_pack_video["pack_id"],
          launch_pack_video["frames"], "frames,",
          len(launch_pack_video["qa_frames"]), "QA frames,",
          "deterministic:",
          launch_pack_video["deterministic"])
    print("wrote", launch_pack_video["out_mp4"],
          launch_pack_video["sha256"][:16])
    print("wrote", launch_pack_video["out_sheet"],
          launch_pack_video["sheet_sha256"][:16])
    with open(os.path.join(OUT_DIR, "launch_pack_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(launch_pack_video, fh, indent=2)

    # Style batch (lumreels model, wired in): one content in two
    # styles, typography preflight before any frame renders.
    batch = style_batch_plan(
        {"headline": "The Pen draws every frame",
         "lines": ["One script, many styles",
                   "Type checked before a single frame renders"],
         "cta": "Make yours"},
        ["riso", "math"], 3.0, fps=24)
    assert batch["ok"], batch["errors"]
    batch_preflight = text_preflight_plan(batch)
    assert batch_preflight["ok"], batch_preflight["errors"]
    style_batch_video = render_style_batch(
        batch, batch_preflight,
        os.path.join(OUT_DIR, "style_batch"),
        fps=24, overwrite=True)
    print("style batch:", len(style_batch_video["videos"]),
          "videos,",
          style_batch_video["videos"][0]["frames"], "frames each,",
          "deterministic:",
          all(v["deterministic"]
              for v in style_batch_video["videos"]))
    for video in style_batch_video["videos"]:
        print("wrote", video["out_mp4"], video["sha256"][:16])
    with open(os.path.join(OUT_DIR, "style_batch_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(style_batch_video, fh, indent=2)

    # Workprint loop (make-the-film model, wired in): causal arc,
    # doubt proof, low-res workprint, delivery verification.
    from PIL import Image, ImageDraw

    import numpy as np

    def _crane_frame(t, width, height):
        img = Image.new("RGB", (width, height), (245, 235, 215))
        draw = ImageDraw.Draw(img)
        sun_x = int(width * (0.2 + 0.6 * (t / 3.0)))
        draw.ellipse([sun_x - 18, 60, sun_x + 18, 96],
                     fill=(255, 180, 60))
        draw.line([(0, int(height * 0.75)),
                   (width, int(height * 0.75))],
                  fill=(90, 70, 50), width=3)
        cx = int(width * (0.3 + 0.4 * (t / 3.0)))
        flap = int(14 * abs(((t * 2) % 2) - 1))
        # The arc says the crane lifts off after t=1.0 s: it must
        # visibly rise off the desk line, not just bob on it.
        lift = int(120 * max(0.0, (t - 1.0) / 2.0))
        cy = int(height * 0.75 - 30 - flap - lift)
        draw.polygon([(cx, cy - 14), (cx - 22, cy + 10),
                      (cx + 22, cy + 10)], fill=(60, 60, 120))
        draw.polygon([(cx, cy - 14), (cx - 30, cy - 2),
                      (cx, cy + 2)], fill=(90, 90, 150))
        draw.polygon([(cx, cy - 14), (cx + 30, cy - 2),
                      (cx, cy + 2)], fill=(90, 90, 150))
        return np.asarray(img)

    workprint_arc = causal_arc_plan(
        "a paper crane learning to fly",
        "the crane folds its wings and lifts off the desk",
        "the crane circles the room and lands on the windowsill",
        "a folded paper crane on a sunlit desk, wings half open",
        3.0, fps=24)
    assert workprint_arc["ok"], workprint_arc["errors"]
    workprint_doubt = doubt_proof_plan(
        workprint_arc,
        "the crane wing tip crossing the fold line at lift-off",
        1.0, "wing tip stays inside the frame and the fold line "
        "is visible")
    assert workprint_doubt["ok"], workprint_doubt["errors"]
    workprint_video = render_workprint(
        workprint_arc, workprint_doubt, _crane_frame,
        os.path.join(OUT_DIR, "workprint"),
        fps=24, overwrite=True)
    workprint_delivery = verify_delivery(
        workprint_video["out_mp4"],
        {"duration_s": 3.0, "width": 270, "height": 480,
         "fps": 24, "expect_audio": False})
    assert workprint_delivery["ok"], workprint_delivery
    assert workprint_delivery["audio_heard"] is False
    workprint_video["delivery"] = workprint_delivery
    print("workprint:", workprint_video["frames"], "frames,",
          "deterministic:", workprint_video["deterministic"],
          "delivery ok:", workprint_delivery["ok"],
          "audio heard:", workprint_delivery["audio_heard"])
    print("wrote", workprint_video["out_mp4"],
          workprint_video["sha256"][:16])
    with open(os.path.join(OUT_DIR, "workprint_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(workprint_video, fh, indent=2)

    # Probe-first audio gate (ffmpeg-skill model): the same crane
    # workprint re-rendered with a measured 3.5 s tone -- the probe
    # decides from the file, not the name, and a short track would
    # be refused before encoding.
    import math
    import struct
    import wave

    tone_path = os.path.join(OUT_DIR, "workprint_audio", "tone.wav")
    os.makedirs(os.path.dirname(tone_path), exist_ok=True)
    with wave.open(tone_path, "wb") as tone_fh:
        tone_fh.setnchannels(1)
        tone_fh.setsampwidth(2)
        tone_fh.setframerate(44100)
        for i in range(int(3.5 * 44100)):
            tone_fh.writeframes(struct.pack(
                "<h", int(12000 * math.sin(
                    2.0 * math.pi * 440.0 * i / 44100))))
    tone_probe = probe_media(tone_path)
    assert tone_probe["ok"] and tone_probe["has_audio"]
    assert abs(tone_probe["duration_s"] - 3.5) < 0.02, tone_probe
    tone_match = probe_media_matches(tone_probe, {
        "duration_s": 3.5, "sample_rate_hz": 44100,
        "channels": 1, "has_audio": True})
    assert tone_match["ok"], tone_match
    workprint_audio = render_workprint(
        workprint_arc, workprint_doubt, _crane_frame,
        os.path.join(OUT_DIR, "workprint_audio"),
        fps=24, audio_path=tone_path, overwrite=True)
    assert workprint_audio["audio_probe"]["fingerprint"] \
        == tone_probe["fingerprint"]
    workprint_audio_delivery = verify_delivery(
        workprint_audio["out_mp4"],
        {"duration_s": 3.0, "width": 270, "height": 480,
         "fps": 24, "expect_audio": True})
    assert workprint_audio_delivery["ok"], workprint_audio_delivery
    assert workprint_audio_delivery["audio_heard"] is True
    workprint_audio["delivery"] = workprint_audio_delivery
    print("workprint+audio:", workprint_audio["frames"], "frames,",
          "probe duration:", tone_probe["duration_s"], "s,",
          "delivery ok:", workprint_audio_delivery["ok"],
          "audio heard:", workprint_audio_delivery["audio_heard"])
    print("wrote", workprint_audio["out_mp4"],
          workprint_audio["sha256"][:16])
    with open(os.path.join(OUT_DIR, "workprint_audio_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(workprint_audio, fh, indent=2)

    # UI continuity compare (continuity-craft model, wired in):
    # one card FLIPs from its grid cell to the hero card; the
    # top half teleports it (Default AI snap), the bottom half
    # runs the FLIP with the anti-ghosting windows.
    flip_plan = flip_transition_plan(
        (142, 60, 120, 90), (40, 270, 460, 140), "Card title",
        device="mobile", duration=0.6, width=540, height=480,
        fps=24)
    assert flip_plan["ok"], flip_plan["errors"]
    flip_compare = continuity_compare_plan(flip_plan, duration=4.0,
                                          fps=24)
    assert flip_compare["ok"], flip_compare["errors"]
    flip_video = render_flip_reel(
        flip_compare, os.path.join(OUT_DIR, "flip_compare"),
        fps=24, overwrite=True)
    flip_delivery = verify_delivery(
        flip_video["out_mp4"],
        {"duration_s": 4.0, "width": 540, "height": 960,
         "fps": 24, "expect_audio": False})
    assert flip_delivery["ok"], flip_delivery
    flip_video["delivery"] = flip_delivery
    # Frame hashes at the window edges prove the same drawFrame
    # feeds preview and export.
    import hashlib

    flip_hashes = {
        "hash_t0.4": hashlib.sha256(
            draw_flip_frame(flip_compare, 0.4).tobytes()
            ).hexdigest(),
        "hash_t2.0": hashlib.sha256(
            draw_flip_frame(flip_compare, 2.0).tobytes()
            ).hexdigest(),
        "hash_t3.8": hashlib.sha256(
            draw_flip_frame(flip_compare, 3.8).tobytes()
            ).hexdigest(),
    }
    flip_video["frame_hashes"] = flip_hashes
    print("flip_compare:", flip_video["frames"], "frames,",
          "deterministic:", flip_video["deterministic"],
          "delivery ok:", flip_delivery["ok"])
    print("wrote", flip_video["out_mp4"],
          flip_video["sha256"][:16])
    with open(os.path.join(OUT_DIR, "flip_compare_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(flip_video, fh, indent=2)

    # Scene graph (motionkit2d model, wired in): a rig dummy
    # walks a world with a flag on its hand anchor and a
    # lantern on its head anchor while the camera follows it;
    # the HUD chips and progress bar stay pinned to the frame.
    scene_graph = scene_graph_plan(
        actor={"name": "Rig Dummy", "start_x": 60,
               "speed_px_s": 90, "steps_per_second": 2.0,
               "scale": 1.0, "wave": True},
        props=[{"name": "flag", "anchor": "hand",
                "offset": (6, -30), "size": 36, "shape": "flag",
                "color": (220, 60, 40)},
               {"name": "lamp", "anchor": "head",
                "offset": (0, -28), "size": 30,
                "shape": "lantern", "color": (250, 200, 60)}],
        world={"length_px": 1200, "ground_y": 700,
               "landmarks": [{"x": 200, "kind": "tree"},
                             {"x": 550, "kind": "sign",
                              "label": "WALK"},
                             {"x": 900, "kind": "house"}]},
        camera={"follow": "actor", "zoom": 1.0, "lead_px": 0},
        hud=[{"text": "rig dummy", "corner": "tl", "size": 16},
             {"text": "SCENE GRAPH", "corner": "tr", "size": 18}],
        duration=4.0, fps=24)
    assert scene_graph["ok"], scene_graph["errors"]
    scene_graph_video = render_scene_graph(
        scene_graph, os.path.join(OUT_DIR, "scene_graph"),
        fps=24, overwrite=True)
    scene_graph_delivery = verify_delivery(
        scene_graph_video["out_mp4"],
        {"duration_s": 4.0, "width": 540, "height": 960,
         "fps": 24, "expect_audio": False})
    assert scene_graph_delivery["ok"], scene_graph_delivery
    scene_graph_video["delivery"] = scene_graph_delivery
    scene_graph_video["frame_hashes"] = {
        "hash_t0.4": hashlib.sha256(
            draw_scene_graph_frame(scene_graph, 0.4).tobytes()
            ).hexdigest(),
        "hash_t2.0": hashlib.sha256(
            draw_scene_graph_frame(scene_graph, 2.0).tobytes()
            ).hexdigest(),
        "hash_t3.8": hashlib.sha256(
            draw_scene_graph_frame(scene_graph, 3.8).tobytes()
            ).hexdigest(),
    }
    print("scene_graph:", scene_graph_video["frames"], "frames,",
          "deterministic:", scene_graph_video["deterministic"],
          "delivery ok:", scene_graph_delivery["ok"])
    print("wrote", scene_graph_video["out_mp4"],
          scene_graph_video["sha256"][:16])
    with open(os.path.join(OUT_DIR, "scene_graph_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(scene_graph_video, fh, indent=2)

    # Lower third (pymotion model, wired in): a broadcast
    # name/title bar that slides in from the left, holds with
    # a gold progress line along its bottom edge, then slides
    # down and fades out -- the overlay the owner's reels use
    # to name a speaker or a channel.
    lower_third = lower_third_plan(
        name="@elkosif", title="Living Pen · made in code",
        duration=4.0, fps=24)
    assert lower_third["ok"], lower_third["errors"]
    lower_third_video = render_lower_third(
        lower_third, os.path.join(OUT_DIR, "lower_third"),
        fps=24, overwrite=True, prove=True)
    lower_third_delivery = verify_delivery(
        lower_third_video["out_mp4"],
        {"duration_s": 4.0, "width": 540, "height": 960,
         "fps": 24, "expect_audio": False})
    assert lower_third_delivery["ok"], lower_third_delivery
    lower_third_video["delivery"] = lower_third_delivery
    lower_third_video["frame_hashes"] = {
        "hash_t0.2": hashlib.sha256(
            draw_lower_third_frame(lower_third, 0.2).tobytes()
            ).hexdigest(),
        "hash_t2.0": hashlib.sha256(
            draw_lower_third_frame(lower_third, 2.0).tobytes()
            ).hexdigest(),
        "hash_t3.8": hashlib.sha256(
            draw_lower_third_frame(lower_third, 3.8).tobytes()
            ).hexdigest(),
    }
    print("lower_third:", lower_third_video["frames"], "frames,",
          "deterministic:", lower_third_video["deterministic"],
          "delivery ok:", lower_third_delivery["ok"])
    print("wrote", lower_third_video["out_mp4"],
          lower_third_video["sha256"][:16])
    with open(os.path.join(OUT_DIR, "lower_third_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(lower_third_video, fh, indent=2)

    # Render budget (keep-warm model, wired in): the film must
    # fit a wall-clock budget -- the Pen measures ~1.6 s/frame
    # at 1080p on this VM, no GPU -- so the heaviest shots step
    # down a quality until the plan fits. One real shot (the
    # "glow" shot, a 3 s lower third) is then rendered and
    # timed, and the measured seconds go into the report; the
    # other five shots stay pending at their estimates.
    budget_plan = render_budget_plan(
        [{"name": "alone", "duration_s": 3.0},
         {"name": "found", "duration_s": 3.0},
         {"name": "lost", "duration_s": 4.0},
         {"name": "keep-warm", "duration_s": 5.0},
         {"name": "glow", "duration_s": 3.0},
         {"name": "together", "duration_s": 3.0}],
        500.0, 1.6, fps=24,
        quality_steps=[{"quality": "full",
                        "seconds_per_frame": 1.6},
                       {"quality": "draft",
                        "seconds_per_frame": 0.8},
                       {"quality": "sketch",
                        "seconds_per_frame": 0.4}])
    assert budget_plan["ok"], budget_plan["errors"]
    glow_plan = lower_third_plan(
        name="@elkosif", title="Living Pen · made in code",
        duration=3.0, fps=24)
    assert glow_plan["ok"], glow_plan["errors"]
    glow_timed = render_with_budget(
        budget_plan, "glow", render_lower_third, glow_plan,
        os.path.join(OUT_DIR, "render_budget", "glow"),
        fps=24, overwrite=True)
    budget_report = render_budget_report(
        budget_plan, {"glow": glow_timed["actual_seconds"]})
    render_budget = {"plan": budget_plan,
                     "glow_timed": glow_timed,
                     "report": budget_report}
    print("render_budget: estimated",
          budget_plan["total_estimated_seconds"], "s, budget",
          budget_plan["budget_seconds"], "s, glow measured",
          glow_timed["actual_seconds"], "s, projected",
          budget_report["projected_total_seconds"], "s, status",
          budget_report["status"])
    print("wrote", glow_timed["result"]["out_mp4"],
          glow_timed["result"]["sha256"][:16])
    with open(os.path.join(OUT_DIR, "render_budget_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(render_budget, fh, indent=2)

    # Delivery presets (pymotion model, wired in): the same
    # lower-third content rendered once against the
    # instagram_reel preset -- 1080x1920, 30 fps, 8 Mbps --
    # then verified on the finished file, so the Pen hands
    # over a platform-ready MP4 instead of a generic export.
    # The lower third sits inside the preset's safe zones
    # (top 270 px / bottom 340 px stay clear of Reels UI).
    # Delivery approval (owner repo ``new`` model, wired in):
    # no delivery leaves without its human approvals -- the
    # three stops (beat table, look, draft) are approved by
    # the owner against this exact preset fingerprint, with
    # provenance on the first stage; a pending approval is
    # shown refusing the render before the approved one
    # lets it through.
    delivery_preset = delivery_preset_plan("instagram_reel", 2.0)
    assert delivery_preset["ok"], delivery_preset["errors"]
    delivery_stages = [
        {"name": "beat_table", "decision": "approved",
         "approver": "owner",
         "approved_hash": delivery_preset["fingerprint"],
         "provenance": {"actor": "owner", "at": "2026-12-07",
                        "correlation_id": "demo-delivery-001",
                        "source_refs": ["rhythm_sheet"]}},
        {"name": "look", "decision": "approved",
         "approver": "owner",
         "approved_hash": delivery_preset["fingerprint"]},
        {"name": "draft", "decision": "approved",
         "approver": "owner",
         "approved_hash": delivery_preset["fingerprint"]}]
    delivery_approval = delivery_approval_plan(
        "instagram_reel", 2.0, delivery_preset["fingerprint"],
        delivery_stages, correlation_id="demo-delivery-001")
    assert delivery_approval["ok"], delivery_approval
    assert delivery_approval["verdict"] == "deliver"
    pending_approval = delivery_approval_plan(
        "instagram_reel", 2.0, delivery_preset["fingerprint"],
        [dict(stage, decision="pending")
         if stage["name"] == "draft" else stage
         for stage in delivery_stages])
    assert pending_approval["verdict"] == "wait"
    delivery_lt = lower_third_plan(
        name="@elkosif", title="Living Pen · made in code",
        duration=2.0, fps=30, width=1080, height=1920)
    assert delivery_lt["ok"], delivery_lt["errors"]
    try:
        render_delivery(
            delivery_preset,
            lambda t: draw_lower_third_frame(delivery_lt, t),
            os.path.join(OUT_DIR, "delivery"),
            filename="refused.mp4", approval=pending_approval)
        raise AssertionError("pending approval rendered")
    except ValueError:
        pass
    delivery_video = render_delivery(
        delivery_preset,
        lambda t: draw_lower_third_frame(delivery_lt, t),
        os.path.join(OUT_DIR, "delivery"),
        filename="instagram_reel.mp4", overwrite=True,
        approval=delivery_approval)
    delivery_video["approval"] = delivery_approval
    delivery_check = verify_delivery(
        delivery_video["out_mp4"],
        {"duration_s": 2.0, "width": 1080, "height": 1920,
         "fps": 30, "expect_audio": False})
    assert delivery_check["ok"], delivery_check
    delivery_video["delivery"] = delivery_check
    print("delivery:", delivery_video["preset"],
          delivery_video["frames"], "frames,",
          delivery_video["width"], "x", delivery_video["height"],
          "approval:", delivery_video["approval_verdict"],
          "delivery ok:", delivery_check["ok"])
    print("wrote", delivery_video["out_mp4"],
          delivery_video["sha256"][:16])
    with open(os.path.join(OUT_DIR, "delivery_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(delivery_video, fh, indent=2)

    # Post-encode loudness (reel-studio / motion-pack model, MIT --
    # studied 2026-12-07): the delivered master is certified at
    # -14 LUFS with its true peak measured AFTER the AAC encode,
    # not on the pre-encode mix. A tone mastered to -14 LUFS is
    # muxed into the delivery MP4, then verify_delivery measures
    # the encoded file itself.
    import hashlib
    import subprocess

    loudness_dir = os.path.join(OUT_DIR, "loudness")
    os.makedirs(loudness_dir, exist_ok=True)
    master_wav = os.path.join(loudness_dir, "tone14.wav")
    norm = subprocess.run(
        ["ffmpeg", "-y", "-v", "error",
         "-f", "lavfi", "-i", "sine=frequency=440:duration=2",
         "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
         "-c:a", "pcm_s16le", master_wav],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert norm.returncode == 0, \
        norm.stderr.decode("utf-8", "replace")[-500:]
    loudness_mp4 = os.path.join(loudness_dir, "loudness_demo.mp4")
    mux = subprocess.run(
        ["ffmpeg", "-y", "-v", "error",
         "-i", delivery_video["out_mp4"], "-i", master_wav,
         "-map", "0:v:0", "-map", "1:a:0",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
         "-shortest", loudness_mp4],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert mux.returncode == 0, \
        mux.stderr.decode("utf-8", "replace")[-500:]
    loudness_check = verify_delivery(
        loudness_mp4,
        {"duration_s": 2.0, "width": 1080, "height": 1920,
         "fps": 30, "expect_audio": True},
        target_lufs=-14.0, lufs_tolerance_lu=1.0)
    assert loudness_check["ok"], loudness_check
    digest = hashlib.sha256()
    with open(loudness_mp4, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    loudness_report = {
        "out_mp4": loudness_mp4, "sha256": digest.hexdigest(),
        "bytes": os.path.getsize(loudness_mp4),
        "delivery": loudness_check}
    print("loudness: integrated",
          loudness_check["measurements"]["integrated_lufs"],
          "LUFS, true peak",
          loudness_check["measurements"]["true_peak_dbtp"],
          "dBTP, delivery ok:", loudness_check["ok"])
    print("wrote", loudness_mp4,
          digest.hexdigest()[:16])
    with open(os.path.join(OUT_DIR, "loudness_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(loudness_report, fh, indent=2)

    # Turntable loop (arabian-guy08/3d-model-to-animation-pipeline
    # model, MIT -- studied 2026-12-07): the Pen's synthetic rig
    # calibrated, animated (wave), certified numerically, then
    # rendered on its turntable.
    rig_plan = rig_calibration_plan(action="wave", duration=4.0)
    assert rig_plan["ok"], rig_plan["errors"]
    turntable_video = render_turntable(
        rig_plan, os.path.join(OUT_DIR, "turntable"),
        overwrite=True)
    assert turntable_video["verification"]["ok"], \
        turntable_video["verification"]
    turntable_delivery = verify_delivery(
        turntable_video["out_mp4"],
        {"duration_s": 4.0, "width": 540, "height": 960,
         "fps": 24, "expect_audio": False})
    assert turntable_delivery["ok"], turntable_delivery
    turntable_video["delivery"] = turntable_delivery
    print("turntable:", turntable_video["frames"], "frames,",
          "verification ok:",
          turntable_video["verification"]["ok"],
          "worst stretch:",
          f"{turntable_video['verification']['worst_stretch_pct']:.2e}%",
          "delivery ok:", turntable_delivery["ok"])
    print("wrote", turntable_video["out_mp4"],
          turntable_video["sha256"][:16])
    with open(os.path.join(OUT_DIR, "turntable_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(turntable_video, fh, indent=2)

    # Reading reel (mafateeh-al-tharwa2 model, no licence --
    # studied 2026-12-07): the owner's narrated-book reader
    # drives a 9:16 reel from chapter word timings -- a title
    # card, then the page with the sounding word highlighted
    # gold over a desert-night ambience, turning the page on
    # the timings. The lines are the Pen's own short sentences,
    # not the book's text; the chapter title is the reader's
    # own chapter-1 title.
    reading_lines = [["الامتنان", "يفتح", "الباب"],
                     ["والنية", "تهدي", "الخطى"],
                     ["والعمل", "يبني", "الطريق"],
                     ["يوم", "بعد", "يوم"],
                     ["خطوة", "تقربنا"]]
    reading_timings = [
        [round(2.0 + i * 0.26, 2), round(2.22 + i * 0.26, 2)]
        for i in range(14)]
    reading_plan = reading_reel_plan(
        1, "الامتنان: بداية الزيادة", reading_lines,
        reading_timings, 7.0, ambience="desert-night")
    assert reading_plan["ok"], reading_plan["errors"]
    reading_video = render_reading_reel(
        reading_plan, os.path.join(OUT_DIR, "reading_reel"),
        overwrite=True)
    reading_delivery = verify_delivery(
        reading_video["out_mp4"],
        {"duration_s": 7.0, "width": 540, "height": 960,
         "fps": 24, "expect_audio": False})
    assert reading_delivery["ok"], reading_delivery
    reading_video["delivery"] = reading_delivery
    print("reading_reel:", reading_video["frames"], "frames,",
          reading_video["word_count"], "words,",
          reading_video["pages"], "pages, delivery ok:",
          reading_delivery["ok"])
    print("wrote", reading_video["out_mp4"],
          reading_video["sha256"][:16])
    with open(os.path.join(OUT_DIR, "reading_reel_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(reading_video, fh, indent=2, ensure_ascii=False)

    # Audiobook timings (mafateeh-al-tharwa model, no licence
    # declared -- studied 2026-12-07, model only): the word
    # timings are estimated from the raw chapter text and the
    # narration duration, checked against the reader contract,
    # and the reading reel is built straight from the text --
    # no hand-written timings. The sentences are the Pen's own.
    timings_text = ("القلم الحي يرسم الفكرة حرفا بعد حرف "
                    "والكلمة تسبق الصورة والصورة تحفظ المعنى")
    timings_plan = audiobook_timings_plan(timings_text, 8.0,
                                          chapter=1)
    assert timings_plan["ok"], timings_plan["errors"]
    timings_doc = {"version": 2, "chapter": 1, "duration": 8.0,
                   "wordCount": timings_plan["wordCount"],
                   "words": timings_plan["timings"]}
    timings_check = check_audiobook_timings(timings_doc)
    assert timings_check["ok"], timings_check["errors"]
    from_text_plan = reading_reel_plan_from_text(
        1, "القلم الحي يرسم الفكرة", timings_text, 8.0,
        ambience="desert-night")
    assert from_text_plan["ok"], from_text_plan["errors"]
    assert from_text_plan["timings_fingerprint"] \
        == timings_plan["fingerprint"]
    from_text_video = render_reading_reel(
        from_text_plan, os.path.join(OUT_DIR, "audiobook_timings"),
        overwrite=True)
    from_text_delivery = verify_delivery(
        from_text_video["out_mp4"],
        {"duration_s": 8.0, "width": 540, "height": 960,
         "fps": 24, "expect_audio": False})
    assert from_text_delivery["ok"], from_text_delivery
    from_text_video["delivery"] = from_text_delivery
    from_text_video["timings_fingerprint"] = \
        timings_plan["fingerprint"]
    from_text_video["timings_check"] = timings_check
    print("audiobook_timings:", from_text_video["frames"],
          "frames,", from_text_video["word_count"], "words,",
          "timings fingerprint",
          timings_plan["fingerprint"][:16], "check ok:",
          timings_check["ok"])
    print("wrote", from_text_video["out_mp4"],
          from_text_video["sha256"][:16])
    with open(os.path.join(OUT_DIR,
                           "audiobook_timings_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(from_text_video, fh, indent=2, ensure_ascii=False)

    # Word-timeline reel (bobobo2026/explainer-video model, MIT --
    # studied 2026-12-07): the word-level timeline is the spine --
    # one record per scene drives the captions, the cue flash and
    # the word counter, and a measured alignment is scored against
    # the skill's bar (95% matched, median error 0.04 s). The
    # sentences are the Pen's own Arabic lines; the cue fires on
    # the word "يرسم".
    timeline_spine = word_timeline_spine_plan([
        {"scene": "s1", "say": "القلم الحي يرسم الفكرة",
         "start": 0, "end": 2.0, "mouth": "open",
         "words": [{"w": "القلم", "start": 0, "end": 0.5},
                   {"w": "الحي", "start": 0.5, "end": 0.9},
                   {"w": "يرسم", "start": 0.9, "end": 1.4},
                   {"w": "الفكرة", "start": 1.4, "end": 2.0}]},
        {"scene": "s2", "say": "كل إطار دالة نقية من الزمن",
         "start": 2.0, "end": 4.5, "mouth": "wide",
         "words": [{"w": "كل", "start": 2.0, "end": 2.4},
                   {"w": "إطار", "start": 2.4, "end": 2.8},
                   {"w": "دالة", "start": 2.8, "end": 3.3},
                   {"w": "نقية", "start": 3.3, "end": 3.7},
                   {"w": "من", "start": 3.7, "end": 4.0},
                   {"w": "الزمن", "start": 4.0, "end": 4.5}]}])
    timeline_plan = word_timeline_reel_plan(
        timeline_spine,
        cues=[{"scene": "s1", "word_index": 2, "label": "رسم"}])
    assert timeline_plan["ok"], timeline_plan["errors"]
    timeline_video = render_word_timeline_reel(
        timeline_plan, os.path.join(OUT_DIR, "word_timeline"),
        overwrite=True)
    timeline_delivery = verify_delivery(
        timeline_video["out_mp4"],
        {"duration_s": 4.5, "width": 540, "height": 960,
         "fps": 24, "expect_audio": False})
    assert timeline_delivery["ok"], timeline_delivery
    timeline_video["delivery"] = timeline_delivery
    # A re-take of the same narration, measured 0.02 s late on
    # every word except one 0.20 s late: the alignment score
    # must report the 0.90 match rate and the below-bar verdict.
    measured_words = [
        {"w": word["w"], "start": round(word["start"] + 0.02, 3),
         "end": round(word["end"] + 0.02, 3)}
        for word in timeline_plan["words"]]
    measured_words[-1]["start"] = round(
        timeline_plan["words"][-1]["start"] + 0.20, 3)
    timeline_video["alignment"] = check_word_alignment(
        timeline_spine, measured_words)
    assert timeline_video["alignment"]["verdict"] == "below-bar"
    assert timeline_video["alignment"]["match_rate"] == 0.9
    print("word_timeline:", timeline_video["frames"], "frames,",
          timeline_video["word_count"], "words,",
          timeline_video["scene_count"], "scenes, delivery ok:",
          timeline_delivery["ok"], ", alignment:",
          timeline_video["alignment"]["verdict"],
          timeline_video["alignment"]["match_rate"])
    print("wrote", timeline_video["out_mp4"],
          timeline_video["sha256"][:16])
    with open(os.path.join(OUT_DIR, "word_timeline_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(timeline_video, fh, indent=2, ensure_ascii=False)

    # Rhythm sheet (alchaincyf/huashu-motion model, MIT --
    # studied 2026-12-07): the sheet is written before any
    # frame is drawn -- hook on beat 2 (1.0 s, inside 3 s),
    # burst on beat 6 (3.0 s, middle third), one beat of rest
    # at 2.5 s before it, every cut on a beat. The shots
    # declare what carries across each cut (motion-video-skill
    # carry probe, MIT, studied 2026-12-07): the progress bar
    # rides every cut, so no cut is a bare jump.
    rhythm_grid = beat_grid_plan(120, 6.0, fps=24)
    assert rhythm_grid["ok"], rhythm_grid["errors"]
    rhythm_plan = rhythm_sheet_plan(
        rhythm_grid,
        shots=[{"name": "Hook", "start": 0.0, "end": 1.5,
                "carry": ["progress-bar", "gold-hud"]},
               {"name": "Body", "start": 1.5, "end": 3.0,
                "carry": ["progress-bar", "blueprint-grid"]},
               {"name": "Burst", "start": 3.0, "end": 6.0,
                "carry": ["progress-bar", "gold-hud"]}],
        hook_s=1.0, burst_s=3.0, carry_required=True)
    assert rhythm_plan["ok"], rhythm_plan["errors"]
    rhythm_video = render_rhythm_reel(
        rhythm_plan, os.path.join(OUT_DIR, "rhythm_sheet"),
        overwrite=True, probe=True, carry=True)
    assert rhythm_video["probe"]["ok"], rhythm_video["probe"]
    assert rhythm_video["probe"]["probe_count"] == 12
    assert rhythm_video["carry"]["ok"], rhythm_video["carry"]
    assert len(rhythm_video["carry"]["cuts"]) == 2
    assert rhythm_video["carry"]["cuts"][0]["shared"] \
        == ["progress-bar"]
    print("carry probe:", rhythm_video["carry"]["cuts"][0],
          rhythm_video["carry"]["cuts"][1])
    print("beat probe sheet:", rhythm_video["probe"]["out_png"],
          rhythm_video["probe"]["sha256"][:16])
    rhythm_delivery = verify_delivery(
        rhythm_video["out_mp4"],
        {"duration_s": 6.0, "width": 540, "height": 960,
         "fps": 24, "expect_audio": False})
    assert rhythm_delivery["ok"], rhythm_delivery
    rhythm_video["delivery"] = rhythm_delivery
    print("rhythm_sheet:", rhythm_video["frames"], "frames,",
          rhythm_video["beat_count"], "beats,",
          rhythm_video["shot_count"], "shots, delivery ok:",
          rhythm_delivery["ok"])
    print("wrote", rhythm_video["out_mp4"],
          rhythm_video["sha256"][:16])
    with open(os.path.join(OUT_DIR, "rhythm_sheet_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(rhythm_video, fh, indent=2, ensure_ascii=False)

    # Talking-head template pack (adunext/adu-motion-video
    # study, MIT, 2026-12-07): one pack carries the style,
    # the shot group, safe margins, the corner badge and the
    # font fallback chain, so the next episode reuses the look
    # instead of re-deciding it.
    pack_plan = template_pack_plan(
        "pen-launch-pack", "vibrant",
        [{"name": "Hook", "text": "The pen draws itself.",
          "duration": 2.0},
         {"name": "Body", "text": "Every frame is code.",
          "duration": 2.0},
         {"name": "Close", "text": "Watch it move.",
          "duration": 2.0}])
    assert pack_plan["ok"], pack_plan["errors"]
    pack_video = render_template_pack_reel(
        pack_plan, os.path.join(OUT_DIR, "template_pack"),
        overwrite=True)
    pack_delivery = verify_delivery(
        pack_video["out_mp4"],
        {"duration_s": 6.0, "width": 540, "height": 960,
         "fps": 24, "expect_audio": False})
    assert pack_delivery["ok"], pack_delivery
    pack_video["delivery"] = pack_delivery
    print("template_pack:", pack_video["frames"], "frames,",
          pack_video["style"], "style, delivery ok:",
          pack_delivery["ok"])
    print("wrote", pack_video["out_mp4"],
          pack_video["sha256"][:16])
    with open(os.path.join(OUT_DIR, "template_pack_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(pack_video, fh, indent=2, ensure_ascii=False)

    # Stage-Story vertical talking-head (zuckenbert/video-from-code
    # study, MIT, 2026-12-07): the default 9:16 format is three
    # bands -- a flat paper stage with word-anchored panels, a dark
    # caption seam, and the speaker below with a face-following
    # crop. Every panel enters 0.25 s after the spoken word that
    # names it; a silence longer than 1.2 s refuses the plan.
    story_words = []
    _story_t = 0.0
    for _w, _d in [
            ("The", 0.30), ("pen", 0.25), ("draws", 0.35),
            ("every", 0.25), ("frame", 0.35), ("in", 0.15),
            ("code.", 0.35), ("No", 0.25), ("camera,", 0.35),
            ("no", 0.15), ("studio,", 0.40), ("just", 0.25),
            ("rules", 0.35), ("and", 0.15), ("light.", 0.40),
            ("Each", 0.30), ("word", 0.30), ("lands", 0.35),
            ("on", 0.15), ("its", 0.20), ("own", 0.25),
            ("beat.", 0.35), ("Each", 0.30), ("card", 0.35),
            ("enters", 0.35), ("when", 0.20), ("the", 0.15),
            ("word", 0.35), ("says", 0.30), ("so.", 0.30)]:
        story_words.append({"w": _w, "s": round(_story_t, 3),
                            "e": round(_story_t + _d, 3)})
        _story_t += _d
    story_panels = [
        {"anchor": "draws", "title": "Code-drawn frames",
         "body": "Every frame is Pillow and math. No camera, no render farm.",
         "kind": "card"},
        {"anchor": "rules", "title": "Rules, not renders",
         "body": "The beat sheet is the script. Words drive every move.",
         "kind": "hero"},
        {"anchor": "card", "title": "Cards enter on words",
         "body": "A panel arrives 0.25 s after the word that names it.",
         "kind": "card"},
    ]
    story_plan = stage_story_plan(
        story_words, story_panels,
        speaker_name="Living Pen",
        speaker_role="Code animation engine",
        keywords=["pen", "code", "rules"])
    assert story_plan["ok"], story_plan["errors"]
    story_video = render_stage_story_reel(
        story_plan, os.path.join(OUT_DIR, "stage_story"),
        overwrite=True)
    story_delivery = verify_delivery(
        story_video["out_mp4"],
        {"duration_s": 8.5, "width": 540, "height": 960,
         "fps": 24, "expect_audio": False})
    assert story_delivery["ok"], story_delivery
    story_video["delivery"] = story_delivery
    print("stage_story:", story_video["frames"], "frames,",
          story_video["panel_count"], "panels,",
          story_video["cue_count"], "cues, delivery ok:",
          story_delivery["ok"])
    print("wrote", story_video["out_mp4"],
          story_video["sha256"][:16])
    with open(os.path.join(OUT_DIR, "stage_story_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(story_video, fh, indent=2, ensure_ascii=False)

    # Split-animated talking-head: the open-edits flagship --
    # live band below, animated slot above, captions on the line.
    split_words = []
    _split_t = 0.0
    for _w, _d in [("The", 0.25), ("pen", 0.25), ("draws", 0.35),
                   ("each", 0.25), ("frame", 0.35), ("on", 0.20),
                   ("its", 0.20), ("own", 0.25), ("beat.", 0.35),
                   ("Watch", 0.30), ("the", 0.20), ("count", 0.35),
                   ("climb", 0.35), ("while", 0.25), ("the", 0.20),
                   ("card", 0.30), ("springs", 0.35), ("in", 0.20),
                   ("when", 0.25), ("the", 0.20), ("word", 0.30),
                   ("says", 0.30), ("so.", 0.35)]:
        split_words.append({"w": _w, "s": round(_split_t, 3),
                            "e": round(_split_t + _d, 3)})
        _split_t += _d
    split_sections = [
        {"name": "Code-drawn frames", "anchor": "draws",
         "text": "Every frame is Pillow and math.",
         "graphic": {"kind": "card", "band": "slot"}},
        {"name": "Count the beats", "anchor": "count",
         "text": "The counter climbs on the word.",
         "graphic": {"kind": "counter", "band": "slot"},
         "punch_in": True},
        {"name": "Spring entrance", "anchor": "springs",
         "text": "The card rises when the word says so.",
         "graphic": {"kind": "spring", "band": "slot"}},
    ]
    split_plan = split_talking_head_plan(
        split_words, split_sections, speaker_name="Living Pen")
    assert split_plan["ok"], split_plan["errors"]
    split_video = render_split_talking_head_reel(
        split_plan, os.path.join(OUT_DIR, "split_talking_head"),
        overwrite=True)
    split_delivery = verify_delivery(
        split_video["out_mp4"],
        {"duration_s": 6.35, "width": 540, "height": 960,
         "fps": 24, "expect_audio": False})
    assert split_delivery["ok"], split_delivery
    split_video["delivery"] = split_delivery
    print("split_talking_head:", split_video["frames"], "frames,",
          split_video["section_count"], "sections,",
          split_video["cue_count"], "cues, delivery ok:",
          split_delivery["ok"])
    print("wrote", split_video["out_mp4"],
          split_video["sha256"][:16])
    with open(os.path.join(OUT_DIR, "split_talking_head_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(split_video, fh, indent=2, ensure_ascii=False)

    # Animated story short: the claude-animated-shorts beat
    # formula over a 60 s narration about the Pen drawing a
    # bridge -- flat cartoon card over a painted town, gliding
    # camera, kick on the snap. Only the 0-6 s hook window is
    # rendered here (the full 60 s plan is validated, the
    # window keeps the demo fast).
    _short_texts = [
        ("hook",
         "A pen drew a bridge that nobody could cross, not "
         "because it was broken, but because it was far too "
         "proud to let anyone walk on it.", "proud", 2),
        ("setting",
         "In a small painted town beside a slow grey river, "
         "the bridge stood between the bakery and the market, "
         "empty from morning until night.", "bakery", 0),
        ("action",
         "Every morning the pen came back with fresh ink and "
         "added one more plank, one more rope, one more little "
         "lamp that glowed amber at dusk.", "lamp", 1),
        ("action",
         "Birds landed on the rails in neat rows and sang to "
         "the river below, while the townsfolk watched from "
         "their windows and clapped.", "clapped", 0),
        ("action",
         "Then a little wind came over the hill and tickled "
         "the ropes, and the bridge began to hum a low and "
         "happy tune.", "tickled", 2),
        ("snap",
         "The hum grew louder and the planks began to dance, "
         "the ropes sang tight, and with one great sigh the "
         "whole bridge went down.", "sigh", 3),
        ("deadpan",
         "Luckily the river caught every single plank.\n"
         "Unluckily the fish now charge a toll of one crumb "
         "per crossing.", "toll", 1),
        ("explanation",
         "A bridge falls when every step lands on the same "
         "beat, again and again, like a child pumping a swing "
         "a little higher with every push until the swing "
         "flies too far.", "higher", 0),
        ("consequence",
         "So marching soldiers break step on bridges now, and "
         "the pen learned to draw each footstep on its own "
         "beat.", "footstep", 2),
        ("callback",
         "And the fish still collect their toll, one crumb at "
         "a time, while the pen draws a brand new bridge "
         "beside the old one.", "crumb", 1),
    ]
    _short_words = []
    for _kind, _text, _anchor, _before in _short_texts:
        _short_words.extend(_text.split())
    _short_n = len(_short_words)
    _short_step = 60.0 / _short_n
    _short_timed = []
    for _i, _w in enumerate(_short_words):
        _short_timed.append(
            {"w": _w, "s": round(_i * _short_step, 3),
             "e": round((_i + 1) * _short_step, 3)})
    _short_timed[-1]["e"] = 60.0
    # Beat boundaries follow each beat text's own word count,
    # so every anchor word sits inside its own beat.
    _short_bounds = [0]
    for _kind, _text, _anchor, _before in _short_texts:
        _short_bounds.append(
            _short_bounds[-1] + len(_text.split()))
    _short_beats = []
    for _i, (_kind, _text, _anchor, _before) in enumerate(
            _short_texts):
        _after = None
        if _anchor == "crumb":
            _after = "collect"
        elif _anchor == "toll":
            _after = "charge"
        _short_beats.append({
            "kind": _kind, "text": _text,
            "start": _short_timed[_short_bounds[_i]]["s"],
            "end": _short_timed[_short_bounds[_i + 1] - 1]["e"],
            "anchor": _anchor, "after": _after,
            "reaction_frames_before": _before})
    _short_shots = [
        {"name": "Establish", "start": 0.0, "end": 15.0,
         "kind": "glide", "glide_frames": 24,
         "creep_pct_per_frame": 0.25, "roll_deg": 0,
         "kick": False, "dof": 0, "foreground": True,
         "character_x": 0.5},
        {"name": "Hook hold", "start": 15.0, "end": 30.0,
         "kind": "hold", "creep_pct_per_frame": 0.35,
         "roll_deg": 4.0, "kick": False, "dof": 12,
         "foreground": False, "character_x": 0.4},
        {"name": "Snap", "start": 30.0, "end": 45.0,
         "kind": "glide", "glide_frames": 30,
         "creep_pct_per_frame": 0.2, "roll_deg": -5.0,
         "kick": True, "dof": 0, "foreground": True,
         "character_x": 0.6},
        {"name": "Callback", "start": 45.0, "end": 60.0,
         "kind": "hold", "creep_pct_per_frame": 0.6,
         "punch": True, "roll_deg": 0, "kick": False,
         "dof": 0, "foreground": False, "character_x": 0.5},
    ]
    short_plan = story_short_plan(
        "The Pen Draws a Bridge", _short_beats, _short_timed,
        _short_shots)
    assert short_plan["ok"], short_plan["errors"]
    short_video = render_story_short_reel(
        short_plan, os.path.join(OUT_DIR, "story_short"),
        t0=0.0, t1=6.0, overwrite=True)
    short_delivery = verify_delivery(
        short_video["out_mp4"],
        {"duration_s": 6.0, "width": 540, "height": 960,
         "fps": 24, "expect_audio": False})
    assert short_delivery["ok"], short_delivery
    short_video["delivery"] = short_delivery
    print("story_short:", short_video["frames"], "frames,",
          short_video["beat_count"], "beats,",
          short_video["shot_count"], "shots, delivery ok:",
          short_delivery["ok"])
    print("wrote", short_video["out_mp4"],
          short_video["sha256"][:16])
    with open(os.path.join(OUT_DIR, "story_short_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(short_video, fh, indent=2, ensure_ascii=False)

    # Green-screen captions: the same narration as a separate
    # clip for keying -- white uppercase on pure green, the key
    # word in yellow, Shorts-safe, with a captions.json.
    _cap_rows = [
        ("The", 0.0, 0.3), ("pen", 0.35, 0.6), ("drew", 0.65, 0.95),
        ("a", 1.0, 1.15), ("bridge.", 1.2, 1.6),
        ("Birds", 2.0, 2.3), ("sang", 2.35, 2.6), ("on", 2.65, 2.8),
        ("the", 2.85, 3.0), ("rails,", 3.05, 3.4),
        ("and", 3.45, 3.6), ("the", 3.65, 3.8), ("river", 3.85, 4.1),
        ("laughed.", 4.15, 4.5)]
    _cap_words = [{"w": w, "s": s, "e": e}
                  for w, s, e in _cap_rows]
    _cap_plan = green_screen_captions_plan(
        _cap_words, key_words=["bridge", "river"])
    assert _cap_plan["ok"], _cap_plan["errors"]
    _cap_video = render_green_screen_captions_reel(
        _cap_plan, os.path.join(OUT_DIR, "green_screen_captions"),
        t0=0.0, t1=4.75, overwrite=True)
    _cap_delivery = verify_delivery(
        _cap_video["out_mp4"],
        {"duration_s": 4.75, "width": 540, "height": 960,
         "fps": 24, "expect_audio": False})
    assert _cap_delivery["ok"], _cap_delivery
    _cap_video["delivery"] = _cap_delivery
    print("green_screen_captions:", _cap_video["frames"],
          "frames,", _cap_video["caption_count"],
          "captions, delivery ok:", _cap_delivery["ok"])
    print("wrote", _cap_video["out_mp4"],
          _cap_video["sha256"][:16])
    with open(os.path.join(
            OUT_DIR, "green_screen_captions_report.json"),
            "w", encoding="utf-8") as fh:
        json.dump(_cap_video, fh, indent=2, ensure_ascii=False)

    # Reads sheet: the same pen story as a per-shot timing
    # sheet -- one thing per read, each with frames to land,
    # no important reads overlapping, no dead stretches.
    _reads_shots = [
        {"shot_id": "hook", "duration": 2.0,
         "reads": [{"label": "the pen", "t0": 0.1, "t1": 0.95},
                   {"label": "draws a bridge", "t0": 1.05,
                    "t1": 1.95}]},
        {"shot_id": "body", "duration": 3.0,
         "reads": [{"label": "birds sing", "t0": 0.1, "t1": 0.95},
                   {"label": "river laughs", "t0": 1.05,
                    "t1": 1.95},
                   {"label": "bridge holds", "t0": 2.05,
                    "t1": 2.95}]},
        {"shot_id": "close", "duration": 2.0,
         "reads": [{"label": "the pen rests", "t0": 0.1,
                    "t1": 1.9}]},
    ]
    _reads_plan = reads_sheet_plan(_reads_shots)
    assert _reads_plan["ok"], _reads_plan["errors"]
    _reads_video = render_reads_sheet_reel(
        _reads_plan, os.path.join(OUT_DIR, "reads_sheet"),
        t0=0.0, t1=7.0, overwrite=True)
    _reads_delivery = verify_delivery(
        _reads_video["out_mp4"],
        {"duration_s": 7.0, "width": 540, "height": 960,
         "fps": 24, "expect_audio": False})
    assert _reads_delivery["ok"], _reads_delivery
    _reads_video["delivery"] = _reads_delivery
    print("reads_sheet:", _reads_video["frames"],
          "frames,", _reads_video["read_count"],
          "reads, delivery ok:", _reads_delivery["ok"])
    print("wrote", _reads_video["out_mp4"],
          _reads_video["sha256"][:16])
    with open(os.path.join(
            OUT_DIR, "reads_sheet_report.json"),
            "w", encoding="utf-8") as fh:
        json.dump(_reads_video, fh, indent=2, ensure_ascii=False)

    # Review sheet: the animating-with-code review loop -- look
    # at the rendered reel at fixed steps before exporting it.
    # The sheet (grid) + the strip (one row) come from the
    # reads-sheet MP4 above, 0.5 s steps, so the reviewer sees
    # every half second of the reel including its last frame.
    _review_plan = review_sheet_plan(
        _reads_video["out_mp4"], step_s=0.5, columns=3)
    assert _review_plan["ok"], _review_plan["errors"]
    _review_report = render_review_sheet(
        _review_plan, os.path.join(OUT_DIR, "review_sheet"),
        overwrite=True)
    assert _review_report["ok"]
    assert _review_report["deterministic"] is True
    print("review_sheet:", _review_report["sample_count"],
          "samples,", _review_report["sheet_w"], "x",
          _review_report["sheet_h"], "sheet,",
          _review_report["strip_w"], "x",
          _review_report["strip_h"], "strip")
    print("wrote", _review_report["out_sheet"],
          _review_report["sheet_sha256"][:16])
    with open(os.path.join(
            OUT_DIR, "review_sheet_report.json"),
            "w", encoding="utf-8") as fh:
        json.dump(_review_report, fh, indent=2, ensure_ascii=False)

    # Watch sheet: the claude-video-vision model -- ask the reel
    # a question and the watch plan picks the window, the step
    # and the resolution, then the ordinary review sheet renders
    # it. Three questions over the same reads-sheet MP4: a
    # moment ("at 0:03"), an opening ("first second") and a
    # summary of the whole reel.
    _watch_questions = [
        ("moment", "what is on screen at 0:03?"),
        ("opening", "what happens in the first second?"),
        ("summary", "summarize this video"),
    ]
    _watch_report = {"ok": True, "questions": {}}
    for _intent, _question in _watch_questions:
        _watch = watch_plan(_reads_video["out_mp4"], _question)
        assert _watch["ok"], _watch["errors"]
        assert _watch["intent"] == _intent
        _watch_dir = os.path.join(OUT_DIR, "watch", _intent)
        _watch_render = render_review_sheet(
            _watch["review_plan"], _watch_dir, overwrite=True)
        assert _watch_render["ok"]
        assert _watch_render["deterministic"] is True
        _watch_report["questions"][_intent] = {
            "question": _question,
            "t0_s": _watch["t0_s"], "t1_s": _watch["t1_s"],
            "step_s": _watch["step_s"],
            "sample_count": _watch["sample_count"],
            "thumb_width": _watch["thumb_width"],
            "sheet": _watch_render["out_sheet"],
            "sheet_sha256": _watch_render["sheet_sha256"],
            "strip": _watch_render["out_strip"],
            "strip_sha256": _watch_render["strip_sha256"]}
        print("watch_sheet", _intent + ":", _watch["sample_count"],
              "samples,", _watch_render["sheet_w"], "x",
              _watch_render["sheet_h"], "sheet")
        print("wrote", _watch_render["out_sheet"],
              _watch_render["sheet_sha256"][:16])
    with open(os.path.join(
            OUT_DIR, "watch_sheet_report.json"),
            "w", encoding="utf-8") as fh:
        json.dump(_watch_report, fh, indent=2, ensure_ascii=False)

    # Read timing: the ClaudeAnimationBase rule-4 model -- one
    # shot's viewer reads, each with time to be found,
    # understood and registered. The small bird is a hard read,
    # so the look leads the eye to it first; the smile is a
    # reaction that starts only after its cause (the bird
    # landing) is seen; the bird is tight against its
    # comfortable budget, so the plan flags it.
    _timing_reads = [
        {"label": "the pen wakes", "t0": 0.1, "t1": 1.1,
         "importance": "important"},
        {"label": "a look toward the river", "t0": 1.2,
         "t1": 1.6, "importance": "minor", "kind": "lead"},
        {"label": "a small bird lands", "t0": 1.7, "t1": 2.7,
         "importance": "important", "findability": "small"},
        {"label": "the pen smiles", "t0": 2.8, "t1": 3.6,
         "importance": "important",
         "after": "a small bird lands"},
        {"label": "the bridge holds", "t0": 3.7, "t1": 4.9,
         "importance": "important"},
        {"label": "the pen rests", "t0": 5.0, "t1": 6.9,
         "importance": "minor"},
    ]
    _timing_plan = read_timing_plan(_timing_reads, 7.0)
    assert _timing_plan["ok"], _timing_plan["errors"]
    assert _timing_plan["tight_reads"] == [
        {"label": "a small bird lands", "frames": 24,
         "comfortable_frames": 27}]
    _timing_video = render_read_timing_reel(
        _timing_plan, os.path.join(OUT_DIR, "read_timing"),
        t0=0.0, t1=7.0, overwrite=True)
    _timing_delivery = verify_delivery(
        _timing_video["out_mp4"],
        {"duration_s": 7.0, "width": 540, "height": 960,
         "fps": 24, "expect_audio": False})
    assert _timing_delivery["ok"], _timing_delivery
    _timing_video["delivery"] = _timing_delivery
    print("read_timing:", _timing_video["frames"],
          "frames,", _timing_video["read_count"],
          "reads,", len(_timing_video["tight_reads"]),
          "tight, delivery ok:", _timing_delivery["ok"])
    print("wrote", _timing_video["out_mp4"],
          _timing_video["sha256"][:16])
    from PIL import Image as _TimingImage

    _timing_still = draw_read_timing_frame(_timing_plan, 2.0)
    _TimingImage.fromarray(_timing_still).save(os.path.join(
        OUT_DIR, "read_timing", "read_timing_t20.png"))
    with open(os.path.join(
            OUT_DIR, "read_timing_report.json"),
            "w", encoding="utf-8") as fh:
        json.dump(_timing_video, fh, indent=2, ensure_ascii=False)

    # POV cartoon shots: the camera is the character -- the
    # facing face reacts on the spoken word, the viewer's own
    # hands hold a prop, captions appear word by word.
    _pov_lines = [
        {"id": "gold-at-last", "text": "We struck gold at last",
         "t0": 0.0, "t1": 2.5, "look": "golden",
         "face": {"expression": "neutral", "x": 0.5, "y": 0.30,
                  "r": 0.15},
         "hands": [{"x": 0.30, "y": 0.88}, {"x": 0.70, "y": 0.88}],
         "prop": {"name": "pan", "x": 0.5, "y": 0.84, "grip": "both",
                  "grip_points": [[0.38, 0.86], [0.62, 0.86]]},
         "caption": {"x": 0.5, "y": 0.72},
         "reactions": [{"word": "gold", "at": 0.92,
                        "expression": "shock"}]},
        {"id": "river-secret",
         "text": "The river keeps its secret still",
         "t0": 2.5, "t1": 6.0, "look": "dusk",
         "face": {"expression": "tired", "x": 0.5, "y": 0.30,
                  "r": 0.15},
         "hands": [{"x": 0.30, "y": 0.88}, {"x": 0.56, "y": 0.88}],
         "prop": {"name": "letter", "x": 0.5, "y": 0.86,
                  "grip": "right"},
         "caption": {"x": 0.5, "y": 0.70},
         "reactions": [{"word": "secret", "at": 4.78,
                        "expression": "smile"}]},
    ]
    _pov_plan = pov_shot_plan(_pov_lines, 6.0)
    assert _pov_plan["ok"], _pov_plan["errors"]
    _pov_video = render_pov_shot_reel(
        _pov_plan, os.path.join(OUT_DIR, "pov_shot"),
        t0=0.0, t1=6.0, overwrite=True)
    _pov_delivery = verify_delivery(
        _pov_video["out_mp4"],
        {"duration_s": 6.0, "width": 540, "height": 960,
         "fps": 24, "expect_audio": False})
    assert _pov_delivery["ok"], _pov_delivery
    _pov_video["delivery"] = _pov_delivery
    print("pov_shot:", _pov_video["frames"],
          "frames,", _pov_video["line_count"],
          "lines,", _pov_video["reaction_count"],
          "reactions, delivery ok:", _pov_delivery["ok"])
    print("wrote", _pov_video["out_mp4"],
          _pov_video["sha256"][:16])
    from PIL import Image as _PovImage

    _pov_still = draw_pov_shot_frame(_pov_plan, 1.5)
    _PovImage.fromarray(_pov_still).save(os.path.join(
        OUT_DIR, "pov_shot", "pov_shot_t15.png"))
    with open(os.path.join(
            OUT_DIR, "pov_shot_report.json"),
            "w", encoding="utf-8") as fh:
        json.dump(_pov_video, fh, indent=2, ensure_ascii=False)


    # Cel-story: a 3D-cartoon-look story in code -- three tone
    # bands with an ink outline, a jointed dog team and musher,
    # seeded snow that follows the camera, a callout popping
    # on the spoken number, and a map that draws its own route.
    _cel_lines = [
        {"id": "mail-run",
         "text": "Mara mushed her team through the storm",
         "t0": 0.0, "t1": 3.5, "look": "storm", "set": "alaska",
         "ground": "snow",
         "cast": {"kind": "dog_team", "action": "pull",
                  "x": 0.5, "y": 0.82, "s": 0.20},
         "camera": {"move": "track",
                    "from": [0.42, 0.50, 1.0],
                    "to": [0.58, 0.50, 1.15]},
         "caption": {"x": 0.5, "y": 0.64}, "snow": 400},
        {"id": "nine-villages",
         "text": "9 villages waited for the mail",
         "t0": 3.5, "t1": 7.0, "look": "night", "set": "map",
         "ground": "snow",
         "cast": {"kind": "person", "action": "idle",
                  "x": 0.5, "y": 0.86, "s": 0.14},
         "camera": {"move": "pan",
                    "from": [0.44, 0.50, 1.0],
                    "to": [0.56, 0.50, 1.0]},
         "caption": {"x": 0.5, "y": 0.06},
         "callout": {"text": "9", "at_word": "9",
                     "x": 0.5, "y": 0.30},
         "map": {"route": [[0.2, 0.3], [0.4, 0.55],
                           [0.6, 0.4], [0.8, 0.6]]}},
    ]
    _cel_splits = [{"line_id": "mail-run", "word": "team",
                    "occurrence": 1, "new_id": "storm-close",
                    "look": "storm", "set": "alaska",
                    "ground": "snow",
                    "cast": {"kind": "person", "action": "mush",
                             "x": 0.5, "y": 0.80, "s": 0.18},
                    "camera": {"move": "dolly",
                               "from": [0.5, 0.5, 1.0],
                               "to": [0.5, 0.45, 1.5]},
                    "caption": {"x": 0.5, "y": 0.64},
                    "snow": 400}]
    _cel_plan = cel_story_plan(_cel_lines, _cel_splits, 7.0)
    assert _cel_plan["ok"], _cel_plan["errors"]
    _cel_video = render_cel_story_reel(
        _cel_plan, os.path.join(OUT_DIR, "cel_story"),
        t0=0.0, t1=7.0, overwrite=True)
    _cel_delivery = verify_delivery(
        _cel_video["out_mp4"],
        {"duration_s": 7.0, "width": 540, "height": 960,
         "fps": 24, "expect_audio": False})
    assert _cel_delivery["ok"], _cel_delivery
    _cel_video["delivery"] = _cel_delivery
    print("cel_story:", _cel_video["frames"],
          "frames,", _cel_video["shot_count"],
          "shots,", _cel_video["split_count"],
          "split,", _cel_video["callout_count"],
          "callout,", _cel_video["map_count"],
          "map, delivery ok:", _cel_delivery["ok"])
    print("wrote", _cel_video["out_mp4"],
          _cel_video["sha256"][:16])
    from PIL import Image as _CelImage

    _cel_still = draw_cel_story_frame(_cel_plan, 1.0)
    _CelImage.fromarray(_cel_still).save(os.path.join(
        OUT_DIR, "cel_story", "cel_story_t10.png"))
    _cel_still = draw_cel_story_frame(_cel_plan, 5.0)
    _CelImage.fromarray(_cel_still).save(os.path.join(
        OUT_DIR, "cel_story", "cel_story_t50.png"))
    with open(os.path.join(
            OUT_DIR, "cel_story_report.json"),
            "w", encoding="utf-8") as fh:
        json.dump(_cel_video, fh, indent=2, ensure_ascii=False)


    # Papercraft pop-up scenes: cardstock pieces fold up on
    # hinges from a printed ground, soft world-tinted shadows,
    # a tilt-shift macro lens on the hero, captions on the top
    # paper margin.
    _paper_lines = [
        {"id": "forest-page",
         "text": "Paper trees fold up from the page",
         "t0": 0.0, "t1": 3.5, "world": "forest",
         "pieces": [
             {"kind": "flat", "x": 0.12, "y": 0.55, "w": 0.16,
              "h": 0.22, "colour": (52, 96, 62),
              "accent": (214, 130, 62), "rise": 0.5},
             {"kind": "cross", "x": 0.32, "y": 0.50, "w": 0.18,
              "h": 0.30, "colour": (40, 80, 52),
              "accent": (240, 220, 180), "rise": 0.7},
             {"kind": "box", "x": 0.58, "y": 0.48, "w": 0.24,
              "h": 0.32, "colour": (168, 120, 86),
              "accent": (255, 214, 120), "rise": 0.9,
              "hero": True}],
         "caption": {"x": 0.5, "y": 0.10}},
        {"id": "snow-town",
         "text": "Snow falls on the paper town",
         "t0": 3.5, "t1": 7.0, "world": "snow",
         "pieces": [
             {"kind": "dome", "x": 0.15, "y": 0.58, "w": 0.20,
              "h": 0.22, "colour": (200, 216, 232),
              "accent": (190, 60, 60), "rise": 0.6},
             {"kind": "bridge", "x": 0.40, "y": 0.55, "w": 0.26,
              "h": 0.18, "colour": (150, 120, 90),
              "accent": (58, 92, 140), "rise": 0.8},
             {"kind": "flat", "x": 0.72, "y": 0.50, "w": 0.12,
              "h": 0.30, "colour": (240, 200, 90),
              "accent": (255, 240, 200), "rise": 0.5,
              "hero": True}],
         "caption": {"x": 0.5, "y": 0.10}},
    ]
    _paper_plan = papercraft_scene_plan(_paper_lines, 7.0)
    assert _paper_plan["ok"], _paper_plan["errors"]
    _paper_video = render_papercraft_reel(
        _paper_plan, os.path.join(OUT_DIR, "papercraft"),
        t0=0.0, t1=7.0, overwrite=True)
    _paper_delivery = verify_delivery(
        _paper_video["out_mp4"],
        {"duration_s": 7.0, "width": 540, "height": 960,
         "fps": 24, "expect_audio": False})
    assert _paper_delivery["ok"], _paper_delivery
    _paper_video["delivery"] = _paper_delivery
    print("papercraft:", _paper_video["frames"],
          "frames,", _paper_video["shot_count"],
          "spreads,", _paper_video["piece_count"],
          "pieces,", _paper_video["hero_count"],
          "heroes, delivery ok:", _paper_delivery["ok"])
    print("wrote", _paper_video["out_mp4"],
          _paper_video["sha256"][:16])
    from PIL import Image as _PaperImage

    _paper_still = draw_papercraft_frame(_paper_plan, 1.0)
    _PaperImage.fromarray(_paper_still).save(os.path.join(
        OUT_DIR, "papercraft", "papercraft_t10.png"))
    _paper_still = draw_papercraft_frame(_paper_plan, 5.0)
    _PaperImage.fromarray(_paper_still).save(os.path.join(
        OUT_DIR, "papercraft", "papercraft_t50.png"))
    with open(os.path.join(
            OUT_DIR, "papercraft_report.json"),
            "w", encoding="utf-8") as fh:
        json.dump(_paper_video, fh, indent=2, ensure_ascii=False)
    # Draws-itself timelapse: one owl, drawn mark by mark in
    # pencil and watercolour -- two circles, pencil outline,
    # light wash, dark wash -- and the last frame is the
    # finished picture.
    _doodle_lines = [
        {"id": "circles",
         "text": "Two circles, the body and the head",
         "t0": 0.0, "t1": 1.75,
         "caption": {"x": 0.5, "y": 0.10}},
        {"id": "pencil",
         "text": "Pencil finds the wings, the beak, the feet",
         "t0": 1.75, "t1": 3.5,
         "caption": {"x": 0.5, "y": 0.10}},
        {"id": "wash",
         "text": "A light wash warms the belly",
         "t0": 3.5, "t1": 5.25,
         "caption": {"x": 0.5, "y": 0.10}},
        {"id": "dark",
         "text": "Dark wash, and the owl wakes up",
         "t0": 5.25, "t1": 7.0,
         "caption": {"x": 0.5, "y": 0.10}},
    ]
    _doodle_plan = doodle_draw_plan(_doodle_lines,
                                    duration_s=7.0)
    assert _doodle_plan["ok"], _doodle_plan["errors"]
    _doodle_video = render_doodle_reel(
        _doodle_plan, os.path.join(OUT_DIR, "doodle"),
        t0=0.0, t1=7.0, overwrite=True)
    _doodle_delivery = verify_delivery(
        _doodle_video["out_mp4"],
        {"duration_s": 7.0, "width": 540, "height": 960,
         "fps": 24, "expect_audio": False})
    assert _doodle_delivery["ok"], _doodle_delivery
    _doodle_video["delivery"] = _doodle_delivery
    print("doodle:", _doodle_video["frames"],
          "frames,", _doodle_video["step_count"],
          "steps,", _doodle_video["stroke_count"],
          "strokes, delivery ok:", _doodle_delivery["ok"])
    print("wrote", _doodle_video["out_mp4"],
          _doodle_video["sha256"][:16])
    from PIL import Image as _DoodleImage

    _doodle_still = draw_doodle_frame(_doodle_plan, 1.0)
    _DoodleImage.fromarray(_doodle_still).save(os.path.join(
        OUT_DIR, "doodle", "doodle_t10.png"))
    _doodle_still = draw_doodle_frame(_doodle_plan, 5.5)
    _DoodleImage.fromarray(_doodle_still).save(os.path.join(
        OUT_DIR, "doodle", "doodle_t55.png"))
    with open(os.path.join(
            OUT_DIR, "doodle_report.json"),
            "w", encoding="utf-8") as fh:
        json.dump(_doodle_video, fh, indent=2, ensure_ascii=False)
    # Hand-drawn narration explainer: the snake meets the saw,
    # drawn stroke by stroke on a stroke budget, the hand and
    # pen following the tip, the key phrase written out by the
    # pen -- then the saw, and anger doubling the hurt.
    _handdraw_lines = [
        {"id": "snake",
         "text": "The snake met the saw today",
         "t0": 1.0, "t1": 4.0,
         "caption": {"x": 0.5, "y": 0.10},
         "subject": "snake", "key_phrase": "the snake"},
        {"id": "saw",
         "text": "Anger only doubles the hurt",
         "t0": 4.0, "t1": 7.0,
         "caption": {"x": 0.5, "y": 0.10},
         "subject": "saw", "key_phrase": "the saw"},
    ]
    _handdraw_plan = handdraw_narration_plan(
        _handdraw_lines, duration_s=7.45)
    assert _handdraw_plan["ok"], _handdraw_plan["errors"]
    _handdraw_video = render_handdraw_reel(
        _handdraw_plan, os.path.join(OUT_DIR, "handdraw"),
        t0=0.0, t1=7.45, overwrite=True)
    _handdraw_delivery = verify_delivery(
        _handdraw_video["out_mp4"],
        {"duration_s": 7.45, "width": 540, "height": 960,
         "fps": 24, "expect_audio": False})
    assert _handdraw_delivery["ok"], _handdraw_delivery
    _handdraw_video["delivery"] = _handdraw_delivery
    print("handdraw:", _handdraw_video["frames"],
          "frames,", _handdraw_video["stroke_count"],
          "strokes, delivery ok:", _handdraw_delivery["ok"])
    print("wrote", _handdraw_video["out_mp4"],
          _handdraw_video["sha256"][:16])
    from PIL import Image as _HanddrawImage

    _handdraw_still = draw_handdraw_frame(_handdraw_plan, 1.5)
    _HanddrawImage.fromarray(_handdraw_still).save(os.path.join(
        OUT_DIR, "handdraw", "handdraw_t15.png"))
    _handdraw_still = draw_handdraw_frame(_handdraw_plan, 6.5)
    _HanddrawImage.fromarray(_handdraw_still).save(os.path.join(
        OUT_DIR, "handdraw", "handdraw_t65.png"))
    with open(os.path.join(
            OUT_DIR, "handdraw_report.json"),
            "w", encoding="utf-8") as fh:
        json.dump(_handdraw_video, fh, indent=2, ensure_ascii=False)
    # Anatomy isometric machine figure: a dial-indicator rig
    # reads three gauge blocks -- the carriage slides, the
    # needle swings, the readout follows, all from one model
    # value per line; 43 parts, four-tone shading, painter's
    # order, geometry audit passed.
    _anatomy_lines = [
        {"id": "block-a",
         "text": "The block stands twenty five millimetres tall",
         "t0": 1.0, "t1": 3.0,
         "caption": {"x": 0.5, "y": 0.10},
         "block": 0, "value_mm": 25.00},
        {"id": "block-b",
         "text": "The needle swings to the mark",
         "t0": 3.0, "t1": 5.0,
         "caption": {"x": 0.5, "y": 0.10},
         "block": 1, "value_mm": 25.02},
        {"id": "block-c",
         "text": "Every reading comes from one model",
         "t0": 5.0, "t1": 7.0,
         "caption": {"x": 0.5, "y": 0.10},
         "block": 2, "value_mm": 24.98},
    ]
    _anatomy_plan = anatomy_figure_plan(
        _anatomy_lines, duration_s=7.45)
    assert _anatomy_plan["ok"], _anatomy_plan["errors"]
    _anatomy_video = render_anatomy_reel(
        _anatomy_plan, os.path.join(OUT_DIR, "anatomy"),
        t0=0.0, t1=7.45, overwrite=True)
    _anatomy_delivery = verify_delivery(
        _anatomy_video["out_mp4"],
        {"duration_s": 7.45, "width": 540, "height": 960,
         "fps": 24, "expect_audio": False})
    assert _anatomy_delivery["ok"], _anatomy_delivery
    _anatomy_video["delivery"] = _anatomy_delivery
    print("anatomy:", _anatomy_video["frames"],
          "frames,", _anatomy_video["part_count"],
          "parts, delivery ok:", _anatomy_delivery["ok"])
    print("wrote", _anatomy_video["out_mp4"],
          _anatomy_video["sha256"][:16])
    from PIL import Image as _AnatomyImage

    _anatomy_still = draw_anatomy_frame(_anatomy_plan, 1.5)
    _AnatomyImage.fromarray(_anatomy_still).save(os.path.join(
        OUT_DIR, "anatomy", "anatomy_t15.png"))
    _anatomy_still = draw_anatomy_frame(_anatomy_plan, 6.5)
    _AnatomyImage.fromarray(_anatomy_still).save(os.path.join(
        OUT_DIR, "anatomy", "anatomy_t65.png"))
    with open(os.path.join(
            OUT_DIR, "anatomy_report.json"),
            "w", encoding="utf-8") as fh:
        json.dump(_anatomy_video, fh, indent=2, ensure_ascii=False)
    # Evidence-wall documentary: one continuous camera move
    # over a cork wall -- the Wright brothers' twelve
    # seconds. The counter rolls to 12 landing on "twelve",
    # the stamp pops on "never", red string links the prints,
    # and a spotlight follows the camera with one hero per
    # line; the beat table is chronology-linted.
    _evidence_lines = [
        {"id": "brothers",
         "text": "Two brothers built a flying machine",
         "t0": 1.0, "t1": 3.0,
         "caption": {"x": 0.5, "y": 0.10},
         "hero": "flyer",
         "marks": [{"word": "brothers", "kind": "circle",
                    "item": "flyer"}]},
        {"id": "twelve",
         "text": "It stayed up twelve seconds in the air",
         "t0": 3.0, "t1": 5.0,
         "caption": {"x": 0.5, "y": 0.10},
         "hero": "seconds",
         "marks": [{"word": "twelve", "kind": "counter",
                    "item": "seconds", "value": 12}]},
        {"id": "never",
         "text": "The world never looked back",
         "t0": 5.0, "t1": 7.0,
         "caption": {"x": 0.5, "y": 0.10},
         "hero": "kitty",
         "marks": [{"word": "never", "kind": "stamp",
                    "item": "verified"}]},
    ]
    _evidence_items = [
        {"id": "flyer", "kind": "photo",
         "x": 0.06, "y": 0.16, "w": 0.40, "h": 0.20,
         "label": "The Flyer, 1903", "year": 1903, "rot": -2},
        {"id": "headline", "kind": "clipping",
         "x": 0.54, "y": 0.16, "w": 0.40, "h": 0.20,
         "headline": "MEN FLY", "body": 3, "year": 1903,
         "rot": 2},
        {"id": "title", "kind": "title",
         "x": 0.06, "y": 0.365, "w": 0.44, "h": 0.05,
         "text": "TWELVE SECONDS", "year": 1903},
        {"id": "letter", "kind": "document",
         "x": 0.06, "y": 0.42, "w": 0.40, "h": 0.22,
         "quote": "We have done it. The machine flew twelve "
                  "seconds, and the world will never be the same.",
         "source": "Telegram, Dec 17 1903", "year": 1903,
         "rot": -1},
        {"id": "seconds", "kind": "counter",
         "x": 0.54, "y": 0.42, "w": 0.40, "h": 0.18,
         "label": "SECONDS IN THE AIR", "year": 1903},
        {"id": "kitty", "kind": "map",
         "x": 0.06, "y": 0.66, "w": 0.40, "h": 0.18,
         "region": "Kitty Hawk", "year": 1903,
         "markers": [{"label": "Kill Devil Hill",
                      "fx": 0.3, "fy": 0.7}]},
        {"id": "verified", "kind": "stamp",
         "x": 0.06, "y": 0.86, "w": 0.40, "h": 0.12,
         "text": "VERIFIED", "year": 1903, "rot": 3},
    ]
    _evidence_strings = [
        {"a": "flyer", "b": "headline"},
        {"a": "letter", "b": "seconds"},
        {"a": "kitty", "b": "verified"},
    ]
    _evidence_plan = evidence_wall_plan(
        _evidence_lines, _evidence_items, _evidence_strings,
        duration_s=7.45)
    assert _evidence_plan["ok"], _evidence_plan["errors"]
    _evidence_video = render_evidence_wall_reel(
        _evidence_plan, os.path.join(OUT_DIR, "evidence_wall"),
        t0=0.0, t1=7.45, overwrite=True)
    _evidence_delivery = verify_delivery(
        _evidence_video["out_mp4"],
        {"duration_s": 7.45, "width": 540, "height": 960,
         "fps": 24, "expect_audio": False})
    assert _evidence_delivery["ok"], _evidence_delivery
    _evidence_video["delivery"] = _evidence_delivery
    print("evidence_wall:", _evidence_video["frames"],
          "frames,", _evidence_video["item_count"],
          "items, delivery ok:", _evidence_delivery["ok"])
    print("wrote", _evidence_video["out_mp4"],
          _evidence_video["sha256"][:16])
    from PIL import Image as _EvidenceImage

    _evidence_still = draw_evidence_wall_frame(_evidence_plan,
                                               1.5)
    _EvidenceImage.fromarray(_evidence_still).save(os.path.join(
        OUT_DIR, "evidence_wall", "evidence_wall_t15.png"))
    _evidence_still = draw_evidence_wall_frame(_evidence_plan,
                                               4.0)
    _EvidenceImage.fromarray(_evidence_still).save(os.path.join(
        OUT_DIR, "evidence_wall", "evidence_wall_t40.png"))
    with open(os.path.join(
            OUT_DIR, "evidence_wall_report.json"),
            "w", encoding="utf-8") as fh:
        json.dump(_evidence_video, fh, indent=2,
                  ensure_ascii=False)
    # Painting reveal: a pencil morning landscape -- the
    # sun, hill, tree and bird draw themselves top-first,
    # oil colour rises from the valley floor, the pencil
    # dissolves, and the painting wakes and breathes while
    # the camera pushes in.
    _painting_sun = [(150, 150), (138, 178), (110, 190),
                     (82, 178), (70, 150), (82, 122),
                     (110, 110), (138, 122)]
    _painting = {
        "lines": [
            {"text": "A pencil draws the morning hills"},
            {"text": "Colour rises from the valley floor"},
            {"text": "The painting wakes and breathes"}],
        "strokes": [
            {"points": [[40, 700], [180, 600], [320, 680],
                        [500, 600]], "width": 3},
            {"points": [[x, y] for x, y in _painting_sun],
             "width": 3},
            {"points": [[400, 650], [400, 520]], "width": 4},
            {"points": [[300, 250], [320, 270], [340, 250]],
             "width": 3}],
        "washes": [
            {"kind": "ellipse", "rect": [350, 430, 470, 540],
             "fill": (70, 140, 80), "order": 3},
            {"kind": "rect", "rect": [0, 0, 540, 500],
             "fill": (173, 216, 230), "order": 0},
            {"kind": "ellipse", "rect": [70, 110, 150, 190],
             "fill": (250, 210, 90), "order": 2},
            {"kind": "polygon",
             "points": [[0, 700], [180, 600], [360, 680],
                        [540, 600], [540, 960], [0, 960]],
             "fill": (120, 180, 110), "order": 1}],
        "living": [
            {"kind": "sway",
             "shape": {"kind": "ellipse",
                       "rect": [350, 430, 470, 540],
                       "fill": (70, 140, 80)},
             "amplitude": 6.0, "period_s": 2.0},
            {"kind": "shimmer",
             "shape": {"kind": "ellipse",
                       "rect": [70, 110, 150, 190],
                       "fill": (250, 210, 90)},
             "amplitude": 0.0, "period_s": 1.5}],
    }
    _painting_plan = painting_reveal_plan(
        _painting, duration_s=7.45)
    assert _painting_plan["ok"], _painting_plan["errors"]
    _painting_video = render_painting_reveal_reel(
        _painting_plan, os.path.join(OUT_DIR, "painting_reveal"),
        t0=0.0, t1=7.45, overwrite=True)
    _painting_delivery = verify_delivery(
        _painting_video["out_mp4"],
        {"duration_s": 7.45, "width": 540, "height": 960,
         "fps": 24, "expect_audio": False})
    assert _painting_delivery["ok"], _painting_delivery
    _painting_video["delivery"] = _painting_delivery
    print("painting_reveal:", _painting_video["frames"],
          "frames,", _painting_video["stroke_count"],
          "strokes,", _painting_video["wash_count"],
          "washes, delivery ok:", _painting_delivery["ok"])
    print("wrote", _painting_video["out_mp4"],
          _painting_video["sha256"][:16])
    from PIL import Image as _PaintingImage

    _painting_still = draw_painting_reveal_frame(
        _painting_plan, 1.5)
    _PaintingImage.fromarray(_painting_still).save(os.path.join(
        OUT_DIR, "painting_reveal",
        "painting_reveal_t15.png"))
    _painting_still = draw_painting_reveal_frame(
        _painting_plan, 4.0)
    _PaintingImage.fromarray(_painting_still).save(os.path.join(
        OUT_DIR, "painting_reveal",
        "painting_reveal_t40.png"))
    _painting_still = draw_painting_reveal_frame(
        _painting_plan, 6.5)
    _PaintingImage.fromarray(_painting_still).save(os.path.join(
        OUT_DIR, "painting_reveal",
        "painting_reveal_t65.png"))
    with open(os.path.join(
            OUT_DIR, "painting_reveal_report.json"),
            "w", encoding="utf-8") as fh:
        json.dump(_painting_video, fh, indent=2,
                  ensure_ascii=False)
    # Wireframe reveal: a chat panel draws itself, its glass
    # pieces land, and the finished UI holds alive.
    wire_elements = [
        {"id": "header", "x": 40, "y": 60, "w": 460, "h": 90,
         "label": "Chat", "fill": [232, 236, 244]},
        {"id": "bubble", "x": 40, "y": 170, "w": 360, "h": 150,
         "label": "Hello", "fill": [255, 176, 92]},
        {"id": "input", "x": 40, "y": 700, "w": 340, "h": 80,
         "label": "Type", "fill": [232, 236, 244]},
        {"id": "send", "x": 400, "y": 700, "w": 100, "h": 80,
         "label": "Send", "kind": "button", "fill": [120, 180, 220]},
        {"id": "progress", "x": 40, "y": 820, "w": 460, "h": 30,
         "kind": "progress", "fill": [150, 220, 170]},
    ]
    wire_plan = wireframe_reveal_plan(
        wire_elements, fps=24, width=540, height=960,
        draw_seconds=1.5, land_seconds=1.0, hold_seconds=1.5)
    assert wire_plan["ok"], wire_plan
    wire_video = render_wireframe_reveal(
        wire_plan, os.path.join(OUT_DIR, "wireframe_reveal"),
        overwrite=True)
    wire_delivery = verify_delivery(
        wire_video["out_mp4"],
        {"duration_s": 4.0, "width": 540, "height": 960,
         "fps": 24, "expect_audio": False})
    assert wire_delivery["ok"], wire_delivery
    wire_video["delivery"] = wire_delivery
    print("wireframe_reveal:", wire_video["frames"], "frames,",
          wire_video["element_count"], "elements, delivery ok:",
          wire_delivery["ok"])
    print("wrote", wire_video["out_mp4"],
          wire_video["sha256"][:16])
    for stamp, name in ((0.5, "wire_t05.png"), (2.0, "wire_t20.png"),
                        (3.5, "wire_t35.png")):
        still = draw_wireframe_reveal_frame(wire_plan, stamp)
        still.save(os.path.join(OUT_DIR, "wireframe_reveal", name))
    with open(os.path.join(OUT_DIR, "wireframe_reveal_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(wire_video, fh, indent=2, ensure_ascii=False)

    # Reel manifest (mahmadmanzoor/reel-studio model, MIT --
    # studied 2026-12-07; stage order from the
    # projectalphatech/alpha-video-skill model, MIT): one JSON
    # file tracks the whole reel -- cut, captions, scenes,
    # render, verify -- so a stopped run resumes at the first
    # pending stage instead of redoing finished work. This
    # demo reel is silent, so it has no music stage. The cut
    # stage is the beat grid, the captions stage is the
    # lower-third plan, the scenes stage is the animatic plan
    # above; each stage is marked done with the hash of the
    # artifact it actually produced. The delivery render
    # refuses a manifest whose earlier stages are pending,
    # then marks render done with the MP4 hash; the verify
    # step marks verify done with the check hash.
    manifest_grid = beat_grid_plan(120, 2.0, fps=30)
    assert manifest_grid["ok"], manifest_grid["errors"]
    manifest_scenes_hash = hashlib.sha256(json.dumps(
        plan, sort_keys=True, default=str).encode(
            "utf-8")).hexdigest()
    reel_manifest = reel_manifest_plan(
        "Sunrise walk -- reel manifest", "instagram_reel", 2.0,
        stages=["cut", "captions", "scenes", "render",
                "verify"])
    assert reel_manifest["ok"], reel_manifest["errors"]
    assert reel_manifest_resume(reel_manifest) == "cut"
    reel_manifest = reel_manifest_mark_stage(
        reel_manifest, "cut", manifest_grid["fingerprint"],
        note="beat grid 120 bpm")
    reel_manifest = reel_manifest_mark_stage(
        reel_manifest, "captions",
        delivery_lt["fingerprint"], note="lower third @elkosif")
    reel_manifest = reel_manifest_mark_stage(
        reel_manifest, "scenes", manifest_scenes_hash,
        note="animatic plan")
    assert reel_manifest_resume(reel_manifest) == "render"
    manifest_path = os.path.join(
        OUT_DIR, "reel_manifest", "reel_manifest.json")
    manifest_video = render_delivery(
        delivery_preset,
        lambda t: draw_lower_third_frame(delivery_lt, t),
        os.path.join(OUT_DIR, "reel_manifest"),
        filename="reel_manifest.mp4", overwrite=True,
        approval=delivery_approval, manifest=reel_manifest,
        manifest_path=manifest_path)
    assert manifest_video["manifest"]["stages"][3]["status"] \
        == "done"
    assert manifest_video["manifest"]["stages"][3][
        "artifact_hash"] == manifest_video["sha256"]
    # The same draw at the same preset encodes byte-identical
    # to the delivery demo above: the manifest changes the
    # bookkeeping, not the picture.
    assert manifest_video["sha256"] == delivery_video["sha256"]
    manifest_check = verify_delivery(
        manifest_video["out_mp4"],
        {"duration_s": 2.0, "width": 1080, "height": 1920,
         "fps": 30, "expect_audio": False})
    assert manifest_check["ok"], manifest_check
    manifest_video["delivery"] = manifest_check
    manifest_verify_hash = hashlib.sha256(json.dumps(
        manifest_check, sort_keys=True, default=str).encode(
            "utf-8")).hexdigest()
    final_manifest = reel_manifest_mark_stage(
        manifest_video["manifest"], "verify",
        manifest_verify_hash, note="verify_delivery ok")
    assert reel_manifest_resume(final_manifest) is None
    save_reel_manifest(final_manifest, manifest_path)
    assert load_reel_manifest(manifest_path)["fingerprint"] \
        == final_manifest["fingerprint"]
    manifest_video["manifest"] = final_manifest
    print("reel_manifest:", manifest_video["frames"], "frames,",
          "stages done:",
          sum(1 for s in final_manifest["stages"]
              if s["status"] == "done"), "of",
          len(final_manifest["stages"]),
          "resume:", reel_manifest_resume(final_manifest),
          "delivery ok:", manifest_check["ok"])
    print("wrote", manifest_video["out_mp4"],
          manifest_video["sha256"][:16])
    print("wrote", manifest_path,
          final_manifest["fingerprint"][:16])
    with open(os.path.join(OUT_DIR, "reel_manifest_report.json"),
              "w", encoding="utf-8") as fh:
        json.dump(manifest_video, fh, indent=2, ensure_ascii=False)

    # Brief manifest: a brief.yaml-style brief becomes a direction.json
    # plus a staged plan with one inspectable artifact per stage
    # (skill-video-studio model). The Acme walkthrough is the study's
    # worked example: 24 s narrated-devrel, 4 beats, 3 approved claims.
    acme_brief = {
        "id": "acme-walkthrough", "mode": "narrated-devrel",
        "audience": "developers",
        "message": "Acme syncs your work in one click, even offline.",
        "cta": {"title": "Try Acme free",
                "url": "https://example.invalid/acme"},
        "duration_target_seconds": 24,
        "brand": {"name": "Acme",
                  "tokens": {"primary": "#0f172a", "accent": "#14b8a6",
                             "paper": "#f8fafc"}},
        "capture": {"url": "https://example.invalid/acme",
                    "viewport": "1280x720"},
        "beats": [{"label": "Acme dashboard opens", "at_seconds": 0.0,
                   "kind": "visual"},
                  {"label": "Sync in one click", "at_seconds": 3.0},
                  {"label": "Works offline", "at_seconds": 9.0},
                  {"label": "Try Acme free", "at_seconds": 18.0}],
        "approved_claims": ["Acme syncs in one click",
                            "Acme works offline", "Try Acme free"],
        "outputs": [{"name": "master", "width": 1080, "height": 1920,
                     "fps": 30}],
        "audio": {"music": "corporate", "narration": "leah",
                  "subtitles": ["en", "es"]}}
    brief_plan = brief_manifest_plan(acme_brief)
    assert brief_plan["ok"], brief_plan["errors"]
    assert len(brief_plan["direction"]["shots"]) == 4
    assert len(brief_plan["stages"]) == 9
    brief_direction_path = os.path.join(OUT_DIR, "brief_direction.json")
    with open(brief_direction_path, "w", encoding="utf-8") as fh:
        json.dump(brief_plan["direction"], fh, indent=2,
                  ensure_ascii=False)
    brief_report_path = os.path.join(OUT_DIR, "brief_report.json")
    with open(brief_report_path, "w", encoding="utf-8") as fh:
        json.dump({"id": brief_plan["direction"]["id"],
                   "ok": brief_plan["ok"],
                   "stages": brief_plan["stages"],
                   "claims": brief_plan["claims"]}, fh, indent=2,
                  ensure_ascii=False)
    print("brief_manifest:", brief_plan["direction"]["id"],
          len(brief_plan["direction"]["shots"]), "shots,",
          len(brief_plan["stages"]), "stages,",
          "claims covered:",
          len(brief_plan["claims"]["covered_claims"]), "of",
          len(acme_brief["approved_claims"]))
    print("wrote", brief_direction_path)
    print("wrote", brief_report_path)

    out = os.path.join(OUT_DIR, "pipeline_plan.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump({"board": {"title": board.title, "fps": board.fps,
                             "width": board.width, "height": board.height},
                   "plan": plan, "report": report,
                   "whiteboard_drawon": drawon,
                   "scene_json": scene_json,
                   "paper_collage": paper_collage,
                   "diary_reveal": diary_reveal,
                   "thread_video": thread_video,
                   "motion_ir": motion_ir_video,
                   "walkthrough": walkthrough_video,
                   "launch_film": launch_film_video,
                   "animatic": animatic_video,
                   "style_piece": style_video,
                   "scrub_piece": scrub_video,
                   "graph_countup": graph_video,
                   "math_explainer": math_video,
                   "taste_reel": taste_video,
                   "taste_qc": taste_qc,
                   "launch_pack": launch_pack_video,
                   "style_batch": style_batch_video,
                   "workprint": workprint_video,
                   "flip_compare": flip_video,
                   "scene_graph": scene_graph_video,
                   "lower_third": lower_third_video,
                   "render_budget": render_budget,
                   "turntable": turntable_video,
                   "reading_reel": reading_video,
                   "word_timeline": timeline_video,
                   "rhythm_sheet": rhythm_video,
                   "template_pack": pack_video,
                   "stage_story": story_video,
                   "split_talking_head": split_video,
                   "story_short": short_video,
                   "green_screen_captions": _cap_video,
                   "reads_sheet": _reads_video,
                   "review_sheet": _review_report,
                   "watch_sheet": _watch_report,
                   "read_timing": _timing_video,
                   "wireframe_reveal": wire_video,
                   "reel_manifest": manifest_video,
                   "brief_manifest": brief_plan,
                   "delivery": delivery_video}, fh, indent=2)
    print("wrote", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
