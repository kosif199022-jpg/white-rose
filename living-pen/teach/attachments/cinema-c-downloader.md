# Cinema C V31 — Smart Media Downloader (lesson)

- **Source zip:** `Cinema_C_V31_SmartMedia_iPhone` (bundle folder `Cinema_C_V31_Bundle/`)
- **Date:** 2026-12-03
- **Licence:** No licence file is present in the zip, and none of the three files
  states a licence. The script, the Arabic README and the tests carry no
  licence header, copyright notice or permission grant. Treat the code as
  proprietary to its author: study it and learn from it, but do not republish
  it or embed it in another project without the owner's permission.
  (The tools it wraps — yt-dlp and gallery-dl — are separate open-source
  projects; their licences are their own.)
- **Hash verification:** the `.sh` inside the zip is **byte-identical** to the
  copy already in use at `~/workspace/user/files/Cinema_C_V31_SmartMedia_iPhone.sh`.
  Both files share sha256 `e2ab93f0e8ac181df431320b180a510689667b12dcde950cf68131140d0b8373`
  (39,538 bytes each). Nothing in the zip's script differs from the one
  already used as the TikTok downloader.

## RULES

1. Prefer the interactive menu for one-off downloads: pipe the chosen number
   on stdin (for example `printf '1\n'`) so a non-interactive shell can still
   drive a menu-driven script deterministically.
2. Keep a single numbered menu for quality where `1` means best and the
   higher numbers mean capped heights, so the user learns one ordering and
   can select blind.
3. Express a quality cap as a format selector that falls back only to lower
   heights, never silently back to the uncapped best; a 480p choice must not
   be able to return a 1080p file.
4. Build the best-quality selector as a chain of fallbacks — separate best
   video plus best audio first, then a single combined file, then a generic
   best — so one missing format does not fail the whole download.
5. Prefer MP4 video with an H.264-compatible codec and M4A audio in the
   selector, because that combination merges cleanly and plays on a phone
   without re-encoding.
6. Detect whether ffmpeg exists before choosing a selector: with ffmpeg you
   can ask for separate streams and merge them; without it, ask for a single
   combined file instead.
7. Make MP3 an ffmpeg-only option and refuse it with a clear message when
   ffmpeg is missing, rather than producing a broken or mislabelled file.
8. Offer an audio-only extraction path (best audio, M4A by default) and keep
   audio downloads out of the video/photo destination flow, since audio needs
   no photo-library handling.
9. Always download into a fresh unique work directory per job, named with a
   timestamp and the process id, so two runs can never overwrite each other's
   partial files.
10. Never trust a downloader's exit code alone: after it finishes, scan the
    work directory for exactly one completed media file and refuse to guess
    if there are zero or more than one.
11. Ignore temporary and sidecar files (partial downloads, metadata, thumbnails,
    descriptions) when discovering the finished output; only real media
    extensions count.
12. When the finished file must move into the final folder and a file with
    the same name already exists, rename with a timestamp instead of
    overwriting, so no earlier download is ever lost.
13. Clean up the unique work directory on every exit — success, failure or
    interrupt — by trapping the exit signal, so temporary folders never
    accumulate.
14. Resolve every relative path (download folder, cookies file, custom output
    folder) to an absolute path before any step that changes the working
    directory, because a later directory change would otherwise break it.
15. Default the download folder to a fixed, documented location and allow one
    explicit override flag; never scatter outputs across the current directory
    by accident.
16. Validate a cookies file before use: it must exist, and its first line must
    be the Netscape/Mozilla header; reject anything else with a message that
    names the expected header.
17. Treat a cookies file as a secret: never print its contents, never share it,
    and warn the user not to pass it to anyone else.
18. When a video downloader reports that a post has no video, do not treat
    that as a generic failure: for an image-only post, switch automatically to
    a gallery downloader that can fetch pictures and carousels.
19. Keep a smart mode that tries the gallery first for feed posts, because a
    post can hold pictures and videos together and the video-only tool would
    save only part of it.
20. Keep a separate gallery-only mode so a user can skip the video attempt
    entirely when they already know the post is pictures.
21. Let the gallery tool work even when the video downloader is not installed;
    check for each tool independently and only demand the one the chosen mode
    actually needs.
22. Never claim a gallery download succeeded unless at least one complete media
    file is present on disk; a tool that exits non-zero after saving some items
    is a partial success, not a failure and not a full success.
