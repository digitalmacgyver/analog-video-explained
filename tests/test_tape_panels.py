"""The tape chapter's panels: each is a view of the one deck, and they must agree with it and with each other."""

import itertools
import math

import numpy as np
import pytest

from avlib import layout, ntsc, overlay, qa, scene, style
from avlib import tape_layout as tl
from avlib import tape_panels as tp
from avlib.raster import AE, AS, POST, LineLoop, MiniRaster, phase_of_x
from avlib.tape import Deck, OffTape, SteadyTV, Writing

F = 4.5


def anchors(curve):
    """The corner points of a drawn curve, as an (n, 3) array (empty if nothing is drawn)."""
    return np.array(curve.get_anchors(), dtype=float).reshape(-1, 3)


def x_span(curve):
    pts = anchors(curve)
    return float(pts[:, 0].min()), float(pts[:, 0].max())


# ------------------------------------------------------------------ layout

def test_boxes_of_each_stage_keep_clear_of_each_other_and_of_the_edges():
    safe = layout.Box(-layout.SAFE_X, layout.SAFE_X, layout.CAPTION_BAND.top, layout.SAFE_Y)
    stages = {
        "machine": [tl.DRUM, tl.DRUM_SPEED, tl.TAPE_SPEED, tl.SCOPE_M, tl.TAPE],
        "timing": [tl.DRUM, tl.DRUM_SPEED, tl.TAPE_SPEED, tl.RULER, tl.SCOPE_T],
        "writing": [tl.WRITE_LEVEL, tl.WRITE_PLOT, tl.WRITE_TAPE, tl.WRITE_SPEED],
        "screen": [layout.CRT, layout.SIGNAL_PLOT, tl.ARRIVALS, tl.VERDICT],
    }
    for name, boxes in stages.items():
        for box in boxes:
            assert safe.contains(box), (name, box)
        for a, b in itertools.combinations(boxes, 2):
            assert not a.overlaps(b), (name, a, b)
    assert tl.TAPE.contains(tl.BAND) and tl.BAND.contains(tl.LANE) and tl.BAND.contains(tl.VIDEO)
    assert not tl.LANE.overlaps(tl.VIDEO)
    assert tl.VIDEO.left <= tl.SCAN_X0 and tl.SCAN_X0 + tl.SCAN_RUN <= tl.VIDEO.right
    assert tl.BAND.left < tl.CONTROL_HEAD_X < tl.BAND.right
    assert tl.RULER_AXIS(0.0) == pytest.approx(tl.RULER.left + tl.TRACE_PAD)
    assert tl.RULER_AXIS(tl.RULER_LINES) == pytest.approx(tl.SCOPE_T.right - tl.TRACE_PAD)
    assert tl.ARRIVALS.top == layout.PICTURE.top and tl.ARRIVALS.bottom == layout.PICTURE.bottom


# -------------------------------------------------------------------- drum

def test_the_head_on_the_front_of_the_drum_is_the_one_on_the_tape_and_sweeps_left_to_right():
    deck = Deck(F)
    drum = tp.DrumView(deck)
    for tau in (0.3, 2.25, 4.4, 4.6, 6.75, 8.9, 13.0, 20.1):
        drum.refresh(tau)
        on_tape = int(deck.head(tau))
        x, y = drum.head_xy(tau, on_tape)
        assert drum.on_front(tau, on_tape) and not drum.on_front(tau, 1 - on_tape)
        assert x == pytest.approx(drum.cx + drum.R * math.sin(math.pi * (float(deck.sweep(tau)) - 0.5)))
        assert tuple(drum.front.get_center()[:2]) == pytest.approx((x, y))
        back = drum.head_xy(tau, 1 - on_tape)
        assert back[0] == pytest.approx(2 * drum.cx - x)                    # the other head is straight across the drum
        assert tuple(drum.back.get_center()[:2]) == pytest.approx(back)
        # The head crosses the tape from its bottom edge to its top edge.
        low, high = drum.tape_edges(float(deck.sweep(tau)))
        assert (y - low) / (high - low) == pytest.approx(float(deck.sweep(tau)))
    assert tl.DRUM.contains(qa.bbox(drum.body)) and qa.lint(drum.lint_items()) == []


