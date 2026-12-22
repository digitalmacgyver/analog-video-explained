"""Charts of the sweeps and of the incoming signal."""

from __future__ import annotations

import numpy as np
from manim import Circle, Line

from . import layout, ntsc, style
from .draw import Panel, arrow, frame, path, set_polyline, set_rects, set_segments, stroke
from .layout import AxisMap, Box
from .qa import LintItem
from .raster import AE, AS, x_of_phase


def _dot(color: str, radius: float = 0.065) -> Circle:
    return Circle(radius=radius, fill_color=color, fill_opacity=1, stroke_color=style.BG, stroke_width=stroke(1.5))


def _rule(x0, y0, x1, y1, color=style.PANEL, px=1.2, opacity=1.0) -> Line:
    return Line([x0, y0, 0], [x1, y1, 0], stroke_color=color, stroke_width=stroke(px), stroke_opacity=opacity)


class DeflectionGauge(Panel):
    """A slot with a marker showing where one sweep is holding the beam right now."""

    def __init__(self, name: str, box: Box, axis: AxisMap, along: str, color: str, value, extent: tuple):
        super().__init__()
        self.name, self.box, self.axis, self.along, self.value = name, box, axis, along, value
        self._add_frame("slot", frame(box, radius=min(box.width, box.height) / 2))
        for v in extent:                                    # ticks at the two edges of the picture
            p = axis(v)
            tick = (_rule(p, box.bottom + 0.05, p, box.top - 0.05) if along == "x"
                    else _rule(box.left + 0.05, p, box.right - 0.05, p))
            self.static.add(tick)
        self.marker = _dot(color, radius=0.09)
        self._color = color
        self.dynamic.add(self.marker)

    def refresh(self, tau: float) -> None:
        p = self.axis(float(self.value(tau)))
        self.marker.move_to([p, self.box.cy, 0] if self.along == "x" else [self.box.cx, p, 0])
        alpha = self.alpha.get_value()
        self.marker.set_fill(opacity=alpha).set_stroke(opacity=alpha)


class StripChart(Panel):
    """The recent history of one sweep, scrolling away from its gauge.

    `along="x"`: the value runs across (sharing the screen's x axis) and time
    runs upward, newest at the bottom. `along="y"`: the value runs up and down
    (sharing the screen's y axis) and time runs to the left, newest at the right.
    The stretches painted with the beam on are drawn bolder. The oldest end
    is cut `MARGIN` inside the frame, so a bold stroke never lies on the border.
    """

    MARGIN = 0.05

    def __init__(self, name: str, box: Box, model, axis: AxisMap, along: str, color: str, span: float,
                 extent: tuple, t_start: float = 0.0):
        super().__init__()
        self.name, self.box, self.model, self.axis, self.along = name, box, model, axis, along
        self.span, self.t_start = float(span), t_start
        self.reach = (box.height if along == "x" else box.width) - self.MARGIN     # how far `span` line periods reach
        self._value, self._knots = (model.beam_x, model.x_knots) if along == "x" else (model.beam_y, model.y_knots)
        self._add_frame("frame", frame(box))
        for v in extent:                                    # faint guides at the two edges of the picture
            p = axis(v)
            self.static.add(_rule(p, box.bottom, p, box.top, opacity=0.6) if along == "x"
                            else _rule(box.left, p, box.right, p, opacity=0.6))
        self.trace = path(color, 2.0)
        self.lit = path(color, 4.0)
        self.head = _dot(color)
        self.dynamic.add(self.trace, self.lit, self.head)

    def add_time_note(self, x: float, y: float, anchor: str = "left") -> None:
        """Write "time" beside the plot, with an arrow pointing from its older end to its newer one.

        The word's baseline is at `y`; the note's left or right edge (`anchor`) is at `x`.
        """
        word = style.label("time", size=style.MIN_FONT, color=style.MUTED)
        gap, head = 0.13, 0.11
        if self.along == "x":                               # newest at the bottom: the arrow points down
            width = word.width + gap + head / 2
            left = x if anchor == "left" else x - width
            at = left + word.width + gap
            mark = arrow((at, y + 0.26), (at, y - 0.02), head=head)
        else:                                               # newest at the right: the arrow points right
            width = word.width + gap + 0.32
            left = x if anchor == "left" else x - width
            mark = arrow((left + word.width + gap, y + 0.075), (left + width, y + 0.075), head=head)
        style.put(word, left, y)
        self.time_note = (self._add_text("time", word), self._add_mark("time arrow", mark))

    def _place(self, value, age):
        """Scene coordinates for a sweep value seen `age` line periods ago."""
        if self.along == "x":
            return self.axis(value), self.box.bottom + age * self.reach / self.span
        return self.box.right - age * self.reach / self.span, self.axis(value)

    def refresh(self, tau: float) -> None:
        alpha = self.alpha.get_value()
        t0 = max(tau - self.span, self.t_start)
        if tau > t0:
            knots = self._knots(t0, tau)
            set_polyline(self.trace, *self._place(self._value(knots), tau - knots))
            segments = []
            for s in self.model.paint_spans(t0, tau):
                a, b = max(s.t0, t0), min(s.t1, tau)
                if b > a:
                    segments.append([self._place(float(self._value(t)), tau - t) for t in (a, b)])
            set_segments(self.lit, segments)
        else:
            self.trace.clear_points()
            self.lit.clear_points()
        x, y = self._place(float(self._value(tau)), 0.0)
        self.head.move_to([x, y, 0])
        self.trace.set_stroke(opacity=0.5 * alpha)
        self.lit.set_stroke(opacity=alpha)
        self.head.set_fill(opacity=alpha).set_stroke(opacity=alpha)


