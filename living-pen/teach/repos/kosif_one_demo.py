"""kosif_one_demo.py — "One front door" request router, re-implemented from scratch.

A companion demo for the Living Pen lesson on the owner's `kosif-one` repo
(KOSIF One / خصيف وان). NOTHING here is copied from that repo: the ideas
(one front door, deterministic keyword planning, an arbiter that picks the
route, confidence-threshold combining, one merged pipeline, gate + report)
are re-implemented in our own words and code.

Because the Living Pen has no live "Jev" arbiter, the arbiter here is a
deterministic *scripted scorer* that stands in for it, and the demo labels
its decisions honestly as scripted, never as arbiter-backed. The point is
to demonstrate the PROCEDURES: plan -> decide -> combine -> run -> gate
-> report.

Run:  python3 kosif_one_demo.py
Stdlib only. Exits 0 when every assertion passes.
"""

import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

# ---------------------------------------------------------------------------
# 1. The closed route set (idea: routes are a closed, editable table)
# ---------------------------------------------------------------------------
# Each route: Arabic label, keywords (Arabic + English), and its steps in
# production order: gather -> design -> build -> finish -> gate.
# Step names are generic stage names, not copied skill names.

STAGES = ("gather", "design", "build", "finish", "gate")

ROUTES: Dict[str, dict] = {
    "reel_from_web": {
        "ar": "ريل من مواد الإنترنت",
        "keywords": ["ريل", "reel", "فيديو", "video", "بنترست", "pinterest",
                     "تيك توك", "tiktok", "انستقرام", "instagram", "مقاطع"],
        "steps": [("gather", "fetch_material"), ("design", "plan_shots"),
                  ("build", "montage"), ("finish", "captions"),
                  ("gate", "delivery_gate")],
    },
    "song_reel": {
        "ar": "أغنية → ريل بكلمات متحركة",
        "keywords": ["أغنية", "song", "كلمات", "lyrics", "غناء", "sing",
                     "قصيدة", "poem", "نشيد"],
        "steps": [("gather", "analyze_audio"), ("design", "lyric_timing"),
                  ("build", "kinetic_text"), ("finish", "captions"),
                  ("gate", "delivery_gate")],
    },
    "image_graphics": {
        "ar": "صور وتصميم جرافيك",
        "keywords": ["صورة", "image", "لوجو", "logo", "غلاف", "cover",
                     "تصميم", "design", "thumbnail", "بوستر", "poster"],
        "steps": [("gather", "collect_refs"), ("design", "compose"),
                  ("build", "render_image"), ("finish", "poster_frame"),
                  ("gate", "image_lint")],
    },
    "audio_only": {
        "ar": "صوت فقط",
        "keywords": ["صوت", "audio", "بودكاست", "podcast", "تسجيل",
                     "recording", "ماستر", "mastering", "تنظيف الصوت"],
        "steps": [("gather", "load_audio"), ("design", "cleanup_plan"),
                  ("build", "master_audio"), ("finish", "loudness_check"),
                  ("gate", "audio_gate")],
    },
    "social_content": {
        "ar": "سوشيال ميديا: بوستات وخطة نشر",
        "keywords": ["سوشيال", "social", "كابشن", "caption", "هاشتاج",
                     "hashtag", "بوست", "post", "خطة محتوى", "كاروسيل",
                     "carousel", "نشر", "publish"],
        "steps": [("gather", "research_topic"), ("design", "draft_copy"),
                  ("build", "pack_posts"), ("finish", "schedule_plan"),
                  ("gate", "copy_check")],
    },
    "not_media": {
        "ar": "طلب غير بصري",
        "keywords": [],
        "steps": [("gather", "clarify_request"), ("design", "outline"),
                  ("build", "answer"), ("finish", "summary"),
                  ("gate", "accuracy_check")],
    },
}

