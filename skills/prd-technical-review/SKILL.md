---
name: prd-technical-review
description: Use when a tech lead reviews a shaped Paratext 10 PRD (a SHAPE Jira bet with a PRD or bet-pitch artifact) for technical feasibility, size against its appetite, or design that is too unclear to build — the first review while the APM shapes the bet, a later round after the PRD changes, or the second review in cooldown.
---

# PRD technical review

## Overview

The review answers three questions for the bet's Associate Product Manager (APM), who wrote the
PRD:

1. **Size:** do the must-haves fit the appetite?
2. **Feasibility:** what is technically infeasible or exceptionally hard, so the design can change?
3. **Clarity:** what is too unclear for an implementer to know what to build?

It also produces a short side note for the implementers: the tricky spots found along the way,
with suggestions. Explore the code deeply enough to answer all of this. Everything else you learn
goes in the round's notes.

## Reading the PRD

- **The contract:** the must-haves, which the PRD calls "the acceptance test", and the no-gos. If
  the must-haves work, the bet is done.
- **The Shaped solution** explains what each must-have and nice-to-have means. Use it to interpret
  them.
- **The target design:** the "What changes" tab and the P10 mockup. It's how the APM wants the
  must-haves built, and what the implementers will aim for, so size against it. It isn't the
  acceptance test: a design detail that doesn't fit the appetite is a trade the APM and
  implementers make, not a defect.
- **Sample data isn't a decision.** The P10 mockup runs on sample data, and the PRD may call it
  that. Find what the build would really use. When the design only works with what the sample
  provides (a data set, a text, a field only that source has), size with it, say so, and raise the
  choice if the PRD leaves it open.

## Reviews and rounds

- **Review 1** (during shaping) is exploratory: flag problems while the design can still change.
- **Review 2** (cooldown) is decisive. It checks whether earlier feedback was addressed, gives the
  final fit verdict, proposes a cut if the must-haves still don't fit, and gives effort per
  "What changes" item for the RICE scores.
- Each pass over a version of the PRD is a **round**; either review can take several. Keep each
  round in its own folder:

```
review-notes/<shape-key>-<prd-slug>/ # e.g. review-notes/shape-37-version-history, beside the code checkouts
  feedback-tracker.md                # every item raised: its message number, round raised, status each round
  round-<n>-<yyyy-mm-dd>/
    prd/                             # the artifact as received, extracted/, shots/
    jira.md                          # snapshot of the SHAPE item
    sizing-input/                    # the appetite-free inputs the sizing agent reads
    sizing-removed.md                # what the strip removed; never shown to the sizing agent
    sizing-1.md … sizing-3.md        # three independent blind sizing runs
    sizing.md                        # the median run or their reconciliation, frozen once written
    notes.md                         # header says which review this round belongs to
    apm-message.md
    implementer-notes.md
```

**A later round** starts from the previous one. Diff the PRD and the Jira item against the previous
round, walk the tracker, and investigate only what changed.

**Numbers last across rounds.** A number means the same item in every round, so readers can follow
it from one round to the next:

- Keep each earlier item's number. Give it a short line: `Resolved: …` when the PRD dealt with it,
  or its update when it's still open (an adjusted estimate, say). Leave it out only when nothing
  about it is worth a line, and never reuse its number.
- Number new items after the highest number the section has used in any round. Unclear things
  share the technical concerns' sequence (see [The APM message](#the-apm-message)).
- Open each section with a one- or two-sentence italic note on what changed since the previous
  round and what didn't. Do the same under the implementer notes' header and under **Open
  technical questions**.
- In the implementer notes, a row keeps its number too. Drop a row the PRD now covers (its
  Rabbit holes, say) and say so in the italic note, without renumbering the rows after it.
- Record each item's message number in `feedback-tracker.md`.

## Inputs

Ask for anything missing:

1. the PRD: a link, or the file the user downloaded. Use only the file the user names;
2. the SHAPE Jira key;
3. which review this is, and whether earlier rounds exist;
4. who will build it: experience with Paratext 10, how they work (several PRs at once with AI
   help, or one at a time), how many people, how many days a week. Ask who actually writes code
   and who only advises or reviews; never count a reviewer's time as coding. Turn the answer into
   capacity in working days (e.g. 4 days a week for 4 weeks, then a little: about 18–20);
5. where to keep notes. The default is `review-notes/<shape-key>-<prd-slug>/` beside the code
   checkouts, where `<prd-slug>` is two to four words of the PRD's title in kebab case
   ("Review and restore version history" → `shape-37-version-history`). Keep the folder name when
   the PRD is renamed later, so earlier rounds stay findable.

