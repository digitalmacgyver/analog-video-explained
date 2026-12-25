"""Appendix B1's panels: the plot with its ripple, the rows and screens that paint in color, the close-up, and their stages."""

import math

import numpy as np
import pytest

from avlib import color, layout, ntsc, qa, scene, style
from avlib import color_layout as cl
from avlib import color_panels as cp
from avlib.color import BARS, FLAT, WHEEL, ColorSignal, SimpleSeparator
from avlib.raster import AE, AS, phase_of_x

C = color.CYCLES


def refresh(panels, tau, exposure=0.0, hidden=()):
    stage = scene.PanelStage(panels, period=1.0, clock=tau, hidden=hidden)
    stage.exposure.set_value(exposure)
    stage.refresh()
    return stage


def middle(i, of=7):
    return float(phase_of_x((i + 0.5) / of))


def pixel(screen, x, row=0):
    """The color (0 to 1) a screen has painted at picture x of a row."""
    pixels = screen.image.pixel_array
    height, width = pixels.shape[:2]
    y = int((row + 0.5) / screen.model.rows * height)
    return pixels[y, int(x * width), :3] / 255.0


# ------------------------------------------------------------------ layout

@pytest.mark.parametrize("boxes", [
    {"plot": cl.PLOT, "row": cl.COLOR_ROW, "mono": cl.MONO_ROW},
    {"plot": cl.PLOT, "row": cl.COLOR_ROW, "close": cl.CLOSE},
    {"sent": cl.SENT, "painted": cl.PAINTED, "wire": cl.WIRE, "bright": cl.BRIGHT, "part": cl.PART},
])
def test_each_stage_s_boxes_are_in_the_frame_and_clear_of_each_other(boxes):
    for name, box in boxes.items():
        assert -layout.SAFE_X - 1e-9 <= box.left < box.right <= layout.SAFE_X + 1e-9, name
        assert layout.CAPTION_BAND.top < box.bottom < box.top <= cl.TOP + 1e-9, name
    names = list(boxes)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            assert not boxes[a].overlaps(boxes[b]), (a, b)


def test_the_rows_sit_on_the_plot_s_own_axis():
    assert cl.ROW_X(0.0) == pytest.approx(cl.LINE_AXIS(AS)) and cl.ROW_X(1.0) == pytest.approx(cl.LINE_AXIS(AE))
    for glass, picture in ((cl.COLOR_ROW, cl.COLOR_PICTURE), (cl.MONO_ROW, cl.MONO_PICTURE)):
        assert glass.contains(picture)
        assert (picture.left, picture.right) == pytest.approx((cl.ROW_X(0.0), cl.ROW_X(1.0)))
    assert cl.SENT.contains(cl.SENT_PICTURE) and cl.PAINTED.contains(cl.PAINTED_PICTURE)
    for picture in (cl.SENT_PICTURE, cl.PAINTED_PICTURE):
        assert picture.width / picture.height == pytest.approx(4 / 3, abs=0.01)
    assert (cl.WIRE.left, cl.WIRE.right) == (cl.BRIGHT.left, cl.BRIGHT.right) == (cl.PART.left, cl.PART.right)
    assert cl.WIRE.height == pytest.approx(cl.BRIGHT.height) == pytest.approx(cl.PART.height)
    assert cl.ire_axis(cl.BRIGHT).scale == pytest.approx(cl.part_axis(cl.PART).scale)         # an IRE is as tall in each
    assert cl.part_axis(cl.PART)(0.0) == pytest.approx(cl.PART.cy)


def test_the_new_colors_stand_out_and_stay_apart_for_color_blind_viewers():
    for new in (cl.COLOR_PART, cl.BRIGHT_PART, cl.OWN_RIPPLE):
        assert style.contrast_ratio(new, style.SURFACE) >= 4.5, new
    # Traces that share a stage: the three of the separation stage, and the two of the close-up.
    together = [(style.SIGNAL, cl.BRIGHT_PART), (style.SIGNAL, cl.COLOR_PART), (cl.BRIGHT_PART, cl.COLOR_PART),
                (style.SIGNAL, cl.OWN_RIPPLE)]
    for a, b in together:
        assert style.cvd_distance(a, b) >= 15.0, (a, b)


# ---------------------------------------------------------- the line stage

