"""Panels for appendix A. Each one only draws what a model in `avlib.tbc_kinds` says is so.

The drifting tape and the steered machine are shown on chapter 3's store
stage with one more gauge (`store_panels`). The store of whole pictures has
a stage of its own, three panels on one axis counted in pictures of the
beat (`pictures_panels`). So has the recording and its grid, where each
line's stretch of the recording is joined to its place on the grid
(`recording_panels`). `LadderCard` is the closing card.
"""

from __future__ import annotations

import math

import numpy as np
from manim import Square

from . import layout, style
from . import tape_layout as tl
from . import tape_panels as tp
from . import tbc_kinds_layout as kl
from . import tbc_layout as bl
from . import tbc_panels as bp
from .charts import ScopeTrace, _dot, _rule
from .draw import Panel, frame, path, set_polygons, set_polyline, set_rects, set_segments
from .layout import AxisMap, Box
from .overlay import Card, _segment
from .qa import LintItem
from .tape import OffTape

AGAIN = style.TEXT           # the edge of a picture that is being sent a second time


def _legend(panel: Panel, x: float, y: float, entries) -> None:
    """A key under a panel: `entries` is [(a small drawn sign, words)], set left to right from `x` on the baseline `y`."""
    for i, (mark, words) in enumerate(entries):
        mark.move_to([x + 0.2, y + 0.1, 0])
        word = style.put(style.label(words, size=style.MIN_FONT, color=style.MUTED), x + 0.52, y)
        panel.static.add(mark)
        panel._add_text(f"legend{i}", word)
        x = word.get_right()[0] + 0.55


def _swatch(color: str, fill: float, edge: str | None = None) -> Square:
    return Square(side_length=0.24, fill_color=color, fill_opacity=fill, stroke_color=edge or color,
                  stroke_width=2.0 / 1.35)


# ------------------------------------------------ the store stage, once more

def machine_gauge(machine, most: float, box: Box = kl.MACHINE_SPEED, heading: str = "Machine speed") -> tp.SpeedGauge:
    """How fast the tape machine is running on average: slow, in step with the beat, or fast. Its wobble is left out.

    `most` is the most its speed is ever off, as a share of full speed: the
    marks for slow and fast are that far either side of in step.
    """
    reach = 1.25 * abs(most)
    return tp.SpeedGauge("machine", box, heading, machine.drum.at, top=1.0 + reach, bottom=1.0 - reach,
                         marks=[(1.0 - abs(most), "slow"), (1.0, "in step"), (1.0 + abs(most), "fast")])


WAITS = "How long each line waits"       # chapter 3's heading for its strip of bars, said here and not left to a default


def store_panels(store, tv, recording, most: float) -> dict:
    """Chapter 3's corrector at work, and the speed of the machine feeding it (`most`: see `machine_gauge`)."""
    signal_in = bp.signal_in(store, recording)
    return {"screen": bp.small_screen(tv), "gauge": bp.store_gauge(store), "machine": machine_gauge(store.deck, most),
            "signal_in": signal_in, "shelf": bp.Shelf(store, signal_in, heading=WAITS),
            "signal_out": bp.signal_out(store, recording)}


# ------------------------------------------------------------- whole pictures

