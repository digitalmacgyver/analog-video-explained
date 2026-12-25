"""Appendix B3's panels: the three lanes and the adding, the plug, two screens side by side, and the stages built of them.

Each one only draws what the model (`avlib/svideo.py`, over appendix B1's
`avlib/color.py`) says at the clock's time, on the grid in
`avlib/svideo_layout.py`. The plots and screens are appendix B1's own
(`color_panels.WavePlot`, `ColorScreen`); what is new here is a lane that can
show a thin line of what was sent under a television's guess at it
(`LanePlot`), the lane in which the two signals slide together into their
sum (`MixPlot`), and the plug (`Plug`).

    wires_stage    acts 1 to 4: the picture sent and painted, and the three lanes
    pair_stage     act 5: one picture, two cables, two large screens
    hook_stage     the opening: chapter 1's screen, the video's name, two lamps
"""

from __future__ import annotations

from functools import partial

from manim import Circle, Line, ManimColor, Rectangle, interpolate_color

from . import color_layout as cl
from . import color_panels as cp
from . import layout, style, svideo
from . import svideo_layout as sl
from .color import ColorSignal, Separator
from .crt import BEZEL
from .draw import Panel, frame, path, set_polyline, stroke
from .overlay import VideoTitle
from .svideo import Feed, Mix
from .tape_panels import ChipColumn

FASTEST = 2.0                 # pictures a second: the most any screen of this video is ever run at (see `ActScene.calm`)

# What the lanes and the screens are called.
BRIGHTNESS, COLOR = "Brightness", "Color"
WIRE_1, WIRE_2 = "Wire 1: brightness, with its sync pulses", "Wire 2: color, with its burst"
ONE_WIRE = "One wire: the two, added together"
TAKEN_BRIGHT, TAKEN_COLOR = "Taken as brightness", "Taken as color"
WHAT_WAS_SENT = "thin line: what was sent"
LEFT_WORDS, RIGHT_WORDS, LATE_WORDS = "One wire, the simple way", "Two wires", "One wire first, then two wires"

ZERO_GUIDE = ((0.0, "0"),)


def _zero(tau) -> float:
    """Where the dot on a color lane's pen rides: on the middle line. The ripple is too quick for a dot to follow."""
    return 0.0


def _heading(plot):
    return next(item.mobject for item in plot.lint_items() if item.name == f"{plot.name}:heading0")


class LanePlot(cp.WavePlot):
    """One lane of the wires stage: appendix B1's pen-written plot, on the lanes' shared time axis.

    `sent(t0, t1)`, if given, is drawn as a thin line under the curve: what
    was sent, under a television's guess at it. Where the two agree only the
    curve shows. A note at the right of the heading says what the thin line is.
    """

    GHOST_PX = 1.8

    def __init__(self, name: str, box, value_axis, trace, level, heading: str, heading_y: float, color: str,
                 sent=None, guides=cp.IRE_GUIDES):
        super().__init__(name, box, sl.LANE_AXIS, value_axis, trace, level, heading, heading_y=heading_y, color=color,
                         label_x=sl.LABEL_X, guides=guides, under=sent)
        self.heading = _heading(self)
        self.legend = None
        if sent is not None:
            self.under.set_stroke(color=sl.GHOST, width=stroke(self.GHOST_PX))
            self.dynamic.submobjects = [self.under, *(part for part in self.dynamic.submobjects if part is not self.under)]
            note = style.label(WHAT_WAS_SENT, size=style.MIN_FONT, color=style.MUTED)
            self.legend = self._add_text("legend", style.put(note, box.right, heading_y, anchor="right"))


