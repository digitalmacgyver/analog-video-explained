"""Panels for the color-under appendix. Each one only draws what `avlib.color_under` says is so.

Most of what is drawn is appendix E's: its wave against time
(`rf_panels.WaveTrace`), part 1's signal plot, its map of what sits where
from slow to fast (`rf_panels.BandMap`). What is new here is small: a plot
and a small television that can be told apart by name when a stage holds
two of each, the shading over a weak patch of tape, a map with a ruler
under it, and a box with one wire on one side and two on the other.

The functions at the end put the panels of each stage together.
"""

from __future__ import annotations

import math

from . import color_under as cu
from . import color_under_layout as cl
from . import layout, overlay, rf, style
from . import rf_layout as rl
from . import rf_panels as rp
from . import tape_panels as tp
from .charts import ScopeTrace, _rule
from .crt import CRTScreen
from .draw import Panel, arrow, frame, path, set_rects
from .layout import AxisMap, Box

CARRIER, COLOR = rp.CARRIER, rp.COLOR        # appendix E's carrier blue and color green, for the same two things
BRIGHTNESS = style.SIGNAL                    # the brightness is the picture signal's own yellow
ROAD = style.PANEL                           # the room a tape has: a quiet slab behind what is put on it
SHADE = style.TEXT                           # the weak patch of tape: a pale wash over each plot
WIRE = style.TEXT                            # the whole picture signal, on a wire
SHADE_OPACITY, ROAD_OPACITY, GHOST_OPACITY = 0.11, 0.45, 0.07
AFTERGLOW = 0.25             # a small screen keeps most of a picture in view, so that a dim stripe down it can be seen


def raster(lines: int, picture=rf.RAMP) -> rf.PlainRaster:
    """A television's own scan for this appendix's screens: the miniature picture, without its colorburst."""
    return rf.PlainRaster(lines, picture=picture, afterglow=AFTERGLOW)


def _heading(panel, text: str, x: float, y: float):
    panel.heading = panel._add_text("heading0", style.put(style.label(text, size=style.SIZE_HEADING), x, y))
    return panel.heading


# ------------------------------------------------------- the carrier stage

class Plot(ScopeTrace):
    """Part 1's signal plot under a name of its own, two lines across on the shared time axis."""

    def __init__(self, name: str, box: Box, model, heading: str, heading_y: float):
        self.name = name                                       # before anything is drawn: the lint tells plots apart by it
        super().__init__(box, model, cl.AXIS, rl.ire_axis(box), window=cl.LINES, t_start=-math.inf, label_x=cl.LABEL_X)
        _heading(self, heading, box.left, heading_y)


class Screen(CRTScreen):
    """A small television under a name of its own, filling `glass`, with its dot's marker scaled to suit."""

    def __init__(self, name: str, model, glass: Box, heading: str, heading_y: float):
        self.name = name
        picture = cl.picture_in(glass)
        super().__init__(model, cl.x_axis(picture), cl.row_axis(picture, model.rows), -math.inf, glass=glass,
                         picture=picture)
        self.spot.scale(picture.height / rl.PICTURE.height)    # appendix E's small screen is the size the marker suits
        _heading(self, heading, glass.left, heading_y)


class Patch(Panel):
    """The weak patch of tape, shaded in every plot at the place where the head is over it, with its name above.

    `rows` is [(box, panel)], one for each plot. The patch comes round once
    a line, so with two lines across it is shaded twice in each plot, and
    the shading does not move. It is as strong as the patch is worn in, and
    is left out of a plot that is not showing.
    """

    name = "patch"

    def __init__(self, tape, rows, label_y: float, text: str = "weak tape"):
        super().__init__()
        self.tape, self._panels = tape, [panel for _, panel in rows]
        spans = [(float(cl.AXIS(a)), float(cl.AXIS(b))) for a, b in tape.patches(0.0, cl.LINES)]
        self.boxes = [[Box(x0, x1, box.bottom + cl.PATCH_INSET, box.top - cl.PATCH_INSET) for x0, x1 in spans]
                      for box, _ in rows]
        self.shades = [path(SHADE, 0, fill=SHADE_OPACITY) for _ in rows]
        for shade, row in zip(self.shades, self.boxes):
            set_rects(shade, [(b.left, b.right, b.bottom, b.top) for b in row])
        self.dynamic.add(*self.shades)
        over = self.boxes[0][-1]                               # the name goes over the last shaded stretch of the first plot
        self.label = self._add_text("label", style.put(style.label(text, size=style.SIZE_LABEL), over.cx, label_y,
                                                       anchor="center"))

    def refresh(self, tau: float) -> None:
        worn = float(self.tape.depth(tau)) * self.alpha.get_value()
        for shade, panel in zip(self.shades, self._panels):
            shade.set_fill(opacity=SHADE_OPACITY * worn * panel.presence)


