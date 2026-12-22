"""Chapter 3's panels: the shelf of waiting lines, the store gauge, the small screen, and the stage they share."""

import math

import numpy as np
import pytest

from avlib import layout, ntsc, qa, style
from avlib import tape_layout as tl
from avlib import tape_panels as tp
from avlib import tbc_layout as bl
from avlib import tbc_panels as bp
from avlib.crt import CRTScreen
from avlib.raster import POST, LineLoop, MiniRaster
from avlib.tape import Deck, OffTape, SteadyTV
from avlib.tbc import Store

F = 4.5
SMALL = [(0.08, 4.5 / 1.0002, 0.4), (0.04, 4.5 / 2.0003, 1.3)]


def store_of(room=1.0, slip=None):
    deck = Deck(F, lead=room / 2)
    deck.wobble(-50.0, SMALL, ramp=1.0)
    if slip:
        deck.fall_behind(*slip)
    return Store(deck, room)


def stage(store):
    """The three panels on one time axis: signal in, the shelf, signal out."""
    recording = LineLoop(picture=POST)
    plot_in = bp.signal_in(store, recording)
    plot_out = bp.signal_out(store, recording)
    return plot_in, bp.Shelf(store, plot_in), plot_out


def sync_edge_xs(plot, tau):
    """Scene x of every drop to sync level the plot has drawn in its present sweep."""
    t0 = plot.window_start(tau)
    times, values = plot.model.waveform_vertices(t0, tau)
    return [float(plot.time_axis(t - t0)) for t, a, b in zip(times[1:], values[:-1], values[1:])
            if a == ntsc.IRE_BLANK and b == ntsc.IRE_SYNC]


# ------------------------------------------------------------------ layout

def test_the_store_stage_s_boxes_are_in_the_frame_and_clear_of_each_other():
    boxes = {"glass": bl.GLASS, "gauge": bl.GAUGE, "in": bl.IN, "shelf": bl.SHELF, "out": bl.OUT}
    for name, box in boxes.items():
        assert -layout.SAFE_X - 1e-9 <= box.left < box.right <= layout.SAFE_X + 1e-9, name
        assert layout.CAPTION_BAND.top < box.bottom < box.top <= tl.TOP + 1e-9, name
    names = list(boxes)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            assert not boxes[a].overlaps(boxes[b]), (a, b)
    assert bl.GLASS.contains(bl.PICTURE)
    assert bl.PICTURE.width / bl.PICTURE.height == pytest.approx(4 / 3, abs=0.01)
    assert (bl.IN.left, bl.IN.right) == (bl.SHELF.left, bl.SHELF.right) == (bl.OUT.left, bl.OUT.right)
    assert bl.IN.height == pytest.approx(bl.OUT.height)


def test_signal_in_shelf_and_signal_out_share_one_axis():
    plot_in, shelf, plot_out = stage(store_of())
    assert plot_in.time_axis is bl.AXIS and plot_out.time_axis is bl.AXIS and shelf.axis is bl.AXIS
    assert plot_in.window == plot_out.window == bl.LINES


# ------------------------------------------------------------------- shelf

def test_each_bar_runs_from_its_line_s_sync_edge_coming_in_to_its_sync_edge_going_out():
    store = store_of()
    plot_in, shelf, plot_out = stage(store)
    tau = 14.9                                                  # near the end of a sweep: three lines have come and gone
    shelf.refresh(tau)
    bars = shelf.bars(tau)
    assert [line for line, *_ in bars] == [13, 14, 15]
    came, went = sync_edge_xs(plot_in, tau), sync_edge_xs(plot_out, tau)
    assert len(came) == 3 and len(went) == 2                     # line 15 is still waiting for its beat
    for (line, row, x0, x1), x_in in zip(bars, came):
        assert x0 == pytest.approx(x_in, abs=1e-6)               # it starts waiting the moment its sync pulse arrives
        assert x0 == pytest.approx(bl.AXIS(float(store.arrives(line)) - 12.0), abs=1e-6)
    for (line, row, x0, x1), x_out in zip(bars, went):
        assert x1 == pytest.approx(x_out, abs=1e-6)              # and stops when it is sent on...
        assert x1 == pytest.approx(bl.AXIS(line - 12.0), abs=1e-6)       # ...which is on the beat
    assert bars[2][3] == pytest.approx(bl.AXIS(tau - 12.0))      # a line still waiting has a bar that reaches to now
    lengths = [x1 - x0 for _, _, x0, x1 in bars[:2]]
    assert abs(lengths[0] - lengths[1]) > 0.05                   # early lines wait longer than late ones: the bars differ