class PictureStrip(Panel):
    """Whole pictures as blocks along one sweep: as they come off the tape, or as they are sent on.

    The sweep is `pictures` pictures of the beat wide; a line marks the
    present moment, and what lies to its right has not happened yet. Off
    the tape, a block runs from the moment a picture's first line arrives
    to the moment its last one has. Sent on, a block is one picture of the
    beat, and carries the number of the picture that went out in it; one
    that is going out for a second time has a bright edge. A block's number
    sits at its left-hand edge, which never moves.
    """

    GAP = 0.03               # between a block's edge and the moment it stands for, so neighbors do not touch
    INSET = 0.10             # from a block's left edge to its number
    PAD = 0.13               # between a block and the frame, above and below
    #         state: (color, fill, edge color, edge)
    LOOKS = {"came": (style.SIGNAL, 0.30, style.SIGNAL, 1.0), "spoiled": (style.SIGNAL, 0.07, style.SIGNAL, 0.35),
             "left out": (style.SIGNAL, 0.07, style.SIGNAL, 0.35),
             "sent": (style.STEADY, 0.26, style.STEADY, 1.0), "again": (style.STEADY, 0.62, AGAIN, 1.0)}
    NOISE_STEP = 0.3         # line periods between the points of the noise drawn where there is no signal

    def __init__(self, name: str, store, box: Box, heading: str, heading_y: float, sent: bool, label=str,
                 axis: AxisMap = kl.PICTURE_AXIS, pictures: float = kl.PICTURES, legend_y: float | None = None):
        super().__init__()
        self.name, self.store, self.box, self.axis, self.sent, self.label = name, store, box, axis, sent, label
        self.sweep = pictures * store.picture                   # line periods across
        self._add_frame("frame", frame(box))
        self._add_text("heading0", style.put(style.label(heading, size=style.SIZE_HEADING), box.left, heading_y))
        for k in range(int(round(pictures)) + 1):               # the beat, a picture at a time
            x = axis(float(k))
            self.static.add(_rule(x, box.bottom, x, box.top, opacity=0.7))
        states = ("sent", "again") if sent else ("came", "spoiled", "left out")
        self.fills = {}
        for state in states:
            color, _, edge, _ = self.LOOKS[state]
            self.fills[state] = path(color, 2.0).set_stroke(color=edge)
        self.cross = path(style.MUTED, 2.0)                     # through a picture that was left out
        self.cover = path(style.SURFACE, 0, fill=1.0)           # where no signal arrived
        self.noise = path(style.MUTED, 1.6)
        self.head = path(style.TEXT, 1.5)
        self.dynamic.add(*self.fills.values(), self.cross, self.cover, self.noise, self.head)
        self._pool: dict[tuple, list] = {}
        self._showing: list = []                                # (label, words, left edge) of the numbers on show
        if legend_y is not None:
            _legend(self, box.left + 0.05, legend_y,
                    [(_swatch(style.SIGNAL, 0.30), "off the tape"), (_swatch(style.STEADY, 0.26), "sent on"),
                     (_swatch(style.STEADY, 0.62, AGAIN), "sent again")])

    # -- what is where

    def window_start(self, tau: float) -> float:
        """The moment at the strip's left edge when the clock reads `tau`."""
        return self.sweep * math.floor(tau / self.sweep)

    def x_of(self, t: float, tau: float) -> float:
        """Where the moment `t` is drawn when the clock reads `tau`."""
        return float(self.axis((t - self.window_start(tau)) / self.store.picture))

    def _left_out(self, tau: float) -> set[int]:
        """The pictures off the tape that have been passed over by now: a later one went out in their place."""
        store, now = self.store, math.floor(tau / self.store.picture)
        back = int(round(self.sweep / store.picture)) + 3
        out = set()
        for k in range(now - back, now + 1):
            out.update(range(store.sent(k - 1) + 1, store.sent(k)))
        return out

    def blocks(self, tau: float) -> list[tuple[int, float, float, str]]:
        """[(picture, scene x where its block starts, where it ends so far, state)] for this sweep, left to right."""
        store, size, start = self.store, self.store.picture, self.window_start(tau)
        out = []
        if self.sent:
            for k in range(int(round(start / size)), math.floor(tau / size) + 1):
                t0, t1 = k * size, min((k + 1) * size, tau)
                if t1 > t0:
                    out.append((store.sent(k), self.x_of(t0, tau), self.x_of(t1, tau), "again" if store.again(k) else "sent"))
            return out
        left_out = self._left_out(tau)
        j = math.floor(float(store.deck.tape_time(start)) / size)
        while True:
            first, last = store.span(j)
            if first >= tau:
                return out
            t0, t1 = max(first, start), min(last, tau)
            if t1 > t0:
                state = "spoiled" if not store.good(j) else "left out" if j in left_out else "came"
                out.append((j, self.x_of(t0, tau), self.x_of(t1, tau), state))
            j += 1

    def gaps(self, tau: float) -> list[tuple[float, float]]:
        """[(scene x where a stretch with no signal starts, where it ends so far)] for this sweep."""
        if self.sent:
            return []
        start = self.window_start(tau)
        return [(self.x_of(max(a, start), tau), self.x_of(min(b, tau), tau)) for a, b in self.store.gaps
                if a < tau and b > start]

    def _wanted(self, tau: float) -> list[tuple[str, float, float, str]]:
        """[(words, scene x of their left edge, room there is for them, color)]: a number for each block, where it fits."""
        out = []
        for number, x0, x1, state in self.blocks(tau):
            words = "" if state == "spoiled" else self.label(number)
            if words:
                out.append((words, x0 + self.GAP + self.INSET, x1 - x0 - 2 * self.GAP - self.INSET,
                            style.MUTED if state == "left out" else style.TEXT))
        for x0, x1 in self.gaps(tau):
            out.append(("no signal", x0 + self.GAP + self.INSET, x1 - x0 - 2 * self.GAP - self.INSET, style.MUTED))
        return out

    def labels(self, tau: float) -> list[tuple[str, float]]:
        """[(words, scene x of their left edge)] for the numbers that have room to be written, left to right."""
        return [(words, x) for words, x, room, color in self._wanted(tau) if self._word(words, color, 0).width <= room]

    def _word(self, words: str, color: str, copy: int):
        pool = self._pool.setdefault((words, color), [])
        while len(pool) <= copy:
            size = style.MIN_FONT if words == "no signal" else style.SIZE_LABEL
            pool.append(pool[0].copy() if pool else style.label(words, size=size, color=color))
        return pool[copy]

    # -- drawing

    def refresh(self, tau: float) -> None:
        alpha = self.alpha.get_value()
        y0, y1 = self.box.bottom + self.PAD, self.box.top - self.PAD
        rects = {state: [] for state in self.fills}
        crosses = []
        for _, x0, x1, state in self.blocks(tau):
            a, b = x0 + self.GAP, x1 - self.GAP
            if b > a:
                rects[state].append((a, b, y0, y1))
                if state == "left out":
                    crosses.append(((a, y0), (b, y1)))
        for state, fill in self.fills.items():
            _, opacity, _, edge = self.LOOKS[state]
            set_rects(fill, rects[state])
            fill.set_fill(opacity=opacity * alpha).set_stroke(opacity=edge * alpha)
        set_segments(self.cross, crosses)
        self.cross.set_stroke(opacity=0.8 * alpha)

        covers, strokes = [], []
        start = self.window_start(tau)
        for a, b in (() if self.sent else self.store.gaps):
            a, b = max(a, start), min(b, tau)
            if b > a:
                covers.append((self.x_of(a, tau), self.x_of(b, tau), self.box.bottom + 0.04, self.box.top - 0.04))
                k = np.arange(math.ceil(a / self.NOISE_STEP), math.floor(b / self.NOISE_STEP) + 1)
                if k.size >= 2:
                    scatter = np.modf(np.sin(k * 12.9898) * 43758.5453)[0]      # the same at a given moment whenever it is drawn
                    x = [self.x_of(float(t), tau) for t in k * self.NOISE_STEP]
                    y = self.box.cy - 0.30 + 0.12 * scatter
                    strokes += [((x[i], y[i]), (x[i + 1], y[i + 1])) for i in range(k.size - 1)]
        set_rects(self.cover, covers)
        set_segments(self.noise, strokes)
        self.cover.set_fill(opacity=alpha)
        self.noise.set_stroke(opacity=0.7 * alpha)

        x = self.x_of(tau, tau)
        set_polyline(self.head, [x, x], [self.box.bottom, self.box.top])
        self.head.set_stroke(opacity=0.55 * alpha)
        self._write(tau, alpha)

    def _write(self, tau: float, alpha: float) -> None:
        """Put each number that has room at its block's left edge; take away the ones that are no longer wanted."""
        showing, used = [], {}
        if alpha > 0:
            for words, x, room, color in self._wanted(tau):
                copy = used.get((words, color), 0)
                text = self._word(words, color, copy)
                if text.width > room:
                    continue
                used[(words, color)] = copy + 1
                dy = 0.21 if words == "no signal" else -0.10            # words sit above the noise, numbers mid-block
                style.put(text, x, self.box.cy + dy)
                text.set_fill(opacity=alpha).set_stroke(opacity=0.0)
                showing.append((text, words, x))
        keep = {id(text) for text, _, _ in showing}
        for text, _, _ in self._showing:
            if id(text) not in keep:
                self.dynamic.remove(text)
        was = {id(text) for text, _, _ in self._showing}
        for text, _, _ in showing:
            if id(text) not in was:
                self.dynamic.add(text)
        self._showing = showing

    def lint_items(self) -> list:
        items = super().lint_items()
        for i, (text, _, _) in enumerate(self._showing):
            items.append(LintItem(f"{self.name}:number{i}", text, "text", f"{self.name}:frame"))
        return items