# Add-ons detected from the request's words (idea: add-ons ride along
# with the plan, they are not separate routes).
ADDON_KEYWORDS = {
    "captions": ["كابشن", "caption", "ترجمة", "subtitle"],
    "voice": ["صوت", "voice", "تعليق صوتي", "narration"],
    "music": ["موسيقى", "music", "موسيقا"],
    "vertical_9_16": ["9:16", "عمودي", "vertical", "ريل"],
    "wide_16_9": ["16:9", "عريض", "wide"],
    "review": ["مراجعة", "review"],
    "poster": ["بوستر", "poster", "غلاف"],
    "privacy": ["خصوصية", "privacy", "طمس", "blur"],
    "grade": ["تلوين", "grade", "color"],
    "prompts": ["برومبت", "prompt"],
    "social_pack": ["سوشيال", "social", "انشر", "publish"],
}

# Words that must never enter an evidence packet (idea: no secrets,
# no personal data in the packet the arbiter sees).
FORBIDDEN_PACKET_PATTERNS = [
    re.compile(r"(?i)(api[_-]?key|token|password|secret)\s*[:=]\s*\S+"),
    re.compile(r"(?i)sk-[A-Za-z0-9]{8,}"),
]


def _norm(text: str) -> str:
    return " ".join(text.lower().split())


# ---------------------------------------------------------------------------
# 2. Plan (deterministic, ~0.1 s): keyword evidence, add-ons, fallback
# ---------------------------------------------------------------------------
@dataclass
class Plan:
    ranking: List[Tuple[str, int, List[str]]]  # (route, hits, evidence words)
    addons: List[str]
    fallback_route: str
    fallback_confident: bool
    packet: dict


def plan(request: str, attachments: Optional[List[dict]] = None,
         history: Optional[List[str]] = None) -> Plan:
    """Deterministic keyword plan. No model call, no guessing."""
    text = _norm(request)
    ranking = []
    for route, spec in ROUTES.items():
        evidence = [kw for kw in spec["keywords"] if kw.lower() in text]
        if evidence:
            ranking.append((route, len(evidence), evidence))
    ranking.sort(key=lambda r: (-r[1], r[0]))
    addons = [name for name, kws in ADDON_KEYWORDS.items()
              if any(kw.lower() in text for kw in kws)]
    fallback_route = ranking[0][0] if ranking else "not_media"
    # Confident fallback = the top route has at least 2 keyword hits.
    fallback_confident = bool(ranking and ranking[0][1] >= 2)

    packet = {"request": request, "evidence": []}
    if attachments:
        for att in attachments:
            packet["evidence"].append(
                {"type": att.get("type"), "name": att.get("name"),
                 "duration_s": att.get("duration_s")})
    if history:
        packet["evidence"].append({"history_turns": len(history)})
    # Safety: never let a secret slip into the packet.
    blob = str(packet)
    for pat in FORBIDDEN_PACKET_PATTERNS:
        assert not pat.search(blob), "secret leaked into arbiter packet"

    return Plan(ranking=ranking, addons=addons,
                fallback_route=fallback_route,
                fallback_confident=fallback_confident, packet=packet)


# ---------------------------------------------------------------------------
# 3. The arbiter (scripted stand-in for "Jev"): choice + stability
# ---------------------------------------------------------------------------
@dataclass
class ArbiterDecision:
    choice: Optional[str]
    p_yes: Dict[str, float]  # per-candidate confidence, for combining
    stable: bool
    reachable: bool


def arbiter_decide(plan_obj: Plan, reachable: bool = True,
                   explicit_route: Optional[str] = None) -> ArbiterDecision:
    """Scripted arbiter.

    - Explicit user words beat the arbiter: if the user named a route,
      that route wins regardless of scores.
    - Otherwise the top-ranked route wins when the ranking is clear
      (top hits > second hits); a tie is unstable.
    - Unreachable arbiter -> no choice at all (caller must fall back).
    """
    if explicit_route is not None and explicit_route in ROUTES:
        return ArbiterDecision(choice=explicit_route,
                               p_yes={explicit_route: 1.0},
                               stable=True, reachable=reachable)
    if not reachable:
        return ArbiterDecision(choice=None, p_yes={}, stable=False,
                               reachable=False)
    ranking = plan_obj.ranking
    if not ranking:
        return ArbiterDecision(choice="not_media", p_yes={"not_media": 0.5},
                               stable=True, reachable=True)
    top = ranking[0]
    second_hits = ranking[1][1] if len(ranking) > 1 else 0
    stable = top[1] > second_hits
    # Scripted confidence: more keyword evidence -> higher p_yes.
    p_yes = {route: min(0.5 + 0.1 * hits, 0.95)
             for route, hits, _ in ranking}
    return ArbiterDecision(choice=top[0], p_yes=p_yes, stable=stable,
                           reachable=True)


