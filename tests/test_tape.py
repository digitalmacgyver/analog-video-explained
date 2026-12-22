"""The tape machine as a model: drum, tape, stretch, wobble, and what comes off the tape."""

import numpy as np
import pytest

from avlib import ntsc
from avlib.raster import AE, AS, POST, LineLoop, MiniRaster
from avlib.tape import Deck, OffTape, Rate, SteadyTV, Writing

F = 4.5                                     # lines on one stripe of the 9-line miniature


# ----------------------------------------------------------------------- rate

def test_rate_total_is_the_exact_area_under_its_ramps():
    rate = Rate(1.0)
    assert rate.total(3.0) == 3.0 and rate.total(-2.0) == -2.0
    rate.ramp(4.0, 6.0, 0.5)                 # steady to 4, slide to half speed by 6
    assert rate.at(3.0) == 1.0 and rate.at(5.0) == 0.75 and rate.at(9.0) == 0.5
    assert rate.total(6.0) == pytest.approx(4.0 + 1.5)
    assert rate.total(10.0) == pytest.approx(5.5 + 2.0)
    assert np.allclose(rate.total(np.array([2.0, 5.0])), [2.0, 4.0 + 0.875])
    assert rate.end == 6.0


def test_rate_when_undoes_total_across_ramps_and_before_time_zero():
    rate = Rate(1.0)
    rate.ramp(4.0, 6.0, 0.5)
    rate.ramp(9.0, 10.0, 3.0)
    t = np.array([-3.0, 0.0, 2.5, 4.0, 4.7, 6.0, 8.2, 9.5, 10.0, 14.0])
    assert np.allclose(rate.when(rate.total(t)), t)
    assert float(Rate(2.0).when(5.0)) == 2.5 and float(Rate(2.0).when(-1.0)) == -0.5


def test_rate_changes_are_added_in_time_order_so_the_past_never_changes():
    rate = Rate(1.0)
    rate.ramp(4.0, 6.0, 2.0)
    with pytest.raises(ValueError, match="after the last change"):
        rate.ramp(5.0, 7.0, 1.0)
    with pytest.raises(ValueError, match="greater than zero"):
        rate.ramp(8.0, 9.0, 0.0)


# ----------------------------------------------------------------------- deck

def test_a_deck_with_nothing_wrong_reads_the_tape_exactly_on_time():
    deck = Deck(F)
    t = np.linspace(-3.0, 40.0, 431)
    assert np.allclose(deck.tape_time(t), t) and np.allclose(deck.lag(t), 0.0)
    assert np.all(deck.slip(t) == 0) and np.allclose(deck.off_track(t), 0.0) and np.all(deck.quality(t) == 1.0)
    assert deck.sweep(2.25) == pytest.approx(0.5) and deck.sweep(9.0) == pytest.approx(0.0)
    assert [int(deck.head(x)) for x in (0.1, 4.4, 4.6, 8.9, 9.1)] == [0, 0, 1, 1, 0]      # the heads take turns
    assert deck.turns(9.0) == pytest.approx(1.0) and deck.pitches(9.0) == pytest.approx(2.0)


def test_slow_drum_reads_every_line_late_and_long_and_ends_back_on_the_beat():
    deck = Deck(F)
    end = deck.slow_drum(10.0, 0.5, back_in_step=3.0, ramp=1.0)
    assert end == pytest.approx(10.0 + 1.0 + 5.0 + 1.0)       # 3 lines of lag: a quarter in each ramp, the rest in the hold
    assert deck.lag(10.0) == pytest.approx(0.0)
    inside = np.linspace(11.0, 16.0, 11)
    assert np.allclose(np.diff(deck.tape_time(inside)), 0.25)                   # half a line read in each line period
    assert deck.lag(end) == pytest.approx(3.0) and deck.lag(end + 7.3) == pytest.approx(3.0)
    whole = np.linspace(8.0, 20.0, 241)
    assert np.allclose(deck.off_track(whole), 0.0) and np.all(deck.slip(whole) == 0)    # the tape slowed with it
    assert np.all(np.diff(deck.tape_time(whole)) > 0)


@pytest.mark.parametrize("factor, steps", [(0.5, 3.0), (0.7, 3.0), (0.25, 6.0)])
def test_slow_drum_ends_a_whole_number_of_lines_late_whatever_the_speed(factor, steps):
    deck = Deck(F)
    end = deck.slow_drum(4.0, factor, back_in_step=steps)
    assert deck.lag(end + 1.0) == pytest.approx(steps)
    assert float(deck.drum.at(end)) == 1.0


