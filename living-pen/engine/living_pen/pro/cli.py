"""`rose.py pen pro ...`: the Pro drawing tools on the command line.

Writing commands need --approve-write and never overwrite an existing file (same contract as
the other pen commands: exit 3 without approval, exit 1 on an error). Each prints one JSON line.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path


def _write(args, data):
    if not args.approve_write:
        raise PermissionError("--approve-write required")
    out = Path(args.out)
    if out.exists():
        raise FileExistsError(f"{out} already exists")
    out.write_bytes(data)
    return dict(output=str(out), bytes=len(data), sha256=hashlib.sha256(data).hexdigest())


def _load_json(path, limit=8_000_000):
    p = Path(path)
    if p.stat().st_size > limit:
        raise ValueError("JSON file larger than 8 MB")
    return json.loads(p.read_text(encoding="utf-8-sig"))


def _image(path):
    from PIL import Image
    with Image.open(path) as im:
        if im.width * im.height > 40_000_000:
            raise ValueError("image larger than 40 megapixels")
        return im.convert("RGB")


def handle(args):
    try:
        from . import book_tools, brushes, document, knowledge, smart
        a = args.pro_action
        if a == "brushes":
            res = dict(brushes={k: {**brushes.DEFAULT, **v} for k, v in brushes.BRUSHES.items()})
        elif a == "sample":
            res = _write(args, (json.dumps(document.sample(), ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
        elif a == "render":
            fmt = Path(args.out).suffix.lower().lstrip(".")
            if fmt not in ("png", "ora", "svg"):
                raise ValueError("output extension must be .png, .ora or .svg")
            if not args.approve_write:
                raise PermissionError("--approve-write required")
            res = _write(args, document.export(_load_json(args.document), fmt))
        elif a == "paint":
            from .. import inverse
            if not args.approve_write:
                raise PermissionError("--approve-write required")
            img = _image(args.image)
            if max(img.size) > args.max_side:
                img.thumbnail((args.max_side, args.max_side))
            fn = inverse.paint if args.straight else inverse.paint_curved
            r = fn(img, seed=args.seed)
            import io
            buf = io.BytesIO()
            r["canvas"].save(buf, format="PNG")
            res = _write(args, buf.getvalue())
            res.update(strokes=len(r["strokes"]), error_before=r["error_before"], error_after=r["error_after"],
                       method=r["method"])
            if args.strokes:
                sp = Path(args.strokes)
                if sp.exists():
                    raise FileExistsError(f"{sp} already exists")
                sp.write_text(json.dumps(dict(size=list(img.size), strokes=r["strokes"])), encoding="utf-8")
                res["strokes_file"] = str(sp)
        elif a == "recognize":
            res = smart.recognize(_load_json(args.points))
        elif a == "value-study":
            import io
            from PIL import Image
            if not args.approve_write:
                raise PermissionError("--approve-write required")
            r = book_tools.value_study(_image(args.image), args.levels)
            buf = io.BytesIO()
            Image.fromarray(r["image"]).save(buf, format="PNG")
            res = _write(args, buf.getvalue())
            res.update(levels=r["levels"], share=r["share"], source=book_tools.SOURCES["value_study"])
        elif a == "advise":
            res = dict(query=args.query, rules=knowledge.advise(args.query, args.k, args.track or None))
            if not res["rules"]:
                res["note"] = knowledge.status()["note"] or "no rule matched"
        elif a == "books":
            res = dict(knowledge.status(), tools=book_tools.SOURCES)
        else:
            raise ValueError("unknown pro action")
        print(json.dumps(dict(ok=True, **res), ensure_ascii=False))
        return 0
    except PermissionError as exc:
        print(json.dumps(dict(ok=False, error=str(exc))))
        return 3
    except (ValueError, OSError, TypeError, KeyError) as exc:
        print(json.dumps(dict(ok=False, error=str(exc)[:400]), ensure_ascii=False))
        return 1


def register(actions):
    p = actions.add_parser("pro", help="Living Pen Pro: brushes, layers, smart ink, SVG/ORA, book tools")
    sub = p.add_subparsers(dest="pro_action", required=True)
    sub.add_parser("brushes", help="list brush presets and their parameters")
    sub.add_parser("books", help="what the book adviser has indexed, and which rules each tool implements")
    s = sub.add_parser("sample", help="write an example document JSON")
    r = sub.add_parser("render", help="render a document JSON to .png, .ora (layers) or .svg")
    r.add_argument("document")
    pt = sub.add_parser("paint", help="repaint a local image with brush strokes (curved by default)")
    pt.add_argument("image")
    pt.add_argument("--straight", action="store_true", help="straight strokes instead of curved")
    pt.add_argument("--max-side", type=int, default=640)
    pt.add_argument("--seed", type=int, default=0)
    pt.add_argument("--strokes", help="also write the stroke list as JSON")
    v = sub.add_parser("value-study", help="reduce an image to a few flat values (Loomis, rule 36)")
    v.add_argument("image")
    v.add_argument("--levels", type=int, default=4)
    for c in (s, r, pt, v):
        c.add_argument("--out", required=True)
        c.add_argument("--approve-write", action="store_true")
    rc = sub.add_parser("recognize", help="guess the shape meant by a hand-drawn stroke (JSON list of [x,y])")
    rc.add_argument("points")
    ad = sub.add_parser("advise", help="find the book rules that fit a drawing task")
    ad.add_argument("query")
    ad.add_argument("-k", type=int, default=8)
    ad.add_argument("--track", default="drawing", help="lesson track, e.g. drawing, montage; empty for all")
    p.set_defaults(ext_func=handle)
