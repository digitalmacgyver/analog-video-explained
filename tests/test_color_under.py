"""A home video recorder as a model: a carrier whose speed follows the picture signal, weak tape, and the color's slide."""

import math

import numpy as np
import pytest

from avlib import color_under as cu
from avlib import ntsc, rf
from avlib.raster import AE, AS, POST, LineLoop, MiniRaster

LINE = LineLoop(burst=False)                # part 1's toy line: black at the left to white at the right
SLOW, FAST = 12.0, 36.0                     # the toy carrier: waves in a line at the sync tip's speed and at white's


def off(t0, t1, n):
    """`n` moments from t0 to t1, none of them exactly on an edge of the signal."""
    return np.linspace(t0, t1, n) * (1 - 1e-7) + 3.1e-5


def same(a, b, tol=1e-9):
    """Two bands in the same place, give or take rounding."""
    return all(abs(x - y) <= tol for x, y in zip((a.foot_low, a.low, a.high, a.foot_high), (b.foot_low, b.low, b.high, b.foot_high)))


def carrier(signal=LINE, tape=None, **more):
    return cu.SpeedCarrier(signal, SLOW, FAST, tape=tape, **more)


# --------------------------------------------- the carrier's speed and the level

def test_the_carrier_s_speed_at_the_sync_tip_and_at_white_are_the_two_the_sources_give():
    # vhs-decode format_defs/vhs.py; Sencore Tech Tip 189; U.S. patent 5,606,423 (web_color_under 01, 02, 04).
    assert float(cu.speed_of(ntsc.IRE_SYNC)) == 3.4 == cu.SYNC_TIP_MHZ
    assert float(cu.speed_of(ntsc.IRE_WHITE)) == 4.4 == cu.WHITE_MHZ
    assert float(cu.speed_of(ntsc.IRE_BLANK)) == pytest.approx(3.4 + 40 / 140)
    assert float(cu.speed_of(ntsc.IRE_BLACK)) == pytest.approx(3.7393, abs=1e-4)      # the patent's "about 3.7 MHz"


def test_every_level_between_maps_in_a_straight_line_and_level_of_undoes_it():
    ire = np.linspace(-40.0, 100.0, 57)
    speeds = cu.speed_of(ire)
    assert np.all(np.diff(speeds) > 0)                                      # brighter is faster
    assert np.allclose(np.diff(speeds), 1.0 / 56)                           # one megahertz in 56 equal steps: a straight line
    assert np.allclose(cu.level_of(speeds), ire)
    assert float(cu.level_of(3.9)) == pytest.approx(30.0)                   # half-way between the two speeds, half-way up


def test_the_real_carrier_makes_hundreds_of_waves_in_a_line_and_swings_by_less_than_a_third():
    assert cu.waves_per_line(cu.SYNC_TIP_MHZ) == pytest.approx(216.09, abs=0.01)
    assert cu.waves_per_line(cu.WHITE_MHZ) == pytest.approx(279.65, abs=0.01)
    assert cu.REAL_SWING == pytest.approx(4.4 / 3.4) and 1.29 < cu.REAL_SWING < 1.30


# ------------------------------------------------------------- the toy carrier

def test_the_toy_carrier_s_speed_follows_the_signal_in_the_same_straight_line():
    c = carrier()
    assert float(c.cycles(0.02)) == SLOW                                    # in the sync pulse: slowest
    assert float(c.cycles(AE - 1e-9)) == pytest.approx(FAST, abs=1e-5)      # the white end of the line: fastest
    assert float(c.cycles(0.10)) == pytest.approx(SLOW + (FAST - SLOW) * 40 / 140)      # on the back porch
    t = off(0.0, 3.0, 1201)
    assert np.allclose(c.cycles(t), SLOW + (FAST - SLOW) * (LINE.level(t) + 40) / 140)
    assert np.allclose(c.mhz(t), cu.speed_of(LINE.level(t)))                # where it would be on the real map
    assert c.rest == pytest.approx(float(c.cycles(0.10)))                   # a plain carrier runs at the porch's speed


