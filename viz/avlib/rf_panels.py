"""Panels for the broadcast appendix. Each one only draws what `avlib.rf` says is so.

Two kinds of picture, and the step between them is the subject of the
video. A `WaveTrace` draws a wave against time, written across its box by a
moving head exactly as part 1's signal plot is, on the same time axis. A
`BandMap` lays things out by how fast their waves are, slow at the left and
fast at the right: the dial with a slot for each channel, and the map of
the inside of one channel. A `BandMap` is general: give it bands and marks
whose places are functions of the clock (`rf.Morph`, `rf.Sway`) and it shows
them changing shape or being moved along the axis.

The functions at the end put the panels of each stage together.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from manim import VGroup

from . import layout, ntsc, overlay, rf, style
from . import rf_layout as rl
from . import tape_panels as tp
from .charts import ScopeTrace, _rule
from .crt import CRTScreen
from .draw import Panel, frame, path, set_polygons, set_polyline, set_segments
from .layout import AxisMap, Box
from .qa import LintItem
from .raster import AE

CARRIER = "#7AA2FF"          # a carrier wave, and a carrier's mark on the dial
COLOR = "#9FFF80"            # the color signal's place in a channel
SOUND = "#F84488"            # the sound, and its carrier
GAP_FILL = "#0E1219"         # the parts of the dial that are nobody's slot
BAND_TALL = 0.62             # a band's height beside its carrier at full strength: the carrier stands well above it
AFTERGLOW = 0.03             # part 1's own: the glow fades behind the dot, so a newly tuned picture reads as it is painted


def _const(value):
    """`value` as a function of the clock: itself if it already is one."""
    return value if callable(value) else (lambda tau, value=value: value)


def _heading(panel, text: str, x: float, y: float):
    panel.heading = panel._add_text("heading0", style.put(style.label(text, size=style.SIZE_HEADING), x, y))
    return panel.heading


# -------------------------------------------------------------- wave traces

class WaveTrace(Panel):
    """A wave against time, written left to right across a fixed window by a moving head.

    It keeps time exactly as `charts.ScopeTrace` does (same window, same
    wrap, the previous sweep left dimmed ahead of the head), so a wave drawn
    under a signal plot on the same time axis has each moment directly under
    the same moment of the signal.

    `source` is anything with `wave_vertices(t0, t1)`: a carrier, the air, a
    tuner, a sound. `top` is the wave's largest swing; it swings about the
    middle of the box. With `outline` (anything with `outline_vertices`) the
    wave's upper outline can be drawn over it in the picture signal's color:
    `show_outline` says how strongly.
    """

    GAP = ScopeTrace.GAP          # blank stretch kept ahead of the head, in line periods
    PAD_Y = 0.08                  # between the wave's largest swing and the frame

    def __init__(self, name: str, box: Box, source, time_axis: AxisMap, top: float = 1.0, window: float = rl.LINES,
                 color: str = CARRIER, heading: str | None = None, heading_y: float = layout.HEADING_Y, outline=None,
                 dividers: bool = False, side: str | None = None, px: float = 2.0):
        super().__init__()
        self.name, self.box, self.source, self.time_axis, self.window = name, box, source, time_axis, float(window)
        self.y_axis = AxisMap(-top, top, box.bottom + self.PAD_Y, box.top - self.PAD_Y)
        self._add_frame("frame", frame(box))
        self.static.add(_rule(box.left, box.cy, box.right, box.cy, opacity=0.9))
        for k in range(1, int(window)) if dividers else ():
            x = time_axis(k)
            self.static.add(_rule(x, box.bottom, x, box.top, opacity=0.6))
        self.heading = None
        if heading:
            _heading(self, heading, box.left, heading_y)
        self.side = None
        if side:                                               # a name for the plot, in the left column beside it
            self.side = self._add_text("side", style.put(style.label(side, size=style.SIZE_HEADING), rl.LABEL_X,
                                                         box.cy - 0.09, anchor="right"))
        self.old_wave, self.wave = path(color, px), path(color, px)
        self.old_outline, self.outline = path(style.SIGNAL, 3.0), path(style.SIGNAL, 3.0)
        self.head = path(style.TEXT, 1.5)
        self.dynamic.add(self.old_wave, self.wave, self.old_outline, self.outline, self.head)
        self._outline, self._outline_shown = outline, 0.0

    def window_start(self, tau: float) -> float:
        """The moment drawn at the window's left edge when the clock reads `tau`."""
        return self.window * float(np.floor(tau / self.window))

    def x_of(self, t: float, tau: float) -> float:
        """Where the wave of time `t` is drawn when the clock reads `tau`."""
        return float(self.time_axis(t - self.window_start(tau)))

    def show_outline(self, amount: float) -> None:
        """How strongly the outline shows: 0 hidden, 1 fully drawn. It takes effect on the next refresh."""
        if self._outline is None:
            raise ValueError(f"the plot {self.name!r} was given no outline to show")
        self._outline_shown = float(np.clip(amount, 0.0, 1.0))

    @property
    def outline_shown(self) -> float:
        return self._outline_shown

    def _draw(self, curve, vertices, t0: float, t1: float, origin: float) -> None:
        if t1 > t0:
            times, values = vertices(t0, t1)
            set_polyline(curve, self.time_axis(times - origin), self.y_axis(values))
        else:
            curve.clear_points()

    def refresh(self, tau: float) -> None:
        alpha = self.alpha.get_value()
        start = self.window_start(tau)
        ahead = tau + self.GAP - self.window                   # the oldest of the previous sweep still showing
        self._draw(self.wave, self.source.wave_vertices, start, tau, start)
        self._draw(self.old_wave, self.source.wave_vertices, ahead, start, start - self.window)
        shown = self._outline_shown * alpha
        if shown > 0:
            self._draw(self.outline, self._outline.outline_vertices, start, tau, start)
            self._draw(self.old_outline, self._outline.outline_vertices, ahead, start, start - self.window)
        else:
            self.outline.clear_points()
            self.old_outline.clear_points()
        x = self.time_axis(tau - start)
        set_polyline(self.head, [x, x], [self.box.bottom, self.box.top])
        self.wave.set_stroke(opacity=alpha)
        self.old_wave.set_stroke(opacity=0.32 * alpha)
        self.outline.set_stroke(opacity=shown)
        self.old_outline.set_stroke(opacity=0.4 * shown)
        self.head.set_stroke(opacity=0.55 * alpha)


