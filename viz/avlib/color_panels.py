"""Appendix B's panels: a plot that can show a ripple, screens that paint in color, and a close-up of the ripple's timing.

Each one only draws what the model (`avlib/color.py`) says at the clock's
time, on the grid in `avlib/color_layout.py`. The three stages the acts use
are built here: `line_stage`, `separation_stage` and `hook_stage`.
"""

from __future__ import annotations

import math
from functools import partial

import numpy as np
from manim import Polygon, Rectangle

from . import color, layout, ntsc, style
from . import color_layout as cl
from .charts import _dot, _rule
from .color import ColorPicture, ColorSignal, Separator
from .crt import CRTScreen
from .draw import Panel, frame, path, set_polygons, set_polyline, stroke
from .layout import AxisMap, Box
from .overlay import VideoTitle
from .qa import LintItem
from .tape_panels import ChipColumn

IRE_GUIDES = ((ntsc.IRE_WHITE, "100"), (ntsc.IRE_BLANK, "0"), (ntsc.IRE_SYNC, "\u221240"))


class WavePlot(Panel):
    """A signal written left to right across a fixed window by a moving pen, as `charts.ScopeTrace` does it.

    It differs in what it can draw. `trace(t0, t1)` gives the curve as
    (times, values), so it can be a signal with a ripple on it, or one of
    the parts a television has taken it for. `level(tau)` is where the dot on
    the pen rides: on the brightness, not on the ripple, which is too quick
    for a dot to follow.

    What is left of the previous sweep stays, dimmed, ahead of the pen. For a
    signal with a ripple, give `band(t0, t1)` (the room the ripple takes up)
    and `under(t0, t1)` (the brightness under it): the leftover is then drawn
    as that band, because the ripple itself turns over from each line to the
    next and would flicker. With `under_live` the brightness is also drawn as
    a thin line under the ripple the pen has just written.
    """

    GAP = 0.08                # blank stretch kept ahead of the pen, in line periods
    EDGE = 0.03               # nothing is drawn nearer than this to the frame's top or bottom

    def __init__(self, name: str, box: Box, time_axis: AxisMap, value_axis: AxisMap, trace, level, heading: str,
                 heading_y: float = layout.HEADING_Y, color: str = style.SIGNAL, window: float = 1.0,
                 t_start: float = -math.inf, guides=IRE_GUIDES, label_x: float | None = None, band=None, under=None,
                 under_live: bool = True):
        super().__init__()
        self.name, self.box, self.time_axis, self.value_axis = name, box, time_axis, value_axis
        self.curve, self.level, self.band_of, self.under_of = trace, level, band, under
        self.color, self.window, self.t_start, self.under_live = color, float(window), t_start, under_live
        self._add_frame("frame", frame(box))
        label_x = box.left - 0.14 if label_x is None else label_x
        self.guides = {}
        for value, text in guides:
            y = value_axis(value)
            self.static.add(_rule(box.left, y, box.right, y, opacity=0.9))
            tag = style.put(style.label(text, size=style.MIN_FONT, color=style.MUTED), label_x, y, anchor="right")
            tag.shift([0, -tag.height / 2, 0])                # center the figures on their guide line
            self.guides[value] = self._add_text(f"ire{text}", tag)
        self._add_text("heading0", style.put(style.label(heading, size=style.SIZE_HEADING), box.left, heading_y))

        self.old_band = path(color, 0, fill=0.22)
        self.old_under = path(color, 2.0)
        self.old_trace = path(color, 2.4)
        self.trace = path(color, 3.0)
        self.under = path(style.TEXT, 1.6)
        self.head = path(style.TEXT, 1.5)
        self.dot = _dot(color, radius=0.075)
        self.dynamic.add(self.old_band, self.old_under, self.old_trace, self.trace, self.under, self.head, self.dot)
        self.look = None              # a "look here" frame round one stretch of the signal: see look_at
        self._look_shown = 0.0

    # -- where things are

    def window_start(self, tau: float) -> float:
        """The moment of the signal drawn at the window's left edge when the clock reads `tau`."""
        return self.window * math.floor(tau / self.window)

    def x_of(self, t: float, tau: float) -> float:
        """Where the signal of time `t` is drawn when the clock reads `tau`."""
        return float(self.time_axis(t - self.window_start(tau)))

    def span_box(self, t0: float, t1: float, tau: float, pad: float = 0.04) -> Box:
        """The part of the plot holding the signal from `t0` to `t1` when the clock reads `tau`."""
        return Box(self.x_of(t0, tau), self.x_of(t1, tau), self.box.bottom + pad, self.box.top - pad)

    # -- pointing at part of the signal

    def look_at(self, t0: float, t1: float) -> None:
        """Prepare a frame round the signal from `t0` to `t1`; `show_look` then brings it in.

        That stretch is redrawn in the same place on every sweep, so the frame stays put.
        """
        if self.look is not None:
            self.dynamic.remove(self.look)
        self.look = frame(self.span_box(t0, t1, t1), radius=0.05, fill_opacity=0.0, edge=style.TEXT, px=2.0)
        self.look.set_stroke(opacity=0.0)
        self.dynamic.add(self.look)

    def show_look(self, amount: float) -> None:
        """How strongly the frame shows: 0 hidden, 1 fully drawn. It takes effect on the next refresh."""
        self._look_shown = float(np.clip(amount, 0.0, 1.0))

    def lint_items(self) -> list:
        items = super().lint_items()
        if self.look is not None and self._look_shown > 0:
            items.append(LintItem(f"{self.name}:look", self.look, "mark", f"{self.name}:frame"))
        return items

    # -- drawing

    def _place(self, times, values, origin: float):
        y = np.clip(self.value_axis(np.asarray(values, dtype=float)), self.box.bottom + self.EDGE, self.box.top - self.EDGE)
        return self.time_axis(np.asarray(times, dtype=float) - origin), y

    def refresh(self, tau: float) -> None:
        alpha = self.alpha.get_value()
        start = self.window_start(tau)
        # This sweep, up to the pen.
        a = max(start, self.t_start)
        if tau > a:
            set_polyline(self.trace, *self._place(*self.curve(a, tau), start))
        else:
            self.trace.clear_points()
        if self.under_live and self.under_of is not None and tau > a:
            set_polyline(self.under, *self._place(*self.under_of(a, tau), start))
        else:
            self.under.clear_points()
        # What is left of the previous sweep, ahead of the pen.
        b, before = max(tau + self.GAP - self.window, self.t_start), start - self.window
        self.old_band.clear_points()
        self.old_under.clear_points()
        self.old_trace.clear_points()
        if start > b and self.band_of is not None:
            shapes = []
            for times, low, high in self.band_of(b, start):
                x, top = self._place(times, high, before)
                _, bottom = self._place(times, low, before)
                shapes.append(np.column_stack([np.concatenate([x, x[::-1]]), np.concatenate([top, bottom[::-1]])]))
            set_polygons(self.old_band, shapes)
            set_polyline(self.old_under, *self._place(*self.under_of(b, start), before))
        elif start > b:
            set_polyline(self.old_trace, *self._place(*self.curve(b, start), before))
        x = float(self.time_axis(tau - start))
        set_polyline(self.head, [x, x], [self.box.bottom, self.box.top])
        self.dot.move_to([x, float(self._place(0.0, float(self.level(tau)), 0.0)[1]), 0])
        self.trace.set_stroke(opacity=alpha)
        self.under.set_stroke(opacity=0.75 * alpha)
        self.old_band.set_fill(opacity=0.20 * alpha)
        self.old_under.set_stroke(opacity=0.32 * alpha)
        self.old_trace.set_stroke(opacity=0.32 * alpha)
        self.head.set_stroke(opacity=0.55 * alpha)
        self.dot.set_fill(opacity=alpha).set_stroke(opacity=alpha)
        if self.look is not None:
            self.look.set_stroke(opacity=self._look_shown * alpha)


