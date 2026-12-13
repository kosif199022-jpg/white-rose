"""Deterministic look/theme system + record ledger for the Living Pen.

Distils the *ideas* of the owner's ``moon`` repository
(kosif199022-jpg/moon; lesson ``teach/repos/moon-repo.md``, 37 rules)
as original from-scratch Python. No code is copied from the source
repository and nothing from it is imported.

Licence of the source repo: NONE DECLARED (no LICENSE file in the
repo root, no licence field in any package.json; the root and the
``@moon/api`` / ``@moon/domain`` packages are marked ``"private":
true``). The repo is therefore treated as all-rights-reserved: only
ideas are re-implemented here, in our own words and code.

Two honest facts about the source, recorded here so the catalogue is
not misattributed:
- The repo's GitHub *description* advertises "100 themes" ("السحاب
  الأبيض — استوديو مالي سينمائي فائق: ... 100 ثيم ..."), but the code
  itself (51 files, fully read for the lesson) implements exactly ONE
  look: a single design-token set (spacing 4-48px, one radius 10px,
  one shadow, one primary colour + neutrals + three alert tones, IBM
  Plex Sans Arabic + IBM Plex Mono). There are no 100 themes in the
  code to copy.
- So the 100-theme catalogue below is OUR original construction for
  the Pen: 10 families x 10 variants, every theme derived
  deterministically from moon's token discipline (one primary +
  neutrals + three alert tones + a moon accent, radius 10px, the two
  fonts, numbers LTR tabular). Theme 001 reproduces moon's own token
  values verbatim as documented data; the other 99 are generated
  from them by fixed, seeded rules — never hand-copied from anywhere.

Also distilled from moon (generic, NOT finance code):
- the deterministic-ledger pattern (lesson rules 19 and 22): an
  append-only hash-chained event log, and canonical (key-sorted)
  JSON hashed with SHA-256, so the same record always hashes the
  same way and any tampering is detectable. Here it is a generic
  record/verify helper for Pen production runs — no accounting, no
  trial balance, no materiality, no audit opinion anywhere in it.
"""

from __future__ import annotations

import hashlib
import json
import math

__version__ = "pen.moon-themes.v1"
LEDGER_ENGINE = "pen.ledger.v1"

# ---------------------------------------------------------------- validation

MAX_TEXT = 200
MAX_ITEMS = 1000


class ThemeError(ValueError):
    """Invalid input to a theme/ledger op."""


def _clamp(value, low, high):
    return max(low, min(high, value))


def _hex(rgb):
    r, g, b = (int(round(_clamp(c, 0, 255))) for c in rgb)
    return f"#{r:02X}{g:02X}{b:02X}"


def _hsl_to_rgb(h, s, lightness):
    """h in [0, 360), s and lightness in [0, 1]. Own implementation."""
    h = h % 360.0
    c = (1 - abs(2 * lightness - 1)) * s
    x = c * (1 - abs((h / 60.0) % 2 - 1))
    m = lightness - c / 2
    if h < 60:
        r, g, b = c, x, 0
    elif h < 120:
        r, g, b = x, c, 0
    elif h < 180:
        r, g, b = 0, c, x
    elif h < 240:
        r, g, b = 0, x, c
    elif h < 300:
        r, g, b = x, 0, c
    else:
        r, g, b = c, 0, x
    return tuple((v + m) * 255 for v in (r, g, b))


