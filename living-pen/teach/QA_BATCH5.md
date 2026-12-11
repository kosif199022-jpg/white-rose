# QA Batch 5 — Verification Report (disk-only, 2026-12-02)

Scope: 3 just-completed lessons, verified on disk only — no Scribd, no browser, no book source fetched. No lesson file was edited.

Counting methods used (reproducible):
- kosif-audit-pro / Lateral: `grep -c '^### القاعدة'` for rules; numbered items `1.`–`10.` in section (د) for exercises.
- التغيير للأفضل: rules counted as `grep -cE '^[0-9]+\. \*\*'` restricted to section (أ), lines 10–109 (the `### القاعدة` pattern gives 0 here and is WRONG for this lesson — it has only 5 `###` part headings). Whole-file count of that pattern is 91 because it also matches the 10 exercise items in section (د); the rules-only count is 81.

## Results table

| Lesson | Rules counted vs claimed | Exercises counted vs claimed | Code run result | Figures present? | Honesty Notes verdict | Verdict |
|---|---|---|---|---|---|---|
| kosif-audit-pro (`repos/kosif-audit-pro.md`, 31,390 bytes) | 19 / 19 (PROGRESS.md §41) — match | 10 / 10 — match | `repos/kosif_audit_pro_demo.py` — exit 0, tail `checks passed` | None claimed, none needed (no `.png`/figure refs; the two "لوحة" hits are prose, not figures) | PASS — states exactly what was read (README 0–98, ARCHITECTURE.md 0–90, LINEAGE_AND_DECISIONS.md 0–51, SECURITY.md 0–37, repo page) and what was NOT read (no code file at all: lib/, components/, app/, db/, scripts/, worker/, tests/, etc.; no package.json/configs; repo never run). Licence honestly "غير مذكور", no code copied, `derive_opinion` flagged as teaching-only demo. No invented claim found. | **VERIFIED** |
| Lateral Thinking Course (`thinking/lateral-thinking-course.md`, 34,244 bytes) | 18 / 18 (PROGRESS.md §41) — match | 10 / 10 — match | `thinking/lateral_thinking_demo.py` — exit 0, tail `checks passed` | None claimed, none needed (no `.png`/figure refs) | PASS — exemplary. States full read of local txt lines 1–3614, pp. 1–100, chapter list, all 10 activities named. States what was NOT read (p. 100 likely blank, not visually checked; no second copy compared; Think Tank SFI program never tried). Flags the book's own unverified claims as the book's, not facts (10%-of-brain, clairvoyance, "64 numbers sum to 66,424,722" with no derivation, historical figures). Corrects a wrong attribution (Bryan Greetham → printed author is Lateral Thinking Mind, 2014). **Disk corroboration:** `~/workspace/books/txt/lateral-thinking-course.txt` is exactly 3,614 lines, contains exactly 100 form-feed page breaks, and ends with `...unimportant details.\n\f` — matches the Notes exactly. | **VERIFIED** |
| التغيير للأفضل (`scribd/change-for-better-arabic.md`, 41,674 bytes) | 81 / 81 (PROGRESS.md §41) — match (parts: 5 + 8 + 15 + 29 + 24 = 81) | 10 / 10 — match | `scribd/change_better_arabic.py` — exit 0, tail `كل الفحوصات نجحت: العادات، التركيز، القرارات، كايزن/20 ساعة، الأولويات، المنخفض.` | None claimed, none needed (no `.png`/figure refs; "لوحة «أحبك يا أمي»" is an example inside rule 75 prose) | PASS on the required point — Notes state explicitly: "هذا الدرس مبني على ملخصات الكتاب لا على الكتب الأصلية الـ21؛ والمؤلف نفسه يؤكد أن الملخصات لا تغني عن الأصول." Also states source (Scribd doc 704601936, lines 0–8230, 100%), the 21 summaries by name, the split read (0–1115 by a prior worker, 1115–8230 by this worker in 13 windows, no 429), and the OCR/scanned-text caveat. No verbatim text claimed beyond short attributed quotes. | **RETURNED** — two self-contradictory counts inside the rules (see defect below) |

## Defect — التغيير للأفضل (RETURNED)

Two rules state a number and then list a different number of items (verified by manual enumeration and by `؛`-separator counts on disk):

1. **Rule 53 (line 75):** heading says «**سبع حقائق عن الخوف:**» but the body enumerates **8** items: (1) مواجهته أسهل من التعايش معه؛ (2) المشكلة في فهمك له لا فيه؛ (3) وسّع منطقة راحتك…؛ (4) تخلّص من عقلية الضحية…؛ (5) ابنِ نموذج عدم الخسارة…؛ (6) الأمان بالقدرة على التعامل لا بامتلاك الأشياء؛ (7) لا تربط حياتك كلها بشيء واحد؛ (8) قل «نعم» لما يحدث بدل «لا»….
2. **Rule 72 (line 97):** heading says «**احذر ثمانية انحيازات (دوبيلي):**» but the body enumerates **9** items: التنافر المعرفي، تأثير الهالة، انحياز المصلحة الذاتية، التفلسف، التفكير المستحث، انحياز الفعل، السببية المضللة، إهمال المعدل الأساسي، وانحياز السفينة الناجية. Exercise 9 (line 151) repeats the wrong number: «واحد من الانحيازات الثمانية».

Fix required (worker to reconcile against the source summary, no re-read needed beyond the cited summary): either correct the number words («سبع» → «ثماني»، «ثمانية» → «تسعة» + exercise 9 wording) or drop the extra item(s) if the source lists fewer. All other enumerated counts in the lesson were spot-checked and are correct (e.g. rule 28: 7 habits = 7; rule 33: 7 tools = 7; rule 35: 11 obstacles = 11; rule 43: 8 steps = 8; rule 59: 7 mechanisms = 7).

Minor observation (not a defect): rule 36 in section (أ) is itself an exercise («تمرين اكتساب التركيز في خمس خطوات») — it is correctly counted as rule 36 of 81, but it reads as an exercise embedded in the rules.

## Summary

- **VERIFIED: 2 / 3** — kosif-audit-pro, Lateral Thinking Course.
- **RETURNED: 1 / 3** — التغيير للأفضل (defect above; counts, code and Honesty Notes otherwise pass).
- No count discrepancies vs PROGRESS.md §41 in any lesson (19/10, 18/10, 81/10 all match exactly).
- All 3 companion code files run clean, exit 0.
- No figures are claimed by any of the 3 lessons, so there was nothing to check on disk for figures.

## Fully-read vs partial classification

| Lesson | Classification |
|---|---|
| kosif-audit-pro | **PARTIAL by design (INDEX-ONLY / patterns-only)** — all 4 docs read in full, but zero code files read and the repo never run; licence undeclared. Same classification as QA batch 3, which already verified this lesson (19/19) — this batch's re-count agrees. |
| Lateral Thinking Course | **FULLY READ** — entire source text verified on disk (3,614 lines, 100 pages, exact tail match). |
| التغيير للأفضل | **FULLY READ as a book, with a scope caveat** — the published book (21 summaries, Scribd lines 0–8230) is stated as read 100%, but it is a summaries book, NOT a read of the 21 original books; the Honesty Notes state this plainly. It must not be counted as 21 books read. |