def test_the_plot_and_the_rows_share_one_axis_and_the_dot_is_under_the_pen():
    signal = ColorSignal.line(BARS)
    panels = cp.line_stage(signal, below="mono")
    plot, row, mono = panels["plot"], panels["row"], panels["mono"]
    assert plot.time_axis is cl.LINE_AXIS and row.x_map is cl.ROW_X and mono.x_map is cl.ROW_X
    for tau in (3.2, 3.5, 3.97, 4.15, 4.6):
        refresh(panels, tau)
        pen = plot.dot.get_center()[0]
        assert pen == pytest.approx(cl.LINE_AXIS(tau - math.floor(tau)))
        assert row.spot.get_center()[0] == pytest.approx(pen) and mono.spot.get_center()[0] == pytest.approx(pen)
        assert row.beam_lit and mono.beam_lit
    refresh(panels, 4.05)                                         # during the sync pulse the dot is flying back, unlit
    assert not row.beam_lit and row.spot.get_center()[0] > plot.dot.get_center()[0]


def test_the_plot_draws_the_signal_up_to_the_pen_and_the_brightness_under_it():
    signal = ColorSignal.line(BARS)
    panels = cp.line_stage(signal, below="mono")
    plot = panels["plot"]
    tau = 6.0 + middle(5) + 0.25 / C                              # a quarter cycle on from the middle of red
    refresh(panels, tau)
    points = plot.trace.points
    assert points[:, 0].min() == pytest.approx(cl.LINE_AXIS(0.0)) and points[:, 0].max() == pytest.approx(cl.LINE_AXIS(tau - 6.0))
    assert points[-1, 1] == pytest.approx(cl.PLOT_IRE(float(signal.composite(tau))), abs=1e-6)
    assert plot.dot.get_center()[1] == pytest.approx(cl.PLOT_IRE(float(signal.level(tau))))       # the dot rides the brightness
    crest = points[:, 1].max()
    assert crest == pytest.approx(cl.PLOT_IRE(100.0), abs=0.01)   # yellow and cyan reach white, and nothing goes higher
    assert cl.PLOT.bottom < points[:, 1].min() and crest < cl.PLOT.top
    under = plot.under.points
    assert under[:, 1].max() == pytest.approx(cl.PLOT_IRE(76.875), abs=1e-6)       # the white bar: the top of the staircase
    ahead = plot.old_trace.points                                 # what is left of the last sweep, ahead of the pen
    assert ahead[:, 0].min() > cl.LINE_AXIS(tau - 6.0)
    assert plot.window == 1.0 and plot.window_start(tau) == 6.0 and plot.x_of(6.5, tau) == pytest.approx(cl.LINE_AXIS(0.5))


def test_the_plot_can_point_at_the_burst():
    signal = ColorSignal.line(BARS)
    panels = cp.line_stage(signal, below="closeup")
    plot = panels["plot"]
    start, end = signal.burst_span(0.0)
    plot.look_at(start - 0.5 / C, end + 0.5 / C)
    plot.show_look(1.0)
    refresh(panels, 7.4)
    assert plot.look.get_left()[0] == pytest.approx(cl.LINE_AXIS(start - 0.5 / C))
    assert plot.look.get_right()[0] == pytest.approx(cl.LINE_AXIS(end + 0.5 / C))
    assert plot.look.get_stroke_opacity() == pytest.approx(1.0)
    assert any(item.name == "plot:look" for item in plot.lint_items())
    assert qa.lint([item for panel in panels.values() for item in panel.lint_items()]) == []


def test_a_color_row_paints_the_bars_and_a_black_and_white_row_their_brightness():
    signal = ColorSignal.line(BARS)
    panels = cp.line_stage(signal, below="mono")
    refresh(panels, 5.999)                                        # the dot has just crossed the whole row
    sent = [(0.75, 0.75, 0.75), (0.75, 0.75, 0), (0, 0.75, 0.75), (0, 0.75, 0), (0.75, 0, 0.75), (0.75, 0, 0), (0, 0, 0.75)]
    fresh = lambda x: math.exp(-(5.999 - (5.0 + float(phase_of_x(x)))) / signal.scan.persistence)      # noqa: E731
    for i, rgb in enumerate(sent):
        x = (i + 0.5) / 7
        glass = np.array([2, 3, 4]) / 255
        want = glass + (1.0 - glass) * np.array(rgb) * fresh(x)
        assert pixel(panels["row"], x) == pytest.approx(want, abs=0.012), i
        gray = (float(signal.level(5.0 + phase_of_x(x))) - 7.5) / 92.5
        assert pixel(panels["mono"], x) == pytest.approx(glass + (1.0 - glass) * gray * fresh(x), abs=0.012), i
    mono = panels["mono"].image.pixel_array[..., :3].astype(int)
    assert np.abs(mono[..., 0] - mono[..., 1]).max() <= 2 and np.abs(mono[..., 1] - mono[..., 2]).max() <= 2      # no color in it


