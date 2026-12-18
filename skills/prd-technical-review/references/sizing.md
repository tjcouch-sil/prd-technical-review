# Sizing

The size that goes against the appetite comes from a sub-agent that never saw the appetite. Two
reasons:

- **The appetite anchors.** An estimate made with it in view lands near it, whatever the work
  really costs. That hides most on PRDs that change existing core behaviour, which is where
  estimates miss by the most.
- **Core changes cost what they touch.** A change to code other features rely on costs the change
  plus keeping each of those features working. Pricing it as an ordinary piece leaves that work out.

Five steps, in order. Only the last one compares the size with the appetite.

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
  sizing-1.md            # three independent sizing runs (step 3)
  sizing-2.md
  sizing-3.md
  sizing.md              # the median run or the reconciliation (step 4), frozen once written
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

## 3. The sizing agent, three times (sub-agents, general-purpose, fresh contexts)

One sizing run varies by about ±15–20% on PRDs that change core behaviour: one part classed the
other way, or one must-have read more widely, moves the total. So dispatch the sizing agent three
times, with the same prompt and a fresh context each, writing `sizing-1.md`, `sizing-2.md` and
`sizing-3.md`. Step 4 turns the three into one number.

Fill in the `<…>` parts, with absolute paths for this file and for `<plugin>` (the plugin root,
`${CLAUDE_PLUGIN_ROOT}`), and `<n>` as 1, 2 or 3. Give all three the same `<cache-dir>` (see
[Comparables](#comparables)). Its prompt:

> You are a tech lead sizing the must-haves of a Paratext 10 PRD. The appetite and any capacity
> or timing information have been removed from it on purpose. Don't try to infer them, and give
> no fit verdict: size the must-haves as designed, on their own merits.
>
> READ-ONLY on all repos and on GitHub and Jira. Write only `<round>/sizing-<n>.md` and the
> shared comparables cache `<cache-dir>`. Never quote credentials.
>
> - **Read about the bet only in** `<round>/sizing-input/`: the PRD, the Jira digest, the P10
>   mockup's screenshots, the mockup-sweep list, the investigation reports, and in a later round
>   the previous sizing. Don't open the SHAPE item, its tickets, other files under
>   `review-notes/`, or memory files. If you need a mockup screen that isn't in `shots/`, size
>   from the PRD text and list the screen as an open point.
> - **Ignore any size, appetite or capacity you remember for this bet,** including lines in a
>   memory index loaded into your context. Size only from these inputs and the code.
> - **Code:** <repos and refs>. Read `origin/<default>` with `git -C <repo> show <ref>:<path>`
>   and `git -C <repo> grep <pattern> <ref>`, never the working tree. The closed-source backend
>   is in `paratext-10-studio/repo-patches/paranext-core.patch`.
> - **Who builds it:** <experience with Paratext 10>. Size in working days for that developer.
> - **Comparables:** the scripts are in `<plugin>/skills/prd-technical-review/scripts/`. Jira
>   may be read only to find the PRs of an earlier, comparable feature.
>
> Follow the sizing rules in `<this file>` (section "Sizing rules"), write `sizing-<n>.md` in the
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
   - **Scope questions.** The target design and the tickets a PRD cites often show more than the
     must-haves name, on purpose. Size small details with the must-have they belong to. When
     something that would move the total a lot (several days, or more than about a tenth of it)
     isn't clearly a must-have, such as a What changes row no must-have names, a list of cited
     bugs, or a "replaces X" that could mean all of X, size without it unless it is very likely
     meant as one. Either way, list it under "Scope questions" in `sizing.md` with its days, so the
     review can ask the APM.
   - Missing platform work a must-have depends on is its own labelled line. Read the code it
     would port or extend (Paratext 9's version, or Paratext 10's nearest feature) before giving
     it a number.
   - Size the design as drawn. When a cheaper way would meet the same must-have, give it as an
     alternative with its own size; never word it as if the design will change to it.
3. **Classify each part:**
   - **Additive:** new code paths, screens or data that existing features don't depend on.
   - **Changes existing core behaviour:** modifies code that existing features already rely on.
     For example: the Send/Receive lifecycle, cancel, startup or shutdown, stated performance
     targets, the editor's document model or data fidelity, enforcement across existing screens,
     shared settings semantics, the closed-source patch.
   - A bug fix is not a stated performance target unless the PRD states a time or size to meet.

   Back every core part with its **blast radius**: the existing features, modes (Simple and
   Power), callers, extensions and data paths that rely on the code it changes, each with
   file:line.
4. **Size an additive part from comparables** (below).
   - Size a port by its logic, then its plumbing. Count the lines of Paratext 9 logic to port
     (outside ParatextData), and size porting them separately from the Paratext 10 plumbing
     around them: the API and its types, the write gate, Send/Receive refresh, permissions,
     tests. Ported logic over public ParatextData is usually small.
   - If a bug's root cause isn't in the code you read, add a 1–2 day diagnosis line instead of
     pricing the worst-case fix.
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

Use the feature's TOTAL **share-days**, whoever builds the new bet. Share-days measure the effort
the comparable took. Commit days count every day with a commit to the feature as a whole day, so
they overstate a feature built alongside other work. A share-day is a little less than a human
working day: builders also spend commit-free days testing, prompting and in meetings, so one
share-day has taken about 1.0–1.3 working days. When the verdict compares a share-day total with
the builders' capacity in working days, count each working day as about 0.8 share-days. Never
compare commit days.

**One cache for every sizing agent.** Give every sizing and reconciliation agent the same
`<cache-dir>`, for example `review-notes/calibration-cache/`, so each PR is fetched once. A merged
PR's commits and files never change, so the cache stays valid across rounds and reviews. The one
file that ages is the merged-PR list `list` writes (`prs-<repo>-<since>.json`); delete it to see
PRs merged since. Separate caches make every agent fetch the same PRs, and GitHub's secondary rate
limit trips when many agents fetch at once. If an agent stalls on it, wait and rerun: the cache
keeps what was already fetched.

### The format of `sizing.md`

1. A header: date, round, the inputs read, the builder assumption. In `sizing.md` (step 4), also
   the three run totals, their spread (largest ÷ smallest), and whether it is the median run or a
   reconciliation.
2. The parts table, most expensive first:

   | # | Part | Must-have | Class | Likely | Range | Basis | Priced risks |
   | --- | --- | --- | --- | --- | --- | --- | --- |

   Basis is the comparable feature and its days, or the change plus its blast radius. Priced
   risks names each flagged risk and the branch sized, with the code evidence when it's the cheap
   one.
3. The blast radius of each core part: one line per item, with file:line.
4. The comparables: feature, PRs and share-days.
5. The assumed number for each unmeasurable target.
6. The most-likely total and range for the must-haves.
7. Labelled lines outside the total: nice-to-haves, mockup work no must-have covers, missing
   platform work.
8. Scope questions: each large item that may or may not be meant as a must-have, its days, and
   whether the total includes it.
9. Flex points, cheaper alternatives, and effort per "What changes" item.
10. Open points.
11. In a reconciliation only: each part the runs differed on, the three readings, the one kept,
    and its evidence.

## 4. One number from three runs

Take the median of the three totals: the middle one.

- **Largest total ÷ smallest is 1.3 or less:** copy the run with the median total to `sizing.md`,
  and add the three totals and the spread to its header.
- **More than 1.3:** dispatch a reconciliation sub-agent (general-purpose, fresh context). It never
  sees the appetite either. Its prompt is the sizing agent's, filled in the same way, with
  `<round>/sizing.md` as the file it writes and this in place of the first and last paragraphs:

  > You are a tech lead reconciling three independent sizings of a Paratext 10 PRD's
  > must-haves. The appetite and any capacity or timing information have been removed on
  > purpose. Don't try to infer them, and give no fit verdict. Besides `sizing-input/`, read
  > `<round>/sizing-1.md`, `sizing-2.md` and `sizing-3.md`. Line up the parts where they differ:
  > the class (additive or core), the branch sized for a risk, how a must-have's scope was read,
  > the comparable used. Settle each one against the code and the PRD's words, following the
  > sizing rules in `<this file>`, and keep the reading the evidence supports; don't average.
  >
  > Write `sizing.md` in the format given there, and return under ~300 words: the total and
  > range, each difference and how you settled it, and the main risks.

## 5. Freeze, then the verdict (main agent)

1. Record `sha256sum <round>/sizing.md` in `notes.md`.
2. Only now compare with the appetite and the capacity: give the verdict and the scope options
   (SKILL.md, Sizing steps 6–7), using the parts and flex points from `sizing.md`.
3. Never edit `sizing.md`, and don't revise a number because of the appetite. When you find a
   factual error in it (a part sized against code that doesn't say what it assumed), add a dated
   **Sizing revision** to `notes.md`: the part, the old and the new number, and the evidence.
