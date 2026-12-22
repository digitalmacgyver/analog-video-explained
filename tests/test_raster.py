"""The miniature raster: every panel reads this model, so its timing must be exact."""

import numpy as np
import pytest

from avlib import ntsc
from avlib.raster import X_OVERSCAN, FieldLoop, LineLoop, MiniRaster

SIZES = (5, 9, 13)
FRONT_PORCH = 1.0 - ntsc.ACTIVE_END
EPS = 1e-9


def x_of_phase(phase):
    return (phase - ntsc.ACTIVE_START) / (ntsc.ACTIVE_END - ntsc.ACTIVE_START)


@pytest.fixture(params=SIZES)
def m(request):
    return MiniRaster(request.param)


# ---------------------------------------------------------------- structure

def test_rejects_bad_line_counts():
    for bad in (8, 3, 1, 0, -5, 10):
        with pytest.raises(ValueError):
            MiniRaster(bad)


def test_frame_and_field_lengths(m):
    assert m.period == m.lines
    assert m.field_len == m.lines / 2
    assert m.rows == m.lines - 1
    assert m.field(np.array([0.0, m.field_len - EPS])).tolist() == [1, 1]
    assert m.field(np.array([m.field_len, m.lines - EPS])).tolist() == [2, 2]


def test_nine_line_row_order():
    spans = MiniRaster(9).row_spans()
    assert [s.row for s in spans] == [1, 3, 5, 7, 0, 2, 4, 6]
    assert [s.field for s in spans] == [1, 1, 1, 1, 2, 2, 2, 2]
    assert [round(s.slot0) for s in spans] == [1, 2, 3, 4, 5, 6, 7, 8]


def test_every_row_is_painted_exactly_once_per_frame(m):
    rows = sorted(s.row for s in m.row_spans())
    assert rows == list(range(m.rows))


def test_fields_interleave(m):
    spans = m.row_spans()
    f1 = sorted(s.row for s in spans if s.field == 1)
    f2 = sorted(s.row for s in spans if s.field == 2)
    assert f1 == list(range(1, m.rows, 2))
    assert f2 == list(range(0, m.rows, 2))
    # within a field, rows are painted top to bottom
    for field in (1, 2):
        order = [s.row for s in spans if s.field == field]
        assert order == sorted(order)


def test_half_lines(m):
    spans = {s.row: s for s in m.row_spans()}
    bottom, top = spans[m.rows - 1], spans[0]
    # field 1 ends on a half line at the bottom: left part, stopping a front porch before mid-line
    assert bottom.field == 1 and bottom.x0 == 0.0
    assert bottom.t1 - bottom.slot0 == pytest.approx(0.5 - FRONT_PORCH)
    assert bottom.x1 == pytest.approx(x_of_phase(0.5 - FRONT_PORCH))
    assert bottom.t1 + FRONT_PORCH == pytest.approx(m.field_len)
    # field 2 begins with a half line at the top: right part, starting exactly at mid-line
    assert top.field == 2 and top.x1 == 1.0
    assert top.t0 - top.slot0 == pytest.approx(0.5)
    assert top.x0 == pytest.approx(x_of_phase(0.5))
    # every other row is a full line
    for row in range(1, m.rows - 1):
        assert (spans[row].x0, spans[row].x1) == (0.0, 1.0)


# ------------------------------------------------------------------- signal

@pytest.mark.parametrize("lines", (5, 7, 9, 13, 21, 63))
def test_every_line_of_every_kind_begins_with_a_sync_edge_where_the_dot_turns_back(lines):
    model = MiniRaster(lines)
    for k in range(2 * lines + 1):          # two whole pictures: full lines, both half lines, both vertical syncs
        assert model.level(k) == ntsc.IRE_SYNC, k                    # the falling edge sits exactly on the line boundary
        assert model.level(k - EPS) == ntsc.IRE_BLANK, k             # and it falls from blanking level
        assert model.beam_x(k) == pytest.approx(X_OVERSCAN), k       # the dot is as far right as it ever gets
        assert model.beam_x(k + 1e-3) < model.beam_x(k), k           # and from here it heads back



