"""
بوابة قص رسمة معتمدة إلى أجزاء ووضعها
(film.partpose).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``partpose`` في القلم الحي (blob 8f178fa7،
sha256 dfe91608): أفكار سير عمل مدروسة 2026-12-13
من Limberpix/frames (MIT كما دوّنها القلم من تذييل
README والقوائم، عقد فقط؛ مهارات وكيل لتحريك فن
البكسل: تحريك مخلوق جانبي من رسمة معتمدة واحدة
بقصها إلى أجزاء على حوافها نفسها ووضع الأجزاء في
خمول وحركة وهجوم؛ وفحص مصاحب يجد ما تفقده ورقة
السبرايت بين الإطارات تغطيه هنا بوابة keeplist
أصلًا). لا كود ولا نص مهارة ولا عينة ولا رسم
منسوخ عدا بيانات الإثبات الاصطناعية نفسها التي هي
العقد. البوابة تقص الشبكة المعتمدة فعلًا إلى أجزاء
مسماة، وتثبت أن الأجزاء تقسم البكسلات المعتمة
تمامًا، وتضع كل جزء بتحويلات صحيحة في الحركات
الثلاث، وتركّب كل إطار، وتقيس الدرزات والتداخل
وغرس القدم وإغلاق الحلقة ومدى الهجوم من البكسلات
المركبة نفسها. حقل رخصة الكود في حزمة القلم
(``licence`` قاموس) يُحمل هنا باسم ``pose_licence``
لأن ``licence`` في نمط الوردة هو عقد النقل نفسه؛
تصدير JSON بصيغة حزمة القلم يعيد التسمية، ولا
تتغير أي بصمة إثبات.

الفرق عن القدرات القريبة (تحقّق من
capabilities.json: لا مكافئ مسجّل): ``film.keeplist``
تحكم ما تفقده ورقة السبرايت بين الإطارات؛
و``film.cosprite`` و``film.sprite_manifest``
دفاتر وبيانات سبرايت؛ و``film.layerrig`` تجهّز
رسمة طبقات 2.5D؛ و``film.toonpose`` وضعيات كرتون؛
partpose تقص رسمة معتمدة واحدة إلى أجزاء على
حوافها وتضعها في خمول وحركة وهجوم مع قياس الدرزات
والغرس والمدى من البكسلات المركبة.

- :func:`partpose_cut` قص الشبكة إلى أجزاء مسماة.
- :func:`partpose_frames` تركيب إطارات كل حركة.
- :func:`partpose_measure` قياسات القص والوضع.
- :func:`partpose_project_text` مشروع JSON القانوني.
- :func:`partpose_png_bytes` ورقة الوضعيات الحقيقية.
- :func:`partpose_outputs` المخرجات وبصماتها.
- :func:`partpose_compile` تجميع العقد وحكمه.
- :func:`partpose_manifest_text` بيان العقد.
- :func:`partpose_export_json_text` تصدير JSON.
- :func:`partpose_export_csv_text` تصدير CSV.
- :func:`partpose_demo_bundle` حزمة العرض الواقعية.
البوابة ``partpose_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, stem,
approved, grid, parts, part_names, palette, pivots,
leg_parts, head_part, ground_y, actions, ceilings,
scale, renderer, pose_licence, account, telemetry,
api_key, remote_asset, measures, outputs,
compile_hash, rendered, status, accepted} بتسع
ضمانات. الإعفاءات بكود دقيق + سبب. الفحص مربوط
بمصنع ``gate_check_fn`` المشترك، ومساعدا العدد
والبصمة مربوطان بالمشترك. تحذير واحد خاص
بالوردة: سقف تداخل معلن أكبر من صفر يترك أجزاء
تدفن بعضها فتحذّر (القلم لا تحذير عنده؛ موثّق،
ولا يغيّر حقائق الإثبات الجيدة/السيئة).

حد صريح: مضيف Limberpix/frames (MIT كما دوّنها
القلم، عقد فقط) ومهاراته وعيناته ورسمه تبقى
خارجًا؛ البوابة تقص وتضع وتحكم هنا محليًا فقط،
ولا يُدّعى أن المضيف شُغّل.
"""
import csv
import io
import json

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import \
    gate_num_finite_named as _gate_num_finite_named
