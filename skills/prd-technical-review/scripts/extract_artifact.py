#!/usr/bin/env python3
"""Pull readable content out of a downloaded claude.ai artifact (PRD, shaping process, bet pitch).

Bet-pitch and shaping pages build their text in JavaScript, so the visible-text export (.md) is
nearly empty. The HTML download (or the .zip, which adds the design sketch) holds everything as
script data. This writes each inline <script> to its own file for reading, saves the visible text
to OUT_DIR/prd-text.txt, and for a .zip lists the design-sketch bundles that can be searched with
--grep.

Usage:
  python3 extract_artifact.py PATH.html|PATH.zip OUT_DIR [--grep TEXT ...]
"""
import argparse
import html.parser
import os
import re
import sys
import zipfile


class _TextParser(html.parser.HTMLParser):
    BLOCK = {"p", "div", "li", "h1", "h2", "h3", "h4", "h5", "tr", "br", "section", "summary",
             "details", "dt", "dd", "pre", "blockquote"}

    def __init__(self):
        super().__init__()
        self.out = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "svg"):
            self.skip += 1
        if tag in self.BLOCK:
            self.out.append("\n")
        if tag in ("td", "th"):
            self.out.append(" | ")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "svg"):
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)


def visible_text(page):
    parser = _TextParser()
    parser.feed(page)
    text = re.sub(r"[ \t]+", " ", "".join(parser.out))
    return re.sub(r"\n\s*\n+", "\n\n", text).strip()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path", help="downloaded artifact: .html or .zip")
    ap.add_argument("out_dir", help="directory to write the extracted scripts into (created if missing)")
    ap.add_argument("--grep", nargs="*", default=[],
                    help="for a .zip: print where these strings appear in the design-sketch bundles")
    ap.add_argument("--unzip", action="store_true",
                    help="for a .zip: also unpack it into OUT_DIR/site, for render_sketch.cjs")
    args = ap.parse_args()

    bundles = {}
    if args.path.lower().endswith(".zip"):
        with zipfile.ZipFile(args.path) as z:
            if args.unzip:
                site = os.path.join(args.out_dir, "site")
                root = os.path.realpath(site)
                for n in z.namelist():
                    # refuse entries that would land outside the target folder
                    if not os.path.realpath(os.path.join(site, n)).startswith(root + os.sep):
                        sys.exit(f"unsafe path in zip: {n}")
                z.extractall(site)
                print(f"unpacked to {site}")
            names = z.namelist()
            page_name = "index.html" if "index.html" in names else next(n for n in names if n.endswith(".html"))
            page = z.read(page_name).decode("utf-8", "replace")
            for n in names:
                if n.endswith(".js") and "/" in n:
                    bundles[n] = z.read(n).decode("utf-8", "replace")
    else:
        with open(args.path, encoding="utf-8") as f:
            page = f.read()

    os.makedirs(args.out_dir, exist_ok=True)
    scripts = re.findall(r"<script[^>]*>(.*?)</script>", page, re.S)
    for i, body in enumerate(scripts):
        target = os.path.join(args.out_dir, f"script-{i}.js")
        with open(target, "w", encoding="utf-8") as f:
            f.write(body)
        print(f"script {i}: {len(body):>8} chars -> {target}")
    text = visible_text(page)
    text_path = os.path.join(args.out_dir, "prd-text.txt")
    with open(text_path, "w", encoding="utf-8") as f:
        f.write(text + "\n")
    print(f"visible text: {text.count(chr(10)) + 1} lines -> {text_path}")

    if bundles:
        print("\n--- design-sketch bundles (largest first) ---")
        for n, body in sorted(bundles.items(), key=lambda kv: -len(kv[1]))[:8]:
            print(f"{len(body):>10}  {n}")
    for needle in args.grep:
        print(f"\n--- grep: {needle!r} ---")
        hits = 0
        for n, body in bundles.items():
            for m in re.finditer(re.escape(needle), body):
                start = max(0, m.start() - 200)
                print(f"{n}: ...{body[start:m.end() + 200]}...")
                hits += 1
                if hits >= 5:
                    break
        if not hits:
            print("(no matches)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