def test_the_drum_turns_at_the_drum_s_speed():
    deck = Deck(F)
    end = deck.slow_drum(9.0, 0.5, back_in_step=3.0)
    drum = tp.DrumView(deck)
    before = drum.head_angle(9.0, 0)
    assert drum.head_angle(9.0 + 2 * F, 0) - before < 2 * math.pi - 0.5     # slowed: less than a turn in two passes' time
    assert drum.head_angle(end + 2 * F, 0) - drum.head_angle(end, 0) == pytest.approx(2 * math.pi)


# --------------------------------------------------------------- flat tape

def test_in_step_the_head_stays_in_the_middle_of_the_stripe_it_is_reading():
    deck = Deck(F)
    tape = tp.TapeView(deck)
    for tau in np.linspace(0.2, 30.0, 41):
        tape.refresh(tau)
        x, y = tape.head_xy(tau)
        s = float(deck.sweep(tau))
        assert (x, y) == pytest.approx((tl.SCAN_X0 + s * tl.SCAN_RUN, tl.VIDEO.bottom + s * tl.VIDEO.height))
        assert tuple(tape.head.get_center()[:2]) == pytest.approx((x, y))
        n = tape.stripe_under_head(tau)
        assert n == math.floor(tau / F)
        assert tape.stripe_x(n, s, tau) == pytest.approx(x)                 # dead centre


def test_stripes_creep_one_pitch_each_pass_and_are_steeper_than_the_head_s_path():
    deck = Deck(F)
    tape = tp.TapeView(deck)
    assert tape.stripe_x(3, 0.0, 10.0 + F) - tape.stripe_x(3, 0.0, 10.0) == pytest.approx(tl.PITCH)
    assert tape.stripe_x(4, 0.5, 7.0) - tape.stripe_x(3, 0.5, 7.0) == pytest.approx(-tl.PITCH)    # later stripes lie to the left
    run = tape.stripe_x(3, 1.0, 10.0) - tape.stripe_x(3, 0.0, 10.0)
    assert 0 < run == pytest.approx(tl.SCAN_RUN - tl.PITCH)                  # the tape moves with the head: a steeper stripe


def test_fast_tape_carries_the_stripe_out_from_under_the_head():
    deck = Deck(F)
    end = deck.fast_tape(9.0, 2.0, stripes=2)
    tape = tp.TapeView(deck)
    middle = 9.0 + (end - 9.0) / 2                                           # one whole stripe ahead by now
    assert tape.stripe_under_head(middle) == math.floor(middle / F) + 1
    assert tape.stripe_under_head(end + 1.0) == math.floor((end + 1.0) / F) + 2
    t = 9.0 + 1.0 + 0.25 * F                                                 # a quarter of a pass into the fast stretch
    x, _ = tape.head_xy(t)
    off = x - tape.stripe_x(math.floor(t / F), float(deck.sweep(t)), t)
    assert off == pytest.approx(-tl.PITCH * float(deck.pitches(t) - deck.passes(t)))    # the stripe has run ahead, to the right
    for tau in np.linspace(8.0, end + 2.0, 60):
        tape.refresh(tau)                                                    # and nothing raises on the way across


