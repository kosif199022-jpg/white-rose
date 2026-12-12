"""Stormbound plate motion: bring still plates to life from one JSON spec.

Every shot is one plate.  Motion is a sum of soft-masked deformation fields
(water, rotate, shift, bend, wave, sway, blink), a camera (eased keys,
handheld noise or baked curves from another language), and light/particle
overlays.  Every frame is a pure function of its index, so renders are
reproducible and can be split across processes.

    python3 plate_motion.py check SPEC.json
    python3 plate_motion.py preview SPEC.json OUTDIR F [F ...]
    python3 plate_motion.py render SPEC.json OUT.mp4 [--audio WAV] [--jobs 4]
    python3 plate_motion.py contacts SPEC.json OUT.json   # tracked points per frame

Value forms accepted wherever a number is expected:
    3.5                                   constant
    {"curve": "breath", "scale": 2, "offset": 0}   baked curve by global frame
    {"sin": [amp, hz, phase]}             sine of seconds
    {"pulse": [f1, f2, ...], "scale": k, "width": 9}  damped kicks at shot frames
    {"ramp": [a, b]}                      eased a->b across the shot
    {"arch": [amp, until]}                rise and fall, peak at until/2 of the shot
Sums: a list of value forms is added together.
"""
import json, math, os, subprocess, sys
import numpy as np

try:
    import cv2
except ImportError:  # reported by `check`
    cv2 = None

OPS = ("water", "rotate", "shift", "bend", "wave", "sway", "blink")
OVERLAYS = ("glow", "motes", "drops", "spray", "birds")


# ------------------------------------------------------------------ spec
def load_spec(path):
    with open(path, encoding="utf-8") as fh:
        spec = json.load(fh)
    spec["_dir"] = os.path.dirname(os.path.abspath(path))
    spec.setdefault("size", [1080, 1920])
    spec.setdefault("fps", 30)
    spec.setdefault("over", 1.10)
    spec.setdefault("transitions", [])
    curves = {}
    for name, rel in spec.get("curves", {}).items():
        with open(os.path.join(spec["_dir"], rel), encoding="utf-8") as fh:
            curves[name] = json.load(fh)
    spec["_curves"] = curves
    start = 0
    for s in spec["shots"]:
        s["_start"] = start
        start += int(s["frames"])
    spec["_frames"] = start
    return spec


def validate(spec):
    """Return a list of problems; empty means the spec can render."""
    errs = []
    if cv2 is None:
        errs.append("opencv (cv2) is not installed")
    for i, s in enumerate(spec["shots"]):
        p = os.path.join(spec["_dir"], s.get("plate", ""))
        if not os.path.isfile(p):
            errs.append(f"shot {i}: plate missing: {s.get('plate')}")
        masks = set(s.get("masks", {}))
        for d in s.get("deform", []):
            if d.get("op") not in OPS:
                errs.append(f"shot {i}: unknown deform op {d.get('op')}")
            if "mask" in d and d["mask"] not in masks:
                errs.append(f"shot {i}: deform uses undefined mask {d['mask']}")
        for o in s.get("overlays", []):
            if o.get("op") not in OVERLAYS:
                errs.append(f"shot {i}: unknown overlay {o.get('op')}")
    for t in spec["transitions"]:
        if t.get("type") not in ("cut", "dissolve"):
            errs.append(f"transition at {t.get('at')}: type {t.get('type')!r} must be cut or dissolve")
        if t.get("at") not in {s["_start"] for s in spec["shots"][1:]}:
            errs.append(f"transition at {t.get('at')}: not a shot boundary")
    for name, c in spec["_curves"].items():
        if "frames" not in c and "shots" not in c:
            errs.append(f"curve file {name}: needs 'frames' or 'shots'")
    return errs


def curve_value(spec, name, f):
    for c in spec["_curves"].values():
        fr = c.get("frames")
        if fr and name in fr[0]:
            return float(fr[min(max(f, 0), len(fr) - 1)][name])
    raise KeyError(f"curve '{name}' not found")


