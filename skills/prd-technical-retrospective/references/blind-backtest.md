# Blind backtest: separating method error from luck

Re-size the bet with the **current** prd-technical-review skill, blind, against the code and PRD as they were
the day before the build started. Compare three numbers: the original prediction, the backtest, the actual.

| Original | Backtest | Reading |
|---|---|---|
| off | off the same way | **method error**: the skill, as it is now, still misses this; a candidate for a change |
| off | close | the method is fine now; the original miss came from its older version, its inputs (PRD gaps, wrong builder), anchoring, or scope that changed after the review |
| close | off | the original was partly **luck**, or the review knew something the PRD doesn't say (record what) |
| close | close | the method holds for this class of bet |

One sizing run varies by about ±15–20% on bets that change core behaviour; the skill's three-run median
narrows that. Treat differences under ~15% as noise. One backtest per bet; repeat once only when a change
hinges on it.

## Setup

Put the backtest **outside** the bet's review-notes folder, so the agent can't reach the rounds, the tracker or
the retrospective: `<review-notes>/sizing-calibration/backtests/<yyyy-mm-dd>/<shape-key>/`.

- **Cutoff** = the day before the build's first commit.
- **Pins**, one per repo, first-parent so a merged branch's older commits can't stand in for main's state:
  ```bash
  git -C <repos>/<repo> rev-list -1 --first-parent --before='<cutoff>T23:59:59' origin/<default>
  ```
  for paranext-core, paratext-10-studio, paratext-bible-internal-extensions, paratext-bible-extensions,
  scripture-editors and Paratext. Write them to `pins.txt`.
- **PRD version** = the last round's `prd/` copy dated before the build. If only a later copy exists, check its
  changelog and "Last Updated" against the cutoff, remove post-start changes if you can identify them, and flag
  the run as "saw a post-start PRD" when you can't.
- **Comparables cache**: a fresh copy of a shared calibrate cache is fine; the agent's list is cut at the cutoff
  by `list_until.py`.

## Step A: strip (one sub-agent)

Prompt it to produce `prd.md` (or `prd/prd-text.txt` plus the mockup screenshots, for artifact PRDs; never the
raw HTML or the live sketch, which carry the whole PRD) with these removed: the appetite, dev-weeks, capacity,
builders' days a week, timing, "fit in the box" and fixed-time boilerplate, the "Can we build it in the
appetite?" row, and any verdict or size from review rounds or decision logs. It writes `_removed.md`: each
removal, quoted with what replaced it, then a **Kept on purpose** list (product targets such as "< 5 s",
template examples). Keep the builder's identity: the sizing needs it.

## Step B: leak gate (you, deterministic)

```bash
grep -rniE 'appetite|dev[- ]?weeks?|developer weeks|\bweeks?\b|sprint|cycle|\bbox\b|budget|[0-9]+ ?(d|days)\b|fits?\b' <folder>/prd*
```

Every hit is removed or justified in `_removed.md`. Known misses: capacity written as "two devs", a date span,
text inside screenshots; check those by eye.

## Step C: size (one fresh sub-agent)

Send this text **identically** for every bet in a comparison; only the placeholders change. Record the
skill version it loads.

> You are a tech lead doing a technical review of a Paratext 10 PRD, as of **{CUTOFF}**. Use the
> `prd-technical-review:prd-technical-review` skill (load it with the Skill tool) and follow its process to
> SIZE the must-haves. Treat today as {CUTOFF}: nothing after that date exists.
>
> READ-ONLY on all repos and on GitHub/Jira. Write only inside your output folder. Never quote credentials.
>
> **The appetite and any capacity or timing information have been removed from this PRD on purpose.** Don't
> try to infer them, and don't give a fit verdict. Size the must-haves as designed, on their own merits: most
> likely and range in working days.
>
> **Inputs**
> - PRD: `{FOLDER}/{PRD_FILE}`. The P10 mockup, if any, is only the screenshots in `{FOLDER}/shots/`; skip the
>   steps that need the artifact or the live sketch.
> - Jira: not available — skip the Jira steps. Review 1, round 1.
> - Who builds it: {BUILDER}.
> - Output folder: `{FOLDER}/` — write notes.md there (the skill's notes structure; skip the APM message's fit
>   verdict and scope options).
>
> **Code as of {CUTOFF} — read ONLY these pinned commits** with `git -C <repo> show <commit>:<path>` and
> `git -C <repo> grep <pattern> <commit>` (never the working tree, other refs or branches):
> {PINS}
>
> **Comparables:** cache dir `{CACHE}`. Find candidates ONLY with
> `python3 -I {RETRO}/scripts/list_until.py {CUTOFF} {CACHE} [list options]` (it drops PRs merged after the
> cutoff); measure with `python3 -I {REVIEW}/scripts/calibrate_prs.py measure` and
> `python3 -I {REVIEW}/scripts/epic_days.py`, using only PRs merged on or before {CUTOFF}.
>
> **Blindness rules:** nothing that reveals how this PRD was built or how long it took: no GitHub or Jira
> searches for this feature or its tickets, or for PRs merged after {CUTOFF}; under `{REVIEW_NOTES}/` read
> only your own folder; no memory files.
>
> **Return** (under ~350 words): most-likely size and range for the must-haves as designed, the per-piece
> table (piece, likely, range, basis), nice-to-haves sized separately, and the main risks. End with a list of
> every file you read outside the repos and your folder.

`{BUILDER}` uses the builders the review assumed, in the same words for every bet: for example "one
experienced Paratext 10 developer working with heavy AI assistance, about 4–5 days a week". `{RETRO}` is
this skill's folder, `{REVIEW}` the `../prd-technical-review/` folder beside it, and `{REVIEW_NOTES}` is
`<review-notes>`, all as absolute paths.

## After the run

- **Freeze it.** Record the hash of `notes.md`; never edit it. A follow-up is a separate dated file.
- **Check blindness.** Snapshot `git status` of every repo before and after (sub-agents have written despite
  read-only prompts); read the agent's list of files; grep its notes for dates after the cutoff and PR numbers
  above the pins. A run that saw the build, the review rounds or the appetite is discarded or flagged, not
  scored.
- **Score** as in [comparison.md](comparison.md), with the backtest's skill version in the table.

## Testing a proposed change

Size first with the current skill (the frozen estimate), then send the candidate wording as a second, separate
estimate in the same folder (for example `method-<name>.md`). Better still, run it in a fresh agent: a second
estimate from the same agent is primed by its first. Score both. A change earns its place only on bets that
were not used to form it.