def test_only_what_has_been_recorded_is_drawn_while_recording():
    deck = Deck(F)
    tape = tp.TapeView(deck, written_from=9.0)
    tape.refresh(9.0 + 0.5 * F)                                              # half-way up the first stripe
    drawn = np.vstack([anchors(tape.stripes[0]), anchors(tape.stripes[1])])
    _, head_y = tape.head_xy(9.0 + 0.5 * F)
    assert len(drawn) and drawn[:, 1].max() <= head_y + 1e-6                 # nothing above the head
    tape.refresh(9.0 + 3.2 * F)
    drawn = np.vstack([anchors(tape.stripes[0]), anchors(tape.stripes[1])])
    assert drawn[:, 0].min() >= tape.stripe_x(5, 0.0, 9.0 + 3.2 * F) - tl.PITCH / 2 - 1e-6      # nothing later than the stripe being written
    blank = tp.TapeView(deck, written_from=50.0)
    blank.refresh(20.0)
    assert len(anchors(blank.stripes[0])) == 0 and len(anchors(blank.stripes[1])) == 0


def test_a_blank_tape_stays_blank_until_it_is_told_when_recording_starts():
    deck = Deck(F)
    tape = tp.TapeView(deck, written_from=math.inf)               # recording has not been arranged yet
    for tau in (0.0, 13.0, 400.0):
        tape.refresh(tau)
        assert all(len(anchors(curve)) == 0 for curve in (*tape.stripes, tape.done))
    tape.written_from = 4 * F
    tape.refresh(4.5 * F)
    assert len(anchors(tape.stripes[0])) and len(anchors(tape.done))


def test_stripes_never_spill_out_of_the_tape():
    deck = Deck(F)
    deck.fast_tape(4.0, 2.0, stripes=3)
    tape = tp.TapeView(deck)
    for tau in (0.0, 5.3, 11.1, 40.0):
        tape.refresh(tau)
        for curve in (*tape.stripes, tape.done):
            pts = anchors(curve)
            if len(pts):
                assert pts[:, 0].min() >= tl.BAND.left - 1e-6 and pts[:, 0].max() <= tl.BAND.right + 1e-6
                assert pts[:, 1].min() >= tl.VIDEO.bottom - 1e-6 and pts[:, 1].max() <= tl.VIDEO.top + 1e-6


def test_a_control_tick_passes_the_control_head_once_each_turn_of_the_drum():
    deck = Deck(F)
    control = tp.ControlTrack(deck)
    for turn in range(4):
        xs = control.tick_xs(turn * 2 * F)
        assert np.min(np.abs(xs - tl.CONTROL_HEAD_X)) == pytest.approx(0.0, abs=1e-9)
        assert np.allclose(np.diff(np.sort(xs)), 2 * tl.PITCH)
    xs = control.tick_xs(F)                                                  # half a turn later it is between two ticks
    assert np.min(np.abs(xs - tl.CONTROL_HEAD_X)) == pytest.approx(tl.PITCH)
    assert xs.min() >= tl.LANE.left and xs.max() <= tl.LANE.right


# ------------------------------------------------------------ signal plots

def machine_scope(deck, recording=None):
    recording = recording or MiniRaster(9, picture=POST)
    return tp.OffTapeTrace(tl.SCOPE_M, OffTape(recording, deck), tl.time_axis(tl.SCOPE_M, F), tl.ire_axis(tl.SCOPE_M),
                           window=F, t_start=-math.inf, dividers=False, label_x=tl.IRE_LABEL_X)


def test_one_sweep_of_the_machine_s_plot_is_one_stripe():
    deck = Deck(F)
    scope, tape = machine_scope(deck), tp.TapeView(deck)
    for tau in (0.5, 3.0, 4.6, 11.25, 17.9):
        along = (scope.x_of(tau, tau) - scope.time_axis(0.0)) / (scope.time_axis(F) - scope.time_axis(0.0))
        assert along == pytest.approx(float(deck.sweep(tau)))
        up = (tape.head_xy(tau)[1] - tl.VIDEO.bottom) / tl.VIDEO.height
        assert up == pytest.approx(along)
    assert qa.lint(scope.lint_items()) == []
    assert scope.guides[ntsc.IRE_WHITE].get_right()[0] == pytest.approx(tl.IRE_LABEL_X)


