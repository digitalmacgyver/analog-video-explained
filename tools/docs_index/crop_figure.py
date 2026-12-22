#!/usr/bin/env python3
"""Crop one figure out of a reference document page into the index.

Renders the page at high resolution, cuts out the box you name, and saves

    <index>/docs/<slug>/figures/p<page>_<name>.png
    <index>/docs/<slug>/figures/p<page>_<name>.json   (caption + what it shows)

One JSON sidecar per figure means several workers can add figures to the same
document without colliding. `build_index.py` later gathers the sidecars.

USAGE
    ./venv/bin/python tools/docs_index/crop_figure.py SLUG PAGE X0 Y0 X1 Y1 NAME \
        --caption "Figure 7 - Vertical blanking interval" \
        --shows "Line numbering and pulse layout of both fields' vertical intervals" \
        --topics vertical_interval,cvbs_line

    X0 Y0 X1 Y1 are fractions of the page (0-1), origin at the top-left corner:
    0 0 1 1 is the whole page; 0 0.5 1 1 is the bottom half. Leave a small
    margin around the figure and include its caption. Always open the PNG this
    prints and check nothing is clipped.

Needs pdftoppm (poppler) and Pillow (in the project venv).
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

DEFAULT_DOCS = Path("/wintmp/analog_video/docs")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug")
    ap.add_argument("page", type=int, help="PDF page number, 1-based (as in pages/p###.txt)")
    ap.add_argument("x0", type=float)
    ap.add_argument("y0", type=float)
    ap.add_argument("x1", type=float)
    ap.add_argument("y1", type=float)
    ap.add_argument("name", help="short snake_case name, e.g. hblank_timing")
    ap.add_argument("--caption", required=True, help="the figure's own caption, verbatim")
    ap.add_argument("--shows", required=True, help="one sentence: what a reader learns from it")
    ap.add_argument("--topics", default="", help="comma-separated topic tags")
    ap.add_argument("--dpi", type=int, default=200)
    ap.add_argument("--docs", type=Path, default=DEFAULT_DOCS)
    ap.add_argument("--index", type=Path, default=None)
    args = ap.parse_args(argv)

    for v in (args.x0, args.y0, args.x1, args.y1):
        if not 0.0 <= v <= 1.0:
            ap.error("box coordinates are fractions of the page and must be within 0-1")
    if args.x1 <= args.x0 or args.y1 <= args.y0:
        ap.error("need X1 > X0 and Y1 > Y0")
    if not re.fullmatch(r"[a-z0-9_]+", args.name):
        ap.error("NAME must be snake_case: lowercase letters, digits, underscores")

    index = args.index or (args.docs / "_index")
    doc_dir = index / "docs" / args.slug
    manifest = json.loads((doc_dir / "manifest.json").read_text())

    if manifest["kind"] == "pdf":
        if not 1 <= args.page <= manifest["pages"]:
            ap.error(f"page out of range 1-{manifest['pages']}")
        pdf = args.docs / manifest["source"]
        with tempfile.TemporaryDirectory() as tmp:
            prefix = Path(tmp) / "pg"
            subprocess.run(
                ["pdftoppm", "-r", str(args.dpi), "-png", "-singlefile",
                 "-f", str(args.page), "-l", str(args.page), str(pdf), str(prefix)],
                check=True, capture_output=True)
            page_img = Image.open(prefix.with_suffix(".png")).convert("RGB")
            page_img.load()
    else:
        source = manifest["source"].get(str(args.page))
        if source is None:
            ap.error(f"no image for page {args.page}; have {sorted(manifest['source'])}")
        page_img = Image.open(args.docs / source).convert("RGB")

    w, h = page_img.size
    box = (round(args.x0 * w), round(args.y0 * h), round(args.x1 * w), round(args.y1 * h))
    crop = page_img.crop(box)

    fig_dir = doc_dir / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)
    stem = f"p{args.page:03d}_{args.name}"
    out_png = fig_dir / f"{stem}.png"
    crop.save(out_png, optimize=True)
    sidecar = {
        "file": out_png.name,
        "slug": args.slug,
        "page": args.page,
        "caption": args.caption,
        "shows": args.shows,
        "topics": [t.strip() for t in args.topics.split(",") if t.strip()],
        "box": [args.x0, args.y0, args.x1, args.y1],
        "dpi": args.dpi if manifest["kind"] == "pdf" else None,
        "pixels": list(crop.size),
    }
    (fig_dir / f"{stem}.json").write_text(json.dumps(sidecar, indent=1), encoding="utf-8")
    print(f"{out_png}  {crop.size[0]}x{crop.size[1]} px")
    return 0


if __name__ == "__main__":
    sys.exit(main())