def test_a_bar_grows_while_its_line_waits_and_then_stays():
    store = store_of()
    _, shelf, _ = stage(store)
    arrives = float(store.arrives(14.0))
    assert not [b for b in shelf.bars(arrives - 0.02) if b[0] == 14]
    widths = []
    for tau in (arrives + 0.1, arrives + 0.3, 14.0, 14.6):
        (bar,) = [b for b in shelf.bars(tau) if b[0] == 14]
        widths.append(bar[3] - bar[2])
    assert widths[0] < widths[1] < widths[2] == pytest.approx(widths[3])


def test_bars_on_one_row_never_overlap_and_a_bigger_store_has_more_rows():
    small, big = stage(store_of(1.0))[1], stage(store_of(3.0))[1]
    assert small.rows == 1 and big.rows == 2
    for shelf in (small, big):
        for tau in np.arange(12.05, 24.0, 0.35):
            by_row = {}
            for line, row, x0, x1 in shelf.bars(float(tau)):
                assert bl.AXIS(0.0) - 1e-9 <= x0 <= x1 <= bl.AXIS(bl.LINES) + 1e-9
                by_row.setdefault(row, []).append((x0, x1))
            for spans in by_row.values():
                spans.sort()
                assert all(a[1] <= b[0] + 1e-9 for a, b in zip(spans, spans[1:]))
    longest = max(x1 - x0 for tau in np.arange(12.05, 24.0, 0.35) for _, _, x0, x1 in big.bars(float(tau)))
    assert longest > 1.2 * bl.AXIS.scale                         # lines wait about a line and a half in the bigger store


def test_when_the_store_runs_dry_the_bar_shrinks_to_nothing_and_the_line_leaves_late():
    store = store_of(1.0, slip=(10.0, 0.8, 12.0))
    plot_in, shelf, plot_out = stage(store)
    tau = 17.9
    bars = {line: (x0, x1) for line, _, x0, x1 in shelf.bars(tau)}
    x0, x1 = bars[16]
    assert bool(store.dry(16.0)) and x1 - x0 == pytest.approx(0.0, abs=1e-6)
    late = float(store.time_of(16.0)) - 16.0
    assert late > 0.1 and late == pytest.approx(float(store.lag(16.0 + late)))
    assert x0 == pytest.approx(bl.AXIS(16.0 + late - 15.0))      # it arrived, and left, that long after its beat
    assert any(abs(x - x0) < 1e-6 for x in sync_edge_xs(plot_out, tau))
    shelf.refresh(tau)
    assert qa.lint(shelf.lint_items()) == []


# ------------------------------------------------------- gauge and screen

def test_the_gauge_shows_how_full_the_store_is():
    store = store_of(1.0, slip=(10.0, 0.8, 12.0))
    gauge = bp.store_gauge(store)
    assert set(gauge.words) == {"empty", "full"}
    assert gauge.words["empty"].get_center()[0] < gauge.words["full"].get_center()[0]
    for tau in (5.0, 13.0, 16.0, 25.0):
        gauge.refresh(tau)
        assert gauge.marker.get_center()[0] == pytest.approx(gauge.axis(float(store.waiting(tau))))
    gauge.refresh(16.0)
    assert gauge.marker.get_center()[0] == pytest.approx(gauge.axis(0.0))        # dry
    assert bl.GAUGE.left < gauge.axis(0.0) < gauge.axis(store.room) < bl.GAUGE.right
    assert qa.lint(gauge.lint_items()) == []


