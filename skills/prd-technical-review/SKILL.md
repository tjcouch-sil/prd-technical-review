---
name: prd-technical-review
description: Use when a tech lead reviews a shaped Paratext 10 PRD (a SHAPE Jira bet with a PRD or bet-pitch artifact) for technical feasibility, size against its appetite, or design that is too unclear to build — the first review alongside the Roadmap Shaping Team or the second review in cooldown.
---

# PRD technical review

## Overview

The review answers three questions for the Roadmap Shaping Team (RST), and nothing else:

1. **Size:** does the work fit the appetite?
2. **Feasibility:** what is technically infeasible or exceptionally hard, so the design can change?
3. **Clarity:** what is too unclear for an implementer to know what to build?

Explore the code deeply enough to answer those. Everything else you learn goes in your notes,
not the message.

## Inputs

Ask for anything missing: the PRD link, the SHAPE Jira key, which review this is (first, or
second in cooldown), and who will build it (an APM learning Paratext 10, or an experienced
developer; how many; how many days a week). If unknown, assume one implementer at 2 days a week
and say so.

## Workflow

1. **Get the PRD text.** Read the artifact with the Artifact tool. If it is in another
   organization, ask the user to download it as **HTML or .zip, not .md** (the .md export is
   nearly empty because these pages build their text in JavaScript), then run
   `python3 "${CLAUDE_PLUGIN_ROOT}/skills/prd-technical-review/scripts/extract_artifact.py" <file> <notes-dir>/extracted --grep "<UI text>"`.
   The .zip also holds the design sketch; `--grep` finds what the mockup shows. Read the Jira
   item (appetite, build cycle) and every Jira ticket the PRD cites.
2. **Set up the code.** Find the sibling checkouts (paranext-core, paratext-10-studio,
   paratext-bible-internal-extensions, paratext-bible-extensions, Paratext for Paratext 9).
   `git fetch` each; read `origin/<default>` only. Take the Paratext 9 ref from paranext-core's
   `ParatextPackageVersion`.
3. **Investigate.** Dispatch the two agents in
   [references/investigation-agents.md](references/investigation-agents.md) in parallel.
4. **Verify before you write.** Re-check every finding you will put in the message against the
   code yourself. Before calling anything infeasible or expensive, read the Paratext 10 code path
   it would touch and look for a cheap whole-history or whole-project query.
5. **Size it.** Split the must-haves into pieces. For each, find comparable merged PRs:
   `python3 "${CLAUDE_PLUGIN_ROOT}/skills/prd-technical-review/scripts/calibrate_prs.py" list|measure|authors <cache-dir> …`
   (run with `--help`). Each piece's estimate sits between its comparables' shared days and
   active days. Add ramp-up when the implementer is new to Paratext 10.
6. **Write the notes file** (`<notes-dir>/<SHAPE-KEY>-notes.md`): evidence with file:line,
   estimates per piece and per PRD change (the RICE effort the second review needs), answers to
   the PRD's technical open questions, and everything that didn't make the message.
7. **Draft the RST message** (below) and give it to the user to edit and send.

**Second review (cooldown):** read the updated PRD against the notes, re-size what changed, give
effort per change for the RICE scores, and propose a scope cut if it still doesn't fit.

## The RST message

Header: `Technical Review on <PRD title> — <reviewer>, <date>`. Then these sections, each
holding only items that pass its test:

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
When you raise an item, quote the PRD's words.

## Common mistakes

| Mistake | Instead |
| --- | --- |
| Reading the .md download | Use the HTML or .zip and the extract script |
| Taking commit "active days" as effort | Report active and shared days; fast developers run more than one PR a day |
| Sizing for an experienced full-time developer | Size for the actual implementer, with ramp-up |
| Calling a PRD change impossible from Paratext 9 behavior | Read what Paratext 10 does today first |
| Calling a spec gap a "contradiction" | Only call it a contradiction when the PRD states the opposite |
| Assuming a per-row or per-item cost | Look for one query that answers it for everything |
| Reading working trees on feature branches | `git show origin/<default>:<path>` |
| Missing the closed-source backend | Read `paratext-10-studio/repo-patches/paranext-core.patch` |
