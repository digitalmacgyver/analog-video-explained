"""Panels for the corrector chapter. Each one only draws what `avlib.tbc.Store` says is so.

The signal going in, the lines waiting and the signal going out are stacked
on one time axis (`tbc_layout.AXIS`), so a line's bar in the store starts
directly under its sync pulse coming in and ends directly over its sync
pulse going out.
"""

from __future__ import annotations

import math

import numpy as np

from . import layout, style
from . import tape_layout as tl
from . import tape_panels as tp
from . import tbc_layout as bl
from .charts import _dot, _rule
from .crt import CRTScreen
from .draw import Panel, frame, path, set_rects
from .layout import Box
from .tape import Deck, OffTape

BAR = "#B9C4CF"              # a line waiting in the store


# --------------------------------------------------------------- the plots

def signal_in(store, recording, heading: str = "Signal off the tape") -> tp.OffTapeTrace:
    """The signal off the tape as it reaches the corrector, over a faint copy that is exactly on time."""
    on_time = OffTape(recording, Deck(store.field_len, lead=store.hold))
    return tp.OffTapeTrace(bl.IN, OffTape(recording, store.deck), bl.AXIS, tl.ire_axis(bl.IN), window=bl.LINES,
                           t_start=-math.inf, dividers=False, label_x=tl.IRE_LABEL_X, ghost=on_time, heading=heading,
                           name="signal_in")


def signal_out(store, recording, heading: str = "Signal sent on") -> tp.OffTapeTrace:
    """The signal the corrector sends on, in its own color, with the corrector's beat marked and a key underneath."""
    return tp.OffTapeTrace(bl.OUT, OffTape(recording, store), bl.AXIS, tl.ire_axis(bl.OUT), window=bl.LINES,
                           t_start=-math.inf, dividers=False, label_x=tl.IRE_LABEL_X, ghost=recording, beat=True,
                           legend_y=bl.LEGEND_Y, heading=heading, heading_y=bl.OUT_HEADING_Y, color=style.STEADY,
                           legend=[(style.SIGNAL, "off the tape"), (style.STEADY, "sent on")], name="signal_out")


# ---------------------------------------------------------------- the shelf

class Shelf(Panel):
    """The lines waiting in the store: one bar for each, from the moment it arrives to the moment it is sent on.

    It is drawn against the same sweep as `plot` (the signal coming in): a
    line's bar begins under that line's sync pulse in the plot above. While
    the line waits its bar grows with the clock; it stops when the line is
    sent on, which is on the beat unless the store ran dry. A store that
    holds more than a line at a time has a row for each line it can hold at
    once.
    """

    name = "shelf"
    PAD = 0.07               # between a bar and the edge of its row

    def __init__(self, store, plot, box: Box = bl.SHELF, heading: str = "How long each line waits",
                 heading_y: float = bl.SHELF_HEADING_Y):
        super().__init__()
        self.store, self.plot, self.box, self.axis = store, plot, box, plot.time_axis
        self.rows = max(1, math.ceil(store.hold + 0.5 - 1e-9))
        self._add_frame("frame", frame(box))
        self._add_text("heading0", style.put(style.label(heading, size=style.SIZE_HEADING), box.left, heading_y))
        for k in range(int(round(plot.window)) + 1):           # the corrector's beat, as in the plot of what it sends on
            x = self.axis(float(k))
            self.static.add(_rule(x, box.bottom, x, box.top, opacity=0.7))
        self.fill = path(BAR, 0, fill=0.55)
        self.came = [_dot(style.SIGNAL, 0.06) for _ in range(self.rows * (int(round(plot.window)) + 2))]
        self.went = [_dot(style.STEADY, 0.06) for _ in self.came]
        self.dynamic.add(self.fill, *self.came, *self.went)

    def waits(self, tau: float) -> list[tuple[int, int, float, float, bool]]:
        """[(line, row, when it began to wait, when it stopped or `tau`, sent on yet?)] for this sweep's lines."""
        store, start = self.store, self.plot.window_start(tau)
        first = math.floor(float(store.written(start)) - store.room) - 1
        last = math.ceil(float(store.written(tau)))
        out = []
        for line in range(first, last + 1):
            came, went = float(store.arrives(float(line))), float(store.time_of(float(line)))
            if came > tau or went <= start:
                continue
            out.append((line, line % self.rows, max(came, start), min(went, tau), went <= tau))
        return out

    def bars(self, tau: float) -> list[tuple[int, int, float, float]]:
        """[(line, row, scene x where its bar starts, where it ends)]."""
        start = self.plot.window_start(tau)
        return [(line, row, float(self.axis(t0 - start)), float(self.axis(t1 - start)))
                for line, row, t0, t1, _ in self.waits(tau)]

    def row_span(self, row: int) -> tuple[float, float]:
        """Bottom and top (scene y) of the bars on `row`; row 0 is the top one."""
        pitch = self.box.height / self.rows
        top = self.box.top - row * pitch
        return top - pitch + self.PAD, top - self.PAD

    def refresh(self, tau: float) -> None:
        alpha = self.alpha.get_value()
        start = self.plot.window_start(tau)
        rects, came, went = [], [], []
        for line, row, t0, t1, sent in self.waits(tau):
            y0, y1 = self.row_span(row)
            x0, x1 = float(self.axis(t0 - start)), float(self.axis(t1 - start))
            if x1 > x0:
                rects.append((x0, x1, y0, y1))
            if float(self.store.arrives(float(line))) >= start:    # the moment it arrived is in this sweep
                came.append((x0, (y0 + y1) / 2))
            if sent:
                went.append((x1, (y0 + y1) / 2))
        set_rects(self.fill, rects)
        self.fill.set_fill(opacity=0.55 * alpha)
        for dots, places in ((self.came, came), (self.went, went)):
            for i, dot in enumerate(dots):
                shown = alpha if i < len(places) else 0.0
                if i < len(places):
                    dot.move_to([*places[i], 0])
                dot.set_fill(opacity=shown).set_stroke(opacity=shown)


