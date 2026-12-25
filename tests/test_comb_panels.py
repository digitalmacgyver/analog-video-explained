"""Appendix B2's panels: two lines on one plot, the two ripples up close, screens that mark the line compared with, the map."""

import math

import numpy as np
import pytest

from avlib import color, comb, layout, qa, scene, style
from avlib import color_layout as cl
from avlib import comb_layout as kl
from avlib import comb_panels as kp
from avlib.color import SimpleSeparator
from avlib.comb import AdaptiveComb, Comb2D, FrameComb, LineComb, MovingSignal
from avlib.raster import phase_of_x

C = color.CYCLES
L = 15
ROWS = L - 1
TOP_LINE, MIDDLE_LINE, UNDER_LINE = 3, 4, 6          # of a patch, in the first field (see tests/test_comb.py)


def film(lean=0.0, path=(0.0,)):
    return MovingSignal(L, comb.patch_film(C, ROWS, lean=lean, path=path), C)


def at(line, x):
    return line + float(phase_of_x(x))


def staged(panels, tau, exposure=0.0, hidden=()):
    stage = scene.PanelStage(panels, period=L, clock=tau, hidden=hidden)
    stage.exposure.set_value(exposure)
    stage.refresh()
    return stage


def pixel(screen, x, row):
    """The color (0 to 1) a screen has painted at picture x of a row."""
    pixels = screen.image.pixel_array
    height, width = pixels.shape[:2]
    return pixels[int((row + 0.5) / screen.model.rows * height), int(x * width), :3] / 255.0


def unit(shade):
    return np.array([int(shade[i:i + 2], 16) for i in (1, 3, 5)]) / 255.0


# ------------------------------------------------------------------ layout

@pytest.mark.parametrize("boxes", [
    {"sent": cl.SENT, "mirror": kl.MIRROR, "two": kl.TWO, "sum": kl.SUM, "difference": kl.DIFFERENCE},
    {"left": kl.LEFT, "right": kl.RIGHT},
])
def test_each_stage_s_boxes_are_in_the_frame_and_clear_of_each_other(boxes):
    for name, box in boxes.items():
        assert -layout.SAFE_X - 1e-9 <= box.left < box.right <= layout.SAFE_X + 1e-9, name
        assert layout.CAPTION_BAND.top < box.bottom < box.top <= cl.TOP + 1e-9, name
    names = list(boxes)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            assert not boxes[a].overlaps(boxes[b]), (a, b)


def test_the_pair_of_screens_are_the_same_size_and_shape_as_every_screen():
    assert kl.LEFT.width == pytest.approx(kl.RIGHT.width) and kl.LEFT.height == pytest.approx(kl.RIGHT.height)
    assert (kl.LEFT.top, kl.LEFT.bottom) == (kl.RIGHT.top, kl.RIGHT.bottom)
    assert kl.LEFT.left == -layout.SAFE_X and kl.RIGHT.right == layout.SAFE_X
    for glass, picture in ((kl.LEFT, kl.LEFT_PICTURE), (kl.RIGHT, kl.RIGHT_PICTURE)):
        assert glass.contains(picture) and picture.width / picture.height == pytest.approx(4 / 3)
        assert picture.left - glass.left == pytest.approx(cl.GLASS_X) and glass.top - picture.top == pytest.approx(cl.GLASS_Y)
    assert kl.LEFT_PICTURE.width > 1.8 * cl.SENT_PICTURE.width                # large enough for dots to be seen
    assert min(kl.KEY_ROWS) - 0.1 > cl.BOTTOM - 1e-9 and max(kl.KEY_ROWS) + 0.3 < kl.LEFT.bottom      # the key fits under them
    assert (kl.TWO, kl.SUM, kl.DIFFERENCE, kl.MIRROR) == (cl.WIRE, cl.BRIGHT, cl.PART, cl.PAINTED)    # appendix B1's grid


