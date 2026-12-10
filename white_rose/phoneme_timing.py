"""بوابة توقيت الفونيمات العربية (film.phoneme_timing).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``phoneme`` في القلم الحي (هبطت على main بعد ``183f14a``
حتى ``2bae718``، ثم وُسّعت بالمصرية القاهرية بعد
``2bae718`` حتى ``b180079``): مسار صوت مسودة/مزامنة شفاه/كاريوكي يحتاج
الصورة المنطوقة للنص الدقيق لا صورته المكتوبة — إدغام اللام
الشمسية، وهمزة الوصل تسقط في الكلام المتصل، والشدة، والتنوين،
والمد، والثنائيات aw/ay، وة عند الوقف، والألف الخنجرية، كلها
تغيّر ما يُسمع ومدة كل كلمة. هنا محوّل قواعدي من الصفر
(جدول حروف + قواعد، بلا نموذج وبلا أوزان): كل فونيم له بداية
ونهاية بالثواني من نموذج مدد معلن مقسوم على المعدل، والكلمات
تبلّط المسار، والحروف المجهولة وغير المشكولة تُقاس ولا يُخمَّن
لها صوت أبدًا، والمسار مثبّت بهاش sha256. البوابة تحكم على
النص المعلن والمسار المُسلَّم بست ضمانات: إعلان، تشكيل
(≥75% وإلا رفض، تحذير <90%)، تحويل بلا مجهول، توقيت (معدل
كلمات 1.2–3.2/ث، وانحراف عن الهدف ≤15%)، لهجة (المحوّل
فصحى أو مصرية قاهرية — إعلان لهجة أخرى يرفض، ومسار
محوّل بلهجة غير المعلنة يرفض)، ومخرج معاد اشتقاقه. الفكرة
والعتبات والمدد مدروسة من مرجع القلم؛ الكود هنا من الصفر
بمكتبة قياسية فقط، بلا استيراد من القلم وبلا نسخ حرفي.

الفرق عن القدرات القريبة: ``motion.lip_sync`` و
``motion.viseme_track`` تحكمان أشكال الفم والفيزيمات،
و``film.lyric_anchor`` تحاذي كلمات معروفة على توقيت ASR،
و``film.rawi`` تثبّت نماذج كلام. هذه تضيف الصورة المنطوقة
نفسها: نص عربي مشكول → مسار فونيمات موقّت يصلح أساسًا
لمزامنة الشفاه والكاريوكي وصوت مسودة.

- :func:`arabic_phoneme_timing` التحويل والتوقيت والهاش.
- البوابة ``phoneme_plan/check/report/text/coverage`` تحكم
  على الحزمة {film, source{text,dialect,rate,pausal,
  target_s}, measured, accepted}. الإعفاءات ``accepted``
  بكود دقيق + سبب مكتوب؛ التحذير وحده يسحب
  ``phoneme_verified`` وبالتالي الجاهزية، حتى لو أُعفي.

المصرية قاهرية قواعديًا: ج g وق ʔ وث s وذ z وظ zˤ،
وحركة أداة التعريف/الوصل i، وaw/ay تُنعَّم oː/eː، وة/ى
النهائية a، والتنوين والحركة القصيرة النهائية (الإعراب)
يسقطان. حد صريح: استثناءات معجمية (ق دينية/مقترضة تبقى
q، وث تُنطق t) لا يخمّنها المحوّل، ولهجة غير الفصحى/
المصرية تُرفض صراحة لا تُمرَّر كإحداهما، والمسار توقيت
مسودة — لا يحل محل صوت الدعاء المرجعي ولا يولّد صوتًا.
"""

import hashlib
import json

CAPABILITY = "film.phoneme_timing"

PHONEME_GUARANTEES = (
    ("declared", "الفيلم والنص واللهجة معلنة"),
    ("vocalised", "النص مشكول بما يكفي لتوقيت صادق"),
    ("converted", "كل حرف محوّل، لا مجهول"),
    ("timing", "الفونيمات تبلّط ومعدل/مدة الكلمات معقولة"),
    ("dialect", "اللهجة المعلنة هي المنطوقة فعلًا"),
    ("output", "المسار معاد اشتقاقه والهاش مثبّت"),
)
PHONEME_STATUSES = ("completed", "failed")
PHONEME_VOCAL_MIN = 0.75
PHONEME_VOCAL_WARN = 0.90
PHONEME_WPS_MIN = 1.2
PHONEME_WPS_MAX = 3.2
PHONEME_WPS_WARN_LO = 1.6
PHONEME_WPS_WARN_HI = 2.8
PHONEME_TARGET_WARN = 0.08
PHONEME_TARGET_MAX = 0.15
PHONEME_DIALECTS_MSA = ("msa", "fusha", "فصحى")
PHONEME_DIALECTS_EG = ("egyptian", "egypt", "arz",
                       "مصري", "عامية مصرية")
