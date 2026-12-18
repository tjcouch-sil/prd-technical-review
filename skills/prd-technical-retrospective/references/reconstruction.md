# Reconstructing delivery and the cost of all must-haves

This is also the brief for a reconstruction agent: hand it this file, the bet's inputs and its output path.

**Rules.** Read-only on every repo, on GitHub and on Jira: no edits, checkouts, comments, transitions. Write
only the retrospective's `work/` files. Never quote credentials. Paths below are relative to the
prd-technical-retrospective skill's folder (`../prd-technical-review/` is the review skill beside it); hand
the agent that folder's absolute path, and `<review-notes>` and `<repos>` as absolute paths.

## Sources

- **Jira** (Atlassian MCP; cloudId `paratextstudio.atlassian.net`; load with ToolSearch
  `select:mcp__atlassian__searchJiraIssuesUsingJql,mcp__atlassian__getJiraIssue`). Use view `evidence` with
  fields `summary, status, created, resolutiondate, assignee, parent, customfield_10020` (Sprint). Query per epic
  (`parent = KEY`) and request only those fields; results get large.
- **PR index first.** With `INDEX=<review-notes>/sizing-calibration/pr-index`,
  `python3 -I scripts/search_prs.py --index "$INDEX" 'PT-4575\b' 'zoom'` searches titles, bodies and branch
  names of every PR in every repo, closed ones and the old eten scripture-editors included. If the index is
  missing or older than the build's end, rebuild it: `python3 -I scripts/search_prs.py --index "$INDEX" --build`.
  Never fall back to GitHub search or cached PR lists: they are rate-limited and miss body-only mentions and
  closed PRs. Use `gh pr view` for detail.
- **GitHub** (`gh`, org paranext: paranext-core, paratext-10-studio, paratext-bible-internal-extensions,
  paratext-bible-extensions, scripture-editors; before 2026-09-11 the editor lived in
  eten-tech-foundation/scripture-editors). Local checkouts are under `<repos>/`.
- **The code** on `origin/<default>` (fetched today), to check whether an open ticket is still real.

## 1. Attribution

1. **Find every epic.** The bet's Jira item or PRD may name it; otherwise search Jira (summary text, the PRD's
   own ticket links) and the PR index. A bet is often split: a must-have epic, a nice-to-have sibling, a
   "follow-up work" sibling, sometimes a second follow-up epic found later. List every child (`parent = KEY`)
   with created/resolved dates, sprint and status.
2. **Mark children created after the build started** (scope added mid-build), and classify each: a must-have
   defect or gap (counts toward must-haves) or new scope (nice-to-have, unasked polish).
3. **Map PRs to children** through ticket keys in PR titles, bodies and branch names (`search_prs.py` per
   child key and per epic key). **Check the Jira parent of every key you rely on.** A PR whose only keys
   belong to another parent, or to no parent, belongs to other work unless its content says otherwise.
   Keyword hits are candidates only.
4. **Catch what keys miss.** Then sweep three more sources, tagging each find `keyword-grep` or `judgment`:
   - closed first attempts and stacked PRs (`search_prs.py` lists closed PRs too);
   - unkeyed PRs by the builders inside the build window (list every PR each builder opened then);
   - **parentless must-have defect fixes** filed after the build: search the feature's keywords from the build
     end to today, and read each hit's ticket.
5. **Classify each PR:** must-have / in-build fix of a must-have / must-have delivered later / nice-to-have /
   follow-up in a sibling epic / other. Map each PRD must-have to its PRs.
6. **Assign each PR to exactly one bet.** Jira's parent decides. Keep a "counted elsewhere" list, and check the
   calibration table's other bets for the same PRs before summing.

## 2. Effort

- **Unit: epic share-days.** First fill the cache:
  `python3 -I ../prd-technical-review/scripts/calibrate_prs.py measure <CACHE> <repo#num ...> --since <start-7d> --repos <every repo they worked in>`
  (retry on HTTP 502). Add closed or open PRs with `python3 -I scripts/add_pr.py <CACHE> <repo#num ...>`.
  Then `python3 -I ../prd-technical-review/scripts/epic_days.py <CACHE> <same PRs> --since <start-7d> --until <end+7d>`.
  Run it once per group: must-haves, in-build fixes, later must-haves, nice-to-haves, follow-ups.
- Per-PR shared days from `measure` are **not** the number to compare: they understate a bet when one person
  commits to several of its PRs on one day.
- **Flag undercounts:** PRs squashed to one commit (look for the closed stacked PRs that hold the real
  commits), authors who run many PRs at once (their share is spread thin), work in a long-lived branch outside
  PRs (read its local `git log`), spikes and planning with no commits (estimate them separately, labelled).
- **Exclude double counts:** giant branch-merge and release-prep PRs, rebased copies (add_pr drops these).
- Review time is not counted. Record the review rounds and inline comments on the biggest 2–4 PRs
  (`gh api repos/<owner>/<repo>/pulls/N/reviews`, `.../comments`) as a driver, not as effort.

## 3. Timeline

First PR (build start: the earliest first commit) → must-haves done → last follow-up; sprints used; calendar
weeks against the cycle. Note who actually committed and how many days a week each averaged.

## 4. Cost of all must-haves

Missing a must-have is a failure even on budget, so the actual is:

> **cost of all must-haves = measured must-have effort + must-haves delivered later (measured)
> + must-haves never or only partly shipped (ESTIMATED, flagged)**

- **Per must-have**, a row: must-have (quoted) | status (shipped in epic / shipped later / partly / never) |
  evidence (PR, ticket, or `file:line` on `origin/<default>`).
- **"Shipped later"** usually lands outside the epic, under another epic or no parent. Measure it with
  `epic_days.py` over its own window.
- **Check open tickets in code before estimating.** Many Triage tickets are stale: already fixed on main.
- **Estimate what remains** as likely and range with a one-line basis (a measured comparable) and a class:
  additive, or changes existing core behaviour (sync/S-R, startup/shutdown, the shell/dock, the editor model
  and data fidelity, enforcement, clipboard, the closed patch). Core-class remains have historically run 2–4×
  a first guess; carry that in the range, not in the likely. Say when the estimate dominates the actual.
- **Not counted:** nice-to-haves, no-gos, "should" lines, parity the PRD says isn't expected, and must-haves
  the PO explicitly agreed to cut (record the cut and its estimate separately; it's a cut, not a miss).
- **The PRD version matters.** Use the must-haves of the version the review sized (the last round's `prd/`
  copy before the build). If the PRD changed after that, list the changes and price them separately as scope
  drift.

## Report (write to `work/delivery.md`; return a summary under ~600 words)

- PRD: title, version and date used, appetite as written, implementation owner, must-haves / nice-to-haves /
  no-gos.
- Epics and children: key | summary | created | resolved | sprint | added mid-build? | class.
- PRs per group, each tagged `keyword-grep` or `judgment`; dismissed candidates with the reason.
- Timeline and builders.
- Effort table: author | must-have share-days | in-build fixes | later | NTH | follow-up; totals.
- Must-have table and the cost of all must-haves (likely, range), with every ESTIMATED figure flagged.
- What drove effort: rabbit holes, review rounds, rework and reversals, cross-repo publishing, external data,
  defects found in testing, scope growth. Class of the hardest parts.
- Double counts with other bets, and confidence in the attribution.