def test_the_new_colors_stand_out_and_stay_apart_for_color_blind_viewers():
    assert style.contrast_ratio(kl.OTHER_LINE, style.SURFACE) >= 4.5
    # Traces that share a plot or a close-up: this line, the line it is compared with, and the two parts.
    for other in (style.SIGNAL, cl.BRIGHT_PART, cl.COLOR_PART):
        assert style.cvd_distance(kl.OTHER_LINE, other) >= 15.0, other
    # The map's three colors: told apart from each other, and each from an unlit screen.
    ways = [kl.WAYS[name] for name in ("picture", "lines", "simple")]
    assert len(set(ways)) == 3 and set(kl.WAYS) == {"picture", "lines", "simple"}
    for i, a in enumerate(ways):
        assert style.contrast_ratio(a, "#020304") >= 3.0, a
        for b in ways[i + 1:]:
            assert style.cvd_distance(a, b) >= 15.0, (a, b)


# ---------------------------------------------------- the comb's arithmetic

def comb_stage(signal, apart, **more):
    return {"sent": kp.sent_screen(signal, apart.compared), **kp.comb_panels(signal, apart, **more)}


def test_the_three_plots_share_one_axis_and_their_pens_are_level():
    signal = film()
    stage = staged(comb_stage(signal, LineComb(signal)), tau=at(MIDDLE_LINE, 0.6))
    two, total, difference = stage.two, stage.sum, stage.difference
    assert two.time_axis is total.time_axis is difference.time_axis is cl.SEP_AXIS
    assert two.head.get_center()[0] == pytest.approx(total.head.get_center()[0]) == pytest.approx(difference.head.get_center()[0])
    assert two.head.get_center()[0] == pytest.approx(cl.SEP_AXIS(float(phase_of_x(0.6))))
    assert two.value_axis.scale == pytest.approx(total.value_axis.scale) == pytest.approx(difference.value_axis.scale)
    assert difference.value_axis(0.0) == pytest.approx(kl.DIFFERENCE.cy)


def test_the_top_plot_draws_the_other_line_whole_and_this_line_up_to_the_pen():
    signal = film()
    apart = LineComb(signal)
    tau = at(TOP_LINE, 0.6)
    stage = staged(comb_stage(signal, apart), tau=tau)
    two = stage.two
    xs = two.other.points[:, 0]
    assert xs.min() == pytest.approx(cl.SEP_AXIS(0.0), abs=0.01) and xs.max() == pytest.approx(cl.SEP_AXIS(1.0), abs=0.01)
    assert two.trace.points[:, 0].max() == pytest.approx(cl.SEP_AXIS(tau - TOP_LINE), abs=1e-6)
    assert len(two.old_trace.points) == 0                                    # no ghost of the sweep before to confuse the two
    # On a patch's top line the line before is flat gray across the patches, and this line ripples.
    (g0, _), (_, m1) = signal.film.patches(0)
    inside = lambda curve, x0, x1: curve.points[(curve.points[:, 0] > cl.SEP_AXIS(float(phase_of_x(x0))))      # noqa: E731
                                                & (curve.points[:, 0] < cl.SEP_AXIS(float(phase_of_x(x1)))), 1]
    gray = two.value_axis(53.75)
    assert np.allclose(inside(two.other, g0 + 0.01, m1 - 0.01), gray, atol=1e-6)
    mine = inside(two.trace, g0 + 0.01, 0.59)
    assert mine.max() - mine.min() > 70.0 * two.value_axis.scale
    # One line on, the line before is the patch too: the two ripple together.
    stage.seek(at(MIDDLE_LINE, 0.6))
    other = inside(two.other, g0 + 0.01, m1 - 0.01)
    assert other.max() - other.min() > 70.0 * two.value_axis.scale
    # Its heading is its legend: each line named in its own color.
    heading = next(item.mobject for item in two.lint_items() if item.name == "two:heading0")
    assert heading.original_text == "This line, and the line before"
    shades = [glyph.get_color().to_hex().upper() for glyph in heading]
    assert set(shades[:9]) == {style.SIGNAL} and set(shades[-15:]) == {kl.OTHER_LINE} and shades[9] == style.TEXT


