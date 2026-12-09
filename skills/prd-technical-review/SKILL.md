---
name: prd-technical-review
description: Use when a tech lead reviews a shaped Paratext 10 PRD (a SHAPE Jira bet with a PRD or bet-pitch artifact) for technical feasibility, size against its appetite, or design that is too unclear to build — the first review alongside the Roadmap Shaping Team or the second review in cooldown.
---

# PRD technical review

## Overview

The review answers three questions for the Roadmap Shaping Team (RST):

1. **Size:** does the work fit the appetite?
2. **Feasibility:** what is technically infeasible or exceptionally hard, so the design can change?
3. **Clarity:** what is too unclear for an implementer to know what to build?

It also produces a short side note for the implementers: the tricky spots found along the way,
with suggestions. Explore the code deeply enough to answer all of this. Everything else you learn
goes in the notes file.

## Inputs

Ask for anything missing:

1. the PRD link;
2. the SHAPE Jira key;
3. which review this is (first, or second in cooldown);
4. who will build it (experience with Paratext 10, how many people, days a week);
5. where to keep notes (suggest `review-notes/<SHAPE-KEY>/` beside the code checkouts).

If the user doesn't know who builds it, assume one implementer at 2 days a week and say so.

## Workflow

1. **Get the PRD.** Read the artifact with the Artifact tool. If it is in another organization,
   ask the user to download it as **HTML or .zip, not .md**. The .md export is nearly empty,
   because these pages build their text in JavaScript. Then run
   `python3 "${CLAUDE_PLUGIN_ROOT}/skills/prd-technical-review/scripts/extract_artifact.py" <file> <notes-dir>/extracted --unzip`.
   For a .zip, render the Paratext 10 mockup and look at every screen:
   `NODE_PATH=<paranext-core>/node_modules node "${CLAUDE_PLUGIN_ROOT}/skills/prd-technical-review/scripts/render_sketch.cjs" <notes-dir>/extracted/site <notes-dir>/shots`.
   It lists the sketch's other pickers (role, layout mode); rerun with `--set <id>=<value>` for the
   screens that differ by role or mode. If the user's Downloads folder has a newer download of the
   same PRD, review that version and say so.
   Read the Jira item (appetite, build cycle) and every Jira ticket the PRD cites.
2. **Set up the code.** Find the sibling checkouts: paranext-core, paratext-10-studio,
   paratext-bible-internal-extensions, paratext-bible-extensions, and Paratext for Paratext 9.
   `git fetch` each, and read `origin/<default>` only. Take the Paratext 9 ref from
   paranext-core's `ParatextPackageVersion`.
3. **Investigate.** Dispatch the two agents in
   [references/investigation-agents.md](references/investigation-agents.md) in parallel. If you
   can't dispatch agents, do both investigations yourself.
4. **Verify before you write.** Re-check against the code every finding that goes in a message.
   Before calling anything infeasible or expensive, read the Paratext 10 code path it would touch,
   and look for one query that answers it for the whole history or project. For every operation
   the PRD adds that changes project data (restore, delete, overwrite, merge), trace what it does
   when its target didn't exist then, was added since, or was deleted since. Check what the PRD's
   design would do in each case; a design that silently loses data is a technical concern.
5. **Size it.** Split the must-haves into pieces and find comparable merged PRs:
   `python3 "${CLAUDE_PLUGIN_ROOT}/skills/prd-technical-review/scripts/calibrate_prs.py" list|measure|authors <cache-dir> …`
   (run `--help`). Each piece's estimate sits between its comparables' shared days and active days.
   Comparables already include their own tests and review rounds, so add only a small integration
   and fixes allowance on top. Give a most-likely total as well as the range; adding every piece's
   low and high ends gives the extreme span, not the expectation. Size items whose must-have
   status is unclear separately, as add-ons. Add ramp-up when the implementer is new to Paratext 10.
6. **Write the notes file** (`<notes-dir>/<SHAPE-KEY>-notes.md`):
   - evidence with file:line;
   - estimates per piece, and per PRD change (the RICE effort the second review needs);
   - answers to the PRD's technical open questions;
   - assumptions;
   - everything left out of the messages, and why.