def test_noise_is_drawn_exactly_where_the_head_is_off_its_stripe():
    deck = Deck(F)
    end = deck.fast_tape(9.0, 2.0, stripes=2)
    scope = machine_scope(deck)
    signal = scope.model
    clean = 8.9
    scope.refresh(clean)
    assert len(anchors(scope.noise)) == 0 and len(anchors(scope.noise_cover)) == 0
    (a, b), = [span for span in signal.noise_spans(9.0, end) if scope.holds(*span)][:1]
    tau = b + 0.3
    assert scope.window_start(tau) == scope.window_start(a)                  # the whole burst is in this sweep
    scope.refresh(tau)
    left, right = x_span(scope.noise_cover)
    assert (left, right) == pytest.approx((scope.x_of(a, tau), scope.x_of(b, tau)), abs=1e-6)
    noise = anchors(scope.noise)
    assert noise[:, 0].min() >= left - 1e-6 and noise[:, 0].max() <= right + 1e-6
    assert noise[:, 1].min() >= tl.SCOPE_M.bottom and noise[:, 1].max() <= tl.SCOPE_M.top
    scope.refresh(tau)                                                       # the noise holds still once drawn
    assert np.array_equal(anchors(scope.noise), noise)


def timing_panels(deck):
    recording = LineLoop(picture=POST)
    ruler = tp.StripeRuler(deck, recording)
    scope = tp.OffTapeTrace(tl.SCOPE_T, OffTape(recording, deck), tl.RULER_AXIS, tl.ire_axis(tl.SCOPE_T),
                            window=tl.RULER_LINES, t_start=-math.inf, dividers=False, label_x=tl.IRE_LABEL_X,
                            ghost=recording, beat=True, legend_y=tl.LEGEND_Y, heading_y=tl.SCOPE_T_HEADING_Y)
    return ruler, scope


def test_ruler_and_plot_share_one_axis_so_the_head_sits_over_the_signal_it_is_reading():
    deck = Deck(F)
    ruler, scope = timing_panels(deck)
    assert ruler.axis is scope.time_axis is tl.RULER_AXIS
    for tau in (0.4, 2.9, 3.1, 7.77, 100.2):
        ruler.refresh(tau)
        scope.refresh(tau)
        assert ruler.head_x(tau) == pytest.approx(scope.x_of(tau, tau))
        assert ruler.head.get_center()[0] == pytest.approx(scope.dot.get_center()[0])
        line = math.floor(tau)                                               # the line being read began on a sync edge...
        assert ruler.x_of(float(line), tau) == pytest.approx(scope.x_of(float(deck.time_of(float(line))), tau))
    assert qa.lint([*ruler.lint_items(), *scope.lint_items()]) == []


def test_the_ruler_s_head_keeps_one_color_whichever_head_is_on_the_tape():
    # The ruler shows three lines at a time and a stripe holds four and a half, so the heads change over part-way along
    # it. A head that changed color there would look like a second head arriving in the middle of "one stripe".
    deck = Deck(F)
    ruler, _ = timing_panels(deck)
    seen = {}
    for tau in (1.0, F + 1.0, 2 * F + 1.0):
        ruler.refresh(tau)
        seen.setdefault(int(deck.head(tau)), set()).add((ruler.head.get_fill_color().to_hex(), ruler.read.get_stroke_color().to_hex()))
    assert set(seen) == {0, 1}                                      # both heads have had their turn...
    assert seen[0] == seen[1] and len(seen[0]) == 1                 # ...and the ruler looked the same for both


