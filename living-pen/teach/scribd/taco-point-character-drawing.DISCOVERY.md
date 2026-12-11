# DISCOVERY — Lezhin TACO «Point Character Drawing» (Scribd doc 645473880)

- **Worker:** W10-337 (discovery only — no segment readers launched)
- **Date:** 2026-12-03
- **Verdict: READY TO LAUNCH READERS** ✅

## Book identity — DO NOT CONFUSE

- **This book:** «Lezhin - TACO - Point Character Drawing (PDFDrive)», Scribd doc **645473880**, **223 pages**, uploaded by Iara Beltran, 368K views, 97% useful (190 votes). Korean, bilingual Korean/English captions. Author TACO (타코), ©2021, Lezhin. Vol. 1: 인체+팔 (Body + Arms). ISBN 979-11-6398-820-5.
- **Different book:** «Secret Character Drawing» (doc 546397265, 768 pp, read to p. 320) — existing partial lesson `teach/scribd/taco-secret-character-drawing.md`. The new lesson is fully independent; do not merge.

## Page count — CONFIRMED 223

The Scribd document page HTML embeds exactly 223 JSONP page files, pages 1–223, no gaps. Title in page HTML: «Lezhin - TACO - Point Character Drawing ( PDFDrive )».

## The 403 problem — and the TRUE pattern

- The Secret book's screenshot pattern `screenshots.scribd.com/Scribd/252_100_85/1004/<docid>/<n>.jpeg` returns **HTTP 403** for doc 645473880 (pp. 1, 223) and for duplicate doc 696437396 p. 1. Body is S3 XML: `AccessDenied ... s3:ListBucket on resource: arn:aws:s3:::document-page-screenshots-production`. Browser headers (Chrome UA + Referer) do NOT fix it. The middle segment (`1004`) is per-document, so that pattern is dead for this book.
- **TRUE pattern found in the doc-page HTML:** the page embeds HTML5-reader JSONP files at
  `https://html.scribdassets.com/192d6pittsazyqhy/pages/<n>-<hash>.jsonp`
  and each JSONP contains an `image_layer` with the full-page image at
  `http://html.scribd.com/192d6pittsazyqhy/images/<n>-<hash>.jpg`
- **USE HTTPS for the images:** `https://html.scribd.com/192d6pittsazyqhy/images/<n>-<hash>.jpg`
  Plain `http://` returns 301 then intermittently an empty reply (HTTP 000). HTTPS works every time.