class LevelChart(Panel):
    """How much is waiting in the store, moment by moment, along the same sweep as the pictures: what the gauge has shown."""

    name = "level"
    STEP = 0.2               # line periods between the points of the curve
    PAD = 0.16               # from the frame to "full" and to "empty"

    def __init__(self, store, box: Box = kl.LEVEL, heading: str = "Waiting in the store",
                 heading_y: float = kl.LEVEL_HEADING_Y, axis: AxisMap = kl.PICTURE_AXIS, pictures: float = kl.PICTURES,
                 label_x: float = kl.LEVEL_LABEL_X):
        super().__init__()
        self.store, self.box, self.axis = store, box, axis
        self.sweep = pictures * store.picture
        self.level_axis = AxisMap(0.0, store.room, box.bottom + self.PAD, box.top - self.PAD)
        self._add_frame("frame", frame(box))
        self._add_text("heading0", style.put(style.label(heading, size=style.SIZE_HEADING), box.left, heading_y))
        for k in range(int(round(pictures)) + 1):
            x = axis(float(k))
            self.static.add(_rule(x, box.bottom, x, box.top, opacity=0.7))
        self.words = {}
        for amount, word in ((store.room, "full"), (0.0, "empty")):
            y = self.level_axis(amount)
            self.static.add(_rule(box.left, y, box.right, y, opacity=0.9))
            tag = style.put(style.label(word, size=style.MIN_FONT, color=style.MUTED), label_x, y, anchor="right")
            tag.shift([0, y - tag.get_center()[1], 0])           # centered on its guide line
            self.words[word] = self._add_text(word, tag)
        self.fill = path(bp.BAR, 0, fill=0.45)
        self.curve = path(bp.BAR, 2.6)
        self.head = path(style.TEXT, 1.5)
        self.dot = _dot(bp.BAR, 0.075)
        self.dynamic.add(self.fill, self.curve, self.head, self.dot)

    def window_start(self, tau: float) -> float:
        return self.sweep * math.floor(tau / self.sweep)

    def points(self, tau: float) -> tuple[np.ndarray, np.ndarray]:
        """The curve so far in this sweep: scene x and y of each point, ending at the present moment."""
        store, size, start = self.store, self.store.picture, self.window_start(tau)
        times = [np.arange(start, tau, self.STEP), [tau]]
        edges = [k * size for k in range(int(round(start / size)) + 1, math.floor(tau / size) + 1)]
        edges += [t for gap in getattr(store, "gaps", []) for t in gap]
        for edge in edges:                                      # the level jumps as a picture begins: a point each side
            if start < edge <= tau:
                times.append([edge - 1e-7, edge])
        times = np.unique(np.concatenate(times))
        level = np.clip(store.waiting(times), 0.0, store.room)
        return self.axis((times - start) / size), self.level_axis(level)

    def refresh(self, tau: float) -> None:
        alpha = self.alpha.get_value()
        xs, ys = self.points(tau)
        floor = float(self.level_axis(0.0))
        if xs.size >= 2:
            set_polyline(self.curve, xs, ys)
            set_polygons(self.fill, [[(xs[0], floor), *zip(xs, ys), (xs[-1], floor)]])
        else:
            self.curve.clear_points()
            self.fill.clear_points()
        set_polyline(self.head, [xs[-1], xs[-1]], [self.box.bottom, self.box.top])
        self.dot.move_to([xs[-1], ys[-1], 0])
        self.fill.set_fill(opacity=0.45 * alpha)
        self.curve.set_stroke(opacity=alpha)
        self.head.set_stroke(opacity=0.55 * alpha)
        self.dot.set_fill(opacity=alpha).set_stroke(opacity=alpha)


