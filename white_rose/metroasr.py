"""بوابة Metro-ASR: CTC مصري + رأس لغة (film.metro).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``metro`` في القلم الحي: لوغ-احتمالات إطارات
40ms تُفكّ محليًا — بحث شعاع بادئة CTC برأس n-gram
معلن يصوّت (alpha/beta)، والجشع محفوظ بجانبه فأي
نص غيّره نموذج اللغة ظاهر دائمًا، ونطاقات كلمات
من المحاذاة الفائزة، وتبديل لغوي مقيس، وإيصال
تبديل رأس مثبّت بهاش الصوتيات الثابت. فكرة
mohammedaly22/Metro-ASR-Small مدروسة منها (MIT
حسب إدراج PyPI كما دوّنها القلم: Conformer CTC
عربي مصري + تبديل عربي-إنجليزي، رأس لغة n-gram
قابل للفصل يتبدل لكل مجال) — نموذج فقط، لا
أوزان ولا KenLM ولا كود منسوخ أو مطلوب.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``film.ctc`` فكّ جشع بمرور واحد،
و``film.jais``/``film.cohere`` يحكمان على نتائج
ASR جاهزة؛ هذه وحدها تفكّ شعاع CTC برأس لغة
قابل للتبديل وتحكم على إيصال التبديل.

- :func:`metro_decode_compile` فكّ الإطارات
  وحقائقه وهاشه.
- :func:`metro_png_bytes` ورقة فكّ PNG.
- البوابة ``metro_plan/check/report/text/coverage``
  تحكم على الحزمة {film, licence, wer, frames,
  mode, beam_width, language_head, previous_head,
  alpha, beta, frame_seconds, rendered, status,
  accepted} بست ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: أن النموذج سمع الكلمات صوابًا يبقى
محصورًا بـWER المعلن وحكم الأذن.
"""

import hashlib
import io
import json
import math

CAPABILITY = "film.metro"

METRO_GUARANTEES = (
    ("declared", "film, model, licence, mode declared; "
     "weights never embedded by the gate"),
    ("frames", "40ms frame log-probs validated; budgets "
     "refuse, never truncate silently"),
    ("decode", "CTC prefix beam search re-derived; greedy "
     "transcript kept beside the beam result"),
    ("head", "detachable language head identified by name, "
     "domain and sha256; beam without a head blocks"),
    ("swap", "head swap receipt pinned to the unchanged "
     "acoustic hash; same-head swap warns"),
    ("output", "word spans from the winning alignment, "
     "code-switch measured, sha pinned"),
)
METRO_STATUSES = ("completed", "failed")
METRO_MODES = ("greedy", "beam")
METRO_FRAME_SECONDS = 0.04
METRO_MAX_FRAMES = 7500
METRO_MAX_TOKENS_PER_FRAME = 64
METRO_MAX_BEAM = 32
METRO_WER_MAX = 30.0
METRO_WER_WARN = 20.0
METRO_LATIN_WARN = 0.60
_METRO_NEG = -1e30


def _metro_logaddexp(a, b):
    if a <= _METRO_NEG / 2:
        return b
    if b <= _METRO_NEG / 2:
        return a
    top = max(a, b)
    return top + math.log(math.exp(a - top)
                           + math.exp(b - top))


def _metro_script(token):
    """'ar', 'latin' or 'other' for one decoded token."""
    for ch in token:
        if "؀" <= ch <= "ۿ" or "ݐ" <= ch <= "ݿ":
            return "ar"
        if ch.isascii() and ch.isalpha():
            return "latin"
    return "other"


def _metro_head_identity(head, label):
    """Validate a language-head identity dict."""
    if not isinstance(head, dict):
        raise ValueError("%s must be a dict" % label)
    name = str(head.get("name") or "").strip()
    domain = str(head.get("domain") or "").strip()
    sha = str(head.get("sha256") or "").strip().lower()
    if not name or not domain:
        raise ValueError("%s needs name and domain" % label)
    if len(sha) != 64 or any(
            c not in "0123456789abcdef" for c in sha):
        raise ValueError("%s sha256 must be 64 hex chars"
                         % label)
    order = head.get("order", 5)
    if not isinstance(order, int) or isinstance(order, bool) \
            or not 1 <= order <= 8:
        raise ValueError("%s order must be 1..8" % label)
    return {"name": name, "domain": domain, "sha256": sha,
            "order": order}


