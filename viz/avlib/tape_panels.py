"""Panels for the tape chapter: the drum, the tape laid flat, the stripe as a ruler, and what comes off it.

Every panel only draws: where things are comes from the one `Deck` (and the
models built on it) at the clock time it is given, on the grid in
`tape_layout`. Panels that share an axis are handed the same `AxisMap`.
"""

from __future__ import annotations

import math

import numpy as np
from manim import ImageMobject, Polygon, Rectangle, config
from manim.constants import RESAMPLING_ALGORITHMS

from . import layout, ntsc, style
from . import tape_layout as tl
from .charts import ScopeTrace, _dot, _rule
from .draw import Panel, arrow, frame, path, set_polygons, set_polyline, set_rects, set_segments, stroke
from .layout import AxisMap, Box
from .qa import LintItem
from .raster import AE, AS, phase_of_x
from .table import Chip

HEAD_COLORS = (style.FIELD1, style.FIELD2)      # head A and head B: each writes the field of the same colour
HEAD_NAMES = ("head A", "head B")
TAPE_FILL, TAPE_EDGE = "#3A2E22", "#8A7256"     # the tape itself
LANE_FILL = "#2A2119"                           # the strip along its edge that carries the control track
DRUM_FILL, DRUM_CAP = "#1C2531", "#28344A"
ON_TIME = 0.015                                 # a line within this many line periods of the beat counts as on time


def times(factor: float) -> str:
    """A speed as a word beside "normal": half, double, or a figure such as 1.5x."""
    return {0.5: "half", 2.0: "double"}.get(float(factor), f"{factor:g}\u00d7")


def _rgb(colour: str) -> np.ndarray:
    c = colour.lstrip("#")
    return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], dtype=float)


def _clip(corners: np.ndarray, axis: int, bound: float, keep_below: bool) -> np.ndarray:
    """Cut a convex polygon (n, 2) along the line x = bound (axis 0) or y = bound (axis 1), keeping one side."""
    if len(corners) == 0:
        return corners
    inside = corners[:, axis] <= bound if keep_below else corners[:, axis] >= bound
    out = []
    for i in range(len(corners)):
        a, b, j = corners[i], corners[(i + 1) % len(corners)], (i + 1) % len(corners)
        if inside[i]:
            out.append(a)
        if inside[i] != inside[j]:
            out.append(a + (bound - a[axis]) / (b[axis] - a[axis]) * (b - a))
    return np.array(out, dtype=float).reshape(-1, 2)


def _strip_image(box: Box, rows: int = 2) -> tuple[ImageMobject, int]:
    """An image filling `box`, one pixel column per screen pixel, to be given colours on every refresh."""
    width = max(2, int(round(box.width * config.pixel_height / config.frame_height)))
    image = ImageMobject(np.zeros((rows, width, 4), dtype=np.uint8))
    image.set_resampling_algorithm(RESAMPLING_ALGORITHMS["linear"])
    image.stretch_to_fit_width(box.width).stretch_to_fit_height(box.height).move_to([box.cx, box.cy, 0])
    return image, width


# ---------------------------------------------------------------------- drum