CARRIER_LATER = ("patch", "gauge", "carrier", "tv_read", "read")       # what act 1 brings in after its first plot


def carrier_panels(machine: cu.Recorder) -> dict:
    """Act 1: one tape played back three ways, on one time axis.

    The picture signal recorded as it is; the carrier whose speed follows
    it; and what playback reads from that carrier's speed. A small
    television beside the first and the last shows the picture each gives,
    and a gauge beside the carrier shows its speed.
    """
    carrier = machine.carrier
    direct = Plot("direct", cl.DIRECT, machine.direct, "Recorded as it is, and played back", cl.ROW_HEADINGS[0])
    wave = rp.WaveTrace("carrier", cl.CARRIER, carrier, cl.AXIS, heading="A carrier, played back off the same tape",
                        heading_y=cl.ROW_HEADINGS[1], dividers=True)
    read = Plot("read", cl.READ, machine.reading, "Read back from the carrier's speed", cl.ROW_HEADINGS[2])
    gauge = tp.SpeedGauge("gauge", cl.SPEED, "Carrier speed", carrier.cycles, top=carrier.fast, bottom=carrier.slow,
                          marks=[(carrier.slow, "sync pulse"), (carrier.fast, "white")])
    return {
        "patch": Patch(machine.tape, [(cl.DIRECT, direct), (cl.CARRIER, wave), (cl.READ, read)], cl.ROW_HEADINGS[0]),
        "tv_direct": Screen("tv_direct", machine.tv_direct, cl.GLASS_DIRECT, "Its picture", cl.ROW_HEADINGS[0]),
        "gauge": gauge,
        "tv_read": Screen("tv_read", machine.tv_read, cl.GLASS_READ, "Its picture", cl.ROW_HEADINGS[2]),
        "direct": direct, "carrier": wave, "read": read,
    }


# -------------------------------------------------------------------- the maps

class Map(rp.BandMap):
    """Appendix E's map with a ruler under it, upright guides at the ruler's marks, and words that can be shown on their own."""

    def __init__(self, name: str, box: Box, axis: AxisMap, heading: str | None = None, heading_y: float = layout.HEADING_Y,
                 floor: float = rl.MAP_FLOOR, headroom: float = rl.MAP_HEADROOM, guides=()):
        super().__init__(name, box, axis, heading=heading, heading_y=heading_y, floor=floor, headroom=headroom,
                         fill=rp.GAP_FILL)
        self.figures: dict = {}
        self.ends: dict = {}
        for value in guides:                                   # faint upright lines: the ruler's marks, carried up the map
            if box.left + 1e-6 < self.x(value) < box.right - 1e-6:
                self.static.add(_rule(self.x(value), box.bottom, self.x(value), box.top, opacity=0.45))

    def add_ruler(self, marks, y: float, tick: float = cl.RULER_TICK) -> None:
        """A tick under the map at each of `marks`, and its figure on baseline `y`."""
        for value in marks:
            x = self.x(value)
            self.static.add(_rule(x, self.box.bottom, x, self.box.bottom - tick, color=style.MUTED, px=1.5))
            figure = style.put(style.label(f"{value:g}", size=style.MIN_FONT, color=style.MUTED), x, y, anchor="center")
            self.figures[value] = self._add_text(f"figure{value:g}", figure)

    def add_ends(self, low: str, high: str, y: float, unit: str | None = None) -> None:
        """Say which way the axis runs, a word at each end on baseline `y`; and between them, what it is measured in."""
        places = [("low", low, self.box.left, "left"), ("high", high, self.box.right, "right")]
        if unit:
            places.append(("unit", unit, self.box.cx, "center"))
        for tag, word, x, anchor in places:
            text = style.put(style.label(word, size=style.MIN_FONT, color=style.MUTED), x, y, anchor=anchor)
            self.ends[tag] = self._add_text(f"end_{tag}", text)

    def add_words(self, key: str, text: str, at: float, up: float = 0.16, shown: float = 1.0) -> None:
        """Words inside the map, centred over `at` and `up` above the floor, that `show` brings in and takes out."""
        self._register(key, shown)
        self._label(key, text, self.x(at), self.floor_y + up, "center", style.TEXT, True)