def test_the_small_screen_paints_inside_its_own_box():
    raster = MiniRaster(9, picture=POST, afterglow=0.3)
    tv = SteadyTV(raster, store_of(), recording=LineLoop(picture=POST))
    screen = bp.small_screen(tv)
    screen.refresh(40.3)
    image = screen.image
    assert image.get_left()[0] == pytest.approx(bl.PICTURE.left) and image.get_right()[0] == pytest.approx(bl.PICTURE.right)
    assert image.get_top()[1] == pytest.approx(bl.PICTURE.top) and image.get_bottom()[1] == pytest.approx(bl.PICTURE.bottom)
    x, y = screen.spot.get_center()[:2]
    assert x == pytest.approx(float(bl.X_AXIS(float(raster.beam_x(40.3)))))
    assert y == pytest.approx(float(bl.row_axis(raster.rows)(float(raster.beam_y(40.3)))))
    assert bl.PICTURE.left - 0.2 < x < bl.PICTURE.right + 0.2 and bl.PICTURE.bottom < y < bl.PICTURE.top
    assert qa.lint(screen.lint_items()) == []
    big = CRTScreen(tv, layout.X_AXIS, layout.row_axis(tv.rows), -math.inf)      # chapter 1's screen is where it was
    assert big.image.get_left()[0] == pytest.approx(layout.PICTURE.left)


# ------------------------------------------------------------- the plots

def test_the_signal_sent_on_is_drawn_in_its_own_color_with_the_beat_marked():
    plot_in, _, plot_out = stage(store_of())
    assert plot_out.color == style.STEADY and plot_in.color == style.SIGNAL
    assert plot_out.beat_marks is not None and plot_in.beat_marks is None        # one beat on the stage: the corrector's
    assert plot_in.ghost is not None and plot_out.ghost is not None
    plot_out.refresh(14.5)
    assert str(plot_out.trace.get_stroke_color()).upper() == style.STEADY.upper()


def test_the_new_color_stands_out_and_stays_apart_for_color_blind_viewers():
    assert style.contrast_ratio(style.STEADY, style.SURFACE) >= 4.5
    for other in (style.SIGNAL, style.HDEF, style.VDEF, style.FIELD1, style.FIELD2, style.TEXT, style.MUTED, bp.BAR):
        assert style.cvd_distance(style.STEADY, other) >= 15.0, other      # the palette's own standard for traces


# ------------------------------------------------------------- the stage

@pytest.mark.parametrize("room, slip", [(1.0, None), (1.0, (10.0, 0.8, 12.0)), (3.0, (10.0, 0.8, 12.0)), (2.0, None)])
def test_the_store_stage_is_lint_clean_while_it_runs(room, slip):
    store = store_of(room, slip)
    plot_in, shelf, plot_out = stage(store)
    tv = SteadyTV(MiniRaster(9, picture=POST, afterglow=0.3), store, recording=LineLoop(picture=POST))
    panels = [plot_in, shelf, plot_out, bp.store_gauge(store), bp.small_screen(tv)]
    for tau in (11.9, 12.0, 13.4, 16.0, 17.75, 21.0):
        for panel in panels:
            panel.refresh(tau)
        assert qa.lint([item for panel in panels for item in panel.lint_items()]) == [], tau


def test_the_path_lamps_say_which_way_the_signal_is_going():
    column = bp.path_column(lambda tau: tau >= 20.0)
    for tau, lit in ((5.0, "straight"), (25.0, "corrected")):
        column.refresh(tau)
        assert [key for key, chip in column.chips.items() if chip.lit] == [lit]
    assert qa.lint(column.lint_items()) == []


