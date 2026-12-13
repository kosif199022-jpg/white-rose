"""Owner pack 2026-12-13: executable gates distilled from the owner's
uploaded files (font lesson, dua workflow, dxhmen OFL font pack,
StarParcel V6 / Stormbound QA, external-skill list) plus a toolchain
doctor that adjudicates real probe observations. Original code; no
third-party text, fonts, or code embedded. Fonts stay in the owner's
pack (OFL licences travel with them); this module registers roles and
validates manifests only.
"""
import hashlib
import json

DXHMEN_FONTS = (
    ("day_title", "DxhmenThuluth-Bold.ttf", "Aref Ruqaa Bold", "OFL-1.1"),
    ("month_title", "DxhmenThuluth-Bold.ttf", "Aref Ruqaa Bold", "OFL-1.1"),
    ("greeting", "DxhmenThuluthAlt-Regular.ttf", "Rakkas", "OFL-1.1"),
    ("dua_vocalised", "DxhmenDua-Bold.ttf", "Scheherazade New Bold", "OFL-1.1"),
    ("dua_clean", "DxhmenDuaClean-Bold.ttf", "Noto Naskh Arabic 700", "OFL-1.1"),
    ("dua_classic", "DxhmenDuaClassic-Bold.ttf", "Amiri", "OFL-1.1"),
    ("sans_title", "DxhmenSans-Bold.ttf", "Cairo 700", "OFL-1.1"),
    ("latin_month", "DxhmenLatin-Bold.ttf", "Playfair Display 700", "OFL-1.1"),
    ("latin_date", "DxhmenLatin-BoldItalic.ttf", "Playfair Display Italic 700", "OFL-1.1"),
)

TOOLCHAIN = {
    "ffmpeg": {"kind": "program", "role": "encode/mux/QA", "probe": "ffmpeg -version"},
    "ffprobe": {"kind": "program", "role": "media inspection", "probe": "ffprobe -version"},
    "python": {"kind": "runtime", "role": "core", "probe": "python --version"},
    "node": {"kind": "runtime", "role": "JS workers", "probe": "node --version"},
    "ruby": {"kind": "runtime", "role": "timing/curves (owner laptop)", "probe": "ruby --version"},
    "blender": {"kind": "program", "role": "3D/Cycles (owner laptop)", "probe": "blender --version"},
    "opentoonz": {"kind": "program", "role": "2D anime (owner laptop)", "probe": "tcomposer -help"},
    "krita": {"kind": "program", "role": "paint/layers (owner laptop)", "probe": "krita --version"},
    "inkscape": {"kind": "program", "role": "SVG (owner laptop)", "probe": "inkscape --version"},
    "obs": {"kind": "program", "role": "capture (owner laptop)", "probe": "obs --version"},
    "github": {"kind": "connector", "role": "repos (read via connector; writes via web UI only)", "probe": "connector list_commits"},
    "google_drive": {"kind": "connector", "role": "owner files/books", "probe": "connector search"},
    "maharat_al_dua": {"kind": "skill", "role": "dua reels V23", "probe": "skill folder + delivery gate"},
    "el_ragel_wel_sit": {"kind": "skill", "role": "couple song films", "probe": "skill folder"},
    "motion_graphic": {"kind": "skill", "role": "motion graphic by name only", "probe": "skill folder"},
    "living_pen": {"kind": "skill", "role": "pen engine/lessons", "probe": "skill folder"},
    "red_rose": {"kind": "skill", "role": "red rose engine", "probe": "skill folder"},
    "whiteboard": {"kind": "skill", "role": "whiteboard prompts", "probe": "skill folder"},
    "motion_mesh_director": {"kind": "skill", "role": "2.5D mesh film", "probe": "white-rose/skills/motion-mesh-director"},
    "laptop_ssh": {"kind": "host", "role": "owner Windows laptop via Tailscale SSH (files/commands only)", "probe": "ssh whoami/hostname"},
}


def _payload(p):
    if not isinstance(p, dict):
        raise ValueError("payload must be an object")
    return p


def _report(checks, warnings=()):
    failed = [c["id"] for c in checks if not c["ok"]]
    return {"ok": not failed, "failed": failed, "checks": checks,
            "warnings": list(warnings)}


def _check(cid, ok, detail):
    return {"id": cid, "ok": bool(ok), "detail": detail}