def test_the_two_parts_are_what_the_comb_makes_of_the_two_lines():
    signal = film()
    apart = LineComb(signal)
    tau = at(TOP_LINE, 0.9)
    stage = staged(comb_stage(signal, apart), tau=tau)
    (_, _), (m0, m1) = signal.film.patches(0)
    x0, x1 = (cl.SEP_AXIS(float(phase_of_x(x))) for x in (m0 + 0.02, 0.88))
    part = lambda plot: plot.trace.points[(plot.trace.points[:, 0] > x0) & (plot.trace.points[:, 0] < x1), 1]    # noqa: E731
    left = part(stage.sum)                                                   # half a ripple left in the brightness
    assert (left.max() - left.min()) / stage.sum.value_axis.scale == pytest.approx(81.9253 / 2, abs=1.0)
    half = part(stage.difference)                                            # and only half the color
    assert (half.max() - half.min()) / stage.difference.value_axis.scale == pytest.approx(81.9253 / 2, abs=1.0)
    names = {item.name: item.mobject.original_text for item in stage.lint_items() if item.name.endswith("heading0")}
    assert names["sum:heading0"] == "Add the two: taken as brightness"
    assert names["difference:heading0"] == "Take one from the other: taken as color"


def test_up_close_the_two_ripples_are_mirror_images_and_their_sum_is_flat():
    signal = film()
    apart = LineComb(signal)
    stage = staged(comb_stage(signal, apart), tau=at(MIDDLE_LINE, 0.65))     # in the green patch, the line before green too
    mirror = stage.mirror
    mine, other, total = (curve.points[:, 1] for curve in (mirror.mine, mirror.other, mirror.total))
    level = kl.MIRROR_IRE(48.2231)
    assert np.allclose(mine - level, -(other - level), atol=1e-6)            # upside down about their brightness
    assert (mine.max() - mine.min()) / kl.MIRROR_IRE.scale == pytest.approx(81.9253, abs=0.5)
    assert np.allclose(total, level, atol=1e-6)                              # so half their sum is the brightness alone
    assert mirror.total.get_stroke_opacity() == pytest.approx(0.9)
    mirror.show_total(0.0)                                                   # (a scene brings the sum in when it comes to adding)
    stage.refresh()
    assert mirror.total.get_stroke_opacity() == 0.0 and mirror.mine.get_stroke_opacity() == 1.0
    mirror.show_total(1.0)
    assert np.allclose(mirror.mine.points[:, 0], mirror.other.points[:, 0])
    assert kl.MIRROR.left < mirror.mine.points[:, 0].min() and mirror.mine.points[:, 0].max() < kl.MIRROR.right
    # It stands still while the dot crosses a patch of one color: drawn against the television's own ripple.
    stage.seek(at(MIDDLE_LINE, 0.65) + 0.37 / C)
    assert np.allclose(mirror.mine.points[:, 1], mine, atol=1e-6)
    # On the patch's top line the line before is flat gray: not alike, and half a ripple is left in the sum.
    stage.seek(at(TOP_LINE, 0.65))
    other, total = mirror.other.points[:, 1], mirror.total.points[:, 1]
    assert np.allclose(other, kl.MIRROR_IRE(53.75), atol=1e-6)
    assert (total.max() - total.min()) / kl.MIRROR_IRE.scale == pytest.approx(81.9253 / 2, abs=0.5)