def test_picture_line_levels(m):
    for s in m.row_spans():
        if s.x0 != 0.0 or s.x1 != 1.0:
            continue
        t = s.slot0
        assert m.level(t) == ntsc.IRE_SYNC                       # right-continuous at the sync edge
        assert m.level(t + ntsc.SYNC_END - EPS) == ntsc.IRE_SYNC
        assert m.level(t + ntsc.SYNC_END + EPS) == ntsc.IRE_BLANK
        assert m.level(t + ntsc.ACTIVE_START - EPS) == ntsc.IRE_BLANK
        assert m.level(t + ntsc.ACTIVE_START + EPS) == pytest.approx(ntsc.IRE_BLACK)
        assert m.level(t + ntsc.ACTIVE_END - EPS) == pytest.approx(ntsc.IRE_WHITE, abs=1e-5)
        assert m.level(t + ntsc.ACTIVE_END + EPS) == ntsc.IRE_BLANK
        mid = (ntsc.ACTIVE_START + ntsc.ACTIVE_END) / 2
        assert m.level(t + mid) == pytest.approx((ntsc.IRE_BLACK + ntsc.IRE_WHITE) / 2)


def test_burst_is_on_the_back_porch_of_picture_lines_only(m):
    for s in m.row_spans():
        on_this_line = s.t0 - s.slot0 < 0.5           # field 2's half line starts after the burst position
        inside = s.slot0 + (ntsc.BURST_START + ntsc.BURST_END) / 2
        assert (m.burst_amp(inside) == ntsc.IRE_BURST_PEAK) == on_this_line
    t = np.linspace(0, m.period, 4001, endpoint=False)
    assert not np.any(m.burst_amp(t)[m.in_vsync(t)])
    assert set(np.unique(m.burst_amp(t))) == {0.0, ntsc.IRE_BURST_PEAK}
    assert np.max(np.abs(m.cvbs(t) - m.level(t))) <= ntsc.IRE_BURST_PEAK + EPS


def test_vertical_sync_shape(m):
    for start in (0.0, m.field_len):
        t = start + np.linspace(0, 1, 2001, endpoint=False)
        assert np.all(m.in_vsync(t))
        assert set(np.unique(m.level(t))) == {ntsc.IRE_SYNC, ntsc.IRE_BLANK}
        for half in (0.0, 0.5):                       # two broad pulses, each ending in a serration
            assert m.level(start + half) == ntsc.IRE_SYNC
            assert m.level(start + half + 0.5 - ntsc.SERRATION - EPS) == ntsc.IRE_SYNC
            assert m.level(start + half + 0.5 - ntsc.SERRATION + EPS) == ntsc.IRE_BLANK
            assert m.level(start + half + 0.5 - EPS) == ntsc.IRE_BLANK
    t = np.linspace(0, m.period, 4001, endpoint=False)
    assert m.in_vsync(t).sum() == pytest.approx(2 / m.period * t.size, abs=2)


def test_waveform_vertices_reproduce_level(m):
    rng = np.random.default_rng(1)
    t0, t1 = 0.37, 2.6 * m.period
    vt, vv = m.waveform_vertices(t0, t1)
    assert vt[0] == pytest.approx(t0) and vt[-1] == pytest.approx(t1)
    assert np.all(np.diff(vt) >= 0)
    probe = rng.uniform(t0, t1, 2000)
    # keep away from the vertical edges, where a polyline and a step function cannot agree
    edges = vt[:-1][np.diff(vt) == 0]
    probe = probe[np.min(np.abs(probe[:, None] - edges[None, :]), axis=1) > 1e-6]
    assert np.allclose(np.interp(probe, vt, vv), m.level(probe), atol=1e-6)


