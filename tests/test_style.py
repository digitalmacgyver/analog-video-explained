"""Palette, type and layout grid: the rules that keep the frame readable."""

import itertools

import numpy as np
import pytest

from avlib import layout, style
from avlib.raster import X_OVERSCAN

PX_PER_UNIT = 1080 / 8.0
TEXT_COLOURS = {"text": style.TEXT, "muted": style.MUTED}
TRACE_COLOURS = {"signal": style.SIGNAL, "horizontal": style.HDEF, "vertical": style.VDEF,
                 "field 1": style.FIELD1, "field 2": style.FIELD2}
PANELS = {name: getattr(layout, name) for name in (
    "CRT", "H_GAUGE", "H_HISTORY", "V_GAUGE", "V_HISTORY", "SIGNAL_PLOT", "LINES_CELLS", "STATUS",
    "CAPTION_BAND", "GUTTER")}


# ------------------------------------------------------------------ colour

def test_contrast_ratio_matches_known_values():
    assert style.contrast_ratio("#FFFFFF", "#000000") == pytest.approx(21.0)
    assert style.contrast_ratio("#123456", "#123456") == pytest.approx(1.0)
    assert style.contrast_ratio("#777777", "#FFFFFF") == pytest.approx(4.48, abs=0.01)
    assert style.contrast_ratio("#000000", "#FFFFFF") == style.contrast_ratio("#FFFFFF", "#000000")


@pytest.mark.parametrize("name", TEXT_COLOURS)
def test_text_is_readable_on_the_background(name):
    assert style.contrast_ratio(TEXT_COLOURS[name], style.BG) >= 7.0


@pytest.mark.parametrize("name", TRACE_COLOURS)
def test_traces_stand_out_from_the_background(name):
    assert style.contrast_ratio(TRACE_COLOURS[name], style.BG) >= 4.5


def test_cvd_distance_really_simulates_colour_blindness():
    red, green = "#FF0000", "#00C000"
    assert style.cvd_distance(red, red) == 0.0
    assert style.cvd_distance(red, green) == pytest.approx(style.cvd_distance(green, red))
    normal = style.cvd_distance(red, green, kinds=("normal",))
    assert normal > 100
    assert style.cvd_distance(red, green, kinds=("deutan",)) < normal / 2      # red and green collapse
    assert style.cvd_distance("#000000", "#FFFFFF", kinds=("protan",)) == pytest.approx(100.0, abs=0.5)


@pytest.mark.parametrize("a, b", itertools.combinations(TRACE_COLOURS, 2))
def test_trace_colours_stay_apart_for_colour_blind_viewers(a, b):
    assert style.cvd_distance(TRACE_COLOURS[a], TRACE_COLOURS[b]) >= 15.0


# -------------------------------------------------------------------- type

def test_label_uses_the_house_font_and_size():
    text = style.label("Horizontal", size=24)
    assert text.font == "Noto Sans" == style.FONT
    assert text.font_size == pytest.approx(24)
    assert style.label("H", size=24).height * PX_PER_UNIT == pytest.approx(32, abs=2)    # cap height in pixels


def test_label_refuses_small_text():
    assert style.MIN_FONT == 18
    with pytest.raises(ValueError):
        style.label("too small", size=17)
    assert style.label("H", size=style.MIN_FONT).height * PX_PER_UNIT >= 23.5
    for size in (style.SIZE_TITLE, style.SIZE_HEADING, style.SIZE_LABEL, style.SIZE_CAPTION):
        assert size >= style.MIN_FONT


def test_labels_are_placed_by_baseline():
    plain = style.put(style.label("Hxxx"), 0.0, 1.0)
    hanging = style.put(style.label("Hgjpqy"), 2.0, 1.0)
    rounded = style.put(style.label("Sweep"), 4.0, 1.0)
    assert style.baseline_y(plain) == pytest.approx(1.0, abs=1e-6)
    assert plain[0].get_bottom()[1] == pytest.approx(hanging[0].get_bottom()[1], abs=1e-6)   # the two H's sit level
    assert hanging.get_bottom()[1] < 1.0 - 0.02                                             # descenders hang below
    assert style.baseline_y(rounded) == pytest.approx(1.0, abs=0.01)


def test_put_anchors_left_centre_and_right():
    assert style.put(style.label("Lines"), 1.0, 0.0, anchor="left").get_left()[0] == pytest.approx(1.0)
    assert style.put(style.label("Lines"), 1.0, 0.0, anchor="right").get_right()[0] == pytest.approx(1.0)
    assert style.put(style.label("Lines"), 1.0, 0.0, anchor="center").get_center()[0] == pytest.approx(1.0)
    with pytest.raises(ValueError):
        style.put(style.label("Lines"), 1.0, 0.0, anchor="middle")


# ------------------------------------------------------------------ layout

def test_axis_map_is_linear_and_invertible():
    m = layout.AxisMap(0.0, 1.0, -4.0, 2.0)
    assert m(0.5) == pytest.approx(-1.0)
    assert m.inverse(m(0.3)) == pytest.approx(0.3)
    assert np.allclose(m(np.array([0.0, 1.0, 2.0])), [-4.0, 2.0, 8.0])