def test_stretched_tape_shows_as_longer_cells_still_over_their_own_signal():
    deck = Deck(F)
    end = deck.stretch_patch(6.0, 1.5, back_in_step=3.0)                     # recorded lines 6 to 12, half as long again
    ruler, scope = timing_panels(deck)
    tau = 8.0                                                                # the head is in the stretched part
    assert ruler.window_start(tau) == 6.0
    assert ruler.x_of(7.0, tau) - ruler.x_of(6.0, tau) == pytest.approx(1.5 * (tl.RULER_AXIS(1.0) - tl.RULER_AXIS(0.0)))
    assert ruler.head_x(tau) == pytest.approx(scope.x_of(tau, tau))          # the drum is steady: head and plot keep pace
    assert ruler.x_of(7.0, tau) == pytest.approx(scope.x_of(float(deck.time_of(7.0)), tau))
    ruler.refresh(tau)
    edges = anchors(ruler.edges)
    drawn = sorted(set(np.round(edges[:, 0], 6)))
    assert drawn == pytest.approx([ruler.x_of(s, tau) for s in (6.0, 7.0, 8.0)])
    after = end + 1.0                                                        # three lines late, a whole window: together again
    assert float(deck.lag(after)) == pytest.approx(3.0)
    assert ruler.head_x(after) == pytest.approx(scope.x_of(after, after))


def test_a_slow_drum_leaves_the_head_behind_the_plot_and_draws_long_lines():
    deck = Deck(F)
    end = deck.slow_drum(6.0, 0.5, back_in_step=3.0)
    ruler, scope = timing_panels(deck)
    tau = 6.0 + 1.0 + 1.5                                                    # a period and a half into the half-speed stretch
    assert float(deck.lag(tau)) == pytest.approx(0.25 + 0.75)
    width = tl.RULER_AXIS(1.0) - tl.RULER_AXIS(0.0)
    assert scope.x_of(tau, tau) - ruler.head_x(tau) == pytest.approx(1.0 * width)       # a whole line behind
    edges = [float(deck.time_of(float(k))) for k in (8, 9)]                  # one recorded line now takes two periods
    assert edges[1] - edges[0] == pytest.approx(2.0)
    assert ruler.head_x(end + 0.5) == pytest.approx(scope.x_of(end + 0.5, end + 0.5))


def test_a_plot_with_an_on_time_trace_does_not_also_keep_its_previous_sweep():
    deck = Deck(F)
    _, with_ghost = timing_panels(deck)
    plain = machine_scope(deck)
    for scope in (with_ghost, plain):
        scope.refresh(7.3)                                                   # part-way across a later sweep
    assert len(anchors(plain.old_trace)) > 0 and len(anchors(with_ghost.old_trace)) == 0
    assert len(anchors(with_ghost.old_bursts)) == 0 and len(anchors(with_ghost.ghost)) > 0


def test_the_ghost_and_the_beat_show_where_the_signal_should_be():
    deck = Deck(F)
    deck.wobble(0.0, [(0.1, 4.5, 0.0)], ramp=1.0)
    ruler, scope = timing_panels(deck)
    scope.refresh(7.3)
    ghost = anchors(scope.ghost)
    assert ghost[:, 0].min() == pytest.approx(tl.RULER_AXIS(0.0)) and ghost[:, 0].max() == pytest.approx(tl.RULER_AXIS(3.0))
    drops = [p[0] for p, q in zip(ghost[:-1], ghost[1:]) if p[0] == q[0] and p[1] > q[1] and q[1] == pytest.approx(scope.ire_axis(-40.0))]
    assert drops == pytest.approx([tl.RULER_AXIS(k) for k in (1.0, 2.0)])    # the ghost's sync edges are on the beat
    assert [round(float(m.get_center()[0]), 6) for m in scope.beat_marks] == pytest.approx(
        [tl.RULER_AXIS(k) for k in (0.0, 1.0, 2.0, 3.0)])
    assert qa.lint(scope.lint_items()) == []


# ----------------------------------------------------------------- gauges

