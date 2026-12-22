"""Appendix D's panels: the three lanes and the adding, the plug, the screens side by side, and their stages."""

import importlib.util
import math
from pathlib import Path

import numpy as np
import pytest
from manim import tempconfig

from avlib import color, layout, ntsc, qa, scene, style, svideo
from avlib import color_layout as cl
from avlib import color_panels as cp
from avlib import svideo_layout as sl
from avlib import svideo_panels as sp
from avlib.color import ColorSignal, SimpleSeparator, TwoWires
from avlib.color_scene import AFTERGLOW
from avlib.crt import exposure_for
from avlib.raster import phase_of_x
from avlib.svideo import Feed, Mix, Pair, Rewired

C = color.CYCLES
FPS = 60
LIGHT = np.array([color.RED, color.GREEN, color.BLUE])      # how bright a color is: SMPTE 170M p.4
TOOL = Path(__file__).resolve().parents[1] / "tools" / "qa" / "flashes.py"

# Which panels of the wires stage are out of sight at each point of the story.
ACT_1_START = ("painted", "taken_bright", "taken_col", "one", "plug")
ACT_1_END = ("painted", "taken_bright", "taken_col", "plug")
ACT_2_END = ("bright", "col", "plug")
ACT_3_END = ("taken_bright", "taken_col", "one", "plug")
ACT_4_END = ("taken_bright", "taken_col", "one")