def font_rewrite_gate(p):
    """Arabic text is rewritten from a real font, never cropped/traced."""
    p = _payload(p)
    iou = p.get("iou")
    checks = [
        _check("rewrite_not_crop", p.get("method") == "rewrite",
               "method must be rewrite (no crop/trace of source pixels)"),
        _check("real_font_file", str(p.get("font_file", "")).lower().endswith((".ttf", ".otf")),
               "a real .ttf/.otf font file is required"),
        _check("ink_height_measured", isinstance(p.get("ink_height_px"), (int, float))
               and p["ink_height_px"] > 0,
               "match ink height in px, not nominal pt size"),
        _check("coverage_complete", p.get("missing_glyphs") == 0,
               "every glyph present, no tofu"),
        _check("diacritics_clean", p.get("diacritic_collisions") == 0,
               "vocalisation marks must not collide"),
        _check("supersample", int(p.get("supersample", 1)) >= 2,
               "render supersampled then downscale"),
    ]
    warnings = []
    if isinstance(iou, (int, float)):
        if iou >= 0.90:
            checks.append(_check("iou_strong", True, "IoU %.3f >= 0.90" % iou))
        elif p.get("weak_match_disclosed"):
            warnings.append("weak font match disclosed: IoU %.3f < 0.90" % iou)
            checks.append(_check("iou_strong", True, "weak match disclosed"))
        else:
            checks.append(_check("iou_strong", False,
                                 "IoU %.3f < 0.90 and not disclosed" % iou))
    else:
        checks.append(_check("iou_strong", False, "IoU measurement required"))
    if p.get("is_quran"):
        checks.append(_check("quran_official_source",
                             p.get("quran_source") in ("quran-simple", "quran-uthmani"),
                             "Quran text from official source, letter-exact"))
    return _report(checks, warnings)


def dua_intake_gate(p):
    """Classify a dua-reel request and enforce delivery invariants."""
    p = _payload(p)
    has_dua, has_scene = bool(p.get("dua_source")), bool(p.get("scene_source"))
    if has_dua and has_scene:
        route, ask = "dua_text_audio_plus_scene_picture", []
    elif has_dua and p.get("use_dua_library"):
        route, ask = "dua_plus_library_clips", []
    elif has_dua:
        route, ask = "ask_scene_source", ["scene_source"]
    elif has_scene:
        route, ask = "ask_writing", ["writing"]
    else:
        route, ask = "ask_everything", ["dua_source", "scene_source"]
    checks = [
        _check("route_resolved", not ask, "route=%s ask=%s" % (route, ask)),
        _check("audio_untouched", p.get("audio_stream_copied") is True,
               "original audio stream-copied, PCM identity verified"),
        _check("text_rewritten", p.get("text_method") == "rewrite",
               "text rewritten with fonts/vectors, never lifted pixels"),
        _check("handle_replaced", p.get("handle") == "@elkosif",
               "owner handle on output"),
        _check("no_reused_clips", p.get("clips_reused") == 0,
               "background clips never repeat"),
        _check("canvas_1080x1920", p.get("width") == 1080 and p.get("height") == 1920,
               "vertical 1080x1920"),
        _check("no_black_first_frame", p.get("first_frame_black") is False,
               "no black first frame"),
    ]
    out = _report(checks)
    out.update({"route": route, "ask": ask,
                "spelling_corrections": p.get("spelling_corrections", [])})
    return out


def font_pack_registry(p):
    """dxhmen-style OFL pack: role registry + manifest validation."""
    p = _payload(p)
    manifest = p.get("manifest") or {}
    checks = []
    for role, fname, origin, licence in DXHMEN_FONTS:
        entry = manifest.get(fname)
        checks.append(_check("font_" + role, bool(entry),
                             "%s <- %s (%s)" % (fname, origin, licence)))
    checks.append(_check("licences_present", bool(p.get("licence_files")),
                         "OFL licence files travel with the pack"))
    checks.append(_check("no_commercial_font", p.get("commercial_fonts_copied") is False,
                         "open-licence alternatives only"))
    out = _report(checks)
    out["roles"] = [{"role": r, "file": f, "origin": o, "licence": l}
                    for r, f, o, l in DXHMEN_FONTS]
    out["honest_limit"] = "original stacked thuluth is more ornamental than any open alternative"
    return out


