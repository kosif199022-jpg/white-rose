"""بوابة سجل كتابة حية تعاونية للسبرايت (film.cosprite).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``cosprite`` في القلم الحي: الوكيل يكتب في
مشروع سبرايت (طبقات × إطارات × وسوم × لوحة ألوان)
بعمليات مسمّاة، وكل كتابة مسجّلة في سجل (journal)
بمعكوسها الدقيق فيتراجع الإنسان خطوة خطوة، وطبقات
الإنسان أو المقفلة لا تُلمس أبدًا بهاش قبل/بعد
متساوٍ، وورقة سبرايت تُرسم من المشروع المجمّع.
فكرة نموذج تعاوني مدروسة منها (MIT حسب الإدراج
كما دوّنها القلم؛ المضيف نفسه غير مضمّن) — عقد
فقط، لا مضيف ولا كود منسوخ أو مطلوب، ولا يُدّعى
أن شيئًا كُتب في ملف مضيف.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``film.pgrid`` يفحص سبرايت شبكة نص
لقطة واحدة، و``film.sprite_manifest`` يجمع
مانيفست سبرايت، و``film.inklayer`` يدمج ضربات
متجهة إضافة-فقط؛ هذه وحدها تطبّق عمليات وكيل
مسمّاة على مشروع طبقات/إطارات/وسوم بسجل معكوسات
دقيقة وتراجع/استرجاع بهاش لقطة وطبقات بشرية
مقفلة.

- :func:`cosprite_compile` تطبيق العمليات وسجلها.
- :func:`cosprite_undo` تراجع خطوات من السجل.
- :func:`cosprite_rollback` استرجاع اللقطة كاملة.
- :func:`cosprite_png_bytes` ورقة سبرايت PNG.
- البوابة ``cosprite_plan/check/report/text/coverage``
  تحكم على الحزمة {film, licence, project,
  agent_ops, live_review, rendered, status,
  accepted} بست ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: محرر المضيف يبقى خارجًا؛ البوابة تحكم
على المشروع المجمّع وسجله، لا تكتب في ملف مضيف.
"""

import copy
import hashlib
import io
import json
import re

CAPABILITY = "film.cosprite"

COSPRITE_GUARANTEES = (
    ("declared", "film and licence declared; editor "
     "host stays outside the Pen"),
    ("read-project", "whole project read first: palette, "
     "layers with authors, frames, tags; budgets refuse"),
    ("human-locked", "agent ops never write a human or "
     "locked layer; human layer sha before/after equal"),
    ("journalled", "every agent write is one named "
     "journal step with before/after sha"),
    ("undoable", "each step carries its exact inverse; "
     "undo N / rollback restores the snapshot hash"),
    ("live-export", "live-review flag + spritesheet "
     "render pinned by sha; nothing claimed written "
     "to a host file"),
)
COSPRITE_STATUSES = ("completed", "failed")
COSPRITE_MAX_FRAMES = 256
COSPRITE_MAX_LAYERS = 32
COSPRITE_MAX_OPS = 512
COSPRITE_MAX_PIXELS = 200000
COSPRITE_RATIO_WARN = 1.0
COSPRITE_RATIO_MAX = 3.0
_OPS = ("set_pixels", "add_frame", "add_layer",
        "set_tag", "set_duration")


