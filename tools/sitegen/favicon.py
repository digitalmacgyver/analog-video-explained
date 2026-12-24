"""The site's icon: the wobbling picture that opens chapters 2 and 3, drawn small.

    bars()        the drawing: every rectangle of it on a grid of 16
    svg()         the drawing as an SVG
    ico()         the drawing as a favicon.ico holding 16, 32 and 48 pixel pictures
    write(out)    both files into a built site

The videos show why a tape needs a time base corrector with one picture: a
white post on gray, each line of it landing early or late on the screen, so
the post goes wavy. This is that picture with five lines instead of eight.
The colors and the post's place on a line are the videos' own (a test holds
them to `avlib`); the five shifts are one turn of a wave, in whole squares of
the grid, so every edge falls on a pixel at 16, 32 and 48 pixels and nothing
is blurred.

A browser looks for /favicon.ico by itself only at the root of a domain. This
site sits in a folder of one, so every page names its icon (`page.html`).
"""

from __future__ import annotations

import io
from pathlib import Path

from PIL import Image, ImageDraw

GRID = 16                       # the drawing's squares, each way
CORNER = 2.5                    # the screen's rounded corner, in squares
MARGIN, LINE, GAP = 1, 2, 1     # dark round the picture; a line's height; dark between two lines
SHIFTS = (0, 2, 1, -1, -2)      # how late each line lands, in squares: one turn of a wave
POST_SPAN = (0.42, 0.58)        # the part of a line that is the white post (avlib.raster.POST)
GLASS = "#020304"               # the unlit screen (avlib.crt.GLASS)
GRAY = "#474B4F"                # the screen lit by the picture's gray, 35 IRE
WHITE = "#EAF4FF"               # the screen fully lit (avlib.style.PHOSPHOR)
SIZES = (16, 32, 48)            # a tab, a bookmark or a sharp screen's tab, a desktop shortcut
ICO_SIZES = " ".join(f"{size}x{size}" for size in SIZES)
TITLE = "A television picture that wobbles"


def bars() -> list[tuple[int, int, int, int, str]]:
    """Every rectangle of the picture as (x, y, width, height, color): the gray of each line, then each line's post.

    A line that lands late starts late and is cut off at the screen's right
    edge; an early one is cut off at the left and ends early."""
    left, right = MARGIN, GRID - MARGIN
    post_from, post_to = (left + round(part * (right - left)) for part in POST_SPAN)
    gray, white = [], []
    for k, shift in enumerate(SHIFTS):
        y = MARGIN + k * (LINE + GAP)
        start, end = max(left, left + shift), min(right, right + shift)
        gray.append((start, y, end - start, LINE, GRAY))
        white.append((post_from + shift, y, post_to - post_from, LINE, WHITE))
    return gray + white


def svg() -> str:
    rects = "".join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{colour}"/>' for x, y, w, h, colour in bars())
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {GRID} {GRID}"><title>{TITLE}</title>'
            f'<rect width="{GRID}" height="{GRID}" rx="{CORNER}" fill="{GLASS}"/>'
            f'<g shape-rendering="crispEdges">{rects}</g></svg>\n')


def _rgb(colour: str) -> tuple[int, int, int]:
    return tuple(int(colour[i:i + 2], 16) for i in (1, 3, 5))


def picture(size: int) -> Image.Image:
    """The drawing at `size` pixels, a whole number of pixels to a square."""
    scale, rest = divmod(size, GRID)
    if rest or scale < 1:
        raise ValueError(f"the icon is drawn on a grid of {GRID}: {size} pixels is not a whole number of them")
    img = Image.new("RGB", (size, size), _rgb(GLASS))
    draw = ImageDraw.Draw(img)
    for x, y, w, h, colour in bars():
        draw.rectangle([x * scale, y * scale, (x + w) * scale - 1, (y + h) * scale - 1], fill=_rgb(colour))
    fine = 8                    # the corners are drawn this many times too big and averaged down, to smooth them
    mask = Image.new("L", (size * fine, size * fine), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, size * fine - 1, size * fine - 1], radius=CORNER * scale * fine, fill=255)
    img.putalpha(mask.resize((size, size), Image.BOX))
    return img


def ico() -> bytes:
    pictures = [picture(size) for size in SIZES]
    out = io.BytesIO()
    pictures[-1].save(out, format="ICO", sizes=[(size, size) for size in SIZES], append_images=pictures[:-1])
    return out.getvalue()


def write(out: Path) -> int:
    """Put favicon.ico at the root of a built site and the SVG among its assets. How many files were written."""
    wrote = 0
    for where, data in (("favicon.ico", ico()), ("assets/icon.svg", svg().encode("utf-8"))):
        dst = Path(out) / where
        if dst.exists() and dst.read_bytes() == data:
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(data)
        wrote += 1
    return wrote