def test_stretched_tape_holds_the_same_lines_over_a_longer_length():
    deck = Deck(F)
    deck.stretch(6.0, 12.0, 1.5)
    assert deck.place(6.0) == 6.0 and deck.place(12.0) == pytest.approx(15.0) and deck.place(14.0) == pytest.approx(17.0)
    assert deck.place(9.0) == pytest.approx(10.5)
    assert deck.tape_time(6.0) == pytest.approx(6.0)
    assert deck.tape_time(7.5) == pytest.approx(7.0)           # one line of the stretched part takes a line and a half
    assert deck.tape_time(15.0) == pytest.approx(12.0) and deck.lag(20.0) == pytest.approx(3.0)
    with pytest.raises(ValueError, match="after the last"):
        deck.stretch(10.0, 14.0, 2.0)
    with pytest.raises(ValueError, match="greater than 1"):
        deck.stretch(20.0, 24.0, 0.9)


def test_stretched_says_how_long_the_tape_under_the_head_is_for_what_it_holds():
    deck = Deck(F)
    end = deck.stretch_patch(6.0, 1.5, back_in_step=3.0)
    assert [float(deck.stretched(t)) for t in (2.0, 5.9, 6.1, 10.0, end - 0.1, end + 0.1, 30.0)] == [1, 1, 1.5, 1.5, 1.5, 1, 1]
    assert float(Deck(F).stretched(4.0)) == 1.0


def test_stretch_patch_adds_a_whole_number_of_lines():
    deck = Deck(F)
    end = deck.stretch_patch(8.0, 1.5, back_in_step=3.0)       # six recorded lines, half as long again
    assert end == pytest.approx(8.0 + 9.0)                     # the playback time at which the patch has been read
    assert deck.lag(end) == pytest.approx(3.0) and deck.lag(8.0) == pytest.approx(0.0)
    assert deck.place(14.0) - deck.place(8.0) == pytest.approx(9.0)


def test_fast_tape_slides_the_stripes_out_from_under_the_head():
    deck = Deck(F)
    end = deck.fast_tape(9.0, 2.0, stripes=2, ramp=1.0)
    assert end == pytest.approx(9.0 + 1.0 + 8.0 + 1.0)         # 2 stripes = 9 lines of extra tape: half in each ramp, 8 in the hold
    assert deck.slip(9.0) == 0 and deck.slip(end) == 2 and deck.off_track(end) == pytest.approx(0.0, abs=1e-9)
    t = np.linspace(9.0, end, 2001)
    slip = deck.slip(t)
    assert set(np.unique(slip)) == {0.0, 1.0, 2.0} and np.all(np.diff(slip) >= 0)
    i = int(np.argmax(slip >= 1))                              # between t[i - 1] and t[i] the head is half-way between two stripes
    assert abs(float(deck.off_track(t[i - 1]))) > 0.49 and deck.quality(t[i - 1]) == 0.0
    assert deck.tape_time(t[i]) - deck.tape_time(t[i - 1]) == pytest.approx(F, abs=0.01)    # it lands on the next stripe, one field on
    assert deck.lag(end + 3.0) == pytest.approx(-2 * F)        # two fields were skipped
    assert np.allclose(deck.sweep(t), np.mod(t / F, 1.0))      # the drum never changed


@pytest.mark.parametrize("factor, stripes", [(2.0, 2), (1.25, 1), (3.0, 4)])
def test_fast_tape_ends_centred_on_a_stripe_whatever_the_speed(factor, stripes):
    deck = Deck(F)
    end = deck.fast_tape(3.0, factor, stripes=stripes)
    assert deck.slip(end + 2.0) == stripes and deck.off_track(end + 2.0) == pytest.approx(0.0, abs=1e-9)
    assert deck.quality(end + 2.0) == 1.0