class ColorScreen(CRTScreen):
    """Part 1's screen, painting in color.

    `paint(times)` says what color the dot laid down at each moment it
    passed: an array (..., 3) of red, green and blue, each 0 to 1. The scan,
    the glow and its fading, the dot's marker and the camera's shutter at
    speed are `CRTScreen`'s own; the three colors are three glows. With a
    scan one row tall it is the strip under the line stage's plot.
    """

    def __init__(self, name: str, model, paint, x_map, y_map, glass: Box, picture: Box, t_start: float = -math.inf,
                 heading: str | None = None, heading_at: tuple[float, float] | None = None):
        self.name = name                                   # a stage with two screens must tell them apart
        super().__init__(model, x_map, y_map, t_start, glass=glass, picture=picture)
        self.paint = paint
        if heading:
            self._add_text("heading0", style.put(style.label(heading, size=style.SIZE_HEADING), *heading_at))

    def refresh(self, tau: float, exposure: float = 0.0) -> None:
        super().refresh(tau, exposure)                     # the dot's marker, and the glow in one color
        model = self.model
        shutter = min(exposure, model.period)
        gain = shutter / (model.persistence * (1 - float(model.decay(shutter)))) if shutter > 0 else 1.0
        pixels = self.image.pixel_array.copy()
        for c in range(3):
            glow = model.phosphor(tau, self._w, t_start=self.t_start, exposure=exposure,
                                  painted=lambda times, c=c: self.paint(times)[..., c])
            lit = np.clip(glow * gain, 0.0, 1.0)[self._row_of, :] * self._band
            pixels[..., c] = np.clip(self._glass[c] + (255.0 - self._glass[c]) * lit, 0, 255)
        self.image.pixel_array = pixels