def parcel_qa_gate(p):
    """StarParcel/Stormbound-style cadence + temporal QA adjudication."""
    p = _payload(p)
    cad = p.get("cadence") or {}
    tmp = p.get("temporal") or {}
    checks = [
        _check("audio_bitstream_verified", p.get("original_aac_bitstream_verified") is True,
               "original audio bitstream verified"),
        _check("method_declared", bool(p.get("image_method")),
               "true image method declared (no false 3D claim)"),
        _check("cadence_ok", cad.get("cadence_ok") is True
               and cad.get("frame_count_ok") is True,
               "fps/PTS cadence and frame count exact"),
        _check("no_bad_frames", cad.get("bad_frame_count") == 0,
               "zero bad frame indices"),
        _check("no_black_tail", p.get("black_tail_frames", 0) == 0,
               "final frames not black"),
        _check("no_flash_burst", p.get("flash_frames", 0) == 0,
               "no unintended star/flash burst frames"),
        _check("visual_review", tmp.get("visual_review_required") is not None,
               "temporal events recorded; visual review flag explicit"),
    ]
    out = _report(checks)
    out["qa_sha256"] = hashlib.sha256(json.dumps(
        p, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return out


def toolchain_doctor(p):
    """Adjudicate probe observations for every connected tool/skill/host.

    Input: {observations: {tool_id: {state: verified|detected|missing|
    contract, detail: str}}}. Missing observation = not connected.
    """
    p = _payload(p)
    obs = p.get("observations") or {}
    rows, checks = [], []
    for tid, spec in TOOLCHAIN.items():
        o = obs.get(tid) or {}
        state = o.get("state", "unprobed")
        rows.append({"id": tid, "kind": spec["kind"], "role": spec["role"],
                     "probe": spec["probe"], "state": state,
                     "detail": o.get("detail", "")})
        checks.append(_check("tool_" + tid, state in ("verified", "detected", "contract"),
                             state))
    out = _report(checks)
    out["tools"] = rows
    out["verified"] = [r["id"] for r in rows if r["state"] == "verified"]
    out["contract_only"] = [r["id"] for r in rows if r["state"] == "contract"]
    out["missing"] = [r["id"] for r in rows if r["state"] not in
                      ("verified", "detected", "contract")]
    return out


def external_skill_intake(p):
    """Gate for third-party skill lists: licence + source + approval first."""
    p = _payload(p)
    candidates = p.get("candidates") or []
    installed = set(p.get("installed") or [])
    rows, checks = [], []
    for c in candidates:
        name = c.get("name", "?")
        dup = name in installed
        ready = bool(c.get("source")) and bool(c.get("licence")) \
            and c.get("owner_approved") is True and not dup
        rows.append({"name": name, "duplicate": dup, "ready_to_install": ready,
                     "licence": c.get("licence"), "source": c.get("source")})
        checks.append(_check("intake_" + str(name), ready or dup,
                             "duplicate" if dup else
                             "needs source+licence+owner approval"))
    out = _report(checks)
    out.update({"candidates": rows, "auto_install": False,
                "rule": "never install from a list alone; verify licence and get explicit approval per skill"})
    return out


HANDLERS = {
    "text.font_rewrite_gate": font_rewrite_gate,
    "film.dua_intake_gate": dua_intake_gate,
    "text.font_pack_registry": font_pack_registry,
    "film.parcel_qa_gate": parcel_qa_gate,
    "tools.toolchain_doctor": toolchain_doctor,
    "think.external_skill_intake": external_skill_intake,
}
INFO = {
    "text.font_rewrite_gate": ("بوابة إعادة كتابة الخط العربي: كتابة من جديد بخط حقيقي، ارتفاع حبر مقاس، IoU≥0.90 أو إفصاح، تغطية وتشكيل نظيف (font rewrite IoU ink height)",
                               "method, font_file, ink_height_px, iou, missing_glyphs, diacritic_collisions, supersample"),
    "film.dua_intake_gate": ("بوابة استقبال ريل الدعاء: تصنيف المصادر، صوت أصلي منسوخ، نص معاد كتابته، 1080×1920 بلا أسود (dua intake route)",
                             "dua_source?, scene_source?, audio_stream_copied, text_method, handle, width, height"),
    "text.font_pack_registry": ("سجل حزمة خطوط dxhmen المفتوحة OFL: أدوار العنوان والشهر والدعاء واللاتيني مع التحقق من البيان والتراخيص (dxhmen font pack OFL)",
                                "manifest{}, licence_files[], commercial_fonts_copied"),
    "film.parcel_qa_gate": ("بوابة QA الطرد/العاصفة: إيقاع إطارات دقيق، صوت أصلي موثق، بلا ذيل أسود أو فلاش، وتصريح بالطريقة الحقيقية (parcel stormbound cadence temporal QA)",
                            "cadence{}, temporal{}, original_aac_bitstream_verified, image_method"),
    "tools.toolchain_doctor": ("دكتور الأدوات: حكم على فحوصات ffmpeg وبايثون ونود وروبي وBlender وOpenToonz والمهارات واللابتوب وGitHub وDrive (toolchain doctor tools connect)",
                               "observations{}"),
    "think.external_skill_intake": ("بوابة استقبال مهارات خارجية: مصدر وترخيص وموافقة مالك قبل أي تثبيت، وكشف المكرر (external skill intake licence)",
                                    "candidates[], installed[]"),
}
