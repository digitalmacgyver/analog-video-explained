"""The card at the end of a video: where to read more, and what to watch next.

    words_for(site, videos, v)   what one video's card says
    stage(words)                 the card as a stage: a mark that moves, the article, the next video

The card is a stage like any other, so the clock runs while it is up: the
series' mark, a small television picture whose lines land early and late,
keeps wobbling. Everything else stands still to be read, and the code has to
stand still to be scanned. The right of the card is kept for the buttons
YouTube lays over the end of a video (`endcard_layout`).

The code is a QR code of the article's address. It is drawn square by
square on whole pixels, dark on white with the white margin a reader needs.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
import segno
from manim import Polygon, Rectangle

from . import endcard_layout as grid
from . import style
from .crt import GLASS
from .draw import Panel, frame, path, set_rects
from .layout import Box
from .raster import POST
from .scene import PanelStage

GRAY = "#474B4F"                  # the screen lit by the picture's gray, 35 IRE (the site's icon has the same)
WHITE = style.PHOSPHOR            # the screen fully lit
POST_SPAN = (POST[1][0], POST[1][1])      # the part of a line that is the white post
PAPER = "#FFFFFF"                 # the code's light squares and its margin
INK = "#000000"                   # its dark squares

LINES = 7                         # lines of picture in the mark
SWAY = 0.11                       # how far a line lands early or late at most, in scene units
TURN = 2.0                        # one turn of the wave, in the clock's units (four seconds at half a unit a second)

SIZE_TITLE = 36
SIZE_NEXT = 26
SIZE_SERIES = style.SIZE_CAPTION
SIZE_LEAD = style.SIZE_HEADING
SIZE_NOTE = style.SIZE_LABEL
MODULE, QUIET = grid.MODULE, grid.QUIET


@dataclass(frozen=True)
class Words:
    """What one video's card says."""
    series: str                   # the series' name
    title: str                    # the article's title, which is the video's
    url: str                      # the article's address: what the code holds
    address: tuple[str, ...]      # the site's address as a person would type it, in the lines it is set on
    next_lead: str                # "Next: Part 2"
    next_title: str


def words_for(site, videos, v) -> Words:
    """The card of video `v` (`sitegen.youtube.Video`) of the series `videos` on `site`."""
    from sitegen import youtube
    host, slash, rest = youtube.short_address(site).partition("/")
    lead, name = youtube.next_words(videos, v)
    return Words(series=site.title, title=v.title, url=v.url, address=(host + slash, rest) if rest else (host,),
                 next_lead=lead, next_title=name)


def wrap(text: str, size: float, width: float) -> list[str]:
    """`text` on one line if it fits `width` at this size, else on the two most even lines that both fit."""
    def wide(words) -> float:
        return style.label(" ".join(words), size=size).width

    words = text.split()
    if wide(words) <= width:
        return [text]
    splits = [(max(wide(words[:i]), wide(words[i:])), i) for i in range(1, len(words))]
    widest, at = min(splits) if splits else (math.inf, 0)
    if widest > width:
        raise ValueError(f"{text!r} does not fit on two lines {width:.1f} units wide at size {size}")
    return [" ".join(words[:at]), " ".join(words[at:])]


def code_matrix(url: str) -> np.ndarray:
    """The QR code of an address as a square of booleans, True where a square is dark. No margin."""
    try:
        code = segno.make(url, version=grid.CODE_VERSION, error="m", micro=False, boost_error=False)
    except segno.DataOverflowError as exc:
        raise ValueError(f"{url!r} is too long for the card's code ({len(url)} characters)") from exc
    return np.array([[bool(cell) for cell in row] for row in code.matrix], dtype=bool)


class Mark(Panel):
    """The series' mark: a small television picture, a white post on gray, whose lines land early and late in a wave."""

    name = "mark"

    def __init__(self, box: Box = grid.MARK, pad: float = 0.10):
        super().__init__()
        self.box = box
        self.inner = Box(box.left + pad, box.right - pad, box.bottom + pad, box.top - pad)
        self.line = self.inner.height / (LINES + (LINES - 1) / 2)       # a line's height; the dark between two is half that
        self._add_frame("glass", frame(box, radius=0.14, fill=GLASS, edge=style.PANEL))
        self.gray = path(GRAY, 0.0, fill=1.0)
        self.white = path(WHITE, 0.0, fill=1.0)
        self.dynamic.add(self.gray, self.white)
        self.refresh(0.0)

    def shifts(self, tau: float) -> list[float]:
        """How late each line lands at clock time `tau`, top line first, in scene units (early is negative)."""
        return [SWAY * math.sin(2 * math.pi * (tau / TURN - k / LINES)) for k in range(LINES)]

    def refresh(self, tau: float) -> None:
        inner, gray, white = self.inner, [], []
        post_from, post_to = (inner.left + part * inner.width for part in POST_SPAN)
        for k, shift in enumerate(self.shifts(tau)):
            top = inner.top - k * 1.5 * self.line
            # a late line starts late and is cut off at the screen's right edge; an early one the other way
            gray.append((max(inner.left, inner.left + shift), min(inner.right, inner.right + shift), top - self.line, top))
            white.append((post_from + shift, post_to + shift, top - self.line, top))
        set_rects(self.gray, gray)
        set_rects(self.white, white)
        for part in (self.gray, self.white):
            part.set_fill(opacity=self.presence)