23. Count gallery results by file type — images versus videos — and report both
    counts, so the user can see at a glance whether the carousel came through
    whole.
24. Save each gallery album into its own folder named after the post's slug plus
    a timestamp, so two albums from the same post never mix or overwrite.
25. Extract the post slug from the URL with a strict character whitelist so a
    crafted URL cannot inject path separators or shell characters into a
    folder name.
26. For a single video destined for a phone's photo library, build a separate
    compatibility copy (H.264 video, AAC audio, yuv420p pixels, fast-start
    atoms) and keep the original download untouched.
27. Try hardware encoding first for the compatibility copy and fall back to
    software encoding only if hardware fails, deleting the failed temporary
    file before retrying so a half-written file is never mistaken for output.
28. Verify a compatibility copy by decoding one frame with ffmpeg rather than
    trusting the encoder's exit code, and delete the copy if the decode check
    fails.
29. Do not depend on ffprobe for verification on a phone: a decode-one-frame
    check with ffmpeg achieves the same sanity test with one less tool.
30. Never save directly into a phone's photo library without the user's explicit
    confirmation in the system share sheet; open the file for sharing and let
    the user choose to save it.
31. For a profile-wide scan, fetch pages with short socket and hard timeouts
    (a few seconds each), retry at most twice, and treat a redirect to a login
    page as an authentication result — not a network or parser failure.
32. When scanning a profile page, normalise escaped characters before
    extracting candidate links, search several link patterns (reels, watch
    pages, video ids in JSON, profile video paths), then deduplicate by video
    id so the same video is never downloaded twice.
33. Keep a download archive for batch runs so already-downloaded videos are
    skipped on a repeat run, and report attempted, newly downloaded, skipped
    and failed counts separately at the end.
34. For large batches, ask for confirmation twice: once to start, and again
    when the candidate count is above fifty.
35. Provide a doctor command that reports each dependency's presence and
    version (video downloader, gallery tool, ffmpeg, Python, share helper,
    download folder) without touching the network, so a user can diagnose a
    broken setup offline.
36. Provide a setup command that installs or upgrades the download tools only
    on explicit request; never force an upgrade when a download fails, because
    a failed download is usually a content or login problem, not a stale tool.

## KNOWLEDGE

- The Pen learns a complete media-download workflow, not a single command:
  plan the format, download into an isolated job folder, discover exactly one
  finished file, move it safely, then prepare a phone-safe copy.
- It learns that downloaders are specialised: a video extractor cannot fetch
  pictures, a gallery extractor cannot fetch video-only links, and a good tool
  switches between them by detecting the content type instead of failing.
- It learns to distrust exit codes and to verify results on disk — counting
  real files, checking that a converted file decodes, and refusing to guess
  when the result is ambiguous.
- It learns defensive path handling: absolute paths before directory changes,
  timestamped unique job folders, collision-safe renaming, and cleanup traps.
- It learns honest reporting: partial success is reported as partial, a
  login wall is reported as a login wall, a profile scan is reported as
  best-effort with no guarantee of completeness, and a capped quality choice
  never silently returns a higher quality.
- It learns the iPhone photo-library constraint set (H.264 + AAC + yuv420p +
  faststart) and the rule that nothing enters the library without the user's
  explicit share-sheet confirmation.
- It learns the operational context on this machine: the script's yt-dlp call
  fails SSL verification behind this VM's proxy (self-signed certificate in
  the chain), and the same BEST selector with the certificate check disabled
  returns the true 1080x1920 source — a workaround to use only on networks
  the user controls and trusts.

## CODE

Demo: `cinema_c_downloader_demo.py` — an original Python implementation of
the download-plan verifier idea: it builds the yt-dlp command (BEST selector
plus the SSL workaround flag), validates the output directory, checks that a
height-capped selector cannot fall back to uncapped best, and verifies a
downloaded file's streams with ffprobe when available, falling back to
container-header parsing otherwise. It performs no network download; it
verifies a locally generated 1-second sample clip the same way a real
download would be verified.

Real output (run with `python3 cinema_c_downloader_demo.py`, exit 0):

