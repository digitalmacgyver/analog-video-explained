#!/usr/bin/env python3
"""Build the article website "Analog video from the ground up".

Usage (from the repo root):

    ./venv/bin/python tools/build_site.py                 build to /wintmp/analog_video/blog/site
    ./venv/bin/python tools/build_site.py --out DIR       build somewhere else
    ./venv/bin/python tools/build_site.py --no-media      pages and pictures only (no videos; quick)
    ./venv/bin/python tools/build_site.py --todo          list what is still open: missing addresses,
                                                          YouTube ids, planned and draft pages
    ./venv/bin/python tools/build_site.py --check         build, then check every link, anchor, picture
                                                          and video, and that nothing private is in a page

The pages come from the Markdown named in site/site.yml (the nine explainers
in blogs/<topic>/article.md, the evaluation in blogs/evaluation/, the
reference pages in blogs/reference/). Sources are in site/sources/. The
result is plain files with relative links: open index.html in a browser.
What an article may write beyond Markdown is described at the top of
tools/sitegen/render.py and tools/sitegen/evaldata.py.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from sitegen import build  # noqa: E402

DEFAULT_OUT = Path("/wintmp/analog_video/blog/site")


def author_names() -> list[str]:
    """The name and email in this repo's git settings: they must not appear in any page."""
    names = []
    for key in ("user.name", "user.email"):
        got = subprocess.run(["git", "-C", str(ROOT), "config", key], capture_output=True, text=True).stdout.strip()
        if got:
            names.append(got)
    return names


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT, help="the folder to build into")
    ap.add_argument("--no-media", action="store_true", help="leave the videos and poster frames out")
    ap.add_argument("--todo", action="store_true", help="list what is still open, and build nothing else")
    ap.add_argument("--check", action="store_true", help="check the built site; exit 1 if anything is wrong")
    args = ap.parse_args(argv)

    if args.todo:
        with tempfile.TemporaryDirectory() as scratch:       # the list comes from building; keep nothing of it
            report = build.build(ROOT, Path(scratch), media=False)
        print(f"{len(report.todos)} things still open:")
        for todo in report.todos:
            print("  -", todo)
        return 0
    report = build.build(ROOT, args.out, media=not args.no_media)
    print(f"{len(report.pages)} pages, {report.copied} files copied or made -> {args.out}")
    if report.todos:
        print(f"{len(report.todos)} things still open (see --todo)")
    if args.check:
        problems = build.check_output(args.out, author_names() + build.private_names(ROOT),
                                      media=not args.no_media, drafts=report.drafts)
        for problem in problems:
            print("PROBLEM:", problem)
        print(f"{len(problems)} problems")
        return 1 if problems else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