@pytest.mark.parametrize("factor, after", [(2.0, 14.0), (1.25, 9.3), (3.0, 30.0), (2.0, 5.2)])
def test_settle_tape_brings_the_tape_back_a_whole_number_of_drum_turns_ahead(factor, after):
    deck = Deck(F)
    deck.tape.ramp(4.0, 5.0, factor)                              # the tape runs away...
    end = deck.settle_tape(after)                                 # ...and is brought back, no sooner than `after`
    assert end >= after + 1.0 and end < after + 1.0 + 2 * F / (factor - 1.0) + 1e-9  # at the first chance, after a ramp of one line
    assert float(deck.tape.at(end)) == 1.0 and float(deck.tape.at(after)) == pytest.approx(factor)
    slip = float(deck.slip(end))
    assert slip >= 2 and slip % 2 == 0                            # two stripes to a turn: each head is back on its own stripes
    assert float(deck.off_track(end)) == pytest.approx(0.0, abs=1e-9)
    assert float(deck.off_track(end + 20.0)) == pytest.approx(0.0, abs=1e-9)         # and it stays there
    with pytest.raises(ValueError, match="not running ahead"):
        Deck(F).settle_tape(3.0)


def test_steady_tv_says_how_late_the_line_on_each_row_arrived():
    deck = Deck(F)
    end = deck.slow_drum(20.0, 0.5, back_in_step=1.0)
    tv = SteadyTV(MiniRaster(9), deck)
    assert [tv.lateness(row, 18.0) for row in range(tv.rows)] == pytest.approx([0.0] * tv.rows, abs=1e-9)
    done = 9.0 * np.ceil(end / 9.0) + 9.0                         # a whole picture after the drum is back to speed
    assert [tv.lateness(row, done) for row in range(tv.rows)] == pytest.approx([1.0] * tv.rows)
    assert tv.lateness(3, 2.0, since=1.5) is None                 # nothing painted on that row since then
    assert tv.bend(18.0) == 0.0 and tv.bend(done) == pytest.approx(0.0, abs=1e-9)
    wobbly = Deck(F)
    wobbly.wobble(0.0, [(0.1, F, 0.0)])
    assert 0.1 < SteadyTV(MiniRaster(9), wobbly).bend(27.0) <= 0.2          # the rows are spread by up to twice the wobble


def test_wobble_makes_lines_a_little_early_and_a_little_late():
    deck = Deck(F)
    deck.wobble(5.0, [(0.08, F, 0.0), (0.04, 3.7, 1.0)], ramp=2.0)
    assert deck.lag(5.0) == pytest.approx(0.0) and deck.lag(4.0) == 0.0
    t = np.linspace(7.0, 60.0, 5301)
    expected = 0.08 * np.sin(2 * np.pi * (t - 5.0) / F) + 0.04 * np.sin(2 * np.pi * (t - 5.0) / 3.7 + 1.0)
    assert np.allclose(deck.lag(t), expected)
    assert deck.lag(t).max() > 0.09 and deck.lag(t).min() < -0.09 and np.abs(deck.lag(t)).max() <= 0.12
    assert np.all(np.diff(deck.tape_time(np.linspace(0.0, 60.0, 6001))) > 0)       # the tape is never read backward
    assert np.abs(deck.lag(np.linspace(5.0, 7.0, 201))).max() <= 0.12              # and it eases in


def test_time_of_undoes_tape_time_with_every_fault_at_once():
    deck = Deck(F)
    end = deck.slow_drum(6.0, 0.5, back_in_step=3.0)
    deck.stretch(20.0, 26.0, 1.5)
    deck.wobble(end, [(0.1, F, 0.3)], ramp=1.0)
    t = np.linspace(-2.0, 45.0, 941)
    assert np.allclose(deck.time_of(deck.tape_time(t)), t, atol=1e-7)
    assert deck.time_of(3.25) == pytest.approx(3.25)


def test_deck_works_on_grids_of_times_at_once():
    deck = Deck(F)
    deck.stretch(6.0, 12.0, 1.5)
    deck.wobble(0.0, [(0.1, F, 0.0)], ramp=1.0)
    grid = np.linspace(0.0, 30.0, 60).reshape(6, 10)
    assert deck.tape_time(grid).shape == (6, 10)
    assert np.allclose(deck.tape_time(grid).ravel(), deck.tape_time(grid.ravel()))


# ------------------------------------------------------------------ off tape