def _seeded(key):
    """Deterministic 0..1 value from a string key (SHA-256, first 8 bytes)."""
    digest = hashlib.sha256(str(key).encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big") / 2**64


# ---------------------------------------------------------------- moon tokens

# Moon's own design tokens, as documented data from public/styles.css:
# one radius, one shadow, one primary + neutrals + three alert tones.
MOON_TOKENS = {
    "night": "#0E1830",
    "night_2": "#1C2A47",
    "night_3": "#2B3B5C",
    "paper": "#F1F4F8",
    "panel": "#FFFFFF",
    "ink": "#16202F",
    "ink_soft": "#59647C",
    "ink_faint": "#8A93A6",
    "line": "#DCE2EC",
    "line_soft": "#EAEEF4",
    "primary": "#2E4F94",
    "primary_deep": "#1F3A73",
    "tint": "#E7EDF9",
    "moon": "#EFEAD9",
    "ok": "#1D6A4C",
    "ok_tint": "#E4F1EA",
    "warn": "#9A5F14",
    "warn_tint": "#FAF0DF",
    "stop": "#A02B26",
    "stop_tint": "#FAE9E8",
}

RADIUS_PX = 10
SPACING_PX = (4, 8, 12, 16, 24, 32, 48)
FONT_TEXT = "IBM Plex Sans Arabic"
FONT_MONO = "IBM Plex Mono"

# 10 families x 10 variants = 100 themes. Each family fixes a base hue
# and a mood (light/dark + warm/cool); each variant rotates the hue and
# shifts lightness deterministically from its own seeded key.
FAMILIES = (
    ("white-cloud", 222, "light", "moon itself: cool paper, deep night ink"),
    ("night-moon", 222, "dark", "moon tokens inverted: night paper, moon ink"),
    ("desert-dusk", 32, "light", "warm sand paper, rust primary"),
    ("olive-grove", 92, "light", "muted green paper, deep olive ink"),
    ("ink-wash", 210, "light", "grey-blue wash, near-black ink"),
    ("rose-dawn", 348, "light", "pale rose paper, wine primary"),
    ("teal-depth", 178, "dark", "deep teal night, pale aqua ink"),
    ("ember-night", 18, "dark", "charcoal ember night, warm amber accent"),
    ("forest-floor", 140, "light", "pale sage paper, forest primary"),
    ("violet-hour", 268, "dark", "dusk violet night, lavender accent"),
)

VARIANT_NAMES = (
    "first-light", "high-noon", "low-sun", "blue-hour", "overcast",
    "golden", "silver", "deep", "soft", "vivid",
)


def _theme(theme_id):
    """Build theme *theme_id* (1..100) deterministically."""
    if not isinstance(theme_id, int) or isinstance(theme_id, bool) \
            or not 1 <= theme_id <= 100:
        raise ThemeError("theme_id must be an int in [1, 100]")
    family_idx = (theme_id - 1) // 10
    variant_idx = (theme_id - 1) % 10
    family, base_hue, mood, note = FAMILIES[family_idx]
    variant = VARIANT_NAMES[variant_idx]
    name = f"{family}-{variant}"
    seed = _seeded(f"moon-theme:{theme_id}:{name}")

    if theme_id == 1:
        # Theme 001 IS moon's own token set, reproduced as data.
        palette = dict(MOON_TOKENS)
        grading = {"warmth": 0.0, "saturation": 1.0, "contrast": 1.0,
                   "vignette": 0.0, "grain": 0.0}
    else:
        hue = (base_hue + (variant_idx - 4.5) * 6.0 + (seed - 0.5) * 8.0) % 360
        dark = mood == "dark"
        paper_l = 0.10 if dark else 0.93
        ink_l = 0.92 if dark else 0.10
        primary_l = 0.62 if dark else 0.36
        paper = _hsl_to_rgb(hue, 0.14 if dark else 0.18, paper_l)
        panel = _hsl_to_rgb(hue, 0.10, paper_l + (0.05 if dark else 0.04))
        ink = _hsl_to_rgb(hue, 0.30 if dark else 0.35, ink_l)
        ink_soft = _hsl_to_rgb(hue, 0.18, ink_l + (-0.22 if dark else 0.28))
        ink_faint = _hsl_to_rgb(hue, 0.12, ink_l + (-0.38 if dark else 0.45))
        line = _hsl_to_rgb(hue, 0.14, paper_l + (0.16 if dark else -0.10))
        primary = _hsl_to_rgb(hue, 0.55, primary_l)
        primary_deep = _hsl_to_rgb(hue, 0.60, primary_l - 0.10)
        tint = _hsl_to_rgb(hue, 0.45, paper_l + (0.10 if dark else -0.04))
        moon_accent = _hsl_to_rgb((hue + 48) % 360, 0.45, 0.85 if dark else 0.88)
        palette = {
            "night": _hex(_hsl_to_rgb(hue, 0.45, 0.10)),
            "night_2": _hex(_hsl_to_rgb(hue, 0.40, 0.18)),
            "night_3": _hex(_hsl_to_rgb(hue, 0.35, 0.26)),
            "paper": _hex(paper),
            "panel": _hex(panel),
            "ink": _hex(ink),
            "ink_soft": _hex(ink_soft),
            "ink_faint": _hex(ink_faint),
            "line": _hex(line),
            "line_soft": _hex(_hsl_to_rgb(hue, 0.12, paper_l + (0.12 if dark else -0.06))),
            "primary": _hex(primary),
            "primary_deep": _hex(primary_deep),
            "tint": _hex(tint),
            "moon": _hex(moon_accent),
            # Alert tones stay hue-anchored (green/amber/red) per moon's
            # discipline: one tone each, lightened for dark moods.
            "ok": _hex(_hsl_to_rgb(155, 0.55, 0.55 if dark else 0.30)),
            "ok_tint": _hex(_hsl_to_rgb(155, 0.35, 0.88 if dark else 0.92)),
            "warn": _hex(_hsl_to_rgb(36, 0.70, 0.60 if dark else 0.34)),
            "warn_tint": _hex(_hsl_to_rgb(36, 0.55, 0.88 if dark else 0.94)),
            "stop": _hex(_hsl_to_rgb(4, 0.60, 0.60 if dark else 0.36)),
            "stop_tint": _hex(_hsl_to_rgb(4, 0.50, 0.88 if dark else 0.94)),
        }
        grading = {
            "warmth": round((seed - 0.5) * 0.4, 3),
            "saturation": round(0.9 + seed * 0.25, 3),
            "contrast": round(0.95 + (variant_idx % 3) * 0.05, 3),
            "vignette": round(0.05 + (variant_idx % 4) * 0.03, 3),
            "grain": round(0.01 * (variant_idx % 5), 3),
        }
    return {
        "id": theme_id,
        "name": name,
        "family": family,
        "mood": mood,
        "family_note": note,
        "variant": variant,
        "palette": palette,
        "grading": grading,
        "typography": {
            "font": FONT_TEXT,
            "mono": FONT_MONO,
            "numbers": "LTR tabular-nums",
            "note": "Arabic first in Plex Sans Arabic; figures in Plex Mono, LTR.",
        },
        "radius_px": RADIUS_PX,
        "spacing_px": list(SPACING_PX),
        "source": "moon token discipline; theme 001 is moon's own tokens",
    }


def get_theme(theme_id_or_name):
    """Theme by id (1..100) or by name, e.g. ``get_theme('desert-dusk-golden')``."""
    if isinstance(theme_id_or_name, int) and not isinstance(theme_id_or_name, bool):
        return _theme(theme_id_or_name)
    if isinstance(theme_id_or_name, str):
        name = theme_id_or_name.strip().lower()
        for theme_id in range(1, 101):
            if _theme(theme_id)["name"] == name:
                return _theme(theme_id)
        raise ThemeError(f"unknown theme name: {theme_id_or_name!r}")
    raise ThemeError("theme must be an int id or a name string")


def list_themes(family=None, mood=None):
    """All 100 themes (or one family / mood). Names are unique."""
    themes = [_theme(i) for i in range(1, 101)]
    if family is not None:
        if family not in {f[0] for f in FAMILIES}:
            raise ThemeError(f"unknown family: {family!r}")
        themes = [t for t in themes if t["family"] == family]
    if mood is not None:
        if mood not in ("light", "dark"):
            raise ThemeError("mood must be 'light' or 'dark'")
        themes = [t for t in themes if t["mood"] == mood]
    return themes


def theme_css(theme):
    """CSS custom-property block for a theme (for Pen HTML/report output)."""
    if not isinstance(theme, dict) or "palette" not in theme:
        raise ThemeError("theme must be a theme dict from get_theme()")
    lines = [":root {"]
    for key, value in theme["palette"].items():
        lines.append(f"  --{key.replace('_', '-')}: {value};")
    lines.append(f"  --r: {theme['radius_px']}px;")
    lines.append(f"  --font: \"{theme['typography']['font']}\", sans-serif;")
    lines.append(f"  --mono: \"{theme['typography']['mono']}\", monospace;")
    lines.append("}")
    return "\n".join(lines)


def apply_theme_to_image(image, theme):
    """Grade a PIL RGB image with a theme's grading parameters.

    Deterministic: warmth shifts red/blue, saturation scales colour
    away from grey, contrast pivots on mid-grey, vignette darkens the
    corners. Returns a new image; the input is untouched.
    """
    try:
        import numpy as np
        from PIL import Image
    except ImportError as exc:  # pragma: no cover
        raise ThemeError("PIL and numpy are required to grade images") from exc
    if not isinstance(image, Image.Image):
        raise ThemeError("image must be a PIL Image")
    if not isinstance(theme, dict) or "grading" not in theme:
        raise ThemeError("theme must be a theme dict from get_theme()")
    grading = theme["grading"]
    arr = np.asarray(image.convert("RGB"), dtype=np.float64) / 255.0
    warmth = grading["warmth"]
    arr[..., 0] = _clamp_arr(arr[..., 0] + warmth * 0.08)
    arr[..., 2] = _clamp_arr(arr[..., 2] - warmth * 0.08)
    grey = arr.mean(axis=2, keepdims=True)
    arr = grey + (arr - grey) * grading["saturation"]
    arr = 0.5 + (arr - 0.5) * grading["contrast"]
    vig = grading["vignette"]
    if vig:
        h, w = arr.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w]
        dist = (((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / 2
        arr *= (1.0 - vig * dist)[..., None]
    grain = grading["grain"]
    if grain:
        rng = np.random.default_rng(theme["id"])
        arr = arr + rng.normal(0, grain, arr.shape[:2])[..., None]
    arr = _clamp_arr(arr)
    return Image.fromarray((arr * 255).astype("uint8"), "RGB")


def _clamp_arr(values):
    import numpy as np
    return np.clip(values, 0.0, 1.0)


# ---------------------------------------------------------------- ledger

def canonical_json(record):
    """Canonical JSON: keys sorted recursively, the form that is hashed."""
    if not isinstance(record, dict):
        raise ThemeError("record must be a dict")
    return json.dumps(record, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"))


def record_hash(record):
    """SHA-256 of a record's canonical JSON."""
    return hashlib.sha256(canonical_json(record).encode("utf-8")).hexdigest()


class Ledger:
    """Append-only, hash-chained record log (moon rules 19 + 22, generic).

    Each entry stores its sequence number, the previous entry's hash
    (``"0" * 64`` for the first), its payload, and its own hash over
    the canonical JSON of {seq, prev_hash, payload}. ``verify()``
    walks the chain and reports the first broken link, if any.
    """

    def __init__(self, name="pen-run"):
        if not isinstance(name, str) or not name.strip() or len(name) > MAX_TEXT:
            raise ThemeError("ledger name must be a non-empty string")
        self.name = name.strip()
        self.engine = LEDGER_ENGINE
        self._entries = []

    def append(self, payload):
        if not isinstance(payload, dict):
            raise ThemeError("payload must be a dict")
        if len(self._entries) >= MAX_ITEMS:
            raise ThemeError("ledger is full")
        prev = self._entries[-1]["hash"] if self._entries else "0" * 64
        entry = {
            "seq": len(self._entries) + 1,
            "prev_hash": prev,
            "payload": payload,
        }
        entry["hash"] = record_hash(entry)
        self._entries.append(entry)
        return dict(entry)

    def entries(self):
        return [dict(e) for e in self._entries]

    def verify(self):
        """(ok, broken_seq_or_None, reason_or_None)."""
        prev = "0" * 64
        for entry in self._entries:
            if entry["prev_hash"] != prev:
                return False, entry["seq"], "broken chain link"
            check = {"seq": entry["seq"], "prev_hash": entry["prev_hash"],
                     "payload": entry["payload"]}
            if record_hash(check) != entry["hash"]:
                return False, entry["seq"], "payload changed"
            prev = entry["hash"]
        return True, None, None


# ---------------------------------------------------------------- demo

def _demo():
    checks = []

    def check(name, ok):
        checks.append((name, bool(ok)))
        print(("PASS " if ok else "FAIL ") + name)
        return ok

    themes = list_themes()
    check("100 themes listed", len(themes) == 100)
    check("theme names unique", len({t["name"] for t in themes}) == 100)
    check("10 families of 10", all(len(list_themes(f[0])) == 10 for f in FAMILIES))
    check("60 light / 40 dark (6 light families, 4 dark)",
          len(list_themes(mood="light")) == 60 and len(list_themes(mood="dark")) == 40)

    t1 = get_theme(1)
    check("theme 001 is moon's own tokens",
          t1["palette"]["primary"] == MOON_TOKENS["primary"]
          and t1["palette"]["moon"] == MOON_TOKENS["moon"]
          and t1["radius_px"] == 10)
    check("theme 001 name", t1["name"] == "white-cloud-first-light")
    check("theme lookup by name",
          get_theme("desert-dusk-golden")["id"] == 26)
    check("theme deterministic", _theme(42) == _theme(42))
    check("themes differ", _theme(2)["palette"] != _theme(3)["palette"])
    css = theme_css(t1)
    check("theme css carries tokens",
          "--primary: #2E4F94;" in css and "--r: 10px;" in css)

    # Grading a generated image is deterministic and preserves size.
    from PIL import Image
    img = Image.new("RGB", (64, 48), (200, 160, 120))
    graded = apply_theme_to_image(img, get_theme(27))
    check("graded image keeps size", graded.size == (64, 48))
    check("grading changes pixels",
          list(graded.getdata())[0] != (200, 160, 120))
    check("grading deterministic",
          list(apply_theme_to_image(img, get_theme(27)).getdata())
          == list(graded.getdata()))

    # Canonical JSON: key order must not change the hash.
    a = {"b": 1, "a": {"d": 4, "c": 3}}
    b = {"a": {"c": 3, "d": 4}, "b": 1}
    check("canonical json is order-insensitive",
          canonical_json(a) == canonical_json(b)
          and record_hash(a) == record_hash(b))
    check("different record, different hash",
          record_hash({"a": 1}) != record_hash({"a": 2}))

    # Ledger: append, verify, tamper detection.
    ledger = Ledger("demo-run")
    ledger.append({"step": "draft", "scene": "title-card"})
    ledger.append({"step": "grade", "theme": "desert-dusk-golden"})
    ledger.append({"step": "verify", "result": "pass"})
    ok, broken, reason = ledger.verify()
    check("ledger verifies", ok and broken is None)
    tampered = ledger.entries()
    tampered[1]["payload"] = {"step": "grade", "theme": "night-moon-deep"}
    ledger._entries = tampered
    ok2, broken2, reason2 = ledger.verify()
    check("ledger detects tampering at seq 2",
          not ok2 and broken2 == 2 and reason2 == "payload changed")

    failed = [name for name, ok in checks if not ok]
    print(f"\nmoon_themes demo: {len(checks) - len(failed)}/{len(checks)} checks passed")
    if failed:
        print("FAILED:", ", ".join(failed))
        raise SystemExit(1)
    print("All moon_themes checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(_demo())
