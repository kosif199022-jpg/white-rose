"""Arabic cinematic scene language -> shot plan JSON (first working version).

Example script:

    مشهد "الوردة البيضاء"
    المكان غابة
    الوقت الغروب
    الطقس مطر خفيف
    الشخصية محمود
        امشِ 5 خطوات
        انظر إلى الأرض
        انحنِ ببطء
        التقط الوردة باليد اليمنى
        ابتسم
    الكاميرا
        اقترب تدريجيا
        در حول الشخصية 90 درجة
    الإضاءة
        ذهبية ناعمة
    المدة 15 ثانية
    الجودة 4K

    python3 scene_ar.py SCRIPT.txt [OUT.json]

The parser is deterministic and never invents text: every action keeps its
original Arabic words.  Unknown lines are returned in `unknown` instead of
being guessed.  Each action gets a verb class, a duration share and the
engine that can perform it today (`engine`) or `needs` when nothing can yet.
"""
import json, re, sys

DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
QUALITY = {"4k": (3840, 2160), "fullhd": (1920, 1080), "1080p": (1920, 1080), "hd": (1280, 720),
           "ريل": (1080, 1920), "طولي": (1080, 1920), "موبايل": (1080, 1920)}

# verb stem -> (class, seconds per unit or fixed seconds, engine able now or None)
VERBS = [
    (r"^امش", "walk", 0.55, None),
    (r"^اجر", "run", 0.35, None),
    (r"^انظر|^بص", "look", 1.2, "plate_motion.rotate(head)"),
    (r"^انحن", "bend", 1.8, None),
    (r"^التقط|^امسك|^خذ", "grab", 1.5, None),
    (r"^ابتسم|^اضحك", "smile", 1.2, "image generation (expression plate) + dissolve"),
    (r"^ارفع", "raise", 1.2, "plate_motion.rotate/shift"),
    (r"^تنفس|^اتنفس", "breathe", 2.0, "plate_motion.shift(chest)"),
    (r"^ارمش|^رمش", "blink", 0.3, "plate_motion.blink"),
    (r"^اقفز|^نط", "jump", 1.0, None),
    (r"^لوّح|^لوح", "wave_hand", 1.5, "plate_motion.rotate(arm)"),
    (r"^اقف|^قف|^توقف", "stop", 0.8, "camera hold"),
]
CAMERA = [
    (r"اقترب|قرّب|قرب", "push_in", "plate_motion camera zoom ramp"),
    (r"ابتعد|بعّد", "pull_out", "plate_motion camera zoom ramp"),
    (r"در حول|دور حول|لف حول", "orbit", None),
    (r"اهتز|محمولة|رجّة", "handheld", "plate_motion camera shake"),
    (r"اتبع|تابع", "follow", "plate_motion camera pan"),
    (r"ثابت", "locked", "plate_motion camera"),
]
WEATHER = {"مطر": "rain", "ثلج": "snow", "ضباب": "fog", "رياح": "wind", "صافي": "clear"}
TIME = {"الغروب": "sunset", "الشروق": "sunrise", "الليل": "night", "الظهر": "noon", "الفجر": "dawn", "النهار": "day"}


def norm(s):
    return s.translate(DIGITS).strip()


def parse(text):
    plan = {"title": None, "place": None, "time": None, "weather": None, "characters": [], "camera": [],
            "light": [], "duration": None, "size": None, "unknown": []}
    block, who = None, None
    for raw in text.splitlines():
        if not raw.strip():
            continue
        indented = raw[:1] in (" ", "\t")
        line = norm(raw)
        m = re.match(r'^مشهد\s+["«“]?(.+?)["»”]?$', line)
        if m and not indented:
            plan["title"] = m.group(1); block = None; continue
        for key, field in (("المكان", "place"), ("الوقت", "time"), ("الطقس", "weather")):
            if line.startswith(key + " ") and not indented:
                v = line[len(key):].strip()
                if field == "time":
                    v = {"words": v, "tag": TIME.get(v.split()[0], None)}
                elif field == "weather":
                    tag = next((t for w, t in WEATHER.items() if w in v), None)
                    v = {"words": v, "tag": tag, "strength": "light" if "خفيف" in v else ("heavy" if "شديد" in v or "غزير" in v else "medium")}
                plan[field] = v
                block = None
                break
        else:
            if line.startswith("الشخصية") and not indented:
                who = {"name": line[len("الشخصية"):].strip(), "actions": []}
                plan["characters"].append(who); block = "char"; continue
            if line == "الكاميرا" and not indented:
                block = "cam"; continue
            if line == "الإضاءة" and not indented:
                block = "light"; continue
            m = re.match(r"^المدة\s+([\d.]+)\s*(ثانية|ثوان|ثواني|ث|دقيقة)?", line)
            if m and not indented:
                plan["duration"] = float(m.group(1)) * (60 if m.group(2) == "دقيقة" else 1); continue
            m = re.match(r"^الجودة\s+(.+)$", line)
            if m and not indented:
                q = m.group(1).replace(" ", "").lower()
                plan["size"] = {"words": m.group(1), "wh": next((list(v) for k, v in QUALITY.items() if k in q), None)}
                continue
            if indented and block == "char":
                who["actions"].append(action(line)); continue
            if indented and block == "cam":
                plan["camera"].append(cam(line)); continue
            if indented and block == "light":
                plan["light"].append({"words": line, "warm": any(w in line for w in ("ذهبي", "دافئ", "ذهبية", "دافئة"))}); continue
            plan["unknown"].append(line)
    schedule(plan)
    return plan


def action(line):
    for pat, cls, sec, eng in VERBS:
        if re.search(pat, line):
            n = re.search(r"(\d+)\s*(خطوة|خطوات)", line)
            units = int(n.group(1)) if n else 1
            slow = 1.5 if "ببطء" in line or "بهدوء" in line else (0.7 if "بسرعة" in line else 1.0)
            return {"words": line, "class": cls, "units": units, "seconds": round(sec * units * slow, 2),
                    "engine": eng, "needs": None if eng else "skeletal rig (IK/FK) — not built yet"}
    return {"words": line, "class": "unknown", "units": 1, "seconds": 1.0, "engine": None, "needs": "unrecognised verb"}


def cam(line):
    for pat, cls, eng in CAMERA:
        if re.search(pat, line):
            deg = re.search(r"(\d+)\s*درجة", line)
            return {"words": line, "class": cls, "degrees": int(deg.group(1)) if deg else None, "gradual": "تدريج" in line,
                    "engine": eng, "needs": None if eng else "3D scene or multi-angle plates"}
    return {"words": line, "class": "unknown", "engine": None, "needs": "unrecognised camera move"}


def schedule(plan):
    """spread the requested duration over actions in proportion to their natural length"""
    acts = [a for c in plan["characters"] for a in c["actions"]]
    natural = sum(a["seconds"] for a in acts) or 1.0
    total = plan["duration"] or natural
    t = 0.0
    for a in acts:
        d = a["seconds"] * total / natural
        a["from"], a["to"] = round(t, 2), round(t + d, 2)
        t += d
    plan["natural_seconds"] = round(natural, 2)
    plan["can_render_now"] = all(a["engine"] for a in acts) and all(c["engine"] for c in plan["camera"])
    plan["blocked"] = [x["words"] + " → " + x["needs"] for x in acts + plan["camera"] if x.get("needs")]


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    with open(argv[1], encoding="utf-8") as fh:
        plan = parse(fh.read())
    out = json.dumps(plan, ensure_ascii=False, indent=1)
    if len(argv) > 2:
        with open(argv[2], "w", encoding="utf-8") as fh:
            fh.write(out)
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
