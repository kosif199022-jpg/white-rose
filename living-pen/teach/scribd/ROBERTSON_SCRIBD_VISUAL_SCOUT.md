# SCOUT W6-13 — Robertson "How to Draw": Scribd-visual feasibility check

**Scout:** W6-13 (wave-6, discovery only — no lesson, no code, no figures)
**Date:** 2026-12-02 (~14:15–14:40 UTC)
**Question:** can Scott Robertson's *How to Draw* be re-read VISUALLY from Scribd page images, so the owner has a real choice between keeping the archive.org-sourced lesson (wave-6 worker W6-06) and a Scribd re-read?

## VERDICT: FEASIBLE ✅

A visual re-read of the whole book from Scribd page images **is possible**. Two working routes exist:

| Route | Doc 436479368 (211 pp) | Doc 556631788 (204 pp) |
|---|---|---|
| 252 px thumbnails (`screenshots.scribd.com`, wave-5 method) | **DOES NOT EXIST** — no thumbnail set for this upload (proven exhaustively, see below) | **WORKS** — prefix `363`, all sampled pages HTTP 200, real JPEGs 252×363 |
| Full-res page images (`html.scribd.com`, ~904 px wide) | **WORKS** — all sampled pages HTTP 200, real JPEGs ~904×1130 | **WORKS** — all sampled pages HTTP 200, real JPEGs 904×1278 |

**What this means for the owner:** the archive.org lesson (W6-06) is no longer the only source. A Scribd re-read can replace it or cross-check it. The best vehicle is **doc 556631788** (thumbnails + full-res both work); doc 436479368 is usable too, but only via the full-res route. The full-res route is the more legible of the two (see legibility notes).

**No 429 was hit** at any point in this probe — including during a 1,001-request parallel scan. A full re-read must still follow wave-5 discipline (sequential fetch, ~2–3 s gaps, stop on first 429).

---

## The two documents

- **Doc 436479368** — "How To Draw Scott Robertson and Thomas Bertling PDF", 211 pages, 7K views, 63% found useful (16 votes). Doc page fetch: HTTP 200, 1,300,269 bytes. Page-image key: `7k55jr4znk7f2290`.
- **Doc 556631788** — "How To Draw - Drawing and Sketching Objects and Enviroments From Your Imagination", 204 pages. Doc page fetch: HTTP 200, 1,321,136 bytes. Page-image key: `56g28nzmps9hw5d8`.

Background confirmed: `browser.open` on doc 436479368 serves 608 lines of text ending around book p. 015 ("Softness of the Drawing Surf…") — the text layer does cap at ~p. 016 as stated. The text route is dead past that; the visual routes below are the only way.

---

## How the thumbnail prefix works (key discovery)

The segment after `252_100_85/` in the wave-5 thumbnail URL is **the thumbnail HEIGHT in pixels at width 252** — i.e. `H = round(252 × page_height / page_width)` for that document's pages. Proven by wave-5 cases:

- Goldfinger doc 337346962 → `348` = thumbnails 252×348
- Winslow → `332` = 252×332 · Hogarth doc 392217868 → `324` = 252×324
- Taco doc 546397265 → `1004` = 252×1004 (very tall Korean pages)
- Cartoon Faces doc 686689353 → `331` = 252×331

For doc 556631788: page-1 image is 903×1302 → 252 × 1302/903 = 363.4 → **`363`**, confirmed by direct HTTP 200. For doc 436479368 the measurable aspects give 306 (p. 1 image 904×1098), 315 (interior images 904×~1130) and 356/357 (page div 902×1276) — **all 403**, and the exhaustive scan below found no height at all.

---

## Route 1 — 252 px thumbnails (`screenshots.scribd.com`)

Pattern: `https://screenshots.scribd.com/Scribd/252_100_85/<HEIGHT>/<doc>/<n>.jpeg`

### Doc 556631788, HEIGHT = 363 — WORKS