from .gate_report import gate_hash as _gate_hash

CAPABILITY = "film.partpose"

PARTPOSE_GUARANTEES = (
    ("approved", "one approved drawing is the source: a "
     "symbol grid plus palette, declared approved before "
     "any cut; an unapproved or undeclared drawing blocks"),
    ("cut", "named parts cut along the drawing's own "
     "edges partition the opaque pixels exactly — every "
     "opaque pixel in exactly one part, no part pixel on "
     "transparency, each part 4-connected, and seam edges "
     "between parts mostly follow colour changes"),
    ("pose", "idle, move and attack actions pose the "
     "parts with integer dx/dy, optional flip and quarter "
     "turns about a declared pivot; unknown parts or "
     "fractional transforms block, and every frame really "
     "composites"),
    ("motion", "part centroid steps between consecutive "
     "frames (and across the idle/move loop seam) stay "
     "under a ceiling, so no part teleports"),
    ("ground", "leg parts stay planted: the lowest leg "
     "pixel sits on the declared ground line in every "
     "frame of every action"),
    ("attack", "the attack really reaches: the head "
     "part's leading edge extends past its approved "
     "position by at least a declared floor"),
    ("licence", "contract MIT; no code, skill text or "
     "art bundled or copied"),
    ("local", "cutting, posing and checks run locally; "
     "no account, telemetry or hosted generator"),
    ("ship", "sheet and project shipped verbatim and "
     "hashed; re-render is byte-identical, and posed "
     "frames keep the approved palette — no new colours, "
     "no lost pixels beyond a declared overlap ceiling"))
PARTPOSE_STATUSES = ("completed", "failed")
PARTPOSE_LOCAL = ("local", "mock", "living-pen",
                  "partpose-local", "browser-local")
PARTPOSE_ACTIONS = ("idle", "move", "attack")
_LOOP_ACTIONS = ("idle", "move")

_partpose_num = _gate_num_finite_named
_partpose_hash = _gate_hash


def _grid(bundle):
    grid = bundle.get("grid") or []
    parts = bundle.get("parts") or []
    palette = bundle.get("palette") or {}
    if not grid or not parts:
        raise ValueError("grid and parts must be declared")
    if len(grid) != len(parts):
        raise ValueError("parts map %d rows, grid %d rows"
                         % (len(parts), len(grid)))
    width = len(grid[0])
    if width < 4 or len(grid) < 4:
        raise ValueError("approved drawing too small")
    for y, (grow, prow) in enumerate(zip(grid, parts)):
        if len(grow) != width or len(prow) != width:
            raise ValueError("row %d width differs" % y)
        for sym in grow:
            if sym != "." and sym not in palette:
                raise ValueError(
                    "grid symbol %r not in palette" % sym)
    return grid, parts, palette, width, len(grid)


def partpose_cut(bundle):
    """قص الشبكة المعتمدة إلى أجزاء مسماة.

    يعيد {جزء: [(x, y, رمز)، ...]} وإحصاءات القص؛
    يرفع ما لم تقسم الأجزاء البكسلات المعتمة تمامًا.
    """
    grid, parts, _pal, width, height = _grid(bundle)
    names = bundle.get("part_names") or {}
    cut, opaque = {}, 0
    for y in range(height):
        for x in range(width):
            sym, part = grid[y][x], parts[y][x]
            if sym == ".":
                if part != ".":
                    raise ValueError(
                        "part %r claims transparent pixel "
                        "(%d,%d)" % (part, x, y))
                continue
            opaque += 1
            if part == ".":
                raise ValueError(
                    "opaque pixel (%d,%d) in no part"
                    % (x, y))
            cut.setdefault(part, []).append((x, y, sym))
    if len(cut) < 3:
        raise ValueError("cut needs >=3 parts, got %d"
                         % len(cut))
    for part in sorted(cut):
        if part not in names:
            raise ValueError("part %r has no name" % part)
        cells = {(x, y) for x, y, _s in cut[part]}
        seen, stack = set(), [next(iter(cells))]
        while stack:
            cell = stack.pop()
            if cell in seen:
                continue
            seen.add(cell)
            cx, cy = cell
            stack.extend(
                n for n in ((cx + 1, cy), (cx - 1, cy),
                            (cx, cy + 1), (cx, cy - 1))
                if n in cells)
        if seen != cells:
            raise ValueError(
                "part %r (%s) is not 4-connected: %d of "
                "%d pixels reachable"
                % (part, names[part], len(seen),
                   len(cells)))
    seam_edges = seam_colour = 0
    for y in range(height):
        for x in range(width):
            for nx, ny in ((x + 1, y), (x, y + 1)):
                if nx >= width or ny >= height:
                    continue
                a, b = parts[y][x], parts[ny][nx]
                if a != "." and b != "." and a != b:
                    seam_edges += 1
                    if grid[y][x] != grid[ny][nx]:
                        seam_colour += 1
    stats = {"parts": len(cut), "opaque": opaque,
             "seam_edges": seam_edges,
             "seam_colour_changes": seam_colour,
             "width": width, "height": height}
    return cut, stats