def pictures_panels(store, tv, label=str) -> dict:
    """A store of whole pictures at work: pictures in, how full it is, pictures out (one axis), a gauge and a television."""
    return {
        "screen": bp.small_screen(tv), "gauge": bp.store_gauge(store, box=kl.PICTURE_GAUGE),
        "came": PictureStrip("came", store, kl.CAME, "Pictures off the tape", layout.HEADING_Y, sent=False, label=label),
        "level": LevelChart(store),
        "sent": PictureStrip("sent", store, kl.SENT, "Pictures sent on", kl.SENT_HEADING_Y, sent=True, label=label,
                             legend_y=kl.LEGEND_Y),
    }


# ----------------------------------------------------- a recording, and a grid

class RecordingTrace(ScopeTrace):
    """The recording, a stretch at a time, with a mark under every sync pulse the program has found.

    Until the program starts, the recording is still being made: the
    signal comes in at the right-hand end, under a dot, and slides to the
    left. From then on a stretch is drawn whole and stands still. While
    the program looks for sync pulses a line crosses the stretch, leaving
    a mark under each pulse it passes. While it redraws, a line and a dot
    show where in the recording it is reading.
    """

    name = "recording"
    MARK = 0.11              # half the width of a mark

    def __init__(self, program, recording, box: Box = kl.RECORDING, axis: AxisMap = kl.RECORDING_AXIS,
                 heading: str = "The recording", heading_y: float = layout.HEADING_Y):
        super().__init__(box, OffTape(recording, program.capture.deck), axis, tl.ire_axis(box), window=program.width,
                         t_start=-math.inf, dividers=False, label_x=tl.IRE_LABEL_X, color=style.SIGNAL)
        self.program = program
        self._add_text("heading0", style.put(style.label(heading, size=style.SIZE_HEADING), box.left, heading_y))
        self.found = path(style.TEXT, 0, fill=1.0)
        self.scan = path(style.TEXT, 2.4)
        self.dynamic.remove(self.head, self.dot)
        self.dynamic.add(self.found, self.scan, self.head, self.dot)

    def window_start(self, tau: float) -> float:
        """The place in the recording drawn at the plot's left edge."""
        return self.program.window(tau)[0]

    def marks(self, tau: float) -> list[float]:
        """Scene x of the mark under each sync pulse found so far in this stretch."""
        start = self.window_start(tau)
        return [float(self.time_axis(c - start)) for c in self.program.found(tau)]

    def scan_x(self, tau: float) -> float:
        """Scene x the search for sync pulses has reached."""
        return float(self.time_axis(self.program.scan_at(tau) - self.window_start(tau)))

    def read_x(self, tau: float) -> float:
        """Scene x of the place in the recording being read as a line is redrawn."""
        return float(self.time_axis(self.program.read_at(tau) - self.window_start(tau)))

    def refresh(self, tau: float) -> None:
        alpha = self.alpha.get_value()
        start, end = self.program.window(tau)
        self._draw(self.trace, self.bursts, start, end, start)
        self.old_trace.clear_points()
        self.old_bursts.clear_points()
        y, m = self.box.bottom + 0.13, self.MARK
        set_polygons(self.found, [[(x - m, y - 0.8 * m), (x + m, y - 0.8 * m), (x, y + 0.8 * m)] for x in self.marks(tau)])
        step = self.program.step(tau)
        finding = step == "find"
        x = self.scan_x(tau)
        set_polyline(self.scan, [x, x], [self.box.bottom, self.box.top])
        # The dot: on the signal just arriving while the recording is made, then where the program is reading.
        at = end if step == "record" else self.program.read_at(tau)
        x = float(self.time_axis(at - start))
        set_polyline(self.head, [x, x], [self.box.bottom, self.box.top])
        self.dot.move_to([x, self.ire_axis(float(self.model.level(at))), 0])
        self.trace.set_stroke(opacity=alpha)
        self.bursts.set_fill(opacity=0.55 * alpha)
        self.found.set_fill(opacity=alpha)
        self.scan.set_stroke(opacity=0.9 * alpha if finding else 0.0)
        reading = 0.0 if finding else alpha
        self.head.set_stroke(opacity=0.55 * reading)
        self.dot.set_fill(opacity=reading).set_stroke(opacity=reading)


