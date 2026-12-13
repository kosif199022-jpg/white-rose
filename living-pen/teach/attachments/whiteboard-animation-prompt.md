# Lesson: whiteboard-animation-prompt — timestamp-driven whiteboard video prompts

- **Source zip:** `whiteboard-animation-prompt-v1.zip` (owner upload 2026-12-05 02:12, no text)
- **Date:** 2026-12-05
- **Track:** Living Pen teaching program, attachments track (second batch)
- **Installed as skill:** `~/workspace/custom-skills/whiteboard-animation-prompt/` — SKILL.md + skill.yaml + plugin.json (`.claude-plugin/plugin.json` from the zip) + references/english-template.md + references/example.md
- **Licence:** No licence file anywhere in the zip — the skill text is treated as unlicensed / all-rights-reserved and is studied and used locally only; nothing is copied from it into the public repo. The two reference files it names were **missing from the zip** — `references/english-template.md` (the English version of the Arabic template) and `references/example.md` (a complete filled-in example on "كيف يعمل الذكاء الاصطناعي؟") were written by the Living Pen from what the SKILL.md describes, and are marked Pen-written in their headers; they are NOT claimed to come from the zip.
- **Context:** A prompt-writing skill for whiteboard animation videos (VideoScribe / RSA Animate style): a hand drawing doodles with a marker that visually express each timestamp's narration. Its value is consistency and precision — one locked visual style for the whole video, and one clear, drawable idea per timestamp — because video tools drift in style between clips and invent extra scenes when the prompt is vague. It produces a ready-to-paste prompt (Arabic for LLMs, English for video generators like Veo, Kling, Runway, Sora, Pollo).

## RULES

