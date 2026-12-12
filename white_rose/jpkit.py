"""jp.rubytext + jp.creativesketch — Japanese programming/typography kit.

Original Python implementation informed (own words only, no copied text or
code) by: Ruby/mruby design ideas (everything is an object, blocks passed to
``each``, duck typing, reopenable classes, ``attr_accessor``, main-guard),
Siv3D/DxLib/HSP creative-coding loop shape (init once, then a per-frame
update/draw loop that owns window/input housekeeping), and W3C JLREQ ruby
(furigana) + kinsoku line-breaking requirements. Licences of sources are
noted in the accompanying rules file; nothing here embeds their code.

Three parts:
1. Furigana/ruby layout: ``{base|reading}`` markup -> positioned runs.
   ``{漢字|かん/じ}`` = mono-ruby (one reading per base character, breakable
   between base characters); ``{漢字|かんじ}`` = group-ruby (one reading for
   the whole run, unbreakable). Annotation size is half the base size,
   centred (nakatsuki) in horizontal writing, no overhang onto neighbours
   (simple-ruby style: the unit widens instead), group-ruby short readings
   are distributed with the JIS 1:2:1 edge/inter-character spacing ratio.
   Kinsoku-lite: a line never starts with closing punctuation / small kana /
   prolonged-sound mark and never ends with an opening bracket; the breaker
   pulls the offending character back (or pushes the opener forward).
2. Creative-coding sketch API (Siv3D/DxLib style): subclass ``Sketch`` with
   ``setup``/``update``/``draw``, draw shapes with easing + a seeded RNG,
   render frames headlessly to a PNG contact sheet.
3. Ruby/mruby bridge: generate an equivalent Ruby script (class +
   ``attr_accessor`` + ``each`` block + ``__FILE__ == $0`` guard) from a small
   scene spec and structurally validate it. No Ruby binary is required or
   invoked; generated text is meant to run under MRI Ruby or mruby/mrbc.
"""

import math
import random
import re
from pathlib import Path

CAPABILITY_RUBYTEXT = "jp.rubytext"
CAPABILITY_SKETCH = "jp.creativesketch"

# Kinsoku-lite character classes (own selection, JLREQ-shaped).
NO_LINE_START = set("」』）〕］｝、。，．・：；？！ーぁぃぅぇぉっゃゅょゎァィゥェォッャュョヮ々ゝゞ")
NO_LINE_END = set("「『（〔［｛")

_FONT_CANDIDATES = (
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
)


# ---------------------------------------------------------------- furigana
def parse_ruby(markup):
    """Parse ``{base|reading}`` / ``{base|r1/r2}`` markup into tokens.

    Returns list of dicts: {base, reading|None, mode: plain|mono|group}.
    Mono readings are stored as a list aligned to base characters.
    """
    if not isinstance(markup, str) or not markup:
        raise ValueError("markup must be a non-empty string")
    tokens, i, plain = [], 0, []

    def flush():
        if plain:
            tokens.append({"base": "".join(plain), "reading": None, "mode": "plain"})
            plain.clear()

    while i < len(markup):
        ch = markup[i]
        if ch == "{":
            end = markup.find("}", i)
            if end < 0:
                raise ValueError("unclosed { in ruby markup")
            inner = markup[i + 1:end]
            if inner.count("|") != 1:
                raise ValueError("ruby markup needs exactly one | : {base|reading}")
            base, reading = inner.split("|")
            if not base or not reading:
                raise ValueError("ruby base and reading must both be non-empty")
            flush()
            if "/" in reading:
                parts = reading.split("/")
                if len(parts) != len(base) or any(not p for p in parts):
                    raise ValueError("mono-ruby needs one reading per base character")
                tokens.append({"base": base, "reading": parts, "mode": "mono"})
            else:
                tokens.append({"base": base, "reading": reading, "mode": "group"})
            i = end + 1
        elif ch == "}":
            raise ValueError("unmatched } in ruby markup")
        else:
            plain.append(ch)
            i += 1
    flush()
    return tokens


def _units(tokens):
    """Break tokens into line-breakable units (mono splits per base char)."""
    units = []
    for tok in tokens:
        if tok["mode"] == "mono":
            for base_ch, reading in zip(tok["base"], tok["reading"]):
                units.append({"base": base_ch, "reading": reading, "mode": "mono"})
        elif tok["mode"] == "group":
            units.append(dict(tok))
        else:
            for ch in tok["base"]:
                units.append({"base": ch, "reading": None, "mode": "plain"})
    return units