If the user doesn't know who builds it, assume one implementer at 2 days a week and say so.

## Workflow

1. **Get the PRD into the round's `prd/` folder.**
   - **If you can read the artifact with the Artifact tool,** save the page and its published
     files there.
   - **If it's in another organization,** ask for the **HTML or .zip download, not .md**. The .md
     export is nearly empty, because these pages build their text in JavaScript. Copy the file
     there.
   - **Extract it:**
     `python3 "${CLAUDE_PLUGIN_ROOT}/skills/prd-technical-review/scripts/extract_artifact.py" <file> <round>/prd/extracted --unzip`.
     The PRD's text lands in `<round>/prd/extracted/prd-text.txt`.
   - **Render the P10 mockup:**
     `NODE_PATH=<paranext-core>/node_modules node "${CLAUDE_PLUGIN_ROOT}/skills/prd-technical-review/scripts/render_sketch.cjs" <round>/prd/extracted/site <round>/prd/shots`.
     It lists the other pickers (role, layout mode); rerun with `--set <id>=<value>`, using the
     values it prints, for screens that differ. Render every role: screens and menu items a role
     can't use (an Add dialog for administrators, say) render empty or disabled under the
     default one.
   - **When a question depends on behavior or exact layout,** drive the live sketch with
     Playwright the same way: click, type, open menus, read the DOM and computed styles inside
     the sketch frame.
   - **Snapshot the Jira item** into `jira.md`, and read every ticket the PRD cites. Take the
     appetite from the PRD version under review (its header). The Jira item may already reflect a
     newer version of the PRD: if its appetite or scope disagrees with the PRD you're reviewing,
     say so and ask the user which applies. Don't adopt the Jira value.
   - **Strip the appetite** into `sizing-input/` (see [Sizing](#sizing), step 1).
2. **Set up the code.** Find the sibling checkouts: paranext-core, paratext-10-studio,
   paratext-bible-internal-extensions, paratext-bible-extensions, and Paratext for Paratext 9.
   `git fetch` each, and read `origin/<default>` only. Take the Paratext 9 ref from
   paranext-core's `ParatextPackageVersion`.
3. **Investigate.** Dispatch the two agents in
   [references/investigation-agents.md](references/investigation-agents.md) in parallel. If you
   can't dispatch agents, do both investigations yourself. Give them the appetite-free PRD
   (`sizing-input/prd.md`), and save their reports in `sizing-input/` for the sizing agent.
4. **Verify before you write.** Re-check against the code every finding that goes in a message,
   and re-check against the PRD and the P10 mockup every claim an agent makes about what the PRD
   or the mockup contains.
   - Before calling anything infeasible or expensive, read the Paratext 10 code it would touch, and
     look for the cheapest existing route: an existing API or command, one batch query instead of
     one per item, or work done on demand.
   - For every user action the PRD adds that changes or removes project data (books, notes,
     settings, other project files), trace what happens when that data was created, removed or
     changed since, or changed by someone else through sync. A design that silently loses data is
     a technical concern.
   - When the design needs a platform capability that doesn't exist, pin it down. Say what the
     element is in PRD terms, exactly what the platform lacks, what it would cost, and the
     cheapest existing alternative. It's a technical concern (see [The APM message](#the-apm-message)).
     Check the other bets' review notes for the same missing capability; when another bet needs
     it too, say so, because building it once serves them all.
   - **Sweep the P10 mockup for work no PRD list names.** Open every menu, view option, design
     option and tester task, for every role, and compare each against the must-haves,
     nice-to-haves, no-gos and "What changes". List the feature-sized leftovers (about half a day
     or more each, or a whole feature) in `sizing-input/mockup-sweep.md`, for the sizing agent to
     size. These are easy to miss, because the PRD's lists and "What changes" are where people
     check that the bet is done. Leave small design details in the notes.
   - **The P10 mockup may show nice-to-haves.** Nothing requires it to show only must-haves. A
     mockup feature that matches a nice-to-have is sized with the nice-to-haves, not raised, even
     when the decision log says it was taken out of the mockup.
   - **A route is cheap only if the code supports it.** When an estimate assumes an existing API
     or command, cite it, and say so when nothing uses it that way yet.
   - **Related Jira tickets.** When a ticket overlaps something the review already raises, link it
     to the SHAPE item as "relates to" and list the links in the notes; everything on the SHAPE
     item carries over to the build's work items. Don't go looking for tickets to link. Mention a
     ticket in a message, with its full URL, only when it describes existing design the
     implementer should follow, such as an agreed pattern.
5. **Size it.** See [Sizing](#sizing).
6. **Write the round's notes** (`notes.md`):
   - evidence with file:line;
   - the parts table from `sizing.md` (with each part's class and blast radius), its hash, and
     effort per "What changes" item (review 2 needs these for RICE);
   - answers to the PRD's technical open questions;
   - assumptions;
   - everything left out of the messages, and why.
7. **Draft the APM message** and **the implementer notes** (below), and update
   `feedback-tracker.md`. Before handing over:
   - count the words in each item against the targets in
     [Writing both messages](#writing-both-messages), and drop any item another section already
     answers;
   - check each implementer row against every technical concern and unclear thing, and move a row
     that depends on one to the notes (see "What waits");
   - check that the sizes agree: the as-designed size minus the savings of the cuts a scope uses
     should roughly match that scope's own size.
8. **Hand over** a summary of the findings (the verdict, then each item in a line) and the paths
   to the full files. Don't paste the whole message or table.

## Sizing

Size blind: the size that goes against the appetite comes from a sub-agent that never saw the
appetite, and only the verdict compares the two.
[references/sizing.md](references/sizing.md) has the prompts, the leak grep, the sizing rules and
the format of `sizing.md`.

1. **Strip the appetite.** A stripping sub-agent writes appetite-free copies of the PRD and the
   Jira snapshot into `sizing-input/`, removing the appetite, capacity, developer counts, timing,
   deadlines and story points, and logs each removal in `sizing-removed.md`, outside
   `sizing-input/`. Never put the appetite, the capacity or the schedule in a prompt you write for
   any sub-agent, or a bet's size or capacity in a memory index line: sub-agents load the index.
2. **Check for leaks.** Before the sizing agent starts, run the leak grep over `sizing-input/`.
   Remove each hit that gives away the appetite, capacity or timing, and log the hits you keep.
3. **Size three times, in fresh sub-agents.** One run varies by about ±15–20% on PRDs that change
   core behaviour, so three sub-agents size the same inputs independently, into `sizing-1.md`,
   `sizing-2.md` and `sizing-3.md`, sharing one comparables cache. Each reads only
   `sizing-input/`, the code and the comparables tools, ignores any size it remembers for the bet,
   and:
   - sizes only the listed must-haves, built the way the target design shows them. Nice-to-haves,
     mockup work no must-have covers and missing platform work each get a labelled line outside
     the total; ramp-up for someone new to Paratext 10 is a visible part of it;
   - sizes a fix to a cited bug or ticket only where a must-have's words need it; other cited bugs
     and answers to open questions get labelled lines outside the total;
   - classes each part as **additive** or **changes existing core behaviour** (modifies code
     existing features rely on), and backs each core part with its blast radius: the features,
     modes, callers, extensions and data paths that rely on that code, with file:line;
   - sizes a core part as the change plus the work to keep each blast-radius item working. For
     each risk it flags, it sizes the expensive branch unless the code shows the cheap branch holds
     for every item. "A mechanism exists" is not enough;
   - sizes an additive part from comparable features, measured as a whole in share-days with
     `epic_days.py`, whoever builds the bet. A bug whose root cause it can't find in the code gets a
     1–2 day diagnosis line, not the worst-case fix;
   - states a number for every unmeasurable target ("quickly", "smoothly"), with a stricter
     reading in the range;
   - digs into the code as much as it needs, and adds no multipliers and no flat pad;
   - gives a most-likely total and a range (not the sum of every part's extremes), the flex points
     (the costliest parts of the target design that could be simplified while still meeting a
     must-have, with rough savings), and no fit verdict.
4. **Take the median.** When the largest of the three totals is at most 1.3 times the smallest,
   copy the median run to `sizing.md` with the three totals and the spread. Otherwise a
   reconciliation sub-agent, which never sees the appetite either, settles each part the runs
   differ on against the code and writes `sizing.md`.
5. **Freeze it.** Record `sizing.md`'s hash in the notes, and never edit it. A factual error found
   later goes in the notes as a dated revision with its evidence, never a change made because of
   the appetite.
6. **Give one of three verdicts,** comparing `sizing.md` with the capacity:
   - fits as designed;
   - fits only by using flex points;
   - doesn't fit even then.

   An all-additive sizing tends to run high when the PRD leaves the design open. When that alone
   decides "doesn't fit", say so and look at the flex points.
7. **When it doesn't fit, offer scope options.** Give two or three named scopes that keep the
   feature as useful as possible, each with its working days, and recommend one. Check the PRD's
   own fallback first (e.g. "If it can't all fit, … ship first"); it's often the answer. Put the
   options in the notes and the recommended scope in the Size section.

## The APM message

Header: `Technical Review on <PRD title> — <reviewer>, <date>`. Then these sections, in this order,
each holding only items that pass its test:

| Section | An item belongs here when… |
| --- | --- |
| **Size vs appetite** | always: one unnumbered paragraph with the verdict, the builders and their capacity in working days, and a most-likely size and range in working days against it. When it doesn't fit, also the scope that does (see Sizing). It needs no anchor: it always answers the PRD's Appetite |
| **Possible cuts** | cutting or simplifying it buys real time. Say which kind: a change to a must-have's wording (quote it, and say how it must change), or a simplification of the target design (say what's kept and what the alternative is). When the time saved comes from avoiding a technical concern, keep the cut brief and name the concern |
| **Technical concerns** | something in the contract or the target design is infeasible, exceptionally hard, loses data, or needs a platform capability Paratext 10 doesn't have; say what's missing, what it costs and what the design should change |
| **Unclear things** | it passes the check below |
| **Answers to the PRD's questions** | the PRD asks the tech lead or engineering for an answer it needs before deciding: a question "decided with the tech lead", "ask engineering before betting", an unchecked technical fact behind one of its open points. Say what the code does today before naming any work, so the gap is plain; say what work a size covers, and whether the Size section already counts it. Number these on their own, and let each stand alone: never point to another answer by its number ("see answer 1"); say what it says. Two kinds of question don't belong here. The PRD's "Open technical questions" name things the builders investigate during the build, so they go in the implementer notes or the notes (see [The implementer notes](#the-implementer-notes)). Its request for effort figures for RICE scores is met by the effort per "What changes" item in the notes (Review 2 gives the final figures) |

The best cut candidates are large, self-contained, risky and non-essential. A typical example is a
design element that needs new platform support: explain it at length as a technical concern, and
list it briefly as a cut that names that concern. A cut doesn't need all four traits.

Also weigh what a cut leaves behind. When the part that's kept is one the full version builds on,
the cut only defers work. When the cut needs a stopgap instead, such as an interim screen, a second
code path, a "do this in Paratext 9" message, or a workaround for a problem the cut itself causes,
that stopgap is thrown away if the team gets to the cut item after all. Name the stopgap in the cut,
and give its days and the saving net of them. This is one more trait to weigh with the four above,
not one that outranks them: a large, risky cut can be worth a small stopgap, while a stopgap that
eats most of the saving rarely is. For example, opening a dialog as a floating window saves
platform work, but hiding its × while there are unsaved changes costs about ½ day that a real close
veto would later replace.

**Every item ends with an anchor** (except Size, above): a line starting `**Anchor:**` that points
to one place in the PRD. Open technical questions in the implementer notes carry one too (see
[The implementer notes](#the-implementer-notes)). Use the highest place that has applicable text to
quote, in this order: the PRD tab from top to bottom, except its Human decision log; then the other
tabs from left to right, skipping the Paratext 9 tab unless it's the only place; then the Human
decision log. Give the tab, the section and a short quote (PRD tab › Rabbit holes: "…").
Only when no text applies, give a short direction into the P10 mockup instead (Try it in
Paratext 10 › Look at: "…"). Each anchor stands on its own; never write "as in item 2".

Start each technical concern with `Technical concern: <name>`, so a cut can point to it by name.
Start each unclear thing with `Unclear: `, and continue its numbering from the technical concerns
(after concerns 1–2, the first unclear thing is 3), so every concern and question has its own number.

**Check each Unclear candidate.** First, write the answer the PRD already implies. Look in its
no-gos, in another must-have's wording, and in what the bet leaves out. For example, when the
no-gos say "no new stored data", a behavior that would need new stored data is already ruled out.
Then:

- **Two parts of the PRD say different things about what to build** (the must-haves, Shaped
  solution, "What changes", the mockup): keep it in the message. The PRD answers both ways, so you
  can't pick one.
- **You could write an answer:** record it as an assumption in the notes, not in the message.
- **It concerns a screen, mode or feature the bet doesn't otherwise change:** it's outside the
  bet. Put it in the notes for implementation.
- **Otherwise:** keep it in the message.

Everything that fits no section goes in the notes: implementation details, easily surmountable
concerns, and technical open questions that are easy to answer.

**A message from the APM during a review** (the user pastes it and asks you to consider it or
respond) is a conversation beside the review, not part of the APM message. Print a reply in the chat
for the user to send. When it changes something the review says, update the round's files and
`feedback-tracker.md` too.

## The implementer notes

A separate message for whoever builds the bet, not for the APM. Under the header
`Implementation notes for <PRD title> — <reviewer>, <date>`, it holds a table in the shape of a
PRD's "Rabbit holes" section:

| # | Rabbit hole | Why it's risky | Approach |
| --- | --- | --- | --- |

A row belongs here when all three hold:

1. a capable implementer could miss it, given the PRD and the repo's own docs (CLAUDE.md, the
   standards). A rule those docs already state fails this test, even when no tool would catch a
   violation;
2. missing it costs real time or breaks something;
3. the review found a concrete approach.

- **What goes in the table:** every row that passes, most costly first. None is a fine answer. If
  the table passes about 7 rows, re-check each row against tests 1 and 2.
- **What waits:** a row that depends on a design question the APM message raises goes in the
  notes until the APM decides.
- **How to write a row:** "Why it's risky" is a plain statement a person grasps at once; define
  any Paratext term a newcomer wouldn't know (a denial, say). "Approach" reads as an instruction:
  what to do, then the code pointers: file names, symbols, and any existing feature that already
  solves the same problem.
- **Check each Approach against the target design.** It must not change how the design behaves.
  For example, "count only the rows on screen" breaks an accepted "counts never block" change as
  soon as a filter needs every count.

Below the table, under **Open technical questions**, answer the PRD's technical open questions
that are hard to answer, each ending with an `**Anchor:**` line that points to the question in the
PRD. Easy ones go in the notes.

## Writing both messages

- Number every list except Size. Unclear things continue the technical concerns' numbering, and
  numbers last across rounds (see [Reviews and rounds](#reviews-and-rounds)).
- Aim for about 30–80 words per APM item, 40–100 for Size, and 5–40 per table cell. A
  `Resolved:` line needs only a sentence. Be concise,
  but say enough that the reader follows without the code.
- Quote the PRD and give the highest place it appears: "(a must-have)", "(Shaped solution)",
  "(What changes)", and end each APM item except Size with its **Anchor:** line. Name sources precisely: "the
  P10 mockup", not "the mockup".
- State the consequence: what the user would see, or what can't be done.
- When a technical fact clashes with the design, lay both side by side. Leave the call to the APM.
- Don't assume the roadmap. Say what a cut means for this cycle ("stays in Paratext 9 for this
  cycle"), but never when it will come later ("a later cycle", "one more cycle"). The review doesn't
  know the schedule, and most features get only one PRD, so what a bet leaves out may stay out for a
  long time.
- Write natural sentences, not fragments.

[references/examples.md](references/examples.md) has items from a real review, and a list of what
was left out, and why.

## Common mistakes

| Mistake | Instead |
| --- | --- |
| Reading the .md download | Use the HTML or .zip and the extract script |
| Using a newer download the user didn't name | Use only the file the user names |
| Guessing what the mockup shows | Render it, or drive the live sketch |
| Treating the target design as the acceptance test | Size against it; grade fit on the must-haves |
| Sizing work the PRD doesn't ask for | Size the must-haves as designed; label prerequisite platform work separately |
| Summing every piece's high end | Give a most-likely total and a range |
| Anchoring on the appetite | Size blind: a fresh sub-agent sizes the appetite-free copy, and only the verdict compares |
| Pricing a named core risk as an ordinary piece | Size the change plus keeping each blast-radius item working, on the expensive branch unless the code shows the cheap one holds for every item |
| Trusting one sizing run | Size three times and take the median; reconcile when the totals differ by more than ×1.3 |
| Measuring comparables in commit or "active" days | Use the comparable feature's share-days, whoever builds the bet |
| Sizing every bug the PRD cites | Size a fix only where a must-have's words need it; list the rest outside the total |
| Putting a bet's size or capacity in a memory index line | Keep them in the review notes; sub-agents load the index, so the blind sizing would see them |
| Calling a PRD change impossible from Paratext 9 behavior | Read what Paratext 10 does today first |
| Calling a spec gap a "contradiction" | Only call it a contradiction when the PRD states the opposite |
| Raising a nice-to-have because the P10 mockup shows it | The mockup may show nice-to-haves; size them separately |
| Renumbering items in a later round | Keep earlier numbers; new items continue after the highest |
| Wording a cheaper route as the plan | Size the design as drawn; offer the cheaper route as an alternative |
| "The platform can't do X" | Say what part it can do, what part it can't, the cost and the alternative |
| Reading working trees on feature branches | `git show origin/<default>:<path>` |
| Missing the closed-source backend | Read `paratext-10-studio/repo-patches/paranext-core.patch` |