# اسم معلن -> لهجة المحوّل (عقد مرجع القلم حتى b180079).
PHONEME_DIALECTS = {
    **{name: "msa" for name in PHONEME_DIALECTS_MSA},
    **{name: "egyptian" for name in PHONEME_DIALECTS_EG},
}

# مدد معلنة بالثواني عند معدل 1.0 (نموذج مرجع القلم المدروس).
PHONEME_DURATIONS = {
    "consonant": 0.07, "geminate": 0.126, "short": 0.09,
    "long": 0.18, "diphthong": 0.16, "word_gap": 0.03,
    "comma": 0.18, "sentence": 0.35,
}

_CONSONANTS = {
    "ب": "b", "ت": "t", "ث": "θ", "ج": "dʒ", "ح": "ħ",
    "خ": "x", "د": "d", "ذ": "ð", "ر": "r", "ز": "z",
    "س": "s", "ش": "ʃ", "ص": "sˤ", "ض": "dˤ", "ط": "tˤ",
    "ظ": "ðˤ", "ع": "ʕ", "غ": "ɣ", "ف": "f", "ق": "q",
    "ك": "k", "ل": "l", "م": "m", "ن": "n", "ه": "h",
    "ء": "ʔ", "أ": "ʔ", "إ": "ʔ", "ؤ": "ʔ", "ئ": "ʔ",
}
# فروق الحروف المصرية القاهرية عن جدول الفصحى.
_CONSONANTS_EG = {"ث": "s", "ج": "g", "ذ": "z",
                  "ظ": "zˤ", "ق": "ʔ"}
_SUN = frozenset("تثدذرزسشصضطظلن")
_SHORT = {"\u064e": "a", "\u064f": "u", "\u0650": "i"}
_TANWIN = {"\u064b": "an", "\u064c": "un", "\u064d": "in"}
_SHADDA = "\u0651"
_SUKUN = "\u0652"
_DAGGER = "\u0670"


def _clusters(word):
    """عناقيد أساس+علامات تشكيل (U+064B–U+065F والألف الخنجرية)."""
    out = []
    for ch in word:
        cp = ord(ch)
        if out and (0x064B <= cp <= 0x065F or cp == 0x0670):
            out[-1][1] += ch
        else:
            out.append([ch, ""])
    return out


class _Track:
    """بانِي مسار: يضيف فونيمات مبلّطة ويطيل الأخير عند المد."""

    def __init__(self, rate):
        self.rate = rate
        self.t = 0.0
        self.phonemes = []

    def _dur(self, kind):
        return round(PHONEME_DURATIONS[kind] / self.rate, 6)

    def emit(self, symbol, kind, word_idx, said):
        dur = self._dur(kind)
        self.phonemes.append({
            "p": symbol, "kind": kind,
            "start": round(self.t, 6),
            "end": round(self.t + dur, 6), "word": word_idx})
        self.t = round(self.t + dur, 6)
        said.append(symbol)

    def lengthen(self, symbol, kind, said):
        """حوّل الفونيم القصير الأخير إلى مد/ثنائية أطول."""
        if not self.phonemes or not said:
            return
        extra = round(self._dur(kind)
                      - self._dur("short"), 6)
        last = self.phonemes[-1]
        last["p"] = symbol
        last["kind"] = kind
        last["end"] = round(last["end"] + extra, 6)
        self.t = round(self.t + extra, 6)
        said[-1] = symbol

    def pause(self, kind):
        self.t = round(self.t + self._dur(kind), 6)