def val(spec, v, f, lf, n):
    """evaluate a value form at global frame f, shot-local frame lf of n frames"""
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, list):
        return sum(val(spec, x, f, lf, n) for x in v)
    fps = spec["fps"]
    if "curve" in v:
        return curve_value(spec, v["curve"], f) * v.get("scale", 1.0) + v.get("offset", 0.0)
    if "sin" in v:
        a, hz, ph = (v["sin"] + [0, 0])[:3]
        return a * math.sin(2 * math.pi * hz * f / fps + ph)
    if "pulse" in v:
        w = v.get("width", 9.0)
        out = 0.0
        for a in v["pulse"]:
            u = (lf - a) / w
            if 0 <= u <= 2.5:
                out += math.sin(u * math.pi * 1.6) * math.exp(-u * 1.2)
        return out * v.get("scale", 1.0)
    if "arch" in v:  # rise and fall: amp * sin(pi * min(1, u/until)) over the shot
        a, until = v["arch"]
        u = min(max(lf / max(1, n - 1), 0), 1)
        return a * math.sin(math.pi * min(1.0, u / until))
    if "ramp" in v:
        a, b = v["ramp"]
        u = min(max(lf / max(1, n - 1), 0), 1)
        u = u * u * (3 - 2 * u)
        return a + (b - a) * u
    raise ValueError(f"bad value form: {v}")


