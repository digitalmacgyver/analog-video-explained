"""The color-under appendix's panels: three plots on one time axis, a weak patch of tape, two maps on one megahertz axis."""

import importlib.util
import itertools
import math
from pathlib import Path

import numpy as np
import pytest
from manim.camera.camera import Camera

from avlib import color_under as cu
from avlib import color_under_layout as cl
from avlib import color_under_panels as cp
from avlib import layout, ntsc, qa, rf, scene, style
from avlib import rf_layout as rl
from avlib import rf_panels as rp
from avlib.raster import AE, AS

LINES = 9
SLOW, FAST, WEAK = 12.0, 36.0, 0.5
FPS = 60
TOOL = Path(__file__).resolve().parents[1] / "tools" / "qa" / "flashes.py"


def recorder(worn=True, following=True, picture=rf.RAMP):
    return cu.Recorder(cp.raster(LINES, picture), SLOW, FAST, WEAK, worn=worn, following=following)


def refresh(panels, tau):
    for panel in panels.values():
        panel.refresh(tau)
    return [item for panel in panels.values() if panel.presence > 0 for item in panel.lint_items()]


def points(curve):
    """The corners a polyline was drawn through, as (x, y)."""
    return np.asarray(curve.get_anchors())[:, :2]


def bands(slid=False, cut=True):
    """The maps' bands as an act hands them over: steady, or with the color's slide scheduled from 10 to 14."""
    signal, tape = cu.signal_bands(), cu.tape_bands()
    under = cu.color_slide()
    if slid:
        under.move(10.0, cu.SLIDE, over=4.0)
    return {"road": tape["road"], "room": tape["brightness"], "brightness": signal["kept" if cut else "brightness"],
            "color": signal["color kept"], "under": under}


def map_stage(slid=False, joins=False):
    machine = recorder()
    return machine, cp.map_panels(machine.tv_read, machine.carrier, bands(slid), joins=joins)


# ------------------------------------------------------------------ layout

@pytest.mark.parametrize("stage", [
    {"direct": cl.DIRECT, "carrier": cl.CARRIER, "read": cl.READ, "tv_direct": cl.GLASS_DIRECT, "tv_read": cl.GLASS_READ,
     "gauge": cl.SPEED},
    {"glass": cl.GLASS, "signal": cl.SIGNAL_MAP, "tape": cl.TAPE_MAP, "parts": cl.PARTS},
    {"crt": layout.CRT, "map": cl.HOOK_MAP},
])
def test_each_stage_s_boxes_are_in_the_frame_and_clear_of_each_other(stage):
    for name, box in stage.items():
        assert -layout.SAFE_X - 1e-9 <= box.left < box.right <= layout.SAFE_X + 1e-9, name
        assert layout.CAPTION_BAND.top < box.bottom < box.top <= cl.TOP + 1e-9, name
    for a, b in itertools.combinations(stage, 2):
        assert not stage[a].overlaps(stage[b]), (a, b)


def test_the_three_plots_are_one_size_and_the_small_screens_are_level_with_the_first_and_the_last():
    assert len({round(box.height, 9) for box in cl.ROWS}) == 1
    assert all((box.left, box.right) == (rl.RIGHT.left, rl.RIGHT.right) for box in cl.ROWS)
    assert cl.DIRECT.top == cl.TOP and cl.READ.bottom == pytest.approx(cl.BOTTOM)
    assert cl.DIRECT.bottom - cl.CARRIER.top == pytest.approx(cl.CARRIER.bottom - cl.READ.top) == pytest.approx(cl.ROW_GAP)
    for glass, row in ((cl.GLASS_DIRECT, cl.DIRECT), (cl.GLASS_READ, cl.READ)):
        picture = cl.picture_in(glass)
        assert (glass.bottom, glass.top) == (row.bottom, row.top) and glass.right <= cl.LEFT.right
        assert glass.contains(picture) and picture.width / picture.height == pytest.approx(4 / 3, abs=0.01)
    assert cl.SPEED.cy == pytest.approx(cl.CARRIER.cy)                       # the gauge is level with the carrier it measures


