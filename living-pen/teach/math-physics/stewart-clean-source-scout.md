# Stewart Calculus 8th edition — clean-source scout report (W7-11)

**Date:** 2026-12-02 ~19:56 Asia/Riyadh
**Scout:** W7-11 (scout only — no lesson written, no book read in full)
**Target:** James Stewart, *Calculus*, 8th edition, Cengage 2016 (plain edition, ISBN 9781285740621, 1,222 pp; ch. 6 = Inverse Functions; answers in Appendix H).
**Background:** Scribd doc 1061937401 is CORRUPT — only lines 0–~1630 are genuine Stewart front matter; lines ~1636–5040 are random fragments from unrelated books. See `teach/math/calculus-stewart-BLOCKED.md` §W7-04 and `teach/MATH_PHYSICS.md` row 3.

## Verdict

**NO fully verified clean single source found** for a complete read of the book (ch. 1–17 + appendices) in one readable place.

- **Best verified-readable source (partial):** AnyFlip "Calculus – Part 2 – Early Transcendentals – 8th Edition (2015) – pages 501–1000" — real body text verified by direct opens, but it covers only book pp. ~469–968 (ch. 6 Problems Plus → ch. 14.7), and it is the **Early Transcendentals** edition, not the plain *Calculus* 8th ed.
- **Most promising unverified lead:** docero.net PDF of *Calculus: Early Transcendentals* 8th ed — 1,397 pages, 32.5 MB, full TOC verified, but the body text was NOT verifiable through a text fetch (preview is image-based). A browser worker would need to download the PDF and verify it page by page.
- **Plain-edition lead (unverified):** sciarium.com DJVU of *Calculus* 8th ed (1,222 pp, ISBN 9781285740621) — download-only, body not verified, likely needs registration.

**Important edition note:** every readable candidate found is the **Early Transcendentals** 8th edition (ISBN 9781285741550, 1,397 pp), which reorders material vs. the plain *Calculus* 8th ed (e.g. exponentials/logarithms in ch. 1/3 instead of ch. 6; answers in Appendix I instead of H). A lesson taught from the ET edition is NOT a lesson from the plain *Calculus* 8th ed listed in MATH_PHYSICS.md row 3. The coordinator/owner must decide whether the ET edition is an acceptable substitute before any lesson worker starts.

## Candidates ranked (best first)

### 1. AnyFlip — Part 2, Early Transcendentals 8th ed (VERIFIED PARTIAL — real body text)
- **URL:** https://anyflip.com/sisog/kzrz/basic (root) and https://anyflip.com/sisog/kzrz/basic/451-500 (page-range view); published by "Johnny", 2020-06-15.
- **Claimed coverage:** book pages 501–1000 (title: "pages-501-1000").
- **Total served:** root view 4,629 lines; 451–500 view 4,678 lines.
- **Exact checks done (direct opens):**
  - Root view L0–429: book pp. 469–474 — ch. 6 Problems Plus (buoyancy, clepsydra, taco volume) then ch. 7 "Techniques of Integration" intro and §7.1 Integration by Parts (worked examples ∫x sin x dx, ∫ln x dx, ∫t²eᵗ dt). Real Stewart body text, formulas present (OCR-noisy, as expected).
  - Root view L4400–4629 (tail): ends at §7.7 Approximate Integration, book p. 518 (Trapezoidal/Midpoint error bounds, Example 2, n > 40.8). So the root view serves flipbook pages 1–50 only (book pp. 469–518).
  - 451–500 view L0–427: §14.3 Partial Derivatives, book pp. 919–924 — Clairaut's Theorem, Laplace/wave equations, Cobb-Douglas production function, exercises. Real body text.
  - 451–500 view L4400–4678 (tail): ends at §14.7 Maximum and Minimum Values exercises, book p. 968. So this range serves flipbook pages 451–500 (book pp. ~919–968). Book pp. 969–1000 did NOT appear in the served text.
  - Search-result snippets corroborate middle ranges (not directly opened): 51–100 → pp. 519–534 (§7.7–7.8); 201–250 → pp. 669–694 (ch. 10–11); 251–300 → pp. 719–757 (§11.3, §11.8–11.9).