class ScopeTrace(Panel):
    """The incoming signal, written left to right across a fixed window by a moving head.

    Like a heart monitor: the window is `window` line periods wide, the head
    sweeps across it and wraps, and the previous sweep stays visible, dimmed,
    ahead of the head. Each feature of a line therefore lands in the same
    place every time, and labels can stay still.

    Set `SLIDING` to True for the other reading of "the signal scrolls": the
    window then always ends at the present moment, on its right-hand edge,
    and the trace slides to the left through it like paper through a chart
    recorder. Time still reads left to right, but no feature stays put, so
    the plot's left-hand line no longer sits over the table's cells.
    """

    name = "signal"
    SLIDING = False           # the one switch between the moving head (False) and the sliding strip (True)
    GAP = 0.08                # blank stretch kept ahead of the head, in line periods

    def __init__(self, box: Box, model, time_axis: AxisMap, ire_axis: AxisMap, window: float = 2,
                 t_start: float = 0.0, dividers: bool = True, label_x: float | None = None, color: str = style.SIGNAL):
        super().__init__()
        self.color = color
        label_x = layout.GUTTER.right - 0.04 if label_x is None else label_x     # right-hand edge of the scale's figures
        self.box, self.model, self.time_axis, self.ire_axis = box, model, time_axis, ire_axis
        self.window, self.t_start = window, t_start
        self._add_frame("frame", frame(box))
        for k in range(1, int(window)) if dividers and not self.SLIDING else ():     # divider between the line slots
            x = time_axis(k)
            self.static.add(_rule(x, box.bottom, x, box.top, opacity=0.6))
        self.guides = {}
        for ire, text in ((ntsc.IRE_WHITE, "100"), (ntsc.IRE_BLANK, "0"), (ntsc.IRE_SYNC, "\u221240")):
            y = ire_axis(ire)
            self.static.add(_rule(box.left, y, box.right, y, opacity=0.9))
            tag = style.label(text, size=style.MIN_FONT, color=style.MUTED)
            style.put(tag, label_x, y, anchor="right")
            tag.shift([0, -tag.height / 2, 0])               # centre the figures on their guide line
            self.guides[ire] = self._add_text(f"ire{text}", tag)

        self.old_bursts = path(color, 0, fill=0.2)
        self.old_trace = path(color, 2.4)
        self.bursts = path(color, 0, fill=0.55)
        self.trace = path(color, 3.0)
        self.head = path(style.TEXT, 1.5)
        self.dot = _dot(color, radius=0.075)
        self.dynamic.add(self.old_bursts, self.old_trace, self.bursts, self.trace, self.head, self.dot)
        self.look = None              # a "look here" frame round one stretch of the signal: see look_at
        self._look_span = self._look_every = None
        self._look_shown = 0.0

    # -- pointing at part of the signal

    def holds(self, t0: float, t1: float) -> bool:
        """True if the signal from `t0` to `t1` is drawn in one piece (not split where the head wraps)."""
        return self.SLIDING or self.window_start(t0) == self.window_start(t1)

    def look_at(self, t0: float, t1: float, every: float = 1.0) -> None:
        """Prepare a frame round the signal from `t0` to `t1`; `show_look` then brings it in.

        The frame stays with the signal as the clock runs. With the moving
        head, that stretch is redrawn in the same place on every sweep, so
        the frame stays put. On a sliding strip it goes with the newest whole
        stretch of the kind, which comes round once in `every` line periods.
        """
        box = self.span_box(t0, t1, t1)
        if self.look is not None:
            self.dynamic.remove(self.look)
        self.look = frame(box, radius=0.05, fill_opacity=0.0, edge=style.TEXT, px=2.0)
        self.look.set_stroke(opacity=0.0)
        self._look_span, self._look_every = (float(t0), float(t1)), float(every)
        self.dynamic.add(self.look)

    def show_look(self, amount: float) -> None:
        """How strongly the frame shows: 0 hidden, 1 fully drawn. It takes effect on the next refresh."""
        self._look_shown = float(np.clip(amount, 0.0, 1.0))

    def _place_look(self, tau: float, alpha: float) -> None:
        t0, t1 = self._look_span
        if self.SLIDING:              # go with the newest repeat that is fully drawn
            ahead = self._look_every * max(0.0, float(np.floor((tau - t1) / self._look_every)))
            box = self.span_box(t0 + ahead, t1 + ahead, max(tau, t1))
        else:                         # every sweep redraws it where it was first drawn
            box = self.span_box(t0, t1, t1)
        self.look.move_to([box.cx, box.cy, 0.0]).set_stroke(opacity=self._look_shown * alpha)

    def lint_items(self) -> list:
        items = super().lint_items()
        if self.look is not None and self._look_shown > 0:
            items.append(LintItem("signal:look", self.look, "mark", "signal:frame"))
        return items

    def window_start(self, tau: float) -> float:
        """The moment of the signal drawn at the window's left edge when the clock reads `tau`."""
        if self.SLIDING:
            return tau - self.window
        return self.window * float(np.floor(tau / self.window))

    def x_of(self, t: float, tau: float) -> float:
        """Where the signal of time `t` is drawn when the clock reads `tau`."""
        return float(self.time_axis(t - self.window_start(tau)))

    def span_box(self, t0: float, t1: float, tau: float, pad: float = 0.04) -> Box:
        """The part of the plot holding the signal from `t0` to `t1` when the clock reads `tau`."""
        return Box(self.x_of(t0, tau), self.x_of(t1, tau), self.box.bottom + pad, self.box.top - pad)

    def _burst_rects(self, t0: float, t1: float, origin: float) -> list:
        lo, hi = self.ire_axis(-ntsc.IRE_BURST_PEAK), self.ire_axis(ntsc.IRE_BURST_PEAK)
        rects = []
        for a, b in self.model.burst_spans(t0, t1):
            a, b = max(a, t0), min(b, t1)
            if b > a:
                rects.append((self.time_axis(a - origin), self.time_axis(b - origin), lo, hi))
        return rects

    def _draw(self, curve, bursts, t0: float, t1: float, origin: float) -> None:
        if t1 > t0:
            times, values = self.model.waveform_vertices(t0, t1)
            set_polyline(curve, self.time_axis(times - origin), self.ire_axis(values))
            set_rects(bursts, self._burst_rects(t0, t1, origin))
        else:
            curve.clear_points()
            bursts.clear_points()

    def refresh(self, tau: float) -> None:
        alpha = self.alpha.get_value()
        start = self.window_start(tau)
        # This sweep, up to the head.
        self._draw(self.trace, self.bursts, max(start, self.t_start), tau, start)
        # What is left of the previous sweep, ahead of the head (a sliding strip has nothing ahead of it).
        self._draw(self.old_trace, self.old_bursts, max(tau + self.GAP - self.window, self.t_start),
                   -np.inf if self.SLIDING else start, start - self.window)
        x = self.time_axis(tau - start)
        set_polyline(self.head, [x, x], [self.box.bottom, self.box.top])
        self.dot.move_to([x, self.ire_axis(float(self.model.level(tau))), 0])
        self.trace.set_stroke(opacity=alpha)
        self.bursts.set_fill(opacity=0.55 * alpha)
        self.old_trace.set_stroke(opacity=0.32 * alpha)
        self.old_bursts.set_fill(opacity=0.18 * alpha)
        self.head.set_stroke(opacity=0.55 * alpha)
        self.dot.set_fill(opacity=alpha).set_stroke(opacity=alpha)
        if self.look is not None:
            self._place_look(tau, alpha)