def arabic_phoneme_timing(text, rate=1.0, pausal=False,
                          dialect="msa"):
    """حوّل نصًا عربيًا مشكولًا إلى مسار فونيمات موقّت.

    القواعد: إدغام لام «ال» الشمسية (الشمس aʃʃamsu) وبقاء
    القمرية، همزة الوصل تبقى أول الجملة وتسقط في الكلام
    المتصل (بما فيه و/ف/ب+ال)، الشدة تضعيف، التنوين، المد
    (ا/و/ي بعد حركتها)، الثنائيات aw/ay، ة ‏t ‏(h وقفًا)،
    ى ‏aː (بعد فتحة تندمج فيها)، الألف الخنجرية aː.
    ``dialect`` ‏"msa" افتراضيًا بلا تغيير، أو "egyptian"
    بقواعد قاهرية (انظر رأس الملف)؛ أسماء ``PHONEME_DIALECTS``
    كلها مقبولة وغيرها يرفع بدل التخمين. المدد من
    ``PHONEME_DURATIONS`` مقسومة على ``rate`` (0.5–2.0).
    يعيد الفونيمات والكلمات ببداية/نهاية، والصورة المنطوقة،
    والمجهول، ونسبة التشكيل، وهاش sha256. الحرف غير المشكول
    يُحوَّل ساكنًا عاريًا ويُحسب — لا يُخمَّن له صوت."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("text must be a non-empty string")
    if isinstance(rate, bool):
        raise ValueError("rate must be within 0.5..2.0")
    try:
        rate = float(rate)
    except (TypeError, ValueError):
        raise ValueError("rate must be within 0.5..2.0")
    if not 0.5 <= rate <= 2.0:
        raise ValueError("rate must be within 0.5..2.0")
    pausal = bool(pausal)
    dialect = PHONEME_DIALECTS.get(
        str(dialect or "").strip().lower())
    if dialect is None:
        raise ValueError("dialect must be msa or egyptian")
    eg = dialect == "egyptian"
    consonants = dict(_CONSONANTS)
    if eg:
        consonants.update(_CONSONANTS_EG)

    spaced = text
    for mark in "،.؟!؛":
        spaced = spaced.replace(mark, " %s " % mark)
    tokens = spaced.split()

    track = _Track(rate)
    words, unknown = [], []
    letters = vocalised = 0
    prev_vowel_end = False
    sentence_start = True

    for token in tokens:
        if token in ("،", "؛"):
            track.pause("comma")
            prev_vowel_end = False
            continue
        if token in (".", "؟", "!"):
            track.pause("sentence")
            prev_vowel_end = False
            sentence_start = True
            continue

        word_idx = len(words)
        start = track.t
        said = []
        clusters = _clusters(token)

        # أداة التعريف: ا+ل مباشرة أو بعد و/ف/ب.
        art = None
        if len(clusters) >= 3 and clusters[0][0] == "ا" \
                and clusters[1][0] == "ل" \
                and clusters[1][1] in ("", _SUKUN):
            art = 0
        elif len(clusters) >= 4 and clusters[0][0] in "وفب" \
                and clusters[1][0] == "ا" \
                and clusters[2][0] == "ل" \
                and clusters[2][1] in ("", _SUKUN):
            art = 1
        skip, assimilate = set(), None
        if art is not None:
            if art == 0 and (sentence_start
                             or not prev_vowel_end):
                track.emit("i" if eg else "a", "short",
                           word_idx, said)
            skip.add(art)
            if clusters[art + 2][0] in _SUN:
                skip.add(art + 1)
                # الإدغام يخص الحرف الشمسي نفسه فقط، لا بادئة
                # و/ف/ب قبله (إصلاح واعٍ عن سلوك المرجع).
                assimilate = art + 2
            letters += 2
            vocalised += 2

        last_vowel = None
        for i, (base, marks) in enumerate(clusters):
            if i in skip or base == "ـ":
                continue
            vowel = next((_SHORT[m] for m in marks
                          if m in _SHORT), None)
            tanwin = next((_TANWIN[m] for m in marks
                           if m in _TANWIN), None)
            shadda = _SHADDA in marks
            sukun = _SUKUN in marks
            dagger = _DAGGER in marks
            is_last = i == len(clusters) - 1

            letters += 1
            if vowel or tanwin or sukun or shadda or dagger \
                    or base in "اى" \
                    or (base in "وي" and last_vowel):
                vocalised += 1

            if base == "ا":
                if last_vowel == "a" and not vowel:
                    if track.phonemes \
                            and track.phonemes[-1]["p"] == "a":
                        track.lengthen("aː", "long", said)
                    last_vowel = None
                elif i == 0:
                    if sentence_start or not prev_vowel_end:
                        wasl = vowel or ("i" if eg else "a")
                        track.emit(wasl, "short",
                                   word_idx, said)
                        last_vowel = wasl
                    else:
                        last_vowel = None
                else:
                    track.emit("aː", "long", word_idx, said)
                    last_vowel = None
                continue
            if base == "ى":
                if last_vowel == "a" and track.phonemes \
                        and track.phonemes[-1]["p"] == "a":
                    if not eg:
                        # فصحى: فتحة + ى مد واحد aː؛ مصري:
                        # على ʕala والى لا تضيف شيئًا.
                        track.lengthen("aː", "long", said)
                else:
                    track.emit("a" if eg else "aː",
                               "short" if eg else "long",
                               word_idx, said)
                last_vowel = None
                continue
            if base == "آ":
                track.emit("ʔ", "consonant", word_idx, said)
                track.emit("aː", "long", word_idx, said)
                last_vowel = None
                continue
            if base in "وي" and not vowel and not tanwin \
                    and not shadda:
                want = "u" if base == "و" else "i"
                if last_vowel == want:
                    track.lengthen(want + "ː", "long", said)
                    last_vowel = None
                    continue
                if last_vowel == "a" and sukun:
                    if eg:
                        # يوم joːm وبيت beːt: تنعيم لمد.
                        track.lengthen(
                            "oː" if base == "و" else "eː",
                            "long", said)
                    else:
                        track.lengthen(
                            "aw" if base == "و" else "ay",
                            "diphthong", said)
                    last_vowel = None
                    continue

            if base == "ة":
                if eg and is_last:
                    if last_vowel != "a":
                        track.emit("a", "short",
                                   word_idx, said)
                    last_vowel = None
                    continue
                if pausal and is_last:
                    track.emit("h", "consonant", word_idx, said)
                    last_vowel = None
                    continue
                track.emit("t", "consonant", word_idx, said)
            elif base in "وي":
                track.emit("w" if base == "و" else "j",
                           "consonant", word_idx, said)
            elif base in consonants:
                symbol = consonants[base]
                if shadda or assimilate == i:
                    track.emit(symbol + symbol, "geminate",
                               word_idx, said)
                else:
                    track.emit(symbol, "consonant",
                               word_idx, said)
            else:
                unknown.append(base)
                continue
            assimilate = None

            if dagger:
                track.emit("aː", "long", word_idx, said)
                last_vowel = None
            elif tanwin:
                if eg or (pausal and is_last):
                    last_vowel = None
                else:
                    track.emit(tanwin[0], "short",
                               word_idx, said)
                    track.emit("n", "consonant",
                               word_idx, said)
                    last_vowel = tanwin[0]
            elif vowel:
                if (pausal or eg) and is_last:
                    last_vowel = None
                else:
                    track.emit(vowel, "short", word_idx, said)
                    last_vowel = vowel
            else:
                last_vowel = None

        words.append({"text": token, "said": "".join(said),
                      "start": round(start, 6),
                      "end": round(track.t, 6)})
        prev_vowel_end = bool(said) and said[-1][-1] in "aiuː"
        sentence_start = False
        track.pause("word_gap")

    total = round(words[-1]["end"], 6) if words else 0.0
    measured = {
        "status": "completed",
        "phonemes": track.phonemes,
        "words": words,
        "said": " ".join(w["said"] for w in words),
        "phoneme_count": len(track.phonemes),
        "word_count": len(words),
        "total_s": total,
        "words_per_s": round(len(words) / total, 6)
        if total else 0.0,
        "unknown": sorted(set(unknown)),
        "letters": letters,
        "vocalised": vocalised,
        "vocal_ratio": round(vocalised / letters, 6)
        if letters else 0.0,
        "rate": rate,
        "pausal": pausal,
        "dialect": dialect,
    }
    # اللهجة تدخل الهاش للمصرية فقط، فيهاش الفصحى السابق
    # (إثبات القلم حتى 2bae718) يبقى حرفيًا بلا تغيير.
    canon = {k: measured[k] for k in
             ("phonemes", "words", "unknown", "rate",
              "pausal")}
    if eg:
        canon["dialect"] = dialect
    canonical = json.dumps(
        canon, ensure_ascii=False, sort_keys=True)
    measured["sha256"] = hashlib.sha256(
        canonical.encode("utf-8")).hexdigest()
    return measured


def _raw_findings(bundle):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    film = bundle.get("film") if isinstance(bundle, dict) else {}
    film = film if isinstance(film, dict) else {}
    source = bundle.get("source") \
        if isinstance(bundle, dict) else {}
    source = source if isinstance(source, dict) else {}
    measured = bundle.get("measured") \
        if isinstance(bundle, dict) else {}
    measured = measured if isinstance(measured, dict) else {}
    text = source.get("text")
    dialect = str(source.get("dialect", "") or "").strip()
    target = source.get("target_s")
    complete = True
    conv_dialect = PHONEME_DIALECTS.get(dialect.lower())
    try:
        derived = arabic_phoneme_timing(
            text, rate=source.get("rate", 1.0),
            pausal=bool(source.get("pausal", False)),
            dialect=conv_dialect or "msa")
    except (ValueError, TypeError):
        derived = None
    facts = {
        "said": derived["said"] if derived else "",
        "word_count": derived["word_count"] if derived else 0,
        "phoneme_count": derived["phoneme_count"]
        if derived else 0,
        "total_s": derived["total_s"] if derived else None,
        "words_per_s": derived["words_per_s"]
        if derived else None,
        "vocal_ratio": derived["vocal_ratio"]
        if derived else None,
        "unknown": derived["unknown"] if derived else [],
        "target_s": target,
        "dialect": conv_dialect,
        "sha256": derived["sha256"] if derived else None,
    }

    if not str(film.get("name", "") or "").strip():
        add("phoneme-film-unnamed", "error",
            "the film is not named", "declare film.name",
            "declared")
        complete = False
    if not isinstance(text, str) or not text.strip():
        add("phoneme-text-undeclared", "error",
            "no exact text declared to convert",
            "declare source.text verbatim", "declared")
        complete = False
    if not dialect:
        add("phoneme-dialect-undeclared", "error",
            "no dialect declared for the spoken form",
            "declare source.dialect (msa or egyptian)",
            "declared")
        complete = False
    elif conv_dialect is None:
        add("phoneme-dialect-mismatch", "error",
            "dialect %r declared but the converter speaks "
            "only MSA and Egyptian: its timing would be "
            "wrong for that delivery" % dialect,
            "declare msa/egyptian, or use another front end",
            "dialect")
    if text and derived is None:
        add("phoneme-text-invalid", "error",
            "the declared text does not convert",
            "check rate (0.5..2.0) and text", "declared")
        complete = False

    if derived is not None:
        ratio = derived["vocal_ratio"]
        if ratio < PHONEME_VOCAL_MIN:
            add("phoneme-unvocalised", "error",
                "only %.0f%% of letters vocalised (min %.0f%%)"
                ": timing would be guessed"
                % (ratio * 100, PHONEME_VOCAL_MIN * 100),
                "vocalise the text (tashkeel) first",
                "vocalised")
        elif ratio < PHONEME_VOCAL_WARN:
            add("phoneme-thin-vocalisation", "warning",
                "%.0f%% of letters vocalised" % (ratio * 100),
                "vocalise the rest for exact timing",
                "vocalised")
        if derived["unknown"]:
            add("phoneme-unknown-chars", "error",
                "%d character(s) not converted: %s"
                % (len(derived["unknown"]),
                   " ".join(derived["unknown"][:8])),
                "spell numbers/Latin out, or drop them",
                "converted")
        wps = derived["words_per_s"]
        if not PHONEME_WPS_MIN <= wps <= PHONEME_WPS_MAX:
            add("phoneme-rate-implausible", "error",
                "%.2f words/s is outside %.1f..%.1f"
                % (wps, PHONEME_WPS_MIN, PHONEME_WPS_MAX),
                "adjust rate or text length", "timing")
        elif not PHONEME_WPS_WARN_LO <= wps \
                <= PHONEME_WPS_WARN_HI:
            add("phoneme-rate-unusual", "warning",
                "%.2f words/s is unusual for dua delivery"
                % wps, "check the rate", "timing")
        if target is not None:
            try:
                target_f = float(target)
            except (TypeError, ValueError):
                target_f = 0.0
            if isinstance(target, bool):
                target_f = 0.0
            if target_f > 0 and derived["total_s"]:
                drift = abs(derived["total_s"] - target_f) \
                    / target_f
                facts["target_drift"] = round(drift, 6)
                if drift > PHONEME_TARGET_MAX:
                    add("phoneme-duration-off-target", "error",
                        "spoken %.2fs vs target %.2fs (%.0f%% "
                        "off, max %.0f%%)"
                        % (derived["total_s"], target_f,
                           drift * 100,
                           PHONEME_TARGET_MAX * 100),
                        "trim text or change rate", "timing")
                elif drift > PHONEME_TARGET_WARN:
                    add("phoneme-duration-near-target",
                        "warning",
                        "spoken %.2fs vs target %.2fs"
                        % (derived["total_s"], target_f),
                        "nudge rate to land on target",
                        "timing")
        shipped = measured.get("phonemes")
        tile_bad = 0
        if isinstance(shipped, list):
            prev_end = None
            for ph in shipped:
                if not isinstance(ph, dict):
                    tile_bad += 1
                    continue
                try:
                    start = float(ph.get("start", 0))
                    end = float(ph.get("end", 0))
                except (TypeError, ValueError):
                    tile_bad += 1
                    continue
                if end <= start:
                    tile_bad += 1
                if prev_end is not None \
                        and start < prev_end - 1e-6:
                    tile_bad += 1
                prev_end = end
        if tile_bad:
            add("phoneme-track-broken", "error",
                "%d shipped phoneme(s) overlap or run "
                "zero-length" % tile_bad,
                "ship the converter track verbatim", "timing")
        if measured.get("phonemes") != derived["phonemes"] \
                or measured.get("words") != derived["words"] \
                or measured.get("said") != derived["said"]:
            add("phoneme-measured-mismatch", "error",
                "shipped track is not the declared text's "
                "conversion",
                "ship arabic_phoneme_timing output verbatim",
                "output")
        shipped_dialect = measured.get("dialect")
        if conv_dialect and shipped_dialect \
                and shipped_dialect != conv_dialect:
            add("phoneme-measured-dialect-mismatch", "error",
                "shipped track is %s but the job declares %s"
                % (shipped_dialect, conv_dialect),
                "convert in the declared dialect", "dialect")
        if measured.get("sha256") != derived["sha256"]:
            add("phoneme-sha-mismatch", "error",
                "track sha256 does not match the re-derived "
                "track", "pin the converter sha256", "output")

    status = measured.get("status")
    if status not in PHONEME_STATUSES:
        add("phoneme-status-unknown", "error",
            "job status %r is not completed/failed" % (status,),
            "report the job status honestly", "output")
        complete = False
    elif status == "failed":
        add("phoneme-output-failed", "error",
            "the phoneme conversion failed",
            "fix the conversion before shipping", "output")

    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    verified = complete and errors == 0 and warnings == 0
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    raw_codes = {f["code"] for f in raw}
    waived, extra = [], []
    for entry in accepted or []:
        entry = entry if isinstance(entry, dict) else {}
        code = entry.get("code")
        reason = str(entry.get("reason", "") or "").strip()
        if not reason:
            extra.append({
                "code": "phoneme-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with no "
                           "reason" % (code,),
                "hint": "accept only with exact code + reason",
                "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "phoneme-accept-unknown-code",
                "severity": "error",
                "message": "accepted code %r matches no finding"
                           % (code,),
                "hint": "accept only a finding actually raised",
                "guarantee": "accepted"})
        elif code not in waived:
            waived.append(code)
    final = [f for f in raw if f["code"] not in waived]
    return final + extra, waived


def _evaluate(bundle):
    raw, complete, verified, facts = _raw_findings(bundle)
    accepted = bundle.get("accepted") \
        if isinstance(bundle, dict) else []
    accepted = accepted if isinstance(accepted, list) else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(bundle):
    if not isinstance(bundle, dict):
        raise ValueError("phoneme bundle must be a dict")
    film = bundle.get("film") \
        if isinstance(bundle.get("film"), dict) else {}
    source = bundle.get("source") \
        if isinstance(bundle.get("source"), dict) else {}
    accepted = []
    for a in bundle.get("accepted", []) or []:
        a = a if isinstance(a, dict) else {}
        accepted.append({"code": a.get("code"),
                         "reason": a.get("reason")})
    return {"film": {"name": film.get("name")},
            "source": {"text": source.get("text"),
                       "dialect": source.get("dialect"),
                       "rate": source.get("rate", 1.0),
                       "pausal": bool(source.get(
                           "pausal", False)),
                       "target_s": source.get("target_s")},
            "measured": dict(bundle.get("measured") or {}),
            "accepted": accepted}


def phoneme_plan(bundle):
    """خطّط بوابة phoneme_timing. ``bundle`` هو ``{"film":
    {"name"}, "source": {"text", "dialect", "rate", "pausal",
    "target_s"}, "measured": <مخرج arabic_phoneme_timing>,
    "accepted": [...]}``. الجاهزية تحتاج صفر أخطاء واكتمالًا
    وتحققًا (مشكول، محوّل، موقّت، معاد اشتقاقه)."""
    normalised = _normalise(bundle)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "phoneme", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "phoneme_ready": errors == 0 and complete and verified,
        "complete": complete,
        "phoneme_verified": verified,
        "facts": facts})
    return normalised


def phoneme_check(plan):
    """تحقق من قاموس :func:`phoneme_plan`؛ النتائج يعاد
    اشتقاقها ولا تُؤخذ من الخطة أبدًا."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "phoneme":
        raise ValueError("not a phoneme_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "phoneme_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "phoneme_verified": verified,
            "facts": facts,
            "coverage": phoneme_coverage()}


