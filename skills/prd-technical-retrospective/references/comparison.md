# Comparing the review with what happened

## What the review predicted

Read every round under `<review-notes>/<shape-key>-<slug>/` and `feedback-tracker.md`. Take the **last round
before the build started** as "the prediction"; note how earlier rounds moved. From it, record:

- the skill version used (the plugin's version and cache hash, from the round's notes or the install date);
- builders and capacity in working days, as assumed;
- size: most likely and range, as designed and for the recommended scope; per-piece table and classes;
- verdict (fits / fits only with flex points / doesn't fit) and the recommended scope;
- every possible cut, technical concern and unclear thing, by its number;
- flex points, and the implementer notes' rabbit holes.

## Scoring

All sizes in epic share-days against the cost of all must-haves (mid, with its range).

- **Ratio** = predicted likely / actual. **|log2 ratio|** is the error regardless of direction:
  0.32 ≈ ±25%, 0.58 ≈ ±50%. Record whether the actual fell inside the predicted range.
- **Under and over separately.** Report each bet as under (< 0.9), about right (0.9–1.1) or over (> 1.1), and
  keep the medians of the under and over sides apart. Accuracy comes first; when two methods are equally
  accurate, prefer the one that errs slightly over, because an unbuilt must-have costs more than a spare day.
- **Compare like with like.** If the APM took cuts, score the recommended or adopted scope's size against the
  cost of the must-haves that remained. If the builders differed from the assumption (people, days a week,
  newcomer), say so and convert; never count a reviewer's time as coding.
- **Verdict.** Was it right, given the actual against the stated capacity? A "fits" that needed 1.5× capacity
  is wrong even if the size was within range.
- **Each concern and risk:** did it bite (cite the PRs, tickets or review rounds)? Was it priced, and at about
  the right size? Classify: bit and priced right / bit, under-priced / bit, unpriced (not raised at all) /
  didn't bite (priced but not needed). Also list what bit that nobody raised.
- **Each cut:** taken or not; saving realised against what was claimed.
- **Each unclear thing:** answered before the build, or caused rework or a dropped must-have?
- **Flex points and implementer rows:** used? Did the approach hold?

## The retrospective file

`<review-notes>/<shape-key>-<slug>/retrospective-<yyyy-mm-dd>/retrospective.md`, beside the round folders:

```
# <PRD title> — retrospective (<date>)
## Summary          one table: predicted (likely, range, verdict) | actual cost of all must-haves (likely,
                    range) | ratio | in range? | verdict right? | backtest ratio (if run)
## Inputs           SHAPE key, PRD version used, rounds read, epics, builders, skill version, caches
## Delivery         epics and children, PR groups, timeline, effort table (from work/delivery.md)
## Cost of all must-haves   per-must-have table; ESTIMATED figures flagged
## Predictions vs actual    size; verdict; concerns and risks table; cuts; unclear things; flex points
## Backtest (optional)      method error vs luck
## Lessons and proposed skill changes
```

Working files (`delivery.md`, PR lists, the cache path, backtest folders' location) go in `work/`.

## The aggregate calibration table

`<review-notes>/sizing-calibration/calibration-table.md`, one row per bet and skill version. If it doesn't
exist, create it and seed it from any earlier calibration results in that folder, every seeded row marked
`historical, in-sample`.

| Bet | Built | Skill version | Class (majority) | Capacity | Predicted (range) | Actual (range) | Ratio | \|log2\| | In range? | Verdict right? | Backtest version, ratio | In-sample for | Retrospective |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

Below it, keep the summary per skill version and per class: n, median ratio, median |log2|, within ±25%,
within ±50%, count and median of the under side and of the over side. Recompute it every time a row is added.
"In-sample for" names each rule that was formed or tuned using this bet.

## Proposing skill changes

Never change the prd-technical-review skill silently. For each proposed change, write:

- the wording change (quote the current text and the new text);
- the evidence: which bets, with their ratios, and whether each is in or out of sample for this rule;
- the expected effect on the table (which rows move, and in which direction);
- how it will be tested: a pre-registered bar (for example median |log2| ≤ 0.30 and 3 of 4 within ±25%) on
  bets not used to form it, by a blind backtest or by future builds.

Put the proposals at the end of the retrospective and in an "Open proposals" section of the calibration table,
then present them to the user. The skill changes only through its own repository, after the user approves.
