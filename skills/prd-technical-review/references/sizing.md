# Sizing

The size that goes against the appetite comes from a sub-agent that never saw the appetite. Two
reasons:

- **The appetite anchors.** An estimate made with it in view lands near it, whatever the work
  really costs. That hides most on PRDs that change existing core behaviour, which is where
  estimates miss by the most.
- **Core changes cost what they touch.** A change to code other features rely on costs the change
  plus keeping each of those features working. Pricing it as an ordinary piece leaves that work out.

Four steps, in order. The first three never see the appetite; only the last one compares.

```
<round>/
  sizing-input/          # everything the sizing agent reads about the bet
    prd.md               # the appetite-free PRD text (every tab)
    jira.md              # appetite-free digest of the SHAPE item and the tickets the PRD cites
    shots/               # copy of prd/shots/
    mockup-sweep.md      # the feature-sized mockup work no PRD list names (Workflow step 4)
    agent-*.md           # the investigation agents' reports
    previous-sizing.md   # a later round: the previous round's sizing.md
  sizing-removed.md      # what the strip took out and which leak-grep hits were kept, and why
  sizing.md              # the sizing agent's output, frozen once written
```

## 1. Strip the appetite (sub-agent, general-purpose)

Dispatch it as soon as `prd/extracted/prd-text.txt` and `jira.md` exist. Its prompt:

> Write an appetite-free copy of a PRD for an estimator who must not learn its appetite or
> schedule. Read `<round>/prd/extracted/prd-text.txt`, `<round>/jira.md` and the tickets the
> PRD cites. Write `<round>/sizing-input/prd.md` (the PRD text, every tab) and
> `<round>/sizing-input/jira.md` (a digest of the SHAPE item and the cited tickets), keeping
> their wording and structure, with these removed:
>
> - the appetite, in any unit (weeks, days, cycles, "small batch", "big batch");
> - capacity: dev-weeks, developer counts, who builds it and their days a week or availability;
> - timing: cycles, sprints, start or end dates, deadlines, release dates, cooldown plans;
> - story points, effort or size estimates, RICE effort figures, and earlier fit verdicts;
> - "fits in the box" wording, an "Appetite" or "Can we build it in the appetite?" section or row,
>   and fallbacks that only make sense against a deadline ("if it can't all fit, ship … first").
>
> Delete them; leave no placeholder. Keep everything else, including product targets that look
> like numbers ("opens in under 5 s", "up to 200 projects"), the must-haves, nice-to-haves,
> no-gos, Shaped solution, What changes, rabbit holes and open questions. Log every removal in
> `<round>/sizing-removed.md` (file, section, the removed text). Never write a removed value
> anywhere under `sizing-input/`.

Don't put the appetite, the capacity or the builders' schedule in this prompt or in any other
sub-agent prompt; the strip agent reads them from the files.

## 2. Leak grep (main agent)

Run it after the investigation agents' reports and the mockup-sweep list are in `sizing-input/`,
just before the sizing agent starts:

```bash
grep -rniE 'appetite|capacity|budget|deadline|sprint|cycle|cooldown|\bbox\b|\bfit|batch|story ?points?|\bpoints?\b|estimat|effort|dev[- ]?(weeks?|days?)|developers?|engineers?|\bdevs?\b|people|person|\b(days?|weeks?|wks?|months?|quarters?)\b|[0-9] ?(d|w|h|hrs?)\b|20[0-9]{2}|\bq[1-4]\b|\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.? [0-9]|[0-9] (jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)' <round>/sizing-input/ --include='*.md'
```