def test_a_second_television_stands_beside_the_first_as_its_mirror_image():
    # The ending compares two televisions: the one fed through the corrector, and one fed straight from the tape.
    assert bl.BESIDE.width == pytest.approx(layout.CRT.width) and bl.BESIDE.height == pytest.approx(layout.CRT.height)
    assert bl.BESIDE.top == layout.CRT.top and bl.BESIDE.bottom == layout.CRT.bottom
    assert bl.BESIDE.left == pytest.approx(-layout.CRT.right) and bl.BESIDE.right < layout.SAFE_X
    raster = MiniRaster(9, picture=POST, afterglow=0.3)
    tv = SteadyTV(raster, Deck(4.5))
    first = CRTScreen(tv, layout.X_AXIS, layout.row_axis(tv.rows), -math.inf)
    second = bp.beside_screen(tv)
    assert second.name != first.name                                            # the lint tells panels apart by name
    second.refresh(40.3)
    image = second.image
    assert image.get_width() == pytest.approx(layout.PICTURE.width) and image.get_height() == pytest.approx(layout.PICTURE.height)
    assert image.get_center()[0] == pytest.approx(-layout.PICTURE.cx) and image.get_center()[1] == pytest.approx(layout.PICTURE.cy)
    first.refresh(40.3)                                                         # the same moment: the two dots are level,
    (x1, y1), (x2, y2) = first.spot.get_center()[:2], second.spot.get_center()[:2]
    assert y2 == pytest.approx(y1) and x2 - x1 == pytest.approx(bl.BESIDE.left - layout.CRT.left)     # and a screen apart
    words = {item.name: item.mobject.original_text for item in second.lint_items() if item.kind == "text"}
    assert words == {f"{second.name}:heading0": "Through the corrector", f"{second.name}:heading1": "Straight from the tape"}
    heads = {item.name: item.mobject for item in second.lint_items() if item.kind == "text"}
    assert heads[f"{second.name}:heading0"].get_left()[0] == pytest.approx(layout.CRT.left, abs=0.02)
    assert heads[f"{second.name}:heading1"].get_left()[0] == pytest.approx(bl.BESIDE.left, abs=0.02)
    assert heads[f"{second.name}:heading0"].get_bottom()[1] > layout.CRT.top
    assert qa.lint([*first.lint_items(), *second.lint_items()]) == []


def test_the_strip_of_bars_is_headed_by_what_a_bar_measures():
    # A bar runs from a line's arrival to the moment its start is sent on: how long it waits, not how much is in the store.
    _, shelf, _ = stage(store_of())
    words = {item.name: item.mobject.original_text for item in shelf.lint_items() if item.kind == "text"}
    assert words == {"shelf:heading0": "How long each line waits"}


def test_a_gap_is_drawn_as_noise_coming_in_and_going_out_and_as_a_band_once_it_is_patched():
    deck = Deck(F, lead=1.5)
    deck.lose(10.45, 10.75, every=3.0)
    store = Store(deck, 3.0)
    store.mend(15.0)
    recording = LineLoop(picture=POST)
    plot_in, plot_out = bp.signal_in(store, recording), bp.signal_out(store, recording)
    span = lambda mob: (float(mob.get_left()[0]), float(mob.get_right()[0]))       # noqa: E731
    for plot in (plot_in, plot_out):
        plot.refresh(11.9)                                      # this sweep began at 9: the gap is sent on as it came
    assert span(plot_in.noise_cover) == pytest.approx((bl.AXIS(0.0), bl.AXIS(0.25)))        # read a line and a half early
    assert span(plot_out.noise_cover) == pytest.approx((bl.AXIS(1.45), bl.AXIS(1.75)))
    assert len(plot_out.patches.points) == 0 and len(plot_in.patches.points) == 0
    for plot in (plot_in, plot_out):
        plot.refresh(17.9)                                      # this sweep began at 15, when the mending did
    assert span(plot_in.noise_cover) == pytest.approx((bl.AXIS(0.0), bl.AXIS(0.25)))        # off the tape it is lost as ever
    assert len(plot_out.noise_cover.points) == 0
    assert span(plot_out.patches) == pytest.approx((bl.AXIS(1.45), bl.AXIS(1.75)))
    assert plot_out.patches.get_fill_opacity() > 0.1 and plot_out.patches.get_top()[1] < bl.OUT.top
    plot_out.refresh(16.5)                                      # the band grows with the trace
    assert span(plot_out.patches) == pytest.approx((bl.AXIS(1.45), bl.AXIS(1.5)))
    assert qa.lint([*plot_in.lint_items(), *plot_out.lint_items()]) == []