def _unit_width(unit):
    """Width in em: base chars are 1em, ruby chars 0.5em; no overhang."""
    base_w = float(len(unit["base"]))
    if not unit["reading"]:
        return base_w
    return max(base_w, 0.5 * len(unit["reading"]))


def _distribute(start, span, count, char_w):
    """Positions for `count` chars of width char_w spread over span.

    JIS-style balance: edge gaps are half the inter-character gaps (1:2:1).
    Returns list of x offsets. Falls back to solid centring if no slack.
    """
    solid = count * char_w
    slack = span - solid
    if count == 1 or slack <= 0:
        first = start + max(0.0, slack) / 2
        return [first + k * char_w for k in range(count)]
    unit = slack / (2 * (count - 1) + 2)  # edge=1u, gaps=2u
    return [start + unit + k * (char_w + 2 * unit) for k in range(count)]


def layout_ruby(markup, max_width_em=12.0):
    """Lay out ruby markup into lines of positioned runs (units in em).

    Each run: {base, reading, mode, x, width, base_x, ruby_chars:[{ch,x}]}.
    Line height reserves 0.5em above the base for the annotation.
    """
    if not (isinstance(max_width_em, (int, float)) and max_width_em >= 2):
        raise ValueError("max_width_em must be a number >= 2")
    units = _units(parse_ruby(markup))
    lines, cur, cur_w = [], [], 0.0
    for unit in units:
        w = _unit_width(unit)
        if cur and cur_w + w > max_width_em:
            # Kinsoku: never start a line with closing/small-kana chars —
            # pull such a unit back onto the current line (allowed overflow).
            if unit["base"][0] in NO_LINE_START:
                cur.append(unit); cur_w += w; continue
            # Never end a line with an opening bracket: push it forward.
            if cur[-1]["base"][-1] in NO_LINE_END and len(cur) > 1:
                opener = cur.pop()
                lines.append(cur)
                cur, cur_w = [opener], _unit_width(opener)
            else:
                lines.append(cur)
                cur, cur_w = [], 0.0
        cur.append(unit); cur_w += w
    if cur:
        lines.append(cur)

    out_lines = []
    for line in lines:
        runs, x = [], 0.0
        for unit in line:
            w = _unit_width(unit)
            base_w = float(len(unit["base"]))
            base_x = x + (w - base_w) / 2
            ruby_chars = []
            if unit["reading"]:
                if unit["mode"] == "group" and len(unit["reading"]) * 0.5 < w:
                    xs = _distribute(x, w, len(unit["reading"]), 0.5)
                else:  # mono / long group: solid, centred (nakatsuki)
                    start = x + (w - 0.5 * len(unit["reading"])) / 2
                    xs = [start + 0.5 * k for k in range(len(unit["reading"]))]
                ruby_chars = [{"ch": c, "x": round(px, 4)}
                              for c, px in zip(unit["reading"], xs)]
            runs.append({"base": unit["base"], "reading": unit["reading"],
                         "mode": unit["mode"], "x": round(x, 4),
                         "width": round(w, 4), "base_x": round(base_x, 4),
                         "ruby_chars": ruby_chars})
            x += w
        out_lines.append({"width_em": round(x, 4), "runs": runs})
    return {"lines": out_lines, "line_count": len(out_lines),
            "ruby_ratio": 0.5, "annotation_side": "above"}


def _japanese_font(size):
    from PIL import ImageFont
    for path in _FONT_CANDIDATES:
        if Path(path).exists():
            try:  # TTC index 2 is the JP face in Noto CJK collections
                return ImageFont.truetype(path, size, index=2), path
            except Exception:
                return ImageFont.truetype(path, size), path
    return ImageFont.load_default(), None


def render_ruby_png(markup, out_path, max_width_em=12.0, base_px=64):
    """Render laid-out furigana text to a new PNG; returns layout + font info."""
    from PIL import Image, ImageDraw
    out = Path(out_path)
    if out.suffix.lower() != ".png" or out.exists():
        raise ValueError("choose a new PNG output path")
    layout = layout_ruby(markup, max_width_em)
    ruby_px = base_px // 2
    line_h = int(base_px * 1.9)
    width = int(max(l["width_em"] for l in layout["lines"]) * base_px) + base_px
    height = line_h * layout["line_count"] + base_px // 2
    img = Image.new("RGB", (width, height), (253, 250, 243))
    draw = ImageDraw.Draw(img)
    base_font, font_path = _japanese_font(base_px)
    ruby_font, _ = _japanese_font(ruby_px)
    margin = base_px // 2
    for li, line in enumerate(layout["lines"]):
        top = margin // 2 + li * line_h
        base_y = top + ruby_px + 4
        for run in line["runs"]:
            for k, ch in enumerate(run["base"]):
                draw.text((margin + (run["base_x"] + k) * base_px, base_y),
                          ch, font=base_font, fill=(30, 30, 40))
            for rc in run["ruby_chars"]:
                draw.text((margin + rc["x"] * base_px, top), rc["ch"],
                          font=ruby_font, fill=(178, 34, 52))
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
    return {"path": str(out), "font": font_path, "size": [width, height],
            "layout": layout}