def test_what_comes_off_the_tape_is_the_recording_read_at_tape_time():
    recording = MiniRaster(9)
    deck = Deck(recording.field_len)
    deck.slow_drum(5.0, 0.5, back_in_step=3.0)
    deck.wobble(20.0, [(0.1, 4.5, 0.0)], ramp=1.0)
    signal = OffTape(recording, deck)
    t = np.linspace(0.0, 40.0, 1601)
    assert np.allclose(signal.level(t), recording.level(deck.tape_time(t)))
    assert np.allclose(signal.burst_amp(t), recording.burst_amp(deck.tape_time(t)))
    assert signal.period == recording.period


def test_off_tape_waveform_puts_each_sync_edge_where_the_head_crosses_that_line():
    recording = LineLoop()
    deck = Deck(F)
    deck.slow_drum(4.0, 0.5, back_in_step=3.0)
    signal = OffTape(recording, deck)
    times, values = signal.waveform_vertices(2.0, 14.0)
    assert times[0] == pytest.approx(2.0) and times[-1] == pytest.approx(14.0) and np.all(np.diff(times) >= -1e-9)
    assert len(times) == len(values)
    for line in (3, 5, 6, 8):                                   # recorded line `line` begins with a drop to sync level
        when = float(deck.time_of(float(line)))
        drops = [t for t, a, b in zip(times[1:], values[:-1], values[1:]) if a == ntsc.IRE_BLANK and b == ntsc.IRE_SYNC]
        assert any(abs(t - when) < 1e-6 for t in drops), (line, when)
    probe = np.linspace(2.05, 13.95, 300)                       # between vertices the polyline is the signal itself
    assert np.allclose(np.interp(probe, *_strictly(times, values)), signal.level(probe), atol=1.5)
    spans = signal.burst_spans(2.0, 14.0)
    assert spans and all(b > a for a, b in spans)
    a, b = spans[0]
    assert deck.tape_time(a) % 1.0 == pytest.approx(ntsc.BURST_START) and deck.tape_time(b) % 1.0 == pytest.approx(ntsc.BURST_END)


def _strictly(times, values):
    """Nudge the doubled times at steps apart, so the polyline can be sampled as a function."""
    times = np.array(times, dtype=float)
    for i in range(1, len(times)):
        if times[i] <= times[i - 1]:
            times[i] = times[i - 1] + 1e-9
    return times, values


def test_off_tape_waveform_survives_the_head_crossing_between_stripes():
    recording = MiniRaster(9)
    deck = Deck(recording.field_len)
    end = deck.fast_tape(9.0, 2.0, stripes=2)
    signal = OffTape(recording, deck)
    times, values = signal.waveform_vertices(8.0, end + 2.0)
    assert np.all(np.isfinite(times)) and np.all(np.isfinite(values)) and np.all(np.diff(times) >= -1e-9)
    assert times[0] == pytest.approx(8.0) and times[-1] == pytest.approx(end + 2.0)
    noise = signal.noise_spans(8.0, end + 2.0)
    assert len(noise) == 2                                      # one stretch of noise for each stripe boundary crossed
    for a, b in noise:
        assert 8.0 < a < b < end + 2.0
        assert deck.quality((a + b) / 2) < 1.0 and deck.quality(a - 0.05) == 1.0 and deck.quality(b + 0.05) == 1.0
        assert abs(float(deck.off_track(a))) == pytest.approx(Deck.GOOD, abs=1e-3)
    assert signal.noise_spans(0.0, 8.0) == []
    assert float(signal.noise((noise[0][0] + noise[0][1]) / 2)) == 1.0 and float(signal.noise(2.0)) == 0.0


# ------------------------------------------------------------ the television

def test_steady_tv_with_a_perfect_tape_paints_chapter_one_s_picture():
    raster = MiniRaster(9)
    tv = SteadyTV(raster, Deck(raster.field_len))
    for tau, exposure in ((13.3, 0.0), (20.0, 0.0), (31.7, 4.0), (40.0, 9.0)):
        assert np.allclose(tv.phosphor(tau, 96, t_start=1.0, exposure=exposure),
                           raster.phosphor(tau, 96, t_start=1.0, exposure=exposure))
    t = np.linspace(0.0, 18.0, 721)
    assert np.allclose(tv.luma(t), raster.luma(t)) and np.allclose(tv.beam_x(t), raster.beam_x(t))
    assert np.array_equal(tv.beam_on(t), raster.beam_on(t)) and np.allclose(tv.beam_y(t), raster.beam_y(t))
    assert tv.rows == raster.rows and tv.persistence == raster.persistence and tv.period == raster.period


