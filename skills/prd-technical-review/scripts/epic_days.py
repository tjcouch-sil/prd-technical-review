#!/usr/bin/env python3
"""Measure a whole comparable feature (all its PRs) in effort days, from calibrate_prs.py's commit cache.

One PR's shared days (calibrate_prs.py) understate a feature when its author ran sibling PRs of the same
feature on the same days: the day is split among them, and each PR keeps only its fraction. This measures
the feature as a whole: it splits each author's commit day across every PR they committed to that day and
credits the feature with the share of that day's PRs that belong to it, so a day spent wholly on one
feature counts as one day. It counts commits by everyone who committed to the feature's PRs, not only
each PR's author.

Usage:
  python3 -I epic_days.py CACHE_DIR repo#num [repo#num ...] [--since YYYY-MM-DD] [--until YYYY-MM-DD]

Run `calibrate_prs.py measure CACHE_DIR <same PRs>` first: it fills the cache with every PR the authors
committed to in the window, which the split needs. Closed or open PRs (first attempts, stacked PRs) can
be added with the prd-technical-retrospective skill's `add_pr.py`. `repo` is the short name
(paranext-core, ...).

Prints, per author, the feature's commit days (distinct days with a commit to one of its PRs) and its
share-days (the split), then totals. Size from the TOTAL share-days, whoever builds the new work: commit
days count a whole day for any day with a commit, so they overstate a feature built alongside other work.

Known limits: a PR squashed to one commit, or branch history outside the PR, is undercounted. Every
cached PR counts in the denominator, merge commits and giant branch-merge PRs included, so keep those out
of the cache or the split is diluted. Cache files are keyed by repo name only, so the old
eten-tech-foundation/scripture-editors and paranext/scripture-editors share `scripture-editors#N`; check
their numbers don't collide before mixing old editor PRs.
"""

import argparse
import collections
import glob
import json
import os
import re


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cache")
    ap.add_argument("prs", nargs="+")
    ap.add_argument("--since", default="0000-00-00")
    ap.add_argument("--until", default="9999-99-99")
    a = ap.parse_args()
    epic = {p.strip() for p in a.prs}
    days = collections.defaultdict(lambda: collections.defaultdict(set))  # author -> day -> PR keys
    for f in glob.glob(os.path.join(a.cache, "commits-*.json")):
        m = re.match(r"commits-[^_]+_(.+)-(\d+)\.json$", os.path.basename(f))
        if not m:
            continue
        key = f"{m.group(1)}#{m.group(2)}"
        try:
            commits = json.load(open(f))
        except (json.JSONDecodeError, OSError):
            continue
        for c in commits if isinstance(commits, list) else []:
            author = (c.get("author") or {}).get("login") or (c.get("commit", {}).get("author") or {}).get("name")
            date = ((c.get("commit") or {}).get("author") or {}).get("date", "")[:10]
            if author and a.since <= date <= a.until:
                days[author][date].add(key)
    tot_days = tot_share = 0.0
    print("author\tepicCommitDays\tepicShareDays\tfirst\tlast")
    for author, per_day in sorted(days.items()):
        epic_days = {d: ps for d, ps in per_day.items() if ps & epic}
        if not epic_days:
            continue
        share = sum(len(ps & epic) / len(ps) for ps in epic_days.values())
        tot_days += len(epic_days)
        tot_share += share
        print(f"{author}\t{len(epic_days)}\t{share:.1f}\t{min(epic_days)}\t{max(epic_days)}")
    print(f"TOTAL\t{tot_days:.0f}\t{tot_share:.1f}")


if __name__ == "__main__":
    main()