- **Coverage verdict:** verified body text for book pp. 469–518 and 919–968; middle ranges corroborated only by search snippets. Chapters 15–17 and appendices A–I are NOT in this flipbook (it ends ~p. 968–1000 at best). Chapters 1–6 body are NOT in it (Part 2 starts at ch. 6 Problems Plus).
- **Use:** a lesson worker could read ch. 7–14.7 from this source by walking the ten page-range URLs (`/basic/1-50`, `/basic/51-100`, … `/basic/451-500`). It does NOT by itself satisfy the full-read rule for the whole book.

### 2. docero.net — *Calculus: Early Transcendentals* (Eighth Edition) PDF (UNVERIFIED BODY — full book on paper)
- **URL:** https://docero.net/doc.php?id=Calculus%20Early%20Transcendentals%20%28Eighth%20Edition%29%20%5Bcalculus-early-transcendentals-8th-edition-james-stewart%5D
- **Stated size:** 1,397 pages • 781,807 words • PDF • 32.5 MB • uploaded 2026-11-03 • 43,144 downloads • publisher Cengage Learning, 2016.
- **Exact check done:** opened the page (75 lines served). The served text is the complete table of contents only — ch. 1–17 + appendices A–I + Index, matching the ET 8th ed exactly. "Preview / 1397" is shown, but the preview pages are image-based: no body text beyond the TOC was served, so the body could NOT be verified by text fetch.
- **Coverage verdict:** plausibly the complete book as a downloadable PDF, but body unverified. A browser worker must download the PDF and verify body text (spot-check ch. 2, 5, 11, 17 and the final pages) before any lesson worker relies on it.
- **Use:** the single most promising lead for a complete read — if the download verifies clean.

### 3. SlideShare — *Early_TranscEndEnTals_EighTh_EdiTion.pdf* (REJECTED — front matter + ch. 1 only)
- **URL:** https://www.slideshare.net/slideshow/earlytranscendentalseightheditionpdf/255921498 (published 2023-02-19).
- **Total served:** 11,393 lines.
- **Exact checks done:**
  - Opened L0–507: title page, copyright (© 2016 Cengage, ISBN 978-1-285-74155-0), full TOC (ch. 1–17 + appendices).
  - Opened L10800–11393 (tail): the served text ENDS at slide 100 — "68 Chapter 1 Functions and Models" (§1.5 Inverse Functions and Logarithms exercises + ch. 1 Review/Concept Check). The book's end is NOT there.
  - `browser.find` for "Second-Order Differential Equations" → only hit L632, inside the TOC. `browser.find` for "Fundamental Theorem of Calculus" → only hit L318, inside the TOC.
- **Coverage verdict:** served text = front matter + Chapter 1 only (book pp. i–68). Chapters 2–17 and appendices are absent from the served text. Same trap as the corrupt Scribd doc: a large line count does not prove the book's end is present. REJECTED as a full-read source. (The underlying upload may contain more slides, but nothing beyond slide 100 was verifiable by text fetch.)

### 4. sciarium.com — *Stewart J. Calculus* DJVU, 8th ed (UNVERIFIED — download-only, plain edition)
- **URL:** https://sciarium.com/file/650309/
- **Stated:** "8th edition. — Boston: Cengage Learning, 2016. — 1222 p. — ISBN: 9781285740621." — this IS the plain *Calculus* 8th ed (1,222 pp), the exact target edition.
- **Exact check done:** opened the page (376 lines served). Served text = "To the Student" excerpt + full chapter listing (Functions and Limits, Derivatives, Applications, Integrals, Applications of Integration, Inverse Functions ch. 6, Further Applications, Differential Equations, Parametric/Polar, Series, Vectors, Vector Functions, Partial Derivatives, Multiple Integrals, Vector Calculus, Second-Order Differential Equations, appendixes A–H + answers). No body text served; it is a file-download page, and the DJVU file itself was not opened or verified.
- **Coverage verdict:** correct edition on paper, but body completely unverified and access likely requires registration/download. A browser worker would need to obtain the file and verify it. Second-best lead after docero, and the only plain-edition lead found.