# ---------------------------------------------------------------------------
# 4. Combine: add routes by confidence thresholds, merge into one pipeline
# ---------------------------------------------------------------------------
def combine(main: str, candidates: List[str], p_yes: Dict[str, float],
            explicit_asked: Optional[List[str]] = None,
            concrete_reasons: Optional[Dict[str, str]] = None):
    """Merge routes into one pipeline.

    Rules (from the lesson):
      p_yes >= 0.6            -> add
      0.4 <= p_yes < 0.6      -> add only with a concrete reason
      p_yes < 0.4             -> drop
      explicitly asked by user -> always add
    Max 4 routes; beyond that the caller must split deliveries.
    Shared steps run once; `from` lists which routes need each step.
    """
    explicit_asked = explicit_asked or []
    concrete_reasons = concrete_reasons or {}
    added = []
    for cand in candidates:
        if cand == main:
            continue
        if cand in explicit_asked:
            added.append(cand)
            continue
        score = p_yes.get(cand, 0.0)
        if score >= 0.6:
            added.append(cand)
        elif score >= 0.4 and cand in concrete_reasons:
            added.append(cand)
        # else: dropped
    routes = [main] + added
    assert len(routes) <= 4, "more than 4 routes: split into deliveries"

    # Merge steps in production order; a step shared by several routes
    # runs once and records every route that needs it.
    merged: List[dict] = []
    seen = {}
    for route in routes:
        for stage, step in ROUTES[route]["steps"]:
            if step in seen:
                seen[step]["from"].append(route)
            else:
                entry = {"stage": stage, "step": step, "from": [route]}
                seen[step] = entry
                merged.append(entry)
    order = {s: i for i, s in enumerate(STAGES)}
    merged.sort(key=lambda e: order[e["stage"]])
    return routes, merged


# ---------------------------------------------------------------------------
# 5. Run (scripted execution) + delivery gate + Arabic report
# ---------------------------------------------------------------------------
@dataclass
class RunResult:
    route: str
    routes: List[str]
    steps_run: List[str]
    duration_s: float
    size_px: Tuple[int, int]
    lufs: float
    black_frames: int
    frozen_frames: int
    gate_passed: bool
    gate_notes: List[str]


def run_pipeline(routes: List[str], merged_steps: List[dict],
                 duration_s: float = 19.0, size_px=(1080, 1920),
                 lufs: float = -14.0, black_frames: int = 0,
                 frozen_frames: int = 0) -> RunResult:
    """Scripted run: every merged step 'runs' (no real media work here),
    then the delivery gate measures the facts."""
    steps_run = [e["step"] for e in merged_steps]
    notes = []
    if duration_s <= 0:
        notes.append("duration is zero")
    if size_px[0] < 1080 and size_px[1] < 1080:
        notes.append("resolution below 1080 on the long side")
    if abs(lufs - (-14.0)) > 1.0:
        notes.append(f"loudness {lufs} LUFS, target -14")
    if black_frames:
        notes.append(f"{black_frames} black frames")
    if frozen_frames:
        notes.append(f"{frozen_frames} frozen frames")
    return RunResult(route=routes[0], routes=routes, steps_run=steps_run,
                     duration_s=duration_s, size_px=size_px, lufs=lufs,
                     black_frames=black_frames, frozen_frames=frozen_frames,
                     gate_passed=not notes, gate_notes=notes)