class DrumView(Panel):
    """The drum seen from the front, a little from above: two heads going round, the tape wrapped half-way on a slant.

    A head is on the tape while it crosses the front, left to right. Because
    the tape is wrapped on a slant, the head starts at the tape's bottom edge
    and leaves at its top edge. The other head is on its way round the back.
    """

    name = "drum"
    R, RIM, TAPE_W, LEAD = 0.85, 0.12, 0.50, 0.38     # drum radius, how far the rims bulge, tape width, tape shown each side

    def __init__(self, deck, box: Box = tl.DRUM, heading: str = "Spinning drum"):
        super().__init__()
        self.deck, self.box = deck, box
        self.cx = cx = box.cx
        self.y0, self.y1 = box.bottom + 0.51, box.top - 0.20          # the drum's bottom and top rims
        self.eq_y = eq = (self.y0 + self.y1) / 2                      # the height the heads go round at
        R, rim, w = self.R, self.RIM, self.TAPE_W
        self._add_frame("frame", frame(box))
        self._add_text("heading0", style.put(style.label(heading, size=style.SIZE_HEADING), box.left, layout.HEADING_Y))

        around = np.linspace(0.0, math.pi, 25)
        lower = [(cx - R * math.cos(a), self.y0 - rim * math.sin(a)) for a in around]         # the front of the bottom rim
        self.body = path(style.PANEL, 1.5, fill=1.0).set_fill(color=DRUM_FILL)
        set_polygons(self.body, [[*lower, (cx + R, self.y1), (cx - R, self.y1)]])
        cap = path(style.PANEL, 1.5, fill=1.0).set_fill(color=DRUM_CAP)
        whole = np.linspace(0.0, 2 * math.pi, 49)[:-1]
        set_polygons(cap, [[(cx + R * math.cos(a), self.y1 + rim * math.sin(a)) for a in whole]])
        ring = path(style.PANEL, 1.2)                                                         # the heads' path round the front
        set_polyline(ring, *zip(*[(cx - R * math.cos(a), eq - rim * math.sin(a)) for a in around]))

        s = np.linspace(0.0, 1.0, 25)
        low, high = self.tape_edges(s)
        x = cx + R * np.sin(math.pi * (s - 0.5))
        wrap = path(TAPE_EDGE, 1.5, fill=0.94).set_fill(color=TAPE_FILL)
        set_polygons(wrap, [[*zip(x, low), *zip(x[::-1], high[::-1])]])
        leads = path(TAPE_EDGE, 1.5, fill=0.94).set_fill(color=TAPE_FILL)
        set_rects(leads, [(cx - R - self.LEAD, cx - R, eq, eq + w), (cx + R, cx + R + self.LEAD, eq - w, eq)])
        self.static.add(leads, self.body, ring, wrap, cap)

        legend_y = box.bottom + 0.13
        for head, x0 in enumerate((box.left + 0.22, box.cx + 0.12)):
            self.static.add(_dot(HEAD_COLORS[head], 0.075).move_to([x0, legend_y + 0.105, 0]))
            self._add_text(f"legend{head}", style.put(style.label(HEAD_NAMES[head], size=style.MIN_FONT, color=style.MUTED),
                                                      x0 + 0.17, legend_y), "drum:frame")

        self.spoke = path(style.MUTED, 2.0)                # across the top of the drum, from one head to the other: no dots
        #                                                    on it, or the drum would seem to carry four heads
        self.trail = path(style.TEXT, 3.5)                 # the stripe the head on the tape has traced so far
        self.back = _dot(style.TEXT, 0.08)
        self.front = _dot(style.TEXT, 0.095)
        self.dynamic.add(self.spoke, self.back, self.trail, self.front)

    def tape_edges(self, s):
        """The tape's bottom and top edge (scene y) where a head that is `s` of the way across the front meets it."""
        low = self.eq_y - self.TAPE_W * s - self.RIM * np.cos(math.pi * (s - 0.5))
        return low, low + self.TAPE_W

    def head_angle(self, tau: float, head: int) -> float:
        """How far round the drum a head is, in radians: -90 degrees is the left edge, 0 the middle of the front."""
        return math.pi * (float(self.deck.passes(tau)) - 0.5 + head)

    def on_front(self, tau: float, head: int) -> bool:
        return int(self.deck.head(tau)) == head

    def head_xy(self, tau: float, head: int, y: float | None = None) -> tuple[float, float]:
        angle = self.head_angle(tau, head)
        y = self.eq_y if y is None else y
        return self.cx + self.R * math.sin(angle), y - self.RIM * math.cos(angle)

    def refresh(self, tau: float) -> None:
        alpha = self.alpha.get_value()
        on_tape = int(self.deck.head(tau))
        sweep = float(self.deck.sweep(tau))
        self.front.move_to([*self.head_xy(tau, on_tape), 0]).set_fill(color=HEAD_COLORS[on_tape], opacity=alpha)
        self.front.set_stroke(opacity=alpha)
        self.back.move_to([*self.head_xy(tau, 1 - on_tape), 0]).set_fill(color=HEAD_COLORS[1 - on_tape], opacity=0.4 * alpha)
        self.back.set_stroke(opacity=0.4 * alpha)
        s = np.linspace(0.0, sweep, max(2, int(24 * sweep) + 2))
        angle = math.pi * (s - 0.5)
        set_polyline(self.trail, self.cx + self.R * np.sin(angle), self.eq_y - self.RIM * np.cos(angle))
        self.trail.set_stroke(color=HEAD_COLORS[on_tape], opacity=alpha)
        ends = [self.head_xy(tau, head, self.y1) for head in (0, 1)]
        set_polyline(self.spoke, *zip(*ends))
        self.spoke.set_stroke(opacity=0.8 * alpha)


# ----------------------------------------------------------------- flat tape