def signal_plot(box: Box, model, heading: str, heading_y: float = layout.HEADING_Y, time_axis: AxisMap = rl.AXIS,
                label_x: float = rl.LABEL_X) -> ScopeTrace:
    """Part 1's signal plot in one of this appendix's boxes: two lines across, on the shared time axis."""
    plot = ScopeTrace(box, model, time_axis, rl.ire_axis(box), window=rl.LINES, t_start=-math.inf, label_x=label_x)
    _heading(plot, heading, box.left, heading_y)
    return plot


class Callout(Panel):
    """Words under a stretch of a plot, with a bracket marking the stretch. It does not move."""

    TICK = 0.08

    def __init__(self, name: str, x0: float, x1: float, text: str, rail_y: float, text_y: float, anchor: str = "left"):
        super().__init__()
        self.name, self.x0, self.x1, self.rail_y = name, float(x0), float(x1), float(rail_y)
        bracket = path(style.MUTED, 1.8)
        bracket.set_points_as_corners([[x0, rail_y + self.TICK, 0], [x0, rail_y, 0], [x1, rail_y, 0],
                                       [x1, rail_y + self.TICK, 0]])
        self.static.add(bracket)
        at = {"left": x0, "right": x1, "center": (x0 + x1) / 2}[anchor]
        self.text = self._add_text("text", style.put(style.label(text, size=style.SIZE_LABEL), at, text_y, anchor=anchor))

    def refresh(self, tau: float) -> None:
        pass


class Note(Panel):
    """A few lines of words that stay where they are put: `lines` one under another from baseline `y`."""

    def __init__(self, name: str, lines, x: float, y: float, anchor: str = "left", size: float = style.SIZE_LABEL,
                 color: str = style.MUTED, pitch: float = 0.34):
        super().__init__()
        self.name = name
        self.texts = [self._add_text(f"line{i}", style.put(style.label(line, size=size, color=color), x, y - i * pitch,
                                                          anchor=anchor))
                      for i, line in enumerate(lines)]

    def refresh(self, tau: float) -> None:
        pass


# ------------------------------------------------------------ the band map

@dataclass
class _BandItem:
    band: object                  # tau -> rf.Band
    height: object                # tau -> share of the map's full height
    power: object                 # tau -> 0..1: how much of it is there at all
    opacity: float
    shape: object


