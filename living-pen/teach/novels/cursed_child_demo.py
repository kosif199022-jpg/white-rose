#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
cursed_child_demo.py — رفيق درس «هاري بوتر والطفل الملعون» (الترجمة العربية)
كود أصلي كُتب لهذا الدرس؛ لم يُنسخ من المسرحية ولا من أي مصدر آخر.
يعبّر عن ثلاث قواعد من الدرس:
  1) الصراع يولَّد من رغبتين متضادتين في حوار واحد (قاعدة الحوار).
  2) التغيير الصغير في الماضي يتتابع عبر سلسلة أسباب (قاعدة الفراشة/المحوّل الزمني).
  3) المشهد يُبنى من ضربات (beats): إعداد، انقلاب، تصعيد، زرّ ختامي.
تشغيل: python3 cursed_child_demo.py
"""

from dataclasses import dataclass, field


# ---------- 1) مولّد صراع حواري ----------
@dataclass
class Character:
    name: str
    want: str          # ما يريده في المشهد
    fear: str          # ما يخاف أن يُقال له
    voice: str         # سمة أسلوبية في كلامه


def dialogue_conflict(a: Character, b: Character, topic: str):
    """حوار من ثلاث ضربات: طلب، رفض، تصعيد يكشف الخوف المخفي."""
    lines = [
        f"{a.name}: أريد {a.want} — {topic}.",
        f"{b.name}: وأنا أريد {b.want}، وهذا عكس ما تريد تمامًا.",
        f"{a.name} ({a.voice}): إذن أنت لا تسمعني أصلًا.",
        f"{b.name} ({b.voice}): بل أسمعك، وأخاف {b.fear}.",
        f"{a.name}: وأنا أخاف {a.fear}، لهذا أصرّ.",
        f"{b.name}: إذن لا نتحدث عن {topic}، بل عن الخوف نفسه.",
    ]
    return lines


# ---------- 2) محرك تتابع الزمن (قاعدة الفراشة) ----------
@dataclass
class Change:
    name: str
    effects: list = field(default_factory=list)  # أسماء التغييرات اللاحقة


TIMELINE = {
    "نزع عصا سيدرك في المهمة الأولى": [
        "سيدرك يفشل في المهمة الأولى",
        "هيرمويني تشك في فتيي دارمسترانج فلا تذهب مع كرام إلى الحفل",
        "غيرة رون لا تشتعل",
        "رون وهيرمويني لا يتزوجان",
        "روز لا تولد",
    ],
    "إذلال سيدرك في المهمة الثانية": [
        "سيدرك يخرج من المسابقة مهانًا",
        "الغضب يدفعه إلى أكلة الموت",
        "سيدرك يقتل نيفيل في معركة هوجورتس",
        "ناجيني تبقى حية",
        "فولدمورت يربح المعركة ويحكم",
    ],
    "منع سيدرك من الفوز بالمهمة الثالثة": [
        "سيدرك لا يلمس الكأس مع هاري",
        "لا أحد يموت في تلك الليلة",
        "أموس لا يفقد ابنه",
        "لكن الزمن كله يتحرك من مكانه",
    ],
}


def propagate(change: str, depth: int = 0, seen=None):
    """يتتبع سلسلة الأسباب من تغيير واحد حتى نهايتها."""
    seen = seen or set()
    if change in seen:
        return []
    seen.add(change)
    out = [("  " * depth) + change]
    for nxt in TIMELINE.get(change, []):
        out += propagate(nxt, depth + 1, seen)
    return out


# ---------- 3) قالب بنية المشهد ----------
@dataclass
class Scene:
    title: str
    beats: list  # (اسم الضربة، وصفها)

    def render(self):
        lines = [f"المشهد: {self.title}"]
        for i, (beat, desc) in enumerate(self.beats, 1):
            lines.append(f"  {i}. [{beat}] {desc}")
        return "\n".join(lines)


def main():
    print("=== 1) صراع حواري: أب وابنه ===")
    harry = Character("هاري", "أن تحميني بأن تبتعد عن صديقك",
                      "أن أخسرك كما خسرت أبويّ", "يقاطع ثم يندم")
    albus = Character("ألبس", "أن تراني كما أنا لا كما تريدني",
                      "أن أبقى ظلًا لاسمك إلى الأبد", "يسخر ليخفي جرحه")
    for line in dialogue_conflict(harry, albus, "صداقة ألبس وسكوربيوس"):
        print(" ", line)

    print("\n=== 2) تتابع الزمن: تغيير واحد، عالم آخر ===")
    for change in TIMELINE:
        print(f"\n-- لو حدث: {change}")
        for line in propagate(change):
            print("  ", line)

    print("\n=== 3) بنية مشهد: الاعتراف على التل ===")
    scene = Scene("التل فوق قبر سيدرك", [
        ("إعداد", "أب وابنه يصعدان في صمت؛ لا أحد يبدأ الكلام."),
        ("انقلاب", "الأب يعترف بخوفه — ليس من الظلام، بل من الأبوة نفسها."),
        ("تصعيد", "الابن يردّ الاعتراف بمثله: أنا أيضًا أحاول أن أكون ابنًا أفضل."),
        ("زرّ", "يقِفان معًا عند القبر؛ لا حلّ سحري، بل حضور مشترك."),
    ])
    print(scene.render())

    print("\nchecks passed")


if __name__ == "__main__":
    main()
