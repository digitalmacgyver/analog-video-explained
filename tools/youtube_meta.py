#!/usr/bin/env python3
"""Write what goes to YouTube with each video: its title, its description, and notes for its end screen.

    ./venv/bin/python tools/youtube_meta.py                  # every video -> /wintmp/analog_video/blog/youtube/<video>/
    ./venv/bin/python tools/youtube_meta.py --video comb     # one video
    ./venv/bin/python tools/youtube_meta.py --out DIR        # somewhere else
    ./venv/bin/python tools/youtube_meta.py --print comb     # show one video's description and write nothing

For each video three files are written beside its card (viz/end_card.py):

    title.txt          the title to type in
    description.txt    the description to paste: the article's address, a chapter list, the series
    end_screen.txt     what to put where on YouTube's end screen, over the card

Everything is read from site/site.yml and the videos' timing files. A video's
YouTube id goes in site.yml once it is uploaded (`youtube:` on its page);
run this again then, and every description links the uploaded videos.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from sitegen import config, youtube      # noqa: E402

DEFAULT_OUT = "/wintmp/analog_video/blog/youtube"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--video", default="all", help="all (the default) or one video's id in site/site.yml")
    parser.add_argument("--out", default=DEFAULT_OUT, help=f"where the folders go (default {DEFAULT_OUT})")
    parser.add_argument("--print", dest="show", metavar="VIDEO", help="show one video's description; write nothing")
    args = parser.parse_args(argv)
    site = config.load_site(ROOT)
    videos = youtube.videos(site)
    known = [v.id for v in videos]
    for name in (args.show, None if args.video == "all" else args.video):
        if name and name not in known:
            print(f"error: no video is called {name!r}; the videos are {', '.join(known)}", file=sys.stderr)
            return 2
    if args.show:
        v = youtube.video(site, args.show)
        print(youtube.title(site, v) + "\n")
        print(youtube.description(site, videos, v, json.loads(v.timing.read_text(encoding="utf-8"))), end="")
        return 0
    for v in videos:
        if args.video in ("all", v.id):
            for path in youtube.write(site, videos, v, Path(args.out)):
                print(path)
    waiting = [v.id for v in videos if not v.youtube]
    if waiting:
        print(f"{len(waiting)} of {len(videos)} videos have no YouTube id in site/site.yml yet; "
              f"their links in the descriptions go to their articles", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