def test_the_two_maps_share_one_megahertz_axis_that_starts_at_nothing():
    assert (cl.SIGNAL_MAP.left, cl.SIGNAL_MAP.right) == (cl.TAPE_MAP.left, cl.TAPE_MAP.right)
    assert cl.MHZ_AXIS(0.0) == pytest.approx(cl.TAPE_MAP.left)               # no wiggle at all is the left-hand wall
    assert cl.TAPE_MAP.left < cl.MHZ_AXIS(cu.ROAD_HOME) < cl.TAPE_MAP.right - 0.5      # the end of the road is well inside
    assert cl.MHZ_AXIS(max(cl.RULER_MARKS)) < layout.SAFE_X - 0.1
    assert cl.TAPE_MAP.bottom > cl.RULER_Y > cl.ENDS_Y > layout.CAPTION_BAND.top


# ---------------------------------------------------------- colors and type

def test_this_appendix_adds_no_color_of_its_own():
    assert cp.CARRIER == rp.CARRIER and cp.COLOR == rp.COLOR                 # appendix E's things keep appendix E's colors
    palette = {rp.CARRIER, rp.COLOR, style.SIGNAL, style.TEXT, style.MUTED, style.PANEL, style.SURFACE, rp.GAP_FILL}
    assert {cp.CARRIER, cp.COLOR, cp.BRIGHTNESS, cp.ROAD, cp.SHADE, cp.WIRE} <= palette
    assert cp.BRIGHTNESS == style.SIGNAL                                     # brightness is the picture signal's own yellow
    for a, b in itertools.combinations((cp.CARRIER, cp.COLOR, cp.BRIGHTNESS), 2):
        assert style.cvd_distance(a, b) >= 15.0, (a, b)                      # the three that are drawn over one another


# --------------------------------------------------------- the carrier stage

def test_the_three_plots_hold_the_one_time_axis():
    machine = recorder()
    panels = cp.carrier_panels(machine)
    plots = [panels["direct"], panels["carrier"], panels["read"]]
    assert all(plot.time_axis is cl.AXIS for plot in plots) and cl.AXIS is rl.AXIS
    assert [plot.box for plot in plots] == list(cl.ROWS)
    assert all(plot.window == cl.LINES for plot in plots)
    for tau in (0.3, 1.7, 2.0, 5.25):
        assert len({plot.window_start(tau) for plot in plots}) == 1
        assert len({round(plot.x_of(tau, tau), 9) for plot in plots}) == 1
    assert panels["direct"].model is machine.direct and panels["read"].model is machine.reading
    assert panels["carrier"].source is machine.carrier
    assert len({panel.name for panel in panels.values()}) == len(panels)     # the lint tells them apart by name


def test_the_weak_patch_is_shaded_at_the_same_place_in_every_plot():
    machine = recorder()
    panels = cp.carrier_panels(machine)
    patch, tape = panels["patch"], machine.tape
    assert len(patch.boxes) == 3 and all(len(row) == 2 for row in patch.boxes)       # three plots, two lines across each
    for row, frame in zip(patch.boxes, cl.ROWS):
        for k, box in enumerate(row):
            assert (box.left, box.right) == pytest.approx((cl.AXIS(k + tape.start), cl.AXIS(k + tape.end)))
            assert frame.bottom < box.bottom < box.top < frame.top
    refresh(panels, 3.9)
    for shade, row in zip(patch.shades, patch.boxes):
        drawn = points(shade)
        assert drawn[:, 0].min() == pytest.approx(row[0].left) and drawn[:, 0].max() == pytest.approx(row[1].right)
        assert shade.get_fill_opacity() > 0.0
    x = patch.label.get_center()[0]
    assert patch.boxes[0][1].left < x < patch.boxes[0][1].right              # its name is over the patch, above the first plot
    assert style.baseline_y(patch.label) == pytest.approx(cl.ROW_HEADINGS[0])