def test_burst_spans_match_burst_amp(m):
    spans = m.burst_spans(0.0, m.period)
    assert len(spans) == m.lines - 2                  # none on field 1's sync line, none on the line field 2's sync ends in
    for a, b in spans:
        assert b - a == pytest.approx(9 / 227.5)
        assert m.burst_amp((a + b) / 2) == ntsc.IRE_BURST_PEAK


# --------------------------------------------------------------------- beam

def test_horizontal_sweep_never_stops(m):
    k = np.arange(0, 2 * m.lines, dtype=float)        # every sync edge, vertical sync included
    assert np.allclose(m.beam_x(k), X_OVERSCAN)       # flyback starts exactly here...
    assert np.all(m.beam_x(k + 1e-4) < X_OVERSCAN)    # ...and has begun a moment later
    assert np.allclose(m.beam_x(k - EPS), X_OVERSCAN, atol=1e-6)
    assert np.allclose(m.beam_x(k + ntsc.ACTIVE_START), 0.0, atol=1e-12)
    assert np.allclose(m.beam_x(k + ntsc.ACTIVE_END), 1.0)
    assert X_OVERSCAN == pytest.approx(1.02838, abs=1e-5)


def test_sweep_is_monotonic_within_trace_and_flyback(m):
    t = np.linspace(ntsc.ACTIVE_START, 1.0, 500, endpoint=False)
    assert np.all(np.diff(m.beam_x(3 + t)) > 0)
    t = np.linspace(0.0, ntsc.ACTIVE_START, 200)
    assert np.all(np.diff(m.beam_x(3 + t)) < 0)


def test_beam_is_on_only_while_painting(m):
    t = np.linspace(0, m.period, 9001, endpoint=False)
    on = m.beam_on(t)
    assert not np.any(on[m.in_vsync(t)])
    phase = t % 1.0
    assert not np.any(on[(phase < ntsc.ACTIVE_START - EPS) | (phase >= ntsc.ACTIVE_END)])
    expected = sum(s.t1 - s.t0 for s in m.row_spans()) / m.period
    assert on.mean() == pytest.approx(expected, abs=2e-3)


def test_luma_is_the_signal_level(m):
    t = np.linspace(0, m.period, 9001, endpoint=False)
    on = m.beam_on(t)
    assert np.allclose(m.luma(t)[on], (m.level(t)[on] - ntsc.IRE_BLACK) / (ntsc.IRE_WHITE - ntsc.IRE_BLACK))
    assert np.all(m.luma(t)[~on] == 0.0)
    assert np.allclose(m.luma(t)[on], m.beam_x(t)[on])    # a ramp: brightness equals position


def test_beam_is_on_the_right_row_while_painting(m):
    for s in m.row_spans():
        t = np.linspace(s.t0, s.t1, 50, endpoint=False)
        assert np.all(m.beam_y(t) == s.row)
        assert np.allclose(m.beam_x(t), np.linspace(s.x0, s.x1, 50, endpoint=False))


def test_vertical_return_spans_exactly_the_sync_line(m):
    spans = m.row_spans()
    first = {f: next(s for s in spans if s.field == f) for f in (1, 2)}
    last = {f: [s for s in spans if s.field == f][-1] for f in (1, 2)}
    # field 1 -> field 2: leaves the bottom row at mid-line, arrives at the top row one line later
    assert m.beam_y(m.field_len - EPS) == pytest.approx(last[1].row)
    assert m.beam_y(m.field_len + 1.0) == first[2].row == 0
    # field 2 -> field 1: leaves at the frame boundary, arrives as the sync line ends
    assert m.beam_y(m.period - EPS) == pytest.approx(last[2].row)
    assert m.beam_y(1.0) == first[1].row == 1
    for start, src, dst in ((0.0, last[2].row, first[1].row), (m.field_len, last[1].row, first[2].row)):
        y = m.beam_y(start + np.linspace(0, 1, 200))
        assert np.all(np.diff(y) <= 1e-12)            # only ever moves up during the return
        assert m.beam_y(start + 0.5) == pytest.approx((src + dst) / 2)   # half-way at the half-way point
        assert m.beam_y(start + 0.05) < src - 0.003 * (src - dst)    # already moving just after sync begins
        assert m.beam_y(start + 0.95) > dst + 0.003 * (src - dst)    # still moving just before it ends