7. **Draft the RST message** and **the implementer notes** (below) and give both to the user.

**Second review (cooldown):** read the updated PRD against the notes, re-size what changed, give
effort per change for the RICE scores, and propose a scope cut if it still doesn't fit.

## The RST message

Header: `Technical Review on <PRD title> — <reviewer>, <date>`. Then these sections, each holding
only items that pass its test:

| Section | An item belongs here when… |
| --- | --- |
| **Size vs appetite** | always: the fit verdict, the implementer assumption, and a range in cycles |
| **Possible cuts** | cutting it buys real time; name the specific must-have and how its wording must change |
| **Technical concerns** | the design asks for something infeasible or exceptionally hard, or a nice-to-have won't happen; say what the design should change |
| **Unclear things** | it passes the check below |

**Check each Unclear candidate.** First, write the answer the PRD already implies. Look in its
no-gos, in another must-have's wording, and in what the bet leaves out. For example, when the
no-gos say "no new stored data", a behavior that would need new stored data is already ruled out.
Then:

- **Two parts of the PRD disagree:** keep it in the message. This covers the mockup or shaped
  solution showing something no must-have covers, and the PRD never saying whether a list of
  changes is required. The PRD answers both ways, so you can't pick one.
- **You could write an answer:** record it as an assumption in the notes, not in the message.
- **It concerns a screen, mode or feature the bet doesn't otherwise change:** it's outside the
  bet. Put it in the notes for implementation.
- **Otherwise:** keep it in the message.

Everything that fits no section goes in the notes file: implementation details, easily
surmountable concerns, and the PRD's technical open questions (the team answers those itself).

## The implementer notes

A separate message for whoever builds the bet, not for the RST. It is one table, in the shape of
a PRD's "Rabbit holes" section, under the header
`Implementation notes for <PRD title> — <reviewer>, <date>`:

| # | Rabbit hole | Why it's risky | Approach |
| --- | --- | --- | --- |

A row belongs here when all three hold:

1. a capable implementer could miss it, given the PRD and the repo's own docs (CLAUDE.md, the
   standards). A rule those docs already state fails this test, even when no tool would catch a
   violation;
2. missing it costs real time or breaks something;
3. the review found a concrete approach.

When a row depends on a design question the RST message raises, it goes in the notes until the
RST decides. Order the rows by what missing them would cost, most costly first. A typical review
has 3 to 7 rows; the rest stay in the notes.

Write "Why it's risky" as a plain statement a person grasps at once. Put the anchors in
"Approach": file names, symbols, and the existing feature that already solves the same problem.

## Writing both messages

- Number every list.
- Aim for about 30–80 words per RST item, 40–100 for Size, and 5–40 per table cell. Be concise,
  but say enough that the reader follows without the code.
- Quote the PRD and give the highest place it appears: "(a must-have)", "(Shaped solution)".
  Name sources precisely: "the P10 mockup", not "the mockup".
- State the consequence: what the user would see, or what can't be done.
- When a technical fact clashes with the design, lay both side by side. Leave the call to the
  RST.
- Write natural sentences, not fragments.

[references/examples.md](references/examples.md) has items from a real review and a list of what
was left out, and why.

## Common mistakes

| Mistake | Instead |
| --- | --- |
| Reading the .md download | Use the HTML or .zip and the extract script |
| Guessing what the mockup shows | Render it with `render_sketch.cjs` |
| Taking commit "active days" as effort | Report active and shared days; fast developers run more than one PR a day |
| Sizing for an experienced full-time developer | Size for the actual implementer, with ramp-up |
| Calling a PRD change impossible from Paratext 9 behavior | Read what Paratext 10 does today first |
| Calling a spec gap a "contradiction" | Only call it a contradiction when the PRD states the opposite |
| Assuming a per-row or per-item cost | Look for one query that answers it for everything |
| Reading working trees on feature branches | `git show origin/<default>:<path>` |
| Missing the closed-source backend | Read `paratext-10-studio/repo-patches/paranext-core.patch` |
