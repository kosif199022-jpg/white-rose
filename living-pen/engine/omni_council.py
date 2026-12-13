"""Genius Council deliberation + evidence gates, distilled from kosif-omni.

Source: kosif199022-jpg/kosif-omni (private; no LICENSE file at the
repo root — per-skill licences only). Ideas re-implemented here: the
Genius Council session protocol (independent opinion -> red team ->
verifier -> revision -> verdict), deterministic panel selection from a
roster of specialists, the 30-specialist swarm idea, and the stdlib
MCP server's deterministic tool registry (52 tools in the source).
The built-in KOSIF Atlas (14,708 skills) is NOT embedded here — see
``atlas_router.py`` for the small curated search adapter.

Written from scratch, no code copied. Pure stdlib planning and
assessment code: no network, no model calls, no execution of repo
code. Specialists here are a small original roster of generic roles
used as a deliberation scaffold; their "opinions" are deterministic
scores computed from the evidence the caller supplies, never invented
facts. The council judges a plan against supplied evidence — it does
not claim a plan is true.

Run:  PYTHONPATH=engine python3 engine/omni_council.py
"""

from __future__ import annotations

import hashlib
import math

# --- roster ----------------------------------------------------------------

# Original generic roster (our own role names and keyword sets, not the
# source's 40 elite + 1,000 scholars). Each specialist carries domain
# keywords, a strength, a blind spot, and a compensation, mirroring the
# source's roster *shape* only.
ROSTER = (
    {"id": "director", "domain": "direction",
     "keywords": ("scene", "shot", "story", "film", "camera", "cut",
                  "مشهد", "لقطة", "قصة", "فيلم"),
     "strength": "sees the whole film before any frame",
     "blind_spot": "underweights technical cost",
     "compensation": "asks the editor for a cost check"},
    {"id": "animator", "domain": "animation",
     "keywords": ("motion", "walk", "spring", "timing", "pose", "rig",
                  "حركة", "مشي", "توقيت"),
     "strength": "reads weight from acceleration and overshoot",
     "blind_spot": "over-polishes one movement",
     "compensation": "timeboxes polish to the shot budget"},
    {"id": "editor", "domain": "editing",
     "keywords": ("edit", "rhythm", "beat", "transition", "lufs", "audio",
                  "مونتاج", "إيقاع", "صوت"),
     "strength": "feels the cut grid and the audio grid as one clock",
     "blind_spot": "cuts too early when bored",
     "compensation": "holds one shot per scene past comfort"},
    {"id": "writer", "domain": "writing",
     "keywords": ("script", "dialogue", "character", "arc", "theme",
                  "سيناريو", "حوار", "شخصية"),
     "strength": "one idea per scene, one sentence per step",
     "blind_spot": "loves a line more than the scene needs it",
     "compensation": "deletes the best line if the scene survives"},
    {"id": "physicist", "domain": "physics",
     "keywords": ("gravity", "mass", "force", "energy", "collision",
                  "spring", "فيزياء", "جاذبية", "طاقة"),
     "strength": "checks every motion against a physical law",
     "blind_spot": "demands realism where stylisation is the point",
     "compensation": "names the stylisation rule before objecting"},
    {"id": "critic", "domain": "critique",
     "keywords": ("readable", "composition", "identity", "honesty",
                  "نقد", "مقروئية", "تكوين"),
     "strength": "scores eight criteria and names the worst three",
     "blind_spot": "scores the idea, not the execution",
     "compensation": "scores only what is on the frames"},
    {"id": "verifier", "domain": "verification",
     "keywords": ("test", "evidence", "claim", "proof", "measure",
                  "اختبار", "دليل", "قياس"),
     "strength": "exit 0 is not evidence; a summary line is",
     "blind_spot": "trusts a green pipeline too far",
     "compensation": "demands a live check for every claim"},
    {"id": "sound_designer", "domain": "sound",
     "keywords": ("music", "beat", "bpm", "silence", "voice", "mix",
                  "موسيقى", "إيقاع", "صوت"),
     "strength": "puts the big moments on the strong beats",
     "blind_spot": "fills every silence",
     "compensation": "keeps one deliberate silence per scene"},
)