Every hit is a candidate. Remove each one that states or hints at the appetite, capacity, the
builders or timing; list each one you keep in `sizing-removed.md` with its reason (a product
target, an ordinary word such as "people", a date in a ticket's history). The pattern
over-matches on purpose. It still misses a capacity or timing stated without any of its words ("Ana
and Jo build this", "half the team", "before the conference"), so read the PRD's header, its first
section and its scope fallbacks by eye.

## 3. The sizing agent (sub-agent, general-purpose, fresh context)

Fill in the `<…>` parts, with absolute paths for this file and for `<plugin>` (the plugin root,
`${CLAUDE_PLUGIN_ROOT}`). Its prompt:

> You are a tech lead sizing the must-haves of a Paratext 10 PRD. The appetite and any capacity
> or timing information have been removed from it on purpose. Don't try to infer them, and give
> no fit verdict: size the must-haves as designed, on their own merits.
>
> READ-ONLY on all repos and on GitHub and Jira. Write only `<round>/sizing.md` and your
> comparables cache `<cache-dir>`. Never quote credentials.
>
> - **Read about the bet only in** `<round>/sizing-input/`: the PRD, the Jira digest, the P10
>   mockup's screenshots, the mockup-sweep list, the investigation reports, and in a later round
>   the previous sizing. Don't open the SHAPE item, its tickets, other files under
>   `review-notes/`, or memory files. If you need a mockup screen that isn't in `shots/`, size
>   from the PRD text and list the screen as an open point.
> - **Code:** <repos and refs>. Read `origin/<default>` with `git -C <repo> show <ref>:<path>`
>   and `git -C <repo> grep <pattern> <ref>`, never the working tree. The closed-source backend
>   is in `paratext-10-studio/repo-patches/paranext-core.patch`.
> - **Who builds it:** <experience with Paratext 10; whether they run several PRs at once with
>   AI help or one at a time>. Size in working days for that kind of developer.
> - **Comparables:** the scripts are in `<plugin>/skills/prd-technical-review/scripts/`. Jira
>   may be read only to find the PRs of an earlier, comparable feature.
>
> Follow the sizing rules in `<this file>` (section "Sizing rules"), write `sizing.md` in the
> format given there, and return under ~300 words: the total and range, the parts table, and the
> main risks.

### Sizing rules

1. **Dig into the code as much as you need**: to settle unknowns, check an implementation idea,
   or see how hard a difficulty is to resolve. Accuracy matters more than speed.
2. **Size only the listed must-haves,** built the way the target design (What changes, the P10
   mockup) shows them.
   - Key interactions, rabbit holes and "should" lines are not must-haves unless the PRD makes
     them one.
   - Size mockup-sweep work with the must-have whose design shows it. Work no must-have covers is a
     labelled line outside the must-have total, like the nice-to-haves.
   - Missing platform work a must-have depends on is its own labelled line. Read the code it
     would port or extend (Paratext 9's version, or Paratext 10's nearest feature) before giving
     it a number.
   - Size the design as drawn. When a cheaper way would meet the same must-have, give it as an
     alternative with its own size; never word it as if the design will change to it.
3. **Classify each part:**
   - **Additive:** new code paths, screens or data that existing features don't depend on.
   - **Changes existing core behaviour:** modifies code that existing features already rely on.
     For example: the Send/Receive lifecycle, cancel, startup or shutdown, performance targets,
     the editor's document model or data fidelity, enforcement across existing screens, shared
     settings semantics, the closed-source patch.

   Back every core part with its **blast radius**: the existing features, modes (Simple and
   Power), callers, extensions and data paths that rely on the code it changes, each with
   file:line.
4. **Size an additive part from comparables** (below).
   - Size a port by its logic, then its plumbing. Count the lines of Paratext 9 logic to port
     (outside ParatextData), and size porting them separately from the Paratext 10 plumbing
     around them: the API and its types, the write gate, Send/Receive refresh, permissions,
     tests. Ported logic over public ParatextData is usually small.
5. **Size a core part as the change plus the work to keep each blast-radius item working:**
   adapting it, checking it, regression-testing it. For each risk you flag on the part, size the
   expensive branch unless the code shows the cheap branch holds for every item in the blast
   radius. "A mechanism already exists" is not enough on its own: show that each item uses it.
6. **Give every unmeasurable target a number.** For "quickly", "smoothly", "trust" and the like,
   state the number you assume (a time, a defect bar), size against it, and put a stricter
   reading in the range.
7. **No multipliers and no flat pad.** Comparables already include their tests and review
   rounds. Integration work the code shows is a part of its own. Ramp-up for someone new to
   Paratext 10 is its own visible part.
8. **Give a most-likely total and a range.** Adding every part's low and high ends gives the
   extreme span, not the expectation.
9. **Name the flex points:** the costliest parts of the target design that could be simplified
   while still meeting a must-have, each with its rough savings.

### Comparables

Measure a comparable **feature**, not one PR: all the PRs that delivered it, including follow-ups
that finished its must-haves. One PR's shared days understate a feature whose author ran sibling
PRs of it in parallel, because each PR keeps only its fraction of the day.

```bash
S=<plugin>/skills/prd-technical-review/scripts
python3 -I "$S/calibrate_prs.py" list <cache-dir> --grep '<words>' [--since …] [--repos …]  # find candidates
python3 -I "$S/calibrate_prs.py" measure <cache-dir> repo#num …   # per PR; also fills the cache epic_days needs
python3 -I "$S/epic_days.py" <cache-dir> repo#num …               # the feature as a whole
```

Use the feature's TOTAL **share-days** for someone who runs several PRs at once with AI help, and
its **commit days** for someone who works on one PR at a time. `calibrate_prs.py authors` shows
which kind an author is.

### The format of `sizing.md`

1. A header: date, round, the inputs read, the builder assumption.
2. The parts table, most expensive first:

   | # | Part | Must-have | Class | Likely | Range | Basis | Priced risks |
   | --- | --- | --- | --- | --- | --- | --- | --- |

   Basis is the comparable feature and its days, or the change plus its blast radius. Priced
   risks names each flagged risk and the branch sized, with the code evidence when it's the cheap
   one.
3. The blast radius of each core part: one line per item, with file:line.
4. The comparables: feature, PRs, share-days and commit days.
5. The assumed number for each unmeasurable target.
6. The most-likely total and range for the must-haves.
7. Labelled lines outside the total: nice-to-haves, mockup work no must-have covers, missing
   platform work.
8. Flex points, cheaper alternatives, and effort per "What changes" item.
9. Open points.

## 4. Freeze, then the verdict (main agent)

1. Record `sha256sum <round>/sizing.md` in `notes.md`.
2. Only now compare with the appetite and the capacity: give the verdict and the scope options
   (SKILL.md, Sizing steps 5–6), using the parts and flex points from `sizing.md`.
3. Never edit `sizing.md`, and don't revise a number because of the appetite. When you find a
   factual error in it (a part sized against code that doesn't say what it assumed), add a dated
   **Sizing revision** to `notes.md`: the part, the old and the new number, and the evidence.