def test_speed_gauge_marker_follows_the_speed():
    deck = Deck(F)
    end = deck.slow_drum(4.0, 0.5, back_in_step=3.0)
    gauge = tp.SpeedGauge("drum_speed", tl.DRUM_SPEED, "Drum speed", deck.drum.at, top=1.25, marks=[(1.0, "normal"), (0.5, "half")])
    for tau, speed in ((2.0, 1.0), (4.5, 0.75), (7.0, 0.5), (end + 1, 1.0)):
        gauge.refresh(tau)
        assert gauge.marker.get_center()[0] == pytest.approx(gauge.axis(speed))
    assert tl.DRUM_SPEED.left < gauge.axis(0.0) < gauge.axis(1.25) < tl.DRUM_SPEED.right
    assert set(gauge.words) == {"normal", "half"} and qa.lint(gauge.lint_items()) == []
    for word, value in (("normal", 1.0), ("half", 0.5)):
        assert gauge.words[word].get_center()[0] == pytest.approx(gauge.axis(value))


def test_speed_gauge_drops_a_word_that_would_not_fit_beside_normal():
    gauge = tp.SpeedGauge("drum_speed", tl.DRUM_SPEED, "Drum speed", lambda tau: 0.9, top=1.25,
                          marks=[(1.0, "normal"), (0.9, "0.9\u00d7")])
    assert set(gauge.words) == {"normal"} and qa.lint(gauge.lint_items()) == []


def test_times_words():
    assert [tp.times(f) for f in (0.5, 2.0, 1.5, 0.7, 3.0)] == ["half", "double", "1.5\u00d7", "0.7\u00d7", "3\u00d7"]


# ------------------------------------------------------------ act 1's tape

def test_writing_strip_draws_what_the_tape_holds_from_the_head_outward():
    writing = Writing()
    strip = tp.WritingStrip(writing)
    tau = 20.3
    strip.refresh(tau)
    trace = anchors(strip.trace)
    assert trace[0, 0] == pytest.approx(tl.WRITE_HEAD_X) and trace[-1, 0] <= tl.WRITE_PLOT.right - tl.TRACE_PAD + 1e-6
    assert trace[0, 1] == pytest.approx(strip.level_axis(float(writing.mark(writing.gone(tau)))))
    # A mark made a while ago has moved along with the tape.
    back = 3.0
    x = strip.x_of(writing.gone(tau - back), tau)
    assert x - tl.WRITE_HEAD_X == pytest.approx(strip.SCALE * float(writing.gone(tau) - writing.gone(tau - back)))
    i = int(np.argmin(np.abs(trace[:, 0] - x)))
    assert trace[i, 1] == pytest.approx(strip.level_axis(float(writing.signal(tau - back) * writing.strength(tau - back))), abs=0.02)
    assert strip.pen.get_center()[1] == pytest.approx(strip.level_axis(float(writing.signal(tau))))
    assert qa.lint(strip.lint_items()) == []


def test_marks_fade_from_the_plot_when_the_signal_outruns_the_tape():
    writing = Writing()
    writing.pitch.ramp(10.0, 12.0, 6.0)
    strip = tp.WritingStrip(writing)
    strip.refresh(40.0)
    trace = anchors(strip.trace)
    near = trace[trace[:, 0] < tl.WRITE_HEAD_X + 3.0]
    swing = strip.level_axis(1.0) - strip.level_axis(0.0)
    assert np.abs(near[:, 1] - strip.level_axis(0.0)).max() < 0.02 * swing     # flat: nothing readable was recorded


# ---------------------------------------------------------- act 6's charts

def screen_panels(deck, lines=9):
    raster = MiniRaster(lines, picture=POST)
    tv = SteadyTV(raster, deck)
    starts = tp.LineStarts(tv)
    return tv, starts