def test_beam_position_is_continuous(m):
    t = np.linspace(0, 2 * m.period, 40001)
    assert np.max(np.abs(np.diff(m.beam_y(t)))) < 0.05
    assert np.max(np.abs(np.diff(m.beam_x(t)))) < 0.05


# -------------------------------------------------------------- periodicity

def test_everything_repeats_each_frame(m):
    t = np.random.default_rng(2).uniform(0, m.period, 500)
    for fn in (m.level, m.burst_amp, m.beam_x, m.beam_y, m.beam_on, m.luma, m.field, m.in_vsync):
        for shift in (m.period, 3 * m.period, -2 * m.period):
            assert np.allclose(fn(t + shift).astype(float), fn(t).astype(float), atol=1e-9)


def test_boundaries_are_finite(m):
    t = np.arange(0, 2 * m.period + 0.5, 0.5)
    for fn in (m.level, m.cvbs, m.beam_x, m.beam_y, m.luma):
        assert np.all(np.isfinite(fn(t)))
    assert np.all(np.isfinite(m.phosphor(t[-1], 64)))


def test_scalars_and_arrays_both_work(m):
    assert np.ndim(m.level(1.5)) == 0
    assert m.level(np.array([1.5, 2.5])).shape == (2,)


# ----------------------------------------------------------------- phosphor

def test_phosphor_starts_dark_and_lights_where_the_beam_has_been(m):
    assert not np.any(m.phosphor(1.0, 100))                         # nothing painted before the first line
    s = m.row_spans()[0]
    img = m.phosphor(s.t0 + 0.5 * (s.t1 - s.t0), 100)
    assert img.shape == (m.rows, 100)
    assert np.all(img[s.row, 60:] == 0.0)                           # ahead of the beam: still dark
    assert np.all(img[s.row, 5:45] > 0.0)                           # behind it: lit
    assert not np.any(np.delete(img, s.row, axis=0))                # no other row yet


def test_phosphor_fades_to_near_black_before_repaint(m):
    width = 200
    cols = (np.arange(width) + 0.5) / width
    for s in m.row_spans():
        painted = (cols >= s.x0) & (cols < s.x1)
        just_after = m.phosphor(2 * m.period + s.t1 + 1e-6, width)[s.row]
        assert np.allclose(just_after[painted][-1], cols[painted][-1], atol=5e-3)   # fresh: equals its luminance
        just_before = m.phosphor(3 * m.period + s.t0 - 1e-6, width)[s.row]
        assert np.all(just_before[painted] <= 0.06)
        assert not np.any(just_after[~painted])                     # half rows stay dark where never painted


def test_phosphor_exposure_averages(m):
    tau = 2.5 * m.period
    sharp = m.phosphor(tau, 80)
    blurred = m.phosphor(tau, 80, exposure=m.period)
    assert blurred.shape == sharp.shape
    assert blurred.std() < sharp.std()                              # a whole-frame exposure evens the rows out
    assert np.all(blurred[1:-1, 40:].min(axis=1) > 0)               # every full row is lit at once


def test_decay(m):
    assert m.decay(0.0) == 1.0
    assert m.decay(m.period) == pytest.approx(0.03, abs=1e-6)        # each point, when the beam comes back to it
    assert m.decay(m.period - (ntsc.ACTIVE_END - ntsc.ACTIVE_START)) <= 0.06   # a whole row, as its repaint begins


# ---------------------------------------------------------------- line loop