class Joins(Panel):
    """Each line's way from the recording to the grid: from between its two sync pulses above to between two marks below.

    A line is joined up once the pulses at both its ends have been found.
    The join of the line being redrawn fills as the line is drawn; those
    already done stay filled. Above, the joins are as uneven as the lines
    arrived; below, they are all the same width.
    """

    name = "joins"
    PAD = 0.05               # from the frame to the joins, above and below
    GAP = 0.02               # between neighboring joins

    def __init__(self, program, box: Box = kl.JOINS, heading: str = "Each line to its place",
                 heading_y: float = kl.JOINS_HEADING_Y, top_axis: AxisMap = kl.RECORDING_AXIS,
                 bottom_axis: AxisMap = kl.GRID_AXIS):
        super().__init__()
        self.program, self.box, self.top_axis, self.bottom_axis = program, box, top_axis, bottom_axis
        self._add_frame("frame", frame(box))
        self._add_text("heading0", style.put(style.label(heading, size=style.SIZE_HEADING), box.left, heading_y))
        self.edges = path(style.MUTED, 1.6)
        self.done = path(style.STEADY, 0, fill=0.30)
        self.dynamic.add(self.done, self.edges)

    def joins(self, tau: float) -> list[tuple[int, float, float, float, float, str]]:
        """[(line, scene x of its two ends in the recording, of its two ends on the grid, "found", "now" or "done")]."""
        program = self.program
        start, first, grid = program.window(tau)[0], program.first_line(tau), program.grid(tau)
        found = program.found(tau)
        redrawing = program.step(tau) == "redraw"
        out = []
        for i in range(min(program.lines, len(found) - 1)):
            state = "done" if grid >= first + i + 1 else "now" if redrawing and grid >= first + i else "found"
            out.append((first + i, float(self.top_axis(found[i] - start)), float(self.top_axis(found[i + 1] - start)),
                        float(self.bottom_axis(float(i))), float(self.bottom_axis(float(i + 1))), state))
        return out

    def refresh(self, tau: float) -> None:
        alpha = self.alpha.get_value()
        program, top, bottom, gap = self.program, self.box.top - self.PAD, self.box.bottom + self.PAD, self.GAP
        outlines, filled = [], []
        for line, t0, t1, b0, b1, state in self.joins(tau):
            corners = [(t0 + gap, top), (t1 - gap, top), (b1 - gap, bottom), (b0 + gap, bottom)]
            outlines += [(corners[i], corners[(i + 1) % 4]) for i in range(4)]
            if state == "done":
                filled.append(corners)
            elif state == "now":                                # as far as the line has been redrawn
                read = float(self.top_axis(program.read_at(tau) - program.window(tau)[0]))
                drawn = float(self.bottom_axis(program.grid(tau) - program.first_line(tau)))
                if read - gap > t0 + gap and drawn - gap > b0 + gap:
                    filled.append([(t0 + gap, top), (min(read, t1 - gap), top), (min(drawn, b1 - gap), bottom), (b0 + gap, bottom)])
        set_segments(self.edges, outlines)
        set_polygons(self.done, filled)
        self.edges.set_stroke(opacity=0.9 * alpha)
        self.done.set_fill(opacity=0.30 * alpha)