def test_steady_tv_paints_a_late_line_further_right():
    raster = MiniRaster(9)
    deck = Deck(raster.field_len)
    late = 0.1
    deck.wobble(-100.0, [(late, 1e9, np.pi / 2)], ramp=1.0)     # as good as a constant delay of a tenth of a line
    tv = SteadyTV(raster, deck)
    width = 400
    # With the shutter open for a whole picture the glow is the painted brightness times one constant.
    clean = raster.phosphor(40.0, width, t_start=1.0, exposure=9.0)
    shifted = tv.phosphor(40.0, width, t_start=1.0, exposure=9.0)
    row = 3                                                     # a full row: a ramp from black to white
    by = late / (AE - AS) * width                               # the same brightness now sits this many columns right
    cols = np.arange(int(by) + 3, width)
    assert clean[row].max() > 0.2
    assert np.allclose(shifted[row, cols], np.interp(cols - by, np.arange(width), clean[row]), atol=0.01 * clean[row].max())
    assert shifted[row, : int(by) - 3].max() < 1e-9             # and the gap between lines shows at the left as black
    t = np.linspace(2.0 + AS + late + 0.01, 2.0 + AE - 0.01, 50)
    assert np.allclose(tv.luma(t), raster.luma(t - late))


def test_steady_tv_keeps_its_own_beat_whatever_the_tape_does():
    raster = MiniRaster(9)
    deck = Deck(raster.field_len)
    deck.wobble(0.0, [(0.15, 4.5, 0.0)], ramp=1.0)
    tv = SteadyTV(raster, deck)
    t = np.linspace(0.0, 27.0, 1081)
    assert np.allclose(tv.beam_x(t), raster.beam_x(t)) and np.array_equal(tv.beam_on(t), raster.beam_on(t))
    assert not np.allclose(tv.level(t), raster.level(t))


# -------------------------------------------------------------------- writing

def test_tape_that_passed_the_head_before_recording_began_is_blank():
    writing, always = Writing(pitch=0.5, speed=0.3, since=10.0), Writing(pitch=0.5, speed=0.3)
    gone = float(writing.gone(10.0))                              # the length of tape that had gone by when recording began
    before = np.array([gone - 2.0, gone - 0.15])                  # (the second, half a line period before: a peak of the signal)
    after = np.array([gone + 0.15, gone + 0.75])                  # a quarter and five quarters of a swing after it began
    assert list(writing.mark(before)) == [0.0, 0.0]
    assert np.all(writing.mark(after) > 0.9)
    assert abs(float(always.mark(gone - 0.15))) > 0.9             # with no start given, the tape was always being written
    assert np.allclose(always.mark(after), writing.mark(after))


def test_marks_blur_away_when_the_signal_is_too_fast_for_the_tape_speed():
    writing = Writing(pitch=0.5, speed=0.3)
    assert writing.gone(10.0) == pytest.approx(3.0)
    assert float(writing.signal(0.5)) == pytest.approx(1.0)                # half a wiggle per line: a peak at half a line
    assert float(writing.mark(writing.gone(0.5))) == pytest.approx(float(writing.strength(0.5)))
    assert 0.9 < float(writing.strength(0.5)) <= 1.0                       # wide marks: nearly full strength
    writing.pitch.ramp(10.0, 12.0, 6.0)                                    # the signal speeds up twelve times
    assert float(writing.strength(14.0)) < 0.01                            # marks too small to make: nothing readable
    writing.tape.ramp(20.0, 22.0, 3.6)                                     # the tape speeds up to match
    assert 0.9 < float(writing.strength(25.0)) <= 1.0
    lengths = np.linspace(0.0, writing.gone(25.0), 400)
    assert np.all(np.abs(writing.mark(lengths)) <= 1.0)
    assert np.allclose(writing.written_at(writing.gone(np.array([3.0, 11.0, 21.0, 24.0]))), [3.0, 11.0, 21.0, 24.0])