PANEL_SIZE = 5
PROTOCOL = ("independent_opinion", "red_team", "verifier",
            "revision", "verdict")


def _hash_seed(text):
    return int(hashlib.sha256(text.encode("utf-8")).hexdigest()[:12], 16)


def select_panel(question, size=PANEL_SIZE):
    """Deterministic panel selection: rank specialists by keyword
    overlap with the question, break ties by a stable hash of the
    question text, and take ``size``. Same question -> same panel.
    """
    if not isinstance(question, str) or not question.strip():
        raise ValueError("question must be a non-empty string")
    if not isinstance(size, int) or isinstance(size, bool) or size < 1:
        raise ValueError("size must be a positive int")
    size = min(size, len(ROSTER))
    q = question.lower()
    scored = []
    for spec in ROSTER:
        overlap = sum(1 for kw in spec["keywords"] if kw.lower() in q)
        tiebreak = _hash_seed(question + spec["id"]) % 1000
        scored.append((-overlap, tiebreak, spec))
    scored.sort(key=lambda item: (item[0], item[1]))
    return [item[2] for item in scored[:size]]


def _stance(spec, evidence):
    """Deterministic stance of one specialist on supplied evidence.

    Evidence is a list of {"claim": str, "supported": bool} items.
    Support rate drives the stance; a specialist whose domain
    keywords appear in an unsupported claim raises a concern about it.
    """
    if not isinstance(evidence, list):
        raise ValueError("evidence must be a list")
    for item in evidence:
        if not isinstance(item, dict) or "claim" not in item \
                or "supported" not in item:
            raise ValueError("each evidence item needs 'claim' and 'supported'")
    if not evidence:
        return {"stance": "abstain", "score": None, "concerns": [],
                "reason": "no evidence supplied"}
    supported = sum(1 for item in evidence if item["supported"])
    rate = supported / len(evidence)
    concerns = []
    for item in evidence:
        if item["supported"]:
            continue
        claim = str(item["claim"]).lower()
        if any(kw.lower() in claim for kw in spec["keywords"]):
            concerns.append(str(item["claim"]))
    if rate >= 0.8 and not concerns:
        stance = "support"
    elif rate >= 0.5:
        stance = "support_with_concerns"
    else:
        stance = "oppose"
    return {"stance": stance, "score": round(rate, 3),
            "concerns": concerns,
            "reason": "%d/%d claims supported" % (supported, len(evidence))}


def deliberate(question, evidence, panel_size=PANEL_SIZE):
    """Run the council session protocol on a question + evidence list.

    Rounds: independent opinion -> red team (each specialist attacks
    the majority stance) -> verifier (checks the evidence lines) ->
    revision (concerns folded in) -> verdict (consensus score + gate).
    Returns the full session record. The verdict is a planning
    assessment, not a proof: it passes only when every panel member
    supports (with or without concerns) and at least 80% of the
    evidence is supported.
    """
    panel = select_panel(question, panel_size)
    opinions = []
    for spec in panel:
        opinion = _stance(spec, evidence)
        opinions.append({"specialist": spec["id"], "domain": spec["domain"],
                         "blind_spot": spec["blind_spot"], **opinion})
    # Red team: each specialist lists the concerns of the others as
    # attacks on the majority stance.
    majority = max((op["stance"] for op in opinions),
                   key=lambda s: sum(1 for op in opinions if op["stance"] == s))
    red_team = []
    for op in opinions:
        attacks = [c for other in opinions if other is not op
                   for c in other["concerns"]]
        red_team.append({"specialist": op["specialist"],
                         "attacks_majority": majority,
                         "attacks": sorted(set(attacks))})
    # Verifier: every evidence line must be a real boolean judgement.
    verified = sum(1 for item in evidence
                   if isinstance(item.get("supported"), bool))
    verifier = {"evidence_lines": len(evidence),
                "verified_lines": verified,
                "clean": verified == len(evidence)}
    scores = [op["score"] for op in opinions if op["score"] is not None]
    consensus = round(sum(scores) / len(scores), 3) if scores else 0.0
    all_support = all(op["stance"].startswith("support")
                      for op in opinions) if opinions else False
    verdict = ("pass" if all_support and consensus >= 0.8
               and verifier["clean"] else "fail")
    return {
        "question": question,
        "protocol": list(PROTOCOL),
        "panel": [spec["id"] for spec in panel],
        "opinions": opinions,
        "red_team": red_team,
        "verifier": verifier,
        "consensus": consensus,
        "verdict": verdict,
    }