| Page | HTTP | Bytes | Content-Type | Image | Real page? |
|---|---|---|---|---|---|
| 1 | 200 | 25,365 | image/jpeg | 252×363 | yes (cover) |
| 20 | 200 | 14,616 | image/jpeg | 252×363 | yes |
| 50 | 200 | 12,040 | image/jpeg | 252×363 | yes |
| 100 | 200 | 25,373 | image/jpeg | 252×363 | yes — viewed (see below) |
| 150 | 200 | 15,427 | image/jpeg | 252×363 | yes |
| 200 | 200 | 18,309 | image/jpeg | 252×363 | yes |

All six files are distinct (different MD5s) — no repeated placeholder. Page 100 viewed after 3× upscale (756×1089): real book page "CONTOUR LINES, OVERLAPPING AND LINE WEIGHT" (book p. 100), car perspective drawings and headings clear; dense small body text soft but partly legible — the same legibility profile wave-5 reported for Nicolaides/D'Amelio.

### Doc 436479368 — NO THUMBNAILS EXIST

Page 1 tested at 20+ candidate heights — **all HTTP 403** (447- or 467-byte S3 `AccessDenied` XML; Fastly user not authorized for `s3:ListBucket` on bucket `document-page-screenshots-production`):
`283, 306, 314, 315, 316, 317, 326, 330, 331, 332, 336, 348, 356, 357, 358, 359, 360, 436, 556, 999, 1004`. Page 20 also tested at 306/315/356 — all 403.

**Exhaustive scan:** every height 200–1200 for page 1 (parallel, 8 workers, ~1,001 requests, no 429, no unusual codes) — **0 hits**. The observed height range across all wave-5/6 docs is 283–1004, so 200–1200 covers it with margin. Conclusion: this upload simply has no screenshot/thumbnail set served — a property of the upload, not a transient error.

**Control (proves the 403 is prefix-specific, not a route outage):** known-good wave-5 thumbnail URLs still return HTTP 200 right now — Goldfinger `348/337346962/1.jpeg` (200, 18,037 B), Taco `1004/546397265/1.jpeg` (200, 34,548 B), Cartoon Faces `331/686689353/1.jpeg` (200, 35,225 B). Same-host, same-pattern requests succeed; only doc 436479368's prefixes fail.

### Alternate thumbnail sizes — both docs: NONE EXIST