# ------------------------------------------------------------------ masks
class Shot:
    def __init__(self, spec, k):
        self.spec, self.k, self.s = spec, k, spec["shots"][k]
        W, H = spec["size"]
        self.PW, self.PH = int(W * spec["over"]), int(H * spec["over"])
        img = cv2.imread(os.path.join(spec["_dir"], self.s["plate"]), cv2.IMREAD_COLOR)
        self.SH, self.SW = img.shape[:2]
        self.S = self.PW / self.SW
        self.plate = cv2.resize(img, (self.PW, self.PH), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
        self.YY, self.XX = np.mgrid[0:self.SH, 0:self.SW].astype(np.float32)
        self.masks = {name: self._mask(m) for name, m in self.s.get("masks", {}).items()}

    def _mask(self, m):
        out = np.zeros((self.SH, self.SW), np.float32)
        if "ellipse" in m:
            cx, cy, rx, ry, *p = m["ellipse"]
            d = ((self.XX - cx) / rx) ** 2 + ((self.YY - cy) / ry) ** 2
            out = np.clip(1 - d, 0, 1) ** (p[0] if p else 1.0)
        for poly in m.get("poly", []):
            cv2.fillPoly(out, [np.array(poly, np.int32)], 1.0)
        for poly in m.get("sub", []):
            cv2.fillPoly(out, [np.array(poly, np.int32)], 0.0)
        if m.get("blur"):
            out = cv2.GaussianBlur(out, (0, 0), m["blur"])
        return out.astype(np.float32)

    # -------------------------------------------------------------- fields
    def fields(self, f, lf):
        spec, n = self.spec, self.s["frames"]
        XX, YY = self.XX, self.YY
        dx = np.zeros_like(XX)
        dy = np.zeros_like(XX)
        self.shade = None
        t = f / spec["fps"]
        V = lambda v: val(spec, v, f, lf, n)
        for d in self.s.get("deform", []):
            m = self.masks[d["mask"]] if "mask" in d else 1.0
            op = d["op"]
            if op == "water":
                y0, y1 = d["y0"], d["y1"]
                depth = np.clip((YY - y0) / max(1, y1 - y0), 0, 1)
                a = V(d.get("amp", 2.0)) * (0.25 + 0.75 * depth) * m
                dx += a * (np.sin(0.11 * YY / (0.3 + depth) + 2.9 * t) + 0.5 * np.sin(0.05 * XX + 0.23 * YY - 4.3 * t))
                dy += 0.45 * a * np.sin(0.17 * YY / (0.3 + depth) - 3.3 * t + 0.03 * XX)
            elif op == "rotate":
                cx, cy = d["c"]
                a = math.radians(V(d["deg"]))
                rx, ry = XX - cx, YY - cy
                sx = cx + rx * math.cos(-a) - ry * math.sin(-a)
                sy = cy + rx * math.sin(-a) + ry * math.cos(-a)
                dx += (XX - sx) * m
                dy += (YY - sy) * m
            elif op == "shift":
                dx += V(d["d"][0]) * m
                dy += V(d["d"][1]) * m
            elif op in ("bend", "wave"):
                (x0, y0), (x1, y1) = d["p0"], d["p1"]
                L = math.hypot(x1 - x0, y1 - y0)
                ux, uy = (x1 - x0) / L, (y1 - y0) / L
                s = np.clip(((XX - x0) * ux + (YY - y0) * uy) / L, -0.1, 1.15)
                dist = np.abs((XX - x0) * uy - (YY - y0) * ux)
                if op == "bend":
                    w = np.clip(1 - dist / d["width"], 0, 1) ** 1.5 * (s > 0)
                    disp = V(d["amp"]) * np.clip(s, 0, 1.08) ** d.get("power", 2.0) * w
                else:
                    s0 = d.get("s0", 0.0)
                    w = np.clip(1 - dist / d["width"], 0, 1) ** 1.2 * np.clip((s - s0) / (1 - s0 + 1e-6), 0, 1.3) ** 1.6
                    disp = V(d["amp"]) * w * np.sin(d.get("speed", 12.0) * t - d.get("k", 4.0) * s)
                dx += disp * -uy * m
                dy += disp * ux * m
            elif op == "sway":
                h = np.clip((d["base_y"] - YY) / d["height"], 0, 1) ** 1.4
                dx += V(d["amp"]) * h * m * (1 + 0.25 * np.sin(0.05 * XX))
            elif op == "blink":
                # the lid skin above the eye slides down over it: a monotonic stretch, never a fold
                cx, cy = d["c"]
                rx, ry = d["r"]
                close = 0.0
                for b in d["frames"]:
                    u = abs(lf - b) / d.get("half", 3.0)
                    close = max(close, max(0.0, 1 - u))
                if close > 0:
                    u = np.clip((XX - cx) / rx, -1, 1)
                    hy = ry * np.sqrt(np.clip(1 - u * u, 0, 1))
                    lid = d.get("lid", 0.9) * ry
                    top = cy - hy
                    low = top - lid
                    edge = top + close * 2 * hy
                    band = (YY >= low) & (YY <= edge) & (np.abs(XX - cx) < rx)
                    src = low + (YY - low) * lid / np.maximum(edge - low, 1e-3)
                    dy += np.where(band, YY - src, 0).astype(np.float32)
                    # lash line along the closing lid edge hides the seam and reads as a closed eye
                    inside = np.clip(1 - np.abs(u) ** 4, 0, 1) * (np.abs(XX - cx) < rx)
                    lash = 0.55 * min(1.0, close * 1.6) * np.exp(-((YY - edge) / (0.10 * ry + 0.9)) ** 2) * inside
                    self.shade = (1 - lash) if self.shade is None else self.shade * (1 - lash)
        return dx, dy

    # -------------------------------------------------------------- camera
    def camera(self, f, lf):
        c = self.s.get("camera", {})
        spec, n = self.spec, self.s["frames"]
        if "curve_shot" in c:  # baked camera (e.g. Ruby) {"shots":[[{zoom,px,py,rot}...]...]}
            src = spec["_curves"][c.get("curve_file", "camera")]["shots"][c["curve_shot"]]
            q = src[int(min(max(lf, 0), len(src) - 1))]
            return q["zoom"], q["px"], q["py"], q.get("rot", 0.0)
        u = min(max(lf / max(1, n - 1), 0), 1)
        u = u * u * (3 - 2 * u)
        lerp = lambda k, dflt: (c.get(k, dflt)[0] + (c.get(k, dflt)[1] - c.get(k, dflt)[0]) * u)
        sh, t = c.get("shake", 0.0), f / spec["fps"]
        noise = lambda s: sum(a * math.sin(t * (1.7 + 2.3 * i + s) + s * 3.1 + i) for i, a in enumerate((1.0, 0.53, 0.29)))
        return (lerp("zoom", [1, 1]), lerp("px", [0, 0]) + sh * 0.06 * noise(self.k + 1),
                lerp("py", [0, 0]) + sh * 0.05 * noise(self.k + 7), sh * 0.5 * noise(self.k + 3))

    def view(self, f, lf):
        W, H = self.spec["size"]
        z, px, py, rot = self.camera(f, lf)
        vw, vh = min(W * self.spec["over"] / z, self.PW), min(H * self.spec["over"] / z, self.PH)
        cx = self.PW / 2 + px * (self.PW - vw) / 2
        cy = self.PH / 2 + py * (self.PH - vh) / 2
        return cx, cy, vw / W, math.radians(rot)

    def to_out(self, f, lf, x, y):
        W, H = self.spec["size"]
        cx, cy, sc, a = self.view(f, lf)
        Xp, Yp = x * self.S - cx, y * self.S - cy
        return ((Xp * math.cos(-a) - Yp * math.sin(-a)) / sc + W / 2,
                (Xp * math.sin(-a) + Yp * math.cos(-a)) / sc + H / 2)

    def render(self, f, lf):
        W, H = self.spec["size"]
        cx, cy, sc, a = self.view(f, lf)
        ou, ov = np.meshgrid(np.arange(W, dtype=np.float32) - W / 2, np.arange(H, dtype=np.float32) - H / 2)
        X = cx + sc * (ou * math.cos(a) - ov * math.sin(a))
        Y = cy + sc * (ou * math.sin(a) + ov * math.cos(a))
        dx, dy = self.fields(f, lf)
        qx, qy = X / self.S, Y / self.S
        ddx = cv2.remap(dx, qx, qy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        ddy = cv2.remap(dy, qx, qy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        img = cv2.remap(self.plate, X - self.S * ddx, Y - self.S * ddy, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
        if self.shade is not None:  # shade lives in displaced (output) space of the source grid
            img *= cv2.remap(self.shade.astype(np.float32), qx, qy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[..., None]
        self.overlays(img, f, lf, sc)
        return img

    # -------------------------------------------------------------- overlays
    def overlays(self, img, f, lf, sc):
        W, H = self.spec["size"]
        fps, n = self.spec["fps"], self.s["frames"]
        for o in self.s.get("overlays", []):
            op = o["op"]
            if op == "glow":
                x, y = self.to_out(f, lf, *o["at"])
                a = o.get("a", 0.3) + o.get("pulse", 0.0) * math.sin(f / fps * o.get("hz", 0.35) * 2 * math.pi)
                glow(img, x, y, o.get("r", 120) / sc, o.get("color", [120, 200, 255]), a)
            elif op == "motes":
                rng = np.random.default_rng(o.get("seed", 1))
                t = f / fps
                for i in range(o.get("n", 35)):
                    x = (rng.uniform(0, W) + 14 * t * rng.uniform(-1, 1) + 20 * math.sin(t * rng.uniform(0.3, 0.9) + i)) % W
                    y = (rng.uniform(0, H) - 22 * t * rng.uniform(0.3, 1.0)) % H
                    glow(img, x, y, rng.uniform(1.2, 3.2), o.get("color", [150, 220, 255]),
                         0.5 * (0.25 + 0.25 * math.sin(t * rng.uniform(1, 3) + i)))
            elif op == "drops":
                rng = np.random.default_rng(o.get("seed", 21))
                layer = np.zeros((H, W), np.float32)
                for sx, sy in o["sources"]:
                    period = rng.uniform(0.6, 1.2)
                    t = (f / fps + rng.uniform(0, period)) % period
                    x, y = self.to_out(f, lf, sx, sy)
                    y += 0.5 * 2600 * t * t
                    if y < H + 20:
                        cv2.ellipse(layer, (int(x * 4), int(y * 4)), (max(1, int(20 / sc)), max(1, int(32 / sc))),
                                    0, 0, 360, 1.0, -1, cv2.LINE_AA, 2)
                layer = cv2.GaussianBlur(layer, (0, 0), 0.8)[..., None]
                img[:] = img * (1 - 0.35 * layer) + np.array([255, 250, 240], np.float32) * 0.55 * layer
            elif op == "spray":
                x, y = self.to_out(f, lf, *o["at"])
                for j, b in enumerate(o.get("bursts", [0])):
                    u = (lf - b) / fps
                    if u >= 0:
                        spray(img, o.get("seed", 11) + j, x, y, o.get("n", 110), u,
                              o.get("spread", 240) / sc, o.get("up", 950) / sc)
            elif op == "birds":
                t = f / fps
                for i, (bx, by, sp) in enumerate(o["flock"]):
                    x, y = self.to_out(f, lf, bx + sp * t, by - 4 * t + 6 * math.sin(t * 0.8 + i))
                    wing = 9 * math.sin(t * 9 + i * 1.7)
                    pts = np.array([[x - 14, y - wing], [x, y], [x + 14, y - wing]], np.int32)
                    cv2.polylines(img, [pts], False, (60, 40, 50), 3, cv2.LINE_AA)


def glow(img, x, y, r, col, a):
    h, w = img.shape[:2]
    x0, x1 = int(max(0, x - 3 * r)), int(min(w, x + 3 * r))
    y0, y1 = int(max(0, y - 3 * r)), int(min(h, y + 3 * r))
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    g = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * r * r))[..., None]
    img[y0:y1, x0:x1] += g * np.array(col, np.float32) * a


def spray(img, seed, ox, oy, n, t, spread, up, g=1400.0):
    rng = np.random.default_rng(seed)
    layer = np.zeros_like(img)
    for _ in range(n):
        tt = t - rng.uniform(0, 0.25)
        vx, vy, r = rng.normal(0, spread), -up * rng.uniform(0.5, 1.1), rng.uniform(2, 6)
        if tt < 0 or tt > 1.4:
            continue
        x, y = ox + vx * tt, oy + vy * tt + 0.5 * g * tt * tt
        cv2.circle(layer, (int(x * 4), int(y * 4)), max(1, int(r * 4)), (255, 245, 230), -1, cv2.LINE_AA, 2)
    m = layer.max(axis=2, keepdims=True) / 255.0
    img[:] = img * (1 - 0.55 * m) + layer * 0.75 * m


def post(img, f, W, H, grade=(0.97, 1.0, 1.04), vign=0.32, grain=0.008):
    img = np.clip(img, 0, 255)
    hi = np.clip(img - 170, 0, None)
    img = img + cv2.GaussianBlur(hi, (0, 0), 18) * 0.55 + cv2.GaussianBlur(hi, (0, 0), 60) * 0.35
    img = np.clip(img / 255.0 * np.array(grade, np.float32), 0, 1.4)
    img = img / (1 + 0.18 * img) * 1.18
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = ((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.72)) ** 2
    img *= (1 - vign * np.clip(v, 0, 1))[..., None]
    img += np.random.default_rng(f).normal(0, grain, img.shape[:2]).astype(np.float32)[..., None]
    return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)


# ------------------------------------------------------------------ film
class Film:
    def __init__(self, spec):
        self.spec = spec
        self.shots = {}

    def shot(self, k):
        if k not in self.shots:
            self.shots[k] = Shot(self.spec, k)
        return self.shots[k]

    def locate(self, f):
        for k, s in enumerate(self.spec["shots"]):
            if f < s["_start"] + s["frames"]:
                return k, f - s["_start"]
        k = len(self.spec["shots"]) - 1
        return k, f - self.spec["shots"][k]["_start"]

    def frame(self, f):
        W, H = self.spec["size"]
        k, lf = self.locate(f)
        img = self.shot(k).render(f, lf)
        for tr in self.spec["transitions"]:
            if tr["type"] != "dissolve":
                continue
            b, n = tr["at"], tr.get("frames", 10)
            if b - n // 2 <= f < b + n // 2:
                a = (f - (b - n // 2) + 0.5) / n
                a = a * a * (3 - 2 * a)
                if f < b:
                    kk = k + 1
                    other = self.shot(kk).render(f, f - self.spec["shots"][kk]["_start"])
                    img = img * (1 - a) + other * a
                else:
                    kk = k - 1
                    other = self.shot(kk).render(f, f - self.spec["shots"][kk]["_start"])
                    img = other * (1 - a) + img * a
        g = self.spec.get("grade", {})
        return post(img, f, W, H, tuple(g.get("bgr", (0.97, 1.0, 1.04))), g.get("vignette", 0.32), g.get("grain", 0.008))


_FILM = None


def _init(path):
    global _FILM
    _FILM = Film(load_spec(path))


def _frame(f):
    return _FILM.frame(f)


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    cmd, path = argv[1], argv[2]
    spec = load_spec(path)
    errs = validate(spec)
    if cmd == "check":
        print(json.dumps({"ok": not errs, "errors": errs, "frames": spec["_frames"], "fps": spec["fps"],
                          "size": spec["size"], "shots": len(spec["shots"])}, ensure_ascii=False))
        return 0 if not errs else 1
    if errs:
        print("\n".join(errs), file=sys.stderr)
        return 1
    from multiprocessing import Pool
    jobs = int(argv[argv.index("--jobs") + 1]) if "--jobs" in argv else 4
    W, H = spec["size"]
    if cmd == "preview":
        out = argv[3]
        os.makedirs(out, exist_ok=True)
        fs = [int(x) for x in argv[4:] if x.lstrip("-").isdigit()]
        with Pool(jobs, _init, (path,)) as p:
            for f, im in zip(fs, p.imap(_frame, fs)):
                cv2.imwrite(os.path.join(out, f"p{f:04d}.jpg"), im, [cv2.IMWRITE_JPEG_QUALITY, 90])
        print(json.dumps({"preview": fs, "dir": out}))
        return 0
    if cmd == "contacts":
        film = Film(spec)
        track = {}
        for k, s in enumerate(spec["shots"]):
            for name, pt in s.get("track", {}).items():
                sh = film.shot(k)
                track[f"{k}:{name}"] = [[f, *sh.to_out(f, f - s["_start"], *pt)] for f in range(s["_start"], s["_start"] + s["frames"])]
        with open(argv[3], "w") as fh:
            json.dump(track, fh)
        print(json.dumps({"tracks": list(track)}))
        return 0
    if cmd == "render":
        out = argv[3]
        audio = argv[argv.index("--audio") + 1] if "--audio" in argv else None
        ff = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
              "-r", str(spec["fps"]), "-i", "-"]
        if audio:
            ff += ["-i", audio, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-shortest"]
        ff += ["-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "slow", "-profile:v", "high",
               "-crf", str(spec.get("crf", 16)), "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709",
               "-colorspace", "bt709", "-movflags", "+faststart", out]
        pr = subprocess.Popen(ff, stdin=subprocess.PIPE)
        with Pool(jobs, _init, (path,)) as p:
            for f, im in enumerate(p.imap(_frame, range(spec["_frames"]), chunksize=2)):
                pr.stdin.write(im.tobytes())
        pr.stdin.close()
        rc = pr.wait()
        print(json.dumps({"out": out, "frames": spec["_frames"], "ffmpeg_rc": rc}))
        return rc
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