def phoneme_report(plan):
    """نتيجة البوابة + عدّ لكل كود لمسار فونيمات واحد."""
    result = phoneme_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = phoneme_text(plan)
    return result


def phoneme_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = phoneme_check(plan)
    lines = ["phoneme: %d error(s), %d warning(s), "
             "phoneme_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["phoneme_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def phoneme_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج صريحة:
    arabic_phoneme_timing يحوّل ويوقّت، وهذه البوابة تحكم
    على التشكيل/التحويل/المعدل/اللهجة؛ توليد الصوت يبقى
    لخلفية الصوت ولا يحل أبدًا محل صوت الدعاء المرجعي."""
    pipeline = [
        ("declared", "covered", "الفيلم والنص واللهجة معلنة"),
        ("vocalised", "covered", "التشكيل يُقاس لا يُخمَّن"),
        ("converted", "covered", "قواعد الشمسية/الوصل/الشدة/التنوين/المد"),
        ("timing", "covered", "مسار فونيم+كلمة بمعدل محدود"),
        ("dialect", "covered",
         "فصحى + مصرية قاهرية، وغيرهما ومسار مخالف يرفضان"),
        ("output", "covered", "المسار معاد اشتقاقه والهاش مثبّت"),
        ("synthesis", "new", "توليد الصوت لخلفية الصوت، لا بديل عن المرجع"),
    ]
    return {"total": len(PHONEME_GUARANTEES),
            "enforced": len(PHONEME_GUARANTEES),
            "guarantees": [g[0] for g in PHONEME_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {text, dialect, film?, rate?, pausal?,
    target_s?} فيُحوَّل النص هنا (mode: "convert"). بلا
    measured وبلا نص تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("phoneme_timing needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("measured"), dict):
        source = dict(bundle.get("source") or {})
        text = bundle.get("text", source.get("text"))
        if not isinstance(text, str) or not text.strip():
            raise ValueError(
                "phoneme_timing needs measured, or text")
        source.setdefault("text", text)
        for key in ("dialect", "rate", "pausal", "target_s"):
            if key in bundle:
                source.setdefault(key, bundle[key])
        source.setdefault("dialect", "msa")
        bundle["source"] = source
        # لهجة غير مدعومة تُحوَّل فصحى هنا لترفضها البوابة
        # بكود صريح بدل استثناء من المعالج.
        conv = PHONEME_DIALECTS.get(
            str(source.get("dialect", "") or "")
            .strip().lower(), "msa")
        bundle["measured"] = arabic_phoneme_timing(
            text, rate=source.get("rate", 1.0),
            pausal=bool(source.get("pausal", False)),
            dialect=conv)
        mode = "convert"
    report = phoneme_report(phoneme_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "convert":
        report["said"] = bundle["measured"]["said"]
        report["words"] = bundle["measured"]["words"]
        report["phonemes"] = bundle["measured"]["phonemes"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة توقيت الفونيمات: حوّل نصًا عربيًا مشكولًا إلى "
        "مسار فونيمات موقّت (إدغام شمسية وهمزة وصل وشدة وتنوين "
        "ومد وثنائيات) واحكم على التشكيل والمجهول ومعدل الكلمات "
        "والانحراف عن الهدف واللهجة (فصحى/مصرية) بهاش مثبّت",
        "film{name}, source{text, dialect, rate?, pausal?, "
        "target_s?}, measured? | text + dialect?, accepted?"),
}
