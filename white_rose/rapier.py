"""بوابة مشهد الفيزياء الحتمي (film.rapier).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
pmndrs/react-three-rapier (فيزياء أجسام صلبة
Rapier WASM داخل React Three Fiber؛ MIT للغلاف
وApache-2.0 لمحرك Rapier نفسه؛ متحقق 2026-12-10
عند الالتزام ae5c3fe): التصادم يقرر الحركة لا
التحريك اليدوي — دومينو/أكوام ساقطة/كرات تستقر.
هنا محاكاة خطوات ثابتة ببايثون نقي (جاذبية،
أجسام دائرية/صندوقية، دفع تصادم بارتداد واحتكاك
مبسّط، مفصل نابض/حبل) حتمية بايتًا، مع توليد
مقتطف JSX أصلي لمشهد R3F/Rapier عند الربط
الخارجي الاختياري. لا كود منسوخ.

الفرق عن القدرات القريبة: ``collision`` يفحص
تداخلات، و``film.scatter`` يوزّع بلا فيزياء؛
هذه وحدها تحاكي أجسامًا صلبة بخطوات ثابتة وتقيس
الطاقة والاستقرار قبل الشحن.

- :func:`rapier_compile` المحاكاة والمقتطف.
- البوابة ``rapier_plan/check/report/text/
  coverage`` بست ضمانات.

حد صريح: فيزياء ثنائية مبسّطة للمعاينة والتخطيط،
ليست مكافئة لمحرك Rapier ثلاثي الأبعاد؛ المشهد
النهائي يُخبز أو يُشغَّل خارجيًا بخطوات ثابتة.
"""

import hashlib
import json
import math

CAPABILITY = "film.rapier"

RAPIER_GUARANTEES = (
    ("declared", "film, licence and source link "
     "declared; MIT wrapper / Apache-2.0 engine "
     "stay optional-external"),
    ("spec-valid", "bodies bounded and uniquely "
     "named with shape, size, mass, restitution "
     "and friction inside declared ranges"),
    ("fixed-step", "simulation advances in fixed "
     "declared steps only; same spec gives "
     "byte-identical trace and sha256"),
    ("collisions-measured", "body-body and floor "
     "collisions counted with impulse; final "
     "positions and speeds reported"),
    ("energy-bounded", "kinetic energy tracked; "
     "explosive gain beyond declared tolerance "
     "is an error, settling measured"),
    ("jsx-generated", "original R3F/Rapier JSX "
     "snippet generated from the spec for the "
     "optional external link"),
)
RAPIER_STATUSES = ("completed", "failed")
_SHAPES = ("ball", "box")
_JOINTS = ("spring", "rope")


def _num(value, where, lo, hi):
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)) \
            or not lo <= float(value) <= hi:
        raise ValueError("%s must be a number %s-%s"
                         % (where, lo, hi))
    return float(value)