def arbiter_score(result: RunResult) -> str:
    """Optional final quality score. It NEVER replaces a failed gate:
    a failed gate is 'not ready' no matter what the score says."""
    if not result.gate_passed:
        return "not ready"
    if result.lufs == -14.0 and result.black_frames == 0:
        return "excellent"
    return "good"


def report_ar(result: RunResult, decision: ArbiterDecision) -> str:
    lines = [
        f"المسار الرئيسي: {ROUTES[result.route]['ar']} ({result.route})",
        f"المسارات المدمجة: {', '.join(result.routes)}",
        f"الخطوات المنفذة ({len(result.steps_run)}): "
        + ", ".join(result.steps_run),
        f"المدة: {result.duration_s} ثانية — الحجم: "
        f"{result.size_px[0]}×{result.size_px[1]} — الصوت: {result.lufs} LUFS",
        f"البوابة: {'ناجحة' if result.gate_passed else 'فاشلة: ' + '; '.join(result.gate_notes)}",
        f"تقييم الجودة: {arbiter_score(result)}",
        "ما لم يُنفَّذ: النشر — لم يُطلب، ولم يُنفَّذ تلقائيًا أبدًا.",
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# 6. The front door: one function the user talks to
# ---------------------------------------------------------------------------
def front_door(request: str, arbiter_reachable: bool = True,
               explicit_route: Optional[str] = None,
               attachments: Optional[List[dict]] = None,
               history: Optional[List[str]] = None):
    """One request in, one gated result out.

    Returns (report_text, result, decision, plan_obj) — or, when the
    arbiter is unreachable and the fallback is not confident, a single
    Arabic question with 2-3 route choices instead of a result.
    """
    p = plan(request, attachments=attachments, history=history)
    decision = arbiter_decide(p, reachable=arbiter_reachable,
                              explicit_route=explicit_route)
    if not decision.reachable:
        if p.fallback_confident:
            decision = ArbiterDecision(choice=p.fallback_route,
                                       p_yes={p.fallback_route: 0.55},
                                       stable=False, reachable=False)
        else:
            choices = [r[0] for r in p.ranking[:2]] or ["not_media"]
            if "not_media" not in choices:
                choices.append("not_media")
            labels = " أو ".join(ROUTES[c]["ar"] for c in choices[:3])
            return (f"سؤال واحد قبل التنفيذ: هل تريد {labels}؟", None,
                    decision, p)
    main = decision.choice or p.fallback_route
    candidates = [r[0] for r in p.ranking if r[0] != main]
    routes, merged = combine(main, candidates, decision.p_yes)
    result = run_pipeline(routes, merged)
    return report_ar(result, decision), result, decision, p


# ---------------------------------------------------------------------------
# 7. Assertions — the lesson's checks, executed on run
# ---------------------------------------------------------------------------
def main():
    # -- plan: Arabic song request ranks song_reel first, with add-ons --
    p = plan("اعمل لي ريل من أغنية بكلمات متحركة 9:16 مع كابشن",
             attachments=[{"type": "audio", "name": "song.mp3",
                           "duration_s": 32.0}])
    assert p.ranking[0][0] == "song_reel", p.ranking
    assert p.ranking[0][1] >= 2, p.ranking  # أغنية + كلمات
    assert "captions" in p.addons and "vertical_9_16" in p.addons, p.addons
    assert p.fallback_confident is True
    assert p.packet["evidence"][0]["name"] == "song.mp3"
    print("plan (song reel, ar):", p.ranking[0], "addons:", p.addons)

    # -- plan: explicit user words beat the arbiter --
    d = arbiter_decide(p, explicit_route="image_graphics")
    assert d.choice == "image_graphics" and d.p_yes["image_graphics"] == 1.0
    print("explicit words beat arbiter:", d.choice)

    # -- arbiter: clear ranking is stable; a tie is unstable --
    d = arbiter_decide(p)
    assert d.choice == "song_reel" and d.stable is True, d
    p_tie = plan("فيديو صورة")  # 1 hit each for reel_from_web / image_graphics
    d_tie = arbiter_decide(p_tie)
    assert d_tie.stable is False, d_tie
    print("arbiter stable:", d.choice, "| tie unstable:", d_tie.stable)

    # -- arbiter unreachable + confident fallback -> fallback route --
    report, result, dec, _ = front_door(
        "اعمل لي ريل من أغنية بكلمات متحركة", arbiter_reachable=False)
    assert result is not None and result.route == "song_reel", result
    print("unreachable arbiter, confident fallback:", result.route)

    # -- arbiter unreachable + weak evidence -> ONE question, 2-3 choices --
    report, result, dec, _ = front_door("فيديو", arbiter_reachable=False)
    assert result is None and "سؤال واحد" in report, report
    print("unreachable arbiter, weak evidence -> question:", report)

    # -- combine thresholds: >=0.6 add, 0.4-0.6 needs a reason, <0.4 drop --
    routes, merged = combine(
        "song_reel", ["reel_from_web", "social_content", "audio_only"],
        {"reel_from_web": 0.7, "social_content": 0.5, "audio_only": 0.3},
        concrete_reasons={"social_content": "المستخدم أرفق ملف صوت"})
    assert routes == ["song_reel", "reel_from_web", "social_content"], routes
    # shared step 'captions' runs once, listing both routes that need it
    caps = [e for e in merged if e["step"] == "captions"]
    assert len(caps) == 1 and set(caps[0]["from"]) == {"song_reel", "reel_from_web"}, caps
    # production order: gather before design before build before finish before gate
    stages = [e["stage"] for e in merged]
    assert stages == sorted(stages, key=lambda s: STAGES.index(s)), stages
    print("combine:", routes, "| merged steps:", len(merged),
          "| shared 'captions' from:", caps[0]["from"])

    # -- combine: explicitly asked route always joins, whatever the score --
    routes, _ = combine("song_reel", ["audio_only"], {"audio_only": 0.1},
                        explicit_asked=["audio_only"])
    assert "audio_only" in routes
    # -- combine: more than 4 routes must split, not silently grow --
    try:
        combine("song_reel", ["reel_from_web", "image_graphics",
                               "audio_only", "social_content"],
                {r: 0.9 for r in ROUTES})
        raise AssertionError("5 routes should have been refused")
    except AssertionError as exc:
        assert "split into deliveries" in str(exc)
    print("explicit ask joins; 5-route merge refused (split deliveries)")

    # -- gate: measured facts decide; a failed gate is 'not ready' --
    good = run_pipeline(["song_reel"], [{"stage": "gate", "step": "delivery_gate",
                                         "from": ["song_reel"]}])
    assert good.gate_passed and arbiter_score(good) == "excellent"
    bad = run_pipeline(["song_reel"], [{"stage": "gate", "step": "delivery_gate",
                                        "from": ["song_reel"]}],
                       lufs=-20.0, black_frames=3)
    assert not bad.gate_passed and arbiter_score(bad) == "not ready", bad
    assert "loudness" in "; ".join(bad.gate_notes) and "black frames" in "; ".join(bad.gate_notes)
    print("gate good:", good.gate_passed, "| gate bad:", bad.gate_notes,
          "| score of bad:", arbiter_score(bad))

    # -- front door end to end, Arabic report --
    report, result, dec, _ = front_door(
        "اعمل لي ريل من أغنية بكلمات متحركة 9:16 مع كابشن")
    assert result is not None and result.gate_passed
    assert "المسار الرئيسي" in report and "البوابة: ناجحة" in report
    print("--- front-door report ---")
    print(report)

    # -- packet safety: a secret in the request must not reach the packet --
    try:
        plan("اعمل ريل، والمفتاح هو api_key: sk-abcdefgh12345678")
        raise AssertionError("secret should have been blocked from packet")
    except AssertionError as exc:
        assert "secret leaked" in str(exc)
    print("packet safety: secret blocked from arbiter packet")

    print("\nchecks passed")


if __name__ == "__main__":
    main()