class MixPlot(cp.WavePlot):
    """The middle lane: the two signals sliding together into their sum, then the one-wire signal itself.

    While `mix.amount` is 0 a copy of the color signal lies on the color
    lane's own curve and a copy of the brightness on the brightness lane's.
    As the amount grows each point of each copy moves in a straight line to
    where it belongs in this lane: the brightness comes down as it is, and
    the color comes up and bends onto it. At 1 the color's copy is exactly
    the one-wire signal, drawn as appendix B1 drew it, with the brightness a
    thin line inside the ripple. The copies are written by this lane's pen,
    which is at the same place across as the other two.

    In flight the two copies are drawn whether or not the lane itself has
    been brought in: a scene lets them cross open ground and brings the
    lane's frame and heading in round them as they arrive. What is left of
    the sweep before, ahead of the pen, is in flight with them, dimmed as it
    is in every lane, so that a whole line's width of each copy is on its
    way however little the pen has written since it last turned.
    """

    LIFTOFF = 0.05                # the first of the way in, over which the copies come into view as they leave the originals
    LANDING = 0.1                 # the last of the way in, over which they come to show only as much as the lane does
    DIM = 0.32                    # how strongly what is left of the sweep before shows, as in `WavePlot`

    def __init__(self, name: str, mix: Mix, heading: str = ONE_WIRE):
        pair = mix.pair
        super().__init__(name, sl.LANE_MID, sl.LANE_AXIS, sl.MID_IRE, pair.one_wire_vertices, pair.brightness, heading,
                         heading_y=sl.MID_HEADING_Y, label_x=sl.LABEL_X, under=pair.brightness_vertices)
        self.pair, self.mix = pair, mix
        self.from_bright, self.from_color = sl.TOP_IRE, sl.LOW_IRE      # where the two are drawn while they are apart
        self.heading = _heading(self)
        self.amount = 0.0
        self._apart, self._added = ManimColor(cl.COLOR_PART), ManimColor(style.SIGNAL)
        self.old_under = path(style.TEXT, 1.6)                # the brightness's copy ahead of the pen: seen only in flight
        self.dynamic.submobjects = [self.old_under, *self.dynamic.submobjects]

    def slide(self, t0: float, t1: float, origin: float, amount: float):
        """(x, y of the color's copy, y of the brightness's copy) for the signal from `t0` to `t1`, `amount` of the way in."""
        times, bright, part = self.pair.vertices(t0, t1)
        x = self.time_axis(times - origin)
        y_color = (1.0 - amount) * self.from_color(part) + amount * self.value_axis(bright + part)
        y_bright = (1.0 - amount) * self.from_bright(bright) + amount * self.value_axis(bright)
        return x, y_color, y_bright

    def refresh(self, tau: float) -> None:
        alpha = self.alpha.get_value()
        self.amount = amount = float(self.mix.amount(tau))
        start = self.window_start(tau)
        a = max(start, self.t_start)
        if tau > a:                                           # this sweep, up to the pen
            x, y_color, y_bright = self.slide(a, tau, start, amount)
            set_polyline(self.trace, x, y_color)
            set_polyline(self.under, x, y_bright)
        else:
            self.trace.clear_points()
            self.under.clear_points()
        b, before = max(tau + self.GAP - self.window, self.t_start), start - self.window
        if start > b:                                         # what is left of the previous sweep, ahead of the pen
            x, y_color, y_bright = self.slide(b, start, before, amount)
            set_polyline(self.old_trace, x, y_color)
            set_polyline(self.old_under, x, y_bright)
        else:
            self.old_trace.clear_points()
            self.old_under.clear_points()
        x = float(self.time_axis(tau - start))
        set_polyline(self.head, [x, x], [self.box.bottom, self.box.top])
        self.dot.move_to([x, float(self.value_axis(float(self.level(tau)))), 0])
        shade = interpolate_color(self._apart, self._added, amount)
        flight = min(1.0, amount / self.LIFTOFF, (1.0 - amount) / self.LANDING)       # 0 apart and landed, 1 on the way
        shown = max(alpha, flight)
        self.trace.set_stroke(color=shade, opacity=shown)
        self.old_trace.set_stroke(color=shade, opacity=self.DIM * shown)
        self.under.set_stroke(opacity=0.75 * shown)
        self.old_under.set_stroke(opacity=self.DIM * 0.75 * flight)
        self.head.set_stroke(opacity=0.55 * alpha)
        self.dot.set_fill(opacity=amount * alpha).set_stroke(opacity=amount * alpha)        # no dot until there is a sum to ride