class Article(Panel):
    """The left of the card: the series' name, the article's title, the code to it and the site's address."""

    name = "article"

    def __init__(self, words: Words):
        super().__init__()
        self.words = words
        self._add_text("series", style.put(style.label(words.series, size=SIZE_SERIES, color=style.MUTED),
                                           grid.SERIES_X, grid.SERIES_Y))
        self._add_text("lead", style.put(style.label("The article that goes with this video", size=SIZE_LEAD,
                                                     color=style.MUTED), grid.WORDS_X, grid.LEAD_Y))
        for k, line in enumerate(wrap(words.title, SIZE_TITLE, grid.WORDS_WIDTH)):
            self._add_text(f"title {k + 1}", style.put(style.label(line, size=SIZE_TITLE), grid.WORDS_X, grid.TITLE_Y[k]))
        self._code(words.url)
        beside = ["Scan the code, or go to", *words.address, "The link is in the description."]
        if len(beside) > len(grid.BESIDE_Y):
            raise ValueError(f"the address is on {len(words.address)} lines; the card has room for {len(grid.BESIDE_Y) - 2}")
        heights = [*grid.BESIDE_Y[:len(beside) - 1], grid.BESIDE_Y[-1]]
        for k, (line, y) in enumerate(zip(beside, heights)):
            is_address = 0 < k < len(beside) - 1
            text = style.label(line, size=SIZE_LEAD if k < len(beside) - 1 else SIZE_NOTE,
                               color=style.HDEF if is_address else style.MUTED)
            if text.width > grid.BESIDE_WIDTH:
                raise ValueError(f"{line!r} is {text.width:.2f} units wide; beside the code there are {grid.BESIDE_WIDTH:.2f}")
            self._add_text(f"beside {k + 1}", style.put(text, grid.BESIDE_X, y))

    def _code(self, url: str) -> None:
        dark = code_matrix(url)
        if dark.shape[0] != grid.CODE_SQUARES:
            raise ValueError(f"the code has {dark.shape[0]} squares a side; the card is laid out for {grid.CODE_SQUARES}")
        box = grid.CODE
        paper = Rectangle(width=box.width, height=box.height, fill_color=PAPER, fill_opacity=1.0, stroke_width=0)
        self._add_frame("code", paper.move_to([box.cx, box.cy, 0.0]))
        left, top, runs = box.left + QUIET * MODULE, box.top - QUIET * MODULE, []
        for r, row in enumerate(dark):                    # each run of dark squares in a row is one rectangle
            c = 0
            while c < len(row):
                if not row[c]:
                    c += 1
                    continue
                end = c
                while end < len(row) and row[end]:
                    end += 1
                runs.append((left + c * MODULE, left + end * MODULE, top - (r + 1) * MODULE, top - r * MODULE))
                c = end
        ink = path(INK, 0.0, fill=1.0)
        set_rects(ink, runs)
        self.static.add(ink)

    def refresh(self, tau: float) -> None:
        pass


class NextVideo(Panel):
    """The right of the card: which video comes next, over an empty frame that YouTube's picture of it covers."""

    name = "next"

    def __init__(self, words: Words):
        super().__init__()
        self._add_text("lead", style.put(style.label(words.next_lead, size=SIZE_LEAD, color=style.MUTED),
                                         grid.NEXT_X, grid.NEXT_LABEL_Y))
        for k, line in enumerate(wrap(words.next_title, SIZE_NEXT, grid.NEXT_WIDTH)):
            self._add_text(f"title {k + 1}", style.put(style.label(line, size=SIZE_NEXT), grid.NEXT_X, grid.NEXT_TITLE_Y[k]))
        self._add_frame("frame", frame(grid.NEXT, radius=0.10))
        cx, cy, r = grid.NEXT.cx, grid.NEXT.cy, 0.30
        play = Polygon([cx - 0.5 * r, cy + 0.87 * r, 0], [cx - 0.5 * r, cy - 0.87 * r, 0], [cx + r, cy, 0],
                       fill_color=style.PANEL, fill_opacity=1.0, stroke_width=0)
        self._add_mark("play", play, inside="next:frame")

    def refresh(self, tau: float) -> None:
        pass


def stage(words: Words) -> PanelStage:
    """One video's card. The clock's unit is the mark's own: `TURN` of them is one turn of its wave."""
    return PanelStage({"mark": Mark(), "article": Article(words), "next": NextVideo(words)}, period=TURN)