def test_the_shading_comes_with_the_wear_and_only_over_plots_that_are_showing():
    machine = recorder(worn=False)
    end = machine.tape.weaken(10.0, over=2.0)
    panels = cp.carrier_panels(machine)
    patch = panels["patch"]
    refresh(panels, 9.0)
    assert all(shade.get_fill_opacity() == 0.0 for shade in patch.shades)    # good tape: nothing to shade
    refresh(panels, 11.0)
    half = patch.shades[0].get_fill_opacity()
    refresh(panels, end + 0.5)
    full = patch.shades[0].get_fill_opacity()
    assert 0.0 < half < full and half == pytest.approx(full / 2)
    panels["carrier"].set_presence(0.0)
    refresh(panels, end + 0.5)
    assert patch.shades[1].get_fill_opacity() == 0.0 and patch.shades[0].get_fill_opacity() == pytest.approx(full)


def test_the_drawn_carrier_is_the_model_s_wave_crowded_at_white_and_half_as_tall_over_the_patch():
    machine = recorder()
    panels = cp.carrier_panels(machine)
    trace, carrier, tape = panels["carrier"], machine.carrier, machine.tape
    refresh(panels, 3.9)                                                     # near the end of a sweep that began at 2
    wave = points(trace.wave)
    times = cl.AXIS.inverse(wave[:, 0]) + 2.0
    assert times.min() == pytest.approx(2.0) and times.max() == pytest.approx(3.9)
    assert np.allclose(wave[:, 1], trace.y_axis(carrier.wave(times)), atol=1e-6)
    assert trace.y_axis(0.0) == pytest.approx(cl.CARRIER.cy)
    tall = np.abs(wave[:, 1] - cl.CARRIER.cy) / (trace.y_axis(1.0) - cl.CARRIER.cy)
    inside = (times % 1.0 > tape.start + 0.01) & (times % 1.0 < tape.end - 0.01)
    outside = (times % 1.0 > AS) & (times % 1.0 < tape.start - 0.01)
    assert tall[inside].max() == pytest.approx(WEAK, abs=0.02) and tall[outside].max() == pytest.approx(1.0, abs=0.02)
    assert cl.CARRIER.bottom < wave[:, 1].min() and wave[:, 1].max() < cl.CARRIER.top
    # Where the drawn wave crosses the middle of its box: closest together at white, furthest apart in the sync pulse.
    i = np.flatnonzero((wave[:-1, 1] < cl.CARRIER.cy) & (wave[1:, 1] >= cl.CARRIER.cy))
    xs = wave[i, 0] + (cl.CARRIER.cy - wave[i, 1]) / (wave[i + 1, 1] - wave[i, 1]) * (wave[i + 1, 0] - wave[i, 0])
    gaps, where = np.diff(xs), cl.AXIS.inverse(xs[:-1]) % 1.0
    line = (cl.AXIS.inverse(xs[:-1]) < 1.0) & (cl.AXIS.inverse(xs[1:]) < 1.0)           # the first line of the sweep
    assert where[line][np.argmax(gaps[line])] < ntsc.SYNC_END + 0.02
    assert where[line][np.argmin(gaps[line])] > AE - 3.0 / FAST
    assert gaps[line].max() > 1.7 * gaps[line].min()                         # a whole wave is longer than a sync pulse, so not 3
    # Over the patch the crossings are where the model says, to a hair: weaker, not slower.
    expected = carrier.crossings(2.0, 3.9)
    up = expected[np.cos(2 * np.pi * carrier.phase(expected)) > 0]           # the ones on the way up
    assert len(xs) > 40 and np.allclose(xs, cl.AXIS(up[(up > 2.0) & (up < 3.9)] - 2.0), atol=2e-3)