@dataclass
class _MarkItem:
    at: object                    # tau -> place along the axis
    height: object                # tau -> share of the map's full height
    shape: object


@dataclass
class Bracket:
    """A measuring bracket under a map: from `x0` to `x1`, with a figure under it."""
    x0: float
    x1: float
    text: object
    shape: object


class BandMap(Panel):
    """What sits where along an axis that runs from slow waves at the left to fast ones at the right.

    Three kinds of thing stand on the map's floor. A band (`add_band`) is a
    filled shape as wide as the stretch of the axis something takes up
    (`rf.Band`, or anything that gives the band at a moment: `rf.Morph`
    changes its shape or slides it along). A carrier (`add_carrier`) is a
    single upright line; its place and height may be functions of the clock.
    A slot (`add_slot`) is a fixed compartment, with a number under it if
    wanted. `add_bracket` measures a stretch underneath.

    Every band, carrier and bracket has a key. `show(key, amount)` brings it
    in or takes it out, so a map can be built up one thing at a time. Labels
    are fixed where they are first put; they never follow a moving mark.
    Whatever runs past the ends of the map is cut off at its frame.
    """

    def __init__(self, name: str, box: Box, axis: AxisMap, heading: str | None = None,
                 heading_y: float = layout.HEADING_Y, floor: float = rl.MAP_FLOOR, headroom: float = rl.MAP_HEADROOM,
                 fill: str = style.SURFACE):
        super().__init__()
        self.name, self.box, self.axis = name, box, axis
        self.floor_y = box.bottom + floor
        self.full = box.height - floor - headroom              # the height of a mark at full strength
        self._low, self._high = float(axis.inverse(box.left)), float(axis.inverse(box.right))
        self._add_frame("frame", frame(box, fill=fill))
        self.heading = _heading(self, heading, box.left, heading_y) if heading else None
        self._slot_shapes, self._floor = VGroup(), _rule(box.left, self.floor_y, box.right, self.floor_y, opacity=0.9)
        self.static.add(self._slot_shapes, self._floor)
        self.slots: dict = {}
        self.numbers: dict = {}
        self.bands: dict[str, _BandItem] = {}
        self.carriers: dict[str, _MarkItem] = {}
        self.brackets: dict[str, Bracket] = {}
        self.labels: dict = {}
        self._texts: dict[str, tuple] = {}                      # key -> (the words that go with it, the frame they are inside)
        self._shown: dict[str, float] = {}
        self._fills, self._lines, self._words = VGroup(), VGroup(), VGroup()
        self.dynamic.add(self._fills, self._lines, self._words)

    def x(self, value: float) -> float:
        """Scene x for a place along the axis."""
        return float(self.axis(value))

    # -- fixed parts

    def add_slot(self, key, low: float, high: float, number: str | None = None, number_y: float | None = None,
                 edge: str = style.PANEL) -> Box:
        """A compartment from `low` to `high`, the full height of the map, with `number` written under it."""
        slot = Box(self.x(low), self.x(high), self.box.bottom, self.box.top)
        self._slot_shapes.add(frame(slot, radius=0.0, edge=edge, px=1.2))
        self.slots[key] = slot
        if number is not None:
            text = style.put(style.label(number, size=style.SIZE_LABEL), slot.cx, number_y, anchor="center")
            self.numbers[key] = self._add_text(f"number{key}", text)
        return slot

    def add_ends(self, low: str, high: str, y: float) -> None:
        """Say which way the axis runs: a word at its low end and one at its high end, on baseline `y`."""
        for tag, word, x, anchor in (("low", low, self.box.left, "left"), ("high", high, self.box.right, "right")):
            self._add_text(f"end_{tag}", style.put(style.label(word, size=style.MIN_FONT, color=style.MUTED), x, y,
                                                   anchor=anchor))

    # -- things that can change

    def _register(self, key: str, shown: float) -> None:
        if key in self._shown:
            raise ValueError(f"the map {self.name!r} already has something called {key!r}")
        self._shown[key] = float(shown)

    def _label(self, key: str, text: str, x: float, y: float, anchor: str, color: str, inside: bool) -> None:
        label = style.put(style.label(text, size=style.SIZE_LABEL, color=color), x, y, anchor=anchor)
        self.labels[key] = label
        self._texts[key] = (label, f"{self.name}:frame" if inside else None)
        self._words.add(label)

    def add_band(self, key: str, band, color: str, height=1.0, opacity: float = 0.32, power=None, label: str | None = None,
                 label_at: float | None = None, label_up: float = 0.16, shown: float = 1.0) -> None:
        """A band standing on the floor. `band` is an `rf.Band` or gives one for a moment (`rf.Morph`).

        `height` is its share of the map's full height and `power` (0 to 1)
        how much of it is there at all; either may be a function of the
        clock. `label` is written inside it, `label_up` above the floor,
        centred on `label_at` (default: the band's middle as first drawn).
        """
        self._register(key, shown)
        shape = path(color, 2.0, fill=opacity)
        self.bands[key] = _BandItem(_const(band), _const(height), _const(1.0 if power is None else power), opacity, shape)
        self._fills.add(shape)
        if label:
            at = self.bands[key].band(0.0).centre if label_at is None else label_at
            self._label(key, label, self.x(at), self.floor_y + label_up, "center", style.TEXT, True)

    def add_carrier(self, key: str, at, color: str, height=1.0, label: str | None = None, label_x: float | None = None,
                    label_anchor: str = "center", shown: float = 1.0, px: float = 3.5) -> None:
        """A carrier: an upright line at `at`, `height` of the map's full height tall; either may follow the clock.

        `label` is written above the tallest marks, over where the carrier
        first stands (or at scene x `label_x`).
        """
        self._register(key, shown)
        shape = path(color, px)
        self.carriers[key] = _MarkItem(_const(at), _const(height), shape)
        self._lines.add(shape)
        if label:
            x = self.x(float(self.carriers[key].at(0.0))) if label_x is None else label_x
            self._label(key, label, x, self.floor_y + self.full + rl.LABEL_UP, label_anchor, style.TEXT, True)

    def add_bracket(self, key: str, low: float, high: float, text: str, row: int = 0, shown: float = 1.0) -> Bracket:
        """Measure the stretch from `low` to `high` with a bracket under the map and `text` under that."""
        self._register(key, shown)
        x0, x1 = self.x(low), self.x(high)
        rail = self.box.bottom - rl.BRACKET_DROP - row * rl.BRACKET_PITCH
        shape = path(style.MUTED, 1.8)
        shape.set_points_as_corners([[x0, rail + 0.10, 0], [x0, rail, 0], [x1, rail, 0], [x1, rail + 0.10, 0]])
        words = style.put(style.label(text, size=style.SIZE_LABEL), (x0 + x1) / 2, rail - rl.BRACKET_TEXT, anchor="center")
        self.brackets[key] = Bracket(x0, x1, words, shape)
        self._texts[key] = (words, None)
        self._lines.add(shape)
        self._words.add(words)
        return self.brackets[key]

    def show(self, key: str, amount: float) -> None:
        """How strongly one band, carrier or bracket shows: 0 hidden, 1 fully drawn. It takes effect on the next refresh."""
        if key not in self._shown:
            raise KeyError(f"the map {self.name!r} has nothing called {key!r}")
        self._shown[key] = float(np.clip(amount, 0.0, 1.0))

    def shown(self, key: str) -> float:
        return self._shown[key]

    # -- where things are

    def outline(self, key: str, tau: float) -> list[tuple[float, float]]:
        """The corners of a band's shape at `tau`, in scene coordinates, cut off at the ends of the map."""
        item = self.bands[key]
        band, tall = item.band(tau), self.full * float(item.height(tau))
        a, b = max(self._low, band.foot_low), min(self._high, band.foot_high)
        if b <= a:
            return []
        inner = [v for v in (band.low, band.high) if a < v < b]
        top = [(self.x(v), self.floor_y + tall * band.share(v)) for v in (a, *inner, b)]
        return [(self.x(a), self.floor_y), *top, (self.x(b), self.floor_y)]

    def carrier_tip(self, key: str, tau: float) -> tuple[float, float]:
        """Scene (x, y) of the top of a carrier's line at `tau`."""
        item = self.carriers[key]
        return self.x(float(item.at(tau))), self.floor_y + self.full * float(item.height(tau))

    def lint_items(self) -> list:
        items = super().lint_items()
        for key, (text, inside) in self._texts.items():
            if self._shown[key] > 0:
                items.append(LintItem(f"{self.name}:{key}", text, "text", inside))
        return items

    def refresh(self, tau: float) -> None:
        alpha = self.alpha.get_value()
        for key, item in self.bands.items():
            there = self._shown[key] * alpha * float(np.clip(item.power(tau), 0.0, 1.0))
            set_polygons(item.shape, [self.outline(key, tau)] if there > 0 else [])
            item.shape.set_fill(opacity=item.opacity * there).set_stroke(opacity=there)
        for key, item in self.carriers.items():
            there = self._shown[key] * alpha
            x, y = self.carrier_tip(key, tau)
            inside = self.box.left < x < self.box.right and y > self.floor_y + 1e-6
            set_polyline(item.shape, [x, x], [self.floor_y, y]) if inside and there > 0 else item.shape.clear_points()
            item.shape.set_stroke(opacity=there)
        for key, bracket in self.brackets.items():
            bracket.shape.set_stroke(opacity=self._shown[key] * alpha)
        for key, (text, _) in self._texts.items():
            text.set_fill(opacity=self._shown[key] * alpha)