SIGNAL_PARTS = ("whole", "brightness", "brightness name", "color whole", "color", "color name", "left out")
TAPE_PARTS = ("road", "brightness", "brightness name", "carrier", "color", "color name", "empty")


def signal_map(brightness, color, heading: str = "The picture signal") -> Map:
    """What a picture signal is made of, slow to fast: its brightness, and its color near the fast end.

    `brightness` and `color` are bands or give one for a moment
    (`rf.Morph`): the brightness can be cut short, the color slid. "whole"
    and "color whole" are faint outlines of the two as broadcast, for
    comparing with. Keys: `SIGNAL_PARTS`.
    """
    as_sent = cu.signal_bands()
    chart = Map("signal_map", cl.SIGNAL_MAP, cl.MHZ_AXIS, heading=heading, floor=cl.SIGNAL_FLOOR,
                headroom=cl.SIGNAL_HEADROOM, guides=cl.RULER_MARKS)
    chart.add_band("whole", as_sent["brightness"], BRIGHTNESS, opacity=GHOST_OPACITY)
    chart.add_band("brightness", brightness, BRIGHTNESS)
    chart.add_band("color whole", as_sent["color"], COLOR, height=0.6, opacity=GHOST_OPACITY)
    chart.add_band("color", color, COLOR, height=0.6, opacity=0.45)
    chart.add_words("brightness name", "brightness", 1.5)
    chart.add_words("color name", "color", cu.COLOR_MHZ)
    chart.add_bracket("left out", as_sent["kept"].foot_high, as_sent["brightness"].foot_high, "left out")
    return chart


def tape_map(carrier, road, room, under, heading: str = "On a home tape") -> Map:
    """What is where on the tape, on the signal map's own axis, with the ruler under it.

    `road` is all the tape can hold, `room` the band the brightness carrier
    takes and `under` the color's band, each a band or an `rf.Morph`. The
    carrier's mark sways with `carrier`'s signal and never changes height.
    Keys: `TAPE_PARTS`.
    """
    chart = Map("tape_map", cl.TAPE_MAP, cl.MHZ_AXIS, heading=heading, heading_y=cl.TAPE_HEADING_Y, floor=cl.TAPE_FLOOR,
                headroom=cl.TAPE_HEADROOM, guides=cl.RULER_MARKS)
    slab = (cl.TAPE_MAP.height - cl.TAPE_FLOOR - 0.06) / chart.full        # the road reaches nearly to the top of the map
    chart.add_band("road", road, ROAD, height=slab, opacity=ROAD_OPACITY)
    chart.add_band("brightness", room, BRIGHTNESS, height=rp.BAND_TALL)
    chart.add_band("color", under, COLOR, height=0.34, opacity=0.45)
    chart.add_carrier("carrier", carrier.mhz, CARRIER, label="the carrier",
                      label_x=chart.x((cu.SYNC_TIP_MHZ + cu.WHITE_MHZ) / 2))
    chart.add_words("brightness name", "brightness", 5.15)
    chart.add_words("color name", "color", cu.COLOR_UNDER_MHZ)
    chart.add_words("empty", "empty", (0.0 + cu.CARRIER_LOW) / 2, up=0.95)
    chart.add_ruler(cl.RULER_MARKS, cl.RULER_Y)
    chart.add_ends("slower", "faster", cl.ENDS_Y, unit="megahertz: millions of waves each second")
    return chart


