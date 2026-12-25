"""Appendix B2's panels: two lines on one plot, their ripples up close, screens that mark the line compared with, and a map.

Each one only draws what the model (`avlib/comb.py`) says at the clock's
time, on the grid in `avlib/comb_layout.py`. They are appendix B1's panels
(`avlib/color_panels.py`) with a little added, and the stages are built here:

    comb_panels     this line over the line it is compared with, and the two parts the comb takes them for
    sent_screen     the picture sent, with a ring on the line compared with
    pair_panels     two large screens side by side, for what two televisions paint
    map_panels      a map, in the left-hand screen's place, of what a comb leaned on at each spot, and its key
    hook_stage      the opening: chapter 1's screen, and two lamps for the way in use

Several sets of `comb_panels` can sit in the same boxes; a scene shows one
at a time. A panel that is hidden does no work.
"""

from __future__ import annotations

import math
from functools import partial

import numpy as np
from manim import Circle, Square

from . import color, layout, style
from . import color_layout as cl
from . import comb_layout as kl
from .color import ColorSignal, Separator
from .color_panels import ColorScreen, WavePlot
from .comb import Comb
from .crt import MARKER_FULL, MARKER_GONE
from .draw import Panel, frame, path, set_polyline, stroke
from .layout import Box
from .overlay import VideoTitle
from .tape_panels import ChipColumn


class Moment:
    """A moment that is settled later: `at` is never until a scene says when."""

    def __init__(self, at: float = math.inf):
        self.at = at


class Plot(WavePlot):
    """Appendix B1's plot, which draws nothing and works nothing out while it is hidden."""

    _resting = False

    def _rest(self) -> None:
        for curve in (self.old_trace, self.trace, self.under, self.head):
            curve.clear_points()
        self.dot.set_fill(opacity=0.0).set_stroke(opacity=0.0)

    def refresh(self, tau: float) -> None:
        if self.alpha.get_value() <= 0:
            if not self._resting:
                self._rest()
                self._resting = True
            return
        self._resting = False
        self._draw(tau)

    def _draw(self, tau: float) -> None:
        super().refresh(tau)


class TwoLinePlot(Plot):
    """This line of signal, written by the pen, over the line it is being compared with, drawn whole.

    `other(t0, t1)` gives the other line as (times, values) on this line's
    own clock, so that the two lie over each other moment for moment. What
    the pen wrote on the sweep before is not kept: two lines are enough.
    The heading names both lines, each in the color it is drawn in, and so
    is the plot's legend: `marks` is [(words of the heading, color), ...].
    """

    def __init__(self, name: str, box: Box, time_axis, value_axis, signal: ColorSignal, other, heading: str, marks=(),
                 label_x: float | None = None):
        super().__init__(name, box, time_axis, value_axis, signal.vertices, signal.level, heading, label_x=label_x)
        words = next(item.mobject for item in self._lint if item.name == f"{name}:heading0")
        for phrase, shade in marks:
            start = heading.index(phrase)
            words[start:start + len(phrase)].set_color(shade)
        self.other_of = other
        self.other = path(kl.OTHER_LINE, 2.6)
        self.dynamic.add_to_back(self.other)                # under this line's own trace
        self._other_from = None

    def _rest(self) -> None:
        super()._rest()
        self.other.clear_points()
        self._other_from = None

    def _draw(self, tau: float) -> None:
        super()._draw(tau)
        self.old_trace.clear_points()
        start = self.window_start(tau)
        if start != self._other_from:                       # the other line is the same for the whole of a sweep
            set_polyline(self.other, *self._place(*self.other_of(start, start + self.window), start))
            self._other_from = start
        self.other.set_stroke(opacity=0.9 * self.alpha.get_value())