def dial(stations, box: Box = rl.DIAL, axis: AxisMap = rl.DIAL_AXIS, heading: str = "The dial",
         heading_y: float = layout.HEADING_Y, channels=range(2, 7)) -> BandMap:
    """The air sorted by speed: a slot for each channel, and in each station's slot its carrier and the room it takes.

    A carrier's line rises and falls with the carrier's strength, so the
    dial is as alive as the waves it stands for. A station not yet on the
    air (`Station.since`) shows nothing until it is.
    """
    chart = BandMap("dial", box, axis, heading=heading, heading_y=heading_y, floor=0.12, headroom=0.12, fill=GAP_FILL)
    for channel in channels:
        chart.add_slot(channel, *rf.channel_edges(channel), number=str(channel), number_y=rl.DIAL_NUMBERS_Y)
    chart.add_ends("slower", "faster", rl.DIAL_NUMBERS_Y)
    room = rf.channel_bands()["picture"]
    for st in stations:
        chart.add_band(f"band{st.channel}", room.moved(st.low), style.SIGNAL, height=BAND_TALL, power=st.power)
        chart.add_carrier(f"carrier{st.channel}", st.picture, CARRIER, height=st.strength)
    return chart


class TunerWindow(Panel):
    """The tuner, drawn as a window on the dial: a frame one slot wide, round the slot and the number under it."""

    name = "window"

    def __init__(self, tuner, chart: BandMap):
        super().__init__()
        self.tuner, self.chart = tuner, chart
        self.frame = path(style.TEXT, 2.5)
        self.dynamic.add(self.frame)

    def box_at(self, tau: float) -> Box:
        """Where the window is at `tau`."""
        low, high = self.tuner.window(tau)
        return Box(self.chart.x(low), self.chart.x(high), rl.DIAL_NUMBERS_Y - rl.WINDOW_DROP,
                   self.chart.box.top + rl.WINDOW_RISE)

    def refresh(self, tau: float) -> None:
        b = self.box_at(tau)
        set_polygons(self.frame, [[(b.left, b.bottom), (b.right, b.bottom), (b.right, b.top), (b.left, b.top)]])
        self.frame.set_stroke(opacity=self.alpha.get_value())