def test_each_bar_s_name_is_centered_under_its_bar():
    panels = cp.line_stage(ColorSignal.line(BARS), below="mono")
    names = panels["names"]
    assert [text.original_text for text in names.labels] == ["white", "yellow", "cyan", "green", "magenta", "red", "blue"]
    for i, text in enumerate(names.labels):
        assert text.get_center()[0] == pytest.approx(cl.ROW_X((i + 0.5) / 7))
        assert style.baseline_y(text) == pytest.approx(cl.NAMES_Y)
        assert text.font_size >= style.MIN_FONT - 0.01


def test_the_close_up_puts_the_crest_under_the_color_it_means():
    signal = ColorSignal.line(BARS)
    panels = cp.line_stage(signal, below="closeup")
    close = panels["closeup"]
    assert close.axis(0.0) < close.axis(1.0) and cl.CLOSE.left < close.axis(0.0) and close.axis(1.0) < cl.CLOSE.right
    names = {text.original_text: text for text in close.names}
    for i, name in enumerate(["yellow", "cyan", "green", "magenta", "red", "blue"], start=1):
        tau = 3.0 + middle(i)
        refresh(panels, tau)
        late = float(color.late_of(signal.ripple(tau)[1]))
        assert close.marker_x == pytest.approx(close.axis(late))
        assert names[name].get_center()[0] == pytest.approx(close.axis(late))       # the name sits over that place on the band
        assert close.shown == pytest.approx(1.0)
        rgb = np.array(close.band_color(late))                    # and the band there is that color, in a gentler strength
        bar = np.array(color.decode(*color.encode(BARS_RGB[name])))
        assert np.argmax(rgb) == np.argmax(bar) or np.argmin(rgb) == np.argmin(bar)
    start, end = signal.burst_span(3.0)
    refresh(panels, (start + end) / 2)                            # during the burst: in step with the television's own
    assert close.marker_x == pytest.approx(close.axis(0.0)) and close.shown == pytest.approx(1.0)
    arriving, own = close.arriving.points, close.own.points
    assert np.allclose(arriving[:, 1], np.interp(arriving[:, 0], own[:, 0], own[:, 1]), atol=0.01)
    refresh(panels, 3.0 + middle(0))                              # white: no ripple, so no crest to point at
    assert close.shown == 0.0
    assert np.ptp(close.arriving.points[:, 1]) == pytest.approx(0.0, abs=1e-9)


BARS_RGB = {"yellow": (0.75, 0.75, 0), "cyan": (0, 0.75, 0.75), "green": (0, 0.75, 0), "magenta": (0.75, 0, 0.75),
            "red": (0.75, 0, 0), "blue": (0, 0, 0.75)}


def test_on_the_wheel_picture_the_crest_slides_steadily_along_the_band():
    signal = ColorSignal.line(WHEEL)
    panels = cp.line_stage(signal, below="closeup", names=False)
    close = panels["closeup"]
    xs = []
    for x in np.linspace(0.02, 0.98, 25):
        refresh(panels, 2.0 + float(phase_of_x(x)))
        xs.append(close.marker_x)
        assert close.marker_x == pytest.approx(close.axis(x), abs=1e-6)             # as far along the band as along the line
    assert np.all(np.diff(xs) > 0)
    assert "names" not in panels


@pytest.mark.parametrize("below, picture", [("mono", BARS), ("mono", color.STRENGTH), ("closeup", WHEEL), ("closeup", BARS),
                                            ("closeup", FLAT)])
def test_the_line_stage_is_lint_clean_while_it_runs(below, picture):
    signal = ColorSignal.line(picture)
    panels = cp.line_stage(signal, below=below)
    for tau in (0.0, 2.05, 2.11, 2.5, 2.97, 3.4):
        stage = refresh(panels, tau)
        assert qa.lint(stage.lint_items()) == [], tau


# ---------------------------------------------------- the separation stage

def separation(lines=9):
    signal = ColorSignal.raster(lines, color.detail(C))
    return signal, SimpleSeparator(signal)


def test_the_three_plots_share_one_axis():
    signal, apart = separation()
    panels = cp.separation_stage(signal, apart)
    assert panels["wire"].time_axis is cl.SEP_AXIS and panels["bright"].time_axis is cl.SEP_AXIS
    assert panels["part"].time_axis is cl.SEP_AXIS
    assert panels["wire"].color == style.SIGNAL and panels["bright"].color == cl.BRIGHT_PART
    assert panels["part"].color == cl.COLOR_PART
    tau = 3.6
    refresh(panels, tau, hidden=("big",))
    pens = [panels[name].dot.get_center()[0] for name in ("wire", "bright", "part")]
    assert pens == pytest.approx([cl.SEP_AXIS(0.6)] * 3)
    assert panels["bright"].dot.get_center()[1] == pytest.approx(cl.ire_axis(cl.BRIGHT)(float(apart.brightness(tau))))
    assert panels["part"].dot.get_center()[1] == pytest.approx(cl.PART.cy)          # the color part's dot keeps to the middle