def test_line_loop_repeats_one_line_on_one_row():
    loop = LineLoop(rows=8, row=3)
    assert loop.period == 1.0 and loop.rows == 8
    spans = loop.row_spans()
    assert len(spans) == 1 and spans[0].row == 3 and (spans[0].x0, spans[0].x1) == (0.0, 1.0)
    t = np.linspace(0, 3, 601)
    assert np.all(loop.beam_y(t) == 3)
    assert not np.any(loop.in_vsync(t))
    ref = MiniRaster(9)
    probe = np.linspace(0, 1, 500, endpoint=False)
    assert np.allclose(loop.level(probe), ref.level(1 + probe))     # identical to a normal picture line
    assert np.allclose(loop.beam_x(probe), ref.beam_x(1 + probe))
    assert loop.decay(1.0) < 0.2                                    # the stripe visibly fades each sweep


# ------------------------------------------------- helpers the panels rely on

def test_knots_give_an_accurate_polyline_of_the_beam_path(m):
    t0, t1 = 0.37, 1.9 * m.period
    probe = np.random.default_rng(3).uniform(t0, t1, 3000)
    for knots, fn, tolerance in ((m.x_knots(t0, t1), m.beam_x, 0.002), (m.y_knots(t0, t1), m.beam_y, 0.02)):
        assert knots[0] == t0 and knots[-1] == t1 and np.all(np.diff(knots) > 0)
        assert np.max(np.abs(np.interp(probe, knots, fn(knots)) - fn(probe))) < tolerance
    assert len(m.x_knots(2.2, 2.9)) == 2                      # a straight stretch needs only its two ends


def test_latest_pass_changes_over_at_the_sync_edge(m):
    span = m.row_spans()[1]
    before = m.latest_pass(span.slot0 - 1e-6)[span.row]
    after = m.latest_pass(span.slot0 + 1e-6)[span.row]
    assert before.slot0 == pytest.approx(span.slot0 - m.period)   # still last frame's visit to this row
    assert after.slot0 == pytest.approx(span.slot0)               # the new line has begun, before the beam is on
    assert set(m.latest_pass(2.5 * m.period)) == set(range(m.rows))
    in_window = m.paint_spans(m.period + 1.0, m.period + 3.0)
    assert [round(s.slot0 - m.period) for s in in_window] == [1, 2]
    assert m.vsync_spans(0.5, m.period) == [(0.0, 1.0), (m.field_len, m.field_len + 1.0)]


# ------------------------------------------------ models for the early acts

def test_line_loop_can_leave_out_sync_and_burst():
    from avlib.raster import LineLoop
    full, plain, no_burst = LineLoop(), LineLoop(sync=False, burst=False), LineLoop(burst=False)
    t = np.linspace(0, 1, 2001, endpoint=False)
    assert plain.level(t).min() == ntsc.IRE_BLANK                  # nothing dips below blanking
    assert not plain.burst_amp(t).any() and not no_burst.burst_amp(t).any()
    assert np.array_equal(no_burst.level(t), full.level(t))        # the sync pulse stays
    picture = (t >= ntsc.ACTIVE_START) & (t < ntsc.ACTIVE_END)
    assert np.array_equal(plain.level(t)[picture], full.level(t)[picture])
    assert np.array_equal(plain.beam_x(t), full.beam_x(t))         # the sweep itself is unchanged
    assert np.array_equal(plain.beam_on(t), full.beam_on(t))


