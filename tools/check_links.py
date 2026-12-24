#!/usr/bin/env python3
"""Fetch every outside link of the built site once, and write down what came back.

Usage (from the repo root):

    ./venv/bin/python tools/check_links.py                    check /wintmp/analog_video/blog/site
    ./venv/bin/python tools/check_links.py --site DIR         check a site built somewhere else
    ./venv/bin/python tools/check_links.py --record FILE      where to write the record (site/link_check.json)

Each address is asked for once, with a pause between two requests to the same
host. An address that gives no answer in 30 seconds is asked once more at the
end, with two minutes to answer. Exit status 1 if a link is broken or gives
no answer. A host that
refuses an automated client is listed as REFUSED and is not a failure: open
those by hand. Nothing is done to get round a refusal.
"""

from __future__ import annotations

import argparse
import datetime
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from sitegen import links  # noqa: E402

DEFAULT_SITE = Path("/wintmp/analog_video/blog/site")
WORDS = {"ok": "ok", "refused": "REFUSED", "broken": "BROKEN", "no answer": "NO ANSWER"}


def main(argv: list[str] | None = None, fetch: links.Fetch | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--site", type=Path, default=DEFAULT_SITE, help="the built site")
    ap.add_argument("--record", type=Path, default=ROOT / "site" / "link_check.json", help="where the record goes")
    args = ap.parse_args(argv)

    found = links.outside_links(args.site)
    print(f"{len(found)} outside addresses in {args.site}")
    record = links.check(found, fetch or links.polite_fetch(),
                         again=None if fetch else links.polite_fetch(pause=5, timeout=120))
    for entry in record:
        if entry["result"] != "ok":
            why = entry.get("status") or entry.get("note", "")
            print(f"{WORDS[entry['result']]} ({why}): {entry['url']}   on {', '.join(entry['pages'])}")
        elif "moved_to" in entry:
            print(f"moved: {entry['url']} -> {entry['moved_to']}")
    links.write_record(record, args.record, day=datetime.date.today().isoformat())
    counts = {}
    for entry in record:
        counts[entry["result"]] = counts.get(entry["result"], 0) + 1
    print(", ".join(f"{n} {WORDS[kind]}" for kind, n in sorted(counts.items())), "->", args.record)
    return 1 if links.failures(record) else 0


if __name__ == "__main__":
    sys.exit(main())