@pytest.fixture(scope="module")
def flashes():
    spec = importlib.util.spec_from_file_location("flashes", TOOL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def refresh(panels, tau, exposure=0.0, hidden=(), period=9.0):
    stage = scene.PanelStage(panels, period=period, clock=tau, hidden=hidden)
    stage.exposure.set_value(exposure)
    stage.refresh()
    return stage


def pixel(screen, x, row=0):
    """The color (0 to 1) a screen has painted at picture x of a row."""
    pixels = screen.image.pixel_array
    height, width = pixels.shape[:2]
    y = int((row + 0.5) / screen.model.rows * height)
    return pixels[y, int(x * width), :3] / 255.0


def corners(curve):
    """The corners of a polyline as it was drawn: (x, y) rows."""
    points = curve.points
    return np.vstack([points[0::4, :2], points[-1:, :2]])


def coarse():
    """Screens built inside this are drawn a quarter of the usual size: the flash check looks at small frames anyway."""
    return tempconfig({"pixel_height": 270, "pixel_width": 480})


def small(image: np.ndarray, most: int = 160) -> np.ndarray:
    """A screen's picture as a frame for the flash check: its colors, averaged down to at most `most` pixels across."""
    rgb = image[..., :3].astype(float)
    step = max(1, rgb.shape[1] // most)
    rows, cols = rgb.shape[0] // step * step, rgb.shape[1] // step * step
    rgb = rgb[:rows].reshape(rows // step, step, rgb.shape[1], 3).mean(1)
    rgb = rgb[:, :cols].reshape(rgb.shape[0], cols // step, step, 3).mean(2)
    return np.clip(np.rint(rgb), 0, 255).astype(np.uint8)


def wires(lines=9, cycles=C, joined=False):
    signal = ColorSignal.raster(lines, color.detail(cycles), cycles, afterglow=AFTERGLOW)
    pair = Pair(signal)
    feed = Feed(SimpleSeparator(signal), "one")
    mix = Mix(pair, joined=joined)
    return signal, pair, feed, mix, sp.wires_stage(signal, feed, mix)


def stripes_of(signal, share=0.2, count=40):
    s0, s1, _ = signal.picture_at(0.0).names[0]
    return np.linspace(s0 + share * (s1 - s0), s1 - share * (s1 - s0), count)


# ------------------------------------------------------------------ layout

@pytest.mark.parametrize("boxes", [
    {"sent": sl.SENT, "painted": sl.PAINTED, "top": sl.LANE_TOP, "mid": sl.LANE_MID, "low": sl.LANE_LOW},
    {"left": sl.LEFT, "right": sl.RIGHT},
    {"screen": layout.CRT, "lamps": sl.CABLE},
])
def test_each_stage_s_boxes_are_in_the_frame_and_clear_of_each_other(boxes):
    for name, box in boxes.items():
        assert -layout.SAFE_X - 1e-9 <= box.left < box.right <= layout.SAFE_X + 1e-9, name
        assert layout.CAPTION_BAND.top < box.bottom < box.top <= cl.TOP + 1e-9, name
    names = list(boxes)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            assert not boxes[a].overlaps(boxes[b]), (a, b)


def test_the_three_lanes_are_appendix_b_s_plots_on_one_time_axis_and_one_scale():
    assert (sl.LANE_TOP, sl.LANE_MID, sl.LANE_LOW) == (cl.WIRE, cl.BRIGHT, cl.PART) == sl.LANES
    assert sl.LANE_AXIS is cl.SEP_AXIS
    assert sl.TOP_IRE.scale == pytest.approx(sl.MID_IRE.scale) == pytest.approx(sl.LOW_IRE.scale)      # an IRE is as tall in each
    assert sl.LOW_IRE(0.0) == pytest.approx(sl.LANE_LOW.cy)
    for box, axis in ((sl.LANE_TOP, sl.TOP_IRE), (sl.LANE_MID, sl.MID_IRE)):
        assert box.bottom < axis(ntsc.IRE_SYNC) < axis(ntsc.IRE_WHITE) < box.top
    # Everything the color wire ever carries fits its lane: the strongest of the 75% colors, and some to spare.
    assert sl.LANE_LOW.bottom < sl.LOW_IRE(-45.0) and sl.LOW_IRE(45.0) < sl.LANE_LOW.top
    assert sl.TOP_HEADING_Y == layout.HEADING_Y and sl.MID_HEADING_Y == pytest.approx(sl.LANE_MID.top + cl.HEADING_UP)
    assert sl.LOW_HEADING_Y == pytest.approx(sl.LANE_LOW.top + cl.HEADING_UP)


def test_the_two_large_screens_are_one_size_side_by_side():
    assert sl.LEFT.width == pytest.approx(sl.RIGHT.width) and sl.LEFT.height == pytest.approx(sl.RIGHT.height)
    assert (sl.LEFT.top, sl.LEFT.bottom) == (sl.RIGHT.top, sl.RIGHT.bottom) and sl.LEFT.top == cl.TOP
    assert sl.LEFT.left == pytest.approx(-layout.SAFE_X) and sl.RIGHT.right == pytest.approx(layout.SAFE_X)
    assert sl.RIGHT.left - sl.LEFT.right == pytest.approx(sl.PAIR_GAP) and sl.PAIR_GAP >= 0.4
    for glass, picture in ((sl.LEFT, sl.LEFT_PICTURE), (sl.RIGHT, sl.RIGHT_PICTURE)):
        assert glass.contains(picture) and picture.width / picture.height == pytest.approx(4 / 3, abs=0.01)
        assert picture.left - glass.left == pytest.approx(cl.GLASS_X) and glass.top - picture.top == pytest.approx(cl.GLASS_Y)
    assert layout.CAPTION_BAND.top + 0.3 < sl.PAIR_NAMES_Y < sl.LEFT.bottom - 0.2                # the names' row has air both ways


def test_the_new_colors_stand_out_and_stay_apart_for_color_blind_viewers():
    assert style.contrast_ratio(sl.GHOST, style.SURFACE) >= 4.5
    # A thin line of what was sent runs under each of the television's two guesses; one-wire amber slides over both.
    together = [(sl.GHOST, cl.BRIGHT_PART), (sl.GHOST, cl.COLOR_PART), (style.SIGNAL, cl.BRIGHT_PART),
                (style.SIGNAL, cl.COLOR_PART), (cl.BRIGHT_PART, cl.COLOR_PART)]
    for a, b in together:
        assert style.cvd_distance(a, b) >= 15.0, (a, b)
    for shade in sp.Plug.PIN_COLORS.values():
        assert style.contrast_ratio(shade, sp.Plug.SHELL_FILL) >= 4.5, shade


# --------------------------------------------------------- the wires stage

def test_the_lanes_share_one_axis_and_every_pen_is_at_the_same_place_across():
    signal, pair, feed, mix, panels = wires(joined=True)
    lanes = [panels[name] for name in ("bright", "taken_bright", "one", "col", "taken_col")]
    assert all(lane.time_axis is sl.LANE_AXIS for lane in lanes)
    assert (panels["bright"].box, panels["one"].box, panels["col"].box) == sl.LANES
    assert (panels["taken_bright"].box, panels["taken_col"].box) == (sl.LANE_TOP, sl.LANE_LOW)
    assert panels["bright"].value_axis is sl.TOP_IRE and panels["taken_bright"].value_axis is sl.TOP_IRE
    assert panels["one"].value_axis is sl.MID_IRE
    assert panels["col"].value_axis is sl.LOW_IRE and panels["taken_col"].value_axis is sl.LOW_IRE
    assert (panels["bright"].color, panels["col"].color, panels["one"].color) == (cl.BRIGHT_PART, cl.COLOR_PART, style.SIGNAL)
    for tau in (3.2, 3.6, 4.97, 7.15):
        refresh(panels, tau)
        pens = [lane.dot.get_center()[0] for lane in lanes]
        assert pens == pytest.approx([sl.LANE_AXIS(tau - math.floor(tau))] * 5)
        assert panels["bright"].dot.get_center()[1] == pytest.approx(sl.TOP_IRE(float(pair.brightness(tau))))
        assert panels["one"].dot.get_center()[1] == pytest.approx(sl.MID_IRE(float(pair.brightness(tau))))      # on the brightness
        assert panels["col"].dot.get_center()[1] == pytest.approx(sl.LANE_LOW.cy)                # the ripple is too quick to ride
        assert panels["taken_bright"].dot.get_center()[1] == pytest.approx(sl.TOP_IRE(float(feed.brightness(tau))))


def test_each_lane_draws_its_own_signal_up_to_the_pen():
    signal, pair, feed, mix, panels = wires(joined=True)
    tau = 3.0 + float(phase_of_x(0.9))                            # the dot is on the magenta
    refresh(panels, tau)
    bright, col, one = panels["bright"], panels["col"], panels["one"]
    for lane in (bright, col, one):
        xs = corners(lane.trace)[:, 0]
        assert xs.min() == pytest.approx(sl.LANE_AXIS(0.0)) and xs.max() == pytest.approx(sl.LANE_AXIS(tau - 3.0))
    assert corners(bright.trace)[-1, 1] == pytest.approx(sl.TOP_IRE(float(pair.brightness(tau))), abs=1e-6)
    assert corners(col.trace)[-1, 1] == pytest.approx(sl.LOW_IRE(float(pair.color(tau))), abs=1e-6)
    assert corners(one.trace)[-1, 1] == pytest.approx(sl.MID_IRE(float(pair.one_wire(tau))), abs=1e-6)
    # The brightness lane has the sync pulse and no ripple; the color lane has no sync pulse, and its burst.
    assert corners(bright.trace)[:, 1].min() == pytest.approx(sl.TOP_IRE(-40.0))
    assert corners(col.trace)[:, 1].min() > sl.LOW_IRE(-42.0)
    in_burst = np.abs(corners(col.trace)[:, 0] - sl.LANE_AXIS(np.mean(signal.burst_span(3.0)) - 3.0)) < 0.2
    assert np.ptp(corners(col.trace)[in_burst, 1]) == pytest.approx(sl.LOW_IRE.scale * 40.0, rel=0.02)
    ys = corners(bright.trace)[:, 1]
    assert len(set(np.round(ys, 6))) < 12                         # a few flat levels, nothing wavy
    for lane in (bright, col, one):
        assert lane.box.bottom < corners(lane.trace)[:, 1].min() and corners(lane.trace)[:, 1].max() < lane.box.top


def test_the_two_slide_together_from_their_own_lanes_into_exactly_the_sum():
    signal, pair, feed, mix, panels = wires()
    mix.join(at=20.4, over=4.0)
    one, bright, col = panels["one"], panels["bright"], panels["col"]
    assert one.mix is mix and one.pair is pair

    refresh(panels, 19.7)                                         # before: the copies lie on the originals
    assert one.amount == 0.0
    assert np.allclose(one.trace.points, col.trace.points, atol=1e-9)
    assert np.allclose(one.old_trace.points, col.old_trace.points, atol=1e-9)
    for x, y in corners(one.under):
        t = 19.0 + float(sl.LANE_AXIS.inverse(x))
        sides = sl.TOP_IRE(signal.level(np.array([t - 1e-7, t + 1e-7])))
        assert np.abs(sides - y).min() < 1e-4
    assert one.trace.get_stroke_color().to_hex().upper() == cl.COLOR_PART

    refresh(panels, 22.4)                                         # halfway: each point is halfway to where it is going
    assert one.amount == pytest.approx(0.5)
    x, y_color, y_bright = one.slide(22.0, 22.4, 22.0, 0.5)
    t, b, c = pair.vertices(22.0, 22.4)
    assert np.allclose(x, sl.LANE_AXIS(t - 22.0))
    assert np.allclose(y_color, (sl.LOW_IRE(c) + sl.MID_IRE(b + c)) / 2) and np.allclose(y_bright, (sl.TOP_IRE(b) + sl.MID_IRE(b)) / 2)
    assert np.allclose(corners(one.trace), np.column_stack([x, y_color])) and np.allclose(corners(one.under), np.column_stack([x, y_bright]))
    assert sl.LANE_MID.top < corners(one.under)[:, 1].max() < sl.LANE_TOP.top            # the brightness is on its way down
    assert sl.LANE_LOW.bottom < corners(one.trace)[:, 1].min() < sl.LANE_MID.bottom      # and the color on its way up

    refresh(panels, 24.6)                                         # after: the one-wire signal, as appendix B drew it
    assert one.amount == 1.0
    plain = cp.WavePlot("plain", sl.LANE_MID, sl.LANE_AXIS, sl.MID_IRE, signal.vertices, signal.level, "The same")
    plain.refresh(24.6)
    assert np.allclose(one.trace.points, plain.trace.points, atol=1e-9)
    assert np.allclose(one.old_trace.points, plain.old_trace.points, atol=1e-9)
    assert one.trace.get_stroke_color().to_hex().upper() == style.SIGNAL
    for x, y in corners(one.under):                               # and the brightness is the thin line inside the ripple
        t = 24.0 + float(sl.LANE_AXIS.inverse(x))
        assert np.abs(sl.MID_IRE(signal.level(np.array([t - 1e-7, t + 1e-7]))) - y).min() < 1e-4
    assert one.dot.get_center()[1] == pytest.approx(sl.MID_IRE(float(signal.level(24.6))))
    # While they slide, the originals stay where they were: nothing is taken away from the two lanes.
    assert corners(bright.trace)[:, 1].min() == pytest.approx(sl.TOP_IRE(-40.0))


def test_in_flight_the_two_copies_show_before_the_lane_has_been_brought_in():
    signal, pair, feed, mix, panels = wires()
    mix.join(at=20.4, over=4.0)
    stage = refresh(panels, 19.7, hidden=ACT_1_START)
    one = panels["one"]
    curves = (one.trace, one.under, one.old_trace, one.old_under)
    assert one.presence == 0.0 and all(curve.get_stroke_opacity() == 0.0 for curve in curves)
    stage.seek(22.4)                        # in flight: the curves cross open ground, with no frame or heading in their way
    assert one.trace.get_stroke_opacity() == 1.0 and one.under.get_stroke_opacity() == pytest.approx(0.75)
    assert one.dot.get_fill_opacity() == 0.0 and one.head.get_stroke_opacity() == 0.0        # the lane's own pen is not there yet
    # Ahead of the pen, what is left of the sweep before is in flight too, dimmed as it is in every lane: a whole
    # line's width of each copy is on its way at every moment, however little the pen has written since it turned.
    assert one.old_trace.get_stroke_opacity() == pytest.approx(0.32)
    assert one.old_under.get_stroke_opacity() == pytest.approx(0.32 * 0.75)
    x, y_color, y_bright = one.slide(22.4 + one.GAP - 1.0, 22.0, 21.0, 0.5)
    assert np.allclose(corners(one.old_trace), np.column_stack([x, y_color]))
    assert np.allclose(corners(one.old_under), np.column_stack([x, y_bright]))
    assert x.min() > float(sl.LANE_AXIS(0.4)) and sl.LANE_MID.top < y_bright.max() < sl.LANE_TOP.top
    assert qa.lint(stage.lint_items()) == []
    shown = []
    for tau in np.linspace(20.0, 24.4, 89):                       # and they never jump in or out of sight on the way:
        stage.seek(float(tau))                                    # they come into view as they lift off the originals
        shown.append([curve.get_stroke_opacity() for curve in curves])
    shown = np.array(shown)
    assert not shown[:9].any() and shown[48] == pytest.approx([1.0, 0.75, 0.32, 0.24])
    assert np.abs(np.diff(shown, axis=0)).max() < 0.2
    stage.seek(24.6)                        # landed: from here on they show as much as the lane itself does
    assert one.amount == 1.0 and all(curve.get_stroke_opacity() == 0.0 for curve in curves)
    one.set_presence(1.0)
    stage.refresh()
    assert one.trace.get_stroke_opacity() == 1.0 and one.dot.get_fill_opacity() == 1.0 and one.head.get_stroke_opacity() > 0.5
    assert one.old_trace.get_stroke_opacity() == pytest.approx(0.32)
    assert one.old_under.get_stroke_opacity() == 0.0              # at rest the lane is appendix B's plot: no thin line ahead of the pen


def test_a_television_s_guess_is_drawn_over_a_thin_line_of_what_was_sent():
    signal, pair, feed, mix, panels = wires(joined=True)
    tau = 6.93                              # nearly across an ordinary line (line 5 of the nine opens with vertical sync)
    refresh(panels, tau)
    guess, sent = panels["taken_bright"], panels["bright"]
    assert guess.heading.original_text == sp.TAKEN_BRIGHT and panels["taken_col"].heading.original_text == sp.TAKEN_COLOR
    assert np.allclose(guess.under.points, sent.trace.points, atol=1e-9)         # the thin line is the brightness that was sent
    assert np.allclose(panels["taken_col"].under.points, panels["col"].trace.points, atol=1e-9)
    for lane in (guess, panels["taken_col"]):
        parts = list(lane.dynamic.submobjects)
        assert parts.index(lane.under) < parts.index(lane.trace)                 # under the guess: where they agree, one line
        assert lane.under.get_stroke_color().to_hex().upper() == sl.GHOST
        assert lane.under.get_stroke_width() < lane.trace.get_stroke_width()
        assert lane.legend.original_text == sp.WHAT_WAS_SENT
        assert lane.legend.get_right()[0] == pytest.approx(lane.box.right)
        assert style.baseline_y(lane.legend) == pytest.approx(style.baseline_y(lane.heading))
    # On the fine stripes the guess is nearly flat where the thin line swings from dark to light...
    s0, s1, _ = signal.picture_at(0.0).names[0]
    lo, hi = (sl.LANE_AXIS(float(phase_of_x(s))) for s in (s0 + 0.2 * (s1 - s0), s1 - 0.2 * (s1 - s0)))
    inside = lambda curve: corners(curve)[(corners(curve)[:, 0] > lo) & (corners(curve)[:, 0] < hi), 1]      # noqa: E731
    assert np.ptp(inside(guess.under)) == pytest.approx(sl.TOP_IRE.scale * 50.0)
    assert np.ptp(inside(guess.trace)) < 0.45 * np.ptp(inside(guess.under))
    # ...and the color it guesses there is a ripple, where the thin line is flat: none was sent.
    assert np.ptp(inside(panels["taken_col"].under)) == 0.0
    assert np.ptp(inside(panels["taken_col"].trace)) > sl.LOW_IRE.scale * 30.0
    # The sent lanes have no thin line and no legend.
    assert sent.legend is None and len(sent.under.points) == 0


def test_the_lanes_can_be_named_as_the_two_wires():
    signal = ColorSignal.raster(9, color.detail(C), C, afterglow=AFTERGLOW)
    feed = Feed(TwoWires(signal), "two")
    panels = sp.wires_stage(signal, feed, Mix(Pair(signal), joined=True), top=sp.WIRE_1, low=sp.WIRE_2)
    assert panels["bright"].heading.original_text == sp.WIRE_1 == "Wire 1: brightness, with its sync pulses"
    assert panels["col"].heading.original_text == sp.WIRE_2 == "Wire 2: color, with its burst"
    default = wires()[4]
    assert (default["bright"].heading.original_text, default["col"].heading.original_text) == ("Brightness", "Color")
    assert default["one"].heading.original_text == sp.ONE_WIRE
    stage = refresh(panels, 4.4, hidden=ACT_3_END)
    assert qa.lint(stage.lint_items()) == []


def test_the_painted_screen_follows_the_feed_and_is_repainted_row_by_row():
    signal, pair, feed, mix, panels = wires(joined=True)
    two = TwoWires(signal)
    feed.change(54.0, two, "two")
    sent, painted = panels["sent"], panels["painted"]
    assert painted.paint == feed.rgb and sent.paint == signal.rgb and painted.model is signal.scan
    xs = stripes_of(signal)
    spread = lambda screen, row: max(np.ptp(pixel(screen, x, row)) for x in xs)      # noqa: E731
    refresh(panels, 53.99)                                        # one wire, the simple way: color on stripes sent gray
    assert spread(sent, 5) < 0.02 and spread(painted, 5) > 0.15
    refresh(panels, 54.0 + 9.0 + 0.01)                            # a whole picture after the change: every row painted anew
    for row in range(signal.scan.rows):
        assert spread(painted, row) < 0.02, row
        for x in (0.2, 0.3, 0.5, 0.6, 0.7, 0.85):
            assert pixel(painted, x, row) == pytest.approx(pixel(sent, x, row), abs=0.02)
    refresh(panels, 54.0 + 4.0)                                   # partway: the rows the dot has reached are clean, the rest not yet
    clean = [spread(painted, row) < 0.02 for row in range(signal.scan.rows)]
    assert any(clean) and not all(clean)
    assert painted.spot.get_center()[0] == pytest.approx(sent.spot.get_center()[0])              # the two dots keep step
    assert (painted.image.get_left()[0], painted.image.get_top()[1]) == pytest.approx((sl.PAINTED_PICTURE.left, sl.PAINTED_PICTURE.top))


@pytest.mark.parametrize("lines", [5, 9, 13])
@pytest.mark.parametrize("hidden", [ACT_1_START, ACT_1_END, ACT_2_END, ACT_3_END, ACT_4_END])
def test_the_wires_stage_is_lint_clean_while_it_runs(lines, hidden):
    signal, pair, feed, mix, panels = wires(lines, joined="one" not in hidden)
    stage = refresh(panels, 0.0, hidden=hidden, period=lines)
    for tau in (0.0, 1.3, lines / 2 + 0.7, lines + 2.5, 40.93):
        stage.seek(tau)
        assert qa.lint(stage.lint_items()) == [], tau


def test_the_wires_stage_is_lint_clean_while_the_two_slide_together():
    signal, pair, feed, mix, panels = wires()
    mix.join(20.0, 4.0)
    stage = refresh(panels, 20.0, hidden=ACT_1_END)
    for tau in (20.5, 22.0, 23.5):          # the frame they are sliding into is there; the curves in flight are not labels
        stage.seek(tau)
        assert qa.lint(stage.lint_items()) == [], tau


# ---------------------------------------------------------------- the plug

def test_the_plug_has_four_pins_a_signal_and_its_return_for_each_of_the_two():
    plug = sp.Plug()
    assert set(plug.pins) == {"bright", "bright_return", "color", "color_return"}
    cx, cy = sl.PLUG_X, sl.PLUG_Y
    assert (cx, cy) == pytest.approx(sl.PLUG.center) and plug.shell.get_center()[:2] == pytest.approx((cx, cy))
    assert plug.shell.width / 2 == pytest.approx(sl.PLUG_R) and sl.PLUG.height / 2 > sl.PLUG_R + 0.1
    where = {name: pin.get_center()[:2] for name, pin in plug.pins.items()}
    for name, (x, y) in where.items():      # every pin is inside the shell, clear of its rim and of the key
        assert math.hypot(x - cx, y - cy) + sl.PIN_R < sl.PLUG_R - 0.08, name
        assert not qa.bbox(plug.pins[name]).overlaps(qa.bbox(plug.key)), name
    # After the maker's drawing (Sony PVM-14L4 operating instructions, p.25), facing the socket: the two signals are
    # the upper pins, color on the left and brightness on the right, and each one's return is the pin beneath it.
    assert where["bright"][1] == pytest.approx(where["color"][1]) and where["bright_return"][1] == pytest.approx(where["color_return"][1])
    assert where["bright"][1] > where["bright_return"][1]
    assert where["color"][0] < cx < where["bright"][0] and where["color_return"][0] < cx < where["bright_return"][0]
    assert where["bright"][0] - cx == pytest.approx(cx - where["color"][0])
    key = qa.bbox(plug.key)                 # the key that stops the plug going in the wrong way round: bottom center
    assert (key.left + key.right) / 2 == pytest.approx(cx) and key.top < where["bright_return"][1] - sl.PIN_R
    assert math.hypot(key.left - cx, key.bottom - cy) < sl.PLUG_R


def test_the_plug_s_words_name_each_pin_and_give_the_two_sizes_from_the_model():
    plug = sp.Plug()
    said = {name: text.original_text for name, text in plug.words.items()}
    assert said == {"bright": "Brightness (Y)", "bright_size": "1 volt, sync pulse to white", "bright_return": "its return",
                    "color": "Color (C)", "color_size": "burst: 0.286 volt", "color_return": "its return"}
    assert said["bright_size"].startswith(f"{svideo.BRIGHTNESS_VOLTS:g} volt")
    assert f"{svideo.BURST_VOLTS:.3f}" in said["color_size"]
    assert sum("(Y)" in words for words in said.values()) == 1 and sum("(C)" in words for words in said.values()) == 1
    shell, frame_box = qa.bbox(plug.shell), sl.PLUG
    for name, text in plug.words.items():
        assert text.font_size >= style.MIN_FONT - 0.01, name
        box = qa.bbox(text)
        assert frame_box.contains(box) and not box.overlaps(shell), name
        right = name.startswith("bright")   # the brightness pair's words are on its side of the plug, the color pair's on theirs
        assert (box.left > shell.right) if right else (box.right < shell.left), name
    assert plug.words["bright"].get_left()[0] == pytest.approx(plug.words["bright_return"].get_left()[0])
    assert plug.words["color"].get_right()[0] == pytest.approx(plug.words["color_return"].get_right()[0])
    # A line runs from each pin to its name.
    for name in plug.pins:
        tail, tip = plug.leaders[name].get_start()[:2], plug.leaders[name].get_end()[:2]
        assert tail == pytest.approx(plug.pins[name].get_center()[:2])
        word = qa.bbox(plug.words[name])
        assert word.bottom - 0.05 < tip[1] < word.top + 0.05
        assert (shell.right < tip[0] < word.left) if name.startswith("bright") else (word.right < tip[0] < shell.left)
    assert plug.heading.original_text == sp.Plug.HEADING and "socket" in sp.Plug.HEADING


def test_the_plug_sits_between_the_two_wires_and_is_lint_clean():
    signal = ColorSignal.raster(9, color.detail(C), C, afterglow=AFTERGLOW)
    panels = sp.wires_stage(signal, Feed(TwoWires(signal), "two"), Mix(Pair(signal), joined=True), top=sp.WIRE_1, low=sp.WIRE_2)
    plug = panels["plug"]
    assert sl.PLUG == sl.LANE_MID and sl.LANE_LOW.top < sl.PLUG.bottom and sl.PLUG.top < sl.LANE_TOP.bottom
    assert style.baseline_y(plug.heading) == pytest.approx(sl.MID_HEADING_Y)
    stage = refresh(panels, 0.0, hidden=ACT_4_END)
    for tau in (0.0, 3.3, 8.6):
        stage.seek(tau)
        assert qa.lint(stage.lint_items()) == [], tau
    assert {item.name for item in plug.lint_items()} >= {"plug:frame", "plug:shell", "plug:bright", "plug:color_return"}
    plug.set_presence(0.5)                  # it fades like any other panel
    assert plug.shell.get_stroke_opacity() == pytest.approx(0.5)


# ------------------------------------------------------- side by side

def side_by_side(lines=9, cycles=C):
    signal = ColorSignal.raster(lines, color.detail(cycles), cycles, afterglow=AFTERGLOW)
    simple = SimpleSeparator(signal)
    feed = Feed(TwoWires(signal), "two")
    return signal, simple, feed, sp.pair_stage(signal, simple, feed)


def test_the_two_large_screens_paint_what_their_televisions_make_of_the_same_picture():
    signal, simple, feed, panels = side_by_side()
    left, right = panels["left"], panels["right"]
    assert left.paint == simple.rgb and right.paint == feed.rgb and left.model is right.model is signal.scan
    assert left.image.pixel_array.shape == right.image.pixel_array.shape
    refresh(panels, 3.0 * 18 + 8.99)
    xs = stripes_of(signal)
    for row in range(signal.scan.rows):
        if row > 0:                                               # (the top row is a half line: it begins past the stripes)
            spread = lambda screen: max(np.ptp(pixel(screen, x, row)) for x in xs)      # noqa: E731
            assert spread(left) > 0.15, row                       # one wire, the simple way: color that was never sent
            assert spread(right) < 0.02, row                      # two wires: the stripes are gray, as they were sent
            swing = lambda screen: np.ptp([pixel(screen, x, row) @ LIGHT for x in xs])      # noqa: E731
            assert swing(right) > 2.0 * swing(left) > 0.0         # and they keep their contrast, light against dark
        for x in (0.5, 0.65, 0.85):                               # flat gray, green and magenta are the same on both
            assert pixel(left, x, row) == pytest.approx(pixel(right, x, row), abs=0.02)
    (lx, ly), (rx, ry) = left.spot.get_center()[:2], right.spot.get_center()[:2]
    assert ly == pytest.approx(ry) and rx - lx == pytest.approx(sl.RIGHT_PICTURE.left - sl.LEFT_PICTURE.left)      # dots in step
    assert (left.image.get_left()[0], left.image.get_top()[1]) == pytest.approx((sl.LEFT_PICTURE.left, sl.LEFT_PICTURE.top))
    assert (right.image.get_right()[0], right.image.get_bottom()[1]) == pytest.approx((sl.RIGHT_PICTURE.right, sl.RIGHT_PICTURE.bottom))


def test_a_picture_that_was_on_one_wire_first_is_painted_with_the_same_damage():
    signal, simple, feed, panels = side_by_side()
    feed.change(54.0, Rewired(simple), "late")
    refresh(panels, 54.0 + 9.0 + 0.5)
    left, right = panels["left"], panels["right"]
    assert np.abs(left.image.pixel_array.astype(int) - right.image.pixel_array.astype(int)).max() <= 1


def test_the_side_by_side_s_words_say_which_is_which_and_name_the_picture_s_parts():
    signal, simple, feed, panels = side_by_side()
    assert panels["left"].name == "left" and panels["right"].name == "right"
    words = {name: panels[name].text.original_text for name in ("one", "two", "late")}
    assert words == {"one": sp.LEFT_WORDS, "two": sp.RIGHT_WORDS, "late": sp.LATE_WORDS}
    assert words == {"one": "One wire, the simple way", "two": "Two wires", "late": "One wire first, then two wires"}
    assert panels["one"].text.get_left()[0] == pytest.approx(sl.LEFT.left)
    for name in ("two", "late"):            # the right-hand screen's two names stand in the same place: one is shown at a time
        assert panels[name].text.get_left()[0] == pytest.approx(sl.RIGHT.left)
        assert style.baseline_y(panels[name].text) == pytest.approx(layout.HEADING_Y)
    for side, picture in (("left_names", sl.LEFT_PICTURE), ("right_names", sl.RIGHT_PICTURE)):
        names = panels[side]
        assert [text.original_text for text in names.labels] == ["stripes", "green", "magenta"]
        for text, (x0, x1, _) in zip(names.labels, signal.picture_at(0.0).names):
            assert text.get_center()[0] == pytest.approx(picture.left + picture.width * (x0 + x1) / 2)
            assert style.baseline_y(text) == pytest.approx(sl.PAIR_NAMES_Y)
    assert {item.name for item in panels["left_names"].lint_items()}.isdisjoint(
        {item.name for item in panels["right_names"].lint_items()})


@pytest.mark.parametrize("lines", [5, 9, 13])
@pytest.mark.parametrize("hidden", [("late",), ("two",)])
def test_the_side_by_side_is_lint_clean_while_it_runs(lines, hidden):
    stage = refresh(side_by_side(lines)[3], 0.0, hidden=hidden, period=lines)
    for tau, exposure in ((0.0, 0.0), (1.3, 0.0), (lines / 2 + 0.7, 0.0), (lines + 2.5, 0.0), (40.2, 0.3)):
        stage.exposure.set_value(exposure)
        stage.seek(tau)
        assert qa.lint(stage.lint_items()) == [], tau


@pytest.mark.parametrize("lines", [9, 5])
def test_the_side_by_side_never_flashes_even_at_the_fastest_it_is_ever_run(flashes, lines):
    with coarse():
        signal, simple, feed, panels = side_by_side(lines)
    feed.change(2.0 * lines, Rewired(simple), "late")
    feed.change(5.0 * lines, TwoWires(signal), "two")
    stage = scene.PanelStage(panels, period=lines, clock=0.0, hidden=("late",))
    assert sp.FASTEST == 2.0                                       # pictures a second, at the very most
    frames = []
    for speed, seconds in ((lines / 4.0, 2.0), (sp.FASTEST * lines, 4.0)):       # act 5's usual speed, then the most allowed
        stage.lines_per_second = speed
        stage.exposure.set_value(exposure_for(speed / FPS))
        start = stage.clock.get_value()
        for n in range(1, round(seconds * FPS) + 1):
            stage.seek(start + n * speed / FPS)
            frames.append(np.hstack([small(stage.left.image.pixel_array), small(stage.right.image.pixel_array)]))
    assert flashes.flashing(frames, FPS) == []
    late = np.array(frames[-FPS:], dtype=float)                   # and there is still something to see: a picture in color
    assert late.max() > 150 and np.ptp(late.mean(axis=(0, 1, 2))) < 60


# ------------------------------------------------------------- the opening

def test_the_opening_s_screen_is_chapter_1_s_and_its_lamps_follow_the_cable():
    signal = ColorSignal.raster(9, color.detail(C), C, afterglow=0.8)
    feed = Feed(SimpleSeparator(signal), "one")
    feed.change(100.0, TwoWires(signal), "two")
    panels = sp.hook_stage(signal, feed, "S-Video: color on a wire of its own", "Analog video from the ground up \u00b7 Appendix D")
    screen, lamps = panels["crt"], panels["cable"]
    assert screen.paint == feed.rgb
    assert (screen.image.get_left()[0], screen.image.get_top()[1]) == pytest.approx((layout.PICTURE.left, layout.PICTURE.top))
    assert lamps.box == sl.CABLE == cl.SOURCE and [chip.title.original_text for chip in lamps.chips.values()] == ["One wire", "Two wires"]
    xs = stripes_of(signal)
    spread = lambda row: max(np.ptp(pixel(screen, x, row)) for x in xs)          # noqa: E731
    stage = refresh(panels, 98.9)
    assert [key for key, chip in lamps.chips.items() if chip.lit] == ["one"]
    assert spread(3) > 0.15                                       # false color, as appendix B left it
    assert qa.lint(stage.lint_items()) == []
    stage = refresh(panels, 100.0 + 9.0 + 0.2)
    assert [key for key, chip in lamps.chips.items() if chip.lit] == ["two"]
    assert all(spread(row) < 0.02 for row in range(8))            # a whole picture later it has gone from every row
    assert qa.lint(stage.lint_items()) == []
    title = panels["video_title"]
    assert qa.lint(title.lint_items()) == [] and title.static[0].get_right()[0] < layout.SAFE_X


def test_the_opening_never_flashes_at_the_speed_it_runs_at(flashes):
    lines = 9
    signal = ColorSignal.raster(lines, color.detail(C), C, afterglow=0.8)
    feed = Feed(SimpleSeparator(signal), "one")
    feed.change(4.0 * lines, TwoWires(signal), "two")
    with coarse():
        panels = sp.hook_stage(signal, feed, "A title", "A line under it")
    stage = scene.PanelStage(panels, period=lines, clock=0.0)
    frames = []
    for speed in (8.0, sp.FASTEST * lines):                        # the opening's own speed, and the most allowed
        stage.lines_per_second = speed
        stage.exposure.set_value(exposure_for(speed / FPS))
        start = stage.clock.get_value()
        for n in range(1, 4 * FPS + 1):
            stage.seek(start + n * speed / FPS)
            frames.append(small(stage.crt.image.pixel_array))
    assert flashes.flashing(frames, FPS) == []