def metro_decode_compile(frames, mode="beam", beam_width=8,
                         language_head=None,
                         previous_head=None, alpha=0.5,
                         beta=0.0,
                         frame_seconds=METRO_FRAME_SECONDS,
                         blank="<blank>"):
    """Decode Metro-style 40ms CTC frame log-probs.

    *frames* is a list of ``{token: logprob}`` dicts. Mode
    ``greedy`` collapses argmax runs; mode ``beam`` runs CTC
    prefix beam search where the detachable *language_head*
    (``{name, domain, sha256, order, ngrams, unknown}``)
    votes with weight *alpha* plus per-token insertion
    *beta* -- ngram keys are ``"prev|token"`` or bare
    ``"token"`` log-probs. The greedy transcript is always
    returned beside the beam result, word spans come from
    the winning alignment, and a *previous_head* produces a
    swap receipt pinned to the acoustic hash. Raises
    ValueError on bad frames, beam without a head, or
    out-of-range decode weights."""
    import hashlib as _hashlib
    import json as _json
    if mode not in METRO_MODES:
        raise ValueError("unknown mode %r" % (mode,))
    if not isinstance(frames, (list, tuple)) \
            or len(frames) < 3:
        raise ValueError("need at least 3 frames")
    if len(frames) > METRO_MAX_FRAMES:
        raise ValueError("frames over budget: %d"
                         % len(frames))
    beam_width = int(beam_width)
    if not 1 <= beam_width <= METRO_MAX_BEAM:
        raise ValueError("beam_width must be 1..%d"
                         % METRO_MAX_BEAM)
    alpha = float(alpha)
    beta = float(beta)
    if not 0.0 <= alpha <= 2.0:
        raise ValueError("alpha must be 0..2")
    if not -2.0 <= beta <= 2.0:
        raise ValueError("beta must be -2..2")
    frame_seconds = float(frame_seconds)
    if not 0.01 <= frame_seconds <= 0.20:
        raise ValueError("frame_seconds must be 0.01..0.20")
    clean = []
    for i, frame in enumerate(frames):
        if not isinstance(frame, dict) or not frame:
            raise ValueError("frame %d must be a non-empty "
                             "dict" % i)
        if len(frame) > METRO_MAX_TOKENS_PER_FRAME:
            raise ValueError("frame %d over token budget" % i)
        row = {}
        for token, lp in frame.items():
            token = str(token)
            if not token:
                raise ValueError("frame %d empty token" % i)
            if not isinstance(lp, (int, float)) \
                    or isinstance(lp, bool) \
                    or not math.isfinite(lp) or lp > 0.0:
                raise ValueError(
                    "frame %d token %r logprob %r invalid"
                    % (i, token, lp))
            row[token] = float(lp)
        clean.append(row)
    head = None
    ngrams = {}
    unknown_lp = -12.0
    if language_head is not None:
        head = _metro_head_identity(language_head,
                                    "language_head")
        raw_ngrams = language_head.get("ngrams") or {}
        if not isinstance(raw_ngrams, dict):
            raise ValueError("language_head ngrams must "
                             "be a dict")
        for key, lp in raw_ngrams.items():
            if not isinstance(lp, (int, float)) \
                    or isinstance(lp, bool) \
                    or not math.isfinite(lp) or lp > 0.0:
                raise ValueError("ngram %r logprob invalid"
                                 % (key,))
            ngrams[str(key)] = float(lp)
        unknown_lp = float(language_head.get(
            "unknown", unknown_lp))
        if not math.isfinite(unknown_lp) \
                or unknown_lp > 0.0:
            raise ValueError("language_head unknown invalid")
    if mode == "beam" and head is None:
        raise ValueError("beam mode needs a declared "
                         "language_head; use greedy or "
                         "declare the detachable head")
    previous = None
    if previous_head is not None:
        previous = _metro_head_identity(previous_head,
                                        "previous_head")
    acoustic_sha = hashlib.sha256(json.dumps(
        clean, ensure_ascii=False, sort_keys=True,
    ).encode("utf-8")).hexdigest()

    def lm_score(prefix, token):
        if head is None:
            return 0.0
        prev = prefix[-1] if prefix else "<s>"
        if prev + "|" + token in ngrams:
            return ngrams[prev + "|" + token]
        return ngrams.get(token, unknown_lp)

    # Greedy collapse, always computed for comparison.
    greedy_tokens, last = [], None
    for frame in clean:
        top = max(sorted(frame), key=lambda t: frame[t])
        if top != blank and top != last:
            greedy_tokens.append(top)
        last = top
    if mode == "greedy":
        best_tokens = list(greedy_tokens)
        alignment, last = [], None
        for frame in clean:
            alignment.append(
                max(sorted(frame), key=lambda t: frame[t]))
        acoustic = sum(clean[i][alignment[i]]
                       for i in range(len(clean)))
        lm_total = 0.0
        total = acoustic
        beam_final = 1
    else:
        # Prefix beam: prefix -> [pb, pnb, lm, alignment]
        beam = {(): [0.0, _METRO_NEG, 0.0, []]}
        for frame in clean:
            nxt = {}

            def offer(prefix, pb, pnb, lm, align):
                slot = nxt.get(prefix)
                if slot is None:
                    nxt[prefix] = [pb, pnb, lm, align]
                    return
                keep_align = align
                old_score = _metro_logaddexp(slot[0], slot[1])
                new_score = _metro_logaddexp(pb, pnb)
                if old_score >= new_score:
                    keep_align = slot[3]
                slot[0] = _metro_logaddexp(slot[0], pb)
                slot[1] = _metro_logaddexp(slot[1], pnb)
                slot[2] = max(slot[2], lm)
                slot[3] = keep_align

            for prefix, (pb, pnb, lm, align) in beam.items():
                both = _metro_logaddexp(pb, pnb)
                for token in sorted(frame):
                    lp = frame[token]
                    if token == blank:
                        offer(prefix, both + lp, _METRO_NEG,
                              lm, align + [blank])
                    elif prefix and prefix[-1] == token:
                        offer(prefix, _METRO_NEG, pnb + lp,
                              lm, align + [token])
                        offer(prefix + (token,),
                              _METRO_NEG, pb + lp,
                              lm + lm_score(prefix, token),
                              align + [token])
                    else:
                        offer(prefix + (token,),
                              _METRO_NEG, both + lp,
                              lm + lm_score(prefix, token),
                              align + [token])
            ranked = sorted(
                nxt.items(),
                key=lambda kv: -(
                    _metro_logaddexp(kv[1][0], kv[1][1])
                    + alpha * kv[1][2]
                    + beta * len(kv[0])))
            beam = dict(ranked[:beam_width])
        best_prefix, (pb, pnb, lm_total, alignment) = max(
            beam.items(),
            key=lambda kv: _metro_logaddexp(kv[1][0],
                                            kv[1][1])
            + alpha * kv[1][2] + beta * len(kv[0]))
        best_tokens = list(best_prefix)
        acoustic = _metro_logaddexp(pb, pnb)
        total = acoustic + alpha * lm_total \
            + beta * len(best_tokens)
        beam_final = len(beam)
    if not best_tokens:
        raise ValueError("decode produced no tokens")
    # Word spans from the winning alignment: each token
    # occurrence spans its first..last emitting frame.
    spans, cursor = [], 0
    for token in best_tokens:
        start = None
        i = cursor
        while i < len(alignment):
            if alignment[i] == token:
                if start is None:
                    start = i
                end = i
                i += 1
                if i >= len(alignment) \
                        or alignment[i] != token:
                    break
            else:
                i += 1
        if start is None:  # pragma: no cover - beam invariant
            raise ValueError("alignment lost token %r"
                             % (token,))
        spans.append({
            "token": token, "script": _metro_script(token),
            "start_frame": start, "end_frame": end,
            "start_s": round(start * frame_seconds, 4),
            "end_s": round((end + 1) * frame_seconds, 4)})
        cursor = end + 1
    scripts = [s["script"] for s in spans]
    switches = sum(1 for a, b in zip(scripts, scripts[1:])
                   if a != b and "other" not in (a, b))
    latin = scripts.count("latin")
    swap = None
    if previous is not None:
        swap = {"from": previous, "to": head,
                "acoustic_sha256": acoustic_sha,
                "head_changed": bool(
                    head and head["sha256"]
                    != previous["sha256"])}
    result = {
        "model": "Metro-ASR-Small",
        "mode": mode, "beam_width": beam_width,
        "alpha": alpha, "beta": beta,
        "frame_seconds": frame_seconds,
        "frame_count": len(clean),
        "duration_s": round(len(clean) * frame_seconds, 4),
        "tokens": best_tokens,
        "text": " ".join(best_tokens),
        "greedy_text": " ".join(greedy_tokens),
        "lm_changed": best_tokens != greedy_tokens,
        "spans": spans,
        "token_count": len(best_tokens),
        "arabic_tokens": scripts.count("ar"),
        "latin_tokens": latin,
        "latin_share": round(latin / len(spans), 4),
        "code_switches": switches,
        "acoustic_score": round(acoustic, 4),
        "lm_score": round(lm_total, 4),
        "total_score": round(total, 4),
        "beam_final": beam_final,
        "language_head": head,
        "swap": swap,
        "acoustic_sha256": acoustic_sha,
        "weights_embedded": False,
    }
    result["sha256"] = hashlib.sha256(json.dumps(
        result, ensure_ascii=False, sort_keys=True,
    ).encode("utf-8")).hexdigest()
    return result