def test_the_close_up_of_a_comb_that_may_not_add_the_two_shows_no_sum():
    signal = film(lean=comb.LEAN)
    stage = staged(comb_stage(signal, Comb2D(signal), other_words="the neighbor most like it", added=False), tau=at(4, 0.2))
    assert stage.mirror.total is None
    names = {item.name: item.mobject.original_text for item in stage.lint_items() if item.name.endswith("heading0")}
    assert names["two:heading0"] == "This line, and the neighbor most like it"
    assert (names["sum:heading0"], names["difference:heading0"]) == ("Taken as brightness", "Taken as color")


def test_a_ring_on_the_screen_marks_the_line_compared_with_at_the_dot_s_place():
    signal = film()
    stage = staged(comb_stage(signal, LineComb(signal)), tau=at(MIDDLE_LINE, 0.4))
    sent = stage.sent
    row = {line: signal.row_of(line + 0.5) for line in range(L)}
    spot, ring = sent.spot.get_center(), sent.echo.get_center()
    assert spot[0] == pytest.approx(sent.x_map(0.4)) and spot[1] == pytest.approx(sent.y_map(row[MIDDLE_LINE]))
    assert ring[0] == pytest.approx(spot[0]) and ring[1] == pytest.approx(sent.y_map(row[MIDDLE_LINE - 1]))
    assert ring[1] - spot[1] == pytest.approx(2 * abs(sent.y_map.scale))     # the line before is two rows up: the other field's row is between
    assert sent.echo.get_stroke_opacity() > 0.8 and sent.echo.get_stroke_color().to_hex().upper() == kl.OTHER_LINE
    stage.seek(at(1, 0.4))                                                   # a field's first line is compared with the line after
    assert sent.echo.get_center()[1] == pytest.approx(sent.y_map(row[2]))
    stage.seek(MIDDLE_LINE + 0.05)                                           # the dot is off: nothing to mark
    assert sent.echo.get_stroke_opacity() == 0.0
    # A comb that looks one picture back is looking at this very spot: no ring.
    stage = staged(comb_stage(signal, FrameComb(signal), other_words="the same line one picture before"), tau=at(MIDDLE_LINE, 0.4))
    assert stage.sent.echo.get_stroke_opacity() == 0.0
    # The 2D comb's ring is on whichever neighbor it leans on: below, on a patch's top line.
    (_, _), (m0, m1) = signal.film.patches(0)
    stage = staged(comb_stage(signal, Comb2D(signal), added=False), tau=at(TOP_LINE, (m0 + m1) / 2))
    assert stage.sent.echo.get_center()[1] == pytest.approx(stage.sent.y_map(row[TOP_LINE + 1]))


@pytest.mark.parametrize("kind, more", [(LineComb, {}), (Comb2D, {"other_words": "the neighbor most like it", "added": False}),
                                        (FrameComb, {"other_words": "the same line one picture before"})])
def test_the_comb_stage_is_lint_clean_while_it_runs(kind, more):
    signal = film(lean=comb.LEAN)
    stage = staged(comb_stage(signal, kind(signal), **more), tau=2.0)
    for tau in np.arange(2.0, 2.0 + L, 0.23):
        stage.seek(float(tau))
        assert qa.lint(stage.lint_items()) == [], tau


def test_two_sets_of_plots_can_share_the_boxes_one_shown_at_a_time():
    signal = film()
    line, two = LineComb(signal), Comb2D(signal)
    panels = {"sent": kp.sent_screen(signal, line.compared), **kp.comb_panels(signal, line, tag="1"),
              **kp.comb_panels(signal, two, tag="2", other_words="the neighbor most like it", added=False)}
    assert set(panels) == {"sent", "two1", "sum1", "difference1", "mirror1", "two2", "sum2", "difference2", "mirror2"}
    hidden = ("two2", "sum2", "difference2", "mirror2")
    stage = staged(panels, tau=at(TOP_LINE, 0.8), hidden=hidden)
    assert qa.lint(stage.lint_items()) == []
    for name in hidden:                                                      # a hidden panel draws nothing at all
        drawn = [part for part in stage.panels[name].dynamic.family_members_with_points()]
        assert all(part.get_stroke_opacity() == 0 and part.get_fill_opacity() == 0 for part in drawn) or not drawn, name
    stage.panels["two2"].set_presence(1.0)
    stage.refresh()
    assert len(stage.two2.other.points) > 100 and stage.two2.other.get_stroke_opacity() > 0.5