def test_switched_model_changes_the_signal_at_a_set_time():
    from avlib.raster import LineLoop, Switched
    plain, full = LineLoop(sync=False, burst=False), LineLoop()
    m = Switched([(-np.inf, plain), (6.0, full)])
    assert (m.period, m.rows) == (plain.period, plain.rows)
    assert m.level(5.03) == ntsc.IRE_BLANK and m.level(6.03) == ntsc.IRE_SYNC
    assert m.level(np.array([5.03, 6.03])).tolist() == [ntsc.IRE_BLANK, ntsc.IRE_SYNC]
    assert m.burst_amp(5.1) == 0.0 and m.burst_amp(6.1) == ntsc.IRE_BURST_PEAK
    assert m.burst_spans(4.0, 8.0) == full.burst_spans(6.0, 8.0)
    vt, vv = m.waveform_vertices(4.3, 7.6)
    assert vt[0] == pytest.approx(4.3) and vt[-1] == pytest.approx(7.6) and np.all(np.diff(vt) >= 0)
    probe = np.random.default_rng(5).uniform(4.3, 7.6, 800)
    edges = vt[:-1][np.diff(vt) == 0]
    probe = probe[np.min(np.abs(probe[:, None] - edges[None, :]), axis=1) > 1e-6]
    assert np.allclose(np.interp(probe, vt, vv), m.level(probe), atol=1e-6)
    t = np.linspace(4, 8, 401)
    assert np.array_equal(m.beam_x(t), plain.beam_x(t)) and np.array_equal(m.beam_on(t), plain.beam_on(t))
    assert m.luma(6.5) == pytest.approx(full.luma(6.5))
    assert m.phosphor(6.5, 50).shape == (plain.rows, 50)
    with pytest.raises(ValueError):
        Switched([(0.0, plain)])                                   # the first variant must cover all earlier time


def test_switched_model_can_be_given_its_next_signal_while_it_runs():
    from avlib.raster import LineLoop, Switched
    plain, synced, full = LineLoop(sync=False, burst=False), LineLoop(burst=False), LineLoop()
    m = Switched([(-np.inf, plain)])
    assert m.level(7.03) == ntsc.IRE_BLANK
    m.add(6.0, synced)                                             # from line 6 on, lines begin with a sync pulse
    assert m.level(5.03) == ntsc.IRE_BLANK and m.level(7.03) == ntsc.IRE_SYNC and m.burst_amp(7.1) == 0.0
    m.add(9.0, full)                                               # and from line 9 on they carry the colorburst too
    assert m.burst_amp(8.1) == 0.0 and m.burst_amp(9.1) == ntsc.IRE_BURST_PEAK
    assert m.burst_spans(4.0, 11.0) == full.burst_spans(9.0, 11.0)
    t = np.linspace(4, 11, 701)
    assert np.array_equal(m.beam_x(t), plain.beam_x(t)) and np.array_equal(m.beam_on(t), plain.beam_on(t))
    with pytest.raises(ValueError):
        m.add(8.0, plain)                                          # a change can only come after the last one


def test_field_loop_draws_the_first_field_over_and_over():
    from avlib.raster import FieldLoop
    for n in SIZES:
        full, loop = MiniRaster(n), FieldLoop(n)
        first = [s for s in full.row_spans() if s.field == 1]
        assert loop.period == n // 2 + 1 and loop.rows == full.rows
        assert loop.row_spans() == first                           # the very same lines at the very same times...
        t = np.linspace(0, n / 2, 3001, endpoint=False)
        assert np.array_equal(loop.level(t), full.level(t))        # ...carrying the very same signal,
        assert np.array_equal(loop.burst_amp(t), full.burst_amp(t))
        assert np.array_equal(loop.beam_y(t[t >= 1.0]), full.beam_y(t[t >= 1.0]))
        pad = np.linspace(n / 2, loop.period, 200, endpoint=False)  # then half a line of nothing,
        assert np.all(loop.level(pad) == ntsc.IRE_BLANK) and not loop.beam_on(pad).any()
        later = t + 3 * loop.period                                # and then the same rows again, every time
        assert np.array_equal(loop.beam_on(later), loop.beam_on(t)) and np.allclose(loop.beam_y(later), loop.beam_y(t))
        assert np.all(loop.field(later) == 1)
        assert loop.vsync_spans(0.5, 2 * loop.period - EPS) == [(0.0, 1.0), (loop.period, loop.period + 1.0)]
        assert loop.beam_y(0.0) == first[-1].row and loop.beam_y(1.0) == first[0].row       # vertical sync: bottom to top
        assert np.all(loop.level(np.arange(0, 3 * loop.period)) == ntsc.IRE_SYNC)           # every line starts on a sync edge
        gaps = sorted(set(range(loop.rows)) - {s.row for s in first})
        assert gaps and not loop.phosphor(7.3 * loop.period, 40, t_start=-1e9)[gaps].any()  # the rows between stay dark
        assert loop.decay(loop.period) == pytest.approx(0.03)      # a row has faded by the time it is drawn again
    with pytest.raises(ValueError):
        FieldLoop(8)