class Plug(Panel):
    """The S-Video connector, as a diagram: a round shell, a key, and four pins with what each is for.

    The two signals are the upper pins and each one's return is the pin
    beneath it, brightness on the right as one faces the socket: the layout
    of the maker's own drawing (Sony PVM-14L4 operating instructions, 2001,
    p.25). Pin numbers are not given: that manual's are its own, and the
    standard's could not be read. The sizes are the model's (`svideo`),
    which are that manual's too.
    """

    name = "plug"
    HEADING = "An S-Video socket, from the front"
    SHELL_FILL = "#05070A"
    PIN_COLORS = {"bright": cl.BRIGHT_PART, "color": cl.COLOR_PART, "bright_return": style.MUTED, "color_return": style.MUTED}
    WORDS = {"bright": "Brightness (Y)", "color": "Color (C)", "bright_return": "its return", "color_return": "its return"}

    def __init__(self):
        super().__init__()
        box, cx, cy = sl.PLUG, sl.PLUG_X, sl.PLUG_Y
        self._add_frame("frame", frame(box))
        self.heading = self._add_text("heading0", style.put(style.label(self.HEADING, size=style.SIZE_HEADING),
                                                            box.left, sl.MID_HEADING_Y))
        self.shell = Circle(radius=sl.PLUG_R, fill_color=self.SHELL_FILL, fill_opacity=1.0, stroke_color=style.MUTED,
                            stroke_width=stroke(4.0)).move_to([cx, cy, 0])
        self._add_mark("shell", self.shell, "plug:frame")
        key = sl.KEY
        self.key = Rectangle(width=key.width, height=key.height, fill_color=BEZEL, fill_opacity=1.0, stroke_width=0)
        self.static.add(self.key.move_to([key.cx, key.cy, 0]))

        sizes = {"bright_size": f"{svideo.BRIGHTNESS_VOLTS:g} volt, sync pulse to white",
                 "color_size": f"burst: {svideo.BURST_VOLTS:.3f} volt"}
        rows = {"": sl.PLUG_NAME_Y, "_size": sl.PLUG_SIZE_Y, "_return": sl.PLUG_RETURN_Y}
        self.words = {}
        for which, x, anchor in (("bright", cx + sl.PLUG_R + sl.PLUG_WORDS_OUT, "left"),
                                 ("color", cx - sl.PLUG_R - sl.PLUG_WORDS_OUT, "right")):
            for row, y in rows.items():
                key_name = which + row
                if row == "":
                    text = style.label(self.WORDS[key_name], size=style.SIZE_LABEL, color=self.PIN_COLORS[which])
                else:
                    text = style.label(sizes.get(key_name) or self.WORDS[key_name], size=style.MIN_FONT, color=style.MUTED)
                self.words[key_name] = self._add_text(key_name, style.put(text, x, y, anchor=anchor), "plug:frame")

        self.leaders, self.pins = {}, {}
        for pin, (dx, dy) in sl.PINS.items():                 # a line from each pin to its name, then the pins on top
            word = self.words[pin]
            edge = word.get_left()[0] - sl.PLUG_LEADER_GAP if dx > 0 else word.get_right()[0] + sl.PLUG_LEADER_GAP
            self.leaders[pin] = Line([cx + dx, cy + dy, 0], [edge, word.get_center()[1], 0], stroke_color=style.MUTED,
                                     stroke_width=stroke(1.5))
            self.static.add(self.leaders[pin])
        for pin, (dx, dy) in sl.PINS.items():
            self.pins[pin] = Circle(radius=sl.PIN_R, fill_color=self.PIN_COLORS[pin], fill_opacity=1.0, stroke_width=0)
            self.static.add(self.pins[pin].move_to([cx + dx, cy + dy, 0]))

    def refresh(self, tau: float) -> None:
        pass


class Words(Panel):
    """A heading that is a panel of its own, so that it can be faded: the name over a screen whose feed changes."""

    def __init__(self, name: str, text: str, x: float, y: float):
        super().__init__()
        self.name = name
        self.text = self._add_text("words", style.put(style.label(text, size=style.SIZE_HEADING), x, y))

    def refresh(self, tau: float) -> None:
        pass


class Names(cp.BarNames):
    """`color_panels.BarNames` with a name of its own, for a stage with two screens."""

    def __init__(self, name: str, picture, x_map, y: float):
        self.name = name
        super().__init__(picture, x_map, y)


# ------------------------------------------------------------- the stages