def test_the_carrier_s_phase_is_the_exact_running_total_of_its_speed():
    c = carrier()
    # Waves in one whole line, worked out by hand: the sync pulse at -40, the porches at 0, a ramp from 7.5 to 100.
    mean = -40 * ntsc.SYNC_END + (7.5 + 100) / 2 * (AE - AS)
    in_a_line = SLOW + (FAST - SLOW) * (mean + 40) / 140
    assert float(c.phase(0.0)) == 0.0
    assert float(c.phase(1.0)) == pytest.approx(in_a_line, abs=1e-12)
    for tau in (0.3, 1.7, 5.05, -2.4):
        assert float(c.phase(tau + 1.0) - c.phase(tau)) == pytest.approx(in_a_line, abs=1e-9)
    t = off(0.0, 2.0, 4001)
    assert np.all(np.diff(c.phase(t)) > 0)                                  # it only ever runs forward
    h = 1e-6
    steady = off(0.2, 0.9, 71)                                              # clear of the signal's edges
    assert np.allclose((c.phase(steady + h) - c.phase(steady - h)) / (2 * h), c.cycles(steady), rtol=1e-6)
    # By hand again: half-way up the ramp the phase is what the sync, the porch and half the ramp have added up to.
    middle = (AS + AE) / 2
    porch, ramp0, ramp_mid = c.cycles_of(0.0), c.cycles_of(7.5), c.cycles_of((7.5 + 100) / 2)
    expected = SLOW * ntsc.SYNC_END + porch * (AS - ntsc.SYNC_END) + (ramp0 + ramp_mid) / 2 * (middle - AS)
    assert float(c.phase(middle)) == pytest.approx(expected, abs=1e-12)


def test_a_carrier_is_plain_until_the_signal_takes_hold_of_its_speed():
    c = carrier(following=False)
    assert np.allclose(c.cycles(off(0.0, 50.0, 301)), c.rest)               # left alone it stays plain
    assert c.follow_from(10.0, over=2.0) == 12.0
    before = off(0.0, 9.99, 401)
    assert np.all(c.depth(before) == 0.0) and np.allclose(c.phase(before), c.rest * before)
    assert float(c.depth(11.0)) == pytest.approx(0.5) and float(c.depth(12.0)) == 1.0
    assert float(c.cycles(11.02)) == pytest.approx(c.rest + float(c.depth(11.02)) * (SLOW - c.rest))     # part-way, in a sync pulse
    assert c.rest - 0.55 * (c.rest - SLOW) < float(c.cycles(11.02)) < c.rest - 0.45 * (c.rest - SLOW)
    after = off(12.0, 15.0, 401)
    assert np.allclose(c.cycles(after), c.cycles_of(LINE.level(after)))
    whole = off(9.0, 14.0, 20001)
    assert np.all(np.diff(c.phase(whole)) > 0)
    assert np.max(np.abs(np.diff(c.phase(whole)))) < FAST * 5.0 / 20000 * 1.01      # no jump anywhere: it is one unbroken wave
    h = 1e-6
    during = off(10.2, 10.9, 15)                                            # in the ramp of line 10, while it takes hold
    assert np.allclose((c.phase(during + h) - c.phase(during - h)) / (2 * h), c.cycles(during), rtol=1e-6)
    line = float(c.phase(14.0) - c.phase(13.0))
    assert line == pytest.approx(float(carrier().phase(1.0)), abs=1e-9)      # and afterwards a line holds what it always does