class Mirror(Panel):
    """The two ripples up close: this line's, and that of the line it is compared with, as the comb lays them together.

    Across is time, in cycles of the television's own ripple; up is the
    signal level, an IRE as tall for both. Each line is drawn as a ripple
    about its own brightness. The other line arrives a whole number and a
    half of ripples away, so where the two lines are alike its ripple is
    this one's mirror image, and half their sum (`total`, drawn only if
    asked for) is flat: the brightness alone.

    The picture stands still although the ripples are racing by, because it
    is drawn against the television's own ripple, as appendix B1's close-up is.
    """

    HEADING = "The two, up close"

    def __init__(self, name: str, signal: ColorSignal, apart: Comb, total: bool = True, box: Box = kl.MIRROR,
                 heading_y: float = kl.MIRROR_HEADING_Y):
        super().__init__()
        self.name, self.signal, self.apart, self.box = name, signal, apart, box
        self._add_frame("frame", frame(box))
        self._add_text("heading0", style.put(style.label(self.HEADING, size=style.SIZE_HEADING), box.left, heading_y))
        self._c = np.linspace(kl.MIRROR_FROM, kl.MIRROR_TO, 127)
        self.other = path(kl.OTHER_LINE, 2.6)
        self.mine = path(style.SIGNAL, 3.0)
        self.total = path(cl.BRIGHT_PART, 2.2) if total else None
        self.dynamic.add(self.other, self.mine, *([self.total] if total else []))
        self._resting = False
        self._total_shown = 1.0

    def show_total(self, shown: float) -> None:
        """How much of half the sum to draw, 0 to 1: a scene brings it in when it comes to adding the two."""
        self._total_shown = float(shown)

    def _wave(self, level: float, size: float, late: float) -> np.ndarray:
        return level + size * np.cos(2 * np.pi * (self._c - late))

    def refresh(self, tau: float) -> None:
        alpha = self.alpha.get_value()
        curves = [curve for curve in (self.other, self.mine, self.total) if curve is not None]
        if alpha <= 0:
            if not self._resting:
                for curve in curves:
                    curve.clear_points()
                self._resting = True
            return
        self._resting = False
        signal = self.signal
        away = float(self.apart.compared(tau))
        there = tau + away
        size, angle = (float(v) for v in signal.ripple(tau))
        size_there, angle_there = (float(v) for v in signal.ripple(there))
        turned = (signal.cycles * away) % 1.0               # what is left of the ripples between the two: half a one
        mine = self._wave(float(signal.level(tau)), size, float(color.late_of(angle)))
        other = self._wave(float(signal.level(there)), size_there, float(color.late_of(angle_there)) + turned)
        x = kl.MIRROR_AXIS(self._c)
        set_polyline(self.mine, x, kl.MIRROR_IRE(mine))
        set_polyline(self.other, x, kl.MIRROR_IRE(other))
        self.mine.set_stroke(opacity=alpha)
        self.other.set_stroke(opacity=0.9 * alpha)
        if self.total is not None:
            set_polyline(self.total, x, kl.MIRROR_IRE((mine + other) / 2.0))
            self.total.set_stroke(opacity=0.9 * alpha * self._total_shown)


class Screen(ColorScreen):
    """Appendix B1's color screen, filling `picture` inside `glass`, which does no work while it is hidden.

    `echo(tau)`, if given, says how far away in line periods the line being
    compared with this one is. While that is a neighboring line and the dot
    is lit and slow enough to follow, a ring marks the same place on it.
    """

    RING = 0.12

    def __init__(self, name: str, model, paint, glass: Box, picture: Box, heading: str, echo=None):
        x_map, y_map = cl.screen_axes(picture, model.rows)
        super().__init__(name, model, paint, x_map, y_map, glass, picture, heading=heading,
                         heading_at=(glass.left, glass.top + (layout.HEADING_Y - cl.TOP)))
        self.echo_of = echo
        self.echo = Circle(radius=self.RING, stroke_color=kl.OTHER_LINE, stroke_width=stroke(3.0), stroke_opacity=0.0,
                           fill_opacity=0.0)
        self.dynamic.add(self.echo)
        self._resting = False

    def _rest(self) -> None:
        pixels = self.image.pixel_array.copy()
        pixels[..., 3] = 0
        self.image.pixel_array = pixels
        for part in self.spot.family_members_with_points():
            part.set_fill(opacity=0.0).set_stroke(opacity=0.0)
        self.echo.set_stroke(opacity=0.0)

    def refresh(self, tau: float, exposure: float = 0.0) -> None:
        alpha = self.alpha.get_value()
        if alpha <= 0:
            if not self._resting:
                self._rest()
                self._resting = True
            return
        self._resting = False
        super().refresh(tau, exposure)
        shown = 0.0
        if self.echo_of is not None:
            away = float(self.echo_of(tau))
            there = tau + away
            if abs(away) == 1.0 and self.beam_lit and bool(self.model.beam_on(there)):
                self.echo.move_to([self.x_map(float(self.model.beam_x(tau))), self.y_map(float(self.model.beam_y(there))), 0.0])
                shown = float(np.clip((MARKER_GONE - exposure) / (MARKER_GONE - MARKER_FULL), 0.0, 1.0))
        self.echo.set_stroke(opacity=0.95 * shown * alpha)


class Key(Panel):
    """What a map's colors mean: a patch of each color with its name beside it, in rows under the map."""

    name = "key"
    ENTRIES = (("picture", "the picture before"), ("lines", "the lines above and below"), ("simple", "the simple way"))
    ROWS = ((0, 2), (1,))         # which entries are on each row
    GAP, SPACE = 0.14, 0.55       # between a patch and its name, and between one entry and the next

    def __init__(self, left: float = kl.LEFT.left, rows=kl.KEY_ROWS):
        super().__init__()
        self.swatches, self.words = [None] * len(self.ENTRIES), [None] * len(self.ENTRIES)
        for which, y in zip(self.ROWS, rows):
            x = left
            for i in which:
                way, name = self.ENTRIES[i]
                swatch = Square(side_length=kl.KEY_SWATCH, fill_color=kl.WAYS[way], fill_opacity=1.0, stroke_width=0)
                swatch.move_to([x + kl.KEY_SWATCH / 2, y + 0.10, 0.0])
                words = style.put(style.label(name, size=style.MIN_FONT, color=style.MUTED), x + kl.KEY_SWATCH + self.GAP, y)
                self.swatches[i] = self._add_mark(f"swatch{i}", swatch)
                self.words[i] = self._add_text(f"name{i}", words)
                x = words.get_right()[0] + self.SPACE

    def refresh(self, tau: float) -> None:
        pass