def test_the_two_screens_paint_what_was_sent_and_what_the_television_made_of_it():
    signal, apart = separation()
    panels = cp.separation_stage(signal, apart)
    refresh(panels, 3.0 * 18 + 8.99, exposure=0.0, hidden=("big",))
    sent, painted = panels["sent"], panels["painted"]
    assert sent.image.pixel_array.shape == painted.image.pixel_array.shape
    (s0, s1, _), (g0, g1, _), (m0, m1, _) = signal.picture_at(0.0).names
    row = 5
    # Flat color comes back as it was sent.
    for x in ((g0 + g1) / 2, (m0 + m1) / 2, 0.5):
        assert pixel(painted, x, row) == pytest.approx(pixel(sent, x, row), abs=0.02)
    # The stripes were sent with no color in them, and are painted with some.
    xs = np.linspace(s0 + 0.2 * (s1 - s0), s1 - 0.2 * (s1 - s0), 40)
    spread = lambda screen: max(np.ptp(pixel(screen, x, row)) for x in xs)          # noqa: E731
    assert spread(sent) < 0.02 and spread(painted) > 0.15
    left, top = painted.image.get_left()[0], painted.image.get_top()[1]
    assert (left, top) == pytest.approx((cl.PAINTED_PICTURE.left, cl.PAINTED_PICTURE.top))
    x, y = sent.spot.get_center()[:2]
    assert painted.spot.get_center()[0] == pytest.approx(x)                         # the two dots keep step
    assert y - painted.spot.get_center()[1] == pytest.approx(cl.SENT_PICTURE.cy - cl.PAINTED_PICTURE.cy)


@pytest.mark.parametrize("lines", [5, 9, 13])
def test_the_separation_stage_is_lint_clean_while_it_runs(lines):
    signal, apart = separation(lines)
    panels = cp.separation_stage(signal, apart)
    for tau, exposure in ((0.0, 0.0), (1.3, 0.0), (lines / 2 + 0.7, 0.0), (lines + 2.5, 0.0), (40.2, 0.75)):
        stage = refresh(panels, tau, exposure, hidden=("big",))
        assert qa.lint(stage.lint_items()) == [], tau
    stage = refresh(cp.separation_stage(signal, apart), 40.2, 0.75, hidden=("wire", "bright", "part"))
    assert qa.lint(stage.lint_items()) == []                      # at speed the large screen takes the plots' place


def test_the_large_screen_paints_what_the_small_one_does():
    signal, apart = separation()
    panels = cp.separation_stage(signal, apart)
    refresh(panels, 62.4, exposure=0.75, hidden=("wire", "bright", "part"))
    big, small = panels["big"], panels["painted"]
    assert cl.BIG.contains(cl.BIG_PICTURE) and cl.BIG_PICTURE.width / cl.BIG_PICTURE.height == pytest.approx(4 / 3, abs=0.01)
    assert not cl.BIG.overlaps(cl.SENT) and not cl.BIG.overlaps(cl.PAINTED) and cl.BIG.right <= layout.SAFE_X
    assert big.paint == small.paint == apart.rgb
    for x in (0.1, 0.2, 0.3, 0.5, 0.65, 0.85):
        assert pixel(big, x, 5) == pytest.approx(pixel(small, x, 5), abs=0.06)


# ------------------------------------------------------------- the opening

def test_the_opening_s_screen_is_chapter_1_s_and_its_lamps_follow_the_color():
    signal = ColorSignal.raster(9, BARS)
    signal.fade_in(100.0, over=50.0)
    panels = cp.hook_stage(signal, "Color and brightness on one wire", "Analog video from the ground up \u00b7 Appendix B1")
    screen, lamps = panels["crt"], panels["carries"]
    assert screen.image.get_left()[0] == pytest.approx(layout.PICTURE.left)
    assert screen.image.get_top()[1] == pytest.approx(layout.PICTURE.top)
    stage = refresh(panels, 90.0, exposure=9.0)
    assert [key for key, chip in lamps.chips.items() if chip.lit] == ["bright"]
    gray = screen.image.pixel_array[..., :3].astype(int)
    assert np.abs(gray[..., 0] - gray[..., 2]).max() <= 2                           # before the color comes in: gray bars
    assert qa.lint(stage.lint_items()) == []
    stage = refresh(panels, 200.0, exposure=9.0)
    assert [key for key, chip in lamps.chips.items() if chip.lit] == ["color"]
    assert np.ptp(pixel(screen, 1.5 / 7, row=3)) > 0.5                              # afterwards: a yellow bar is yellow
    assert qa.lint(stage.lint_items()) == []