def test_the_wave_keeps_its_height_and_crowds_together_where_the_picture_is_bright():
    c = carrier()
    times, wave = c.wave_vertices(0.0, 2.0)
    assert times[0] == 0.0 and times[-1] == 2.0 and np.all(np.diff(times) > 0)
    assert np.allclose(wave, c.wave(times)) and np.max(np.abs(wave)) <= 1.0 + 1e-12
    assert np.max(wave) > 0.99 and np.min(wave) < -0.99                     # full height all the way along
    assert len(times) >= 2 * FAST * 12                                      # enough points to draw the fastest waves round
    crossings = c.crossings(0.0, 1.0)
    assert np.allclose(c.wave(crossings), 0.0, atol=1e-9)
    assert len(crossings) == math.floor(2 * float(c.phase(1.0))) + 1        # two to a wave, counting the one at the start
    gaps = np.diff(crossings)
    in_ramp = (crossings[:-1] > AS) & (crossings[1:] < AE)
    assert np.all(np.diff(gaps[in_ramp]) < 0)                               # closer and closer as the line brightens
    assert gaps[in_ramp][-1] == pytest.approx(0.5 / FAST, rel=0.05)         # at white: half a wave of the fast speed
    assert gaps[0] == pytest.approx(0.5 / SLOW, rel=1e-9)                   # in the sync pulse: half a wave of the slow one


# ------------------------------------------------------- reading the speed back

def test_reading_the_carrier_s_speed_back_returns_the_picture_signal():
    for signal in (LINE, LineLoop(burst=False, picture=POST), MiniRaster(9, picture=POST)):
        c = carrier(signal)
        t = off(0.0, 2.5 * signal.period, 2001)
        assert np.allclose(c.read(t), signal.level(t), atol=1e-9)


def test_counting_the_time_between_zero_crossings_gives_the_same_reading():
    c = carrier()
    when, levels = c.counted(0.0, 3.0)
    assert len(when) == len(levels) > 60
    crossings = c.crossings(0.0, 3.0)
    assert np.allclose(when, (crossings[:-1] + crossings[1:]) / 2)
    whole = [i for i in range(len(when)) if AS < crossings[i] % 1.0 < crossings[i + 1] % 1.0 < AE
             and math.floor(crossings[i]) == math.floor(crossings[i + 1])]  # half-waves that lie wholly on a ramp
    assert len(whole) > 40
    assert np.allclose(levels[whole], LINE.level(when[whole]), atol=1e-6)   # the level in the middle of each, exactly
    flat = carrier(LineLoop(burst=False, picture=POST))
    when, levels = flat.counted(0.2, 0.4)                                   # on the flat gray beside the post
    assert np.allclose(levels, 35.0, atol=1e-6)


# -------------------------------------------------------------------- the tape

def test_a_weak_patch_comes_round_on_every_line_and_gives_back_half():
    tape = cu.Tape(start=0.5, end=0.7, weak=0.5, worn=True)
    assert float(tape.strength(0.6)) == 0.5 and float(tape.strength(7.6)) == 0.5
    assert float(tape.strength(0.49)) == 1.0 and float(tape.strength(0.71)) == 1.0 and float(tape.strength(3.2)) == 1.0
    assert tape.patches(0.0, 2.0) == [(0.5, 0.7), (1.5, 1.7)]
    assert tape.patches(0.6, 1.55) == [(0.6, 0.7), (1.5, 1.55)]             # cut off at the ends asked for
    assert bool(tape.in_patch(4.5)) and not bool(tape.in_patch(4.7))        # an edge belongs to what follows it


def test_a_patch_wears_in_and_is_mended_when_told():
    tape = cu.Tape(start=0.5, end=0.7, weak=0.5)
    assert np.all(tape.strength(off(0.0, 30.0, 601)) == 1.0)                # good tape until told otherwise
    assert tape.weaken(10.0, over=2.0) == 12.0
    assert float(tape.strength(9.6)) == 1.0 and float(tape.depth(9.6)) == 0.0
    assert float(tape.depth(11.0)) == pytest.approx(0.5) and float(tape.strength(10.6)) < 1.0
    assert float(tape.strength(11.6)) == pytest.approx(1.0 - float(tape.depth(11.6)) * 0.5)
    assert float(tape.strength(12.6)) == 0.5 and float(tape.strength(12.4)) == 1.0
    assert tape.mend(20.0, over=1.0) == 21.0
    assert float(tape.strength(19.6)) == 0.5 and float(tape.strength(21.6)) == 1.0
    assert tape.busy() == [(10.0, 12.0), (20.0, 21.0)]
    with pytest.raises(ValueError):
        tape.weaken(20.5, over=1.0)                                         # still mending


