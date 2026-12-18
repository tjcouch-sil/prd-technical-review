#!/usr/bin/env python3
"""Measure how long comparable merged pull requests took, to calibrate a PRD's size estimate.

Squash-merged PRs keep their commits on GitHub after the branch is deleted, so their history can
still be read through the API. Two effort measures come out per PR:

  active days  days the PR's author committed to it. An upper bound: a developer who runs several
               PRs at once counts the same day for each.
  shared days  each of the author's commit days split evenly across every PR they committed to
               that day. Closer to real effort for people who run several PRs at once; it
               undercounts a big PR worked alongside small ones.

Real effort for a PR lies between the two. Lines are split into src / test / story / docs / l10n /
gen so product code can be told apart from tests and generated files.

Needs an authenticated `gh` CLI. Commits are cached in CACHE_DIR, so later runs are fast.

Usage:
  python3 calibrate_prs.py list    CACHE_DIR [--since YYYY-MM-DD] [--repos A,B] [--min-lines N] [--grep TEXT]
  python3 calibrate_prs.py measure CACHE_DIR repo#num [repo#num ...] [--since ...] [--repos A,B]
  python3 calibrate_prs.py authors CACHE_DIR [--since ...] [--repos A,B]

Options may come before or after the positional arguments. --repos takes a comma-separated list
(or repeat the flag); a name without an owner, such as paranext-core, means paranext/paranext-core.

`repo` in repo#num is the short name (paranext-core, paratext-10-studio, ...). `list` finds
candidates; `measure` gives both effort measures for the ones you pick; `authors` shows who runs
several PRs at once (PRs per commit day).
"""
import argparse
import collections
import concurrent.futures
import datetime
import json
import os
import re
import subprocess
import sys
import time

DEFAULT_REPOS = ["paranext/paranext-core", "paranext/paratext-bible-internal-extensions",
                 "paranext/paratext-10-studio", "paranext/paratext-bible-extensions"]
# PRs that copy or merge other PRs' commits would double count commit days.
SKIP_TITLES = re.compile(r"release-prep|ai/main|Sync ai|Merge .* (back )?(in)?to|Relicense", re.I)
MAX_COMMITS = 150


def gh_json(args, attempts=4):
    # GitHub's API fails large queries now and then; retry before giving up.
    for attempt in range(attempts):
        run = subprocess.run(["gh", *args], capture_output=True, text=True)
        if run.returncode == 0:
            break
        if attempt == attempts - 1:
            sys.exit(f"gh {' '.join(args)} failed:\n{run.stderr.strip()}")
        time.sleep(2 ** attempt * 3)
    out = run.stdout
    # --paginate prints one JSON array per page back to back
    items, dec, i = [], json.JSONDecoder(), 0
    out = out.strip()
    while i < len(out):
        while i < len(out) and out[i].isspace():
            i += 1
        if i >= len(out):
            break
        obj, i = dec.raw_decode(out, i)
        items.extend(obj if isinstance(obj, list) else [obj])
    return items


def write_json(path, data):
    """Write atomically, so another agent sharing the cache never reads a half-written file."""
    tmp = f"{path}.{os.getpid()}.tmp"
    with open(tmp, "w") as f:
        json.dump(data, f)
    os.replace(tmp, path)


def merged_prs(cache, repo, since):
    path = os.path.join(cache, f"prs-{repo.replace('/', '_')}-{since}.json")
    if not os.path.exists(path):
        prs = gh_json(["pr", "list", "-R", repo, "--state", "merged", "--search", f"merged:>={since}",
                       "--limit", "2000", "--json",
                       "number,title,author,createdAt,mergedAt,additions,deletions,changedFiles"])
        write_json(path, prs)
    with open(path) as f:
        return json.load(f)


def cached(cache, kind, repo, number):
    path = os.path.join(cache, f"{kind}-{repo.replace('/', '_')}-{number}.json")
    if not os.path.exists(path):
        data = gh_json(["api", "--paginate", f"repos/{repo}/pulls/{number}/{kind}?per_page=100"])
        write_json(path, data)
    with open(path) as f:
        return json.load(f)


def category(filename):
    f = filename.lower()
    if re.search(r"(\.test\.|\.spec\.|tests?/|__tests__|__test-fixtures__|e2e-tests/|\.tests/)", f):
        return "test"
    if ".stories." in f:
        return "story"
    if f.endswith((".md", ".mdx")) or f.startswith((".context/", ".claude/", "docs/")):
        return "docs"
    if "package-lock" in f or "papi.d.ts" in f or "/dist/" in f or f.endswith(".snap") or "openrpc" in f:
        return "gen"
    if "localizedstrings" in f:
        return "l10n"
    return "src"


