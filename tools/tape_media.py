#!/usr/bin/env python
"""Make the videos and stills of the comparisons on real tapes.

    --tape NAME names the tape: `clip04` (the home tape; the default) or `twister` (the commercial tape,
    whose clips are the whole picture). Every option below works on that tape.

    ./venv/bin/python tools/tape_media.py            every recording that is switched on and has no clip yet
    ./venv/bin/python tools/tape_media.py --force    all of them again
    ./venv/bin/python tools/tape_media.py --only ID  one or more, by the id in the first column of --list
    ./venv/bin/python tools/tape_media.py --list     every recording, whether it is used, and how its name is read
    ./venv/bin/python tools/tape_media.py --scan     rows for files in the folder that the matrix does not have
    ./venv/bin/python tools/tape_media.py --clipping copy the clipping figures out of the owner's reports on the
                                                     captures as they were made, with the levels: no file
                                                     name or folder is copied
    ./venv/bin/python tools/tape_media.py --sheet ID a picture of one recording's left columns through the whole
                                                     scene, to see what is in view and when (for `shown`)

Which recordings are used is set in site/data/tape_clip04/recordings.yml
(`use: yes` or `use: no` on each row). Each used recording is matched to one
reference recording by its pictures, all are cut to the same stretch of the
scene, and each becomes a small video of its left edge (64 columns, six times
as wide, a quarter of the speed) and a still of the same picture.

The clips go to blogs/tape_comparison/media/edge/ (a link to the share), and
what was made is recorded in site/data/tape_clip04/media.json, which the site
is built from.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from sitegen import tape, tape_media, tapepages  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--tape", default="clip04", metavar="NAME",
                        help="which tape: the folder site/data/tape_NAME (default clip04, the home tape)")
    parser.add_argument("--list", action="store_true", help="print every recording and stop")
    parser.add_argument("--scan", action="store_true", help="print rows for files the matrix does not have, and stop")
    parser.add_argument("--clipping", action="store_true",
                        help="write the tape's clipping.json from the reports on the raw captures, and stop")
    parser.add_argument("--sheet", nargs="+", metavar="ID",
                        help="draw these recordings' left columns through the whole scene, and stop")
    parser.add_argument("--only", nargs="+", metavar="ID", help="make these recordings only")
    parser.add_argument("--force", action="store_true", help="make clips again even if they exist")
    parser.add_argument("--jobs", type=int, default=2, help="clips made at once (default 2)")
    parser.add_argument("--crf", type=int, default=None,
                        help=f"how hard the video is compressed; lower is bigger and closer (default {tape_media.CRF} "
                             f"for edge clips, {tape_media.WHOLE_CRF} for whole pictures)")
    args = parser.parse_args(argv)

    data = Path("site") / "data" / f"tape_{args.tape}"
    if not (ROOT / data / "recordings.yml").is_file():
        print(f"there is no tape called {args.tape}: {data}/recordings.yml does not exist", file=sys.stderr)
        return 2
    matrix = tape.Matrix.load(ROOT, data)
    if args.list:
        for row in matrix.rows:
            words = "(found by a pattern; its name is not written down)" if row.pattern else matrix.label(row)
            print(f"{'yes' if row.use else 'no ':3}  {row.id:48}  {words}" + (f"  [{row.why}]" if not row.use else ""))
        print(f"{len(matrix.used)} of {len(matrix.rows)} recordings are used")
        return 0
    if args.scan:
        rows = tape_media.scan(ROOT, data)
        print("\n".join(rows) if rows else "The matrix has a row for every file in the folder.")
        if matrix.moves:
            print("This looks only in the folders the matrix names. The recordings are under "
                  f"{Path(matrix.scene['moved']).parent} now, and a new one there is not found this way.")
        return 0
    if args.sheet and tape_media.kind_of(matrix) != "edge":
        print("--sheet is for the home tape", file=sys.stderr)
        return 2
    if args.clipping:
        import json
        spec = matrix.raw.get("clipping")
        if not spec:
            print(f"{data / 'recordings.yml'} names no reports (`clipping:`)", file=sys.stderr)
            return 2
        target = ROOT / data / "clipping.json"
        if isinstance(spec["reports"], dict):               # a report for each set of the recordings
            figures = tapepages.clipping_from_originals(matrix)
            pile = lambda found: "none" if not found else f"{found['share']:.2f}% on code {found['code']}"
            for name, clips in figures["sets"].items():
                print(f"{name}: {figures['frames']} frames, {figures['samples']:,} samples in each")
                for c in clips:
                    print(f"  {c['recording']:44}  black {pile(c['black']):24}  white {pile(c['white']):24}  "
                          f"levels {c['levels']['dark']:.0f} {c['levels']['middle']:.0f} {c['levels']['bright']:.0f}")
        else:                                               # a report for each stretch of the scene
            if Path(spec["reports"]).is_dir():
                figures = tapepages.clipping_from_reports(Path(spec["reports"]), matrix)
            else:                                           # not on the share since 2026-12-25
                figures = tapepages.clipping_kept(json.loads(target.read_text(encoding="utf-8")) if target.is_file() else {})
                print(f"{spec['reports']} is not there: the figures of the later round stay as they were copied")
            if spec.get("captures"):                        # and one table of the captures of the earlier round
                figures["captures"] = tapepages.clipping_from_table(matrix)
                counted = figures["captures"]
                print(f"{len(counted['clips'])} recordings and {len(counted['repeats'])} further takes, "
                      f"{counted['frames']} frames of each, {counted['samples']:,} samples in a frame")
            for window in figures["windows"]:
                print(f"seconds {window['seconds'][0]} to {window['seconds'][1]}: "
                      + "; ".join(f"{c['recording']} black {c['black']:.0f} white {c['white']:.0f}" for c in window["clips"]))
        target.write_text(json.dumps(figures, indent=1) + "\n", encoding="utf-8")
        print(f"written to {target.relative_to(ROOT)}")
        return 0
    if not (ROOT / tape_media.MEDIA).is_dir():
        print(f"{tape_media.MEDIA} does not exist. It is a link to the folder on the share that the clips go to;\n"
              f"make the folder and the link first.", file=sys.stderr)
        return 2
    unknown = [name for name in (args.only or []) + (args.sheet or []) if name not in {row.id for row in matrix.used}]
    if unknown:
        print("not a recording that is used: " + ", ".join(unknown), file=sys.stderr)
        return 2
    if args.sheet:
        for name in args.sheet:
            print(f"  {tape_media.sheet(ROOT, name)}")
        return 0
    made = tape_media.make(ROOT, only=args.only, force=args.force, jobs=args.jobs, crf=args.crf, data=data)
    total = sum(clip.get("bytes", 0) for clip in made["clips"].values())
    print(f"{len(made['clips'])} recordings, {made['frames']} pictures each from picture {made['first']} of the "
          f"reference, {made['seconds']} s as shown; {total / 1e6:.1f} MB of video in all")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