# ------------------------------------------------------------ the pay-off

def test_the_pair_of_screens_paint_what_their_separators_say():
    signal = film()
    simple, line = SimpleSeparator(signal), LineComb(signal)
    panels = kp.pair_panels(signal, simple.rgb, line.rgb, "The simple way", "Comparing each line with the one before")
    stage = staged(panels, tau=3.0 * L)                                      # (every row painted, glow and all)
    left, right = stage.left, stage.right
    assert (left._w, right._w) == (right._w, left._w) and left._w > 700 * left.image.pixel_array.shape[1] / left._w
    z0, z1 = signal.film.zone
    x = np.linspace(z0 + 0.03, z1 - 0.03, 40)

    def tint(screen, row):
        painted = np.array([pixel(screen, xi, row) for xi in x])
        return float(np.abs(painted - painted.mean(axis=1, keepdims=True)).max())

    assert tint(left, 5) > 0.08                                              # false color on the stripes, the simple way
    assert tint(right, 5) < 0.02                                             # and none from the comb
    names = {item.name: item.mobject.original_text for item in stage.lint_items() if item.name.endswith("heading0")}
    assert names == {"left:heading0": "The simple way", "right:heading0": "Comparing each line with the one before"}
    assert qa.lint(stage.lint_items()) == []
    # The line comb's own fault is on the right-hand screen: a patch's top row has only half its color.
    (g0, g1), _ = signal.film.patches(0)
    top, inside = pixel(right, (g0 + g1) / 2, 5), pixel(right, (g0 + g1) / 2, 7)
    assert inside[1] - inside[0] > 1.6 * (top[1] - top[0]) > 0.1


def test_a_screen_that_is_hidden_does_no_work_and_shows_nothing():
    signal = film()
    calls = []

    def paint(times):
        calls.append(1)
        return signal.rgb(times)

    panels = kp.pair_panels(signal, paint, signal.rgb, "One", "Other")
    stage = staged(panels, tau=20.0, hidden=("left",))
    assert calls == [] and stage.left.image.pixel_array[..., 3].max() == 0
    assert all(part.get_stroke_opacity() == 0 and part.get_fill_opacity() == 0
               for part in stage.left.spot.family_members_with_points())
    stage.left.set_presence(1.0)
    stage.refresh()
    assert calls and stage.left.image.pixel_array[..., :3].max() > 100
    stage.left.set_presence(0.0)
    stage.refresh()
    assert stage.left.image.pixel_array[..., 3].max() == 0


