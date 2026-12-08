# prd-technical-review

A Claude Code plugin for the Paratext 10 Tech Lead's review of a shaped PRD (a `SHAPE` bet). It
answers three questions for the Roadmap Shaping Team: does the work fit its appetite, what is
technically infeasible or exceptionally hard, and what is too unclear to build. It drafts a short
message for the team and keeps the evidence in a notes file for the second review in cooldown.

- `skills/prd-technical-review/SKILL.md`: the workflow and the shape of the message
- `skills/prd-technical-review/references/investigation-agents.md`: prompts for the two
  read-only investigation agents (Paratext 9 source, Paratext 10 repos)
- `skills/prd-technical-review/scripts/extract_artifact.py`: pulls the PRD text out of a
  downloaded artifact (.html or .zip), and searches the design sketch
- `skills/prd-technical-review/scripts/calibrate_prs.py`: measures how long comparable merged
  PRs took (active days and shared days) to calibrate the size estimate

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