### القاعدة 1: Lock one visual style for the whole video — copy the "الأسلوب البصري" block verbatim every time; never paraphrase or shorten it.
### القاعدة 2: One distinct visual idea per timestamp. If the narration has two ideas, pick the one that carries the meaning, or suggest splitting the timestamp.
### القاعدة 3: Use drawing verbs — draws, writes, circles, underlines, connects with an arrow, crosses out, fills in, erases. Never write abstractly ("shows the concept of growth"); say what is drawn.
### القاعدة 4: Translate the idea into doodles — icons, stick figures, arrows, simple charts, diagrams, metaphors (a lightbulb for an idea, a scale for balance, a ladder for progress).
### القاعدة 5: Numbers and statistics appear as written figures or a simple bar or pie chart.
### القاعدة 6: On-screen labels are Arabic, at most 5 words, spelled correctly, quoted exactly so the tool writes them verbatim.
### القاعدة 7: Colour is black for everything; accent only for emphasis — red for problems/warnings, blue for facts/data, green for solutions/positive results; at most 2 accent colours per scene.
### القاعدة 8: The last scene zooms out to show the earlier drawings connected as one mind map, then writes the final message.
### القاعدة 9: User-given timestamps with narration are kept exactly as given — do not merge, split, reorder or retime them; the user has probably already recorded the audio.
### القاعدة 10: Narration without timestamps is split into one-idea segments at about 2–2.5 Arabic words per second (about 2.5–3 for English), rounded to whole seconds, each segment 5–15 seconds.
### القاعدة 11: With only a topic, write the narration yourself — a hook (≈5 s), 3–5 idea segments, and a summary / call to action at the end; keep sentences short and spoken, not written.
### القاعدة 12: Ask only for what is missing and actually changes the result; otherwise use the defaults.
### القاعدة 13: Defaults — aspect ratio 16:9 (9:16 for Reels, TikTok, Shorts, Stories); total duration 60 seconds or the end of the last timestamp; voice-over female, calm educational tone, Modern Standard Arabic; both versions (Arabic prompt + English prompt); on-screen text in Arabic.
### القاعدة 14: The whiteboard is pure, clean white, with a light paper texture and soft, even lighting.
### القاعدة 15: A realistic human hand holds a black marker and draws every element directly, line by line, in the classic VideoScribe / RSA Animate style.
### القاعدة 16: Base lines are a black marker, medium thickness, imperfect hand-drawn lines.
### القاعدة 17: The camera is a fixed frontal shot of the whiteboard; slow smooth horizontal movement or zoom only when transitioning between scenes.
### القاعدة 18: Transitions are the hand wiping the board, or the camera sliding to a new empty space.
### القاعدة 19: The drawing speed matches the voice-over, so each element finishes being drawn at the exact moment its idea is mentioned.
### القاعدة 20: Leave 30–40% of the whiteboard as empty white space; no visual crowding.
### القاعدة 21: Continuity — the same hand, the same pen, the same art style in every scene.
### القاعدة 22: No background music unless requested; optionally add a light marker-squeak sound effect.
### القاعدة 23: The English version comes from the English template; on-screen labels stay in Arabic inside quotes even in the English prompt.
### القاعدة 24: Put each prompt in its own fenced code block so the user can copy it in one click.
### القاعدة 25: Per-clip prompts for tools that make 5–10 second clips — the full visual-style block + that single scene + `Duration: Ns`; generate each clip separately and join them in CapCut or Premiere over the voice-over.
### القاعدة 26: Arabic text drawn by video generators is often misspelled or mirrored — the safer route is to add the Arabic labels in the edit, and to add `leave blank space for the label` to the scene.
### القاعدة 27: Keep the visual-style block identical in every clip — that is what keeps the same hand and style.
### القاعدة 28: Record or generate the voice-over first, then time the scenes to it.
### القاعدة 29: The mind-map zoom-out at the end reconnects every earlier drawing with arrows — it is the summary, not a new scene.
### القاعدة 30: Metaphors carry the meaning — a lightbulb is an idea, a scale is balance, a ladder is progress; draw the metaphor, not the abstraction.
### القاعدة 31: Numbers never stay as unadorned narration — they are written out or drawn as a simple chart.
### القاعدة 32: A timestamp with two ideas must be split or reduced to its carrier idea — never draw both at once.
### القاعدة 33: The hook is about 5 seconds and asks the question the video answers.
### القاعدة 34: The summary / call to action ends the video with one closing message, written by the hand.
### القاعدة 35: This skill is for whiteboard / doodle explainers only — not for cinematic 3D, live-action, or motion-graphics videos.
### القاعدة 36: The Pen-written references (english-template.md, example.md) are Pen-written, not from the zip — say so wherever they are used.

## KNOWLEDGE

The Pen learns that a whiteboard video prompt is a contract, not a description: the style block is the part that keeps the hand, the pen and the look identical across every clip, so it is copied verbatim and never paraphrased; and the timestamps are the part that keeps the video honest, so user-given timestamps are never retimed. It learns that a drawable idea is a verb plus an object — draws, writes, circles, connects with an arrow — and that an abstraction must be translated into a doodle before it can be drawn: a lightbulb for an idea, a scale for balance, a ladder for progress, a bar chart for a number. It learns the discipline of one idea per timestamp and of short labels (five words at most), because a tool that is given two ideas draws neither well, and a tool given a paragraph writes it wrong. It learns the timing arithmetic — about 2–2.5 Arabic words a second, segments of 5–15 seconds — and that the voice-over comes first and the scenes are timed to it, not the other way round. And it learns the honest limits of the tools: Arabic text drawn by a video generator is often misspelled or mirrored, so the safe route is to leave blank space for the label and add it in the edit.

## CODE

Original demo (not a copy of anything in the zip — the zip contains only a SKILL.md plus a plugin.json): implements the skill's Step 2 timing rule (split narration into one-idea segments at 2.2 Arabic words/second, each 5–15 s), assigns one drawable visual idea per timestamp with drawing verbs, enforces the skill's discipline (labels ≤ 5 words, ≤ 2 accent colours per scene, segments tile the timeline with no gaps), and draws a doodle board figure with PIL. Saved at `teach/attachments/whiteboard_animation_prompt_demo.py`. Run with `python3 whiteboard_animation_prompt_demo.py`; it exits 0.