class BarNames(Panel):
    """The names of a picture's patches, each centered under its patch: color is never the only cue."""

    name = "names"

    def __init__(self, picture: ColorPicture, x_map: AxisMap = cl.ROW_X, y: float = cl.NAMES_Y):
        super().__init__()
        self.labels = []
        for i, (x0, x1, name) in enumerate(picture.names):
            text = style.put(style.label(name, size=style.MIN_FONT, color=style.MUTED), x_map((x0 + x1) / 2), y, "center")
            self.labels.append(self._add_text(f"name{i}", text))

    def refresh(self, tau: float) -> None:
        pass


class CloseUp(Panel):
    """The ripple arriving now, magnified, against the steady ripple the television keeps going itself.

    Across is time, in cycles of the television's own ripple, whose crests
    are at 0 and 1 (`axis`). The arriving ripple is drawn as late against it
    as it is, and as big as it is. A band of color runs from one of the
    television's crests to the next, each place on it showing the color that
    a crest falling there means; the six colors of the color bars are named
    over it. A pointer rises from the arriving ripple's crest to the band.

    The picture stands still although both ripples are racing by, because it
    is drawn as the television sees it: against its own ripple.
    """

    name = "closeup"
    HEADING = "The ripple, up close"
    LEGEND = [(cl.OWN_RIPPLE, "the television's own, in step with the burst"), (style.SIGNAL, "arriving now")]
    NAMED = [("yellow", (1, 1, 0)), ("red", (1, 0, 0)), ("magenta", (1, 0, 1)), ("blue", (0, 0, 1)), ("cyan", (0, 1, 1)),
             ("green", (0, 1, 0))]
    STEPS = 96                # pieces the band of color is made of
    FAINT = 4.0               # IRE: a ripple smaller than this has its pointer fading out; none at all, no pointer

    def __init__(self, signal: ColorSignal, box: Box = cl.CLOSE, axis: AxisMap = cl.CLOSE_AXIS,
                 heading_y: float = cl.CLOSE_HEADING_Y):
        super().__init__()
        self.signal, self.box, self.axis = signal, box, axis
        self._add_frame("frame", frame(box))
        self._add_text("heading0", style.put(style.label(self.HEADING, size=style.SIZE_HEADING), box.left, heading_y))
        self._legend(heading_y)

        band = cl.CLOSE_BAND
        self._band_ire, self._band_size = color.WHEEL.patches[0].ire[0], color.WHEEL.patches[0].size[0]
        step = band.width / self.STEPS
        for k in range(self.STEPS):
            shade = "#%02X%02X%02X" % tuple(int(round(255 * v)) for v in self.band_color((k + 0.5) / self.STEPS))
            piece = Rectangle(width=step * 1.04, height=band.height, fill_color=shade, fill_opacity=1.0, stroke_width=0)
            self.static.add(piece.move_to([band.left + (k + 0.5) * step, band.cy, 0]))
        self.names = []
        for name, rgb in self.NAMED:
            late = float(color.late_of(color.encode(rgb)[2]))
            text = style.put(style.label(name, size=style.MIN_FONT, color=style.MUTED), axis(late), cl.CLOSE_NAMES_Y, "center")
            self.names.append(self._add_text(f"name:{name}", text, inside="closeup:frame"))
        self.mid = cl.CLOSE_WAVE_Y
        self.static.add(_rule(box.left, self.mid, box.right, self.mid, opacity=0.9))
        for crest in (0.0, 1.0):                           # where the television's own crests are: the ends of the band
            self.static.add(_rule(axis(crest), self.mid, axis(crest), band.bottom, color=cl.OWN_RIPPLE, opacity=0.45))

        self._c = np.linspace(cl.CLOSE_FROM, cl.CLOSE_TO, 161)
        self.own = path(cl.OWN_RIPPLE, 2.4)
        self.arriving = path(style.SIGNAL, 3.0)
        self.stem = path(style.TEXT, 2.0)
        self.pointer = Polygon([-0.07, -0.12, 0], [0.07, -0.12, 0], [0, 0, 0], fill_color=style.TEXT, fill_opacity=1.0,
                               stroke_width=0)
        self.dynamic.add(self.own, self.arriving, self.stem, self.pointer)
        self.marker_x, self.shown = float(axis(0.0)), 0.0

    def band_color(self, late: float) -> tuple[float, float, float]:
        """The color (red, green, blue, each 0 to 1) of the band at a place `late` cycles after the television's crest."""
        return tuple(float(v) for v in color.decode(self._band_ire, self._band_size, color.BURST_ANGLE - 360.0 * late))

    def _legend(self, y: float) -> None:
        x = self.box.right
        for i, (shade, words) in reversed(list(enumerate(self.LEGEND))):
            text = style.put(style.label(words, size=style.MIN_FONT, color=style.MUTED), x, y, anchor="right")
            self._add_text(f"legend{i}", text)
            left = text.get_left()[0]
            sample = path(shade, 3.0)
            set_polyline(sample, [left - 0.52, left - 0.12], [y + 0.09, y + 0.09])
            self.static.add(sample)
            x = left - 0.52 - 0.40

    def _wave(self, size: float, late: float):
        return self.axis(self._c), self.mid + cl.CLOSE_IRE * size * np.cos(2 * np.pi * (self._c - late))

    def refresh(self, tau: float) -> None:
        alpha = self.alpha.get_value()
        size, angle = (float(v) for v in self.signal.ripple(tau))
        late = float(color.late_of(angle))
        set_polyline(self.own, *self._wave(ntsc.IRE_BURST_PEAK, 0.0))
        set_polyline(self.arriving, *self._wave(size, late))
        self.marker_x = float(self.axis(late))
        self.shown = float(np.clip(size / self.FAINT, 0.0, 1.0))
        crest, tip = self.mid + cl.CLOSE_IRE * size, cl.CLOSE_BAND.bottom
        set_polyline(self.stem, [self.marker_x, self.marker_x], [crest, tip - 0.10])
        self.pointer.move_to([self.marker_x, tip - 0.06, 0])
        self.own.set_stroke(opacity=0.8 * alpha)
        self.arriving.set_stroke(opacity=alpha)
        self.stem.set_stroke(opacity=0.8 * self.shown * alpha)
        self.pointer.set_fill(opacity=self.shown * alpha)


