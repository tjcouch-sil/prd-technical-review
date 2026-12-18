# prd-technical-review

A Claude Code plugin for the Paratext 10 Tech Lead's review of a shaped PRD (a `SHAPE` bet), and
for looking back at that review once the bet is built. It has two skills.

**prd-technical-review** answers three questions for the bet's Associate Product Manager (APM):
does the work fit its appetite, what is technically infeasible or exceptionally hard, and what is
too unclear to build. It drafts a short message for the APM and a rabbit-holes table for the
implementers, and keeps each round of the review (PRD snapshot, notes, messages) in its own folder
with a tracker of every item raised.

- `skills/prd-technical-review/SKILL.md`: the workflow and the shape of the message
- `skills/prd-technical-review/references/investigation-agents.md`: prompts for the two
  read-only investigation agents (Paratext 9 source, Paratext 10 repos)
- `skills/prd-technical-review/references/sizing.md`: the blind sizing: stripping the appetite,
  the leak grep, three sizing runs and their median, the sizing rules and the format of `sizing.md`
- `skills/prd-technical-review/scripts/extract_artifact.py`: pulls the PRD text out of a
  downloaded artifact (.html or .zip), unpacks the design sketch, and searches it
- `skills/prd-technical-review/scripts/render_sketch.cjs`: screenshots every screen of the
  design sketch (needs Playwright, which paranext-core has)
- `skills/prd-technical-review/references/examples.md`: sample items, and what was left out and why
- `skills/prd-technical-review/scripts/calibrate_prs.py`: finds comparable merged PRs and
  measures how long each took (active days and shared days)
- `skills/prd-technical-review/scripts/epic_days.py`: measures a comparable feature as a whole,
  across all its PRs, in share-days

**prd-technical-retrospective** runs after the bet is built. It reconstructs what was delivered
and what it cost, scores the review's size, verdict, concerns, cuts and unclear things against
that, optionally re-sizes the bet blind with the current skill to separate method error from luck,
and proposes changes to prd-technical-review. It never edits that skill itself.

- `skills/prd-technical-retrospective/SKILL.md`: the workflow
- `skills/prd-technical-retrospective/references/reconstruction.md`: reconstructing delivery and
  the cost of all must-haves (also the brief for a reconstruction agent)
- `skills/prd-technical-retrospective/references/comparison.md`: scoring, the retrospective file
  and the calibration table across bets
- `skills/prd-technical-retrospective/references/blind-backtest.md`: the blind re-sizing run
- `skills/prd-technical-retrospective/scripts/search_prs.py`: searches a local index of every PR
  (open, closed, merged) instead of GitHub's rate-limited search
- `skills/prd-technical-retrospective/scripts/add_pr.py`: adds closed or open PRs to the
  `calibrate_prs.py` cache without double counting rebased copies
- `skills/prd-technical-retrospective/scripts/list_until.py`: `calibrate_prs.py list`, cut off at
  a date, for blind runs

The retrospective uses `calibrate_prs.py` and `epic_days.py` from the review skill's folder
(`../prd-technical-review/scripts/`); the two skills always install together.

## Install

Listed in the Paratext team's marketplace,
[paranext/claude-plugins](https://github.com/paranext/claude-plugins). In Claude Code:

```
/plugin marketplace add paranext/claude-plugins
/plugin install prd-technical-review@paratext-team
```

Run the review with `/prd-technical-review:prd-technical-review` (or `/prd-technical-review` while
nothing else claims the name), and the retrospective with
`/prd-technical-review:prd-technical-retrospective`.

Requires: `python3` (standard library only), `git`, an authenticated `gh` CLI, checkouts of the
Paratext 10 repos and the Paratext 9 source side by side, and the Atlassian connector for Jira.

## Develop

```bash
claude --plugin-dir /path/to/prd-technical-review
claude plugin validate /path/to/prd-technical-review
```