class GridTrace(tp.OffTapeTrace):
    """The signal as the program redraws it: plotted against the grid, a mark at each place a line is to start.

    Its axis is the grid, not time: the program fills it in at its own
    speed, one line each line period of the clock once the sync pulses are
    found. The stretch before stays on, dimmed, until it is drawn over.
    """

    def __init__(self, program, recording, box: Box = kl.GRID, axis: AxisMap = kl.GRID_AXIS,
                 heading: str = "Redrawn on an even grid", heading_y: float = kl.GRID_HEADING_Y,
                 legend_y: float | None = kl.LEGEND_Y):
        super().__init__(box, OffTape(recording, program.capture), axis, tl.ire_axis(box), window=float(program.lines),
                         t_start=-math.inf, dividers=False, label_x=tl.IRE_LABEL_X, beat=True, heading=heading,
                         heading_y=heading_y, color=style.STEADY, name="grid")
        self.program = program
        if legend_y is not None:
            def sample(color):
                line = path(color, 3.0)
                set_polyline(line, [-0.2, 0.2], [0.0, 0.0])
                return line
            _legend(self, box.left + 0.05, legend_y, [(self._beat_mark(0.0, 0.0), "the even grid"),
                                                      (sample(style.SIGNAL), "as recorded"), (sample(style.STEADY), "redrawn")])

    def refresh(self, tau: float) -> None:
        super().refresh(self.program.grid(tau))