class Zoom(Panel):
    """Two lines fanning out from the foot of the tuner's window to a stretch of the map below: "this, enlarged"."""

    name = "zoom"

    def __init__(self, window: TunerWindow, chart: BandMap, low: float = 0.0, high: float = rf.CHANNEL_MHZ):
        super().__init__()
        self.window, self.chart, self.low, self.high = window, chart, low, high
        self.fan = path(style.MUTED, 1.5)
        self.dynamic.add(self.fan)

    def lines(self, tau: float) -> list[tuple[tuple[float, float], tuple[float, float]]]:
        """[(from, to), (from, to)]: the left-hand line and the right-hand one."""
        b, top = self.window.box_at(tau), self.chart.box.top
        return [((b.left, b.bottom), (self.chart.x(self.low), top)), ((b.right, b.bottom), (self.chart.x(self.high), top))]

    def refresh(self, tau: float) -> None:
        set_segments(self.fan, self.lines(tau))
        self.fan.set_stroke(opacity=0.8 * self.alpha.get_value())


def channel_map(station, sway, picture=None, box: Box = rl.MAP, axis: AxisMap = rl.MAP_AXIS, heading: str | None = None,
                heading_y: float = rl.MIDDLE_HEADING_Y) -> BandMap:
    """The inside of one channel, enlarged: measured in megahertz from the slot's lower edge.

    The picture's band (pass an `rf.Morph` as `picture` to change its
    shape), the picture carrier rising and falling with `station`'s signal,
    the color signal's band inside the picture's, and the sound carrier,
    nudged along the axis by `sway`. Keys: "picture", "picture carrier",
    "color", "sound carrier", and the brackets "width" and "sound gap".
    """
    inside = rf.channel_bands()
    chart = BandMap("map", box, axis, heading=heading or f"Inside channel {station.channel}", heading_y=heading_y,
                    fill=GAP_FILL)
    chart.add_slot("slot", 0.0, rf.CHANNEL_MHZ, edge=style.MUTED)
    chart.add_band("picture", inside["picture"] if picture is None else picture, style.SIGNAL, height=BAND_TALL,
                   label="the picture", label_at=2.6)
    chart.add_band("color", inside["color"], COLOR, height=0.34, opacity=0.45, label="color", label_up=0.16)
    chart.add_carrier("picture carrier", rf.CARRIERS_UP["picture"], CARRIER, height=station.strength,
                      label="picture carrier")
    chart.add_carrier("sound carrier", lambda tau: rf.CARRIERS_UP["sound"] + float(sway(tau)), SOUND, height=0.5,
                      label="sound carrier", label_x=axis(rf.CHANNEL_MHZ) - 0.14, label_anchor="right")    # ends inside the slot
    chart.add_bracket("width", 0.0, rf.CHANNEL_MHZ, "6 MHz", row=0)
    chart.add_bracket("sound gap", rf.CARRIERS_UP["picture"], rf.CARRIERS_UP["sound"], "4.5 MHz", row=1)
    return chart