def _digest(obj):
    return hashlib.sha256(json.dumps(
        obj, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


def _is_int(value):
    return isinstance(value, int) \
        and not isinstance(value, bool)


def _duration(value):
    return not isinstance(value, bool) \
        and isinstance(value, (int, float)) \
        and 10 <= float(value) <= 10000


def _normalise_project(raw):
    if not isinstance(raw, dict):
        raise ValueError("project must be a dict")
    width, height = raw.get("width"), raw.get("height")
    for value, label in ((width, "width"),
                         (height, "height")):
        if not _is_int(value) or not 1 <= value <= 512:
            raise ValueError(
                "project %s must be int 1..512" % label)
    palette_raw = raw.get("palette")
    if not isinstance(palette_raw, dict) \
            or not palette_raw or len(palette_raw) > 64:
        raise ValueError(
            "palette must map 1..64 chars to #RRGGBB")
    palette = {}
    for char, colour in palette_raw.items():
        if not isinstance(char, str) or len(char) != 1 \
                or char == ".":
            raise ValueError(
                "palette key %r must be one char, not '.'"
                % (char,))
        colour = str(colour or "").strip().upper()
        if not re.fullmatch(r"#[0-9A-F]{6}", colour):
            raise ValueError(
                "palette %r colour %r not #RRGGBB"
                % (char, colour))
        palette[char] = colour
    layers_raw = raw.get("layers")
    if not isinstance(layers_raw, list) \
            or not 1 <= len(layers_raw) \
            <= COSPRITE_MAX_LAYERS:
        raise ValueError("layers must list 1..%d"
                         % COSPRITE_MAX_LAYERS)
    layers, names = [], set()
    for entry in layers_raw:
        if not isinstance(entry, dict):
            raise ValueError("layer must be a dict")
        name = str(entry.get("name") or "").strip()
        author = str(entry.get("author") or "") \
            .strip().lower()
        if not name or name in names:
            raise ValueError(
                "layer name %r empty or duplicate" % name)
        if author not in ("human", "agent"):
            raise ValueError(
                "layer %r author %r unknown"
                % (name, author))
        names.add(name)
        layers.append({"name": name, "author": author,
                       "locked":
                       entry.get("locked") is True})
    frames_raw = raw.get("frames")
    if not isinstance(frames_raw, list) \
            or not 1 <= len(frames_raw) \
            <= COSPRITE_MAX_FRAMES:
        raise ValueError("frames must list 1..%d"
                         % COSPRITE_MAX_FRAMES)
    frames = []
    for index, frame in enumerate(frames_raw):
        if not isinstance(frame, dict):
            raise ValueError(
                "frame %d must be a dict" % index)
        duration = frame.get("duration_ms", 100)
        if not _duration(duration):
            raise ValueError(
                "frame %d duration_ms outside 10..10000"
                % index)
        cels_raw = frame.get("cels") or {}
        if not isinstance(cels_raw, dict):
            raise ValueError(
                "frame %d cels must be a dict" % index)
        cels = {}
        for layer in layers:
            rows = cels_raw.get(layer["name"])
            if rows is None:
                rows = ["." * width
                        for _ in range(height)]
            if not isinstance(rows, list) \
                    or len(rows) != height \
                    or any(not isinstance(r, str)
                           or len(r) != width
                           for r in rows):
                raise ValueError(
                    "frame %d layer %r cel must be %d "
                    "rows of %d chars"
                    % (index, layer["name"], height,
                       width))
            unknown = sorted({c for r in rows for c in r
                              if c != "."
                              and c not in palette})
            if unknown:
                raise ValueError(
                    "frame %d layer %r chars %r not in "
                    "palette"
                    % (index, layer["name"], unknown))
            cels[layer["name"]] = list(rows)
        extra = sorted(set(cels_raw) - names)
        if extra:
            raise ValueError(
                "frame %d cels for unknown layers %r"
                % (index, extra))
        frames.append({
            "duration_ms": round(float(duration), 3),
            "cels": cels})
    tags, tag_names = [], set()
    for tag in raw.get("tags") or []:
        if not isinstance(tag, dict):
            raise ValueError("tag must be a dict")
        name = str(tag.get("name") or "").strip()
        start, end = tag.get("from"), tag.get("to")
        if not name or name in tag_names:
            raise ValueError(
                "tag name %r empty/duplicate" % name)
        if not all(_is_int(v) for v in (start, end)) \
                or not 0 <= start <= end < len(frames):
            raise ValueError(
                "tag %r range %r..%r outside frames"
                % (name, start, end))
        tag_names.add(name)
        tags.append({"name": name, "from": start,
                     "to": end})
    return {"width": width, "height": height,
            "palette": palette, "layers": layers,
            "frames": frames, "tags": tags}


def _human_digest(project):
    human = [lay["name"] for lay in project["layers"]
             if lay["author"] == "human"]
    return _digest({
        name: [fr["cels"][name]
               for fr in project["frames"]]
        for name in human})


def _apply(project, op):
    """Apply one agent op in place; (inverse, changed)."""
    kind = op.get("op") if isinstance(op, dict) else None
    if kind not in _OPS:
        raise ValueError("op %r unknown; use %s"
                         % (kind, "/".join(_OPS)))
    width, height = project["width"], project["height"]
    by_name = {lay["name"]: lay
               for lay in project["layers"]}

    if kind == "set_pixels":
        name = str(op.get("layer") or "").strip()
        layer = by_name.get(name)
        if layer is None:
            raise ValueError(
                "set_pixels layer %r unknown" % name)
        if layer["author"] == "human" or layer["locked"]:
            raise ValueError(
                "set_pixels on %s layer %r refused; "
                "human precise edits are never "
                "overwritten" % (layer["author"], name))
        frame_index = op.get("frame")
        if not _is_int(frame_index) \
                or not 0 <= frame_index \
                < len(project["frames"]):
            raise ValueError(
                "set_pixels frame %r outside"
                % (frame_index,))
        pixels = op.get("pixels")
        if not isinstance(pixels, list) or not pixels \
                or len(pixels) > COSPRITE_MAX_PIXELS:
            raise ValueError(
                "set_pixels needs 1..%d pixels"
                % COSPRITE_MAX_PIXELS)
        rows = [list(r) for r in project["frames"]
                [frame_index]["cels"][name]]
        inverse, changed = [], 0
        for pixel in pixels:
            if not isinstance(pixel, (list, tuple)) \
                    or len(pixel) != 3:
                raise ValueError(
                    "pixel %r must be [x, y, char]"
                    % (pixel,))
            x, y, char = pixel
            if not all(_is_int(v) for v in (x, y)) \
                    or not 0 <= x < width \
                    or not 0 <= y < height:
                raise ValueError(
                    "pixel (%r, %r) outside %dx%d"
                    % (x, y, width, height))
            if char != "." and char not in project["palette"]:
                raise ValueError(
                    "pixel char %r not in palette" % (char,))
            if rows[y][x] != char:
                inverse.append([x, y, rows[y][x]])
                rows[y][x] = char
                changed += 1
        project["frames"][frame_index]["cels"][name] = \
            ["".join(r) for r in rows]
        return ({"op": "set_pixels", "layer": name,
                 "frame": frame_index,
                 "pixels": inverse}, changed)

    if kind == "add_frame":
        after = op.get("after")
        if not _is_int(after) \
                or not -1 <= after < len(project["frames"]):
            raise ValueError(
                "add_frame after %r outside" % (after,))
        if len(project["frames"]) >= COSPRITE_MAX_FRAMES:
            raise ValueError("frame budget %d reached"
                             % COSPRITE_MAX_FRAMES)
        source = project["frames"][max(after, 0)]
        duration = op.get("duration_ms",
                          source["duration_ms"])
        if not _duration(duration):
            raise ValueError(
                "add_frame duration_ms outside")
        copy_human = op.get("copy_human") is not False
        cels = {}
        for layer in project["layers"]:
            if layer["author"] == "human" \
                    and not copy_human:
                cels[layer["name"]] = [
                    "." * width for _ in range(height)]
            else:
                cels[layer["name"]] = list(
                    source["cels"][layer["name"]])
        project["frames"].insert(after + 1, {
            "duration_ms": round(float(duration), 3),
            "cels": cels})
        for tag in project["tags"]:
            if tag["from"] > after:
                tag["from"] += 1
            if tag["to"] > after:
                tag["to"] += 1
        changed = sum(
            c != "." for layer in project["layers"]
            if layer["author"] == "agent"
            for r in cels[layer["name"]] for c in r)
        return ({"op": "_remove_frame",
                 "frame": after + 1}, changed)

    if kind == "add_layer":
        name = str(op.get("name") or "").strip()
        if not name or name in by_name:
            raise ValueError(
                "add_layer name %r empty/duplicate" % name)
        if len(project["layers"]) >= COSPRITE_MAX_LAYERS:
            raise ValueError("layer budget %d reached"
                             % COSPRITE_MAX_LAYERS)
        project["layers"].append(
            {"name": name, "author": "agent",
             "locked": False})
        for frame in project["frames"]:
            frame["cels"][name] = [
                "." * width for _ in range(height)]
        return ({"op": "_remove_layer", "name": name}, 0)

    if kind == "set_tag":
        name = str(op.get("tag") or "").strip()
        start, end = op.get("from"), op.get("to")
        if not name:
            raise ValueError("set_tag needs a name")
        if not all(_is_int(v) for v in (start, end)) \
                or not 0 <= start <= end \
                < len(project["frames"]):
            raise ValueError(
                "set_tag range %r..%r outside"
                % (start, end))
        old = next((t for t in project["tags"]
                    if t["name"] == name), None)
        inverse = ({"op": "set_tag", "tag": name,
                    "from": old["from"], "to": old["to"]}
                   if old else
                   {"op": "_remove_tag", "name": name})
        if old:
            old["from"], old["to"] = start, end
        else:
            project["tags"].append(
                {"name": name, "from": start, "to": end})
        return inverse, 0

    frame_index = op.get("frame")
    if not _is_int(frame_index) \
            or not 0 <= frame_index < len(project["frames"]):
        raise ValueError(
            "set_duration frame %r outside"
            % (frame_index,))
    duration = op.get("duration_ms")
    if not _duration(duration):
        raise ValueError("set_duration duration_ms outside")
    old = project["frames"][frame_index]["duration_ms"]
    project["frames"][frame_index]["duration_ms"] = \
        round(float(duration), 3)
    return ({"op": "set_duration", "frame": frame_index,
             "duration_ms": old}, 0)


def _apply_inverse(project, inverse):
    kind = inverse.get("op")
    if kind == "_remove_frame":
        index = inverse["frame"]
        del project["frames"][index]
        for tag in project["tags"]:
            if tag["from"] > index:
                tag["from"] -= 1
            if tag["to"] >= index \
                    and tag["to"] > tag["from"]:
                tag["to"] -= 1
        return
    if kind == "_remove_layer":
        name = inverse["name"]
        project["layers"] = [
            lay for lay in project["layers"]
            if lay["name"] != name]
        for frame in project["frames"]:
            frame["cels"].pop(name, None)
        return
    if kind == "_remove_tag":
        project["tags"] = [
            t for t in project["tags"]
            if t["name"] != inverse["name"]]
        return
    if kind == "set_pixels":
        # Inverse pixels restore agent-layer cells directly.
        index, name = inverse["frame"], inverse["layer"]
        rows = [list(r) for r in
                project["frames"][index]["cels"][name]]
        for x, y, char in inverse["pixels"]:
            rows[y][x] = char
        project["frames"][index]["cels"][name] = \
            ["".join(r) for r in rows]
        return
    _apply(project, inverse)


def cosprite_compile(project, agent_ops, live_review=True):
    """Apply agent writes to a sprite project, journalled.

    *project* is {width, height, palette, layers[{name,
    author, locked}], frames[{duration_ms, cels}], tags};
    *agent_ops* are named set_pixels / add_frame /
    add_layer / set_tag / set_duration writes. Human or
    locked layers refuse writes. Every step records its
    exact inverse; undo/rollback restore the snapshot.
    Nothing is written to a host file or claimed live in
    an editor -- ``live_review`` is the declared flag the
    gate warns on when off."""
    if not isinstance(agent_ops, list) or not agent_ops \
            or len(agent_ops) > COSPRITE_MAX_OPS:
        raise ValueError("agent_ops must list 1..%d writes"
                         % COSPRITE_MAX_OPS)
    before = _normalise_project(project)
    work = copy.deepcopy(before)
    human_before = _human_digest(before)
    human_ink = sum(
        c != "." for lay in before["layers"]
        if lay["author"] == "human"
        for fr in before["frames"]
        for r in fr["cels"][lay["name"]] for c in r)
    journal, changed_total = [], 0
    for i, op in enumerate(agent_ops):
        if not isinstance(op, dict):
            raise ValueError(
                "agent op %d must be a dict" % i)
        name = str(op.get("name") or "").strip() \
            or "%s %d" % (op.get("op"), i + 1)
        pre = _digest(work)
        inverse, changed = _apply(work, op)
        changed_total += changed
        journal.append({
            "step": i + 1, "name": name,
            "op": op.get("op"),
            "changed_pixels": changed,
            "before_sha256": pre,
            "after_sha256": _digest(work),
            "inverse": inverse})
    human_names = [lay["name"] for lay in before["layers"]
                   if lay["author"] == "human"]
    human_preserved = all(
        work["frames"][i]["cels"][name]
        == before["frames"][i]["cels"][name]
        for i in range(len(before["frames"]))
        for name in human_names)
    result = {
        "width": work["width"], "height": work["height"],
        "layer_count": len(work["layers"]),
        "human_layer_count": sum(
            1 for lay in work["layers"]
            if lay["author"] == "human"),
        "frame_count": len(work["frames"]),
        "tag_count": len(work["tags"]),
        "op_count": len(journal),
        "changed_pixels": changed_total,
        "human_ink_pixels": human_ink,
        "changed_ratio": round(
            changed_total / human_ink, 4)
        if human_ink else None,
        "duration_ms_total": round(sum(
            fr["duration_ms"] for fr in work["frames"]), 3),
        "snapshot_sha256": _digest(before),
        "human_sha256": human_before,
        "human_preserved": human_preserved,
        "human_frame_count": len(before["frames"]),
        "live_review": live_review is True,
        "ctrl_z_steps": len(journal),
        "undo_receipt": [
            {"step": j["step"], "action": "undo",
             "name": j["name"]}
            for j in reversed(journal)],
        "journal": journal,
        "project": work,
        "host_written": False,
    }
    result["sha256"] = _digest(
        {k: v for k, v in result.items()})
    return result


def cosprite_undo(compiled, steps=1):
    """Undo the last *steps* journalled agent writes."""
    if not isinstance(compiled, dict) \
            or "journal" not in compiled \
            or "project" not in compiled:
        raise ValueError("not a cosprite_compile result")
    if not _is_int(steps) \
            or not 1 <= steps <= len(compiled["journal"]):
        raise ValueError("steps must be 1..op_count (%d)"
                         % len(compiled["journal"]))
    work = copy.deepcopy(compiled["project"])
    undone = []
    for entry in reversed(compiled["journal"][-steps:]):
        _apply_inverse(work, entry["inverse"])
        undone.append(entry["name"])
    return {"project": work, "undone": undone,
            "remaining_ops":
            len(compiled["journal"]) - steps,
            "snapshot_restored":
            _digest(work)
            == compiled.get("snapshot_sha256"),
            "human_preserved": _human_digest(
                {"layers": work["layers"],
                 "frames": work["frames"][
                     :compiled.get(
                         "human_frame_count",
                         len(work["frames"]))]})
            == compiled.get("human_sha256")}


def cosprite_rollback(compiled):
    """Undo every agent write; snapshot hash must match."""
    if not isinstance(compiled, dict) \
            or not compiled.get("journal"):
        raise ValueError("not a cosprite_compile result")
    result = cosprite_undo(compiled, len(compiled["journal"]))
    if not result["snapshot_restored"]:
        raise ValueError(
            "rollback hash mismatch; refusing a tampered "
            "journal")
    return result


def cosprite_png_bytes(project, agent_ops, **kwargs):
    """Spritesheet strip: frames left to right, layers
    composited in order, integer scale, checkerboard
    where transparent."""
    from PIL import Image, ImageDraw

    req = cosprite_compile(project, agent_ops, **kwargs)
    proj = req["project"]
    width, height = proj["width"], proj["height"]
    count = len(proj["frames"])
    scale = max(1, min(960 // max(1, width * count),
                       440 // max(1, height)))
    img = Image.new("RGB", (960, 540), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    for fi, frame in enumerate(proj["frames"]):
        ox = 40 + fi * (width * scale + 12)
        for y in range(height):
            for x in range(width):
                char = "."
                for layer in proj["layers"]:
                    cell = frame["cels"][layer["name"]][y][x]
                    if cell != ".":
                        char = cell
                if char == ".":
                    colour = (52, 52, 64) if (x + y) % 2 \
                        else (40, 40, 52)
                else:
                    hexv = proj["palette"][char]
                    colour = tuple(
                        int(hexv[i:i + 2], 16)
                        for i in (1, 3, 5))
                draw.rectangle(
                    [ox + x * scale, 40 + y * scale,
                     ox + (x + 1) * scale - 1,
                     40 + (y + 1) * scale - 1],
                    fill=colour)
        draw.text((ox, 48 + height * scale),
                  "f%d %sms" % (fi, frame["duration_ms"]),
                  fill=(180, 180, 195))
    draw.text((40, 505),
              "cosprite: %d ops, %d frames, human "
              "preserved=%s sha %s"
              % (req["op_count"], req["frame_count"],
                 req["human_preserved"],
                 req["sha256"][:16]),
              fill=(180, 180, 195))
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def _raw_findings(d):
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
        add("cosprite-film-undeclared", "error",
            "film name not declared", "declare film {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "mit":
        add("cosprite-licence", "error",
            "licence %r is not the declared MIT"
            % (d.get("licence"),),
            "declare the model licence; the editor host "
            "stays outside")

    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = cosprite_compile(
            d.get("project"), d.get("agent_ops"),
            live_review=d.get("live_review"))
    except (ValueError, TypeError) as exc:
        add("cosprite-invalid-input", "error", str(exc),
            "read the whole project; write only agent "
            "layers with named ops", "human-locked")
        proof = None

    if proof is not None:
        facts = {k: proof[k] for k in (
            "layer_count", "human_layer_count",
            "frame_count", "tag_count", "op_count",
            "changed_pixels", "changed_ratio",
            "human_preserved", "ctrl_z_steps", "sha256")}
        if proof["human_layer_count"] == 0:
            add("cosprite-no-human-layer", "warning",
                "no human layer; this is not cooperative "
                "editing",
                "read the human layers first or call it "
                "agent-only", "read-project")
        ratio = proof["changed_ratio"]
        if ratio is not None and ratio > COSPRITE_RATIO_MAX:
            add("cosprite-agent-dominates", "error",
                "agent changed %.2fx the human ink, over "
                "%.1fx" % (ratio, COSPRITE_RATIO_MAX),
                "the agent is redrawing the sprite, not "
                "assisting", "journalled")
        elif ratio is not None \
                and ratio > COSPRITE_RATIO_WARN:
            add("cosprite-agent-heavy", "warning",
                "agent changed %.2fx the human ink" % ratio,
                "check the writes do not swamp the human "
                "work", "journalled")
        if not proof["live_review"]:
            add("cosprite-no-live-review", "warning",
                "live review off; writes will not show in "
                "the open editor for undo review",
                "enable live review or review the journal "
                "before saving", "live-export")
        if proof["op_count"] > 50:
            add("cosprite-many-ops", "warning",
                "%d journalled ops in one batch"
                % proof["op_count"],
                "split batches so undo review stays "
                "readable", "journalled")
        if not proof["human_preserved"]:
            add("cosprite-human-modified", "error",
                "human layers changed by the writes",
                "ship cosprite_compile(...) verbatim",
                "human-locked")
        if complete:
            if rendered != proof:
                add("cosprite-rendered-mismatch", "error",
                    "rendered journal differs from "
                    "cosprite_compile output",
                    "ship cosprite_compile(...) verbatim",
                    "journalled")
            else:
                verified = True

    status = d.get("status", "completed")
    if status not in COSPRITE_STATUSES:
        add("cosprite-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "undoable")
    elif status == "failed":
        add("cosprite-output-failed", "error",
            "sprite edit marked failed",
            "roll back the journal; do not ship",
            "undoable")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    final = []
    known = {f["code"] for f in raw}
    accepted_codes = set()
    for entry in accepted or []:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            final.append({
                "code": "cosprite-accept-no-reason",
                "severity": "error",
                "message": "accepted finding without a "
                           "reason",
                "hint": "give a reason for every waiver",
                "guarantee": "accepted"})
            continue
        code = entry.get("code")
        if code not in known:
            final.append({
                "code": "cosprite-accept-unknown-code",
                "severity": "error",
                "message": "accepted unknown code %r" % (code,),
                "hint": "waive only findings that exist",
                "guarantee": "accepted"})
            continue
        accepted_codes.add(code)
    waived = sorted(accepted_codes)
    final.extend(f for f in raw
                 if f["code"] not in accepted_codes)
    return final, waived


def _evaluate(d):
    raw, complete, verified, facts = _raw_findings(d)
    accepted = d.get("accepted")
    accepted = accepted if isinstance(accepted, list) else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(d):
    if not isinstance(d, dict):
        raise ValueError("cosprite bundle must be a dict")
    return {"film": d.get("film"),
            "licence": d.get("licence"),
            "project": d.get("project"),
            "agent_ops": d.get("agent_ops"),
            "live_review": True
            if d.get("live_review") is None
            else d.get("live_review"),
            "rendered": d.get("rendered"),
            "status": d.get("status", "completed"),
            "accepted": d.get("accepted") or []}


def cosprite_plan(d):
    """Plan the cooperative sprite journal gate. ``d`` is
    {"film": {"name"}, "licence", "project", "agent_ops",
    "live_review", "rendered": <cosprite_compile output>,
    "status", "accepted": [...]}. Ready needs zero errors
    AND completeness AND verification."""
    normalised = _normalise(d)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "cosprite", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "cosprite_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "cosprite_verified": verified,
        "facts": facts})
    return normalised


def cosprite_check(plan):
    """Validate a :func:`cosprite_plan` dict; findings are
    re-derived, never trusted from the plan."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "cosprite":
        raise ValueError("not a cosprite_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "cosprite_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "cosprite_verified": verified,
            "facts": facts,
            "coverage": cosprite_coverage()}


def cosprite_report(plan):
    """Gate result + per-code counts for one job."""
    result = cosprite_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = cosprite_text(plan)
    return result


def cosprite_text(plan):
    """One-line summary + one line per finding."""
    result = cosprite_check(plan)
    lines = ["cosprite: %d error(s), %d warning(s), "
             "cosprite_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["cosprite_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def cosprite_coverage():
    """The six cosprite guarantees, all enforced, plus
    honest pipeline coverage: the Pen reads the whole
    project, journals every agent write with its inverse,
    proves human layers untouched and renders the
    spritesheet itself; the editor host stays outside and
    no host file is written or claimed."""
    return {"total": len(COSPRITE_GUARANTEES),
            "enforced": len(COSPRITE_GUARANTEES),
            "guarantees": [g[0] for g in COSPRITE_GUARANTEES],
            "pipeline": [
                {"stage": "declared", "status": "covered",
                 "note": "film, licence"},
                {"stage": "read-project",
                 "status": "covered",
                 "note": "palette/layers/frames/tags"},
                {"stage": "human-locked",
                 "status": "covered",
                 "note": "human sha before/after"},
                {"stage": "journalled", "status": "covered",
                 "note": "named steps, sha chain"},
                {"stage": "undoable", "status": "covered",
                 "note": "inverses, rollback hash"},
                {"stage": "live-export",
                 "status": "covered",
                 "note": "spritesheet, live flag"}]}


def _handler(payload):
    """حزمة كاملة، أو {film, licence, project,
    agent_ops, ...} فيُجمّع هنا (mode: "measure")؛
    بلا مخرج وبلا عمليات تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("cosprite needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("project") \
                or not bundle.get("agent_ops"):
            raise ValueError(
                "cosprite needs rendered, or project + "
                "agent_ops")
        bundle["rendered"] = cosprite_compile(
            bundle["project"], bundle["agent_ops"],
            live_review=bundle.get("live_review", True))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = cosprite_report(cosprite_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة سجل كتابة حية تعاونية للسبرايت: مشروع "
        "طبقات وإطارات ووسوم يُقرأ كاملًا وطبقات "
        "الإنسان والمقفلة لا تُكتب وكل عملية وكيل "
        "مسمّاة في سجل بمعكوسها الدقيق وهاش قبل/بعد "
        "وتراجع واسترجاع لقطة وورقة سبرايت — تحكم "
        "على الكتابة المشتركة قبل الشحن",
        "film{name}, licence, project{width,height,"
        "palette,layers,frames,tags}, agent_ops[], "
        "live_review?, rendered? | project + "
        "agent_ops, accepted?"),
}