class TapeView(Panel):
    """The tape laid flat: slanted stripes side by side, creeping to the right under the head's fixed path.

    The head climbs the same slanted path on every pass. In one pass the tape
    creeps one stripe's width, so each pass lands beside the last. Stripes
    are coloured by the head that wrote them. The bright line is where on the
    tape the head has been during this pass: along one stripe when tape and
    drum are in step, across several when they are not.

    `written_from` is the time recording began: nothing is on the tape
    before the stripe being written then. Leave it out for a recorded tape.
    It may be set later; until then give infinity, for a blank tape.
    """

    name = "tape"

    def __init__(self, deck, written_from: float | None = None, box: Box = tl.TAPE, heading: str = "Tape, laid flat"):
        super().__init__()
        self.deck, self.box, self.written_from = deck, box, written_from
        self._add_frame("frame", frame(box))
        self._add_text("heading0", style.put(style.label(heading, size=style.SIZE_HEADING), box.left, tl.TAPE_HEADING_Y))
        band = Rectangle(width=tl.BAND.width, height=tl.BAND.height, fill_color=TAPE_FILL, fill_opacity=1.0,
                         stroke_color=TAPE_EDGE, stroke_width=stroke(1.5)).move_to([tl.BAND.cx, tl.BAND.cy, 0])
        self.static.add(band)
        note_y = box.bottom + 0.11
        note = style.put(style.label("the tape creeps this way", size=style.MIN_FONT, color=style.MUTED), box.left + 0.12, note_y)
        self._add_text("creeps", note, "tape:frame")
        self._add_mark("creeps arrow", arrow((note.get_right()[0] + 0.14, note_y + 0.09), (note.get_right()[0] + 0.62, note_y + 0.09)),
                       "tape:frame")

        self.stripes = (path(HEAD_COLORS[0], 0, fill=0.42), path(HEAD_COLORS[1], 0, fill=0.42))
        self.scan = path(style.TEXT, 1.3)                  # the path the head climbs on every pass
        set_polyline(self.scan, [tl.SCAN_X0, tl.SCAN_X0 + tl.SCAN_RUN], [tl.VIDEO.bottom, tl.VIDEO.top])
        self.done = path(style.TEXT, 5.0)                  # where on the tape the head has been this pass
        self.head = _dot(style.TEXT, 0.095)
        self.dynamic.add(*self.stripes, self.scan, self.done, self.head)

    # -- geometry, all from the deck

    def head_xy(self, tau: float) -> tuple[float, float]:
        s = float(self.deck.sweep(tau))
        return tl.SCAN_X0 + s * tl.SCAN_RUN, tl.VIDEO.bottom + s * tl.VIDEO.height

    def stripe_x(self, n: int, s: float, tau: float) -> float:
        """Scene x of the middle of stripe `n`, `s` of the way from its bottom end to its top, at time tau."""
        return tl.SCAN_X0 + tl.PITCH * (float(self.deck.pitches(tau)) - n) + s * (tl.SCAN_RUN - tl.PITCH)

    def stripe_under_head(self, tau: float) -> int:
        """Which stripe the head is over (or nearest to)."""
        return int(math.floor(float(self.deck.passes(tau))) + float(self.deck.slip(tau)))

    def _stripe(self, n: int, tau: float) -> np.ndarray:
        half = (tl.PITCH - tl.STRIPE_GAP) / 2
        x0, x1 = self.stripe_x(n, 0.0, tau), self.stripe_x(n, 1.0, tau)
        corners = np.array([(x0 - half, tl.VIDEO.bottom), (x0 + half, tl.VIDEO.bottom), (x1 + half, tl.VIDEO.top),
                            (x1 - half, tl.VIDEO.top)])
        return _clip(_clip(corners, 0, tl.BAND.left, False), 0, tl.BAND.right, True)

    def refresh(self, tau: float) -> None:
        alpha, deck = self.alpha.get_value(), self.deck
        passes, pitches = float(deck.passes(tau)), float(deck.pitches(tau))
        on_tape = int(deck.head(tau))
        head_x, head_y = self.head_xy(tau)
        # Stripes whose slanted length reaches into the band.
        newest = math.floor(pitches + (tl.SCAN_X0 - tl.BAND.left + tl.SCAN_RUN) / tl.PITCH) + 1
        oldest = math.ceil(pitches - (tl.BAND.right - tl.SCAN_X0) / tl.PITCH) - 1
        recording = self.written_from is not None
        begun = recording and tau >= self.written_from
        first = part = None
        if begun:                                          # recording: nothing later than the stripe being written exists yet
            newest = min(newest, math.floor(passes))
            first = math.floor(float(deck.passes(self.written_from)))
            part = tl.VIDEO.bottom + float(deck.sweep(self.written_from)) * tl.VIDEO.height     # where on that stripe it began
            oldest = max(oldest, first)
        elif recording:                                    # and before it starts the tape is blank
            newest = oldest - 1
        polygons = ([], [])
        for n in range(oldest, newest + 1):
            corners = self._stripe(n, tau)
            if begun:
                if n == math.floor(passes):
                    corners = _clip(corners, 1, head_y, True)
                if n == first:
                    corners = _clip(corners, 1, part, False)
            polygons[n % 2].append(corners)
        for curve, found in zip(self.stripes, polygons):
            set_polygons(curve, found)
            curve.set_fill(opacity=0.42 * alpha)

        # Where the head has been on the tape during this pass, carried along with the tape since.
        start = math.floor(passes)
        if recording and not begun:
            self.done.clear_points()
        else:
            since = max(start, float(deck.passes(self.written_from))) if begun else start
            s = np.linspace(since - start, passes - start, max(2, int(24 * (passes - since)) + 2))
            then = deck.drum.when(deck.field_len * (start + s))
            x = tl.SCAN_X0 + s * tl.SCAN_RUN + tl.PITCH * (pitches - deck.pitches(then))
            keep = (x >= tl.BAND.left) & (x <= tl.BAND.right)
            set_polyline(self.done, x[keep], tl.VIDEO.bottom + s[keep] * tl.VIDEO.height)
        self.done.set_stroke(color=HEAD_COLORS[on_tape], opacity=alpha)
        self.scan.set_stroke(opacity=0.45 * alpha)
        self.head.move_to([head_x, head_y, 0]).set_fill(color=HEAD_COLORS[on_tape], opacity=alpha).set_stroke(opacity=alpha)