STEPS = [("find", "Finding", "every sync pulse", style.SIGNAL), ("redraw", "Redrawing", "one line at a time", style.STEADY)]


def steps_column(program, box: Box = kl.STEPS, heading: str = "The program is") -> tp.ChipColumn:
    """Two lamps: is the program finding sync pulses, or redrawing lines?"""
    return tp.ChipColumn("steps", box, heading, STEPS, program.step, heading_y=layout.HEADING_Y,
                         pitch=tp.ChipColumn.CHIP_HEIGHT + 0.28)


def recording_panels(program, recording) -> dict:
    """A program at work on a recording: what it is doing, the recording, each line's way to its place, and the grid."""
    return {"steps": steps_column(program), "recording": RecordingTrace(program, recording), "joins": Joins(program),
            "grid": GridTrace(program, recording)}


# -------------------------------------------------------------------- the card

class LadderCard(Card):
    """The kinds of corrector as a ladder, smallest store first: what each stores, what it keeps time to, what it does past its range.

    The heads come first, then a rung at a time. Sources, by rung (PDF
    pages; see the project plan's table): Ampex "Videotape Recording"
    (1986) p.79 and p.112; the same p.81 with the TBC-6 manual (PAL
    edition) p.24, p.51 and p.53; Ampex p.92; the decode_projects entry of
    the reference index (910 samples a line, a line with no usable pulse
    placed by its neighbors).
    """

    name = "ladder"
    HEADING = "Kinds of time base corrector, smallest store first"
    HEADS = ("", "It stores", "It keeps time to", "Past its range")
    # (main line, second line) for each column
    RUNGS = [
        (("Adjustable delay", "the first correctors"), ("a sliver of a line", "a millionth of a second"),
         ("the studio's beat", "the machine is steered"), ("the rest gets through", "")),
        (("Studio corrector", "with a steered machine"), ("1 to 32 lines", ""),
         ("the studio's beat", "the machine is steered"), ("lines are sent twice", "or left out")),
        (("Frame synchronizer", "for any source"), ("a whole picture", ""),
         ("the studio's beat", "the source runs free"), ("a picture is sent twice", "or left out")),
        (("Software", "on a recording, later"), ("the whole recording", ""),
         ("its own even grid", "910 points to a line"), ("a lost pulse is placed", "by its neighbors")),
    ]

    def __init__(self):
        super().__init__()
        xs, top, pitch = kl.LADDER_X, kl.LADDER_TOP, kl.LADDER_PITCH
        self._text(0, "heading", style.put(style.label(self.HEADING, size=style.SIZE_CAPTION), xs[0], top + 1.45))
        for j, (head, x) in enumerate(zip(self.HEADS, xs)):
            if head:
                self._text(0, f"head{j}", style.put(style.label(head, size=style.SIZE_HEADING, color=style.MUTED), x, top + 0.72))
        for i, rung in enumerate(self.RUNGS):
            y = top - i * pitch
            self._draw(i + 1, _segment(xs[0], y + 0.46, layout.SAFE_X, y + 0.46, color=style.PANEL, px=1.2))
            for j, ((main, second), x) in enumerate(zip(rung, xs)):
                size = style.SIZE_HEADING if j == 0 else style.SIZE_LABEL
                self._text(i + 1, f"rung{i}_{j}", style.put(style.label(main, size=size), x, y))
                if second:
                    self._text(i + 1, f"rung{i}_{j}b", style.put(style.label(second, size=style.MIN_FONT, color=style.MUTED),
                                                                x, y - kl.LADDER_SUB))