def test_parked_dot_cycle_can_be_any_length():
    from avlib.raster import ParkedDot
    short, usual = ParkedDot(rows=8, row=3, period=2.5), ParkedDot(rows=8, row=3)
    assert short.period == 2.5 and usual.period == 6.0
    part = np.linspace(0, 1, 301, endpoint=False)
    assert np.allclose(short.level(part * 2.5), usual.level(part * 6.0))    # the same rise and fall, only quicker
    assert short.level(1.25) == ntsc.IRE_WHITE and short.level(0.0) == ntsc.IRE_BLACK
    assert np.all(short.beam_on(part * 2.5))
    with pytest.raises(ValueError):
        ParkedDot(period=0)


def test_parked_dot_only_changes_brightness():
    from avlib.raster import ParkedDot
    d = ParkedDot(rows=8, row=3)
    t = np.linspace(0, 2 * d.period, 601)
    assert np.all(d.beam_x(t) == 0.5) and np.all(d.beam_y(t) == 3) and np.all(d.beam_on(t))
    level = d.level(t)
    assert level.min() == ntsc.IRE_BLACK and level.max() == ntsc.IRE_WHITE
    assert np.allclose(d.level(t + d.period), level)
    white = t[np.argmax(level)]
    img = d.phosphor(white, 200)
    assert img.shape == (8, 200)
    assert img[3, 100] == pytest.approx(1.0, abs=0.02)             # a bright patch where the dot is...
    assert img[3, 20] < 0.01 and not np.any(np.delete(img, 3, axis=0))   # ...and nowhere else
    black = t[np.argmin(level)]
    assert d.phosphor(black, 200).max() < 0.01
    assert d.luma(white) == pytest.approx(1.0) and d.luma(black) == pytest.approx(0.0)


def test_exposure_is_the_exact_average_over_the_shutter_time(m):
    width, fine = 60, 4000

    def brute(tau, exposure, t_start):
        return np.mean([m.phosphor(tau - exposure * (i + 0.5) / fine, width, t_start=t_start) for i in range(fine)], axis=0)

    for tau, exposure, t_start in ((12.3, 0.3, -1e9), (12.3, 2.0, -1e9), (12.3, m.period, -1e9), (2.9, 1.5, 1.0),
                                   (10.4, 3.0, 1.0)):
        assert np.allclose(m.phosphor(tau, width, t_start=t_start, exposure=exposure), brute(tau, exposure, t_start),
                           atol=2e-3), (tau, exposure, t_start)
    whole = m.phosphor(12.3, width, t_start=-1e9, exposure=m.period)
    assert np.allclose(whole, m.phosphor(15.77, width, t_start=-1e9, exposure=m.period))      # steady: no flicker at all
    assert np.allclose(whole, m.phosphor(12.3, width, t_start=-1e9, exposure=40.0))           # longer changes nothing


# ------------------------------------------------------- a picture of one's own