def test_the_signal_recorded_as_it_is_sags_over_the_patch_and_the_one_read_from_the_carrier_does_not():
    machine = recorder()
    panels = cp.carrier_panels(machine)
    direct, read, scan = panels["direct"], panels["read"], machine.scan
    refresh(panels, 3.9)
    for plot, sag in ((direct, WEAK), (read, 1.0)):
        trace = points(plot.trace)
        for t in (2.3, 2.45, 3.3):                                           # clear of the patch: the signal itself
            level = plot.ire_axis.inverse(float(np.interp(plot.x_of(t, 3.9), trace[:, 0], trace[:, 1])))
            assert level == pytest.approx(float(scan.level(t)), abs=0.3)
        for t in (2.55, 2.65, 3.6):                                          # over it
            level = plot.ire_axis.inverse(float(np.interp(plot.x_of(t, 3.9), trace[:, 0], trace[:, 1])))
            assert level + 40 == pytest.approx(sag * (float(scan.level(t)) + 40), abs=0.3)
    assert direct.ire_axis.scale == pytest.approx(read.ire_axis.scale)       # drawn to one scale


def test_the_gauge_follows_the_carrier_s_speed_from_the_sync_pulse_at_the_left_to_white_at_the_right():
    machine = recorder()
    gauge = cp.carrier_panels(machine)["gauge"]
    for tau in (2.02, 2.1, 2.5, 2 + AE - 0.001):
        gauge.refresh(tau)
        assert gauge.marker.get_center()[0] == pytest.approx(gauge.axis(float(machine.carrier.cycles(tau))))
    gauge.refresh(2.02)
    slow = gauge.marker.get_center()[0]
    gauge.refresh(2 + AE - 0.001)
    assert slow < gauge.marker.get_center()[0] <= cl.SPEED.right
    assert set(gauge.words) == {"sync pulse", "white"}
    assert gauge.words["sync pulse"].get_center()[0] < gauge.words["white"].get_center()[0]


def test_each_small_screen_paints_its_own_signal_inside_its_own_glass():
    machine = recorder()
    panels = cp.carrier_panels(machine)
    for name, glass, model in (("tv_direct", cl.GLASS_DIRECT, machine.tv_direct), ("tv_read", cl.GLASS_READ, machine.tv_read)):
        screen, picture = panels[name], cl.picture_in(glass)
        assert screen.model is model and screen.t_start == -math.inf
        screen.refresh(40.3)
        image = screen.image
        assert image.get_left()[0] == pytest.approx(picture.left) and image.get_right()[0] == pytest.approx(picture.right)
        assert image.get_top()[1] == pytest.approx(picture.top) and image.get_bottom()[1] == pytest.approx(picture.bottom)
        x, y = screen.spot.get_center()[:2]
        assert x == pytest.approx(float(cl.x_axis(picture)(float(model.beam_x(40.3)))))
        assert y == pytest.approx(float(cl.row_axis(picture, model.rows)(float(model.beam_y(40.3)))))
        assert max(part.get_right()[0] - part.get_left()[0] for part in screen.spot) < 0.8 * picture.height / model.rows * 2
    # Over the patch the picture recorded as it is is dim; the one read from the carrier's speed is not.
    lit = {}
    for name in ("tv_direct", "tv_read"):
        pixels = panels[name].image.pixel_array[..., :3].astype(float).mean(axis=2)
        width = pixels.shape[1]
        column = lambda phase: int((phase - AS) / (AE - AS) * width)          # noqa: E731
        lit[name] = (pixels[:, column(0.55):column(0.68)].max(), pixels[:, column(0.30):column(0.45)].max())
    assert lit["tv_direct"][0] < 0.5 * lit["tv_read"][0]
    assert lit["tv_direct"][1] == pytest.approx(lit["tv_read"][1], rel=0.02)


@pytest.mark.parametrize("showing", ["all", "first"])
def test_the_carrier_stage_is_lint_clean_while_it_runs(showing):
    machine = recorder(worn=False, following=False)
    machine.tape.weaken(6.0, over=2.0)
    machine.carrier.follow_from(12.0, over=3.0)
    panels = cp.carrier_panels(machine)
    if showing == "first":
        for name in cp.CARRIER_LATER:
            panels[name].set_presence(0.0)
    for tau in (-0.9, 0.0, 0.37, 1.99, 2.0, 7.4, 13.1, 22.6):
        assert qa.lint(refresh(panels, tau)) == [], tau


# ------------------------------------------------------------------ the maps