class ControlTrack(Panel):
    """Ticks along the tape's bottom edge, one for each turn of the drum, and the fixed head that reads them.

    The ticks ride on the tape. With tape and drum in step, one passes the
    control head each time head A starts a stripe.
    """

    name = "control"
    INSET = 0.05

    def __init__(self, deck):
        super().__init__()
        self.deck = deck
        lane = Rectangle(width=tl.LANE.width - 0.04, height=tl.LANE.height - 0.04, fill_color=LANE_FILL, fill_opacity=1.0,
                         stroke_width=0).move_to([tl.LANE.cx, tl.LANE.cy, 0])
        self.static.add(lane)
        label = style.put(style.label("reads the ticks", size=style.MIN_FONT, color=style.MUTED), tl.CONTROL_HEAD_X,
                          tl.TAPE.bottom + 0.11, anchor="center")
        self._add_text("label", label, "tape:frame")
        self.ticks = path(style.TEXT, 3.0)
        self.reader = Rectangle(width=0.20, height=tl.LANE.height + 0.10, stroke_color=style.TEXT, stroke_width=stroke(2.0),
                                fill_color=style.TEXT, fill_opacity=0.0).move_to([tl.CONTROL_HEAD_X, tl.LANE.cy, 0])
        self.dynamic.add(self.ticks, self.reader)

    def tick_xs(self, tau: float) -> np.ndarray:
        """Scene x of every tick now on the visible tape."""
        offset = tl.PITCH * float(self.deck.pitches(tau))
        spacing = 2 * tl.PITCH
        lo, hi = tl.LANE.left + self.INSET, tl.LANE.right - self.INSET
        j = np.arange(math.ceil((tl.CONTROL_HEAD_X + offset - hi) / spacing), math.floor((tl.CONTROL_HEAD_X + offset - lo) / spacing) + 1)
        return tl.CONTROL_HEAD_X + offset - spacing * j

    def refresh(self, tau: float) -> None:
        alpha = self.alpha.get_value()
        xs = self.tick_xs(tau)
        set_segments(self.ticks, [((x, tl.LANE.bottom + 0.07), (x, tl.LANE.top - 0.07)) for x in xs])
        self.ticks.set_stroke(opacity=0.9 * alpha)
        near = float(np.min(np.abs(xs - tl.CONTROL_HEAD_X))) if xs.size else math.inf
        flash = float(np.clip(1.0 - near / 0.10, 0.0, 1.0))               # lights as a tick goes under it
        self.reader.set_fill(opacity=0.75 * flash * alpha).set_stroke(opacity=alpha)


# -------------------------------------------------------------- signal plots

class OffTapeTrace(ScopeTrace):
    """The signal coming off the tape, with noise where the head is off its stripe.

    `ghost` is a model of the signal as it should be: it is drawn faintly
    across the whole window, so the live trace can be seen falling behind
    it. It takes the place of the previous sweep, which is then not kept:
    three traces at once cannot be told apart. `beat` adds a mark at each
    whole line period, where each line ought
    to begin; a mark brightens as the write-head passes it. `legend_y` puts
    a key to these under the plot; `legend` is the traces it names, as
    [(color, words)], when that is not just this plot's own.

    Where the signal says a gap has been patched on its way here
    (`patched_spans`), a band in the trace's color is laid behind the trace.
    """

    NOISE_STEP = 0.03           # line periods between the points of the noise
    PATCH = 0.2                 # how strongly a patched stretch is tinted

    def __init__(self, box: Box, signal, time_axis: AxisMap, ire_axis: AxisMap, window: float, t_start: float = 0.0,
                 dividers: bool = True, label_x: float | None = None, ghost=None, beat: bool = False,
                 legend_y: float | None = None, heading: str | None = "Signal off the tape",
                 heading_y: float = layout.HEADING_Y, color: str = style.SIGNAL, legend=None, name: str | None = None):
        if name:
            self.name = name                               # a stage with two plots must tell them apart
        super().__init__(box, signal, time_axis, ire_axis, window=window, t_start=t_start, dividers=dividers,
                         label_x=label_x, color=color)
        self.legend = [(color, "off the tape")] if legend is None else list(legend)
        if heading:
            self._add_text("heading0", style.put(style.label(heading, size=style.SIZE_HEADING), box.left, heading_y))
        self.reference = ghost
        self.noise_cover, self.old_noise_cover = path(style.SURFACE, 0, fill=1.0), path(style.SURFACE, 0, fill=1.0)
        self.noise, self.old_noise = path(color, 1.6), path(color, 1.6)
        self.patches = path(color, 0, fill=self.PATCH)
        self.dynamic.add_to_back(self.patches)
        self.dynamic.remove(self.head, self.dot)
        self.dynamic.add(self.old_noise_cover, self.old_noise, self.noise_cover, self.noise, self.head, self.dot)
        self.ghost = self.beat_marks = None
        if ghost is not None:
            self.ghost = path(style.TEXT, 2.0)
            self.dynamic.add_to_back(self.ghost)
        if beat:
            self.beat_marks = []
            for k in range(int(round(window)) + 1):
                x = time_axis(float(k))
                self.static.add(_rule(x, box.bottom, x, box.top, opacity=0.7))
                self.beat_marks.append(self._beat_mark(x, box.top - 0.11))
            self.dynamic.add(*self.beat_marks)
        if legend_y is not None:
            self._legend(legend_y)

    @staticmethod
    def _beat_mark(x: float, y: float, size: float = 0.13) -> Polygon:
        return Polygon([x - size, y + size * 0.8, 0], [x + size, y + size * 0.8, 0], [x, y - size * 0.8, 0],
                       fill_color=style.TEXT, fill_opacity=1.0, stroke_width=0)

    def _legend(self, y: float) -> None:
        x = self.box.left + 0.05
        entries = []
        if self.beat_marks is not None:
            entries.append((self._beat_mark(0.0, 0.0), "the steady beat"))
        if self.ghost is not None:
            sample = path(style.TEXT, 2.0, opacity=0.4)
            entries.append((set_polyline(sample, [-0.2, 0.2], [0.0, 0.0]) or sample, "on time"))
        for color, words in self.legend:
            sample = path(color, 3.0)
            entries.append((set_polyline(sample, [-0.2, 0.2], [0.0, 0.0]) or sample, words))
        for i, (mark, text) in enumerate(entries):
            mark.move_to([x + 0.2, y + 0.1, 0])
            word = style.put(style.label(text, size=style.MIN_FONT, color=style.MUTED), x + 0.52, y)
            self.static.add(mark)
            self._add_text(f"legend{i}", word)
            x = word.get_right()[0] + 0.55

    def _noise_shapes(self, t0: float, t1: float, origin: float):
        """Cover rectangles and jagged strokes for the noise between t0 and t1, drawn against `origin`."""
        rects, strokes = [], []
        if not t1 > t0:
            return rects, strokes
        mid = (self.ire_axis(ntsc.IRE_WHITE) + self.ire_axis(ntsc.IRE_SYNC)) / 2
        swing = (self.ire_axis(ntsc.IRE_WHITE) - self.ire_axis(ntsc.IRE_SYNC)) / 2
        for a, b in self.model.noise_spans(t0, t1):
            rects.append((self.time_axis(a - origin), self.time_axis(b - origin), self.box.bottom + 0.03, self.box.top - 0.03))
            k = np.arange(math.ceil(a / self.NOISE_STEP), math.floor(b / self.NOISE_STEP) + 1)
            if k.size < 2:
                continue
            scatter = np.modf(np.sin(k * 12.9898) * 43758.5453)[0]          # the same at a given moment whenever it is drawn
            x, y = self.time_axis(k * self.NOISE_STEP - origin), mid + swing * scatter
            strokes += [((x[i], y[i]), (x[i + 1], y[i + 1])) for i in range(k.size - 1)]
        return rects, strokes

    def refresh(self, tau: float) -> None:
        super().refresh(tau)
        alpha = self.alpha.get_value()
        start = self.window_start(tau)
        keep_old = self.ghost is None
        if not keep_old:
            self.old_trace.clear_points()
            self.old_bursts.clear_points()
        if hasattr(self.model, "noise_spans"):
            now = self._noise_shapes(max(start, self.t_start), tau, start)
            old = self._noise_shapes(max(tau + self.GAP - self.window, self.t_start),
                                     start if keep_old and not self.SLIDING else -np.inf, start - self.window)
            for (rects, strokes), cover, noise, strength in ((now, self.noise_cover, self.noise, 0.95),
                                                             (old, self.old_noise_cover, self.old_noise, 0.35)):
                set_rects(cover, rects)
                set_segments(noise, strokes)
                cover.set_fill(opacity=alpha)
                noise.set_stroke(opacity=strength * alpha)
        patched = getattr(self.model, "patched_spans", lambda t0, t1: [])(max(start, self.t_start), tau)
        set_rects(self.patches, [(self.time_axis(a - start), self.time_axis(b - start), self.box.bottom + 0.03,
                                  self.box.top - 0.03) for a, b in patched])
        self.patches.set_fill(opacity=self.PATCH * alpha)
        if self.ghost is not None:
            times, values = self.reference.waveform_vertices(start, start + self.window)
            set_polyline(self.ghost, self.time_axis(times - start), self.ire_axis(values))
            self.ghost.set_stroke(opacity=0.38 * alpha)
        if self.beat_marks is not None:
            into = tau - start
            for k, mark in enumerate(self.beat_marks):
                since = into - k if k < len(self.beat_marks) - 1 or into > 0.5 else into       # the last mark is the first, again
                glow = math.exp(-since / 0.18) if since >= 0 else 0.0
                mark.set_fill(opacity=(0.45 + 0.55 * glow) * alpha)