def test_each_row_s_mark_is_displaced_exactly_as_far_as_its_post_is_on_the_screen():
    deck = Deck(F)
    deck.wobble(-50.0, [(0.09, 4.5 / 1.0002, 0.4), (0.03, 4.5 / 2.0003, 1.3)], ramp=1.0)
    tv, starts = screen_panels(deck)
    tau = 40.0
    starts.refresh(tau)
    width = 2000
    glow = tv.phosphor(tau, width, t_start=-math.inf, exposure=9.0)
    per_column = layout.PICTURE.width / width
    for row in range(1, 7):                                                  # the full rows
        lit = np.flatnonzero(glow[row] > 0.8 * glow[row].max())
        post_x = layout.PICTURE.left + (lit.mean() + 0.5) * per_column
        moved = post_x - layout.X_AXIS(0.5)
        assert starts.marker_x(row, tau) - starts.center_x == pytest.approx(moved, abs=0.01)   # about a pixel at 1080p
        assert starts.marks[row].get_center()[0] == pytest.approx(starts.marker_x(row, tau))
        assert starts.marks[row].get_center()[1] == pytest.approx(float(layout.row_axis(8)(row)))
    assert max(abs(starts.marker_x(r, tau) - starts.center_x) for r in range(8)) > 0.2      # and it is big enough to see


def test_a_perfect_tape_puts_every_mark_on_the_centre_line_and_lights_on_time():
    deck = Deck(F)
    tv, starts = screen_panels(deck)
    verdict = tp.verdict_column(tv)
    for tau in (12.3, 14.6, 18.5, 20.2):
        starts.refresh(tau)
        verdict.refresh(tau)
        assert all(starts.marker_x(row, tau) == pytest.approx(starts.center_x) for row in range(8))
        lit = [key for key, chip in verdict.chips.items() if chip.lit]
        assert lit == ([] if bool(tv.in_vsync(tau)) else ["on_time"])       # nothing is painted during vertical sync
    assert qa.lint([*starts.lint_items(), *verdict.lint_items()]) == []


def test_the_verdict_chips_say_late_and_early():
    deck = Deck(F)
    deck.wobble(-50.0, [(0.1, 9.0, 0.0)], ramp=1.0)                           # late for half a picture, early for the other half
    tv, _ = screen_panels(deck)
    verdict = tp.verdict_column(tv)
    seen = set()
    for tau in np.arange(18.5, 27.5, 1.0):
        verdict.refresh(tau)
        lit = [key for key, chip in verdict.chips.items() if chip.lit]
        assert len(lit) <= 1
        if lit:
            lag = float(deck.lag(deck.time_of(math.floor(tau) + phase_of_x(0.5))))     # at the middle of the line's picture
            assert lit[0] == ("late" if lag > tp.ON_TIME else "early" if lag < -tp.ON_TIME else "on_time")
            seen.add(lit[0])
    assert {"late", "early"} <= seen


def test_a_row_s_mark_appears_as_the_middle_of_its_line_is_painted():
    # The mark says where the post on that row went, so it moves at the moment the post is painted: not a line later,
    # which would leave it disagreeing with the row beside it and with the lamp that says "this line is late".
    deck = Deck(F)
    tv, _ = screen_panels(deck)
    starts = tp.LineStarts(tv, t_start=1.0)
    middle = phase_of_x(0.5)

    def shown(tau):
        starts.refresh(tau)
        return [row for row, mark in starts.marks.items() if mark.get_fill_opacity() > 0]

    assert shown(1.0 + middle - 0.02) == []                                  # line 1 (row 1) has begun; its post is still to come
    assert shown(1.0 + middle + 0.02) == [1]
    assert shown(2.0 + middle - 0.02) == [1] and shown(2.0 + middle + 0.02) == [1, 3]


def test_the_lamp_says_what_the_mark_of_the_row_being_painted_shows():
    deck = Deck(F)
    deck.wobble(-50.0, [(0.08, 4.5 / 1.0002, 0.4), (0.04, 4.5 / 2.0003, 1.3)], ramp=1.0)
    tv, starts = screen_panels(deck)
    verdict = tp.verdict_column(tv)

    def grade(late):
        return "late" if late > tp.ON_TIME else "early" if late < -tp.ON_TIME else "on_time"

    checked, grades = 0, set()
    for turn in range(10, 40):
        for span in tv.row_spans():
            if span.t1 - span.t0 < 0.6:                                      # a half row
                continue
            line = span.slot0 + turn * tv.period
            verdict.refresh(line + 0.3)                                      # while the line is being painted...
            lit = [key for key, chip in verdict.chips.items() if chip.lit]
            assert lit == [grade(tv.lateness(span.row, line + 0.95))]        # ...the lamp already says what its mark will
            checked, grades = checked + 1, grades | set(lit)
    assert checked >= 150 and grades == {"late", "on_time", "early"}


