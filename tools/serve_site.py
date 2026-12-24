#!/usr/bin/env python3
"""Serve the built site on this machine, to look at it in a browser before it is published.

Usage (from the repo root):

    ./venv/bin/python tools/serve_site.py                     http://127.0.0.1:8765/ from /wintmp/analog_video/blog/site
    ./venv/bin/python tools/serve_site.py --site DIR --port N

The pages also open straight from the folder (index.html). Use this to try
the videos as GitHub Pages will serve them: it answers a browser's request
for part of a file, which `python -m http.server` does not, and without
that the act buttons cannot jump to their place. It listens on 127.0.0.1
only. Stop it with Ctrl-C.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from sitegen import preview  # noqa: E402

DEFAULT_SITE = Path("/wintmp/analog_video/blog/site")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--site", type=Path, default=DEFAULT_SITE, help="the built site")
    ap.add_argument("--port", type=int, default=8765)
    args = ap.parse_args(argv)
    if not (args.site / "index.html").is_file():
        print(f"{args.site} has no index.html: build the site first (tools/build_site.py)")
        return 1
    httpd = preview.server(args.site, args.port)
    print(f"http://{preview.HOST}:{httpd.server_address[1]}/  (Ctrl-C to stop)", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