class StripeRuler(Panel):
    """A stripe laid out straight: the recorded lines in a row, and the head reading along them.

    The window is `window` line lengths of tape. The head moves across it
    and wraps, as the write-head of the plot underneath does, and the two
    share one axis: with nothing wrong the head is directly over the signal
    it is reading. Tape that has been stretched shows as longer cells.

    The head here is drawn in one neutral color, not in the color of the
    head that is on the tape: the window is shorter than a stripe, so the
    heads change over part-way along it, and a change of color there would
    look like a second head arriving in the middle of one stripe.
    """

    name = "ruler"
    SYNC, BLANK, BLACK = "#06080B", "#18202A", "#2A323D"      # how the parts of a line that are not picture are shown

    def __init__(self, deck, recording, axis: AxisMap = tl.RULER_AXIS, box: Box = tl.RULER,
                 window: float = tl.RULER_LINES, heading: str = "Along the stripe"):
        super().__init__()
        self.deck, self.recording, self.axis, self.box, self.window = deck, recording, axis, box, float(window)
        self._add_frame("frame", frame(box))
        self._add_text("heading0", style.put(style.label(heading, size=style.SIZE_HEADING), box.left, layout.HEADING_Y))
        self.strip = Box(axis(0.0), axis(self.window), box.bottom + 0.34, box.top - 0.12)
        self.rail_y = box.bottom + 0.17
        self.static.add(_rule(self.strip.left, self.rail_y, self.strip.right, self.rail_y, px=2.0))
        self.image, self._w = _strip_image(self.strip)
        self._lengths = axis.inverse(self.strip.left + (np.arange(self._w) + 0.5) / self._w * self.strip.width)
        self.edges = path(style.TEXT, 1.6)                 # where each recorded line begins
        self.read = path(style.TEXT, 4.0)                  # how far along this stretch the head has read
        self.hair = path(style.TEXT, 1.5)
        self.head = _dot(style.TEXT, 0.095)
        self.dynamic.add(self.image, self.edges, self.read, self.hair, self.head)

    def window_start(self, tau: float) -> float:
        """The length along the tape drawn at the ruler's left end when the clock reads tau."""
        return self.window * math.floor(float(self.deck.travel(tau)) / self.window + 1e-9)

    def head_x(self, tau: float) -> float:
        return float(self.axis(float(self.deck.travel(tau)) - self.window_start(tau)))

    def x_of(self, sigma: float, tau: float) -> float:
        """Where the recorded moment `sigma` is drawn when the clock reads tau."""
        return float(self.axis(float(self.deck.place(sigma)) - self.window_start(tau)))

    def _colors(self, level: np.ndarray) -> np.ndarray:
        picture = np.clip((level - ntsc.IRE_BLACK) / (ntsc.IRE_WHITE - ntsc.IRE_BLACK), 0.0, 1.0)[:, None]
        out = _rgb(self.BLACK) + (_rgb(style.PHOSPHOR) - _rgb(self.BLACK)) * picture
        out[level < ntsc.IRE_BLACK - 1e-6] = _rgb(self.BLANK)
        out[level < (ntsc.IRE_BLANK + ntsc.IRE_SYNC) / 2] = _rgb(self.SYNC)
        return out

    def refresh(self, tau: float) -> None:
        alpha, deck = self.alpha.get_value(), self.deck
        start = self.window_start(tau)
        sigma = deck.recorded(start + self._lengths)
        pixels = np.empty((2, self._w, 4), dtype=np.uint8)
        pixels[..., :3] = self._colors(self.recording.level(sigma))[None, :, :]
        pixels[..., 3] = int(round(255 * alpha))
        self.image.pixel_array = pixels

        first, last = float(deck.recorded(start)), float(deck.recorded(start + self.window))
        lines = np.arange(math.ceil(first - 1e-9), math.floor(last + 1e-9) + 1)
        set_segments(self.edges, [((self.x_of(float(k), tau), self.strip.bottom - 0.05), (self.x_of(float(k), tau), self.strip.top + 0.05))
                                  for k in lines])
        self.edges.set_stroke(opacity=0.85 * alpha)
        x = self.head_x(tau)
        set_polyline(self.read, [self.strip.left, x], [self.rail_y, self.rail_y])
        self.read.set_stroke(opacity=alpha)
        set_polyline(self.hair, [x, x], [self.rail_y, self.strip.top + 0.05])
        self.hair.set_stroke(opacity=0.8 * alpha)
        self.head.move_to([x, self.rail_y, 0]).set_fill(opacity=alpha).set_stroke(opacity=alpha)