# ------------------------------------------------------------- the stages

def line_stage(signal: ColorSignal, below: str = "mono", names=True) -> dict:
    """One line of signal, the row a color television paints from it on the same axis, and one more panel below.

    `below` is "mono" (the row a black-and-white television paints),
    "closeup" (the ripple's timing, magnified) or "none". `names` is the
    picture whose patches are named under the color row: True for the one
    the signal starts with, False for none.
    """
    if below not in ("mono", "closeup", "none"):
        raise ValueError(f"below must be mono, closeup or none (got {below!r})")
    scan = signal.scan
    panels = {
        "plot": WavePlot("plot", cl.PLOT, cl.LINE_AXIS, cl.PLOT_IRE, signal.vertices, signal.level, "Signal on the wire",
                         label_x=cl.IRE_LABEL_X, band=signal.band, under=signal.level_vertices),
        "row": ColorScreen("row", scan, signal.rgb, cl.ROW_X, cl.strip_axis(cl.COLOR_PICTURE), cl.COLOR_ROW,
                           cl.COLOR_PICTURE, heading="A color television paints",
                           heading_at=(cl.PLOT.left, cl.COLOR_HEADING_Y)),
    }
    if names is not False:
        panels["names"] = BarNames(signal.picture_at(0.0) if names is True else names)
    if below == "mono":
        panels["mono"] = ColorScreen("mono", scan, signal.gray, cl.ROW_X, cl.strip_axis(cl.MONO_PICTURE), cl.MONO_ROW,
                                     cl.MONO_PICTURE, heading="A black-and-white television paints",
                                     heading_at=(cl.PLOT.left, cl.MONO_HEADING_Y))
    elif below == "closeup":
        panels["closeup"] = CloseUp(signal)
    return panels