# ------------------------------------------------- gauge, screen and lamps

def store_gauge(store, box: Box = bl.GAUGE, heading: str = "In the store") -> tp.SpeedGauge:
    """How full the store is, from empty to full."""
    return tp.SpeedGauge("store", box, heading, store.waiting, top=store.room,
                         marks=[(0.0, "empty"), (store.room, "full")])


def small_screen(tv, heading: str = "The television") -> CRTScreen:
    """A small television in the left column, showing what the corrector sends on."""
    screen = CRTScreen(tv, bl.X_AXIS, bl.row_axis(tv.rows), -math.inf, glass=bl.GLASS, picture=bl.PICTURE)
    screen._add_text("heading0", style.put(style.label(heading, size=style.SIZE_HEADING), bl.GLASS.left, layout.HEADING_Y))
    return screen


class BesideScreen(CRTScreen):
    """A second television on the same stage as chapter 1's, with a name of its own."""

    name = "beside"


def beside_screen(tv, here: str = "Through the corrector", there: str = "Straight from the tape") -> CRTScreen:
    """A television beside chapter 1's, with a heading over each: what the first is fed (`here`) and what this one is."""
    screen = BesideScreen(tv, bl.BESIDE_X_AXIS, layout.row_axis(tv.rows), -math.inf, glass=bl.BESIDE,
                          picture=bl.BESIDE_PICTURE)
    for tag, words, left in (("heading0", here, layout.CRT.left), ("heading1", there, bl.BESIDE.left)):
        screen._add_text(tag, style.put(style.label(words, size=style.SIZE_HEADING), left, bl.BESIDE_HEADING_Y))
    return screen


PATHS = [("straight", "Straight in", "as it arrives", style.SIGNAL),
         ("corrected", "Corrected", "on the beat", style.STEADY)]


def path_column(corrected, box: Box = tl.VERDICT, heading: str = "To the television",
                heading_y: float = layout.SUBHEADING_Y, specs=None) -> tp.ChipColumn:
    """Two lamps: is the signal going straight to the television, or through the corrector? `corrected(tau)` says."""
    return tp.ChipColumn("path", box, heading, PATHS if specs is None else specs,
                         lambda tau: "corrected" if corrected(tau) else "straight", heading_y=heading_y,
                         pitch=tp.ChipColumn.CHIP_HEIGHT + 0.28)