def test_weak_tape_halves_the_carrier_s_strength_and_moves_none_of_its_crossings():
    tape = cu.Tape(start=0.5, end=0.7, weak=0.5, worn=True)
    good, worn = carrier(), carrier(tape=tape)
    inside, outside = off(0.51, 0.69, 301), off(0.05, 0.45, 301)
    assert np.all(worn.strength(inside) == 0.5) and np.all(worn.strength(outside) == 1.0)
    assert np.allclose(worn.wave(inside), 0.5 * good.wave(inside), atol=1e-12)
    assert np.allclose(worn.wave(outside), good.wave(outside), atol=1e-12)
    assert np.array_equal(worn.crossings(0.0, 3.0), good.crossings(0.0, 3.0))      # the same moments, to the last digit
    assert np.array_equal(worn.counted(0.0, 3.0)[1], good.counted(0.0, 3.0)[1])    # so the same reading
    t = off(0.0, 3.0, 1501)
    assert np.allclose(worn.read(t), LINE.level(t), atol=1e-9)              # what is read back is unchanged
    times, wave = worn.wave_vertices(0.0, 1.0)                              # and the drawn wave steps down sharply at the patch
    assert np.any(np.abs(times - 0.5) < 1e-6) and np.any(np.abs(times - 0.7) < 1e-6)


def test_a_signal_recorded_as_it_is_comes_back_halved_over_the_same_patch():
    tape = cu.Tape(start=0.5, end=0.7, weak=0.5, worn=True)
    direct = cu.Direct(LINE, tape)
    inside, outside = off(0.51, 0.69, 301), off(0.05, 0.45, 301)
    height = lambda level: level - ntsc.IRE_SYNC                             # noqa: E731  (above the bottom of the sync pulse)
    assert np.allclose(height(direct.level(inside)), 0.5 * height(LINE.level(inside)))
    assert np.allclose(direct.level(outside), LINE.level(outside))
    assert float(direct.level(0.6)) == pytest.approx(-40 + 0.5 * (float(LINE.level(0.6)) + 40))
    times, values = direct.waveform_vertices(0.25, 2.5)
    assert times[0] == 0.25 and times[-1] == 2.5 and np.all(np.diff(times) >= 0)
    probe = off(0.25, 2.49, 997)
    assert np.allclose(np.interp(probe, times, values), direct.level(probe), atol=1e-4)
    assert direct.burst_spans(0.0, 2.0) == []
    weaker = cu.Direct(LINE, cu.Tape(0.5, 0.7, weak=0.25, worn=True))
    assert float(height(weaker.level(0.6))) == pytest.approx(0.25 * float(height(LINE.level(0.6))))


def test_what_is_drawn_while_a_patch_wears_in_follows_the_model():
    tape = cu.Tape(start=0.5, end=0.7, weak=0.5)
    tape.weaken(3.0, over=2.0)
    direct = cu.Direct(LINE, tape)
    times, values = direct.waveform_vertices(2.0, 6.0)
    probe = off(2.0, 5.99, 1999)
    assert np.allclose(np.interp(probe, times, values), direct.level(probe), atol=0.2)
    assert float(direct.level(2.6)) == float(LINE.level(2.6)) and float(direct.level(5.6)) < float(LINE.level(5.6))


# ------------------------------------------------- a television painting either