def test_a_post_picture_is_gray_with_a_white_post_on_full_and_half_lines():
    from avlib.raster import POST, phase_of_x

    model, plain = MiniRaster(9, picture=POST), MiniRaster(9)

    def at(line, x):                              # the level where the beam is at picture x on the line starting at `line`
        return float(model.level(line + phase_of_x(x)))

    for line in (1, 2, 3, 6, 7, 8):               # full lines
        assert (at(line, 0.2), at(line, 0.5), at(line, 0.8)) == (35.0, 100.0, 35.0)
        assert (at(line, 0.0), at(line, 0.42), at(line, 0.58)) == (35.0, 100.0, 35.0)     # right-continuous at each edge
    assert at(4, 0.2) == 35.0                     # field 1's half line stops a front porch before mid-line
    assert float(model.level(4.5 - FRONT_PORCH + 1e-9)) == ntsc.IRE_BLANK
    assert (at(5, 0.5), at(5, 0.8)) == (100.0, 35.0)       # field 2's half line starts mid-line, just inside the post
    assert float(model.level(5.5 - 1e-9)) == float(plain.level(5.5 - 1e-9))

    t = np.linspace(0.0, 9.0, 3601)
    dark = ~plain.beam_on(t)                      # sync, porches and bursts are the plain picture's, and so is the beam
    assert np.array_equal(model.level(t[dark]), plain.level(t[dark]))
    assert np.array_equal(model.burst_amp(t), plain.burst_amp(t))
    assert np.array_equal(model.beam_on(t), plain.beam_on(t)) and np.array_equal(model.beam_x(t), plain.beam_x(t))
    assert float(model.luma(2 + phase_of_x(0.5))) == 1.0
    assert float(model.luma(2 + phase_of_x(0.2))) == pytest.approx((35.0 - 7.5) / 92.5)

    times, values = model.waveform_vertices(2.0, 3.0)
    assert list(values[np.isclose(times, 2 + phase_of_x(0.42))]) == [35.0, 100.0]         # a clean step up, and down
    assert list(values[np.isclose(times, 2 + phase_of_x(0.58))]) == [100.0, 35.0]


def test_the_default_picture_is_still_chapter_one_s_ramp():
    from avlib.raster import RAMP

    for make in (lambda **kw: MiniRaster(9, **kw), lambda **kw: MiniRaster(13, **kw), lambda **kw: LineLoop(8, 3, **kw),
                 lambda **kw: FieldLoop(9, **kw)):
        assert np.array_equal(make()._pieces, make(picture=RAMP)._pieces)
    line = LineLoop()
    assert float(line.level(ntsc.ACTIVE_START)) == ntsc.IRE_BLACK
    assert float(line.level(ntsc.ACTIVE_END - 1e-12)) == pytest.approx(ntsc.IRE_WHITE)


def test_line_loop_and_field_loop_take_a_picture_too():
    from avlib.raster import POST, phase_of_x

    line = LineLoop(8, 3, picture=POST)
    assert [float(line.level(phase_of_x(x))) for x in (0.1, 0.5, 0.9)] == [35.0, 100.0, 35.0]
    assert float(line.level(0.03)) == ntsc.IRE_SYNC
    field = FieldLoop(9, picture=POST)
    assert [float(field.level(2 + phase_of_x(x))) for x in (0.1, 0.5, 0.9)] == [35.0, 100.0, 35.0]


def test_a_picture_must_cover_the_line_without_gaps():
    with pytest.raises(ValueError, match="from 0 to 1 without gaps"):
        MiniRaster(9, picture=((0.0, 0.5, 35.0, 35.0), (0.6, 1.0, 35.0, 35.0)))
    with pytest.raises(ValueError, match="from 0 to 1 without gaps"):
        LineLoop(picture=((0.1, 1.0, 35.0, 35.0),))


def test_afterglow_sets_how_bright_a_point_still_is_when_the_beam_returns_to_it():
    from avlib.raster import POST
    assert float(MiniRaster(9).decay(9.0)) == pytest.approx(0.03)                      # chapter 1's screen: the dot is the subject
    assert float(MiniRaster(9, afterglow=0.3).decay(9.0)) == pytest.approx(0.3)        # a longer glow keeps a whole picture in view
    assert float(MiniRaster(13, picture=POST, afterglow=0.3).decay(13.0)) == pytest.approx(0.3)