def test_the_map_paints_which_way_was_used_at_each_spot_in_the_key_s_colors():
    signal = film(lean=comb.LEAN, path=comb.slide())
    apart = AdaptiveComb(signal)
    panels = {**kp.map_panels(signal, apart), **kp.pair_panels(signal, FrameComb(signal).rgb, apart.rgb, "A", "B")}
    assert set(panels) == {"map", "key", "left", "right"}
    paint = panels["map"].paint
    assert paint(np.array([0.5])).tolist() == [[0.0, 0.0, 0.0]]              # nothing while the dot is off
    t = np.arange(round(signal.repeat * 1168)) / 1168
    t = t[signal.scan.beam_on(t)]
    weights, painted = apart.weights(t), paint(t)
    for way, mostly in (("picture", weights[:, 0] > 0.999), ("lines", weights[:, 1] + weights[:, 2] > 0.999),
                        ("simple", weights[:, 3] > 0.999)):
        assert mostly.mean() > 0.005, way
        assert np.allclose(painted[mostly], unit(kl.WAYS[way]), atol=2e-3), way
    # The key names the three, each beside a patch of its color, under the map.
    stage = staged(panels, tau=3.0 * L, hidden=("left",))
    key = stage.key
    assert stage.map.glass.get_center() == pytest.approx(stage.left.glass.get_center())      # in the left-hand screen's place
    heading = next(item.mobject for item in stage.map.lint_items() if item.name == "map:heading0")
    assert heading.original_text == "Which way it used at each spot"
    assert [words.original_text for words in key.words] == ["the picture before", "the lines above and below", "the simple way"]
    for swatch, words, way in zip(key.swatches, key.words, ("picture", "lines", "simple")):
        assert swatch.get_fill_color().to_hex().upper() == kl.WAYS[way]
        assert swatch.get_right()[0] < words.get_left()[0] and abs(swatch.get_center()[1] - words.get_center()[1]) < 0.08
        assert kl.LEFT.left <= swatch.get_left()[0] and words.get_right()[0] <= kl.LEFT.right
        assert words.get_top()[1] < kl.LEFT.bottom
    assert qa.lint(stage.lint_items()) == []
    still = pixel(stage.map, 0.2, 1)                                         # stripes nothing has crossed: the picture before
    assert np.argmax(still) == 2 and still[2] > 0.25


@pytest.mark.parametrize("speed", [0.5, 30.0])
def test_the_pair_stage_is_lint_clean_while_it_runs(speed):
    signal = film(lean=comb.LEAN, path=comb.slide())
    apart = AdaptiveComb(signal)
    panels = {**kp.map_panels(signal, apart), **kp.pair_panels(signal, FrameComb(signal).rgb, apart.rgb, "A 3D comb",
                                                               "Choosing spot by spot")}
    stage = scene.PanelStage(panels, period=L, clock=0.0, hidden=("left",))
    stage.lines_per_second = speed
    stage.exposure.set_value(scene.exposure_for(speed / 60))
    for tau in np.arange(0.0, 2.0 * L, 1.7):
        stage.seek(float(tau))
        assert qa.lint(stage.lint_items()) == [], tau


# ------------------------------------------------------------- the opening

def test_the_opening_s_screen_is_chapter_1_s_and_its_lamps_follow_the_way_in_use():
    signal = MovingSignal(L, comb.still_film(color.detail(C), ROWS), C)
    simple, line = SimpleSeparator(signal), LineComb(signal)
    switch = kp.Moment()
    assert switch.at == math.inf
    panels = kp.hook_stage(signal, simple, line, switch, "Comb filters", "Analog video from the ground up \u00b7 Appendix B2")
    stage = staged(panels, tau=3.0 * L)
    crt = stage.crt
    assert crt.glass.width == pytest.approx(layout.CRT.width) and crt.x_map is layout.X_AXIS
    lit = lambda key: stage.way.chips[key].lit                               # noqa: E731
    assert lit("simple") and not lit("comb")
    z0, z1 = comb.patch_film(C, ROWS).zone                                   # the stripes of appendix B1's picture
    x = np.linspace(z0 + 0.03, z1 - 0.03, 30)
    tint = lambda: float(np.abs(np.diff(np.array([pixel(crt, xi, 5) for xi in x]), axis=1)).max())     # noqa: E731
    assert tint() > 0.08                                                     # false color, as appendix B1 left it
    switch.at = 3.0 * L + 2.0
    stage.seek(3.0 * L + 1.0)
    assert lit("simple")
    stage.seek(5.0 * L)                                                      # every row painted since: the picture is clean
    assert lit("comb") and not lit("simple") and tint() < 0.02
    assert qa.lint(stage.lint_items()) == []
    titles = [item.mobject.original_text for item in stage.lint_items() if item.name.startswith("video_title")]
    assert titles == ["Comb filters", "Analog video from the ground up \u00b7 Appendix B2"]
