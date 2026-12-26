#!/usr/bin/env python3
"""Turn the built site into one commit on the branch gh-pages. It never pushes.

Usage (from the repo root):

    ./venv/bin/python tools/build_site.py --check             build the whole site first, videos included
    ./venv/bin/python tools/publish_site.py                   then make the branch from /wintmp/analog_video/blog/site
    ./venv/bin/python tools/publish_site.py --site DIR --branch NAME

The folder is checked first, as `build_site.py --check` checks it, and a
folder with a problem is not published. The branch gets exactly the files of
the folder in a single commit with no history; publishing again replaces
that commit. The working tree and the branch being worked on are not
touched. Sending the branch to GitHub is left to a person:

    git push --force origin gh-pages

(--force because the branch is replaced each time, never added to.)
"""

from __future__ import annotations

import argparse
import datetime
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from sitegen import build, publish  # noqa: E402

DEFAULT_SITE = Path("/wintmp/analog_video/blog/site")


def author_names(repo: Path) -> list[str]:
    """The name and email in the repo's git settings: they must not appear in any page."""
    got = [subprocess.run(["git", "-C", str(repo), "config", key], capture_output=True, text=True).stdout.strip()
           for key in ("user.name", "user.email")]
    return [name for name in got if name]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--site", type=Path, default=DEFAULT_SITE, help="the built site")
    ap.add_argument("--branch", default="gh-pages", help="the branch that holds the site")
    ap.add_argument("--repo", type=Path, default=ROOT, help="the repo to make the branch in")
    args = ap.parse_args(argv)

    problems = build.check_output(args.site, author_names(args.repo) + build.private_names(args.repo), media=True)
    problems += [f"the file name of the recording {row} must appear in no page, and it cannot be read to look for it"
                 for row in build.private_unread(args.repo)]
    for problem in problems:
        print("PROBLEM:", problem)
    if problems:
        print(f"{len(problems)} problems; nothing was published")
        return 1
    try:
        commit = publish.publish(args.repo, args.site, branch=args.branch,
                                 message=f"The site, built {datetime.date.today().isoformat()}")
    except publish.PublishError as error:
        print("NOT PUBLISHED:", error)
        return 1
    found = publish.sizes(args.site)
    print(f"{args.branch} is now one commit ({commit[:7]}): {len(found)} files, {sum(found.values()) / 1e6:.0f} MB")
    print("Nothing was pushed. To send it:")
    print(f"    git push --force origin {args.branch}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
