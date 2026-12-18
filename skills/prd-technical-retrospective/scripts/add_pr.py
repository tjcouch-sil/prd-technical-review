"""Add any PR's commits (merged, closed or open) to a calibrate_prs.py cache, without double counting.

Usage (from the skill folder):
  python3 -I scripts/add_pr.py CACHE_DIR repo#num [repo#num ...]
  repo is a short name (owner paranext: paranext-core, scripture-editors, ...) or owner/repo
  (eten-tech-foundation/scripture-editors for the editor repo before its move).

calibrate_prs.py `measure` caches merged PRs only. Use this for closed first attempts and stacked PRs, which
often hold a squashed PR's real commits. Stacked and rebased PRs repeat commits that are already cached, which
would inflate epic_days.py's split, so a commit is dropped when its SHA, or its (subject, author minute), is
already in another cached PR or earlier in the same call. A PR already in the cache is left as is.
"""

import glob
import json
import os
import subprocess
import sys


def key(c):
    return (c["commit"]["message"].split("\n")[0], (c["commit"]["author"]["date"] or "")[:16])


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    cache = sys.argv[1]
    seen = set()
    for f in glob.glob(os.path.join(cache, "commits-*.json")):
        try:
            for c in json.load(open(f)):
                seen.add(c.get("sha"))
                seen.add(key(c))
        except (json.JSONDecodeError, OSError, KeyError, TypeError):
            pass
    for tok in sys.argv[2:]:
        repo, num = tok.split("#")
        owner, repo = repo.split("/", 1) if "/" in repo else ("paranext", repo)
        out = os.path.join(cache, f"commits-{owner}_{repo}-{num}.json")
        if os.path.exists(out):
            print(f"{tok}: already cached, {len(json.load(open(out)))} commits")
            continue
        r = subprocess.run(["gh", "api", "--paginate", f"repos/{owner}/{repo}/pulls/{num}/commits?per_page=100"],
                           capture_output=True, text=True)
        if r.returncode:
            print(f"{tok}: ERROR {r.stderr.strip()[:200]}")
            continue
        items, dec, s, i = [], json.JSONDecoder(), r.stdout.strip(), 0
        while i < len(s):  # --paginate prints one JSON array per page
            o, i = dec.raw_decode(s, i)
            items += o
            while i < len(s) and s[i].isspace():
                i += 1
        keep = [c for c in items if c["sha"] not in seen and key(c) not in seen]
        for c in keep:
            seen.add(c["sha"])
            seen.add(key(c))
        with open(out, "w") as f:
            json.dump(keep, f)
        days = sorted({(c["commit"]["author"]["date"] or "")[:10] for c in keep})
        print(f"{tok}: {len(items)} commits, {len(items) - len(keep)} copies of cached commits dropped, "
              f"kept {len(keep)}; days {days[:3]}..{days[-3:]}")


if __name__ == "__main__":
    main()
