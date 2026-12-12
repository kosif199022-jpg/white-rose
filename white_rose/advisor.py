"""Local directing brief, with original rule-card catalogue and explicit provenance."""
from . import book_rules, knowledge, media, production as p

CARDS=[
 {"id":"coverage","role":"composition","tags":"رسم مشهد شخصية وجه أشخاص قصة مشهد حوار فيديو قصة تركيز portrait character scene video"},
 {"id":"negative-space","role":"composition","tags":"كلمات اغنية عنوان نص ترجمة دعاء caption lyrics text song"},
 {"id":"locked-camera","role":"camera","tags":"حوار مشهد مشاهد ثبات حركة فيديو dialogue lock readable video"},
 {"id":"calm-push","role":"camera","tags":"مطر هادي هادئ تأمل اقتراب هدوء ليلي calm slow rain quiet"},
 {"id":"beat-cut","role":"edit","tags":"اغنية ايقاع رقص ضربات اغاني مونتاج song beats music cut"},
 {"id":"continuity-cut","role":"edit","tags":"قصة حركة فيديو شخصيات مشهد حوار مونتاج continuity story action video"},
 {"id":"exact-cues","role":"text","tags":"كلمات اغنية عربي عنوان نص ترجمة دعاء caption lyrics arabic song subtitles"},
]
DETAILS={
 "coverage":"ابدأ بلقطة تثبت الجغرافيا، ثم صغّر الكادر وقت الفعل، واستخدم القرب لرد الفعل.",
 "negative-space":"اختَر مساحة ساكنة حول الكتابة قبل التوليد. النص ليس جزءًا من الصورة المولّدة.",
 "locked-camera":"ثبّت الكادر واتجاه النظر ما دام الهدف توضيح الفعل.",
 "calm-push":"تقارب بطيء ومستقر، يبدأ وينتهي بسرعة صفر في المنحنى المحسوب.",
 "beat-cut":"اقتراح: قصّ على حدث مرئي مسنود بإيقاع معتمد؛ لا تستنتج BPM من عنوان الأغنية.",
 "continuity-cut":"حدّد وضع الشخصية واتجاه الحركة قبل القطع وبعده عشان ما يحصلش قفز.",
 "exact-cues":"استخدم الكلمات المُقدّمة نفسها وبنفس ترتيبها، وافصلها عن التوليد.",
}

def _lesson_review(brief):
    # Local guidance is evidence for review, not permission or proof of application.
    try:
        found = book_rules.search(brief[:2000], record_type="rule", limit=5)
    except FileNotFoundError:
        return {"status": "library_unavailable", "references": []}
    references = [{"id": x["id"], "domain": x["domain"], "rule": x["rule"],
                   "sources": x["sources"]} for x in found["matches"]]
    return {"status": "retrieved_for_review" if references else "no_match",
            "references": references}


def advise(d):
    brief=p.label(d.get("brief"),3000)
    mix=p.skill_mix({"brief":brief,"roles":d.get("roles",["composition","camera","edit"]),
                     "cards":CARDS,"available":[]})
    rules=knowledge.retrieve({"query":brief[:2000],"rules":d.get("rules",[]),"limit":5})
    prompt=media.prompt(d)
    prompt["creative_notes"]=[DETAILS[c["id"]] for c in mix["mix"]]
    lessons = _lesson_review(brief)
    prompt["lesson_review"] = lessons
    result={"prompt_bundle":prompt,"selection":mix,"rules_retrieved_for_review":rules["matches"],
            "rule_application_proven":False,
            "requires_review":bool(mix["missing_roles"]) or rules["no_match"] or bool(lessons["references"]),
            "status":"creative_brief_only"}
    terms = knowledge.tokens(brief)
    if "stormbound" in terms or (
        terms.intersection({"تنين", "دب", "dragon", "bear"})
        and terms.intersection({"هجوم", "يهاجم", "هجمة", "تفادي", "يتفادي",
                                "مطر", "attack", "dodge", "rain", "lunge"})):
        # Production experience is kept separate from counted book rules.
        result["production_lessons"] = [{
            "id": "WR-STORMBOUND-01", "source": "docs/STORMBOUND.md",
            "rule": "ثبّت محور الحركة وراجع التفادي بعينات بين الإطارات. افحص قناعي الجسمين قبل الظلال والرذاذ.",
        }]
        result["requires_review"] = True
    if "words" in d:
        duration=d.get("duration_ms")
        result["word_shots"]=p.shot_beats({"words":d["words"],"duration_ms":duration,
                                          "max_shot_ms":d.get("max_shot_ms",10000)})
        result["caption_srt"]=media.captions({"words":d["words"]})["srt"]
    return result

HANDLERS={"direct.production_brief":advise}
INFO={"direct.production_brief":("خلطة إخراج وبرومبتات وكلمات موقّتة من ملف إدخال واحد",
                                  "brief, identity[]?, rules[]?, words[]?, duration_ms?")}