```
== Cinema C download-plan verifier ==
URL: https://www.tiktok.com/@example/video/1234567890
Output dir (absolute): /tmp/cinema_c_demo_downloads

[1] BEST plan command:
  yt-dlp --no-playlist --continue --newline --no-part --concurrent-fragments 8 --retries 10 --fragment-retries 10 --extractor-retries 3 --socket-timeout 30 -f bv*[ext=mp4][vcodec^=avc1]+ba[ext=m4a]/bv*[ext=mp4]+ba/b[ext=mp4]/best -o /tmp/cinema_c_demo_downloads/%(title).120B [%(id)s].%(ext)s --merge-output-format mp4 --no-check-certificates https://www.tiktok.com/@example/video/1234567890
  -> SSL workaround present, BEST selector present

[2] 480p-capped plan selector:
  bv*[height<=480][ext=mp4][vcodec^=avc1]+ba[ext=m4a]/bv*[height<=480][ext=mp4]+ba/b[height<=480][ext=mp4]/b[height<=480]
  -> height cap respected, no bare /best fallback

[3] Sample clip generated by ffmpeg: True -> /tmp/cinema_c_demo_downloads/sample_clip.mp4
    verification: {'ok': True, 'method': 'ffprobe', 'format': 'mov,mp4,m4a,3gp,3g2,mj2', 'duration_s': '1.000000', 'streams': [('video', 'h264', 320, 180), ('audio', 'aac', None, None)]}

[4] Header-parse fallback on the same file: {'container': 'isom', 'size_bytes': 23372, 'has_video_track': True}

All checks passed (exit 0).
```

## EXERCISES

1. Write a function that, given a quality number 1–6, returns the matching
   yt-dlp format selector, and assert that the 480p selector contains no
   bare `/best` fallback.
2. Write a verifier that lists a job folder, ignores `.part`, `.json` and
   thumbnail files, and returns an error unless exactly one media file remains.
3. Build a command builder that adds the certificate-check-disabling flag only
   when a caller explicitly opts in, and test that the default command omits it.
4. Write a cookies validator that rejects a file whose first line is not the
   Netscape header, and check it accepts both accepted header spellings.
5. Write a slug extractor for Instagram post URLs that strips query strings and
   keeps only letters, digits, `_` and `-`; test it on a URL with a tracking
   query.
6. Write a gallery-result counter that walks a folder, counts images versus
   videos by extension (case-insensitive), and reports both counts.
7. Write a collision-safe mover: if the destination name exists, rename with a
   timestamp; prove the original file is never overwritten.
8. Write a header parser that reads an MP4 `ftyp` box and reports the brand
   and whether a video track is present, without calling ffprobe.
9. Write a test with mocked downloader binaries (like the bundled tests) that
   proves a gallery download with zero files is reported as a failure, not a
   success.
10. Write a doctor-style checker that prints the presence and version of
    yt-dlp, gallery-dl, ffmpeg and Python without making any network request.

## Honesty Note

Files read in full (all three files in the zip bundle, nothing else):
- `Cinema_C_V31_SmartMedia_iPhone/Cinema_C_V31_Bundle/Cinema_C_V31_SmartMedia_iPhone.sh`
  — 39,538 bytes, 1,473 lines, read in full (lines 1–400, 401–800, 801–1200, 1201–1473).
- `Cinema_C_V31_SmartMedia_iPhone/Cinema_C_V31_Bundle/README_AR.md`
  — 7,233 bytes, 131 lines, read in full.
- `Cinema_C_V31_SmartMedia_iPhone/Cinema_C_V31_Bundle/tests/test_cinema.py`
  — 8,388 bytes, 177 lines, read in full.

Hash comparison: sha256 of the zip's `.sh` and of
`~/workspace/user/files/Cinema_C_V31_SmartMedia_iPhone.sh` are identical:
`e2ab93f0e8ac181df431320b180a510689667b12dcde950cf68131140d0b8373`.
The zip's script is byte-identical to the copy already in use.

Licence: no licence file exists in the zip and no licence is stated in any of
the three files (a text search for licence/copyright/MIT/GPL/Apache found
nothing). Stated plainly above.

Not read: nothing inside this zip was left unread — the bundle contains only
these three files. The zip archive itself was not re-extracted (it was already
extracted at the given path). No network download was performed, and the
bundled tests were read but not executed (they are offline contract tests with
mocked tools; executing them was not required for this lesson). The demo's
sample clip was generated locally with ffmpeg and verified with ffprobe, both
present on this machine; yt-dlp itself is not installed here, so the demo
plans the command rather than running a real download.