class AlignedTrace(Panel):
    """The picture part of the current line, plotted above the screen against where it lands.

    Across, it shares the screen's x axis: each moment of the line sits
    directly above the spot it paints. Up and down, it shares the signal
    panel's IRE axis, so the two plots read level with each other. A marker
    rides the curve above the beam, with a thin line dropping to the beam, or
    only as far down as `drop_to` when something else (the horizontal gauge's
    own guide) carries the line on from there.
    """

    name = "aligned"
    HEADING = "Signal, laid over the screen"

    def __init__(self, model, row_axis: AxisMap, box: Box = layout.H_HISTORY, x_axis: AxisMap = layout.X_AXIS,
                 ire_axis: AxisMap = layout.IRE_AXIS, drop_to: float | None = None):
        super().__init__()
        self.model, self.row_axis, self.box, self.x_axis, self.ire_axis = model, row_axis, box, x_axis, ire_axis
        self.drop_to = drop_to
        self._add_frame("frame", frame(box))
        for ire in (ntsc.IRE_WHITE, ntsc.IRE_BLANK, ntsc.IRE_SYNC):
            y = ire_axis(ire)
            self.static.add(_rule(box.left, y, box.right, y, opacity=0.9))
        heading = style.put(style.label(self.HEADING, size=style.SIZE_HEADING), box.left, layout.HEADING_Y)
        self._add_text("heading0", heading)
        self.curve = path(style.SIGNAL, 2.4)
        self.done = path(style.SIGNAL, 3.0)
        self.drop = path(style.SIGNAL, 1.3)
        self.marker = _dot(style.SIGNAL, radius=0.075)
        self.dynamic.add(self.curve, self.done, self.drop, self.marker)

    def _plot(self, curve, t0: float, t1: float) -> None:
        times, values = self.model.waveform_vertices(t0, t1)
        set_polyline(curve, self.x_axis(x_of_phase(times - np.floor(t0))), self.ire_axis(values))

    def refresh(self, tau: float) -> None:
        alpha = self.alpha.get_value()
        line = float(np.floor(tau))
        self._plot(self.curve, line + AS, line + AE)
        self.curve.set_stroke(opacity=0.32 * alpha)
        if bool(self.model.beam_on(tau)) and tau > line + AS:
            self._plot(self.done, line + AS, tau)
            x = self.x_axis(float(self.model.beam_x(tau)))
            y = self.ire_axis(float(self.model.level(tau)))
            self.marker.move_to([x, y, 0])
            foot = float(self.row_axis(float(self.model.beam_y(tau)))) + 0.085 if self.drop_to is None else self.drop_to
            set_polyline(self.drop, [x, x], [y, foot])
            shown = alpha
        else:
            self.done.clear_points()
            self.drop.clear_points()
            shown = 0.0
        self.done.set_stroke(opacity=alpha)
        self.drop.set_stroke(opacity=0.45 * alpha)
        self.marker.set_fill(opacity=shown).set_stroke(opacity=shown)
