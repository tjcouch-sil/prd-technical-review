# prd-technical-review

A Claude Code plugin for the Paratext 10 Tech Lead's review of a shaped PRD (a `SHAPE` bet). It
answers three questions for the bet's Associate Product Manager (APM): does the work fit its appetite, what is
technically infeasible or exceptionally hard, and what is too unclear to build. It drafts a short
message for the APM and a rabbit-holes table for the implementers, and keeps each round of the
review (PRD snapshot, notes, messages) in its own folder with a tracker of every item raised.

- `skills/prd-technical-review/SKILL.md`: the workflow and the shape of the message
- `skills/prd-technical-review/references/investigation-agents.md`: prompts for the two
  read-only investigation agents (Paratext 9 source, Paratext 10 repos)
- `skills/prd-technical-review/scripts/extract_artifact.py`: pulls the PRD text out of a
  downloaded artifact (.html or .zip), unpacks the design sketch, and searches it
- `skills/prd-technical-review/scripts/render_sketch.cjs`: screenshots every screen of the
  design sketch (needs Playwright, which paranext-core has)
- `skills/prd-technical-review/references/sizing.md`: the blind sizing: stripping the appetite,
  the leak grep, three sizing runs and their median, the sizing rules and the format of `sizing.md`
- `skills/prd-technical-review/references/examples.md`: sample items, and what was left out and why
- `skills/prd-technical-review/scripts/calibrate_prs.py`: finds comparable merged PRs and
  measures how long each took (active days and shared days)
- `skills/prd-technical-review/scripts/epic_days.py`: measures a comparable feature as a whole,
  across all its PRs, in share-days

## Install

Listed in the Paratext team's marketplace,
[paranext/claude-plugins](https://github.com/paranext/claude-plugins). In Claude Code:

```
/plugin marketplace add paranext/claude-plugins
/plugin install prd-technical-review@paratext-team
```

Run it with `/prd-technical-review:prd-technical-review` (or `/prd-technical-review` while
nothing else claims the name).

Requires: `python3` (standard library only), `git`, an authenticated `gh` CLI, checkouts of the
Paratext 10 repos and the Paratext 9 source side by side, and the Atlassian connector for Jira.

## Develop

```bash
claude --plugin-dir /path/to/prd-technical-review
claude plugin validate /path/to/prd-technical-review
```