# ------------------------------------------------------- the smaller parts

def raster(lines: int, picture=rf.RAMP) -> rf.PlainRaster:
    """A television's own scan for this appendix's screens: the miniature picture, a whole picture kept in view."""
    return rf.PlainRaster(lines, picture=picture, afterglow=AFTERGLOW)


def small_screen(model, heading: str = "The television") -> CRTScreen:
    """A small television in the left column, painting `model`."""
    screen = CRTScreen(model, rl.X_AXIS, rl.row_axis(model.rows), -math.inf, glass=rl.GLASS, picture=rl.PICTURE)
    _heading(screen, heading, rl.GLASS.left, layout.HEADING_Y)
    return screen


def strength_gauge(carrier, box: Box = rl.STRENGTH) -> tp.SpeedGauge:
    """How strong the carrier is right now, from nothing at the left to its strongest at the right."""
    return tp.SpeedGauge("strength", box, "Carrier strength", carrier.strength, top=1.0,
                         marks=[(rf.AT_WHITE, "white"), (rf.AT_SYNC, "sync pulse")])


def station_chips(tuner, heading: str = "The tuner is on") -> tp.ChipColumn:
    """A lamp for each station, in the left column; the one the tuner is letting through is lit."""
    stations = sorted(tuner.stations, key=lambda st: st.channel)
    notes = ["a faster carrier"] * len(stations)
    notes[0], notes[-1] = "slowest carrier", "fastest carrier"
    specs = [(str(st.channel), f"Channel {st.channel}", note, style.TEXT) for st, note in zip(stations, notes)]

    def which(tau: float):
        station = tuner.station(tau)
        return None if station is None else str(station.channel)

    pitch = tp.ChipColumn.CHIP_HEIGHT + 0.28
    box = Box(rl.LEFT.left, rl.LEFT.right, rl.TOP - pitch * len(specs), rl.TOP)
    return tp.ChipColumn("tuned_to", box, heading, specs, which, heading_y=layout.HEADING_Y, pitch=pitch)


# ---------------------------------------------------------------- the stages

AIR_STRIPS = tuple(f"strip{channel}" for channel, _ in rf.TOWN)       # the air stage's first arrangement...
AIR_DIAL = ("dial", "window", "tuned", "chips")                       # ...and what takes its place


def hook_panels(tv, carrier, title: str, subtitle: str) -> dict:
    """The opening: part 1's television, and beside it its signal, "down a wire", or the same as a wave "through the air".

    The two plots share a box and a time axis; a scene shows one at a time.
    """
    wire = signal_plot(rl.HOOK_PLOT, tv, "Down a wire", rl.HOOK_HEADING_Y, rl.HOOK_AXIS, rl.HOOK_LABEL_X)
    air = WaveTrace("air", rl.HOOK_PLOT, carrier, rl.HOOK_AXIS, heading="Through the air", heading_y=rl.HOOK_HEADING_Y,
                    outline=carrier, dividers=True)
    return {"crt": CRTScreen(tv, layout.X_AXIS, layout.row_axis(tv.rows), -math.inf),
            "video_title": overlay.VideoTitle(title, subtitle), "wire": wire, "air": air}