# ------------------------------------------------------------------- sketch
def ease(name, t):
    t = min(1.0, max(0.0, float(t)))
    table = {
        "linear": t,
        "in_quad": t * t,
        "out_quad": 1 - (1 - t) ** 2,
        "in_out": t * t * (3 - 2 * t),
        "out_back": 1 + 2.70158 * (t - 1) ** 3 + 1.70158 * (t - 1) ** 2,
        "out_bounce": _out_bounce(t),
    }
    if name not in table:
        raise ValueError("unknown easing: " + str(name))
    return table[name]


def _out_bounce(t):
    n, d = 7.5625, 2.75
    if t < 1 / d: return n * t * t
    if t < 2 / d: t -= 1.5 / d; return n * t * t + 0.75
    if t < 2.5 / d: t -= 2.25 / d; return n * t * t + 0.9375
    t -= 2.625 / d; return n * t * t + 0.984375


class Sketch:
    """Siv3D/DxLib-style loop: setup once, then update+draw per frame.

    Subclasses override setup/update/draw. The framework owns the loop and
    the canvas (the housekeeping Siv3D's System::Update hides); time is
    frame/fps like Scene::Time(). Deterministic via a seeded RNG.
    """

    def __init__(self, width=480, height=320, fps=30, seed=7,
                 background=(16, 20, 38)):
        if not (64 <= width <= 1920 and 64 <= height <= 1920):
            raise ValueError("sketch size out of range")
        self.width, self.height, self.fps = width, height, fps
        self.background = background
        self.rng = random.Random(seed)
        self.frame = 0
        self._draw = None

    @property
    def time(self):
        return self.frame / self.fps

    # hooks ---------------------------------------------------------------
    def setup(self): pass
    def update(self): pass
    def draw(self): pass

    # drawing primitives (valid inside draw) ------------------------------
    def circle(self, x, y, r, color, outline=None, width=1):
        self._draw.ellipse([x - r, y - r, x + r, y + r], fill=color,
                           outline=outline, width=width)

    def rect(self, x, y, w, h, color, outline=None, width=1):
        self._draw.rectangle([x, y, x + w, y + h], fill=color,
                             outline=outline, width=width)

    def line(self, x1, y1, x2, y2, color, width=2):
        self._draw.line([x1, y1, x2, y2], fill=color, width=width)

    def polygon(self, points, color, outline=None):
        self._draw.polygon(points, fill=color, outline=outline)

    def text(self, x, y, s, color=(240, 240, 240), size=20):
        font, _ = _japanese_font(size)
        self._draw.text((x, y), s, font=font, fill=color)

    # loop ------------------------------------------------------------------
    def run_frames(self, frames):
        from PIL import Image, ImageDraw
        if not (1 <= frames <= 600):
            raise ValueError("frames must be 1..600")
        self.setup()
        images = []
        for f in range(frames):
            self.frame = f
            self.update()
            img = Image.new("RGB", (self.width, self.height), self.background)
            self._draw = ImageDraw.Draw(img, "RGBA")
            self.draw()
            self._draw = None
            images.append(img)
        return images

    def contact_sheet(self, out_path, frames=12, cols=4):
        out = Path(out_path)
        if out.suffix.lower() != ".png" or out.exists():
            raise ValueError("choose a new PNG output path")
        images = self.run_frames(frames)
        rows = math.ceil(frames / cols)
        from PIL import Image
        sheet = Image.new("RGB", (cols * self.width, rows * self.height),
                          (24, 24, 24))
        for i, img in enumerate(images):
            sheet.paste(img, ((i % cols) * self.width, (i // cols) * self.height))
        out.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(out)
        return {"path": str(out), "frames": frames, "cols": cols,
                "size": [sheet.width, sheet.height]}


class SakuraSketch(Sketch):
    """Seeded demo: falling petals + easing sun, furigana caption."""

    def setup(self):
        self.petals = [{"x": self.rng.uniform(0, self.width),
                        "y": self.rng.uniform(0, self.height),
                        "s": self.rng.uniform(7, 14),
                        "v": self.rng.uniform(28, 62),
                        "ph": self.rng.uniform(0, 6.28)} for _ in range(46)]

    def update(self):
        dt = 1 / self.fps
        for p in self.petals:
            p["y"] += p["v"] * dt
            p["x"] += math.sin(self.time * 1.7 + p["ph"]) * 22 * dt
            if p["y"] > self.height + 12:
                p["y"], p["x"] = -12, self.rng.uniform(0, self.width)

    def draw(self):
        t = ease("out_quad", min(1.0, self.time / 1.6))
        sun_y = self.height * 0.78 - t * self.height * 0.42
        self.circle(self.width * 0.72, sun_y, 44, (232, 92, 92))
        self.rect(0, self.height * 0.8, self.width, self.height * 0.2,
                  (34, 52, 44))
        for p in self.petals:
            sway = math.sin(self.time * 2.4 + p["ph"]) * 0.5
            pts = [(p["x"] + p["s"] * math.cos(a + sway),
                    p["y"] + p["s"] * 0.62 * math.sin(a + sway))
                   for a in (0, 1.57, 3.14, 4.71)]
            self.polygon(pts, (247, 183, 205, 225))
        self.text(18, 14, "桜", (255, 240, 245), size=40)
        self.text(24, 8, "さくら", (255, 183, 205), size=18)


# -------------------------------------------------------------- Ruby bridge
def ruby_script(spec):
    """Generate Ruby/mruby script text from a small scene spec.

    spec: {title, shapes:[{kind: circle|rect, x,y,r|w,h,color}], frames}
    Uses Ruby idioms from the quickstart: class + attr_accessor + initialize,
    iteration via each with a block, duck-typed shape hashes, main guard.
    The same text is mruby-compatible (no stdlib requires); compile with
    ``mrbc`` for bytecode or run with MRI ``ruby``.
    """
    if not isinstance(spec, dict) or set(spec) - {"title", "shapes", "frames"}:
        raise ValueError("spec accepts title?, shapes, frames?")
    shapes = spec.get("shapes")
    if not isinstance(shapes, list) or not 1 <= len(shapes) <= 64:
        raise ValueError("shapes must list 1..64 shapes")
    title = spec.get("title", "White Rose scene")
    if not isinstance(title, str) or any(c in title for c in '"\\\n'):
        raise ValueError("title must be a simple string")
    frames = spec.get("frames", 60)
    if type(frames) is not int or not 1 <= frames <= 3600:
        raise ValueError("frames must be an int in 1..3600")
    rows = []
    for s in shapes:
        if not isinstance(s, dict):
            raise ValueError("each shape must be an object")
        kind = s.get("kind")
        nums = {}
        for key in ("x", "y", "r", "w", "h"):
            if key in s:
                if not isinstance(s[key], (int, float)):
                    raise ValueError("shape geometry must be numeric")
                nums[key] = s[key]
        color = s.get("color", "white")
        if not isinstance(color, str) or not re.fullmatch(r"[a-z_]+", color):
            raise ValueError("color must be a simple symbol name")
        if kind == "circle" and {"x", "y", "r"} <= set(nums):
            rows.append(f'      {{ kind: :circle, x: {nums["x"]}, y: {nums["y"]}, '
                        f'r: {nums["r"]}, color: :{color} }}')
        elif kind == "rect" and {"x", "y", "w", "h"} <= set(nums):
            rows.append(f'      {{ kind: :rect, x: {nums["x"]}, y: {nums["y"]}, '
                        f'w: {nums["w"]}, h: {nums["h"]}, color: :{color} }}')
        else:
            raise ValueError("shape needs kind circle{x,y,r} or rect{x,y,w,h}")
    body = ",\n".join(rows)
    return f'''# frozen_string_literal: true
# Generated by White Rose jpkit. Runs under MRI Ruby or mruby (mrbc for bytecode).

class Scene
  attr_accessor :title, :shapes, :frames

  def initialize(title, shapes, frames = 60)
    @title = title
    @shapes = shapes
    @frames = frames
  end

  # Duck typing: anything responding to each can drive the frame loop.
  def run
    @frames.times do |frame|
      @shapes.each do |shape|
        draw(shape, frame)
      end
    end
  end

  def draw(shape, frame)
    case shape[:kind]
    when :circle
      puts "frame #{{frame}} circle #{{shape[:x]}},#{{shape[:y]}} r=#{{shape[:r]}} #{{shape[:color]}}"
    when :rect
      puts "frame #{{frame}} rect #{{shape[:x]}},#{{shape[:y]}} #{{shape[:w]}}x#{{shape[:h]}} #{{shape[:color]}}"
    end
  end
end

if __FILE__ == $0
  scene = Scene.new("{title}", [
{body}
  ], {frames})
  scene.run
end
'''


def validate_ruby_script(text):
    """Structural validation without a Ruby binary (balanced blocks etc.)."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("script text required")
    errors, stack = [], []
    openers = {"class", "module", "def", "if", "unless", "case", "begin",
               "while", "until", "for"}
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if "\t" in raw:
            errors.append(f"line {lineno}: tab indentation")
        word = re.split(r"[\s(]", line, 1)[0]
        if word in openers and not re.search(r"\bend\b\s*$", line):
            # modifier if/unless (expr if cond) does not open a block
            if word in ("if", "unless") and not line.startswith(word + " "):
                pass
            elif word in ("if", "unless") and "=" in line.split(word)[0]:
                pass
            else:
                stack.append((word, lineno))
        if re.search(r"\bdo\b(\s*\|[^|]*\|)?\s*$", line):
            stack.append(("do", lineno))
        if line == "end" or line.startswith("end "):
            if stack:
                stack.pop()
            else:
                errors.append(f"line {lineno}: end without opener")
    for word, lineno in stack:
        errors.append(f"line {lineno}: {word} never closed with end")
    checks = {
        "balanced_blocks": not stack and not any("end" in e for e in errors),
        "main_guard": "if __FILE__ == $0" in text,
        "attr_accessor": "attr_accessor" in text,
        "each_block": bool(re.search(r"\.each\s+do\s*\|", text)),
        "no_tabs": "\t" not in text,
    }
    return {"ok": all(checks.values()) and not errors,
            "checks": checks, "errors": errors}


# ------------------------------------------------------------- capabilities
def rubytext(payload):
    """jp.rubytext payload: {markup, max_width_em?, out_png?}"""
    if not isinstance(payload, dict) or set(payload) - {"markup", "max_width_em", "out_png"}:
        raise ValueError("payload accepts markup, max_width_em?, out_png?")
    markup = payload.get("markup")
    width = payload.get("max_width_em", 12.0)
    result = {"capability": CAPABILITY_RUBYTEXT,
              "layout": layout_ruby(markup, width)}
    if payload.get("out_png"):
        result["png"] = render_ruby_png(markup, payload["out_png"], width)
    return result


def creativesketch(payload):
    """jp.creativesketch payload: {frames?, seed?, out_png?, ruby_spec?}"""
    if not isinstance(payload, dict) or set(payload) - {"frames", "seed", "out_png", "ruby_spec"}:
        raise ValueError("payload accepts frames?, seed?, out_png?, ruby_spec?")
    frames = payload.get("frames", 12)
    seed = payload.get("seed", 7)
    if type(seed) is not int:
        raise ValueError("seed must be an integer")
    sketch = SakuraSketch(seed=seed)
    result = {"capability": CAPABILITY_SKETCH, "frames": frames, "seed": seed}
    if payload.get("out_png"):
        result["contact_sheet"] = sketch.contact_sheet(payload["out_png"], frames)
    else:
        result["rendered"] = len(sketch.run_frames(frames))
    if payload.get("ruby_spec") is not None:
        script = ruby_script(payload["ruby_spec"])
        result["ruby_script"] = script
        result["ruby_validation"] = validate_ruby_script(script)
    return result


HANDLERS = {"jp.rubytext": rubytext, "jp.creativesketch": creativesketch}
INFO = {
    "jp.rubytext": (
        "تنضيد فوريغانا ياباني: mono/group ruby بنصف الحجم وتوزيع 1:2:1 وقواعد kinsoku، مواضع محسوبة وإثبات PNG بخط ياباني حقيقي (furigana ruby JLREQ kinsoku Japanese typography)",
        "markup, max_width_em?, out_png?"),
    "jp.creativesketch": (
        "سكتش برمجة إبداعية بأسلوب Siv3D/DxLib (setup/update/draw، easing، بذرة حتمية) إلى ورقة إطارات PNG، مع توليد سكربت Ruby/mruby مكافئ من مواصفة مشهد والتحقق البنيوي منه دون تشغيل Ruby (Siv3D DxLib Ruby mruby creative coding)",
        "frames?, seed?, out_png?, ruby_spec?"),
}
