#!/usr/bin/env python3
"""What-if story planner (original demo, inspired by the khaam-whatif kit).

Takes a premise + people / places / props, builds a branching beat plan
with a twist, validates it against the kit's story rules, and emits a
timed film plan. Pure standard library, deterministic.
"""
import json

WPS = 2.2  # narrator pace: about 2.2 words a second

BEATS = [
    # (beat name, purpose, target seconds for a short film, needs_picture)
    ("من النهاية", "open on the biggest moment, hook in the first 5 seconds", 12),
    ("القاعدة", "state the one rule, said and shown once, by second 30", 8),
    ("من البداية", "the first time it happened, small, at home, by accident", 25),
    ("السلّم", "three to five tests that climb, each bigger and funnier", 35),
    ("الثمن", "what it costs, something he did not notice, a number on screen", 12),
    ("اللفّة", "the twist: someone else has it, or the rule turns on him", 18),
    ("الرجعة", "back to the first picture, now understood, same place and light", 10),
    ("سؤالك", "one line that hands the rule to the viewer", 5),
]

FORBIDDEN_WORDS = {"kill", "blood", "weapon", "gun", "knife", "bomb",
                    "سياسة", "دين", "قتل", "دم", "سلاح", "بندقية", "سكين"}
DRAWABLE_PLACES = {"home", "livingroom", "bedroom", "kitchen", "bathroom",
                   "street", "school", "souq", "shop", "mall",
                   "rooftop", "park", "desert", "stairs"}
DRAWABLE_PROPS = {"melon", "ball", "balloon", "books", "phone", "glass",
                  "cup", "dallah", "card", "alarm", "umbrella", "mosquito"}


class WhatIfPlanner:
    def __init__(self, premise, rule, dialect, people, places, props):
        self.premise = premise
        self.rule = rule
        self.dialect = dialect
        self.people = people      # list of dicts: name, kind, role
        self.places = places      # list of place names (reused, max 5)
        self.props = props        # list of prop kinds

    # --- validation: the kit's story rules, checked before any plan is built
    def validate(self):
        problems = []
        if len(self.rule.split()) > 25 or "." in self.rule.strip(". "):
            problems.append("rule must be one short sentence")
        if " on " not in self.rule and "off" not in self.rule.lower():
            # the rule needs a clear on and off the camera can show
            if "تصفّق" not in self.rule and "clap" not in self.rule.lower():
                problems.append("rule needs a clear on/off the camera can show")
        if len(self.places) > 5:
            problems.append("reuse at most five places")
        bad_places = [p for p in self.places if p not in DRAWABLE_PLACES]
        if bad_places:
            problems.append(f"not drawable places: {bad_places}")
        bad_props = [p for p in self.props if p not in DRAWABLE_PROPS]
        if bad_props:
            problems.append(f"not drawable props: {bad_props}")
        hero = [p for p in self.people if p["role"] == "hero"]
        if len(hero) != 1:
            problems.append("exactly one hero, the viewer himself")
        text = " ".join([self.premise, self.rule] +
                        [p["name"] for p in self.people]).lower()
        hits = [w for w in FORBIDDEN_WORDS if w in text]
        if hits:
            problems.append(f"respect rule: forbidden content {hits}")
        return problems

    def _climb(self):
        """Three to five climbing tests, each bigger and funnier than the last."""
        tests = [
            ("catch a falling glass before it breaks", "kitchen", "glass"),
            ("stop the rain mid-air and walk between the drops", "street", "umbrella"),
            ("rebuild the toppled melon pyramid while time stands still", "souq", "melon"),
            ("save your brother's ball before it rolls into the street", "street", "ball"),
        ]
        return tests[:4]

    def plan(self):
        problems = self.validate()
        if problems:
            raise ValueError("plan rejected: " + "; ".join(problems))
        t = 0.0
        shots = []
        climb = self._climb()
        for i, (beat, purpose, target) in enumerate(BEATS):
            words = max(6, int(target * WPS))
            if beat == "السلّم":
                # one shot per climbing test, sharing the beat
                for j, (test, place, prop) in enumerate(climb):
                    dur = round(target / len(climb), 1)
                    shots.append({"beat": beat, "step": j + 1,
                                  "action": test, "place": place,
                                  "prop": prop, "t0": round(t, 1),
                                  "dur": dur, "words": words // len(climb)})
                    t += dur
                continue
            if beat == "اللفّة":
                twist = "grandpa claps too: he had the rule all along"
            elif beat == "الرجعة":
                twist = "same street, same rain, now understood"
            else:
                twist = None
            shots.append({"beat": beat, "purpose": purpose,
                          "place": self.places[i % len(self.places)],
                          "t0": round(t, 1), "dur": target,
                          "words": words, **({"twist": twist} if twist else {})})
            t += target
        total = round(t, 1)
        return {"premise": self.premise, "rule": self.rule,
                "dialect": self.dialect, "total_seconds": total,
                "total_words": sum(s["words"] for s in shots),
                "beats": len(BEATS), "shots": len(shots),
                "cast": [p["name"] for p in self.people],
                "places_used": sorted(set(s["place"] for s in shots)),
                "shots": shots}


def main():
    planner = WhatIfPlanner(
        premise="What if you could stop time by clapping?",
        rule="clap once and time stops, clap again and it runs",
        dialect="Saudi",
        people=[{"name": "you", "kind": "hero", "role": "hero"},
                {"name": "mom", "kind": "abaya", "role": "cast"},
                {"name": "brother", "kind": "kid", "role": "cast"},
                {"name": "grandpa", "kind": "elder", "role": "twist"}],
        places=["street", "home", "souq"],
        props=["melon", "glass", "umbrella", "ball"],
    )
    problems = planner.validate()
    print("validation problems:", problems if problems else "none")
    film = planner.plan()
    print(f"premise: {film['premise']}")
    print(f"rule: {film['rule']}  |  dialect: {film['dialect']}")
    print(f"beats: {film['beats']}  shots: {len(film['shots'])}  "
          f"words: {film['total_words']}  length: {film['total_seconds']}s "
          f"(~{film['total_words'] / film['total_seconds']:.2f} wps)")
    print("cast:", ", ".join(film["cast"]))
    print("places:", ", ".join(film["places_used"]))
    for s in film["shots"]:
        extra = s.get("action") or s.get("purpose") or ""
        twist = f"  TWIST: {s['twist']}" if s.get("twist") else ""
        print(f"  {s['t0']:5.1f}s  {s['beat']:>10}  {s['dur']:>4}s  "
              f"{s['place']:<7} {extra}{twist}")
    # a rejected plan: an undrawable place and no clear on/off
    bad = WhatIfPlanner("What if you could fly over the city?", "you can fly",
                        "Saudi", planner.people, ["rooftop", "sky"],
                        ["melon"])
    print("bad plan problems:", bad.validate())
    print(json.dumps({"ok": True, "beats": film["beats"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
