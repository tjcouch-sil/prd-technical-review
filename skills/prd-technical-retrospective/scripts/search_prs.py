"""Search a local index of every PR (open, closed, merged) instead of GitHub's rate-limited search API.

Usage (from the skill folder):
  python3 -I scripts/search_prs.py --index DIR REGEX [REGEX ...]
      Case-insensitive; matches title, body or head branch. Prints repo#num, state, created, merged/closed,
      author and title for every PR that matches any pattern.
  python3 -I scripts/search_prs.py --index DIR --build [owner/repo ...]
      (Re)builds the index with `gh pr list --state all` (one JSON file per repo; default: every Paratext 10
      repo plus the old eten-tech-foundation/scripture-editors). Rebuild when the index predates the end
      of the build you are reconstructing.

The index lives in DIR, or in $PR_INDEX when --index is not given. Keep it outside the plugin, which is
replaced on every update: the default layout is <review-notes>/sizing-calibration/pr-index.
"""

import argparse
import glob
import json
import os
import re
import subprocess
import sys

REPOS = [
    "paranext/paranext-core",
    "paranext/paratext-10-studio",
    "paranext/paratext-bible-internal-extensions",
    "paranext/paratext-bible-extensions",
    "paranext/scripture-editors",
    "paranext/paratext-assistant",
    "paranext/paratext-assistant-server",
    "eten-tech-foundation/scripture-editors",
]
FIELDS = "number,title,body,author,createdAt,mergedAt,closedAt,state,baseRefName,headRefName"


def build(index, repos):
    os.makedirs(index, exist_ok=True)
    for repo in repos or REPOS:
        out = os.path.join(index, repo.replace("/", "_", 1) + ".json")
        r = subprocess.run(["gh", "pr", "list", "-R", repo, "--state", "all", "--limit", "10000", "--json", FIELDS],
                           capture_output=True, text=True)
        if r.returncode:
            print(f"{repo}: ERROR {r.stderr.strip()[:200]}", file=sys.stderr)
            continue
        with open(out, "w") as f:
            f.write(r.stdout)
        print(f"{repo}: {len(json.loads(r.stdout))} PRs -> {out}")


def search(index, patterns):
    pats = [re.compile(p, re.I) for p in patterns]
    files = sorted(glob.glob(os.path.join(index, "*.json")))
    if not files:
        sys.exit(f"No index in {index}; build it with --build.")
    for f in files:
        repo = os.path.basename(f)[:-5].replace("_", "/", 1)
        for p in json.load(open(f)):
            text = f"{p.get('title') or ''}\n{p.get('body') or ''}\n{p.get('headRefName') or ''}"
            if any(r.search(text) for r in pats):
                end = (p.get("mergedAt") or p.get("closedAt") or "")[:10]
                who = (p.get("author") or {}).get("login", "")
                print(f"{repo}#{p['number']}\t{p['state']}\t{p['createdAt'][:10]}\t{end}\t{who}\t{p['title'][:90]}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--index", default=os.environ.get("PR_INDEX"), help="index folder (default: $PR_INDEX)")
    ap.add_argument("--build", action="store_true")
    ap.add_argument("args", nargs="*", help="regexes to search, or owner/repo names with --build")
    a = ap.parse_args()
    if (a.build or a.args) and not a.index:
        ap.error("pass --index DIR (for example <review-notes>/sizing-calibration/pr-index) or set PR_INDEX")
    if a.build:
        build(a.index, a.args)
    elif a.args:
        search(a.index, a.args)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