# -------------------------------------------------------------------- gauges

class SpeedGauge(Panel):
    """A slot with a marker showing a speed, and a word under each speed worth naming.

    `value(tau)` is the speed; the slot runs from 0 (or `bottom`) to `top`.
    `marks` is [(speed, word)] or [(speed, word, anchor)]. The first is
    always written. A later one is left out if it would not fit clear of
    those already there. With `log` the scale is logarithmic.
    """

    def __init__(self, name: str, box: Box, heading: str, value, top: float, marks, bottom: float = 0.0, log: bool = False):
        super().__init__()
        self.name, self.box, self.value = name, box, value
        self._scale = math.log10 if log else float
        self.axis_map = AxisMap(self._scale(bottom), self._scale(top), box.left + 0.14, box.right - 0.14)
        self._add_frame("slot", frame(box, radius=box.height / 2))
        self._add_text("heading", style.put(style.label(heading, size=style.SIZE_HEADING), box.left, box.top + tl.GAUGE_HEADING_UP))
        self.words = {}
        for speed, word, *rest in marks:
            x = self.axis(speed)
            text = style.label(word, size=style.MIN_FONT, color=style.MUTED)
            anchor = rest[0] if rest else "center"
            at = {"left": box.left, "right": box.right}.get(anchor, float(np.clip(x, box.left + text.width / 2, box.right - text.width / 2)))
            style.put(text, at, box.bottom - tl.GAUGE_FIGURES_DOWN, anchor=anchor)
            if any(abs(text.get_center()[0] - other.get_center()[0]) < (text.width + other.width) / 2 + 0.14
                   for other in self.words.values()):
                continue
            self.words[word] = self._add_text(f"word_{len(self.words)}", text)
            self.static.add(_rule(x, box.bottom + 0.04, x, box.top - 0.04, color=style.MUTED, px=1.5))
        self.marker = _dot(style.TEXT, 0.095)
        self.dynamic.add(self.marker)

    def axis(self, speed: float) -> float:
        """Scene x for a speed."""
        return float(self.axis_map(self._scale(speed)))

    def refresh(self, tau: float) -> None:
        alpha = self.alpha.get_value()
        self.marker.move_to([self.axis(float(self.value(tau))), self.box.cy, 0])
        self.marker.set_fill(opacity=alpha).set_stroke(opacity=alpha)


# ---------------------------------------------------------------- act 1's tape