def wires_stage(signal: ColorSignal, feed: Feed, mix: Mix, top: str = BRIGHTNESS, low: str = COLOR) -> dict:
    """The picture sent and the picture a television paints from its feed; and three lanes on one time axis.

    Top and bottom, the two signals as they are sent ("bright", "col", headed
    `top` and `low`), or in their places what the television has taken for
    each, over a thin line of what was sent ("taken_bright", "taken_col").
    In the middle, the one wire ("one", where the two slide together as
    `mix` says), or in its place the plug. A scene shows what its act is
    about and hides the rest.
    """
    if feed.signal is not signal or mix.pair.signal is not signal:
        raise ValueError("the feed and the mix must be of the signal on stage")
    pair, scan = mix.pair, signal.scan
    sent_x, sent_y = cl.screen_axes(sl.SENT_PICTURE, scan.rows)
    painted_x, painted_y = cl.screen_axes(sl.PAINTED_PICTURE, scan.rows)
    return {
        "sent": cp.ColorScreen("sent", scan, signal.rgb, sent_x, sent_y, sl.SENT, sl.SENT_PICTURE, heading="Picture sent",
                               heading_at=(sl.SENT.left, layout.HEADING_Y)),
        "painted": cp.ColorScreen("painted", scan, feed.rgb, painted_x, painted_y, sl.PAINTED, sl.PAINTED_PICTURE,
                                  heading="Picture painted", heading_at=(sl.PAINTED.left, sl.PAINTED_HEADING_Y)),
        "bright": LanePlot("bright", sl.LANE_TOP, sl.TOP_IRE, pair.brightness_vertices, pair.brightness, top,
                           sl.TOP_HEADING_Y, cl.BRIGHT_PART),
        "taken_bright": LanePlot("taken_bright", sl.LANE_TOP, sl.TOP_IRE, partial(feed.vertices, "brightness"),
                                 feed.brightness, TAKEN_BRIGHT, sl.TOP_HEADING_Y, cl.BRIGHT_PART,
                                 sent=pair.brightness_vertices),
        "col": LanePlot("col", sl.LANE_LOW, sl.LOW_IRE, pair.color_vertices, _zero, low, sl.LOW_HEADING_Y, cl.COLOR_PART,
                        guides=ZERO_GUIDE),
        "taken_col": LanePlot("taken_col", sl.LANE_LOW, sl.LOW_IRE, partial(feed.vertices, "color"), _zero, TAKEN_COLOR,
                              sl.LOW_HEADING_Y, cl.COLOR_PART, sent=pair.color_vertices, guides=ZERO_GUIDE),
        "plug": Plug(),
        "one": MixPlot("one", mix),         # last, so that the curves sliding into it pass over the other lanes
    }


def pair_stage(signal: ColorSignal, left: Separator, right: Feed) -> dict:
    """One picture on two large screens: what `left` makes of it, and what the television fed by `right` makes of it.

    The right-hand screen has two names, "two" and "late", in the same
    place: a scene shows the one that fits what `right` is handing over.
    """
    scan, picture = signal.scan, signal.picture_at(0.0)
    left_x, left_y = cl.screen_axes(sl.LEFT_PICTURE, scan.rows)
    right_x, right_y = cl.screen_axes(sl.RIGHT_PICTURE, scan.rows)
    return {
        "left": cp.ColorScreen("left", scan, left.rgb, left_x, left_y, sl.LEFT, sl.LEFT_PICTURE),
        "right": cp.ColorScreen("right", scan, right.rgb, right_x, right_y, sl.RIGHT, sl.RIGHT_PICTURE),
        "one": Words("one", LEFT_WORDS, sl.LEFT.left, layout.HEADING_Y),
        "two": Words("two", RIGHT_WORDS, sl.RIGHT.left, layout.HEADING_Y),
        "late": Words("late", LATE_WORDS, sl.RIGHT.left, layout.HEADING_Y),
        "left_names": Names("left_names", picture, left_x, sl.PAIR_NAMES_Y),
        "right_names": Names("right_names", picture, right_x, sl.PAIR_NAMES_Y),
    }


def hook_stage(signal: ColorSignal, feed: Feed, title: str, subtitle: str) -> dict:
    """The opening: chapter 1's screen painting what `feed` hands it, the video's name, and two lamps for the cable.

    The lamp lit is the one called what the feed's way in use is called: "one" or "two".
    """
    scan = signal.scan
    lamps = ChipColumn("cable", sl.CABLE, "The picture arrives on",
                       [("one", "One wire", "as in parts 1 to 3", style.SIGNAL), ("two", "Two wires", "S-Video", style.TEXT)],
                       feed.name_at, heading_y=sl.CABLE_HEADING_Y)
    return {"crt": cp.ColorScreen("crt", scan, feed.rgb, layout.X_AXIS, layout.row_axis(scan.rows), layout.CRT,
                                  layout.PICTURE),
            "video_title": VideoTitle(title, subtitle), "cable": lamps}

