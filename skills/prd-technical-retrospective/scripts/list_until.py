"""calibrate_prs.py `list`, cut off at a date — for blind sizing runs.

Usage (from the skill folder):
  python3 -I scripts/list_until.py UNTIL CACHE_DIR [calibrate_prs list options...]

Runs the prd-technical-review skill's calibrate_prs.py `list` and drops every PR merged after UNTIL
(YYYY-MM-DD), so a blind run never sees the titles of later PRs. It uses $CALIBRATE_PRS when set, else
the copy in the prd-technical-review skill installed beside this one
(`../../prd-technical-review/scripts/calibrate_prs.py` from this script). It filters the list only: the
blind agent must still `measure` only PRs merged on or before UNTIL.
"""

import os
import subprocess
import sys

if len(sys.argv) < 3:
    sys.exit(__doc__)
until, cache, rest = sys.argv[1], sys.argv[2], sys.argv[3:]
script = os.environ.get("CALIBRATE_PRS") or os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "prd-technical-review", "scripts", "calibrate_prs.py")
if not os.path.isfile(script):
    sys.exit(f"calibrate_prs.py not found at {script}; set CALIBRATE_PRS to its path.")
out = subprocess.run([sys.executable, "-I", script, "list", cache, *rest], capture_output=True, text=True).stdout
lines = out.splitlines()
if lines:
    header = lines[0].split("\t")
    col = header.index("merged") if "merged" in header else None
    print(lines[0])
    for line in lines[1:]:
        f = line.split("\t")
        if col is None or col >= len(f) or f[col] <= until:
            print(line)
