---
name: prd-technical-retrospective
description: Use when a Paratext 10 bet that had a prd-technical-review has been built (after its build cycle, or once its must-haves are done or abandoned) and you want to compare what the review predicted — size, verdict, concerns, cuts, unclear things — with what was actually delivered and what it cost, score the review's accuracy, or tune the prd-technical-review skill from the results.
---

# PRD technical retrospective

## Overview

The retrospective answers three questions about a bet the prd-technical-review skill reviewed:

1. **Delivery:** what was actually built for the bet, by whom, over what time, and with how much effort?
2. **Accuracy:** how did that compare with the review's size, verdict, concerns, cuts and unclear things?
3. **Tuning:** is any miss a fault in the method (one the current skill would still make), and what wording
   change would fix it?

Accuracy comes first. When two methods are equally accurate, prefer the one that errs slightly over: an
unbuilt must-have costs more than a spare day. Report under and over separately, never as one average.

The skill only proposes changes to prd-technical-review. It never edits that skill.

Paths to `scripts/`, `references/` and `../prd-technical-review/` are relative to this skill's folder;
the two skills install side by side in the same plugin. `calibrate_prs.py` and `epic_days.py` are
shared: they live in `../prd-technical-review/scripts/`. Run every script with absolute paths.

`<review-notes>` is the folder where the reviews are kept: by default `review-notes/` beside the code
checkouts, as the prd-technical-review skill keeps it. `<repos>` is the folder that holds the code
checkouts.

## Inputs

Ask for anything missing:

1. the SHAPE key or keys, and the PRD or PRDs reviewed;
2. where the review rounds are. The default is `<review-notes>/<shape-key>-<slug>/round-*/` and its
   `feedback-tracker.md`;
3. the build's Jira epic or epics, and any sibling nice-to-have or follow-up epics;
4. who built it: who wrote the code, who only reviewed, and roughly how many days a week each spent on it;
5. whether to run the blind backtest (step 5). It costs two sub-agents.

## Folder

```
<review-notes>/<shape-key>-<slug>/
  round-*/ ...                        # the review, untouched
  retrospective-<yyyy-mm-dd>/
    retrospective.md                  # the result (template in references/comparison.md)
    work/                             # delivery.md, PR lists, cache path, notes
<review-notes>/sizing-calibration/
  calibration-table.md                # one row per bet, across bets
  pr-index/                           # the local PR index scripts/search_prs.py reads (--index)
  backtests/<yyyy-mm-dd>/<shape-key>/ # blind runs, outside the bet's folder
```

## Workflow

1. **Collect the prediction.** Read every round and the tracker. The prediction is the last round before the
   build started: the builders and capacity it assumed, its size (most likely and range), its verdict and
   recommended scope, and its numbered cuts, concerns and unclear things. Record the skill version that
   produced it. See [references/comparison.md](references/comparison.md).

2. **Reconstruct delivery.** Follow [references/reconstruction.md](references/reconstruction.md). Delegate
   it to a sub-agent with that file as its brief if the bet has many epics.
   - **Attribute through Jira parents.** Find every epic: must-have, nice-to-have and follow-up siblings.
     Map PRs to children by the ticket keys in their titles, bodies and branch names, and check the parent of
     every key you rely on.
   - **Search the local PR index first** with `scripts/search_prs.py --index <review-notes>/sizing-calibration/pr-index`.
     If the index is missing or older than the build's end, rebuild it with `--build`.
   - **Catch what keys miss:** closed first attempts, unkeyed PRs by the builders inside the build window,
     and parentless defect fixes filed after it. Tag each find `keyword-grep` or `judgment`.
   - **Measure epic share-days** with `../prd-technical-review/scripts/epic_days.py`, after filling the cache
     with `../prd-technical-review/scripts/calibrate_prs.py measure`, plus `scripts/add_pr.py` for closed PRs. Measure each group separately: must-haves, in-build
     fixes, later must-haves, nice-to-haves and follow-ups.
   - **Record the shape of the build:** tickets added mid-build (a must-have gap, or new scope), must-haves
     dropped, review rounds on the biggest PRs, and the calendar against the cycle.

