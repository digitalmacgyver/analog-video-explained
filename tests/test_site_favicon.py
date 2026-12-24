"""The site's icon: the wobbling picture that opens chapters 2 and 3, drawn small.

A white post on gray, each line of it landing early or late, so the post
goes wavy. One drawing on a grid of 16 is written out twice: as favicon.ico
(16, 32 and 48 pixels) and as an SVG.
"""

from __future__ import annotations

import io

import pytest
from bs4 import BeautifulSoup
from PIL import Image

from sitegen import favicon

SIZES = (16, 32, 48)
POST_STARTS = [7, 9, 8, 6, 5]          # where the white post begins on each of the five lines, on the grid of 16


def rgb(colour: str) -> tuple[int, int, int]:
    return tuple(int(colour[i:i + 2], 16) for i in (1, 3, 5))


def pictures() -> dict[int, Image.Image]:
    ico = Image.open(io.BytesIO(favicon.ico()))
    return {size: ico.ico.getimage((size, size)).convert("RGBA") for size in SIZES}


def runs(img: Image.Image, y: int, colour: str) -> list[tuple[int, int]]:
    """Each unbroken stretch of `colour` along row y, as (first column, one past the last)."""
    found, start = [], None
    for x in range(img.width + 1):
        hit = x < img.width and img.getpixel((x, y))[:3] == rgb(colour)
        if hit and start is None:
            start = x
        if not hit and start is not None:
            found.append((start, x))
            start = None
    return found


def line_rows(size: int) -> list[int]:
    """A pixel row through the middle of each of the five lines of picture."""
    scale = size // favicon.GRID
    return [(1 + 3 * k) * scale + scale for k in range(5)]


def test_the_ico_holds_the_sizes_a_tab_a_bookmark_and_a_shortcut_use():
    ico = Image.open(io.BytesIO(favicon.ico()))
    assert ico.format == "ICO"
    assert ico.info["sizes"] == {(16, 16), (32, 32), (48, 48)}