def test_the_two_maps_hold_the_one_axis_and_a_place_in_one_is_under_the_same_place_in_the_other():
    machine, panels = map_stage()
    top, tape = panels["signal_map"], panels["tape_map"]
    assert top.axis is tape.axis is cl.MHZ_AXIS
    assert (top.box, tape.box) == (cl.SIGNAL_MAP, cl.TAPE_MAP)
    for place in (0.0, cu.COLOR_UNDER_MHZ, cu.BRIGHTNESS_KEPT, cu.COLOR_MHZ, cu.ROAD_HOME):
        assert top.x(place) == tape.x(place) == pytest.approx(cl.MHZ_AXIS(place))
    assert top.name != tape.name
    assert style.baseline_y(top.heading) == pytest.approx(layout.HEADING_Y)
    assert style.baseline_y(tape.heading) == pytest.approx(cl.TAPE_HEADING_Y)


def test_the_ruler_puts_a_figure_under_every_whole_megahertz_and_says_which_way_is_faster():
    _, panels = map_stage()
    tape = panels["tape_map"]
    assert set(tape.figures) == set(cl.RULER_MARKS)
    for value, figure in tape.figures.items():
        assert figure.original_text == str(value)
        assert figure.get_center()[0] == pytest.approx(cl.MHZ_AXIS(value), abs=1e-6)
        assert style.baseline_y(figure) == pytest.approx(cl.RULER_Y)
    slower, faster, unit = tape.ends["low"], tape.ends["high"], tape.ends["unit"]
    assert slower.original_text == "slower" and faster.original_text == "faster"
    assert slower.get_left()[0] == pytest.approx(cl.TAPE_MAP.left) and faster.get_right()[0] == pytest.approx(cl.TAPE_MAP.right)
    assert "megahertz" in unit.original_text and "millions of waves" in unit.original_text
    assert slower.get_right()[0] < unit.get_left()[0] and unit.get_right()[0] < faster.get_left()[0]
    assert all(style.baseline_y(word) == pytest.approx(cl.ENDS_Y) for word in (slower, faster, unit))


def test_everything_on_the_maps_is_where_the_sources_put_it():
    machine, panels = map_stage()
    top, tape = panels["signal_map"], panels["tape_map"]
    xs = lambda chart, key: [p[0] for p in chart.outline(key, 0.0)]          # noqa: E731
    assert min(xs(top, "whole")) == pytest.approx(cl.MHZ_AXIS(0.0)) and max(xs(top, "whole")) == pytest.approx(cl.MHZ_AXIS(4.5))
    assert max(xs(top, "brightness")) == pytest.approx(cl.MHZ_AXIS(3.04))    # the slower 3 MHz, dying away just past it
    assert min(xs(top, "color")) == pytest.approx(cl.MHZ_AXIS(cu.COLOR_MHZ - 0.54))
    assert max(xs(top, "color")) == pytest.approx(cl.MHZ_AXIS(cu.COLOR_MHZ + 0.54))
    assert min(xs(top, "color whole")) < min(xs(top, "color")) and max(xs(top, "color whole")) == pytest.approx(cl.MHZ_AXIS(4.2))
    assert (min(xs(tape, "road")), max(xs(tape, "road"))) == pytest.approx((cl.MHZ_AXIS(0.0), cl.MHZ_AXIS(7.0)))
    assert (min(xs(tape, "brightness")), max(xs(tape, "brightness"))) == pytest.approx((cl.MHZ_AXIS(1.2), cl.MHZ_AXIS(6.4)))
    # The road is the tallest thing on its map, the carrier next, the color the lowest: each can be seen past the others.
    tops = {key: max(p[1] for p in tape.outline(key, 0.0)) for key in ("road", "brightness", "color")}
    assert tops["road"] > tape.carrier_tip("carrier", 0.3)[1] > tops["brightness"] > tops["color"] > tape.floor_y
    assert tops["road"] < cl.TAPE_MAP.top
    assert top.labels["brightness name"].original_text == "brightness" == tape.labels["brightness name"].original_text
    assert top.labels["color name"].get_center()[0] == pytest.approx(cl.MHZ_AXIS(cu.COLOR_MHZ))
    assert tape.labels["color name"].get_center()[0] == pytest.approx(cl.MHZ_AXIS(cu.COLOR_UNDER_MHZ))
    left_out = top.brackets["left out"]
    assert (left_out.x0, left_out.x1) == pytest.approx((cl.MHZ_AXIS(3.04), cl.MHZ_AXIS(4.5)))
    assert left_out.text.get_top()[1] < cl.SIGNAL_MAP.bottom and left_out.text.get_bottom()[1] > cl.TAPE_MAP.top