def test_a_television_paints_what_it_is_given_on_its_own_scan():
    tape = cu.Tape(start=0.5, end=0.7, weak=0.5, worn=True)
    dimmed = cu.Painted(LINE, cu.Direct(LINE, tape))
    read = cu.Painted(LINE, cu.Reading(carrier(tape=tape)))
    assert (dimmed.rows, dimmed.period, dimmed.persistence) == (LINE.rows, LINE.period, LINE.persistence)
    for tau in (0.2, 0.6, 0.9, 3.6):
        assert float(dimmed.beam_x(tau)) == float(LINE.beam_x(tau)) and float(dimmed.beam_y(tau)) == float(LINE.beam_y(tau))
    assert float(read.luma(0.6)) == pytest.approx(float(LINE.luma(0.6)))    # read from the carrier's speed: as recorded
    assert float(dimmed.luma(0.6)) < 0.5 * float(LINE.luma(0.6))            # recorded as it is: dim over the patch
    assert float(dimmed.luma(0.3)) == pytest.approx(float(LINE.luma(0.3))) and float(dimmed.luma(0.05)) == 0.0
    glow_read, glow_dim, glow = read.phosphor(0.95, 64), dimmed.phosphor(0.95, 64), LINE.phosphor(0.95, 64)
    assert glow_read.shape == glow.shape and np.allclose(glow_read, glow)
    patch = slice(30, 36)                                                   # the part of the row painted over the patch
    assert np.all(glow_dim[LINE.row, patch] < 0.6 * glow[LINE.row, patch])
    assert np.allclose(glow_dim[LINE.row, :20], glow[LINE.row, :20])
    times, values = read.waveform_vertices(0.0, 2.0)
    assert np.allclose(np.interp(off(0.0, 1.99, 499), times, values), LINE.level(off(0.0, 1.99, 499)), atol=1e-4)
    assert read.burst_spans(0.0, 2.0) == []


def test_a_recorder_is_one_tape_with_the_signal_on_it_both_ways():
    machine = cu.Recorder(LINE, SLOW, FAST, weak=0.25, worn=True)
    assert machine.scan is LINE and machine.direct.tape is machine.tape and machine.carrier.tape is machine.tape
    assert machine.reading.carrier is machine.carrier
    assert machine.tv_direct.source is machine.direct and machine.tv_read.source is machine.reading
    assert (machine.tape.start, machine.tape.end, machine.tape.weak) == (*cu.PATCH, 0.25)
    assert ntsc.ACTIVE_START < cu.PATCH[0] < cu.PATCH[1] < ntsc.ACTIVE_END     # the patch lies inside the picture part of a line
    inside = sum(cu.PATCH) / 2
    assert float(machine.carrier.strength(inside)) == 0.25                    # the one patch weakens both recordings...
    assert float(machine.direct.level(inside)) == pytest.approx(-40 + 0.25 * (float(LINE.level(inside)) + 40))
    assert float(machine.tv_read.level(inside)) == pytest.approx(float(LINE.level(inside)))     # ...and spoils only one
    fresh = cu.Recorder(LINE, SLOW, FAST, weak=0.5, following=False)
    assert float(fresh.tape.strength(inside)) == 1.0 and float(fresh.carrier.depth(5.0)) == 0.0


# -------------------------------------------------------------------- the maps

def test_the_color_sits_where_the_standard_puts_it_and_is_moved_to_forty_times_the_line_rate():
    assert cu.COLOR_MHZ == pytest.approx(3.579545, abs=1e-6)                # SMPTE 170M
    assert cu.COLOR_UNDER_MHZ == pytest.approx(0.629371, abs=1e-6)          # 40 times the line rate (vhs-decode, Sencore)
    assert cu.COLOR_UNDER_MHZ == pytest.approx(40 * ntsc.FH_HZ / 1e6)
    assert cu.SLIDE == pytest.approx(-2.950175, abs=1e-6) and cu.SLIDE == cu.COLOR_UNDER_MHZ - cu.COLOR_MHZ


def test_the_signal_s_bands_are_the_broadcast_ones_and_what_a_home_tape_keeps_of_them():
    signal = cu.signal_bands()
    assert (signal["brightness"].foot_low, signal["brightness"].high) == (0.0, 4.2)        # Ennes pp.60-61
    assert signal["nothing"].width == 0.0 and signal["nothing"].foot_low == 0.0             # what is carried before any of it is
    assert (signal["kept"].foot_low, signal["kept"].high) == (0.0, 3.0)                     # 240 of 330 lines
    assert signal["kept"].foot_high < cu.COLOR_MHZ - cu.COLOR_KEPT                          # the color is wholly in the part left out
    assert same(signal["color"], rf.channel_bands()["color"].moved(-rf.PICTURE_UP))         # appendix E's, from the slow end
    kept = signal["color kept"]
    assert kept.centre == pytest.approx(cu.COLOR_MHZ) and kept.high - kept.low == pytest.approx(2 * 0.5)       # patent: 500 kHz a side
    assert signal["color"].foot_low <= kept.foot_low and kept.foot_high <= signal["color"].foot_high