@pytest.mark.parametrize("size", SIZES)
def test_the_white_post_wanders_from_line_to_line(size):
    img, scale = pictures()[size], size // favicon.GRID
    posts = [runs(img, y, favicon.WHITE) for y in line_rows(size)]
    assert [len(found) for found in posts] == [1] * 5                       # one post on every line
    assert [found[0][0] // scale for found in posts] == POST_STARTS         # and not in one column: it wobbles
    assert {found[0][1] - found[0][0] for found in posts} == {2 * scale}    # the same width on every line
    assert len(set(POST_STARTS)) == 5


@pytest.mark.parametrize("size", SIZES)
def test_a_late_line_starts_late_and_an_early_line_ends_early(size):
    img, scale = pictures()[size], size // favicon.GRID
    lit = []
    for y in line_rows(size):
        row = [img.getpixel((x, y))[:3] for x in range(size)]
        on = [x for x, colour in enumerate(row) if colour in (rgb(favicon.GRAY), rgb(favicon.WHITE))]
        assert on == list(range(on[0], on[-1] + 1))                         # one unbroken line of picture
        lit.append((on[0] // scale, (on[-1] + 1) // scale))
    # in step, two late, one late, one early, two early: cut off where it would leave the screen
    assert lit == [(1, 15), (3, 15), (2, 15), (1, 14), (1, 13)]


@pytest.mark.parametrize("size", SIZES)
def test_the_screen_is_dark_between_the_lines_and_round_the_picture(size):
    img, scale = pictures()[size], size // favicon.GRID
    for gap in (3, 6, 9, 12):                                                # the grid rows between two lines
        for y in range(gap * scale, (gap + 1) * scale):
            assert runs(img, y, favicon.GLASS) == [(0, size)]
    middle = line_rows(size)[2]
    assert all(img.getpixel((x, middle))[:3] == rgb(favicon.GLASS) for x in (0, scale - 1, size - scale, size - 1))


@pytest.mark.parametrize("size", SIZES)
def test_the_corners_are_clear_and_nothing_else_is(size):
    img = pictures()[size]
    for corner in ((0, 0), (size - 1, 0), (0, size - 1), (size - 1, size - 1)):
        assert img.getpixel(corner)[3] < 64          # at 16 pixels the curve just clips the corner pixel
    scale = size // favicon.GRID
    for x in range(size):
        for y in range(size):
            in_a_corner = min(x, size - 1 - x) < 3 * scale and min(y, size - 1 - y) < 3 * scale
            if not in_a_corner:
                assert img.getpixel((x, y))[3] == 255, (x, y)


@pytest.mark.parametrize("size", SIZES)
def test_every_edge_in_the_picture_falls_on_a_pixel_so_nothing_is_blurred(size):
    img, scale = pictures()[size], size // favicon.GRID
    allowed = {rgb(favicon.GLASS), rgb(favicon.GRAY), rgb(favicon.WHITE)}
    for x in range(size):
        for y in range(size):
            in_a_corner = min(x, size - 1 - x) < 3 * scale and min(y, size - 1 - y) < 3 * scale
            if not in_a_corner:
                assert img.getpixel((x, y))[:3] in allowed, (x, y)


def test_the_svg_is_the_same_drawing_as_the_smallest_picture_in_the_ico():
    soup = BeautifulSoup(favicon.svg(), "html.parser")
    root = soup.find("svg")
    assert root["viewbox"] == "0 0 16 16"
    rects = root.find_all("rect")
    screen, bars = rects[0], rects[1:]
    assert (screen["width"], screen["height"], screen["fill"]) == ("16", "16", favicon.GLASS)
    assert float(screen["rx"]) == favicon.CORNER
    drawn = [[rgb(favicon.GLASS)] * 16 for _ in range(16)]
    for bar in bars:                                                         # painted in the order they are written
        x, y, w, h = (int(bar[key]) for key in ("x", "y", "width", "height"))
        for col in range(x, x + w):
            for row in range(y, y + h):
                drawn[row][col] = rgb(bar["fill"])
    small = pictures()[16]
    for x in range(16):
        for y in range(16):
            if not (min(x, 15 - x) < 3 and min(y, 15 - y) < 3):
                assert small.getpixel((x, y))[:3] == drawn[y][x], (x, y)
    assert len(bars) == 10                                                   # five lines of gray, five pieces of post
    assert bars[0].find_parent("g")["shape-rendering"] == "crispEdges"       # sharp at any size a browser draws it


def test_the_icon_says_what_it_is_to_someone_who_cannot_see_it():
    root = BeautifulSoup(favicon.svg(), "html.parser").find("svg")
    assert root.find("title").get_text() == "A television picture that wobbles"


def test_the_colors_and_the_picture_are_the_ones_in_the_videos():
    from avlib import crt, ntsc, raster, style

    assert favicon.GLASS == crt.GLASS and favicon.WHITE == style.PHOSPHOR
    gray_from, gray_to, gray_level, _ = raster.POST[0]
    post_from, post_to, post_level, _ = raster.POST[1]
    assert (post_from, post_to) == favicon.POST_SPAN and post_level == ntsc.IRE_WHITE
    lit = (gray_level - ntsc.IRE_BLACK) / (ntsc.IRE_WHITE - ntsc.IRE_BLACK)      # how brightly the screen paints 35 IRE
    mixed = tuple(round(g + (w - g) * lit) for g, w in zip(rgb(crt.GLASS), rgb(style.PHOSPHOR)))
    assert rgb(favicon.GRAY) == mixed


def test_writing_the_icons_twice_writes_them_once(tmp_path):
    assert favicon.write(tmp_path) == 2
    assert (tmp_path / "favicon.ico").read_bytes() == favicon.ico()
    assert (tmp_path / "assets" / "icon.svg").read_text(encoding="utf-8") == favicon.svg()
    assert favicon.write(tmp_path) == 0