def test_the_carrier_s_mark_sways_between_its_two_speeds_and_never_changes_height():
    machine, panels = map_stage()
    tape, carrier = panels["tape_map"], machine.carrier
    seen = []
    for tau in np.linspace(18.0, 27.0, 721):
        x, y = tape.carrier_tip("carrier", float(tau))
        assert x == pytest.approx(cl.MHZ_AXIS(float(carrier.mhz(float(tau)))))
        assert y == pytest.approx(tape.floor_y + tape.full)                  # its strength is not what carries the picture
        seen.append(x)
    assert min(seen) == pytest.approx(cl.MHZ_AXIS(cu.SYNC_TIP_MHZ)) and max(seen) == pytest.approx(cl.MHZ_AXIS(cu.WHITE_MHZ), abs=2e-3)
    name = tape.labels["carrier"]
    assert name.get_center()[0] == pytest.approx(cl.MHZ_AXIS((cu.SYNC_TIP_MHZ + cu.WHITE_MHZ) / 2))
    assert name.get_bottom()[1] > tape.floor_y + tape.full                   # over the top of the mark, wherever it is


def test_the_color_s_band_is_drawn_where_the_slide_says_and_ends_under_the_brightness():
    machine, panels = map_stage(slid=True)
    top, tape = panels["signal_map"], panels["tape_map"]
    before = np.array([p[0] for p in tape.outline("color", 9.0)])
    assert before.tolist() == pytest.approx([p[0] for p in top.outline("color", 9.0)])      # directly under its place in the signal
    half = np.array([p[0] for p in tape.outline("color", 12.0)])
    after = np.array([p[0] for p in tape.outline("color", 14.0)])
    assert np.allclose(half - before, cu.SLIDE / 2 * cl.MHZ_AXIS.scale) and np.allclose(after - before, cu.SLIDE * cl.MHZ_AXIS.scale)
    assert after.max() < min(p[0] for p in tape.outline("brightness", 14.0))               # wholly under the brightness
    assert after.min() > cl.TAPE_MAP.left                                                   # and still on the road
    assert [p[1] for p in tape.outline("color", 9.0)] == pytest.approx([p[1] for p in tape.outline("color", 14.0)])
    assert top.outline("color", 9.0) == top.outline("color", 14.0)                          # its old place stays marked above
    tape.refresh(14.0)
    drawn = points(tape.bands["color"].shape)
    assert drawn[:, 0].min() == pytest.approx(after.min()) and drawn[:, 0].max() == pytest.approx(after.max())


def test_labels_stay_put_while_their_marks_move():
    machine, panels = map_stage(slid=True)
    for chart in (panels["signal_map"], panels["tape_map"]):
        chart.refresh(9.3)
        where = {key: tuple(label.get_center()) for key, label in chart.labels.items()}
        chart.refresh(13.4)
        assert where == {key: tuple(label.get_center()) for key, label in chart.labels.items()}
    assert set(panels["tape_map"].labels) >= {"carrier", "brightness name", "color name", "empty"}


def test_a_hidden_part_of_a_map_is_not_drawn_and_leaves_the_lint():
    _, panels = map_stage()
    tape = panels["tape_map"]
    for key in ("color", "color name", "empty"):
        tape.show(key, 0.0)
    tape.refresh(1.0)
    names = {item.name for item in tape.lint_items()}
    assert "tape_map:color name" not in names and "tape_map:empty" not in names and "tape_map:carrier" in names
    assert tape.bands["color"].shape.get_fill_opacity() == 0.0 and tape.labels["color name"].get_fill_opacity() == 0.0
    tape.show("color name", 1.0)
    tape.refresh(1.0)
    assert "tape_map:color name" in {item.name for item in tape.lint_items()}
    assert tape.labels["color name"].get_fill_opacity() == 1.0