def wave_panels(signal, carrier) -> dict:
    """Act 1: the picture signal and, under it on the same time axis, the carrier whose strength it sets."""
    rail = rl.CARRIER.bottom - 0.14
    return {
        "screen": small_screen(signal), "gauge": strength_gauge(carrier),
        "signal": signal_plot(rl.SIGNAL, signal, "Picture signal"),
        "carrier": WaveTrace("carrier", rl.CARRIER, carrier, rl.AXIS, heading="The carrier",
                             heading_y=rl.CARRIER_HEADING_Y, outline=carrier, dividers=True),
        "strongest": Callout("strongest", rl.AXIS(0.0), rl.AXIS(ntsc.SYNC_END), "strongest in the sync pulse", rail,
                             rl.NOTES_Y, "left"),
        "weakest": Callout("weakest", rl.AXIS(1.0 + AE - 0.12), rl.AXIS(1.0 + AE), "weakest at white", rail, rl.NOTES_Y,
                           "right"),
    }


def air_panels(stations, air, tuner) -> dict:
    """Act 2: each station's carrier and their pile in the air; then the dial, the tuner's window and what it lets through.

    The strips (`AIR_STRIPS`) and the dial with its companions (`AIR_DIAL`)
    take the same room: a scene shows one arrangement at a time.
    """
    panels = {}
    for i, (st, box) in enumerate(zip(sorted(stations, key=lambda st: st.channel), rl.STRIPS)):
        panels[f"strip{st.channel}"] = WaveTrace(f"strip{st.channel}", box, st.carrier, rl.AXIS,
                                                 heading="Three stations, three carriers" if i == 0 else None,
                                                 side=f"Channel {st.channel}")
    panels["air"] = WaveTrace("air", rl.LOWER, air, rl.AXIS, top=len(stations), heading="In the air: all of them at once",
                              heading_y=rl.LOWER_HEADING_Y, px=1.6)
    chart = dial(stations)
    panels.update({"dial": chart, "window": TunerWindow(tuner, chart),
                   "tuned": WaveTrace("tuned", rl.MIDDLE, tuner, rl.AXIS, heading="Through the tuner",
                                      heading_y=rl.MIDDLE_HEADING_Y, outline=tuner),
                   "chips": station_chips(tuner)})
    return panels


def map_panels(stations, tuner, station, picture, sway, tv) -> dict:
    """Act 3: the dial with the tuner's window on one slot, and that slot enlarged into a map underneath."""
    chart = dial(stations)
    window = TunerWindow(tuner, chart)
    inside = channel_map(station, sway, picture)
    gloss = Note("gloss", ["MHz is megahertz:", "millions of waves", "each second"], rl.LEFT.left, rl.GLOSS_Y)
    return {"screen": small_screen(tv), "dial": chart, "map": inside, "zoom": Zoom(window, inside), "window": window,
            "gloss": gloss}


def receiver_panels(stations, tuner, tv, sound) -> dict:
    """Act 4: the dial and the tuner; the carrier that comes through; the picture signal read off it; the screen; the sound."""
    chart = dial(stations)
    tuned = WaveTrace("tuned", rl.MIDDLE, tuner, rl.AXIS, heading="Through the tuner", heading_y=rl.MIDDLE_HEADING_Y,
                      outline=tuner, dividers=True)
    heard = WaveTrace("sound", rl.SOUND, sound, rl.SOUND_AXIS, color=SOUND, heading="Sound",
                      heading_y=rl.LOWER_HEADING_Y)
    slot = chart.slots[rf.RECORDER_CHANNEL]
    recorder = Note("recorder", ["a video recorder"], slot.cx, layout.HEADING_Y, anchor="center", color=style.TEXT)
    return {"screen": small_screen(tv), "sound": heard, "dial": chart, "window": TunerWindow(tuner, chart),
            "tuned": tuned, "signal": signal_plot(rl.LOWER, tv, "Picture signal", rl.LOWER_HEADING_Y),
            "recorder": recorder}