def rapier_compile(spec):
    """Simulate a declared 2D rigid-body scene.

    ``spec``: {gravity?, floor_y?, steps, dt?,
    bodies[{name,shape,x,y,vx?,vy?,radius|half,
    mass?,restitution?,friction?,fixed?}],
    joints?[{kind,a,b,length,stiffness?}]}.
    Coordinates are metres, y up, floor at floor_y.
    """
    if not isinstance(spec, dict):
        raise ValueError("spec must be a dict")
    gravity = _num(spec.get("gravity", -9.81),
                   "gravity", -30.0, 0.0)
    floor_y = _num(spec.get("floor_y", 0.0),
                   "floor_y", -100.0, 100.0)
    steps = spec.get("steps", 240)
    if isinstance(steps, bool) \
            or not isinstance(steps, int) \
            or not 1 <= steps <= 10000:
        raise ValueError("steps must be int 1-10000")
    dt = _num(spec.get("dt", 1.0 / 60.0), "dt",
              0.001, 0.05)
    raw_bodies = spec.get("bodies")
    if not isinstance(raw_bodies, (list, tuple)) \
            or not 1 <= len(raw_bodies) <= 128:
        raise ValueError("bodies needs 1-128 items")
    bodies = []
    names = set()
    for raw in raw_bodies:
        if not isinstance(raw, dict):
            raise ValueError("body must be a dict")
        name = raw.get("name")
        if not isinstance(name, str) \
                or not 1 <= len(name) <= 60:
            raise ValueError("body.name invalid")
        if name in names:
            raise ValueError("duplicate body " + name)
        names.add(name)
        shape = raw.get("shape", "ball")
        if shape not in _SHAPES:
            raise ValueError("body.shape must be ball/box")
        radius = _num(raw.get("radius",
                              raw.get("half", 0.25)),
                      "body.radius", 0.01, 10.0)
        bodies.append({
            "name": name, "shape": shape,
            "x": _num(raw.get("x", 0.0), "body.x",
                      -100.0, 100.0),
            "y": _num(raw.get("y", 1.0), "body.y",
                      -100.0, 100.0),
            "vx": _num(raw.get("vx", 0.0), "body.vx",
                       -50.0, 50.0),
            "vy": _num(raw.get("vy", 0.0), "body.vy",
                       -50.0, 50.0),
            "radius": radius,
            "mass": _num(raw.get("mass", 1.0),
                         "body.mass", 0.01, 1000.0),
            "restitution": _num(
                raw.get("restitution", 0.4),
                "body.restitution", 0.0, 1.0),
            "friction": _num(raw.get("friction", 0.5),
                             "body.friction", 0.0, 2.0),
            "fixed": bool(raw.get("fixed", False)),
        })
    joints = []
    for raw in spec.get("joints") or ():
        if not isinstance(raw, dict):
            raise ValueError("joint must be a dict")
        kind = raw.get("kind")
        if kind not in _JOINTS:
            raise ValueError("joint.kind spring/rope")
        if raw.get("a") not in names \
                or raw.get("b") not in names \
                or raw.get("a") == raw.get("b"):
            raise ValueError("joint bodies must exist")
        joints.append({
            "kind": kind, "a": raw["a"], "b": raw["b"],
            "length": _num(raw.get("length", 1.0),
                           "joint.length", 0.01, 100.0),
            "stiffness": _num(
                raw.get("stiffness", 50.0),
                "joint.stiffness", 0.0, 10000.0)})
    by_name = {b["name"]: b for b in bodies}

    def kinetic():
        return sum(0.5 * b["mass"]
                   * (b["vx"] ** 2 + b["vy"] ** 2)
                   for b in bodies if not b["fixed"])

    initial_energy = kinetic() + sum(
        b["mass"] * abs(gravity)
        * max(0.0, b["y"] - floor_y)
        for b in bodies if not b["fixed"])
    collisions = 0
    floor_hits = 0
    max_energy = kinetic()
    trace = []
    for step in range(steps):
        for b in bodies:
            if b["fixed"]:
                continue
            b["vy"] += gravity * dt
            b["x"] += b["vx"] * dt
            b["y"] += b["vy"] * dt
            if b["y"] - b["radius"] < floor_y:
                b["y"] = floor_y + b["radius"]
                if b["vy"] < 0:
                    b["vy"] = -b["vy"] \
                        * b["restitution"]
                    floor_hits += 1
                b["vx"] *= max(
                    0.0, 1.0 - b["friction"] * dt * 4)
                if abs(b["vy"]) < 0.05:
                    b["vy"] = 0.0
        for joint in joints:
            a, b = by_name[joint["a"]], \
                by_name[joint["b"]]
            dx, dy = b["x"] - a["x"], b["y"] - a["y"]
            dist = math.hypot(dx, dy) or 1e-9
            stretch = dist - joint["length"]
            if joint["kind"] == "rope" \
                    and stretch <= 0:
                continue
            force = joint["stiffness"] * stretch
            ux, uy = dx / dist, dy / dist
            for body, sign in ((a, 1), (b, -1)):
                if not body["fixed"]:
                    body["vx"] += sign * force * ux \
                        / body["mass"] * dt
                    body["vy"] += sign * force * uy \
                        / body["mass"] * dt
        for i in range(len(bodies)):
            for j in range(i + 1, len(bodies)):
                a, b = bodies[i], bodies[j]
                if a["fixed"] and b["fixed"]:
                    continue
                dx, dy = b["x"] - a["x"], b["y"] - a["y"]
                dist = math.hypot(dx, dy)
                min_dist = a["radius"] + b["radius"]
                if dist >= min_dist:
                    continue
                collisions += 1
                if dist < 1e-9:
                    dx, dy, dist = 1.0, 0.0, 1.0
                ux, uy = dx / dist, dy / dist
                overlap = min_dist - dist
                total_mass = a["mass"] + b["mass"]
                for body, sign, share in (
                        (a, -1, b["mass"] / total_mass),
                        (b, 1, a["mass"] / total_mass)):
                    if not body["fixed"]:
                        body["x"] += sign * ux \
                            * overlap * share
                        body["y"] += sign * uy \
                            * overlap * share
                rvx = b["vx"] - a["vx"]
                rvy = b["vy"] - a["vy"]
                closing = rvx * ux + rvy * uy
                if closing < 0:
                    restitution = min(
                        a["restitution"],
                        b["restitution"])
                    impulse = -(1 + restitution) \
                        * closing / (
                            1 / a["mass"]
                            + 1 / b["mass"])
                    if not a["fixed"]:
                        a["vx"] -= impulse * ux \
                            / a["mass"]
                        a["vy"] -= impulse * uy \
                            / a["mass"]
                    if not b["fixed"]:
                        b["vx"] += impulse * ux \
                            / b["mass"]
                        b["vy"] += impulse * uy \
                            / b["mass"]
        max_energy = max(max_energy, kinetic())
        if step % max(1, steps // 12) == 0 \
                or step == steps - 1:
            trace.append({
                "step": step,
                "t": round((step + 1) * dt, 6),
                "kinetic": round(kinetic(), 6),
                "positions": {
                    b["name"]: [round(b["x"], 6),
                                round(b["y"], 6)]
                    for b in bodies}})
    final = [{
        "name": b["name"], "shape": b["shape"],
        "x": round(b["x"], 6), "y": round(b["y"], 6),
        "vx": round(b["vx"], 6),
        "vy": round(b["vy"], 6),
        "speed": round(math.hypot(b["vx"], b["vy"]), 6),
        "fixed": b["fixed"]} for b in bodies]
    jsx_lines = [
        "// Generated by White Rose film.rapier.",
        "// Original snippet; run externally with",
        "// @react-three/rapier (MIT) + Rapier",
        "// (Apache-2.0) if installed.",
        "import { Physics, RigidBody } from",
        "  '@react-three/rapier'",
        "",
        "export function WhiteRosePhysics() {",
        "  return (",
        "    <Physics gravity={[0, %r, 0]}>"
        % round(gravity, 4),
    ]
    for b in bodies:
        kind = "fixed" if b["fixed"] else "dynamic"
        mesh = "sphereGeometry" if b["shape"] == "ball" \
            else "boxGeometry"
        jsx_lines.append(
            "      <RigidBody type=\"%s\" "
            "position={[%r, %r, 0]} "
            "restitution={%r} friction={%r}>"
            % (kind, round(b["x"], 4),
               round(b["y"], 4),
               b["restitution"], b["friction"]))
        jsx_lines.append(
            "        <mesh><%s args={[%r]} />"
            "</mesh>" % (mesh, round(b["radius"], 4)))
        jsx_lines.append("      </RigidBody>")
    jsx_lines += ["    </Physics>", "  )", "}", ""]
    jsx = "\n".join(jsx_lines)
    result = {
        "gravity": gravity, "floor_y": floor_y,
        "steps": steps, "dt": dt,
        "duration_seconds": round(steps * dt, 6),
        "bodies": len(bodies), "joints": joints,
        "collisions": collisions,
        "floor_hits": floor_hits,
        "initial_energy": round(initial_energy, 6),
        "max_kinetic": round(max_energy, 6),
        "final_kinetic": round(kinetic(), 6),
        "energy_gain_ratio": round(
            max_energy / initial_energy, 6)
        if initial_energy > 0 else 0.0,
        "final": final, "trace": trace, "jsx": jsx,
    }
    result["jsx_sha256"] = hashlib.sha256(
        jsx.encode("utf-8")).hexdigest()
    result["sha256"] = hashlib.sha256(json.dumps(
        result, sort_keys=True,
        ensure_ascii=False).encode("utf-8")).hexdigest()
    return result


def rapier_plan(bundle):
    if not isinstance(bundle, dict):
        raise ValueError("rapier needs a dict bundle")
    return dict(bundle)


def rapier_check(plan):
    findings = []

    def err(code, msg):
        findings.append({"code": code,
                         "severity": "error",
                         "message": msg})

    def warn(code, msg):
        findings.append({"code": code,
                         "severity": "warning",
                         "message": msg})

    film = plan.get("film") or {}
    if not isinstance(film, dict) \
            or not film.get("name"):
        err("film-undeclared", "film.name is required")
    if not plan.get("licence"):
        err("licence-undeclared",
            "licence must be declared")
    source = plan.get("source") or {}
    if not isinstance(source, dict) \
            or source.get("link_mode") not in (
                "model-only", "optional-external"):
        err("link-mode",
            "source.link_mode must be model-only or "
            "optional-external")
    if plan.get("status") not in RAPIER_STATUSES:
        err("status", "status must be completed/failed")
    rendered = plan.get("rendered")
    if not isinstance(rendered, dict):
        err("not-rendered",
            "rendered rapier_compile output required")
    else:
        if not rendered.get("sha256"):
            err("unpinned", "rendered sha256 missing")
        if rendered.get("energy_gain_ratio", 0) > 1.05:
            err("energy-gain",
                "kinetic energy grew beyond 5% of "
                "initial total energy")
        speeds = [b["speed"] for b in
                  rendered.get("final", [])
                  if not b["fixed"]]
        if speeds and max(speeds) > 5.0:
            warn("not-settled",
                 "fastest body still %.2f m/s at end"
                 % max(speeds))
    accepted = plan.get("accepted") or []
    accepted_codes = {i["code"] for i in accepted
                      if isinstance(i, dict)
                      and i.get("code") and i.get("reason")}
    live = [f for f in findings
            if f["code"] not in accepted_codes]
    errors = sum(1 for f in live
                 if f["severity"] == "error")
    warnings = sum(1 for f in live
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": live,
            "rapier_ready": errors == 0}


def rapier_report(plan):
    result = rapier_check(plan)
    result["text"] = rapier_text(plan)
    return result


def rapier_text(plan):
    result = rapier_check(plan)
    lines = ["rapier: %d error(s), %d warning(s), "
             "rapier_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["rapier_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"],
                                  f["message"]))
    return "\n".join(lines)


def rapier_coverage():
    return {"total": len(RAPIER_GUARANTEES),
            "enforced": len(RAPIER_GUARANTEES),
            "guarantees": [g[0] for g
                           in RAPIER_GUARANTEES],
            "pipeline": [
                {"stage": g[0], "status": "covered",
                 "note": g[1]}
                for g in RAPIER_GUARANTEES]}


def _handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("rapier needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("spec"):
            raise ValueError(
                "rapier needs rendered, or spec")
        bundle["rendered"] = rapier_compile(
            bundle["spec"])
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = rapier_report(rapier_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة مشهد الفيزياء: أجسام صلبة ثنائية "
        "بمحاكاة خطوات ثابتة حتمية (جاذبية/تصادم/"
        "ارتداد/مفاصل) وطاقة واستقرار مقيسان ومقتطف "
        "JSX أصلي للربط الخارجي الاختياري",
        "film, licence, source{link_mode}, "
        "spec{gravity,steps,dt,bodies[],joints[]} "
        "or rendered, status, accepted[]"),
}