# --- evidence gates: paired held-out eval ----------------------------------

def pass_at_k(results, k):
    """pass@k: at least one success in k attempts (capability)."""
    if not isinstance(results, (list, tuple)) or not results:
        raise ValueError("results must be a non-empty list of bools")
    if not all(isinstance(r, bool) for r in results):
        raise ValueError("results must be bools")
    if not isinstance(k, int) or isinstance(k, bool) or k < 1:
        raise ValueError("k must be a positive int")
    if k > len(results):
        raise ValueError("k exceeds the number of attempts")
    return round(sum(1 for i in range(len(results) - k + 1)
                     if any(results[i:i + k])) / (len(results) - k + 1), 3)


def pass_pow_k(results, k):
    """pass^k: ALL k attempts succeed (reliability)."""
    if not isinstance(results, (list, tuple)) or not results:
        raise ValueError("results must be a non-empty list of bools")
    if not all(isinstance(r, bool) for r in results):
        raise ValueError("results must be bools")
    if not isinstance(k, int) or isinstance(k, bool) or k < 1:
        raise ValueError("k must be a positive int")
    if k > len(results):
        raise ValueError("k exceeds the number of attempts")
    return round(sum(1 for i in range(len(results) - k + 1)
                     if all(results[i:i + k])) / (len(results) - k + 1), 3)


def held_out_eval(train_results, held_out_results, k=3):
    """Paired held-out eval: report pass@k and pass^k on train and on
    held-out, and flag a gap (train much better than held-out) as
    overfitting. Returns the comparison, never a single number."""
    if not train_results or not held_out_results:
        raise ValueError("train and held-out results must be non-empty")
    out = {}
    for label, results in (("train", train_results),
                           ("held_out", held_out_results)):
        out[label] = {
            "pass_at_%d" % k: pass_at_k(results, k),
            "pass_pow_%d" % k: pass_pow_k(results, k),
            "n": len(results),
        }
    gap = round(out["train"]["pass_pow_%d" % k]
                - out["held_out"]["pass_pow_%d" % k], 3)
    return {**out, "reliability_gap": gap,
            "overfit_suspect": gap >= 0.25}


def regression_gate(baseline, current, tolerance=0.02):
    """Regression gate (atlas rule 26): the gate is declared BEFORE the
    run; a drop below baseline is a hard fail with exit code 3, a
    difference smaller than the tolerance is noise, not improvement."""
    if not isinstance(baseline, (int, float)) or isinstance(baseline, bool):
        raise ValueError("baseline must be a number")
    if not isinstance(current, (int, float)) or isinstance(current, bool):
        raise ValueError("current must be a number")
    diff = round(current - baseline, 4)
    if current < baseline - tolerance:
        return {"exit_code": 3, "status": "regression", "diff": diff}
    if abs(diff) < tolerance:
        return {"exit_code": 0, "status": "noise", "diff": diff}
    return {"exit_code": 0, "status": "improved", "diff": diff}