- **The `<hash>` is PER PAGE and MUST match exactly** — a wrong hash returns HTTP 403 (proven: p. 222 with p. 223's hash → 403). Do NOT guess hashes.
- **Full per-page URL list (all 223, verified extracted):** `teach/scribd/taco-point-image-urls.txt` — format `<page> <full https image URL>`. Segment readers: take your pages' URLs from that file, do not reconstruct them.
- **Page images are 904 px wide** (904×1048 / 904×1100), ~120–400 KB JPEG each — ~3.6× wider than the Secret book's 252-px screenshots. **No enlargement needed; read them at native size.** No text layer exists (image-only pages — scanned book); the JSONP files contain only an `image_layer`, no `text_layer`.
- JSONP files are gzip-compressed: fetch with `curl --compressed`.

## Verified example URLs (all HTTP 200, real JPEGs)

- p. 1: `https://html.scribd.com/192d6pittsazyqhy/images/1-c2684179bb.jpg` — 904×1048, 403,635 B, SHA-256 `d2e8762a05700e40aab5104f4e27761a370b844e26d95401d51e3256fe8442e4`
- p. 100: `https://html.scribd.com/192d6pittsazyqhy/images/100-25bc056284.jpg` — 904×1100, 206,751 B
- p. 222: `https://html.scribd.com/192d6pittsazyqhy/images/222-50f6f36c15.jpg` — 904×1100, 123,303 B
- p. 223: `https://html.scribd.com/192d6pittsazyqhy/images/223-9ccf8c026d.jpg` — 904×1100, 278,421 B

## Sample pages READ visually

- **p. 1 — COVER.** Large Korean title 포인트 캐릭터 드로잉, «POINT CHARACTER DRAWING», TACO, «1 인체+팔» (Part 1: Body + Arms), LEZHIN. Surrounded by brown-ink figure studies (standing/sitting bodies, hands, pelvis, arms). Fully legible at native 904 px.
- **p. 100 — content (printed p. 94, «94_Part 1 Body»).** Three side-view torso/hip figures with the rear leg highlighted yellow; Korean text + English translation, both legible: «If the leg behind the pelvis is positioned forwards or backwards, it will create a slightly twisted pelvic flow.» Two small walking figures bottom-right. **Bilingual Korean/English — readers must use both.**
- **p. 222 — COLOPHON (last content page).** ©타코 2021; 1st printing 2021-09-30, 3rd printing 2022-01-31; ISBN 979-11-6398-820-5 / set 979-11-6398-819-1; lezhin.com. Legible Korean.
- **p. 223 — plain dark-blue blank page** (back cover/endpaper, no content). Real page, not a fetch error.

**Legibility verdict:** excellent. At 904 px wide, both the drawings and the small Korean + English body text are clearly readable with no enlargement. Better than the Secret book's route.

**Page-number note:** Scribd page numbers run ~6 ahead of printed numbers (Scribd p. 100 = printed p. 94). Readers must cite **Scribd page numbers**.

## Duplicate doc 696437396 — BACKUP ROUTE VERIFIED ✅

- Same title, also 223 pages, own reader prefix `bup9f35c0buuxk5`, own per-page hashes.
- p. 1 image: `https://html.scribd.com/bup9f35c0buuxk5/images/1-b384e468c6.jpg` — HTTP 200, 403,635 B, **SHA-256 identical to main doc p. 1** (`d2e8762a…`) — same scan, confirmed.
- Use only if the main doc's images start failing. Its full hash list is recoverable the same way (doc-page HTML → `html.scribdassets.com/bup9f35c0buuxk5/pages/<n>-<hash>.jsonp`).

## Fallback sources — NOT NEEDED, NOT CHECKED

Scribd image route works end-to-end, so per task instructions no archive.org / PDFDrive search was done. No bulk download, no purchase, no mirrors used.

## Reader instructions (for the coordinator)

- 20 segment readers, one per range below. Each reader: download ONLY its pages' images from `teach/scribd/taco-point-image-urls.txt` (HTTPS, Chrome UA), read them visually at native size (contact sheets of 4 are fine, no enlargement needed), extract rules + knowledge + code in the standard lesson format, own words only.
- Stagger download bursts with 45-second gaps between windows (Secret sessions' rule). No text layer exists — visual read only.
- Control test (Secret doc) still works: `screenshots.scribd.com/.../1004/546397265/1.jpeg` → HTTP 200, 34,548 B — but that pattern does NOT apply to this book.

## The 20 contiguous page ranges (223 pages, no gaps, no overlaps)

| # | Pages | Count |
|---|-------|-------|
| 1 | 1–12 | 12 |
| 2 | 13–24 | 12 |
| 3 | 25–36 | 12 |
| 4 | 37–47 | 11 |
| 5 | 48–58 | 11 |
| 6 | 59–69 | 11 |
| 7 | 70–80 | 11 |
| 8 | 81–91 | 11 |
| 9 | 92–102 | 11 |
| 10 | 103–113 | 11 |
| 11 | 114–124 | 11 |
| 12 | 125–135 | 11 |
| 13 | 136–146 | 11 |
| 14 | 147–157 | 11 |
| 15 | 158–168 | 11 |
| 16 | 169–179 | 11 |
| 17 | 180–190 | 11 |
| 18 | 191–201 | 11 |
| 19 | 202–212 | 11 |
| 20 | 213–223 | 11 |

Check: 3×12 + 17×11 = 36 + 187 = 223. ✅ Segment 20 includes the colophon (p. 222) and blank back cover (p. 223).
