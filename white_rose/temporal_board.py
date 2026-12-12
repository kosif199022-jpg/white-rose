"""Local contact sheet for White Rose's temporal review (no web requests)."""
from base64 import b64encode
from pathlib import Path
import subprocess
import tempfile


_LABELS = {
    "possible_cut": "قطع محتمل",
    "planned_cut_detected": "قطع مخطّط تم رصده",
    "planned_cut_missing": "قطع مخطّط لم يُرصد",
    "single_frame_flash": "وميض إطار واحد",
    "possible_freeze": "ثبات محتمل",
}
_LIMIT = 20
_STYLE = """
:root{color-scheme:dark;--ink:#eff3f9;--muted:#b9c9dd;--accent:#eaaf66}
*{box-sizing:border-box}body{margin:0;background:#121823;color:var(--ink);
font:16px/1.65 system-ui,sans-serif}main{max-width:1100px;margin:auto;padding:clamp(16px,4vw,40px)}
header{border-bottom:1px solid #43536a;margin-bottom:1.25rem;padding-bottom:1rem}
h1,h2,p{margin:.2rem 0}h1{font-size:clamp(24px,5vw,42px)}p{color:var(--muted)}
section{margin:16px 0;padding:16px;background:#202b3b;border:1px solid #43536a;border-radius:14px}
h2{font-size:1.15rem;color:var(--accent)}.frames{display:grid;
grid-template-columns:repeat(auto-fit,minmax(110px,1fr));gap:10px;margin-top:12px}
figure{margin:0}img{display:block;width:100%;height:auto;aspect-ratio:16/9;
border-radius:8px;background:#101720}figcaption{font-size:.8rem;margin-top:4px;color:var(--muted)}
"""


def _rows(report):
    rows = list(report["events"])
    for frame in report["planned_cuts_not_detected"]:
        rows.append({"frame": frame, "last_frame": frame, "kind": "planned_cut_missing"})
    # Within the display limit, reserve room for misses and warnings first.
    rows.sort(key=lambda e: (e["kind"] == "planned_cut_detected", e["frame"]))
    limited = sorted(rows[:_LIMIT], key=lambda e: e["frame"])
    return limited, len(rows) - len(limited)


def _frames(row, count):
    start, end = row["frame"], row["last_frame"]
    return list(dict.fromkeys(i for i in (start-1, start, end, end+1) if 0 <= i < count))


def _thumbnails(path, frames):
    if not frames:
        return {}
    expr = "+".join(f"eq(n\\,{i})" for i in frames)
    vf = (f"select={expr},scale=224:126:force_original_aspect_ratio=decrease:"
          "force_divisible_by=2,pad=224:126:(ow-iw)/2:(oh-ih)/2,setsar=1")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        command = ["ffmpeg", "-nostdin", "-v", "error", "-xerror",
                   "-protocol_whitelist", "file", "-format_whitelist", "mov,matroska,webm",
                   "-i", str(path), "-map", "0:v:0", "-vf", vf, "-fps_mode", "passthrough",
                   "-frames:v", str(len(frames)), "-c:v", "mjpeg", "-threads:v", "1",
                   "-q:v", "4", str(root/"frame-%03d.jpg")]
        result = subprocess.run(command, stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL, timeout=300)
        files = sorted(root.glob("frame-*.jpg"))
        if result.returncode or len(files) != len(frames):
            raise ValueError("could not extract all requested review thumbnails")
        return {frame: b64encode(file.read_bytes()).decode("ascii")
                for frame, file in zip(frames, files)}


def fingerprint(source):
    st = Path(source).stat()
    return st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns


def render(source, output, report, *, expected):
    """Write an offline HTML contact sheet; report comes from the same clip."""
    destination = Path(output)
    if destination.suffix.lower() != ".html":
        raise ValueError("review board output must be an .html file")
    destination = destination.absolute()
    if destination.exists() or destination.is_symlink():
        raise FileExistsError(str(destination))
    rows, omitted = _rows(report)
    count = report["frames"]
    frames = sorted({i for row in rows for i in _frames(row, count)})
    source = Path(source).resolve(strict=True)
    if fingerprint(source) != expected:
        raise ValueError("video changed during review")
    thumbs = _thumbnails(source, frames)
    if fingerprint(source) != expected:
        raise ValueError("video changed while extracting thumbnails")
    parts = [
        '<!doctype html><html lang="ar" dir="rtl"><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; '
        'img-src data:; style-src \'unsafe-inline\'; base-uri \'none\'">',
        f'<title>الوردة البيضاء | مراجعة الفيديو</title><style>{_STYLE}</style>',
        '<main><header><h1>مراجعة الفيديو</h1>',
        f'<p>الوردة البيضاء · {count} إطارًا · {len(rows)} موضعًا للمراجعة</p>',
        '<p>الإشارات ليست حكمًا على جودة الفيديو. أرقام الإطارات تبدأ من صفر.</p></header>',
    ]
    if omitted:
        parts.append(f"<p>لم تُعرض {omitted} إشارة إضافية؛ التفاصيل في التقرير الكامل.</p>")
    if not rows:
        parts.append("<p>لم تُرصد إشارة زمنية تستدعي المعاينة في هذا الفحص.</p>")
    for row in rows:
        a, b = row["frame"], row["last_frame"]
        label = str(a) if a == b else f"{a}–{b}"
        stamp = (f' · <bdi>{row["seconds"]:.3f}</bdi> ث' if "seconds" in row else "")
        parts.append(f'<section><h2>{_LABELS[row["kind"]]} · إطار <bdi>{label}</bdi>{stamp}</h2>'
                     '<div class="frames">')
        for i in _frames(row, count):
            tag = ("قبل" if i < a else "بعد" if i > b else "النهاية" if i == b and b != a else "الموضع")
            parts.append(f'<figure><img loading="lazy" width="224" height="126" alt="{tag}، إطار {i}" '
                         f'src="data:image/jpeg;base64,{thumbs[i]}">'
                         f'<figcaption>{tag} · إطار <bdi>{i}</bdi></figcaption></figure>')
        parts.append("</div></section>")
    parts.append("</main></html>")
    with destination.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write("\n".join(parts) + "\n")
    return {"path": str(destination), "rows": len(rows), "omitted": omitted,
            "thumbnail_frames": frames}