def readiness_gate(checks):
    """Readiness gate: a dict of check name -> bool. All must pass;
    the report names every failing check (no silent pass)."""
    if not isinstance(checks, dict) or not checks:
        raise ValueError("checks must be a non-empty dict")
    for name, value in checks.items():
        if not isinstance(value, bool):
            raise ValueError("check %r must be a bool" % name)
    failed = sorted(name for name, value in checks.items() if not value)
    return {"ready": not failed, "passed": len(checks) - len(failed),
            "total": len(checks), "failed": failed}


# --- deterministic MCP-tool registry (no network) --------------------------

class ToolRegistry:
    """Small deterministic registry in the shape of the source's stdlib
    MCP server: tools are declared with a JSON-schema-like spec and
    validated before dispatch. No network, no subprocess, no shell:
    handlers are plain local callables."""

    _TYPES = {"string": str, "integer": int, "number": (int, float),
              "boolean": bool, "array": list, "object": dict}

    def __init__(self):
        self._tools = {}

    def register(self, name, description, params, handler):
        if not isinstance(name, str) or not name.replace("_", "").isalnum():
            raise ValueError("tool name must be alphanumeric/underscore")
        if name in self._tools:
            raise ValueError("tool %r already registered" % name)
        if not isinstance(description, str) or not description.strip():
            raise ValueError("description must be a non-empty string")
        if not isinstance(params, dict):
            raise ValueError("params must be a dict of name -> spec")
        for pname, spec in params.items():
            if not isinstance(spec, dict) or spec.get("type") not in self._TYPES:
                raise ValueError("param %r needs a valid 'type'" % pname)
        if not callable(handler):
            raise ValueError("handler must be callable")
        self._tools[name] = {"description": description, "params": params,
                             "handler": handler}

    def list_tools(self):
        return [{"name": name,
                 "description": tool["description"],
                 "params": sorted(tool["params"])}
                for name, tool in sorted(self._tools.items())]

    def call(self, name, args):
        """Validate args against the declared spec, then dispatch.
        Unknown tool, missing required arg, wrong type, or an enum
        violation all raise ValueError before the handler runs."""
        if name not in self._tools:
            raise ValueError("unknown tool %r" % name)
        if not isinstance(args, dict):
            raise ValueError("args must be a dict")
        tool = self._tools[name]
        validated = {}
        for pname, spec in tool["params"].items():
            if pname not in args:
                if spec.get("required"):
                    raise ValueError("missing required arg %r" % pname)
                continue
            value = args[pname]
            expected = self._TYPES[spec["type"]]
            if spec["type"] == "integer" and isinstance(value, bool):
                raise ValueError("arg %r must be an integer" % pname)
            if not isinstance(value, expected):
                raise ValueError("arg %r must be %s" % (pname, spec["type"]))
            if "enum" in spec and value not in spec["enum"]:
                raise ValueError("arg %r must be one of %r"
                                 % (pname, spec["enum"]))
            validated[pname] = value
        return tool["handler"](validated)


# --- demo ------------------------------------------------------------------