3. **Cost all the must-haves.** The actual is the measured must-have effort, plus must-haves delivered later
   (measured), plus must-haves never or only partly shipped (**ESTIMATED**: likely and range, a basis, a class,
   flagged). Before estimating a still-open ticket, check it against the code on main, because many are
   stale. A cut the PO agreed to is recorded as a cut, not as a miss. Use the must-haves of the PRD version
   the review sized, and price any later PRD change separately as scope drift.

4. **Compare.** Score the prediction against the cost of all must-haves: the ratio, |log2|, whether the
   actual fell in the range, and whether it was under or over.
   - Check the verdict against the actual capacity.
   - Check each concern and risk: did it bite, and was it priced? Also list what bit that nobody raised.
   - Check each cut (taken? saving realised?) and each unclear thing (did it cause rework or a dropped
     must-have?).
   - Compare like with like: if the scope or the builders changed, convert, and say so.

5. **Backtest blind (optional).** Size the bet again with the **current** skill against the code and PRD as
   they were the day before the build. Follow [references/blind-backtest.md](references/blind-backtest.md):
   - pin each repo with `--first-parent`;
   - one sub-agent strips the appetite, a grep checks for leaks, and a fresh sub-agent sizes;
   - find comparables with `scripts/list_until.py`;
   - keep the blindness rules and use identical instruction text for every bet.

   Comparing original, backtest and actual separates method error from luck.

6. **Write it up.**
   - Write `retrospective.md`.
   - Add a row to `calibration-table.md` and recompute its summaries: per skill version and class, the
     median ratio and |log2|, how many are within ±25% and ±50%, and the under and over sides kept apart.
   - Write each proposed skill change with its evidence, whether that evidence is in or out of sample, and a
     pre-registered test.
   - **Hand over** a short summary (the scores, the concerns that bit, the proposals) and the paths. Never
     change prd-technical-review yourself; the user decides, through its own repository.

## Common mistakes

| Mistake | Instead |
| --- | --- |
| Sizing against a PRD file edited after the build started | Use the last round's `prd/` copy from before the build. Otherwise check its changelog and "Last Updated" against the start and flag the run |
| Blind agents seeing later PR titles | Find comparables only with `scripts/list_until.py <cutoff>`; no GitHub or Jira searches for the feature; measure only PRs merged by the cutoff |
| Comparing per-PR shared days | Use `epic_days.py` share-days. Per-PR shared days understate a bet when one person runs several of its PRs on one day |
| Trusting squashed or stacked PRs at face value | A one-commit squash undercounts: find the closed stacked PRs that hold the real commits and add them with `add_pr.py`, which drops rebased copies. Exclude branch-merge and release-prep PRs |
| Missing parentless tickets | Search the feature's keywords from the build's end to today, and read each ticket. Must-have defect fixes are often filed with no parent |
| Counting a PR in two bets | Jira's parent decides. Keep a "counted elsewhere" list and check the calibration table before summing |
| Falling back to GitHub search when rate-limited | Use the local index, and rebuild it with `search_prs.py --build`. Partial lists miss PRs mentioned only in the body, and closed PRs |
| Tuning on the bets that revealed the problem | Mark each rule with the bets it was formed on, and test it on others against a bar set beforehand. In-sample gains don't count |
| Letting the appetite anchor the backtest | Strip it with a sub-agent, run the grep gate, and size with a fresh agent. Only the comparison step sees the appetite |
| Agents reading outside their folder | Keep backtests outside the bet's folder, forbid review-notes and memory files, ask for the list of files read, and snapshot `git status` before and after. Discard a leaked run |
| Estimating an open ticket without checking the code | Check it against main first; many Triage tickets are already fixed |
| Counting a reviewer's time as coding, or review time as effort | Effort is the builders' commit days. Record review rounds as a driver |