### 5. archive.org — item `calculus0002jame` (REJECTED — no files)
- **URL:** https://archive.org/details/calculus0002jame
- **Exact check done:** opened the details page (9 lines served — donation banner only) and searched the identifier. Search result for the item states: "64 Views — DOWNLOAD OPTIONS: No suitable files to display here. — IN COLLECTIONS: Internet Archive Books — Uploaded by station34.cebu on January 24, 2023."
- **Coverage verdict:** metadata-only shell, no readable files, no `_djvu.txt`. REJECTED.
- The only Stewart-related archive.org full text found is `exerciciosresolvidosjamesstewartvol.` — a **Student Solutions Manual for Multivariable Calculus, 7th edition** (Clegg & Frank) — solutions only, wrong edition, REJECTED as a textbook source.

### 6. tbooks.solutions — *Calculus Early Transcendentals* 8th ed (REJECTED — metadata-only listing)
- **URL:** https://www.tbooks.solutions/calculus-early-transcendentals-james-stewart-8th-edition/
- **Exact check done:** opened the page (384 lines served). It is only a chapter/section listing (Preview → ch. 1–11 → Appendixes A–I → Index). No body text, no readable content, no download link in the served text.
- **Coverage verdict:** table of contents only. REJECTED.

### 7. Scribd — no other copy found (REJECTED / none)
- **Searches run:** `site:scribd.com Stewart Calculus 8th edition`; `scribd "Calculus Early Transcendentals" Stewart 8th edition document`; `"scribd.com/document" Stewart "Calculus" "8th Edition" "Early Transcendentals" -1061937401`.
- **Result:** every Scribd hit for the book is the same corrupt doc 1061937401 (or syllabus/curriculum documents merely citing Stewart, or the 7th-edition Precalculus doc 1067373025). No second Scribd document of Stewart Calculus 8th ed (plain or ET) surfaced.
- **Also noted, not sources:** studysoup.com (exercise answers only, paywalled solutions site), stuvia.com (solutions manual for sale), stewartcalculus.com (official Cengage companion site — homework hints/additional examples only, not the book text), Google Books (7th ed, 2012, preview only), perlego.com (ET Metric 9th ed, subscription).

## Recommendation

**Do NOT launch a lesson worker on any source verified above — none covers the whole book.**

Recommended next steps, in order:
1. **Best path — verify the docero PDF:** a browser-capable worker downloads the 32.5 MB PDF from docero.net (candidate 2), checks that it is the complete ET 8th ed (spot-check ch. 2 limits, ch. 5 Fundamental Theorem, ch. 11 Taylor series, ch. 17 second-order ODEs, Appendix I answers, and the final Index page), and saves a local copy. If it verifies clean, the lesson worker reads from the local copy. (Note: this is the ET edition — the owner/coordinator must first confirm the ET edition is an acceptable substitute for the plain *Calculus* 8th ed in MATH_PHYSICS.md row 3.)
2. **Alternative — plain edition via sciarium:** a browser worker obtains the DJVU from sciarium.com file 650309 (candidate 4) and verifies it the same way. This is the only plain-edition lead; it is unverified and may need registration.
3. **Fallback — patchwork (does NOT satisfy the full-read rule for one lesson):** AnyFlip Part 2 (ch. 7–14.7, verified) + SlideShare (ch. 1, verified) still leaves ch. 2–6, ch. 14.8–17 and appendices A–I uncovered, and no Part 1 / Part 3 of the AnyFlip set could be found (searched "Calculus – Part 1/Part 3", "anyflip sisog", "pages-1001-1397" — no hits). A patchwork lesson would violate the standing full-read rule, so do not use it unless the owner explicitly re-scopes the lesson.
4. **If neither download verifies:** the book stays BLOCKED; the remaining route is the owner uploading a local copy (PDF/text) to the Drive "Books for Muse" folder or `~/workspace/books/`, as already noted in `calculus-stewart-BLOCKED.md` §W6-20.

## What was NOT done (per task)
- No lesson file, demo, or rules were written. No lesson was assigned.
- No 429 was hit during this scout (all checks were `browser.search` / `browser.open` text fetches, no Scribd reader windows were opened).
- No file was downloaded (download verification is left to a browser-capable worker).