Real output:

```
whiteboard prompt: topic 'كيف يعمل الذكاء الاصطناعي؟'  16:9  total 32 s
[00:00 - 00:05] الافتتاحية | هاتف يفهم الكلام
[00:05 - 00:10] ما هو الذكاء الاصطناعي؟ | يتعلم من الأمثلة
[00:10 - 00:15] البيانات أولًا | ملايين الأمثلة
[00:15 - 00:21] التدريب | يصحح خطأه
[00:21 - 00:27] الاستخدام | أفضل تخمين
[00:27 - 00:32] الخلاصة | بيانات + تدريب = ذكاء
checks: 26/26 passed
```

Figure: `teach/attachments/whiteboard_doodle_board.png` (7,980 bytes — a whiteboard with a lightbulb, a blue arrow, a stick figure asking, a bar chart, and a green check mark).

Note on timing: the demo re-times the example narration by the skill's own rule and gets 32 s total; the filled-in example in the skill's references keeps the 60 s target with a slower delivery and pauses. The two agree on the rule — the demo computes, the example paces.

## EXERCISES

### التمرين 1: Take the narration "العلم يبدأ بسؤال، والسؤال يقود إلى تجربة، والتجربة تكشف الحقيقة." and split it into timed segments at 2.2 words/second — list each segment's seconds.
### التمرين 2: A timestamp's narration has two ideas ("وفّر المال واستثمره"). Write the two options the skill allows (pick the carrier idea, or split) and choose one with a reason.
### التمرين 3: Write a Visual line for "التضخم يأكل مدخراتك" using only drawing verbs and doodles — no abstract wording.
### التمرين 4: A label reads "الادخار المنتظم يحمي مستقبل عائلتك" (7 words). Shorten it to ≤ 5 words without losing the meaning.
### التمرين 5: A scene uses red, blue and green accents. Fix it to ≤ 2 accents and say which colour you dropped and why.
### التمرين 6: Convert one Arabic scene (visual + label) into its English per-clip prompt form, keeping the Arabic label in quotes.
### التمرين 7: A user gives timestamps that total 47 seconds. What total duration goes in the prompt, and why?
### التمرين 8: Draw (on paper or with code) the mind-map zoom-out for a 4-scene video: list the 4 drawings and the arrows that connect them.
### التمرين 9: A video generator keeps misspelling the Arabic label "الذكاء الاصطناعي". What two changes does the skill recommend?
### التمرين 10: Write the closing notes for a user making a 9:16 TikTok whiteboard video — pick two or three tips from the skill that fit their situation.

## Honesty Note

Read in full: the skill's SKILL.md (whole file) and `.claude-plugin/plugin.json` (whole file, one JSON object: name + description). NOT in the zip and therefore NOT read from the source: `references/english-template.md` and `references/example.md` — both were written by the Living Pen from the SKILL.md's description (the English template is a faithful rendering of the Arabic template in the SKILL.md; the example is a complete filled-in prompt on "كيف يعمل الذكاء الاصطناعي؟" following the skill's rules) and are marked Pen-written in their headers. No licence file exists in the zip; the skill text is treated as unlicensed and used locally only. The demo's timing (32 s total) is computed by the skill's rule from the example narration; the example file's 60 s is the target duration with slower delivery — the difference is stated in the CODE section, not hidden.

## Integration — Pen engine adapter (built 2026-12-05)

The skill itself only writes prompts; the Pen now also **draws** the whiteboard doodles it describes, as deterministic stroke polylines — new engine module `~/workspace/living-pen-build/engine/whiteboard_doodle.py` (8 kinds: bulb, arrow, stick, bars, check, heart, scale, ladder) with a seeded hand-drawn wobble (same input → same output), colour discipline (black + red/blue/green accents, ≤ 2 per scene), and the 30–40% whitespace rule checked by ink coverage. **Self-test 14/14 PASS, exit 0** (`whiteboard_doodle_board.png`, 10,251 bytes, ink coverage 3.5%, deterministic sha256 on re-render).