Larger sizes return the same 403 + 447/467-byte error XML, matching wave-5 (Nicolaides: 360/512/800/1024 all failed; D'Amelio: larger sizes 403):

| Test | Result |
|---|---|
| Doc 556, `360_100_85/519/556631788/100.jpeg` | 403, 447 B |
| Doc 556, `512_100_85/737/556631788/100.jpeg` | 403, 447 B |
| Doc 556, `800_100_85/1152/556631788/100.jpeg` | 403, 467 B |
| Doc 556, `1024_100_85/1475/556631788/100.jpeg` | 403, 467 B |
| Doc 436, `360_100_85/450/436479368/1.jpeg` | 403, 467 B |
| Doc 436, `360_100_85/509/436479368/1.jpeg` | 403, 467 B |
| Doc 436, `512_100_85/640/436479368/1.jpeg` | 403, 447 B |
| Doc 436, `800_100_85/1000/436479368/1.jpeg` | 403, 467 B |

(Heights scaled from the 252 px height: doc 556 ×360/252, ×512/252, ×800/252, ×1024/252; doc 436 from candidate heights 315/356.) Only the 252 px size is ever served.

---

## Route 2 — Full-res page images (`html.scribd.com`) — WORKS ON BOTH DOCS

**How to get the URLs (reproducible):** the Scribd document page HTML embeds one JSONP URL per page:

`https://html.scribdassets.com/<key>/pages/<N>-<hash>.jsonp`

Each JSONP (HTTP 200, ~280 bytes) contains the page's image URL:

`http://html.scribd.com/<key>/images/<N>-<hash>.jpg`

- Doc 436479368 key: `7k55jr4znk7f2290` (211 JSONP URLs in the page HTML)
- Doc 556631788 key: `56g28nzmps9hw5d8` (204 JSONP URLs in the page HTML)

### Doc 436479368 (key `7k55jr4znk7f2290`)

| Page | Image URL (suffix) | HTTP | Bytes | Dimensions | Real page? |
|---|---|---|---|---|---|
| 1 | `1-02ad7109c7.jpg` | 200 | 263,962 | 904×1098 | yes (cover) |
| 20 | `20-e9f694d016.jpg` | 200 | 164,190 | 904×1134 | yes — viewed (see below) |
| 50 | `50-05ed05f49b.jpg` | 200 | 130,284 | 904×1130 | yes |
| 100 | `100-ff2baaf31f.jpg` | 200 | 319,864 | 904×1132 | yes |
| 150 | `150-154e4bbcdc.jpg` | 200 | 238,772 | 904×1130 | yes |
| 200 | `200-e2b792c16b.jpg` | 200 | 176,418 | 904×1127 | yes |

All `image/jpeg`, all distinct hashes (p. 50 re-fetched later: byte-identical, so the URLs are stable). Page 20 viewed: real book page, Chapter 02 "PERSPECTIVE TERMINOLOGY" (book p. 021) with the cone-of-vision diagram — **fully legible**, headings, body text and diagram labels all readable at native 904 px.

⚠️ **Use HTTPS for this host:** page 150 failed twice over plain `http://html.scribd.com` (connection error, HTTP 000, 0 bytes) and then succeeded over `https://html.scribd.com` (200, 238,772 B). The other four pages worked over plain HTTP, but HTTPS is the reliable scheme.

### Doc 556631788 (key `56g28nzmps9hw5d8`)

| Page | Image URL (suffix) | HTTP | Bytes | Dimensions | Real page? |
|---|---|---|---|---|---|
| 1 | `1-08901c70bc.jpg` | 200 | 439,575 | 903×1302 | yes (cover) |
| 20 | `20-0e70ed2704.jpg` | 200 | 276,770 | 904×1278 | yes |
| 50 | `50-8276159f92.jpg` | 200 | 235,324 | 904×1278 | yes |
| 100 | `100-3142d45500.jpg` | 200 | 446,256 | 904×1278 | yes — viewed (see below) |
| 150 | `150-c38c6ec594.jpg` | 200 | 287,947 | 904×1278 | yes |
| 200 | `200-0e0523abaa.jpg` | 200 | 405,928 | 904×1278 | yes |

All `image/jpeg`, all distinct hashes. Page 100 viewed: real book page "CONTOUR LINES, OVERLAPPING AND LINE WEIGHT" (book p. 100) — **fully legible** at native 904×1278, including the small body text that is soft at 252 px.

---

## Side observation (not needed for the verdict)

`https://www.scribd.com/embeds/<doc>/content` returned **HTTP 200** via curl for both docs at probe time (body not inspected). This differs from the background note that the embed URL returned 404 — possibly a different embed URL variant was tested before. It does not affect the visual routes above, which were verified directly.

---

## Effort estimate for a full visual re-read

- **Volume:** 204 pages (doc 556631788) or 211 pages (doc 436479368).
- **Download:** ~200 images. Full-res ≈ 130–450 KB each, ~60 MB total; thumbnails ≈ 12–25 KB each, ~4 MB total. Sequential fetch with 2–3 s gaps: ~10–15 minutes of downloading. Re-fetch the doc page HTML first to get the per-page JSONP/hash list (hashes were stable across this probe, but they are per-page secrets — do not hard-code them from here without re-checking).
- **Reading + lesson:** one full worker session, comparable to wave-5 single-book visual reads (Nicolaides 236 pp, D'Amelio 98 pp, each one worker's session: download → upscale/contact-sheet → read page by page → rules + executed code + figures).
- **Recommended route:** full-res images (904 px) — no upscaling needed and the small body text is fully legible, unlike at 252 px where dense text is only partly legible word-by-word. If the owner wants the exact wave-5 thumbnail method instead, doc 556631788 thumbnails (prefix 363) are ready to go.
- **Full-read rule still applies:** every page must be read; the sampled pages (20/50/100/150/200 + 1) prove the route, not the book.

## Method note for future scouts

To find a doc's thumbnail height without scanning: fetch one full-res page image (via the JSONP route above), compute `round(252 × height / width)`, and test that single prefix. That is how `363` was found for doc 556631788 in one probe. If that height 403s, the doc most likely has no thumbnail set at all — spot-check 2–3 neighbouring heights, then scan only if the doc matters enough.