class WritingStrip(Panel):
    """A signal being written onto a tape that slides past a fixed head.

    At the left a marker rises and falls with the signal. The tape runs the
    full width of the frame and moves to the right; the head sits on it, and
    the marks it leaves are carried away. The plot over the tape shows what
    the tape holds, each point directly above its place on the tape. Marks
    that would be too short to make are simply not there. Marks carried past
    faster than `SAFE` a second would flash faster than is safe to watch
    (WCAG 2.x, criterion 2.3.1), so they are drawn as an eye sees them: a
    blur, gone altogether by `BLURRED` a second.
    """

    name = "writing"
    SAFE, BLURRED = 3.0, 3.2    # marks a second past a point: drawn in full up to the first, not at all from the second
    SCALE = 2.0                 # scene units for one length of tape
    TICK = 0.25                 # tape lengths between the ticks along its edges
    DARK, BRIGHT = "#241B13", "#D2A86A"

    def __init__(self, writing):
        super().__init__()
        self.writing = writing
        slot, plot, tape = tl.WRITE_LEVEL, tl.WRITE_PLOT, tl.WRITE_TAPE
        self.level_axis = AxisMap(-1.0, 1.0, plot.bottom + 0.30, plot.top - 0.30)
        self._add_frame("slot", frame(slot, radius=slot.width / 2))
        self._add_frame("plot", frame(plot))
        self._add_text("heading0", style.put(style.label("Signal", size=style.SIZE_HEADING), -layout.SAFE_X, layout.HEADING_Y))
        self._add_text("heading1", style.put(style.label("What the tape holds", size=style.SIZE_HEADING), plot.left, layout.HEADING_Y))
        zero = self.level_axis(0.0)
        self.static.add(_rule(plot.left, zero, plot.right, zero, opacity=0.9))
        self.right = plot.right - tl.TRACE_PAD
        self._xs = np.linspace(tl.WRITE_HEAD_X, self.right, 1400)

        self.image, self._w = _strip_image(tape)
        self._pixel_x = tape.left + (np.arange(self._w) + 0.5) / self._w * tape.width
        border = Rectangle(width=tape.width, height=tape.height, stroke_color=TAPE_EDGE, stroke_width=stroke(1.5),
                           fill_opacity=0.0).move_to([tape.cx, tape.cy, 0])
        self.ticks = path(TAPE_EDGE, 2.0)
        top = tape.top
        self.head_shape = Polygon([tl.WRITE_HEAD_X - 0.20, top + 0.40, 0], [tl.WRITE_HEAD_X + 0.20, top + 0.40, 0],
                                  [tl.WRITE_HEAD_X + 0.07, top + 0.02, 0], [tl.WRITE_HEAD_X - 0.07, top + 0.02, 0],
                                  fill_color=style.MUTED, fill_opacity=1.0, stroke_color=style.TEXT, stroke_width=stroke(1.5))
        self._add_text("head", style.put(style.label("head", size=style.MIN_FONT, color=style.MUTED),
                                         tl.WRITE_HEAD_X - 0.34, top + 0.12, anchor="right"))
        note_y = tape.bottom - 0.36
        note = style.put(style.label("the tape moves this way", size=style.MIN_FONT, color=style.MUTED), tape.right - 0.75, note_y,
                         anchor="right")
        self._add_text("moves", note)
        self._add_mark("moves arrow", arrow((note.get_right()[0] + 0.14, note_y + 0.09), (note.get_right()[0] + 0.62, note_y + 0.09)))

        self.link = path(style.SIGNAL, 1.3)                # from the signal's marker to where the trace begins
        self.trace = path(style.SIGNAL, 3.0)
        self.pen = _dot(style.SIGNAL, 0.09)
        self.dynamic.add(self.image, border, self.ticks, self.head_shape, self.link, self.trace, self.pen)

    def x_of(self, length, tau: float):
        """Where the point of tape that passed the head when `length` of tape had gone by is now."""
        return tl.WRITE_HEAD_X + self.SCALE * (float(self.writing.gone(tau)) - length)

    def drawn(self, length, tau: float):
        """What is drawn for the tape at `length` along: what it holds, less whatever is racing past too fast to be watched."""
        marks = self.writing.mark(length)
        if self.lines_per_second <= 0:
            return marks
        rate = self.writing.passing(length, tau) * self.lines_per_second      # marks a second past a fixed point
        a = np.clip((rate - self.SAFE) / (self.BLURRED - self.SAFE), 0.0, 1.0)
        return marks * (1.0 - a * a * (3.0 - 2.0 * a))

    def refresh(self, tau: float) -> None:
        alpha, writing, tape = self.alpha.get_value(), self.writing, tl.WRITE_TAPE
        gone = float(writing.gone(tau))
        set_polyline(self.trace, self._xs, self.level_axis(self.drawn(gone - (self._xs - tl.WRITE_HEAD_X) / self.SCALE, tau)))
        self.trace.set_stroke(opacity=alpha)
        level = self.level_axis(float(writing.signal(tau)))
        self.pen.move_to([tl.WRITE_LEVEL.cx, level, 0]).set_fill(opacity=alpha).set_stroke(opacity=alpha)
        set_polyline(self.link, [tl.WRITE_LEVEL.right, tl.WRITE_PLOT.left], [level, level])
        self.link.set_stroke(opacity=0.45 * alpha)

        marks = np.where(self._pixel_x >= tl.WRITE_HEAD_X, self.drawn(gone - (self._pixel_x - tl.WRITE_HEAD_X) / self.SCALE, tau), 0.0)
        pixels = np.empty((2, self._w, 4), dtype=np.uint8)
        dark, bright = _rgb(self.DARK), _rgb(self.BRIGHT)
        pixels[..., :3] = (dark + (bright - dark) * (0.5 + 0.5 * marks[:, None]))[None, :, :]
        pixels[..., 3] = int(round(255 * alpha))
        self.image.pixel_array = pixels

        j = np.arange(math.floor((gone - (tape.right - tl.WRITE_HEAD_X) / self.SCALE) / self.TICK) + 1,
                      math.ceil((gone + (tl.WRITE_HEAD_X - tape.left) / self.SCALE) / self.TICK))
        xs = tl.WRITE_HEAD_X + self.SCALE * (gone - j * self.TICK)
        xs = xs[(xs > tape.left + 0.02) & (xs < tape.right - 0.02)]
        set_segments(self.ticks, [seg for x in xs for seg in (((x, tape.top), (x, tape.top - 0.09)),
                                                              ((x, tape.bottom), (x, tape.bottom + 0.09)))])
        self.ticks.set_stroke(opacity=alpha)
        self.head_shape.set_fill(opacity=alpha).set_stroke(opacity=alpha)