def _transform(cells, spec, pivot):
    dx = spec.get("dx", 0)
    dy = spec.get("dy", 0)
    rot = spec.get("rot", 0)
    flip = bool(spec.get("flip"))
    for value, what in ((dx, "dx"), (dy, "dy"),
                        (rot, "rot")):
        if not isinstance(value, int) \
                or isinstance(value, bool):
            raise ValueError("%s %r is not an integer"
                             % (what, value))
    if rot not in (0, 90, 180, 270):
        raise ValueError("rot %r is not a quarter turn"
                         % rot)
    xs = [c[0] for c in cells]
    lo, hi = min(xs), max(xs)
    px, py = pivot
    out = []
    for x, y, sym in cells:
        if flip:
            x = lo + hi - x
        for _ in range(rot // 90):
            x, y = px - (y - py), py + (x - px)
        out.append((x + dx, y + dy, sym))
    return out


def partpose_frames(bundle):
    """تركيب كل إطار حركة من الأجزاء المقصوصة.

    يعيد ({حركة: [{(x,y): رمز}, ...]}، إحصاءات).
    """
    cut, cut_stats = partpose_cut(bundle)
    actions = bundle.get("actions") or {}
    for name in PARTPOSE_ACTIONS:
        if name not in actions:
            raise ValueError("action %r missing" % name)
    extra = sorted(set(actions) - set(PARTPOSE_ACTIONS))
    if extra:
        raise ValueError("unknown action(s) %s" % extra)
    pivots = bundle.get("pivots") or {}
    width, height = cut_stats["width"], cut_stats["height"]
    frames, centroids = {}, {}
    max_overlap = max_outside = 0
    colours = set()
    for name in PARTPOSE_ACTIONS:
        poses = actions[name]
        if len(poses) < 3:
            raise ValueError(
                "action %r needs >=3 frames" % name)
        frames[name], centroids[name] = [], []
        for pose in poses:
            unknown = sorted(set(pose) - set(cut))
            if unknown:
                raise ValueError(
                    "pose names unknown part(s) %s"
                    % unknown)
            frame, counts, cents = {}, {}, {}
            for part in sorted(cut):
                cells = _transform(
                    cut[part], pose.get(part) or {},
                    pivots.get(part) or (0, 0))
                cents[part] = (
                    sum(c[0] for c in cells) / len(cells),
                    sum(c[1] for c in cells) / len(cells))
                for x, y, sym in cells:
                    colours.add(sym)
                    if not (0 <= x < width
                            and 0 <= y < height):
                        max_outside += 1
                        continue
                    counts[(x, y)] = counts.get((x, y), 0) + 1
                    frame[(x, y)] = sym
            max_overlap = max(
                max_overlap,
                sum(1 for v in counts.values() if v > 1))
            frames[name].append(frame)
            centroids[name].append(cents)
    max_step = 0.0
    for name in PARTPOSE_ACTIONS:
        cents = centroids[name]
        pairs = list(zip(cents, cents[1:]))
        if name in _LOOP_ACTIONS:
            pairs.append((cents[-1], cents[0]))
        for before, after in pairs:
            for part in before:
                step = (abs(after[part][0] - before[part][0])
                        + abs(after[part][1]
                              - before[part][1]))
                max_step = max(max_step, step)
    legs = bundle.get("leg_parts") or []
    if not legs:
        raise ValueError("leg_parts must be declared")
    ground = bundle.get("ground_y")
    max_lift = 0
    for name in PARTPOSE_ACTIONS:
        for pose in actions[name]:
            bottom = None
            for part in legs:
                if part not in cut:
                    raise ValueError(
                        "leg part %r not in cut" % part)
                cells = _transform(
                    cut[part], pose.get(part) or {},
                    pivots.get(part) or (0, 0))
                low = max(c[1] for c in cells)
                bottom = low if bottom is None \
                    else max(bottom, low)
            if ground is not None:
                max_lift = max(max_lift,
                               abs(bottom - ground))
    head = bundle.get("head_part")
    if head not in cut:
        raise ValueError("head_part %r not in cut" % head)
    base_right = max(c[0] for c in cut[head])
    attack_right = base_right
    for pose in actions["attack"]:
        cells = _transform(cut[head], pose.get(head) or {},
                           pivots.get(head) or (0, 0))
        attack_right = max(attack_right,
                           max(c[0] for c in cells))
    stats = dict(cut_stats)
    stats.update({
        "frames": sum(len(frames[n])
                      for n in PARTPOSE_ACTIONS),
        "max_overlap": max_overlap,
        "max_outside": max_outside,
        "max_part_step": round(max_step, 3),
        "max_foot_lift": max_lift,
        "attack_reach": attack_right - base_right,
        "colours_used": len(colours)})
    return frames, stats


def partpose_measure(bundle):
    """قياسات القص والوضع المعادة من التركيب نفسه."""
    _frames, stats = partpose_frames(bundle)
    scale = int(bundle.get("scale") or 0)
    stats["scale"] = scale
    cols = max(len(bundle["actions"][n])
               for n in PARTPOSE_ACTIONS)
    stats["render_w"] = stats["width"] * cols * scale
    stats["render_h"] = (stats["height"]
                         * len(PARTPOSE_ACTIONS) * scale)
    return stats


def partpose_project_text(bundle):
    """مشروع JSON القانوني: رسمة وقص ووضعيات."""
    body = {key: bundle.get(key) for key in (
        "title", "grid", "parts", "part_names", "palette",
        "pivots", "leg_parts", "head_part", "ground_y",
        "actions")}
    return json.dumps(body, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def partpose_png_bytes(bundle):
    """ورقة الوضعيات الحقيقية: صف لكل حركة،
    إطار لكل وضعية، بمقياس أقرب جار صحيح."""
    from PIL import Image
    frames, stats = partpose_frames(bundle)
    palette = bundle["palette"]
    width, height = stats["width"], stats["height"]
    cols = max(len(frames[n]) for n in PARTPOSE_ACTIONS)
    img = Image.new("RGBA", (width * cols,
                             height * len(PARTPOSE_ACTIONS)))
    px = img.load()
    for row, name in enumerate(PARTPOSE_ACTIONS):
        for col, frame in enumerate(frames[name]):
            for (x, y), sym in frame.items():
                c = list(palette[sym])
                px[col * width + x, row * height + y] = \
                    tuple(c + [255] * (4 - len(c)))
    scale = int(bundle.get("scale") or 1)
    if scale > 1:
        img = img.resize((img.width * scale,
                          img.height * scale),
                         Image.NEAREST)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def partpose_outputs(bundle):
    """ورقة + مشروع، بصمات معادة من البايتات
    والنص الحقيقيين."""
    stem = bundle.get("stem") or "project"
    return {
        "sheet": {"file": stem + "_sheet.png",
                  "hash": _partpose_hash(
                      partpose_png_bytes(bundle).hex())},
        "project": {"file": stem + "_project.json",
                    "hash": _partpose_hash(
                        partpose_project_text(bundle))}}


def partpose_compile(title, bundle):
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    m = partpose_measure(bundle)
    body = {"title": title, "parts": m["parts"],
            "frames": m["frames"], "opaque": m["opaque"],
            "attack_reach": m["attack_reach"],
            "outputs": {k: v["file"] for k, v in
                        partpose_outputs(bundle).items()}}
    body["compile_hash"] = _partpose_hash(body)
    return body


def _partpose_compile_bundle(b):
    return partpose_compile(b.get("title"), b)


def partpose_manifest_text(bundle):
    compiled = _partpose_compile_bundle(bundle)
    outputs = partpose_outputs(bundle)
    lines = ["partpose %s" % compiled["title"],
             "parts %d frames %d opaque %d reach %d"
             % (compiled["parts"], compiled["frames"],
                compiled["opaque"],
                compiled["attack_reach"]),
             "sheet %s %s" % (outputs["sheet"]["file"],
                              outputs["sheet"]["hash"]),
             "project %s %s" % (outputs["project"]["file"],
                                outputs["project"]["hash"]),
             "compile %s" % compiled["compile_hash"]]
    return "\n".join(lines) + "\n"


def partpose_export_json_text(bundle):
    return json.dumps(bundle, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def partpose_export_csv_text(bundle):
    m = partpose_measure(bundle)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["measure", "value"])
    for key in sorted(m):
        writer.writerow([key, m[key]])
    return buf.getvalue()


def _partpose_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("partpose-invalid-input", "error",
            "partpose bundle must be a dict",
            "declare a partpose bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("partpose-board-undeclared", "error",
            "partpose name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("partpose-licence", "error",
            "licence %r is not contract-only "
            "(Limberpix/frames, MIT as Pen documented "
            "2026-12-13; cut one approved drawing into "
            "parts and pose them; house pattern "
            "contract-only, host skills/samples/art "
            "outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied",
            "licence")
    if not d.get("approved"):
        add("partpose-approved", "error",
            "drawing not declared approved; cut only "
            "from an approved drawing",
            "approve the drawing before any cut",
            "approved")
    try:
        m = partpose_measure(d)
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        add("partpose-cut", "error",
            "drawing does not cut/pose: %s" % exc,
            "declare a drawing the cut can partition",
            "cut")
        return findings, isinstance(d.get("rendered"), dict), \
            False, {}
    declared = d.get("measures") or {}
    for key in ("parts", "opaque", "seam_edges",
                "seam_colour_changes", "width", "height",
                "frames", "max_overlap", "max_outside",
                "max_part_step", "max_foot_lift",
                "attack_reach", "colours_used", "scale",
                "render_w", "render_h"):
        if declared.get(key) != m[key]:
            add("partpose-cut", "error",
                "measures declare %s=%r, compiler "
                "measures %r" % (key, declared.get(key),
                                 m[key]),
                "ship the recomputed measures", "cut")
    ceilings = d.get("ceilings") or {}
    ratio = (m["seam_colour_changes"] / m["seam_edges"]
             if m["seam_edges"] else 0)
    floor = ceilings.get("min_seam_colour_ratio")
    if floor is None or ratio < float(floor):
        add("partpose-cut", "error",
            "seams follow colour changes %.3f, floor "
            "%r; cut along the drawing's own edges"
            % (ratio, floor),
            "cut along colour edges", "cut")
    cap = ceilings.get("max_overlap")
    if cap is None or m["max_overlap"] > int(cap):
        add("partpose-ship", "error",
            "posed frames overlap %d pixels, ceiling "
            "%r; parts bury each other"
            % (m["max_overlap"], cap),
            "pose parts without burying each other",
            "ship")
    elif int(cap) > 0:
        add("partpose-loose-overlap", "warning",
            "overlap ceiling %s lets parts bury each "
            "other; a tight cut poses clean" % (cap,),
            "declare a zero overlap ceiling or accept "
            "the buried pixels", "ship")
    if m["max_outside"]:
        add("partpose-pose", "error",
            "%d part pixels pose outside the canvas"
            % m["max_outside"],
            "keep every posed part on canvas", "pose")
    step_cap = ceilings.get("max_part_step")
    if step_cap is None \
            or m["max_part_step"] > float(step_cap):
        add("partpose-motion", "error",
            "part step %.3f cells, ceiling %r; a part "
            "teleports between frames"
            % (m["max_part_step"], step_cap),
            "step parts smoothly frame to frame",
            "motion")
    if m["max_foot_lift"]:
        add("partpose-ground", "error",
            "feet leave the ground line by %d pixels"
            % m["max_foot_lift"],
            "plant leg parts on the ground line",
            "ground")
    reach_floor = ceilings.get("min_attack_reach")
    if reach_floor is None \
            or m["attack_reach"] < int(reach_floor):
        add("partpose-attack", "error",
            "attack reach %d cells, floor %r; the "
            "attack does not reach"
            % (m["attack_reach"], reach_floor),
            "lunge the head part past its approved edge",
            "attack")
    if m["scale"] < 1 or d.get("scale") != m["scale"]:
        add("partpose-pose", "error",
            "scale %r; integer nearest scale only"
            % d.get("scale"),
            "scale by a whole number", "pose")
    try:
        if partpose_png_bytes(d) != partpose_png_bytes(d):
            add("partpose-ship", "error",
                "re-render differs; same cut and poses "
                "must give same pixels",
                "make the sheet render deterministic",
                "ship")
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        add("partpose-ship", "error",
            "sheet does not re-render: %s" % exc,
            "render the sheet locally", "ship")
    pose_licence = d.get("pose_licence") or {}
    if pose_licence.get("code") != "MIT":
        add("partpose-licence", "error",
            "pose licence %r; contract is MIT"
            % (pose_licence,),
            "declare the MIT contract", "licence")
    if pose_licence.get("assets_bundled"):
        add("partpose-licence", "error",
            "code/art assets bundled; the gate carries "
            "the contract, not the drawing",
            "bundle no code, skill text or art",
            "licence")
    try:
        outputs = partpose_outputs(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("partpose-invalid-input", "error", str(exc),
            "declare a bundle outputs can hold", "ship")
        outputs = {}
    declared_out = d.get("outputs") or {}
    for kind in ("sheet", "project"):
        got = declared_out.get(kind) or {}
        want = outputs.get(kind) or {}
        if got.get("file") != want.get("file"):
            add("partpose-ship", "error",
                "%s output %r, gate writes %r"
                % (kind, got.get("file"), want.get("file")),
                "write sheet + project", "ship")
        elif got.get("hash") != want.get("hash"):
            add("partpose-ship", "error",
                "%s hash does not recompute from the "
                "real bytes" % kind,
                "ship the recomputed output hashes", "ship")
    if d.get("renderer") not in PARTPOSE_LOCAL:
        add("partpose-local", "error",
            "renderer %r is not local" % d.get("renderer"),
            "cut and pose locally", "local")
    for key in ("account", "telemetry", "api_key",
                "remote_asset"):
        if d.get(key):
            add("partpose-local", "error",
                "%s %r declared; local means local"
                % (key, d.get(key)),
                "drop account, telemetry and remote assets",
                "local")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _partpose_compile_bundle(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("partpose-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold", "ship")
        compiled = None
    if compiled is not None:
        facts = {"parts": compiled["parts"],
                 "frames": compiled["frames"],
                 "opaque": compiled["opaque"],
                 "attack_reach": compiled["attack_reach"],
                 "compile_hash": compiled["compile_hash"],
                 "partpose_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("partpose-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["partpose_ready"] = False
        if complete:
            if rendered != compiled:
                add("partpose-rendered-mismatch", "error",
                    "rendered partpose compile differs "
                    "from partpose_compile output",
                    "ship partpose_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in PARTPOSE_STATUSES:
        add("partpose-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("partpose-output-failed", "error",
            "partpose marked failed",
            "recompile the cut; do not ship", "ship")
    return findings, complete, verified, facts


def _partpose_evaluate(d):
    raw, complete, verified, facts = \
        _partpose_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "partpose-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "partpose-accept-unknown-code",
                 "severity": "error",
                 "message": "accepted unknown code %r"
                            % (entry.get("code"),),
                 "hint": "waive only findings that exist",
                 "guarantee": "accepted"})
            continue
        waived.add(entry["code"])
    final = extra + [f for f in raw
                     if f["code"] not in waived]
    return final, sorted(waived), complete, verified, facts


def _partpose_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("partpose bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "stem",
            "approved", "grid", "parts", "part_names",
            "palette", "pivots", "leg_parts",
            "head_part", "ground_y", "actions",
            "ceilings", "scale", "renderer",
            "pose_licence", "account", "telemetry",
            "api_key", "remote_asset", "measures",
            "outputs", "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def partpose_plan(d):
    """تخطّط بوابة partpose: board/licence/title/
    stem/approved/grid/parts/part_names/palette/
    pivots/leg_parts/head_part/ground_y/actions/
    ceilings/scale/renderer/pose_licence + rendered/
    status/accepted. الجاهزية تحتاج صفر أخطاء
    واكتمالًا وتحققًا."""
    return _gate_plan("partpose", _partpose_normalise,
                      _partpose_evaluate, d)


partpose_check = _gate_check_fn(
    "partpose", "a", _partpose_evaluate,
    "partpose_coverage",
    doc="تتحقق من قاموس :func:`partpose_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


partpose_report = _gate_report_fn(
    "partpose", partpose_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def partpose_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    partpose الخاصة (الكود ثم الشدة بين قوسين)."""
    result = partpose_check(plan)
    lines = ["partpose: %d error(s), %d warning(s), "
             "partpose_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["partpose_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"],
                                     f["severity"],
                                     f["message"]))
    return "\n".join(lines)


def partpose_coverage():
    """ضمانات partpose التسع، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد الحساب
    بنفسها (رسمة معتمدة واحدة مصدرًا بشبكة رموز
    ولوحة معلنة معتمدة قبل أي قص وغير المعتمدة
    تحظر، أجزاء مسماة تقص على حواف الرسمة نفسها
    وتقسم البكسلات المعتمة تمامًا وكل بكسل معتم
    في جزء واحد بالضبط ولا بكسل جزء على شفافية
    وكل جزء متصل رباعيًا ودرزات الأجزاء تتبع
    تغيرات اللون غالبًا، خمول وحركة وهجوم تضع
    الأجزاء بإزاحات صحيحة وقلب اختياري وأرباع
    دورات حول محور معلن وأجزاء مجهولة أو تحويلات
    كسرية تحظر وكل إطار يركّب فعلًا، خطوات مراكز
    الأجزاء بين الإطارات المتتالية وعبر درزة حلقة
    الخمول والحركة تحت سقف فلا جزء ينتقل فجأة،
    أجزاء الساق مغروسة وأدنى بكسل ساق على خط
    الأرض المعلن في كل إطار من كل حركة، الهجوم
    يصل فعلًا وحافة جزء الرأس الأمامية تتجاوز
    موضعه المعتمد بأرضية معلنة على الأقل، عقد
    MIT ولا كود ولا نص مهارة ولا رسم مدمج أو
    منسوخ، قص ووضع وفحوص محليًا وبلا حساب ولا
    قياس ولا مولّد مستضاف)؛ مهارات المضيف
    وعيناته ورسمه (Limberpix/frames، MIT كما
    دوّنها القلم، عقد فقط) تبقى خارجًا."""
    return _gate_coverage(PARTPOSE_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in PARTPOSE_GUARANTEES])


def _handler(payload):
    """حكم film.partpose على حزمة معلنة.

    بحمولة فيها title وgrid بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")؛ حزمة
    داخل مفتاح bundle تُفك أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("partpose needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("grid") is None:
            raise ValueError(
                "partpose needs rendered, or title+grid")
        bundle["rendered"] = _partpose_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = partpose_report(partpose_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة قص رسمة معتمدة واحدة إلى أجزاء ووضعها: رسمة معتمدة واحدة مصدرًا بشبكة رموز ولوحة معلنة معتمدة قبل أي قص وغير المعتمدة تحظر، وأجزاء مسماة تقص على حواف الرسمة نفسها وتقسم البكسلات المعتمة تمامًا وكل جزء متصل رباعيًا ودرزات الأجزاء تتبع تغيرات اللون غالبًا، وخمول وحركة وهجوم تضع الأجزاء بإزاحات صحيحة وقلب اختياري وأرباع دورات حول محور معلن وكل إطار يركّب فعلًا، وخطوات مراكز الأجزاء بين الإطارات وعبر درزة الحلقة تحت سقف فلا جزء ينتقل فجأة، وأجزاء الساق مغروسة على خط الأرض المعلن في كل إطار، والهجوم يصل فعلًا وحافة الرأس تتجاوز موضعه المعتمد بأرضية معلنة، وعقد MIT ولا كود ولا نص مهارة ولا رسم مدمج أو منسوخ، وقص ووضع وفحوص محليًا وبلا حساب ولا قياس عن بُعد ولا مولّد مستضاف، والورقة والمشروع يُشحنان حرفيًا مبصومين وإعادة التصيير مطابقة بايتًا ولوحة الألوان المعتمدة محفوظة وورقة وضعيات PNG وبيان وتصدير JSON وCSV قبل الشحن (partpose approved cut pose motion ground attack idle move seam overlap foot plant reach sprite)',
        'board{name}, licence, title, stem, approved, grid, parts, part_names, palette, pivots, leg_parts, head_part, ground_y, actions, ceilings, scale, renderer, pose_licence, account, telemetry, api_key, remote_asset, measures, outputs, compile_hash, rendered? | title+grid, accepted?'),
}


def partpose_demo_bundle():
    # قط ميناء جانبي معتمد، مقصوص ذيلًا وجناحًا
    # وجسمًا ورأسًا وساقين؛ الخمول يتنفس والحركة
    # تؤرجح الساقين والهجوم يندفع بالرأس.
    width, height = 20, 14
    grid = [["."] * width for _ in range(height)]
    parts = [["."] * width for _ in range(height)]

    def paint(part, sym, x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                grid[y][x] = sym
                parts[y][x] = part

    paint("t", "T", 1, 4, 3, 5)        # tail
    paint("t", "T", 1, 3, 1, 3)
    paint("w", "W", 6, 2, 10, 4)       # wing
    paint("b", "B", 4, 5, 11, 9)       # body
    paint("h", "H", 12, 3, 15, 6)      # head
    paint("h", "H", 16, 5, 16, 5)      # snout
    paint("h", "H", 12, 2, 12, 2)      # ear
    grid[4][14] = "K"                  # eye, same part
    paint("f", "L", 10, 10, 11, 12)    # front leg
    paint("k", "L", 5, 10, 6, 12)      # back leg
    bundle = {
        "board": {"name": "partpose-harbour-cat-demo"},
        "licence": "contract-only",
        "title": "partpose-harbour-cat-demo",
        "stem": "partpose/harbour-cat",
        "approved": True,
        "grid": ["".join(r) for r in grid],
        "parts": ["".join(r) for r in parts],
        "part_names": {"t": "tail", "w": "wing",
                       "b": "body", "h": "head",
                       "f": "front-leg", "k": "back-leg"},
        "palette": {"T": [232, 126, 44, 255],
                    "W": [52, 96, 140, 255],
                    "B": [154, 44, 58, 255],
                    "H": [246, 238, 220, 255],
                    "K": [36, 30, 26, 255],
                    "L": [90, 60, 40, 255]},
        "pivots": {"t": [3, 5], "w": [6, 4], "b": [7, 9],
                   "h": [12, 6], "f": [10, 10],
                   "k": [5, 10]},
        "leg_parts": ["f", "k"], "head_part": "h",
        "ground_y": 12,
        "actions": {
            "idle": [{},
                     {"w": {"dy": -1}, "t": {"dy": -1}},
                     {"w": {"dy": -1}, "h": {"dy": -1}},
                     {"t": {"dy": -1}}],
            "move": [{"f": {"dx": 1}, "k": {"dx": -1}},
                     {"b": {"dy": -1}, "h": {"dy": -1},
                      "w": {"dy": -1}, "t": {"dy": -1}},
                     {"f": {"dx": -1}, "k": {"dx": 1}},
                     {"b": {"dy": -1}, "h": {"dy": -1},
                      "w": {"dy": -1}, "t": {"dy": -1}}],
            "attack": [{},
                       {"h": {"dx": 1}, "w": {"dy": -1}},
                       {"h": {"dx": 2}, "b": {"dx": 1},
                        "t": {"dx": -1}, "w": {"dy": -1},
                        "f": {"dx": 1}},
                       {"h": {"dx": 1}}]},
        "ceilings": {"min_seam_colour_ratio": 0.8,
                     "max_overlap": 0,
                     "max_part_step": 2.0,
                     "min_attack_reach": 2},
        "scale": 6,
        "renderer": "partpose-local",
        "pose_licence": {"code": "MIT",
                         "assets_bundled": False},
        "account": None, "telemetry": None,
        "api_key": None, "remote_asset": None}
    bundle["measures"] = partpose_measure(bundle)
    bundle["outputs"] = partpose_outputs(bundle)
    compiled = _partpose_compile_bundle(bundle)
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
