---
name: ask-bigger
description: Run before any important White Rose task (a film, a reel, a new capability, a release, anything with taste, money or no way back) to raise the request on three axes - the result behind it, the depth of a real expert, and the breadth of a small team - and to fix up front the real test that proves it worked. Use when the owner says «اطلب أكبر», «الشغلة دي مهمة», «عايزها احترافية», "ask bigger", or before a long production run. Not for chat, facts or a one-line dictated edit.
---

# اطلب أكبر — Ask bigger

Adapted for White Rose from the owner's guide «دليل خلّ Claude يشتغل عنك» (خام, step 3 and the ready prompt). The guide's
wording is the owner's; this file restates it as a working procedure for the White Rose capabilities.

## Before you start the task, answer four things in writing

1. **The goal behind the request, in one line.** Not the task («make a cover») but what it is for («more clicks on
   this video»). If the goal changes the method, say how.
2. **What would the best expert in this field do here?** Name the expert (cinematographer, Arabic type designer,
   animator, editor, auditor) and do it their way. Then look up the matching book rules:
   `python -m white_rose run think.book_rules '{"query": "<the task>", "limit": 5}'` and say which rule changed
   which decision (composition, camera, motion or cut). A retrieved rule is not permission and not proof.
3. **If the task matters, bring two or three roles that disagree.** Each does its real job: for a film, the
   director, the editor who cuts what is extra, and the hard viewer who says where they would scroll away. For
   code, the builder, the reviewer and the tester. Write each role's objection and what you changed because of it.
4. **The real test, fixed now.** Say how the result will be proved (a measured number, a rendered frame on a phone
   size, a real file decoded end to end, a test that fails before the fix) and run it at the end. Not your opinion.

The owner wants a better result, not a longer one.

## Map to White Rose

| Axis | What to use |
|---|---|
| Result | `direct.production_brief` (goal, audience, outputs), `python -m white_rose plan "<goal>"` |
| Depth | `think.book_rules`, the matching capability contracts (`python -m white_rose describe <id>`) |
| Breadth | `think.compare_options` for the roles' options, `film.twogate` / `film.threegate` approvals |
| Proof | the capability's own measured fields (`ok`, errors, sha256), `edit.film_qa`, decoded outputs |

## Rules

- Do not skip the four answers for important work; for small work say «مهمة صغيرة، من غير اطلب أكبر».
- Never call a capability executed or verified because it was named here; report its real status
  (`implemented_unverified` until production proof).
- No spending, installing, publishing or messaging without the owner's explicit yes (AGENTS.md).
- Record the four answers and the test result in the MEMORY.md entry of the task.