def load_all(cache, repos, since):
    """All merged PRs in the window with their author's commit days (fetched in parallel)."""
    meta = {}
    for repo in repos:
        for pr in merged_prs(cache, repo, since):
            meta[(repo, pr["number"])] = pr
    keys = [k for k, pr in meta.items() if not SKIP_TITLES.search(pr["title"])]
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        commits = dict(zip(keys, pool.map(lambda k: cached(cache, "commits", *k), keys)))
    days = {}
    for k, cs in commits.items():
        if len(cs) > MAX_COMMITS:
            continue
        author = meta[k]["author"]["login"]
        ds = set()
        for c in cs:
            if c["commit"]["message"].startswith("Merge ") or len(c.get("parents", [])) > 1:
                continue
            login = (c.get("author") or {}).get("login")
            if login and login != author:
                continue
            ds.add(c["commit"]["author"]["date"][:10])
        days[k] = (author, ds)
    per_author_day = collections.defaultdict(set)
    for k, (author, ds) in days.items():
        for d in ds:
            per_author_day[(author, d)].add(k)
    return meta, days, per_author_day


def resolve(token, repos):
    name, _, num = token.partition("#")
    matches = [r for r in repos if r.split("/")[1] == name or r == name]
    if not matches or not num.isdigit():
        sys.exit(f"can't resolve {token!r}; use repo#number with a repo from --repos")
    return matches[0], int(num)


def repo_list(value):
    # "paranext-core,paratext-10-studio" -> ["paranext/paranext-core", "paranext/paratext-10-studio"]
    return [r if "/" in r else f"paranext/{r}" for r in (x.strip() for x in value.split(",")) if r]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["list", "measure", "authors"])
    ap.add_argument("cache_dir")
    ap.add_argument("prs", nargs="*", help="for measure: repo#number ...")
    default_since = (datetime.date.today() - datetime.timedelta(days=213)).isoformat()
    ap.add_argument("--since", default=default_since, help="merged on or after (default: about 7 months ago)")
    # One comma-separated value per flag, so a list of repos can't swallow the positional arguments.
    ap.add_argument("--repos", type=repo_list, action="extend", default=None,
                    help="comma-separated repos (default: the four Paratext 10 repos)")
    ap.add_argument("--min-lines", type=int, default=1500, help="for list: minimum additions+deletions")
    ap.add_argument("--grep", default=None, help="for list: only titles matching this regex")
    args = ap.parse_intermixed_args()
    args.repos = args.repos or DEFAULT_REPOS
    os.makedirs(args.cache_dir, exist_ok=True)

    if args.command == "list":
        rows = []
        for repo in args.repos:
            for pr in merged_prs(args.cache_dir, repo, args.since):
                size = pr["additions"] + pr["deletions"]
                if size < args.min_lines or SKIP_TITLES.search(pr["title"]):
                    continue
                if args.grep and not re.search(args.grep, pr["title"], re.I):
                    continue
                rows.append((size, f"{repo.split('/')[1]}#{pr['number']}", pr["author"]["login"],
                             pr["createdAt"][:10], pr["mergedAt"][:10], pr["changedFiles"], pr["title"][:90]))
        print("lines\tPR\tauthor\tcreated\tmerged\tfiles\ttitle")
        for r in sorted(rows):
            print("\t".join(map(str, r)))
        print("\nLine counts include tests, docs and generated files; `measure` splits them out.")
        return 0

    meta, days, per_author_day = load_all(args.cache_dir, args.repos, args.since)

    if args.command == "authors":
        by = collections.defaultdict(lambda: [0, set()])
        for (author, ds) in days.values():
            by[author][0] += 1
            by[author][1] |= ds
        print("author\tPRs\tcommitDays\tPRsPerCommitDay")
        for author, (n, ds) in sorted(by.items(), key=lambda kv: -kv[1][0]):
            print(f"{author}\t{n}\t{len(ds)}\t{n / max(1, len(ds)):.2f}")
        print("\nAbove ~1 PR per commit day, an author's active days overstate effort; use shared days.")
        return 0

    print("PR\tauthor\tactiveDays\tsharedDays\tcalendarDays\tsrc\ttest\tstory\tdocs\tl10n\tgen\ttitle")
    for token in args.prs:
        key = resolve(token, args.repos)
        pr = meta.get(key)
        if pr is None:
            print(f"{token}\t(not merged in the window)")
            continue
        author, ds = days.get(key, (pr["author"]["login"], set()))
        shared = sum(1 / len(per_author_day[(author, d)]) for d in ds)
        lines = collections.Counter()
        for f in cached(args.cache_dir, "files", *key):
            lines[category(f["filename"])] += f["additions"] + f["deletions"]
        first = min(ds) if ds else pr["createdAt"][:10]
        calendar = (datetime.date.fromisoformat(pr["mergedAt"][:10]) - datetime.date.fromisoformat(first)).days
        print("\t".join(map(str, [token, author, len(ds), f"{shared:.1f}", calendar,
                                  *(lines[c] for c in ("src", "test", "story", "docs", "l10n", "gen")),
                                  pr["title"][:70]])))
    print("\nA patch repo (paratext-10-studio) shows its changes as one patch file; its line counts are"
          " patch lines, not code lines.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