# ------------------------------------------------------------- act 6's charts

class LineStarts(Panel):
    """When each row's line arrived: a mark for every row of the screen, level with it.

    A mark on the centre line means the line arrived on the beat. A late line
    is marked to the right, an early one to the left, by exactly as far as
    the picture on that row is displaced on the screen.
    """

    name = "starts"

    def __init__(self, tv, box: Box = tl.ARRIVALS, t_start: float = -math.inf, heading: str = "Arrival time"):
        super().__init__()
        self.tv, self.box, self.t_start = tv, box, t_start
        self.y_map = layout.row_axis(tv.rows)
        self.center_x = box.cx
        self.scale = layout.X_AXIS.scale / (AE - AS)       # scene units the picture moves for each line period of lateness
        self._add_frame("frame", frame(box))
        self._add_text("heading0", style.put(style.label(heading, size=style.SIZE_HEADING), box.left, layout.SUBHEADING_Y))
        self.static.add(_rule(self.center_x, box.bottom, self.center_x, box.top, color=style.MUTED, px=1.5))
        self.words = {}                                    # which way is which: in the top corners, clear of the marks
        for word, x, anchor in (("early", box.left + 0.12, "left"), ("late", box.right - 0.12, "right")):
            text = style.put(style.label(word, size=style.MIN_FONT, color=style.MUTED), x, box.top - 0.30, anchor=anchor)
            self.words[word] = self._add_text(word, text, "starts:frame")
        self.bars = path(style.SIGNAL, 3.0)
        self.marks = {row: _dot(style.SIGNAL, 0.075) for row in range(tv.rows)}
        self.dynamic.add(self.bars, *self.marks.values())

    def lateness(self, row: int, tau: float) -> float | None:
        """How late the line most recently painted on `row` was, in line periods; None if none has been painted yet."""
        return self.tv.lateness(row, tau, since=self.t_start)

    def marker_x(self, row: int, tau: float) -> float:
        late = self.lateness(row, tau)
        return self.center_x + self.scale * (late or 0.0)

    def refresh(self, tau: float) -> None:
        alpha = self.alpha.get_value()
        bars = []
        for row, mark in self.marks.items():
            late = self.lateness(row, tau)
            shown = alpha if late is not None else 0.0
            x, y = self.center_x + self.scale * (late or 0.0), float(self.y_map(row))
            mark.move_to([x, y, 0]).set_fill(opacity=shown).set_stroke(opacity=shown)
            if late is not None and abs(x - self.center_x) > 1e-6:
                bars.append(((self.center_x, y), (x, y)))
        set_segments(self.bars, bars)
        self.bars.set_stroke(opacity=0.8 * alpha)


class ChipColumn(Panel):
    """A column of labelled lamps, at most one lit: `which(tau)` names it (or None)."""

    CHIP_HEIGHT = 0.82

    def __init__(self, name: str, box: Box, heading: str, specs, which, heading_y: float = layout.SUBHEADING_Y,
                 pitch: float | None = None):
        super().__init__()
        self.name, self.box, self.which = name, box, which
        self._add_text("heading0", style.put(style.label(heading, size=style.SIZE_HEADING), box.left, heading_y))
        self.chips = {}
        if pitch is None:                                  # spread over the height of the box
            pitch = (box.height - self.CHIP_HEIGHT) / max(1, len(specs) - 1)
        for i, (key, title, note, color) in enumerate(specs):
            top = box.top - i * pitch
            chip = Chip(Box(box.left, box.right, top - self.CHIP_HEIGHT, top), title, note, color)
            self.chips[key] = chip
            self.dynamic.add(chip.plate, chip.lamp, chip.title, chip.note)      # they change colour when lit
            self._lint.append(LintItem(f"{name}:{key}", chip.plate, "panel"))
            self._lint.append(LintItem(f"{name}:{key}:title", chip.title, "text", f"{name}:{key}"))
            self._lint.append(LintItem(f"{name}:{key}:note", chip.note, "text", f"{name}:{key}"))

    def refresh(self, tau: float) -> None:
        alpha = self.alpha.get_value()
        lit = self.which(tau)
        for key, chip in self.chips.items():
            chip.set_lit(key == lit, alpha)


def verdict_column(tv) -> ChipColumn:
    """Late, on time or early: how the line the television is painting now arrived."""
    def which(tau: float):
        if bool(tv.in_vsync(tau)):
            return None                                    # nothing is painted during vertical sync
        middle = math.floor(tau) + phase_of_x(0.5)          # the middle of the picture on the line being painted:
        late = float(tv.deck.lag(tv.deck.time_of(middle)))  # the same moment its row's mark is worked out for
        return "late" if late > ON_TIME else "early" if late < -ON_TIME else "on_time"

    specs = [("late", "Late", "too far right", style.TEXT), ("on_time", "On time", "in place", style.TEXT),
             ("early", "Early", "too far left", style.TEXT)]
    return ChipColumn("verdict", tl.VERDICT, "This line is", specs, which)