@pytest.mark.parametrize("name", PANELS)
def test_panels_are_inside_the_safe_frame(name):
    box = PANELS[name]
    assert box.width > 0 and box.height > 0
    assert -layout.SAFE_X <= box.left and box.right <= layout.SAFE_X
    assert -layout.SAFE_Y <= box.bottom and box.top <= layout.SAFE_Y
    assert layout.SAFE_X == pytest.approx(0.45 * 16 * 8 / 9) and layout.SAFE_Y == pytest.approx(3.6)   # a 5% margin


@pytest.mark.parametrize("a, b", itertools.combinations(PANELS, 2))
def test_panels_do_not_overlap(a, b):
    assert not PANELS[a].overlaps(PANELS[b])


def test_box_overlap_detection():
    a = layout.Box(0, 2, 0, 2)
    assert a.overlaps(layout.Box(1, 3, 1, 3))
    assert not a.overlaps(layout.Box(2, 3, 0, 2))          # touching edges do not count
    assert a.center == (1.0, 1.0) and a.width == 2 and a.height == 2


def test_screen_is_four_by_three():
    assert layout.CRT.width / layout.CRT.height == pytest.approx(4 / 3)
    assert layout.PICTURE.width / layout.PICTURE.height == pytest.approx(4 / 3)
    crt, pic = layout.CRT, layout.PICTURE
    assert crt.left < pic.left and pic.right < crt.right and crt.bottom < pic.bottom and pic.top < crt.top
    assert layout.X_AXIS(X_OVERSCAN) < crt.right - 0.02     # the beam never leaves the glass


def test_panels_that_share_an_axis_share_its_extent():
    assert (layout.H_HISTORY.left, layout.H_HISTORY.right) == (layout.CRT.left, layout.CRT.right)
    assert (layout.H_GAUGE.left, layout.H_GAUGE.right) == (layout.CRT.left, layout.CRT.right)
    assert (layout.V_HISTORY.bottom, layout.V_HISTORY.top) == (layout.CRT.bottom, layout.CRT.top)
    assert (layout.V_GAUGE.bottom, layout.V_GAUGE.top) == (layout.CRT.bottom, layout.CRT.top)
    assert (layout.LINES_CELLS.bottom, layout.LINES_CELLS.top) == (layout.PICTURE.bottom, layout.PICTURE.top)
    assert layout.LINES_CELLS.left == layout.SIGNAL_PLOT.left
    margin = layout.SLOT_A.left - layout.SIGNAL_PLOT.left          # traces keep clear of the frame edges...
    assert margin == pytest.approx(0.10)
    assert layout.LINES_CELLS.right - layout.SLOT_A.right == pytest.approx(margin)   # ...by the same amount in the table
    assert (layout.SIGNAL_PLOT.bottom, layout.SIGNAL_PLOT.top) == (layout.H_HISTORY.bottom, layout.H_HISTORY.top)


def test_signal_plot_is_two_equal_line_slots():
    a, b, plot = layout.SLOT_A, layout.SLOT_B, layout.SIGNAL_PLOT
    assert a.left - plot.left == pytest.approx(plot.right - b.right) and a.right == b.left
    assert a.right == pytest.approx(plot.cx)
    assert a.width == pytest.approx(b.width)
    assert layout.TIME_AXIS(1.0) - layout.TIME_AXIS(0.0) == pytest.approx(a.width)
    assert layout.TIME_AXIS(0.0) == a.left


def test_axes_map_the_picture():
    assert layout.X_AXIS(0.0) == layout.PICTURE.left and layout.X_AXIS(1.0) == pytest.approx(layout.PICTURE.right)
    rows = layout.row_axis(8)
    assert rows(-0.5) == pytest.approx(layout.PICTURE.top) and rows(7.5) == pytest.approx(layout.PICTURE.bottom)
    assert rows(0) > rows(1)                                # row 0 is the top row
    assert layout.IRE_AXIS(100) > layout.IRE_AXIS(0) > layout.IRE_AXIS(-40) > layout.SIGNAL_PLOT.bottom
    assert layout.IRE_AXIS(100) < layout.SIGNAL_PLOT.top


@pytest.mark.parametrize("words", ["odd rows", "even rows", "back to the top", "rows 2, 4, 6, 8", "Horizontal sweep",
                                   "a real television", "Signal in. Two sweeps steering. One dot painting.",
                                   "  two  spaces", "sweep"])
def test_words_sit_on_the_line_they_are_put_on(words):
    text = style.put(style.label(words, size=20), 0.3, 1.0)
    assert len(text.submobjects) == len(words)                     # one glyph per character, spaces included
    flat_footed = [g for ch, g in zip(words, text.submobjects) if ch in "rnmhiklxzwvHITLEFAMNK1"]
    assert flat_footed
    for glyph in flat_footed:                                      # letters with flat feet rest exactly on the line
        assert glyph.get_bottom()[1] == pytest.approx(1.0, abs=0.004), words