@pytest.mark.parametrize("joins", [False, True])
def test_the_box_s_wires_meet_its_sides_and_each_name_is_by_its_wire(joins):
    _, panels = map_stage(joins=joins)
    parts = panels["parts"]
    box = parts.box
    assert cl.PARTS.contains(box) and box.cx == pytest.approx(cl.PARTS.cx)
    assert style.baseline_y(parts.heading) == pytest.approx(cl.PARTS_HEADING_Y)
    assert parts.heading.original_text == ("Put back together" if joins else "Taken apart")
    (stem_from, stem_to), pair = parts.stem, parts.pair
    assert stem_from[0] == stem_to[0] == pytest.approx(box.cx)
    assert len(pair) == 2 and {name for name in parts.names} == {"picture signal", "brightness", "color"}
    for (tail, tip), name in zip(pair, ("brightness", "color")):
        assert tail[0] == tip[0] and box.left < tail[0] < box.right
        assert parts.names[name].get_center()[0] == pytest.approx(tail[0], abs=1e-6)        # each name is in line with its wire
        assert cl.PARTS.left <= parts.names[name].get_left()[0] and parts.names[name].get_right()[0] <= cl.PARTS.right
    assert pair[0][0][0] < pair[1][0][0]
    touch = cl.WIRE_GAP + 1e-9                                               # a wire stops a hair short of the box's edge
    if joins:                                                                # two wires in at the top, one out at the bottom
        assert all(tip[1] == pytest.approx(box.top, abs=touch) and tail[1] > tip[1] for tail, tip in pair)
        assert stem_from[1] == pytest.approx(box.bottom, abs=touch) and stem_to[1] < stem_from[1]
        assert all(style.baseline_y(parts.names[name]) > tail[1] for (tail, _), name in zip(pair, ("brightness", "color")))
    else:                                                                    # one wire in at the top, two out at the bottom
        assert stem_to[1] == pytest.approx(box.top, abs=touch) and stem_from[1] > stem_to[1]
        assert all(tail[1] == pytest.approx(box.bottom, abs=touch) and tip[1] < tail[1] for tail, tip in pair)
        assert all(parts.names[name].get_top()[1] < tip[1] for (_, tip), name in zip(pair, ("brightness", "color")))
    low, high = sorted((stem_from[1], stem_to[1]))
    assert low < parts.names["picture signal"].get_center()[1] < high and parts.names["picture signal"].get_left()[0] > box.cx
    colors = [str(wire[0].get_stroke_color()).upper() for wire in parts.wires]       # the stem, then the pair
    assert colors == [cp.WIRE.upper(), cp.BRIGHTNESS.upper(), cp.COLOR.upper()]


@pytest.mark.parametrize("joins", [False, True])
def test_the_map_stage_is_lint_clean_with_everything_showing_and_with_the_later_parts_hidden(joins):
    machine, panels = map_stage(slid=True, joins=joins)
    assert panels["screen"].model is machine.tv_read
    for tau in (0.0, 3.3, 9.0, 11.0, 14.0, 20.2):
        assert qa.lint(refresh(panels, tau)) == [], tau
    top, tape = panels["signal_map"], panels["tape_map"]
    for chart, keys in ((top, cp.SIGNAL_PARTS), (tape, cp.TAPE_PARTS)):
        for key in keys:
            chart.show(key, 0.0)
    panels["parts"].set_presence(0.0)
    for tau in (0.0, 12.5):
        assert qa.lint(refresh(panels, tau)) == [], tau
    for chart, keys in ((top, cp.SIGNAL_PARTS), (tape, cp.TAPE_PARTS)):       # and with any one part alone
        for key in keys:
            chart.show(key, 1.0)
            assert qa.lint(refresh(panels, 12.5)) == [], key
            chart.show(key, 0.0)


# ------------------------------------------------------------------ the hook