def test_head_speed_is_the_drum_s_speed_and_quivers_with_the_small_errors():
    deck = Deck(F)
    assert float(deck.head_speed(3.0)) == pytest.approx(1.0)
    over = deck.slow_drum(4.0, 0.5, back_in_step=3.0)
    assert float(deck.head_speed(7.0)) == pytest.approx(0.5) and float(deck.head_speed(over + 1.0)) == pytest.approx(1.0)
    deck.wobble(over + 2.0, [(0.09, 4.5, 0.0)], ramp=1.0)
    t = np.linspace(over + 4.0, over + 13.0, 400, endpoint=False)      # two whole swings
    speed = deck.head_speed(t)
    assert speed.max() > 1.05 and speed.min() < 0.95                   # either side of the drum's speed...
    assert float(np.mean(speed)) == pytest.approx(1.0, abs=1e-3)       # ...and the drum's speed on average
    h = 1e-4                                                           # it is how fast the head moves along the recording
    assert speed == pytest.approx((deck.travel(t + h) - deck.travel(t - h)) / (2 * h), abs=1e-3)


# ------------------------------------------- for the corrector of part 3

def test_a_rate_can_start_with_a_total_already_run_up():
    rate = Rate(1.0, start=2.5)
    assert rate.total(0.0) == 2.5 and rate.total(4.0) == 6.5 and rate.total(-1.0) == 1.5
    rate.ramp(4.0, 6.0, 0.5)
    t = np.array([-3.0, 0.0, 3.0, 5.0, 9.0])
    assert np.allclose(rate.when(rate.total(t)), t)


def test_a_deck_can_run_ahead_of_the_clock_as_a_whole():
    deck = Deck(F, lead=1.5)
    t = np.linspace(-2.0, 20.0, 221)
    assert deck.lead == 1.5 and Deck(F).lead == 0.0
    assert np.allclose(deck.tape_time(t), t + 1.5) and np.allclose(deck.lag(t), -1.5)
    assert np.allclose(deck.time_of(t), t - 1.5)
    assert np.allclose(deck.off_track(t), 0.0)                              # still on its stripes...
    assert np.allclose(deck.sweep(t), np.mod((t + 1.5) / F, 1.0))           # ...and the drum is where the reading says it is


def test_fall_behind_is_one_slow_slip_that_recovers_by_itself():
    deck = Deck(F)
    over = deck.fall_behind(10.0, late=0.8, over=12.0)
    assert over == 22.0
    t = np.linspace(0.0, 30.0, 3001)
    lag = deck.lag(t)
    assert np.allclose(lag[t <= 10.0], 0.0) and np.allclose(lag[t >= 22.0], 0.0, atol=1e-12)
    assert lag.max() == pytest.approx(0.8, abs=1e-5) and t[np.argmax(lag)] == pytest.approx(16.0, abs=0.02)
    assert np.all(lag >= -1e-12)
    assert np.all(np.diff(deck.tape_time(t)) > 0)                           # the head never runs backward
    assert float(deck.head_speed(13.0)) < 0.9 and float(deck.head_speed(19.0)) > 1.1
    with pytest.raises(ValueError, match="backward"):
        deck.fall_behind(40.0, late=2.0, over=5.0)


def test_calm_takes_the_wobble_away():
    deck = Deck(F)
    deck.wobble(-50.0, [(0.1, 4.5, 0.3)], ramp=1.0)
    deck.calm(20.0, ramp=1.0)
    t = np.linspace(10.0, 19.9, 100)
    assert np.abs(deck.lag(t)).max() > 0.09                                 # as before, up to that moment
    after = np.linspace(21.0, 40.0, 200)
    assert np.allclose(deck.lag(after), 0.0, atol=1e-12)                    # and steady from a line later
    through = np.linspace(19.0, 22.0, 601)
    assert np.all(np.diff(deck.tape_time(through)) > 0)


def test_a_deck_hands_a_plot_its_unbroken_stretches_of_signal():
    deck = Deck(F)
    deck.fast_tape(9.0, 2.0, stripes=2)
    parts = deck.stretches(6.0, 20.0)
    assert len(parts) == 3                                                  # on its stripe, a stripe ahead, two ahead
    assert parts[0][0] == 6.0 and parts[-1][1] == 20.0
    for (a, b, s_a, s_b, to_time), nxt in zip(parts, parts[1:] + [None]):
        assert b > a and s_b > s_a
        mid = (a + b) / 2
        assert s_a < float(deck.tape_time(mid)) < s_b
        assert float(to_time(np.array([float(deck.tape_time(mid))]))[0]) == pytest.approx(mid, abs=1e-7)
        if nxt is not None:
            assert nxt[0] == b and nxt[2] == pytest.approx(s_b + F, abs=1e-6)        # the next stripe is a field further on
    assert Deck(F).noise_spans(0.0, 9.0) == []
    spans = deck.noise_spans(6.0, 20.0)
    assert len(spans) == 2 and all(float(deck.quality((a + b) / 2)) < 1.0 for a, b in spans)