def _demo():
    checks = []

    panel_a = select_panel("does the walk cycle read as a walk on film?")
    panel_b = select_panel("does the walk cycle read as a walk on film?")
    checks.append(("panel deterministic: same question, same panel %s"
                   % (panel_a[0]["id"],),
                   [s["id"] for s in panel_a] == [s["id"] for s in panel_b]
                   and len(panel_a) == PANEL_SIZE))
    checks.append(("panel covers animation for a walk question",
                   any(s["domain"] == "animation" for s in panel_a)))

    evidence = [
        {"claim": "walk cycle: contact differs from passing", "supported": True},
        {"claim": "spring overshoot within 3%", "supported": True},
        {"claim": "motion floor measured against a reference", "supported": True},
        {"claim": "narration at 2.5 words per second", "supported": True},
        {"claim": "delivery gate: LUFS within tolerance", "supported": False},
        {"claim": "every frame carries at most 8 words", "supported": False},
    ]
    session = deliberate("is the 10-second film ready to deliver?", evidence)
    checks.append(("council: verdict=%s, consensus=%.3f, protocol %d rounds"
                   % (session["verdict"], session["consensus"],
                      len(session["protocol"])),
                   session["verdict"] == "fail"
                   and session["consensus"] == 0.667
                   and session["protocol"] == list(PROTOCOL)))
    good_evidence = [dict(item, supported=True) for item in evidence]
    good = deliberate("is the 10-second film ready to deliver?", good_evidence)
    checks.append(("council: all-supported evidence passes",
                   good["verdict"] == "pass" and good["consensus"] == 1.0))

    results = [True, False, True, True, False, True, True, True]
    checks.append(("pass@3=%.2f pass^3=%.2f (luck is not reliability)"
                   % (pass_at_k(results, 3), pass_pow_k(results, 3)),
                   pass_at_k(results, 3) > pass_pow_k(results, 3)))
    held = held_out_eval([True] * 8, [True, True, False, True, False, True,
                                      True, False], k=3)
    checks.append(("held-out: train pass^3=%.2f held-out pass^3=%.2f "
                   "gap=%.2f overfit=%s"
                   % (held["train"]["pass_pow_3"],
                      held["held_out"]["pass_pow_3"],
                      held["reliability_gap"], held["overfit_suspect"]),
                   held["reliability_gap"] >= 0.25
                   and held["overfit_suspect"]))

    gate = regression_gate(0.80, 0.77)
    checks.append(("regression gate: 0.77 vs baseline 0.80 -> exit %d"
                   % gate["exit_code"],
                   gate["exit_code"] == 3 and gate["status"] == "regression"))
    checks.append(("regression gate: 0.805 vs 0.80 is noise",
                   regression_gate(0.80, 0.805)["status"] == "noise"))

    ready = readiness_gate({"tests pass": True, "demo runs": True,
                            "licence recorded": False})
    checks.append(("readiness gate names the failing check: %s"
                   % ready["failed"],
                   not ready["ready"] and ready["failed"] == ["licence recorded"]))

    registry = ToolRegistry()
    registry.register(
        "council_deliberate",
        "Run a Genius Council session on a question.",
        {"question": {"type": "string", "required": True},
         "panel_size": {"type": "integer", "required": False}},
        lambda args: deliberate(args["question"],
                               args.get("evidence", []) or [],
                               args.get("panel_size", PANEL_SIZE))["verdict"])
    registry.register(
        "held_out_eval",
        "Paired held-out evaluation (pass@k / pass^k).",
        {"k": {"type": "integer", "required": False,
               "enum": [1, 2, 3, 5]}},
        lambda args: held_out_eval([True, True, False, True],
                                   [True, False, True, True],
                                   args.get("k", 3))["reliability_gap"])
    tools = registry.list_tools()
    checks.append(("registry lists %d tools, sorted" % len(tools),
                   [t["name"] for t in tools]
                   == ["council_deliberate", "held_out_eval"]))
    verdict = registry.call("council_deliberate",
                            {"question": "is the plan sound?",
                             "panel_size": 3})
    checks.append(("registry dispatch returns verdict=%r" % verdict,
                   verdict in ("pass", "fail")))
    try:
        registry.call("council_deliberate", {"panel_size": 3})
        bad = False
    except ValueError:
        bad = True
    checks.append(("registry refuses a call missing a required arg", bad))
    try:
        registry.call("held_out_eval", {"k": 7})
        bad_enum = False
    except ValueError:
        bad_enum = True
    checks.append(("registry refuses an enum violation (k=7)", bad_enum))
    try:
        registry.call("no_such_tool", {})
        bad_tool = False
    except ValueError:
        bad_tool = True
    checks.append(("registry refuses an unknown tool", bad_tool))

    passed = 0
    for label, ok in checks:
        print("%s: %s" % (label, "PASS" if ok else "FAIL"))
        passed += bool(ok)
    print("RESULT: %d/%d checks passed" % (passed, len(checks)))
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(_demo())