def test_slid_down_the_color_lies_wholly_below_the_brightness_carrier_s_band_and_inside_the_road():
    signal, tape = cu.signal_bands(), cu.tape_bands()
    under = signal["color kept"].moved(cu.SLIDE)
    assert same(under, tape["color"])
    assert under.centre == pytest.approx(cu.COLOR_UNDER_MHZ)
    assert (under.low, under.high) == pytest.approx((0.129371, 1.129371), abs=1e-6)
    assert under.foot_high < tape["brightness"].foot_low == 1.2             # wholly under the brightness: "color under"
    assert tape["road"].foot_low < under.foot_low                           # and inside what the tape can hold
    assert same(under.moved(-cu.SLIDE), signal["color kept"], tol=1e-12)    # slid back up, it is where it began


def test_the_brightness_carrier_s_band_fits_a_home_tape_s_road_with_little_to_spare():
    tape = cu.tape_bands()
    b = tape["brightness"]
    bare = tape["bare carrier"]                                             # before it is given any of the picture to carry
    assert (bare.foot_low, bare.low, bare.high, bare.foot_high) == (cu.SYNC_TIP_MHZ, cu.SYNC_TIP_MHZ, cu.WHITE_MHZ, cu.WHITE_MHZ)
    assert (b.foot_low, b.low, b.high, b.foot_high) == (1.2, cu.SYNC_TIP_MHZ, cu.WHITE_MHZ, 6.4)       # patent 5,606,423
    assert (tape["road"].low, tape["road"].high) == (0.0, 7.0)              # Ampex Table 1: consumer video, 7 MHz
    assert tape["studio road"].high == 15.0 > 2 * tape["road"].high         # a studio machine: more than twice the room
    assert tape["road"].low < b.foot_low and b.foot_high < tape["road"].high
    assert b.width > 0.7 * tape["road"].width                               # it takes most of the road
    assert tape["road"].high > cu.signal_bands()["brightness"].foot_high    # the bare signal would fit; on its carrier it does not


def test_the_color_s_slide_goes_down_and_comes_back_as_it_went():
    down = cu.color_slide()
    assert same(down.first, cu.signal_bands()["color kept"])
    end = down.move(10.0, cu.SLIDE, over=4.0)
    assert end == 14.0 and same(down(9.0), down.first) and same(down(end), cu.tape_bands()["color"])
    assert down.offset(12.0) == pytest.approx(cu.SLIDE / 2) and down.offset(end) == pytest.approx(cu.SLIDE)
    assert down(12.0).width == pytest.approx(down.first.width)              # the same shape all the way
    back = cu.color_slide(on_tape=True)
    assert same(back.first, cu.tape_bands()["color"])
    back.move(20.0, -cu.SLIDE, over=4.0)
    assert same(back.final, cu.signal_bands()["color kept"], tol=1e-12)


# ------------------------------------------------------------- bad arguments

@pytest.mark.parametrize("bad", [dict(slow=0.0, fast=10.0), dict(slow=-3.0, fast=10.0), dict(slow=12.0, fast=12.0),
                                 dict(slow=12.0, fast=6.0)])
def test_a_carrier_refuses_nonsense(bad):
    with pytest.raises(ValueError):
        cu.SpeedCarrier(LINE, **bad)
    with pytest.raises(ValueError):
        carrier().follow_from(5.0, over=0.0)


@pytest.mark.parametrize("bad", [dict(start=0.7, end=0.5), dict(start=0.5, end=1.5), dict(weak=0.0), dict(weak=1.0),
                                 dict(weak=-0.5), dict(every=0.0)])
def test_a_tape_refuses_nonsense(bad):
    with pytest.raises(ValueError):
        cu.Tape(**{"start": 0.5, "end": 0.7, **bad})
    with pytest.raises(ValueError):
        cu.Tape(0.5, 0.7).weaken(3.0, over=0.0)