# ---------------------------------------------------------------- lost signal (dropouts)

def test_a_scratch_loses_one_recorded_stretch_and_it_is_missing_whenever_that_stretch_is_read():
    deck = Deck(F)
    assert deck.lose(10.45, 10.75).s0 == 10.45
    assert deck.noise_spans(9.0, 12.0) == [(pytest.approx(10.45), pytest.approx(10.75))]
    assert deck.noise_spans(0.0, 9.0) == [] and deck.noise_spans(10.6, 10.7) == [(10.6, 10.7)]
    assert list(deck.lost(np.array([10.44, 10.46, 10.74, 10.76]))) == [False, True, True, False]
    early = Deck(F, lead=1.5)                                   # a machine running ahead reads it that much sooner
    early.lose(10.45, 10.75)
    assert early.noise_spans(0.0, 20.0) == [(pytest.approx(8.95), pytest.approx(9.25))]
    assert bool(early.lost(9.1)) and not bool(early.lost(10.6))
    wobbly = Deck(F)                                            # and a wobbling one whenever the wobble brings it round
    wobbly.wobble(-50.0, [(0.1, 4.0, 0.3)], ramp=1.0)
    wobbly.lose(10.45, 10.75)
    (a, b), = wobbly.noise_spans(9.0, 12.0)
    assert a == pytest.approx(float(wobbly.time_of(10.45))) and b == pytest.approx(float(wobbly.time_of(10.75)))
    with pytest.raises(ValueError, match="ends before it begins"):
        deck.lose(3.0, 2.5)


def test_a_scratch_can_come_round_again_and_again_and_can_be_brought_to_an_end():
    deck = Deck(F)
    loss = deck.lose(1.45, 1.75, every=3.0)
    spans = deck.noise_spans(0.0, 9.0)
    assert [a for a, _ in spans] == pytest.approx([1.45, 4.45, 7.45]) and [b for _, b in spans] == pytest.approx([1.75, 4.75, 7.75])
    assert deck.noise_spans(-9.0, 1.0) == []                    # it begins with its first stretch
    assert list(deck.lost(np.array([1.5, 2.5, 4.5, 5.5, 301.5]))) == [True, False, True, False, True]
    loss.until = 4.6                                            # no stretch begins from here on; one already begun is finished
    assert [a for a, _ in deck.noise_spans(0.0, 9.0)] == pytest.approx([1.45, 4.45])
    assert list(deck.lost(np.array([4.7, 7.5]))) == [True, False]
    with pytest.raises(ValueError, match="longer than"):
        deck.lose(0.0, 3.5, every=3.0)


def test_lost_signal_adds_to_what_a_wandering_head_loses():
    deck = Deck(F)
    end = deck.fast_tape(6.0, 2.0, 2)                           # the tape ends two stripes ahead: the head reads 9 lines on
    before = deck.noise_spans(0.0, end + 4.0)
    assert len(before) >= 2
    start = float(deck.tape_time(end + 2.2))
    assert start == pytest.approx(end + 2.2 + 2 * F)
    deck.lose(start, start + 0.3)
    after = deck.noise_spans(0.0, end + 4.0)
    assert after[:-1] == before and after[-1] == (pytest.approx(end + 2.2), pytest.approx(end + 2.5))
    assert all(a1 >= b0 for (_, b0), (a1, _) in zip(after[:-1], after[1:]))


def test_lost_signal_paints_nothing_on_the_screen():
    line = LineLoop(picture=POST)
    deck = Deck(F)
    deck.lose(10.45, 10.75)
    signal = OffTape(line, deck)
    whole = OffTape(line, Deck(F))
    t = np.linspace(10.46, 10.74, 15)
    assert float(whole.brightness(t).max()) == 1.0              # the post is in there...
    assert np.all(signal.brightness(t) == 0.0)                  # ...and none of it is painted
    elsewhere = np.linspace(9.0, 10.44, 50)
    assert np.array_equal(signal.brightness(elsewhere), whole.brightness(elsewhere))
    assert np.array_equal(signal.level(t), whole.level(t))      # (what was recorded is unchanged: it just cannot be read)