# ------------------------------------------------------------- the stages

def _unit(shade: str) -> np.ndarray:
    return np.array([int(shade[i:i + 2], 16) for i in (1, 3, 5)]) / 255.0


def map_paint(signal: ColorSignal, apart: Comb):
    """A screen's paint for a map of what a comb leaned on at each spot, in the colors of `comb_layout.WAYS`."""
    shades = np.array([_unit(kl.WAYS[way]) for way in ("picture", "lines", "lines", "simple")])
    scan = signal.scan

    def paint(times):
        times = np.asarray(times, dtype=float)
        lit = np.asarray(scan.beam_on(times))
        return np.where(lit[..., None], apart.weights(times) @ shades, 0.0)

    return paint


def comb_panels(signal: ColorSignal, apart: Comb, tag: str = "", other_words: str = "the line before",
                added: bool = True) -> dict:
    """This line over the line it is compared with, the two parts the comb takes them for, and the two ripples up close.

    `other_words` names the other line in the top plot's heading. `added`
    says the comb simply adds the two and takes one from the other, so the
    plots can say so and the close-up can show half the sum. `tag` is added
    to the panels' names, so that two sets can share a stage.
    """
    heading = f"This line, and {other_words}"
    return {
        f"two{tag}": TwoLinePlot(f"two{tag}", kl.TWO, cl.SEP_AXIS, cl.ire_axis(kl.TWO), signal, apart.other_vertices, heading,
                                 marks=(("This line", style.SIGNAL), (other_words, kl.OTHER_LINE)), label_x=cl.SEP_LABEL_X),
        f"sum{tag}": Plot(f"sum{tag}", kl.SUM, cl.SEP_AXIS, cl.ire_axis(kl.SUM), partial(apart.vertices, "brightness"),
                          apart.brightness, "Add the two: taken as brightness" if added else "Taken as brightness",
                          heading_y=kl.SUM.top + cl.HEADING_UP, color=cl.BRIGHT_PART, label_x=cl.SEP_LABEL_X),
        f"difference{tag}": Plot(f"difference{tag}", kl.DIFFERENCE, cl.SEP_AXIS, cl.part_axis(kl.DIFFERENCE),
                                 partial(apart.vertices, "color"), lambda tau: 0.0,
                                 "Take one from the other: taken as color" if added else "Taken as color",
                                 heading_y=kl.DIFFERENCE.top + cl.HEADING_UP, color=cl.COLOR_PART, label_x=cl.SEP_LABEL_X,
                                 guides=((0.0, "0"),)),
        f"mirror{tag}": Mirror(f"mirror{tag}", signal, apart, total=added),
    }


def sent_screen(signal: ColorSignal, echo=None) -> Screen:
    """The picture sent, small, at the top left; `echo` as for `Screen`."""
    return Screen("sent", signal.scan, signal.rgb, cl.SENT, cl.SENT_PICTURE, "Picture sent", echo=echo)


def pair_panels(signal: ColorSignal, left_paint, right_paint, left_heading: str, right_heading: str) -> dict:
    """Two large screens side by side on one scan, each painting what its `paint` says."""
    return {"left": Screen("left", signal.scan, left_paint, kl.LEFT, kl.LEFT_PICTURE, left_heading),
            "right": Screen("right", signal.scan, right_paint, kl.RIGHT, kl.RIGHT_PICTURE, right_heading)}


def map_panels(signal: ColorSignal, apart: Comb, heading: str = "Which way it used at each spot") -> dict:
    """A map of what a comb leaned on at each spot, in the left-hand screen's place, and the key to its colors."""
    return {"map": Screen("map", signal.scan, map_paint(signal, apart), kl.LEFT, kl.LEFT_PICTURE, heading), "key": Key()}


def hook_stage(signal: ColorSignal, simple: Separator, comb: Separator, switch: Moment, title: str, subtitle: str) -> dict:
    """The opening: chapter 1's screen, the video's name, and two lamps. From `switch.at` on the television uses the comb."""
    scan = signal.scan

    def paint(times):
        times = np.asarray(times, dtype=float)
        return np.where((times >= switch.at)[..., None], comb.rgb(times), simple.rgb(times))

    lamps = ChipColumn("way", cl.SOURCE, "The television uses",
                       [("simple", "The simple way", "as in Appendix B1", style.TEXT),
                        ("comb", "A comb filter", "it compares lines", style.TEXT)],
                       lambda tau: "comb" if tau >= switch.at else "simple", heading_y=cl.SOURCE.top + 0.31)
    return {"crt": ColorScreen("crt", scan, paint, layout.X_AXIS, layout.row_axis(scan.rows), layout.CRT, layout.PICTURE),
            "video_title": VideoTitle(title, subtitle), "way": lamps}