def separation_stage(signal: ColorSignal, apart: Separator) -> dict:
    """The picture sent and the picture a television paints from it; the signal, and the two parts it is taken for."""
    scan = signal.scan
    sent_x, sent_y = cl.screen_axes(cl.SENT_PICTURE, scan.rows)
    painted_x, painted_y = cl.screen_axes(cl.PAINTED_PICTURE, scan.rows)
    return {
        "sent": ColorScreen("sent", scan, signal.rgb, sent_x, sent_y, cl.SENT, cl.SENT_PICTURE, heading="Picture sent",
                            heading_at=(cl.SENT.left, layout.HEADING_Y)),
        "painted": ColorScreen("painted", scan, apart.rgb, painted_x, painted_y, cl.PAINTED, cl.PAINTED_PICTURE,
                               heading="Picture painted", heading_at=(cl.PAINTED.left, cl.PAINTED_HEADING_Y)),
        "wire": WavePlot("wire", cl.WIRE, cl.SEP_AXIS, cl.ire_axis(cl.WIRE), signal.vertices, signal.level,
                         "Signal on the wire", label_x=cl.SEP_LABEL_X, band=signal.band, under=signal.level_vertices,
                         under_live=False),
        "bright": WavePlot("bright", cl.BRIGHT, cl.SEP_AXIS, cl.ire_axis(cl.BRIGHT), partial(apart.vertices, "brightness"),
                           apart.brightness, "Taken as brightness", heading_y=cl.BRIGHT.top + cl.HEADING_UP,
                           color=cl.BRIGHT_PART, label_x=cl.SEP_LABEL_X),
        "part": WavePlot("part", cl.PART, cl.SEP_AXIS, cl.part_axis(cl.PART), partial(apart.vertices, "color"),
                         lambda tau: 0.0, "Taken as color", heading_y=cl.PART.top + cl.HEADING_UP, color=cl.COLOR_PART,
                         label_x=cl.SEP_LABEL_X, guides=((0.0, "0"),)),
    }


def hook_stage(signal: ColorSignal, title: str, subtitle: str) -> dict:
    """The opening: chapter 1's screen, in color, the video's name over it, and two lamps for what the wire is carrying."""
    scan = signal.scan
    lamps = ChipColumn("carries", cl.SOURCE, "One wire carries",
                       [("bright", "Brightness", "a black-and-white picture", style.PHOSPHOR),
                        ("color", "Brightness and color", "a color picture", style.SIGNAL)],
                       lambda tau: "color" if float(signal.gain(tau)) >= 0.5 else "bright", heading_y=cl.SOURCE.top + 0.31)
    return {"crt": ColorScreen("crt", scan, signal.rgb, layout.X_AXIS, layout.row_axis(scan.rows), layout.CRT,
                               layout.PICTURE),
            "video_title": VideoTitle(title, subtitle), "carries": lamps}