def test_the_arrival_chart_says_which_way_is_early_and_which_is_late():
    tv, starts = screen_panels(Deck(F))
    early, late = starts.words["early"], starts.words["late"]
    reach = starts.scale * 0.12 + 0.075                                      # as far as a mark goes at the default wobble
    assert starts.box.left < early.get_left()[0] and early.get_right()[0] < starts.center_x - reach
    assert starts.center_x + reach < late.get_left()[0] and late.get_right()[0] < starts.box.right
    assert early.get_center()[1] == pytest.approx(late.get_center()[1], abs=0.05)
    assert qa.lint(starts.lint_items()) == []


def test_the_drum_draws_two_heads_and_nothing_else_that_could_be_counted_as_one():
    from manim import Circle
    drum = tp.DrumView(Deck(F))
    drum.refresh(1.3)
    moving = [m for m in drum.dynamic.submobjects if isinstance(m, Circle)]
    assert len(moving) == 2                                                  # the head on the tape, and the one going round the back


# ------------------------------------------------------------------ stages

def test_every_stage_is_lint_clean_while_it_runs():
    deck = Deck(F)
    deck.fast_tape(9.0, 2.0, stripes=2)
    recording = MiniRaster(9, picture=POST)
    machine = scene.PanelStage({
        "drum": tp.DrumView(deck), "tape": tp.TapeView(deck), "control": tp.ControlTrack(deck),
        "signal": machine_scope(deck, recording),
        "drum_speed": tp.SpeedGauge("drum_speed", tl.DRUM_SPEED, "Drum speed", deck.drum.at, 1.25, [(1.0, "normal")]),
        "tape_speed": tp.SpeedGauge("tape_speed", tl.TAPE_SPEED, "Tape speed", deck.tape.at, 2.3,
                                    [(1.0, "normal"), (2.0, "double")]),
    }, period=9.0)
    deck2 = Deck(F)
    deck2.slow_drum(4.0, 0.5, back_in_step=3.0)
    ruler, scope = timing_panels(deck2)
    timing = scene.PanelStage({
        "drum": tp.DrumView(deck2), "ruler": ruler, "signal": scope,
        "drum_speed": tp.SpeedGauge("drum_speed", tl.DRUM_SPEED, "Drum speed", deck2.drum.at, 1.25,
                                    [(1.0, "normal"), (0.5, "half")]),
    }, period=1.0)
    writing = scene.PanelStage({"writing": tp.WritingStrip(Writing())}, period=2.0)
    for stage in (machine, timing, writing):
        for tau in (0.0, 3.3, 9.7, 12.2, 15.9, 31.4):
            stage.seek(tau)
            assert qa.lint(stage.lint_items()) == [], (list(stage.panels), tau)


def test_table_card_lays_out_its_rows_and_stays_in_the_frame():
    card = overlay.TableCard("How fast must the tape pass the head?", ("Speed past the head",),
                             [("Sound, on an audio cassette", "1\u215e inches a second"),
                              ("Video, on a home recorder", "220 inches a second")])
    card.shown = 1
    assert qa.lint(card.lint_items()) == []
    two = overlay.TableCard("The toy and the real thing", ("This toy", "A home video recorder"),
                            [("Heads on the drum", "2", "2"), ("Lines on one stripe", "4\u00bd", "262\u00bd")])
    two.shown = 1
    assert qa.lint(two.lint_items()) == []
    with pytest.raises(ValueError, match="2 values"):
        overlay.TableCard("x", ("a", "b"), [("what", "only one")])
