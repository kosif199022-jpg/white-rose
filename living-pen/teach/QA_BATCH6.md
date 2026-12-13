# QA Batch 6 — Verification Report (2026-12-02)

Disk-only QA of 3 just-completed wave-5 lessons. No lesson file was edited.
No Scribd, browser, or book source was touched.

## Results table

| Lesson | Rules counted vs claimed | Exercises counted vs claimed | Code run result | Figures present? | Honesty Notes verdict | Verdict |
|---|---|---|---|---|---|---|
| Harry Potter and the Cursed Child (Arabic) — `novels/harry-potter-cursed-child-arabic.md` (31,304 bytes) | 24 counted (`### القاعدة N` headings 1–24) vs 24 claimed — match | 10 counted (numbered items 1–10 in section د) vs 10 claimed — match | `novels/cursed_child_demo.py` — exit 0, `checks passed` (dialogue-conflict generator, time-travel consequence engine, 4-beat scene template) | None claimed, none present — consistent | PASS. States exactly what was read: local file `~/workspace/books/safari-alt.pdf`, 390 pp, full extracted text lines 1–10092 read in sequential windows; 75 scenes counted (19+20+21+15); states what was NOT read (pages as images, no visual elements); explicitly "لا يوجد اقتباس حرفي من المسرحية في هذا الدرس". Longest quoted passage in the file is 34 chars («الفصل الثامن عشر» — a scene title, itself flagged as a likely typo in the notes). No verbatim novel text found. Extraction defects disclosed (garbled spots, reversed years 4991/1994, erased translator name — not guessed). | **VERIFIED** |
| An Accurate Eye (Rousar) — `drawing/an-accurate-eye-rousar.md` (39,755 bytes) | 21 counted vs 21 claimed — match | 10 counted vs 10 claimed — match | `drawing/accurate_eye_demo.py` — exit 0, `checks passed`; regenerates all 6 figures via `savefig` | Yes — all 6 claimed PNGs exist in `drawing/figures/` (25,318–53,767 bytes, matching the lesson's "25–54 KB" claim): fig1 959×247, fig2 959×674, fig3 656×639, fig4 701×789, fig5 1302×584, fig6 785×669; all valid PNG data. fig1 opened with PIL: 959×247 RGBA — renders. | PASS. States exactly what was read: Scribd doc 449424765, lines 0–3032 in 7 consecutive windows, no 429; full chapter/page map (pp 5–89). States what was NOT read/seen: exercise pages 1–31 are drawings — only their titles/text layer were read, exercise content taken from the author's adjacent text descriptions, and the exercise illustrations (Bargue p 9, dividers arm p 50, Minis) were NOT seen visually. Quotes are attributed short phrases only; rules/exercises/code/figures stated as original paraphrase/rebuild. Self-check counts confirmed. | **VERIFIED** |
| Smart Thinking (Greetham) — `thinking/smart-thinking-greetham.md` (33,908 bytes) | 30 counted vs 30 claimed — match | 10 counted vs 10 claimed — match | `thinking/smart_thinking_demo.py` — exit 0, `checks passed` (tragedy-prototype concept analysis, network-grid ranking + paired comparison, Bayes with natural frequencies: P(disease\|positive) = 0.043) | None claimed, none present — consistent | PASS. Discloses the structural (not verbatim cover-to-cover) read explicitly under «ما لم يُقرأ حرفيًا كلمة بكلمة»: verbatim reading only of lines 1–1500 (cover, intro, Ch 1, start of Ch 2); a systematic structural sweep of all 14,306 lines (all headings, definitions, all 18 chapter summaries, all "try this" lists, targeted verbatim passages); pp 301–329 (notes/bibliography/index, lines 13694–14306) headings/index only; companion website never opened. No long verbatim sentence copied. **Classified PARTIAL, not fully-read** — see PROGRESS.md §42 line 696 («التصنيف: PARTIAL — لا يُحسب في إجمالي "مقروء كاملًا"») and its completion queue note. | **VERIFIED** |

## Summary

- **VERIFIED: 3 / 3. RETURNED: 0.**
- Fully-read vs partial:
  - Harry Potter and the Cursed Child (Arabic) — **FULLY-READ** (full extracted text, lines 1–10092, 390 pp).
  - An Accurate Eye (Rousar) — **FULLY-READ** (text layer lines 0–3032, complete; exercise *drawings* not seen visually — disclosed, does not change the text-read classification).
  - Smart Thinking (Greetham) — **PARTIAL** (verbatim lines 1–1500 + full structural sweep of 14,306 lines; pp 301–329 headings only). Correctly classified PARTIAL in PROGRESS.md; queued for completion by a verbatim-read worker.

## Notes / minor discrepancies (not defects — no return)

1. **PROGRESS.md line 712** states the Harry Potter cleaned text as «9,702 سطرًا»; the lesson itself (and its source table) says 10,092 cleaned lines (9,983 raw). The lesson is internally consistent; the PROGRESS.md figure looks like a transcription slip. Suggest correcting PROGRESS.md to 10,092.
2. **Smart Thinking header wording:** the lesson's intro line says «الكتاب كامل من ملف محلي» ("the whole book, from a local file"). Read strictly it could be misread as a full-read claim, but the Honesty Notes immediately below it disclose the structural read in full, and PROGRESS.md classifies the lesson PARTIAL. Suggest rewording the intro to «الكتاب من ملف محلي» to remove the ambiguity — optional, not a return.
3. All three lessons' claimed counts match the counts in PROGRESS.md (HP 24/10, Accurate Eye 21/10, Smart Thinking 30/10) and the actual on-disk counts.