def test_the_opening_shows_the_television_and_the_map_of_what_its_signal_is_made_of():
    tv = cp.raster(LINES, rf.POST)
    panels = cp.hook_panels(tv, "Fitting color onto tape", "Analog video from the ground up \u00b7 Appendix F")
    assert panels["crt"].model is tv
    chart = panels["map"]
    assert chart.box == cl.HOOK_MAP and chart.axis is cl.HOOK_AXIS
    assert style.baseline_y(chart.heading) == pytest.approx(cl.HOOK_HEADING_Y)
    xs = [p[0] for p in chart.outline("brightness", 0.0)]
    assert min(xs) == pytest.approx(cl.HOOK_AXIS(0.0)) and max(xs) == pytest.approx(cl.HOOK_AXIS(4.5))
    assert chart.labels["color name"].get_center()[0] == pytest.approx(cl.HOOK_AXIS(cu.COLOR_MHZ))
    assert max(p[0] for p in chart.outline("color", 0.0)) <= max(xs)         # the color is inside the picture's band, at its fast end
    assert min(p[0] for p in chart.outline("color", 0.0)) > cl.HOOK_AXIS(2.0)
    for tau in (0.0, 1.3, 7.7):
        assert qa.lint(refresh(panels, tau)) == [], tau
    title = panels["video_title"]
    assert max(t.get_right()[0] for t in title.static) <= layout.SAFE_X


# ------------------------------------------------------------ flash safety

@pytest.fixture(scope="module")
def flashes():
    spec = importlib.util.spec_from_file_location("flashes", TOOL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def filmed(panels, start: float, seconds: float, hz: float):
    """What a stage of these panels looks like, frame by frame, with the clock running as an act runs it.

    Each frame is the whole 16:9 picture at the size the flash check reads a
    finished video at.
    """
    stage = scene.PanelStage(panels, period=LINES, clock=start)
    stage.lines_per_second = hz
    camera = Camera(pixel_height=180, pixel_width=320, frame_height=layout.FRAME_H, frame_width=layout.FRAME_W,
                    background_color=style.BG)
    for n in range(round(seconds * FPS) + 1):
        stage.seek(start + n * hz / FPS)
        camera.reset()
        camera.capture_mobjects(stage.mobjects())
        yield np.array(camera.pixel_array[..., :3])


@pytest.mark.parametrize("hz", [0.5, 2.5])
def test_the_carrier_on_tape_never_flashes_as_the_patch_wears_in_and_the_signal_takes_hold(flashes, hz):
    machine = recorder(worn=False, following=False)
    worn = machine.tape.weaken(4.0 + 1.0 * hz, over=2.5 * hz)                # timed in seconds, as the act times them
    machine.carrier.follow_from(worn + 0.5 * hz, over=2.5 * hz)
    frames = list(filmed(cp.carrier_panels(machine), 4.0, 9.0, hz))
    assert flashes.flashing(frames, FPS) == []
    moving = np.abs(frames[-1].astype(int) - frames[-FPS].astype(int)).max()
    assert moving > 40                                                       # and it is not for want of anything happening


def test_the_color_sliding_down_the_map_never_flashes(flashes, hz=0.5):
    machine = recorder()
    signal, tape = cu.signal_bands(), cu.tape_bands()
    room, carried, under = rf.Morph(tape["bare carrier"]), rf.Morph(signal["brightness"]), cu.color_slide()
    grown = room.change(4.0 + 0.5 * hz, tape["brightness"], over=2.5 * hz)   # the carrier's band grows, the brightness is cut...
    carried.change(4.0 + 0.5 * hz, signal["kept"], over=2.5 * hz)
    under.move(grown + 0.5 * hz, cu.SLIDE, over=3.0 * hz)                    # ...and the color slides down under it
    panels = cp.map_panels(machine.tv_read, machine.carrier, {"road": tape["road"], "room": room, "brightness": carried,
                                                               "color": signal["color kept"], "under": under})
    frames = list(filmed(panels, 4.0, 7.5, hz))
    assert flashes.flashing(frames, FPS) == []
    assert np.abs(frames[-1].astype(int) - frames[0].astype(int)).max() > 40