def metro_png_bytes(frames, **kwargs):
    """Decode sheet: word spans on the 40ms frame grid."""
    from PIL import Image, ImageDraw
    req = metro_decode_compile(frames, **kwargs)
    width, height = 960, 420
    img = Image.new("RGB", (width, height), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((40, 12),
              "Metro-ASR %s: %d token(s), %.2fs, "
              "switches %d" % (req["mode"],
                               req["token_count"],
                               req["duration_s"],
                               req["code_switches"]),
              fill=(235, 235, 240))
    head = req["language_head"]
    draw.text((40, 36),
              "head: %s" % (head["name"] + " (" +
                             head["domain"] + ")"
                             if head else "none (greedy)"),
              fill=(180, 180, 195))
    y = 80
    for span in req["spans"][:10]:
        x0 = 40 + int(760 * span["start_s"]
                      / max(req["duration_s"], 0.001))
        x1 = 40 + int(760 * span["end_s"]
                      / max(req["duration_s"], 0.001))
        colour = (90, 200, 140) if span["script"] == "ar" \
            else (230, 170, 90)
        draw.rectangle([x0, y, max(x1, x0 + 8), y + 18],
                       fill=colour)
        draw.text((820, y), "%.2f-%.2fs"
                  % (span["start_s"], span["end_s"]),
                  fill=(180, 180, 195))
        y += 28
    draw.text((40, height - 44),
              "lm_changed=%s sha256 %s"
              % (req["lm_changed"], req["sha256"][:16]),
              fill=(180, 180, 195))
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def _metro_raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code,
                         "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    film = d.get("film") if isinstance(d, dict) else None
    if not isinstance(film, dict) \
            or not str(film.get("name") or "").strip():
        add("metro-film-undeclared", "error",
            "film name not declared",
            "declare film {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "mit":
        add("metro-licence", "error",
            "licence %r is not the declared MIT"
            % (d.get("licence"),),
            "declare the model licence; weights stay "
            "outside the Pen")
    wer = d.get("wer")
    if wer is None:
        add("metro-wer-undeclared", "warning",
            "backend WER not declared",
            "declare the Egyptian test WER", "declared")
    elif not isinstance(wer, (int, float)) \
            or isinstance(wer, bool) or wer < 0:
        add("metro-wer-invalid", "error",
            "WER %r invalid" % (wer,),
            "declare a numeric WER", "declared")
    elif wer > METRO_WER_MAX:
        add("metro-wer-high", "error",
            "WER %.2f over %.1f" % (wer, METRO_WER_MAX),
            "pick a stronger backend", "declared")
    elif wer > METRO_WER_WARN:
        add("metro-wer-warn", "warning",
            "WER %.2f over %.1f" % (wer, METRO_WER_WARN),
            "check the transcript by ear", "declared")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = metro_decode_compile(
            d.get("frames"), mode=d.get("mode") or "beam",
            beam_width=d.get("beam_width") or 8,
            language_head=d.get("language_head"),
            previous_head=d.get("previous_head"),
            alpha=0.5 if d.get("alpha") is None
            else d.get("alpha"),
            beta=0.0 if d.get("beta") is None
            else d.get("beta"),
            frame_seconds=d.get("frame_seconds")
            or METRO_FRAME_SECONDS)
    except (ValueError, TypeError) as exc:
        add("metro-invalid-input", "error", str(exc),
            "supply 40ms frame log-probs and a declared "
            "head for beam mode", "decode")
        proof = None
    if proof is not None:
        facts = {k: proof[k] for k in (
            "mode", "token_count", "duration_s",
            "code_switches", "latin_share", "lm_changed",
            "sha256")}
        if proof["lm_changed"]:
            add("metro-lm-changed", "warning",
                "language head changed the transcript: "
                "greedy %r -> beam %r"
                % (proof["greedy_text"], proof["text"]),
                "confirm the head's domain fits this "
                "audio", "head")
        if proof["latin_share"] > METRO_LATIN_WARN:
            add("metro-latin-heavy", "warning",
                "latin share %.2f over %.2f"
                % (proof["latin_share"], METRO_LATIN_WARN),
                "Egyptian backend on mostly-English "
                "audio; check routing", "output")
        if proof["swap"] is not None \
                and not proof["swap"]["head_changed"]:
            add("metro-swap-same-head", "warning",
                "swap receipt names the same head sha",
                "a swap must change the head identity",
                "swap")
        if d.get("mode") == "greedy" \
                and d.get("language_head"):
            add("metro-head-unused", "warning",
                "language head declared but greedy mode "
                "never consults it",
                "use beam mode or drop the head", "head")
        if complete:
            if rendered != proof:
                add("metro-rendered-mismatch", "error",
                    "rendered decode differs from "
                    "metro_decode_compile output",
                    "ship metro_decode_compile(...) "
                    "verbatim", "output")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in METRO_STATUSES:
        add("metro-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "output")
    elif status == "failed":
        add("metro-output-failed", "error",
            "decode marked failed",
            "re-run; do not ship a failed decode", "output")
    return findings, complete, verified, facts


def _metro_apply_accepted(raw, accepted):
    final = []
    known = {f["code"] for f in raw}
    accepted_codes = set()
    for entry in accepted or []:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            final.append({
                "code": "metro-accept-no-reason",
                "severity": "error",
                "message": "accepted finding without a "
                           "reason",
                "hint": "give a reason for every waiver",
                "guarantee": "accepted"})
            continue
        code = entry.get("code")
        if code not in known:
            final.append({
                "code": "metro-accept-unknown-code",
                "severity": "error",
                "message": "accepted unknown code %r"
                           % (code,),
                "hint": "waive only findings that exist",
                "guarantee": "accepted"})
            continue
        accepted_codes.add(code)
    waived = sorted(accepted_codes)
    final.extend(f for f in raw
                 if f["code"] not in accepted_codes)
    return final, waived


def _metro_evaluate(d):
    raw, complete, verified, facts = \
        _metro_raw_findings(d)
    accepted = d.get("accepted")
    accepted = accepted if isinstance(accepted, list) else []
    final, waived = _metro_apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _metro_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("metro bundle must be a dict")
    return {"film": d.get("film"),
            "licence": d.get("licence"),
            "wer": d.get("wer"),
            "frames": d.get("frames"),
            "mode": d.get("mode") or "beam",
            "beam_width": d.get("beam_width") or 8,
            "language_head": d.get("language_head"),
            "previous_head": d.get("previous_head"),
            "alpha": 0.5 if d.get("alpha") is None
            else d.get("alpha"),
            "beta": 0.0 if d.get("beta") is None
            else d.get("beta"),
            "frame_seconds": d.get("frame_seconds")
            or METRO_FRAME_SECONDS,
            "rendered": d.get("rendered"),
            "status": d.get("status", "completed"),
            "accepted": d.get("accepted") or []}


def metro_plan(d):
    """Plan the Metro-ASR backend gate. ``d`` is {"film":
    {"name"}, "licence", "wer", "frames", "mode",
    "beam_width", "language_head", "previous_head",
    "alpha", "beta", "frame_seconds", "rendered":
    <metro_decode_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification (decode + sha
    re-derived)."""
    normalised = _metro_normalise(d)
    findings, waived, complete, verified, facts = \
        _metro_evaluate(normalised)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "metro", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "metro_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "metro_verified": verified,
        "facts": facts})
    return normalised


def metro_check(plan):
    """Validate a :func:`metro_plan` dict; findings are
    re-derived, never trusted from the plan."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "metro":
        raise ValueError("not a metro_plan dict")
    findings, waived, complete, verified, facts = \
        _metro_evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "metro_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "metro_verified": verified,
            "facts": facts,
            "coverage": metro_coverage()}


def metro_report(plan):
    """Gate result + per-code counts for one job."""
    result = metro_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = metro_text(plan)
    return result


def metro_text(plan):
    """One-line summary + one line per finding."""
    result = metro_check(plan)
    lines = ["metro: %d error(s), %d warning(s), "
             "metro_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["metro_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def metro_coverage():
    """The six metro guarantees, all enforced, plus honest
    pipeline coverage: the Pen decodes frame log-probs
    itself (greedy + CTC prefix beam with a declared
    n-gram head, spans, code-switch, swap receipt); the
    acoustic weights and KenLM binary stay outside and no
    audio is transcribed or claimed by the gate."""
    return {"total": len(METRO_GUARANTEES),
            "enforced": len(METRO_GUARANTEES),
            "guarantees": [g[0] for g in METRO_GUARANTEES],
            "pipeline": [
                {"stage": "declared", "status": "covered",
                 "note": "film, licence, mode, WER"},
                {"stage": "frames", "status": "covered",
                 "note": "40ms log-probs validated"},
                {"stage": "decode", "status": "covered",
                 "note": "prefix beam + greedy beside"},
                {"stage": "head", "status": "covered",
                 "note": "head identity, beam needs it"},
                {"stage": "swap", "status": "covered",
                 "note": "receipt on acoustic hash"},
                {"stage": "output", "status": "covered",
                 "note": "spans, code-switch, sha"}]}


def _handler(payload):
    """حزمة كاملة، أو {film, licence, wer, frames, ...}
    فيُفكّ هنا (mode: "measure")؛ بلا مخرج وبلا
    إطارات تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("metro needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("frames"):
            raise ValueError(
                "metro needs rendered, or frames")
        bundle["rendered"] = metro_decode_compile(
            bundle["frames"],
            mode=bundle.get("mode", "beam"),
            beam_width=bundle.get("beam_width", 8),
            language_head=bundle.get("language_head"),
            previous_head=bundle.get("previous_head"),
            alpha=bundle.get("alpha", 0.5),
            beta=bundle.get("beta", 0.0),
            frame_seconds=bundle.get(
                "frame_seconds", METRO_FRAME_SECONDS))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = metro_report(metro_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة Metro-ASR: فكّ شعاع بادئة CTC "
        "لإطارات 40ms برأس لغة n-gram قابل للفصل "
        "يصوّت alpha/beta والجشع بجانبه فتغيير "
        "نموذج اللغة ظاهر، ونطاقات كلمات وتبديل "
        "لغوي مقيس وإيصال تبديل رأس مثبّت بهاش "
        "الصوتيات — تحكم على فكّ ASR المصري نفسه "
        "قبل الشحن",
        "film{name}, licence, wer?, frames[], mode?, "
        "beam_width?, language_head?, "
        "previous_head?, alpha?, beta?, "
        "frame_seconds?, rendered? | frames, "
        "accepted?"),
}