class Junction(Panel):
    """A box in the recorder with one wire on one side and two on the other, each wire named.

    As drawn for recording, the picture signal comes in at the top and
    brightness and color leave at the bottom. With `joins` it is the box
    that puts them back together: the two come in at the top and the
    picture signal leaves at the bottom.
    """

    name = "parts"

    def __init__(self, joins: bool = False):
        super().__init__()
        self.joins, room = joins, cl.PARTS
        _heading(self, "Put back together" if joins else "Taken apart", room.left, cl.PARTS_HEADING_Y)
        names = {text: style.label(text, size=style.SIZE_LABEL) for text in ("picture signal", "brightness", "color")}
        first = room.left + names["brightness"].width / 2 + 0.02           # each of the pair is in line with its name
        xs = (first, 2 * room.cx - first)
        gap = cl.WIRE_GAP
        if joins:
            name_y = room.top - 0.24
            top = name_y - cl.WIRE_NAME - cl.FORK
            self.box = box = Box(room.cx - cl.PARTS_BOX_WIDE / 2, room.cx + cl.PARTS_BOX_WIDE / 2, top - cl.PARTS_BOX_TALL, top)
            self.pair = [((x, box.top + cl.FORK), (x, box.top + gap)) for x in xs]
            self.stem = ((room.cx, box.bottom - gap), (room.cx, box.bottom - cl.STEM))
        else:
            top = room.top - cl.STEM
            self.box = box = Box(room.cx - cl.PARTS_BOX_WIDE / 2, room.cx + cl.PARTS_BOX_WIDE / 2, top - cl.PARTS_BOX_TALL, top)
            self.stem = ((room.cx, room.top), (room.cx, box.top + gap))
            self.pair = [((x, box.bottom - gap), (x, box.bottom - cl.FORK)) for x in xs]
            name_y = box.bottom - cl.FORK - cl.WIRE_LABEL
        self._add_frame("box", frame(box))
        inside_top, inside_bottom = (box.bottom, box.top) if joins else (box.top, box.bottom)       # the stem's side, the pair's
        self.static.add(_rule(room.cx, inside_top, room.cx, box.cy, color=WIRE, px=2.0))
        for x, color in zip(xs, (BRIGHTNESS, COLOR)):
            self.static.add(_rule(room.cx, box.cy, x, inside_bottom, color=color, px=2.0))
        self.wires = [self._add_mark("stem", arrow(*self.stem, color=WIRE)),
                      *(self._add_mark(f"wire{i}", arrow(*ends, color=color))
                        for i, (ends, color) in enumerate(zip(self.pair, (BRIGHTNESS, COLOR))))]
        middle = (self.stem[0][1] + self.stem[1][1]) / 2
        self.names = {"picture signal": self._add_text("in", style.put(names["picture signal"], room.cx + 0.16, middle - 0.08))}
        for text, x in zip(("brightness", "color"), xs):
            self.names[text] = self._add_text(text, style.put(names[text], x, name_y, anchor="center"))

    def refresh(self, tau: float) -> None:
        pass


def map_panels(tv, carrier, bands: dict, joins: bool = False, signal_heading: str = "The picture signal",
               screen_heading: str = "The picture") -> dict:
    """Acts 2 to 4: a small television, the box that takes the signal apart (or puts it together), and the two maps.

    `bands` holds what the maps draw, each a band or an `rf.Morph`: "road",
    "room" (the brightness carrier's band on the tape), "under" (the color
    on the tape), and in the signal's map "brightness" and "color".
    """
    return {
        "screen": rp.small_screen(tv, screen_heading),
        "signal_map": signal_map(bands["brightness"], bands["color"], signal_heading),
        "tape_map": tape_map(carrier, bands["road"], bands["room"], bands["under"]),
        "parts": Junction(joins),
    }


# ------------------------------------------------------------------ the hook

def hook_panels(tv, title: str, subtitle: str) -> dict:
    """The opening: the tape chapters' television, and beside it the map of what its picture signal is made of."""
    as_sent = cu.signal_bands()
    chart = Map("map", cl.HOOK_MAP, cl.HOOK_AXIS, heading="What its signal is made of", heading_y=cl.HOOK_HEADING_Y,
                floor=cl.SIGNAL_FLOOR, headroom=cl.SIGNAL_HEADROOM)
    chart.add_band("brightness", as_sent["brightness"], BRIGHTNESS)
    chart.add_band("color", as_sent["color"], COLOR, height=0.6, opacity=0.45)
    chart.add_words("brightness name", "brightness", 1.3)
    chart.add_words("color name", "color", cu.COLOR_MHZ)
    chart.add_ends("slower", "faster", cl.HOOK_ENDS_Y)
    return {"crt": CRTScreen(tv, layout.X_AXIS, layout.row_axis(tv.rows), -math.inf),
            "video_title": overlay.VideoTitle(title, subtitle), "map": chart}
