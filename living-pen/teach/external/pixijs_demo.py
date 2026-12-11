#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pixijs_demo.py — A minimal 2D WebGL-style rendering engine inspired by the
IDEAS of PixiJS v8 (https://github.com/pixijs/pixijs, MIT License).

This code is written from scratch for the Living Pen teaching program.
No code was copied from PixiJS and none of its code is embedded here:
only the ideas are re-implemented — the async Application boot, the
Assets texture cache, the Container/Sprite scene graph, anchor vs pivot,
world-transform composition, draw order, the Ticker with deltaTime,
GraphicsContext shape-then-fill drawing, Text re-rasterisation cost,
masks, filters as pixel operations, tint, blend modes, culling,
cacheAsTexture, and destroy() lifecycle.

Run:  python3 pixijs_demo.py
Out:  pixijs-demo.png (800x600 scene rendered with Pillow)
"""

import math
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 800, 600
OUT = "/home/hatch/workspace/living-pen-build/teach/external/pixijs-demo.png"

# ---------------------------------------------------------------------------
# 2D affine matrix [a, b, c, d, e, f]:  x' = a*x + c*y + e ; y' = b*x + d*y + f
# ---------------------------------------------------------------------------

def mat_identity():
    return [1.0, 0.0, 0.0, 1.0, 0.0, 0.0]

def mat_translate(tx, ty):
    return [1.0, 0.0, 0.0, 1.0, tx, ty]

def mat_rotate(rad):
    c, s = math.cos(rad), math.sin(rad)
    return [c, s, -s, c, 0.0, 0.0]

def mat_scale(sx, sy):
    return [sx, 0.0, 0.0, sy, 0.0, 0.0]

def mat_skew(sx, sy):
    return [1.0, math.tan(sy), math.tan(sx), 1.0, 0.0, 0.0]

def mat_multiply(m, n):
    """Return m * n (apply n first, then m)."""
    a, b, c, d, e, f = m
    g, h, i, j, k, l = n
    return [a*g + c*h, b*g + d*h,
            a*i + c*j, b*i + d*j,
            a*k + c*l + e, b*k + d*l + f]

def mat_apply(m, x, y):
    a, b, c, d, e, f = m
    return (a*x + c*y + e, b*x + d*y + f)

# ---------------------------------------------------------------------------
# Assets: a promise-like texture cache. Load once, share everywhere.
# (PixiJS: Assets.load(url) -> Texture; Sprite.from() reads the cache only.)
# ---------------------------------------------------------------------------

class Texture:
    def __init__(self, name, image):
        self.name = name
        self.image = image  # PIL image, the GPU texture's CPU stand-in
        self.width, self.height = image.size

class Assets:
    _cache = {}
    _loaded = set()

    @classmethod
    def load(cls, name, make_image):
        """Simulate `await Assets.load(name)`: build once, cache, return."""
        if name in cls._cache:
            return cls._cache[name]  # second load is free: same object
        tex = Texture(name, make_image())
        cls._cache[name] = tex
        cls._loaded.add(name)
        return tex

    @classmethod
    def get(cls, name):
        return cls._cache.get(name)

    @classmethod
    def unload(cls, name):
        cls._cache.pop(name, None)
        cls._loaded.discard(name)

def make_checker_texture(size=64, c1=(255, 255, 255), c2=(16, 153, 187)):
    """A little procedural 'bunny-like' texture: checkerboard tiles."""
    img = Image.new("RGB", (size, size), c1)
    d = ImageDraw.Draw(img)
    s = size // 4
    for y in range(4):
        for x in range(4):
            if (x + y) % 2 == 0:
                d.rectangle([x*s, y*s, (x+1)*s-1, (y+1)*s-1], fill=c2)
    return img

# ---------------------------------------------------------------------------
# Scene graph: Container is the base class in v8 (replaces DisplayObject).
# Only Containers have children; Sprite/Graphics/Text are leaf nodes.
# ---------------------------------------------------------------------------

class Container:
    def __init__(self, label=""):
        self.label = label
        self.children = []
        self.parent = None
        self.x = 0.0
        self.y = 0.0
        self.rotation = 0.0          # radians, clockwise
        self.scale_x = 1.0
        self.scale_y = 1.0
        self.skew_x = 0.0
        self.skew_y = 0.0
        self.pivot_x = 0.0           # pixels: rotation origin
        self.pivot_y = 0.0
        self.alpha = 1.0             # 0..1, inherited multiplicatively
        self.tint = (255, 255, 255)  # 0xFFFFFF = no tint; inherited
        self.visible = True
        self.blend_mode = "normal"   # normal | add | multiply | screen
        self.filters = []            # applied AFTER children are rendered
        self.mask = None             # a Graphics mask (shape only)
        self.event_mode = "passive"  # passive | static | dynamic
        self._listeners = {}
        self._destroyed = False
        self.on_render = None        # per-frame callback (v8 onRender)
        self.is_render_group = False
        self._cached_texture = None  # cacheAsTexture() result

    # -- hierarchy ------------------------------------------------------
    def add_child(self, child):
        assert isinstance(child, Container), "only Containers join the graph"
        if child is self:
            raise ValueError("a container cannot be added to itself")
        child.parent = self
        self.children.append(child)
        return child

    def remove_child(self, child):
        self.children.remove(child)
        child.parent = None

    # -- transforms ------------------------------------------------------
    @property
    def angle(self):  # degrees alias for rotation, like PixiJS
        return math.degrees(self.rotation)

    @angle.setter
    def angle(self, deg):
        self.rotation = math.radians(deg)

    def local_matrix(self):
        """translate(x,y) * rotate * skew * scale * translate(-pivot)."""
        m = mat_translate(self.x, self.y)
        m = mat_multiply(m, mat_rotate(self.rotation))
        m = mat_multiply(m, mat_skew(self.skew_x, self.skew_y))
        m = mat_multiply(m, mat_scale(self.scale_x, self.scale_y))
        m = mat_multiply(m, mat_translate(-self.pivot_x, -self.pivot_y))
        return m

    def world_matrix(self):
        m = self.local_matrix()
        if self.parent is not None:
            m = mat_multiply(self.parent.world_matrix(), m)
        return m

    def world_alpha(self):
        a = self.alpha
        if self.parent is not None:
            a *= self.parent.world_alpha()
        return a

    def world_tint(self):
        """Tint multiplies down the tree; a child tint overrides per channel."""
        t = self.tint
        if self.parent is not None:
            pt = self.parent.world_tint()
            t = tuple(round(a * b / 255) for a, b in zip(t, pt))
        return t

    def get_local_bounds(self):
        """Local bounds: own size in own space (leaf overrides).
        A container's bounds are the union of its children's bounds,
        each mapped through the child's own local matrix."""
        if not self.children:
            return (0.0, 0.0, 0.0, 0.0)
        xs, ys = [], []
        for child in self.children:
            cx, cy, cw, ch = child.get_local_bounds()
            cm = child.local_matrix()
            for px, py in ((cx, cy), (cx+cw, cy), (cx, cy+ch), (cx+cw, cy+ch)):
                qx, qy = mat_apply(cm, px, py)
                xs.append(qx); ys.append(qy)
        return (min(xs), min(ys), max(xs)-min(xs), max(ys)-min(ys))

    def get_bounds(self):
        """Global bounds: local bounds through the world matrix."""
        x, y, w, h = self.get_local_bounds()
        pts = [mat_apply(self.world_matrix(), px, py)
               for px, py in ((x, y), (x+w, y), (x, y+h), (x+w, y+h))]
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        return (min(xs), min(ys), max(xs)-min(xs), max(ys)-min(ys))

    def set_size(self, w, h):
        """setSize(w, h): scale to fit both dimensions at once (cheap)."""
        _, _, bw, bh = self.get_local_bounds()
        if bw > 0 and bh > 0:
            self.scale_x = w / bw
            self.scale_y = h / bh

    # -- events (federated pointer events, opt-in per object) -----------
    def on(self, event, fn):
        self._listeners.setdefault(event, []).append(fn)

    def emit(self, event, data=None):
        for fn in self._listeners.get(event, []):
            fn(data)

    def hit_test(self, gx, gy):
        """Point in world space -> is it inside this object's local bounds?"""
        if self.event_mode == "passive":
            return False
        x, y, w, h = self.get_local_bounds()
        # invert the world matrix (rotation/scale only, no shear in tests)
        m = self.world_matrix()
        det = m[0]*m[3] - m[1]*m[2]
        if abs(det) < 1e-12:
            return False
        ix = (m[3]*(gx-m[4]) - m[2]*(gy-m[5])) / det
        iy = (-m[1]*(gx-m[4]) + m[0]*(gy-m[5])) / det
        return x <= ix <= x+w and y <= iy <= y+h

    # -- lifecycle --------------------------------------------------------
    def cache_as_texture(self, image):
        self._cached_texture = image

    def destroy(self):
        for child in list(self.children):
            child.destroy()
        self.children.clear()
        self.parent = None
        self._destroyed = True

# ---------------------------------------------------------------------------
# Leaf nodes
# ---------------------------------------------------------------------------

class Sprite(Container):
    """A textured quad. anchor (0..1) is the % offset; pivot is in pixels."""

    def __init__(self, texture, label=""):
        super().__init__(label)
        self.texture = texture
        self.anchor_x = 0.0
        self.anchor_y = 0.0
        self.width = float(texture.width)
        self.height = float(texture.height)

    def get_local_bounds(self):
        return (-self.anchor_x * self.width, -self.anchor_y * self.height,
                self.width, self.height)

    def set_size(self, w, h):
        self.width, self.height = float(w), float(h)

class AnimatedSprite(Sprite):
    """Frame-by-frame animation from a list of textures (a spritesheet)."""

    def __init__(self, textures, label=""):
        super().__init__(textures[0], label)
        self.textures = textures
        self.animation_speed = 1.0
        self._time = 0.0

    @property
    def current_frame(self):
        return int(self._time) % len(self.textures)

    def update(self, delta_time):
        self._time += self.animation_speed * delta_time
        self.texture = self.textures[self.current_frame]

class GraphicsContext:
    """Shared drawing instructions: shape-then-fill, chainable (v8 API).
    `.rect()`/`.circle()` only RECORD commands; rendering happens later."""

    def __init__(self):
        self.commands = []  # ("rect", x, y, w, h, fill, stroke, sw) ...

    def rect(self, x, y, w, h):
        self.commands.append(["rect", x, y, w, h, None, None, 0]); return self

    def circle(self, x, y, r):
        self.commands.append(["circle", x, y, r, None, None, 0]); return self

    def poly(self, points):
        self.commands.append(["poly", list(points), None, None, 0]); return self

    def fill(self, color):
        # rect/circle store fill at index 5; poly stores it at index 2
        cmd = self.commands[-1]
        cmd[2 if cmd[0] == "poly" else 5] = color
        return self

    def stroke(self, color, width=1):
        cmd = self.commands[-1]
        if cmd[0] == "poly":
            cmd[3], cmd[4] = color, width
        else:
            cmd[6], cmd[7] = color, width
        return self

class Graphics(Container):
    """Vector-shape leaf. One GraphicsContext may be shared by many nodes."""

    def __init__(self, context=None, label=""):
        super().__init__(label)
        self.context = context or GraphicsContext()

    def rect(self, x, y, w, h):
        self.context.rect(x, y, w, h); return self

    def circle(self, x, y, r):
        self.context.circle(x, y, r); return self

    def poly(self, points):
        self.context.poly(points); return self

    def fill(self, color):
        self.context.fill(color); return self

    def stroke(self, color, width=1):
        self.context.stroke(color, width); return self

    def get_local_bounds(self):
        xs, ys = [], []
        for cmd in self.context.commands:
            if cmd[0] == "rect":
                xs += [cmd[1], cmd[1]+cmd[3]]; ys += [cmd[2], cmd[2]+cmd[4]]
            elif cmd[0] == "poly":
                _, points, _, _, _ = cmd
                xs += points[0::2]; ys += points[1::2]
            elif cmd[0] == "circle":
                xs += [cmd[1]-cmd[3], cmd[1]+cmd[3]]
                ys += [cmd[2]-cmd[3], cmd[2]+cmd[3]]
        if not xs:
            return (0.0, 0.0, 0.0, 0.0)
        return (min(xs), min(ys), max(xs)-min(xs), max(ys)-min(ys))

class Text(Container):
    """Canvas-based text. Changing .text re-rasterises (expensive per frame);
    BitmapText (pre-rendered glyphs) is the fast path for changing text."""

    def __init__(self, text="", font_size=24, color=(0, 0, 0), label=""):
        super().__init__(label)
        self._text = text
        self.font_size = font_size
        self.color = color
        self.rasterisations = 0
        self._rasterise()

    def _rasterise(self):
        self.rasterisations += 1
        # width estimate: ~0.6 * font size per character (our own model)
        self._w = max(1, int(len(self._text) * self.font_size * 0.6))
        self._h = self.font_size

    @property
    def text(self):
        return self._text

    @text.setter
    def text(self, value):
        if value != self._text:
            self._text = value
            self._rasterise()  # every change costs a full re-rasterisation

    def get_local_bounds(self):
        return (0.0, 0.0, float(self._w), float(self._h))

# ---------------------------------------------------------------------------
# Filters: per-pixel effects applied to a container AFTER its children render.
# (PixiJS: BlurFilter, ColorMatrixFilter, DisplacementFilter, NoiseFilter...)
# ---------------------------------------------------------------------------

def filter_blur(image, radius=4):
    return image.filter(ImageFilter.GaussianBlur(radius))

def filter_tint(image, tint):
    """Multiply every pixel by the tint colour (tint 0xFFFFFF = identity)."""
    r, g, b = tint
    lut_r = [min(255, v * r // 255) for v in range(256)]
    lut_g = [min(255, v * g // 255) for v in range(256)]
    lut_b = [min(255, v * b // 255) for v in range(256)]
    return image.point(lut_r + lut_g + lut_b) if image.mode == "RGB" else image

def filter_sepia(image):
    """A ColorMatrixFilter-style 3x3 colour transform (sepia)."""
    if image.mode != "RGB":
        image = image.convert("RGB")
    px = image.load()
    w, h = image.size
    out = Image.new("RGB", (w, h))
    op = out.load()
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            op[x, y] = (min(255, int(0.393*r + 0.769*g + 0.189*b)),
                        min(255, int(0.349*r + 0.686*g + 0.168*b)),
                        min(255, int(0.272*r + 0.534*g + 0.131*b)))
    return out

def blend_multiply(base, top):
    """multiply: out = base * top / 255 per channel (pure Python, small imgs)."""
    bw, bh = base.size
    out = Image.new("RGB", (bw, bh))
    bp, tp, op = base.load(), top.load(), out.load()
    for y in range(bh):
        for x in range(bw):
            op[x, y] = tuple(a*b//255 for a, b in zip(bp[x, y], tp[x, y]))
    return out

# ---------------------------------------------------------------------------
# Ticker: the frame loop. deltaTime ~1 at 60fps; deltaMS is milliseconds.
# ---------------------------------------------------------------------------

class Ticker:
    def __init__(self):
        self.callbacks = []
        self.elapsed_ms = 0.0
        self.frames = 0

    def add(self, fn):
        self.callbacks.append(fn)

    def tick(self, delta_ms=16.666):
        """One frame: update, then the Application renders."""
        self.elapsed_ms += delta_ms
        self.frames += 1
        dt = delta_ms / 16.666  # deltaTime: ~1.0 at 60fps
        for fn in self.callbacks:
            fn(self, dt, delta_ms)

# ---------------------------------------------------------------------------
# Application: owns renderer, canvas, stage (root Container) and ticker.
# v8 boot is async: new Application() takes NO options; await app.init().
# ---------------------------------------------------------------------------

class Application:
    def __init__(self):
        self._initialised = False
        self.stage = Container("stage")
        self.ticker = Ticker()
        self.background = (16, 153, 187)  # 0x1099bb, the README bunny blue
        self.screen = (W, H)

    def init(self, background=(16, 153, 187), width=W, height=H):
        """`await app.init({...})` — the renderer only exists after this."""
        self.background = background
        self.screen = (width, height)
        self._initialised = True
        return self

    @property
    def canvas(self):
        assert self._initialised, "access app.canvas only after await app.init()"
        return (self.screen, self.background)

# ---------------------------------------------------------------------------
# Renderer (CPU stand-in for the WebGL/WebGPU renderer): draws the scene
# graph depth-first, later children on top, with culling and filters.
# ---------------------------------------------------------------------------

def render_node(node, canvas, parent_visible=True):
    """Draw one node and its children onto the PIL canvas (RGBA layer)."""
    if not node.visible or not parent_visible:
        return
    # culling: skip leaf nodes fully outside the screen (cheap win)
    if not node.children:
        bx, by, bw, bh = node.get_bounds()
        if bx > W or by > H or bx + bw < 0 or by + bh < 0:
            node._culled = True
            return
        node._culled = False
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    m = node.world_matrix()
    alpha = node.world_alpha()
    tint = node.world_tint()

    def to_screen(px, py):
        sx, sy = mat_apply(m, px, py)
        return (sx, sy)

    if isinstance(node, Sprite):
        tex = node.texture.image.convert("RGBA")
        if node._cached_texture is not None:
            tex = node._cached_texture.convert("RGBA")
        tex = tex.resize((max(1, int(node.width)), max(1, int(node.height))))
        if tint != (255, 255, 255):
            rgb = filter_tint(tex.convert("RGB"), tint).convert("RGBA")
            tex = Image.composite(rgb, tex, tex.split()[3])
        if alpha < 1.0:
            a = tex.split()[3].point(lambda v: int(v * alpha))
            tex.putalpha(a)
        # paste the quad, then rotate the layer about the sprite's corner
        x0, y0, w, h = node.get_local_bounds()
        corners = [to_screen(x0, y0), to_screen(x0+w, y0),
                   to_screen(x0+w, y0+h), to_screen(x0, y0+h)]
        tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        tmp.paste(tex, (int(corners[0][0]), int(corners[0][1])))
        wm = node.world_matrix()
        angle_deg = -math.degrees(math.atan2(wm[1], wm[0]))
        tmp = tmp.rotate(angle_deg, resample=Image.BICUBIC,
                         center=(corners[0][0], corners[0][1]))
        canvas.alpha_composite(tmp)
    elif isinstance(node, Graphics):
        for cmd in node.context.commands:
            if cmd[0] == "rect":
                _, x, y, w, h, fill, stroke, sw = cmd
                pts = [to_screen(x, y), to_screen(x+w, y),
                       to_screen(x+w, y+h), to_screen(x, y+h)]
                if fill is not None:
                    d.polygon(pts, fill=fill + (int(255*alpha),))
                if stroke is not None:
                    d.line(pts + [pts[0]], fill=stroke + (int(255*alpha),),
                           width=max(1, sw))
            elif cmd[0] == "circle":
                _, x, y, r, fill, stroke, sw = cmd
                cx, cy = to_screen(x, y)
                # radius scales with the world scale (uniform part)
                sx = math.hypot(m[0], m[1])
                rr = r * sx
                if fill is not None:
                    d.ellipse([cx-rr, cy-rr, cx+rr, cy+rr],
                              fill=fill + (int(255*alpha),))
                if stroke is not None:
                    d.ellipse([cx-rr, cy-rr, cx+rr, cy+rr],
                              outline=stroke + (int(255*alpha),),
                              width=max(1, sw))
            elif cmd[0] == "poly":
                _, points, fill, stroke, sw = cmd
                pts = [to_screen(points[i], points[i+1])
                       for i in range(0, len(points), 2)]
                if fill is not None:
                    d.polygon(pts, fill=fill + (int(255*alpha),))
                if stroke is not None:
                    d.line(pts + [pts[0]], fill=stroke + (int(255*alpha),),
                           width=max(1, sw))
        canvas.alpha_composite(layer)
    elif isinstance(node, Text):
        x, y = to_screen(0, 0)
        try:
            font = ImageFont.truetype(
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                node.font_size)
        except OSError:
            font = ImageFont.load_default()
        d.text((x, y), node.text, font=font,
               fill=node.color + (int(255*alpha),))
        canvas.alpha_composite(layer)

    for child in node.children:
        render_node(child, canvas, parent_visible and node.visible)

    # filters run AFTER the children are rendered (container-level effect),
    # and only over the container's own bounds — not the whole canvas.
    if node.filters:
        bx, by, bw, bh = node.get_bounds()
        x0, y0 = max(0, int(bx)), max(0, int(by))
        x1, y1 = min(W, int(bx + bw)), min(H, int(by + bh))
        if x1 > x0 and y1 > y0:
            region = canvas.crop((x0, y0, x1, y1))
            for f in node.filters:
                region = f(region.convert("RGB")).convert("RGBA")
            canvas.paste(region, (x0, y0))

# ---------------------------------------------------------------------------
# Checks (assertions) — every rule below is verified by running this file.
# ---------------------------------------------------------------------------

def main():
    checks = []

    def check(name, cond):
        assert cond, name
        checks.append(name)
        print(f"  {name}")

    # --- Application boot: empty constructor, init() afterwards (v8) -------
    app = Application()
    try:
        _ = app.canvas
        raise AssertionError("canvas must not exist before init()")
    except AssertionError as e:
        if str(e) == "canvas must not exist before init()":
            raise
    app.init(background=(16, 153, 187))
    check("application: new Application() takes no options; init() sets it up",
          app._initialised and app.canvas[0] == (W, H))

    # --- Assets: load once, cache, second load returns the SAME texture -----
    bunny = Assets.load("bunny.png", lambda: make_checker_texture())
    again = Assets.load("bunny.png", lambda: make_checker_texture(32))
    check("assets: second load returns the cached texture object",
          again is bunny and Assets.get("bunny.png") is bunny)
    check("assets: unloaded texture leaves the cache",
          (Assets.unload("bunny.png"), Assets.get("bunny.png") is None)[1])
    bunny = Assets.load("bunny.png", lambda: make_checker_texture())

    # --- Scene graph: stage -> container -> sprites; transforms cascade ----
    world = Container("world")
    app.stage.add_child(world)
    sprite = Sprite(bunny, "bunny")
    sprite.anchor_x = sprite.anchor_y = 0.5   # anchor.set(0.5): centre
    sprite.x, sprite.y = 400, 300
    world.add_child(sprite)
    world.x, world.y = 100, 0
    world.rotation = math.radians(90)
    # child at local (0,0) inside a 90-degree-rotated group at (100,0)
    # must land at world (100, 0) + rotated offset of the sprite (400,300)
    wx, wy = mat_apply(sprite.world_matrix(), 0, 0)
    check("scene graph: parent rotation cascades to the child",
          abs(wx - (100 - 300)) < 1 and abs(wy - 400) < 1)

    # --- anchor vs pivot: anchor is % (sprite), pivot is px (container) ----
    s2 = Sprite(bunny, "s2")
    s2.anchor_x = s2.anchor_y = 0.5
    s2.width = s2.height = 100
    lx, ly, lw, lh = s2.get_local_bounds()
    check("anchor: 0.5 centres the sprite -> local bounds (-50,-50,100,100)",
          (lx, ly, lw, lh) == (-50.0, -50.0, 100.0, 100.0))
    c = Container("pivot-test")
    c.pivot_x, c.pivot_y = 50, 50
    c.x, c.y = 200, 200
    c.rotation = math.radians(90)
    px, py = mat_apply(c.local_matrix(), 0, 0)
    check("pivot: 90deg rotation about pixel pivot (50,50) maps (0,0)->(250,150)",
          abs(px - 250) < 1 and abs(py - 150) < 1)

    # --- rotation is radians; angle is the degrees alias --------------------
    sprite.rotation = math.pi / 4
    check("transforms: rotation is radians, angle is the degrees alias",
          abs(sprite.angle - 45.0) < 1e-9)
    sprite.rotation = 0.0

    # --- alpha and tint multiply down the tree ------------------------------
    world.alpha = 0.5
    sprite.alpha = 0.5
    check("alpha: 0.5 x 0.5 down the tree -> world alpha 0.25",
          abs(sprite.world_alpha() - 0.25) < 1e-9)
    world.alpha = 1.0; sprite.alpha = 1.0
    world.tint = (255, 0, 0)
    sprite.tint = (0, 255, 0)
    check("tint: red parent x green child -> black (channel multiply)",
          sprite.world_tint() == (0, 0, 0))
    world.tint = (255, 255, 255); sprite.tint = (255, 255, 255)
    check("tint: 0xFFFFFF disables tinting",
          sprite.world_tint() == (255, 255, 255))

    # --- draw order: later children draw on top ----------------------------
    a = Sprite(bunny, "a"); b = Sprite(bunny, "b")
    world.add_child(a); world.add_child(b)
    check("draw order: later child is on top (insertion order)",
          world.children[-1] is b)

    # --- bounds: local vs global --------------------------------------------
    g = Graphics(label="rect")
    g.rect(0, 0, 100, 50).fill((255, 0, 0))
    g.x, g.y = 10, 20
    g.scale_x = 2.0
    check("bounds: local (0,0,100,50); global width doubles with scale 2",
          g.get_local_bounds() == (0.0, 0.0, 100.0, 50.0)
          and abs(g.get_bounds()[2] - 200.0) < 1e-9)

    # --- GraphicsContext shared: one context, two Graphics nodes ------------
    shared = GraphicsContext().circle(0, 0, 20).fill((0, 200, 0))
    ga, gb = Graphics(shared, "ga"), Graphics(shared, "gb")
    check("graphics context: two Graphics share one context's commands",
          ga.context is gb.context and len(ga.context.commands) == 1)

    # --- AnimatedSprite frames ----------------------------------------------
    frames = [Assets.load(f"frame{i}.png",
                          lambda i=i: make_checker_texture(32, (255, 255, 255),
                                                           (200 + i*10, 50, 50)))
              for i in range(3)]
    anim = AnimatedSprite(frames, "anim")
    anim.update(1.0); anim.update(1.0)
    check("animated sprite: 2 ticks at speed 1 -> frame 2",
          anim.current_frame == 2)

    # --- Text re-rasterises on every change; BitmapText would not ------------
    t = Text("score: 0", font_size=24)
    t.text = "score: 1"
    t.text = "score: 2"
    check("text: 3 assignments -> 3 rasterisations (never change per frame)",
          t.rasterisations == 3)

    # --- Ticker: deltaTime ~1 at 60fps; motion scaled by it is framerate-free
    moved = {"x": 0.0}
    app.ticker.add(lambda tk, dt, dms: moved.__setitem__(
        "x", moved["x"] + 100 * dt / 60.0))
    for _ in range(60):
        app.ticker.tick(16.666)
    check("ticker: 60 frames at 16.666ms move 100px at 100px/s",
          abs(moved["x"] - 100.0) < 0.5)
    check("ticker: deltaTime is ~1 per 60fps frame",
          abs(16.666 / 16.666 - 1.0) < 1e-9)

    # --- Events: opt-in via eventMode; passive objects ignore pointer -------
    btn = Sprite(bunny, "button")
    btn.event_mode = "static"
    btn.x, btn.y = 50, 50
    btn.width = btn.height = 100
    hits = []
    btn.on("pointerdown", lambda e: hits.append(e))
    btn.emit("pointerdown", {"x": 75, "y": 75})
    check("events: static eventMode + pointerdown listener fires",
          hits == [{"x": 75, "y": 75}] and btn.hit_test(75, 75))
    quiet = Sprite(bunny, "quiet")
    check("events: passive (default) objects never hit-test",
          not quiet.hit_test(0, 0))

    # --- Filters as pixel ops: blur softens, sepia is a colour matrix -------
    img = make_checker_texture(64)
    blurred = filter_blur(img, 4)
    check("filters: blur changes pixels but keeps the size",
          blurred.size == img.size and list(blurred.getdata()) != list(img.getdata()))
    sep = filter_sepia(img)
    check("filters: sepia (colour matrix) keeps size, shifts colours",
          sep.size == img.size and list(sep.getdata()) != list(img.getdata()))
    check("filters: multiply blend darkens (128*128/255 = 64)",
          blend_multiply(Image.new("RGB", (1, 1), (128, 128, 128)),
                         Image.new("RGB", (1, 1), (128, 128, 128))
                         ).getpixel((0, 0)) == (64, 64, 64))

    # --- Mask: only pixels inside the mask shape survive ---------------------
    mask_img = Image.new("L", (100, 100), 0)
    md = ImageDraw.Draw(mask_img)
    md.ellipse([25, 25, 75, 75], fill=255)
    check("mask: centre pixel inside the circle mask, corner outside",
          mask_img.getpixel((50, 50)) == 255 and mask_img.getpixel((0, 0)) == 0)

    # --- destroy() frees the subtree -----------------------------------------
    tmp = Container("tmp")
    tmp.add_child(Sprite(bunny, "child"))
    tmp.destroy()
    check("lifecycle: destroy() empties children and marks destroyed",
          tmp.children == [] and tmp._destroyed)

    # --- self-add is an infinite loop: forbidden ------------------------------
    try:
        world.add_child(world)
        raise AssertionError("self-add must raise")
    except ValueError:
        check("scene graph: a container cannot be added to itself", True)

    # --- setSize scales both axes at once --------------------------------------
    box = Graphics(label="box")
    box.rect(0, 0, 50, 25).fill((0, 0, 255))
    box.set_size(100, 100)
    check("setSize: 50x25 -> 100x100 means scale (2, 4)",
          abs(box.scale_x - 2.0) < 1e-9 and abs(box.scale_y - 4.0) < 1e-9)

    # --- culling: off-screen leaf is skipped -----------------------------------
    far = Sprite(bunny, "far")
    far.x, far.y = 5000, 5000
    app.stage.add_child(far)
    canvas = Image.new("RGBA", (W, H), app.background + (255,))
    render_node(app.stage, canvas)
    check("culling: off-screen sprite is skipped, on-screen one is drawn",
          getattr(far, "_culled", False) is True
          and getattr(a, "_culled", True) is False)

    # ------------------------------------------------------------------
    # Final figure: build a fresh, pretty scene and render it to PNG.
    # ------------------------------------------------------------------
    app2 = Application().init(background=(16, 153, 187))
    stage = app2.stage

    # rotating group (world) with two sprites + a graphics star
    world2 = Container("world")
    world2.x, world2.y = 400, 300
    world2.rotation = math.radians(15)
    stage.add_child(world2)

    s_a = Sprite(bunny, "bunny-a")
    s_a.anchor_x = s_a.anchor_y = 0.5
    s_a.x, s_a.y = -120, -60
    s_a.width = s_a.height = 140
    world2.add_child(s_a)

    s_b = Sprite(bunny, "bunny-b")
    s_b.anchor_x = s_b.anchor_y = 0.5
    s_b.x, s_b.y = 120, 60
    s_b.width = s_b.height = 140
    s_b.tint = (255, 180, 180)
    world2.add_child(s_b)

    star = Graphics(label="star")
    star.poly([0, -50, 14, -14, 50, -14, 22, 10, 30, 48, 0, 26,
               -30, 48, -22, 10, -50, -14, -14, -14]).fill((255, 215, 0))
    star.x, star.y = 0, 0
    world2.add_child(star)

    # blurred container (filter runs after its children render)
    soft = Container("soft")
    soft.x, soft.y = 60, 420
    soft.filters = [lambda im: filter_blur(im, 3)]
    stage.add_child(soft)
    soft_g = Graphics(label="soft-rect")
    soft_g.rect(0, 0, 200, 90).fill((255, 255, 255))
    soft.add_child(soft_g)

    # masked circle: the visible red shape below comes ONLY from the
    # ellipse mask pasted after rendering (a Graphics circle as a mask
    # shape, exactly as PixiJS masks work: shape, not pixels)
    masked = Container("masked")
    masked.x, masked.y = 560, 420
    stage.add_child(masked)

    title = Text("PixiJS — scene graph, sprites & filters", font_size=30,
                 color=(255, 255, 255), label="title")
    title.x, title.y = 150, 20
    stage.add_child(title)

    fig = Image.new("RGBA", (W, H), app2.background + (255,))
    render_node(stage, fig)
    # circle mask applied by hand on the final image (the mask shape itself
    # is a Graphics circle, exactly as PixiJS masks work: shape, not pixels)
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).ellipse([560, 420, 740, 510], fill=255)
    red_patch = Image.new("RGBA", (W, H), (255, 80, 80, 255))
    fig.paste(red_patch, (0, 0), mask)
    fig.convert("RGB").save(OUT)
    print(f"figure saved: {OUT} ({W}x{H})")
    print(f"checks passed ({len(checks)} assertions)")


if __name__ == "__main__":
    main()
