"""Radio as a model: a carrier whose strength follows a signal, the channel table, a tuner, and the map of one channel."""

import math

import numpy as np
import pytest

from avlib import ntsc, rf
from avlib.raster import AE, AS, POST, RAMP, LineLoop, MiniRaster

LINE = LineLoop()                           # part 1's toy line: black at the left to white at the right


def off(t0, t1, n):
    """`n` moments from t0 to t1, none of them exactly on an edge of the signal."""
    return np.linspace(t0, t1, n) * (1 - 1e-7) + 3.1e-5


def same(a, b, tol=1e-9):
    """Two bands in the same place, give or take rounding."""
    return all(abs(x - y) <= tol for x, y in zip((a.foot_low, a.low, a.high, a.foot_high), (b.foot_low, b.low, b.high, b.foot_high)))


def station(channel, picture=RAMP, cycles=30.0, lines=None, **more):
    signal = LineLoop(picture=picture) if lines is None else MiniRaster(lines, picture=picture)
    return rf.Station(channel, signal, rf.toy_cycles(channel, cycles), **more)


def town(lines=None):
    """The toy town of the video: stations on channels 2, 4 and 5."""
    return [station(2, RAMP, lines=lines), station(4, rf.STEPS, lines=lines), station(5, rf.TWIN, lines=lines)]


# ------------------------------------------------- strength and signal level

def test_strength_is_the_fcc_s_scale_of_carrier_against_signal_level():
    # 47 CFR 73.681, note to "IRE standard scale": zero carrier 120, white 100 = 12.5%, blanking 0 = 75%, sync -40 = 100%.
    assert float(rf.strength(ntsc.IRE_SYNC)) == 1.0 == rf.AT_SYNC
    assert float(rf.strength(ntsc.IRE_BLANK)) == 0.75 == rf.AT_BLANKING
    assert float(rf.strength(ntsc.IRE_WHITE)) == 0.125 == rf.AT_WHITE
    assert float(rf.strength(rf.ZERO_CARRIER_IRE)) == 0.0 and rf.ZERO_CARRIER_IRE == 120.0
    assert float(rf.strength(ntsc.IRE_BLACK)) == pytest.approx(0.703125)


def test_brighter_is_weaker_and_level_of_undoes_strength():
    ire = np.linspace(-40.0, 100.0, 57)
    assert np.all(np.diff(rf.strength(ire)) < 0)                            # upside down: the brighter, the weaker
    assert np.allclose(rf.level_of(rf.strength(ire)), ire)
    assert float(rf.level_of(0.75)) == 0.0


# ------------------------------------------------------------------ carrier

def test_a_carrier_s_strength_follows_the_signal_upside_down():
    carrier = rf.Carrier(LINE, cycles=30)
    assert float(carrier.strength(0.02)) == 1.0                             # in the sync pulse: as strong as it gets
    assert float(carrier.strength(0.10)) == 0.75                            # on the back porch
    assert float(carrier.strength(AE - 1e-9)) == pytest.approx(0.125, abs=1e-6)     # the white end of the line: weakest
    assert float(carrier.strength(AS)) == pytest.approx(0.703125)           # black, where the picture begins
    t = np.linspace(0.0, 3.0, 1201)
    assert np.allclose(carrier.strength(t), rf.strength(LINE.level(t)))
    assert np.allclose(carrier.recovered(t), LINE.level(t))                 # what a receiver reads back off the outline


def test_the_outline_is_the_signal_s_own_corners_turned_upside_down():
    carrier = rf.Carrier(LINE, cycles=30)
    times, values = carrier.outline_vertices(0.25, 2.5)
    assert times[0] == 0.25 and times[-1] == 2.5 and np.all(np.diff(times) >= 0)
    assert np.allclose(values, rf.strength(LINE.level(times)), atol=1e-6)
    # Every corner of the signal is a corner of the outline, and both sides of every step are there.
    corners, levels = LINE.waveform_vertices(0.25, 2.5)
    for t, v in zip(corners[1:-1], levels[1:-1]):
        near = np.abs(times - t) < 1e-6
        assert near.any(), t
        assert np.min(np.abs(values[near] - float(rf.strength(v)))) < 1e-6, t
    # Between the corners the outline is straight: drawing it through its vertices is exact.
    probe = off(0.25, 2.49, 997)
    assert np.allclose(np.interp(probe, times, values), carrier.strength(probe), atol=1e-6)


def test_the_wave_stays_inside_its_outline_and_reaches_it_every_cycle():
    carrier = rf.Carrier(LineLoop(picture=POST), cycles=24)
    times, wave = carrier.wave_vertices(0.0, 2.0)
    assert times[0] == 0.0 and times[-1] == 2.0 and np.all(np.diff(times) > 0)
    assert np.all(np.abs(wave) <= carrier.strength(times) + 1e-12)
    assert np.allclose(wave, carrier.wave(times))
    crest = (np.arange(48) + 0.25) / 24                                     # a quarter of the way through each cycle
    assert np.allclose(carrier.wave(crest), carrier.strength(crest))
    assert np.allclose(carrier.wave(np.arange(49) / 24), 0.0, atol=1e-9)    # and it crosses zero once a cycle
    assert len(times) >= 2 * 24 * 12                                        # enough points to draw each cycle round
    again, _ = carrier.wave_vertices(0.5, 2.0)                              # the points do not crawl as the window moves:
    assert set(np.round(again[1:-1], 9)) <= set(np.round(times, 9))         # a later window reuses the same moments


def test_a_carrier_is_plain_until_the_signal_takes_hold_of_it():
    carrier = rf.Carrier(LINE, cycles=30)
    assert carrier.follow_from(10.0, over=2.0) == 12.0
    before = np.linspace(0.0, 10.0, 401)
    assert np.all(carrier.strength(before) == rf.AT_BLANKING) and carrier.rest == 0.75
    assert np.all(carrier.depth(before) == 0.0) and float(carrier.depth(11.0)) == pytest.approx(0.5)
    after = np.linspace(12.0, 15.0, 401)
    assert np.allclose(carrier.strength(after), rf.strength(LINE.level(after)))
    half = float(carrier.strength(11.02))                                   # half-way there, in a sync pulse
    assert half == pytest.approx(0.75 + float(carrier.depth(11.02)) * 0.25)
    times, values = carrier.outline_vertices(9.0, 13.0)                     # the outline is drawn finely while it changes
    probe = off(9.0, 12.99, 1999)
    assert np.allclose(np.interp(probe, times, values), carrier.strength(probe), atol=2e-3)


@pytest.mark.parametrize("bad", [dict(cycles=0), dict(cycles=-3), dict(cycles=30, rest=1.5)])
def test_a_carrier_refuses_nonsense(bad):
    with pytest.raises(ValueError):
        rf.Carrier(LINE, **bad)
    with pytest.raises(ValueError):
        rf.Carrier(LINE, cycles=30).follow_from(5.0, over=0.0)


# --------------------------------------------------------- the channel table

@pytest.mark.parametrize("channel, low, high", [
    (2, 54, 60), (3, 60, 66), (4, 66, 72), (5, 76, 82), (6, 82, 88), (7, 174, 180), (13, 210, 216),
    (14, 470, 476), (37, 608, 614), (69, 800, 806)])
def test_channel_edges_are_the_fcc_table(channel, low, high):                 # 47 CFR 73.603(a), 2008 edition
    assert rf.channel_edges(channel) == (float(low), float(high))
    assert high - low == rf.CHANNEL_MHZ == 6.0
    assert rf.channel_at(low + 0.01) == channel and rf.channel_at(high - 0.01) == channel


def test_the_table_has_its_real_gaps_and_ends():
    assert list(rf.CHANNELS) == list(range(2, 70))
    assert rf.channel_at(74.0) is None                                      # between channels 4 and 5
    assert rf.channel_at(100.0) is None and rf.channel_at(53.9) is None and rf.channel_at(806.1) is None
    assert rf.channel_at(60.0) == 3                                         # a shared edge belongs to the upper channel
    for bad in (1, 70, 0, 2.5):
        with pytest.raises(ValueError):
            rf.channel_edges(bad)


def test_where_the_three_carriers_sit_in_a_channel():
    # Picture 1.25 MHz above the lower edge, sound 4.5 MHz above the picture, color 3.579545 MHz above the picture
    # (47 CFR 73.682(a)(2), (3), (5)).
    assert rf.picture_carrier(3) == 61.25 and rf.sound_carrier(3) == 65.75
    assert rf.color_carrier(3) == pytest.approx(64.829545, abs=1e-6)
    assert rf.picture_carrier(2) == 55.25 and rf.picture_carrier(4) == 67.25 and rf.picture_carrier(5) == 77.25
    assert rf.channel_edges(3)[1] - rf.sound_carrier(3) == pytest.approx(0.25)
    assert (rf.PICTURE_UP, rf.SOUND_ABOVE_PICTURE) == (1.25, 4.5)
    assert rf.COLOR_ABOVE_PICTURE == pytest.approx(ntsc.FSC_HZ / 1e6)


def test_a_real_carrier_fits_thousands_of_waves_into_a_line_and_the_toy_keeps_the_proportions():
    assert rf.waves_per_line(2) == pytest.approx(55.25e6 / ntsc.FH_HZ) == pytest.approx(3511.4, abs=0.1)
    assert rf.waves_per_line(3) == pytest.approx(3892.8, abs=0.1)
    assert rf.toy_cycles(2, 30.0) == 30.0
    assert rf.toy_cycles(4, 30.0) == pytest.approx(30.0 * 67.25 / 55.25)
    assert rf.toy_cycles(5, 30.0) / rf.toy_cycles(2, 30.0) == pytest.approx(rf.waves_per_line(5) / rf.waves_per_line(2))
    assert rf.toy_cycles(2, 30.0) < rf.toy_cycles(3, 30.0) < rf.toy_cycles(4, 30.0) < rf.toy_cycles(5, 30.0)
    with pytest.raises(ValueError):
        rf.toy_cycles(4, 0.0)


# --------------------------------------------------------- stations, the air

def test_a_station_is_a_signal_on_a_carrier_in_a_slot():
    st = station(4, POST)
    assert st.channel == 4 and st.centre == 69.0 and st.picture == 67.25
    assert st.carrier.cycles == pytest.approx(rf.toy_cycles(4, 30.0))
    t = np.linspace(0.0, 2.0, 301)
    assert np.allclose(st.wave(t), st.carrier.wave(t)) and np.all(st.power(t) == 1.0)


def test_a_station_can_come_on_the_air_later():
    late = station(3, POST, since=20.0, ramp=2.0)
    assert float(late.power(19.9)) == 0.0 and float(late.power(21.0)) == pytest.approx(0.5) and float(late.power(22.0)) == 1.0
    assert np.all(late.wave(np.linspace(0.0, 20.0, 99)) == 0.0)
    assert float(late.strength(22.02)) == 1.0                               # its sync pulse at full strength
    with pytest.raises(ValueError):
        station(3, since=5.0, ramp=0.0)


def test_the_air_is_every_station_s_wave_at_once():
    stations = town()
    air = rf.Air(stations)
    t = np.linspace(0.0, 2.0, 2001)
    assert np.allclose(air.wave(t), sum(st.wave(t) for st in stations))
    times, wave = air.wave_vertices(0.0, 2.0)
    assert np.allclose(wave, air.wave(times)) and times[0] == 0.0 and times[-1] == 2.0
    assert np.abs(wave).max() > 1.6                                         # they pile up: more than any one of them
    assert np.abs(wave).max() <= len(stations)
    quickest = max(st.carrier.cycles for st in stations)
    assert np.diff(times).max() <= 1.0 / (quickest * 12)                    # fine enough for the fastest of them
    with pytest.raises(ValueError):
        rf.Air([])


# -------------------------------------------------------------------- tuner

def test_a_tuner_on_a_slot_lets_that_station_through_and_no_other():
    stations = town()
    tuner = rf.Tuner(stations, channel=4)
    assert tuner.window(3.0) == (66.0, 72.0) and float(tuner.centre(3.0)) == 69.0 and tuner.channel(3.0) == 4
    assert tuner.station(3.0) is stations[1]
    assert [float(tuner.response(st, 3.0)) for st in stations] == [0.0, 1.0, 0.0]
    t = off(0.0, 1.99, 1001)
    assert np.allclose(tuner.wave(t), stations[1].wave(t)) and np.allclose(tuner.strength(t), stations[1].strength(t))
    times, values = tuner.outline_vertices(0.0, 2.0)
    assert np.allclose(np.interp(t, times, values), stations[1].strength(t), atol=1e-6)


def test_an_empty_slot_gives_nothing():
    tuner = rf.Tuner(town(), channel=3)
    assert tuner.station(1.0) is None and tuner.channel(1.0) == 3
    t = np.linspace(0.0, 2.0, 401)
    assert np.all(tuner.wave(t) == 0.0) and np.all(tuner.strength(t) == 0.0)
    times, values = tuner.outline_vertices(0.0, 2.0)
    assert np.all(values == 0.0)


def test_tuning_slides_the_window_from_one_slot_to_another():
    stations = town()
    tuner = rf.Tuner(stations, channel=2)
    end = tuner.tune(10.0, 5, over=4.0)
    assert end == 14.0
    assert float(tuner.centre(10.0)) == 57.0 and float(tuner.centre(14.0)) == 79.0
    assert float(tuner.centre(12.0)) == pytest.approx(68.0)                 # half-way, and moving smoothly
    centres = tuner.centre(np.linspace(9.0, 15.0, 601))
    assert np.all(np.diff(centres) >= 0) and centres[0] == 57.0 and centres[-1] == 79.0
    assert tuner.station(9.99) is stations[0] and tuner.station(14.01) is stations[2]
    assert tuner.channel(9.0) == 2 and tuner.channel(14.5) == 5
    lo, hi = tuner.window(12.0)
    assert hi - lo == pytest.approx(6.0)                                    # the window is always one slot wide
    # On the way it passes over channel 4's station, and lets none through in the gap after it.
    passed = [tuner.station(float(t)) for t in np.linspace(10.0, 14.0, 401)]
    assert stations[1] in passed and None in passed
    order = [st for i, st in enumerate(passed) if i == 0 or st is not passed[i - 1]]
    assert order == [stations[0], None, stations[1], None, stations[2]]
    with pytest.raises(ValueError):
        tuner.tune(13.0, 2, over=1.0)                                       # before the last move is over
    with pytest.raises(ValueError):
        tuner.tune(20.0, 2, over=0.0)


def test_what_comes_through_fades_as_the_window_slides_off_a_slot():
    stations = town()
    tuner = rf.Tuner(stations, channel=2)
    tuner.tune(10.0, 4, over=2.0)
    r = tuner.response(stations[0], np.linspace(10.0, 12.0, 201))
    assert r[0] == 1.0 and r[-1] == 0.0 and np.all(np.diff(r) <= 1e-12)
    assert float(tuner.response(stations[0], 11.0)) == 0.0                  # half-way between the two slots: neither
    assert float(tuner.response(stations[1], 11.0)) == 0.0
    t = off(9.0, 12.99, 1601)
    assert np.allclose(tuner.strength(t), sum(tuner.response(st, t) * st.strength(t) for st in stations))
    times, values = tuner.outline_vertices(9.0, 13.0)
    assert np.allclose(np.interp(t, times, values), tuner.strength(t), atol=1e-2)       # drawn finely while it slides
    stretches = tuner.stretches(9.0, 13.0)
    assert [who for _, _, who in stretches] == [stations[0], None, stations[1]]
    assert stretches[0][0] == 9.0 and stretches[-1][1] == 13.0
    assert all(a[1] == b[0] for a, b in zip(stretches, stretches[1:]))
    # A station comes through while more than half of it is inside the window.
    leave, arrive = stretches[0][1], stretches[2][0]
    assert float(tuner.response(stations[0], leave)) == pytest.approx(0.5, abs=1e-6)
    assert float(tuner.response(stations[1], arrive)) == pytest.approx(0.5, abs=1e-6)


def test_a_station_that_comes_on_the_air_under_the_window_comes_through():
    stations = town() + [station(3, POST, since=6.0, ramp=2.0)]
    tuner = rf.Tuner(stations, channel=3)
    assert tuner.station(5.0) is None and tuner.station(8.5) is stations[3]
    assert [who for _, _, who in tuner.stretches(0.0, 10.0)] == [None, stations[3]]
    with pytest.raises(ValueError):
        rf.Tuner(stations + [station(3)], channel=2)                        # two stations in one slot


# -------------------------------------------------------------- television

def test_a_television_paints_whatever_station_the_tuner_is_on():
    lines = 9
    stations = town(lines)
    tuner = rf.Tuner(stations, channel=2)
    tuner.tune(18.0, 4, over=1.0)
    tv = rf.Television(tuner, MiniRaster(lines))
    assert (tv.rows, tv.period) == (8, 9.0)
    t = np.linspace(0.0, 17.9, 800)
    assert np.allclose(tv.level(t), stations[0].signal.level(t))
    later = np.linspace(19.5, 30.0, 800)
    assert np.allclose(tv.level(later), stations[1].signal.level(later))
    assert np.allclose(tv.beam_x(later), stations[1].signal.beam_x(later))  # its dot goes where part 1's dot goes
    between = tuner.stretches(18.0, 19.0)[1]
    assert between[2] is None
    middle = (between[0] + between[1]) / 2
    assert float(tv.level(middle)) == ntsc.IRE_BLANK and float(tv.luma(middle)) == 0.0     # nothing: a dark screen

    # The signal it plots is the first station's up to the change and the second's after it.
    times, values = tv.waveform_vertices(16.0, 21.0)
    assert np.all(np.diff(times) >= 0)
    probe = np.array([16.3, 17.2, 19.7, 20.6])
    assert np.allclose(np.interp(probe, times, values), tv.level(probe))

    # What is on the screen: rows painted before the change show the ramp, rows painted after show the steps.
    glow = tv.phosphor(28.0, 64)
    own = stations[1].signal.phosphor(28.0, 64)
    assert glow.shape == own.shape == (8, 64)
    assert np.allclose(glow, own)                                           # a whole picture since the change: all steps
    mixed = tv.phosphor(22.0, 64)
    ramp = stations[0].signal.phosphor(22.0, 64)
    steps = stations[1].signal.phosphor(22.0, 64)
    assert not np.allclose(mixed, ramp) and not np.allclose(mixed, steps)   # part-way: some rows of each
    with pytest.raises(ValueError):
        rf.Television(tuner, MiniRaster(7))                                 # a set that scans differently from the stations


# ------------------------------------------------------------------- bands

def test_a_band_is_a_stretch_of_the_axis_with_sloping_ends():
    band = rf.Band(0.0, 0.5, 5.45, 5.75)
    assert band.width == 5.75 and band.centre == pytest.approx(2.975)
    assert [band.share(x) for x in (-0.1, 0.0, 0.25, 0.5, 3.0, 5.45, 5.6, 5.75, 6.0)] == pytest.approx(
        [0.0, 0.0, 0.5, 1.0, 1.0, 1.0, 0.5, 0.0, 0.0])
    assert same(band.moved(-2.0), rf.Band(-2.0, -1.5, 3.45, 3.75))
    assert rf.Band.flat(60.0, 66.0) == rf.Band(60.0, 60.0, 66.0, 66.0)
    assert rf.Band.flat(60.0, 66.0).share(60.0) == 1.0
    half = band.blend(rf.Band(-3.25, -2.95, 5.45, 5.75), 0.5)
    assert same(half, rf.Band(-1.625, -1.225, 5.45, 5.75))
    with pytest.raises(ValueError):
        rf.Band(1.0, 0.5, 2.0, 3.0)


def test_a_morph_changes_a_band_s_shape_at_a_set_time_and_ends_exactly():
    both, one = rf.Band(-3.25, -2.95, 5.45, 5.75), rf.Band(0.0, 0.5, 5.45, 5.75)
    morph = rf.Morph(both)
    assert morph(100.0) == both and morph.final == both
    assert morph.change(10.0, one, over=4.0) == 14.0
    assert morph(9.0) == both and morph(10.0) == both and morph(14.0) == one and morph(50.0) == one      # exactly
    assert same(morph(12.0), both.blend(one, 0.5))                          # eased: half-way at half time
    lows = [morph(t).low for t in np.linspace(10.0, 14.0, 41)]
    assert np.all(np.diff(lows) >= 0) and lows[1] - lows[0] < lows[21] - lows[20]     # it starts gently
    assert morph.final == one
    with pytest.raises(ValueError):
        morph.change(13.0, both, over=1.0)                                  # changes come in time order
    with pytest.raises(ValueError):
        morph.change(20.0, both, over=0.0)


def test_a_morph_can_move_a_band_along_the_axis_without_changing_its_shape():
    # What the color-under appendix needs: one band slid down the axis, everything else left where it was.
    color = rf.Band(3.0, 3.1, 4.1, 4.2)
    morph = rf.Morph(color)
    assert morph.move(5.0, by=-2.9, over=3.0) == 8.0
    assert morph(4.0) == color and morph(8.0) == morph.final and same(morph.final, color.moved(-2.9))
    mid = morph(6.5)
    assert mid.centre == pytest.approx(color.centre - 1.45)
    assert (mid.low - mid.foot_low, mid.high - mid.low, mid.foot_high - mid.high) == pytest.approx((0.1, 1.0, 0.1))
    assert morph.move(9.0, by=1.0, over=1.0) == 10.0 and same(morph(10.0), color.moved(-1.9))    # moves add up
    assert morph.offset(6.5) == pytest.approx(-1.45) and morph.offset(20.0) == pytest.approx(-1.9)


def test_the_inside_of_a_channel_is_the_arrangement_in_the_sources():
    inside = rf.channel_bands()
    # RCA review Fig. 21: 0, 0.5, 1.25 (picture carrier), 5.45, 5.75 (sound carrier), 6.0 MHz.
    assert inside["picture"] == rf.Band(0.0, 0.5, 5.45, 5.75)
    assert rf.CARRIERS_UP == {"picture": 1.25, "color": pytest.approx(4.829545, abs=1e-6), "sound": 5.75}
    assert inside["picture"].foot_high == rf.CARRIERS_UP["sound"] <= rf.CHANNEL_MHZ
    # Both sides of the picture would reach as far below the carrier as above it: it would not fit the slot.
    both = inside["both sides"]
    assert both.high == inside["picture"].high and both.foot_high == inside["picture"].foot_high
    assert rf.CARRIERS_UP["picture"] - both.low == pytest.approx(both.high - rf.CARRIERS_UP["picture"]) == pytest.approx(4.2)
    assert both.foot_low < 0.0 and both.width == pytest.approx(9.0)         # half as much again as the slot (Ennes p.58: 9 MHz)
    # The color signal: about half a megahertz either side of its carrier at full strength, inside the picture's band.
    color = inside["color"]
    assert color.low == pytest.approx(rf.CARRIERS_UP["color"] - 0.5) and color.high == pytest.approx(rf.CARRIERS_UP["color"] + 0.5)
    assert inside["picture"].low < color.foot_low and color.foot_high <= inside["picture"].high


# -------------------------------------------------------------------- sound

def test_a_toy_sound_is_a_slow_wave_that_keeps_moving():
    sound = rf.Sound(period=3.0)
    t = np.linspace(0.0, 60.0, 6001)
    wave = sound.wave(t)
    assert np.abs(wave).max() <= 1.0 and np.abs(wave).max() > 0.9
    assert np.abs(np.diff(wave)).max() < 0.05                               # smooth
    still = np.abs(np.diff(wave)) < 1e-6
    assert still.sum() < 10                                                 # it is never at rest for long
    times, values = sound.wave_vertices(1.0, 5.0)
    assert times[0] == 1.0 and times[-1] == 5.0 and np.allclose(values, sound.wave(times))
    with pytest.raises(ValueError):
        rf.Sound(period=0.0)


def test_sound_nudges_its_carrier_faster_and_slower_but_never_changes_its_strength():
    sound = rf.Sound(period=3.0)
    sway = rf.Sway(sound, amount=0.1)
    t = np.linspace(0.0, 30.0, 3001)
    assert np.allclose(sway(t), 0.1 * sound.wave(t))
    assert np.abs(sway(t)).max() <= 0.1 and sway(t).min() < -0.08 and sway(t).max() > 0.08
    assert rf.SOUND_SWING_MHZ == 0.025                                      # the real figure: 25 kHz either way
    with pytest.raises(ValueError):
        rf.Sway(sound, amount=-1.0)


def test_pictures_for_the_toy_s_stations_are_whole_and_different():
    for picture in (rf.STEPS, rf.TWIN):
        model = LineLoop(picture=picture)                                   # refuses a picture with gaps
        levels = model.level(np.linspace(AS + 0.01, AE - 0.01, 200))
        assert levels.min() >= ntsc.IRE_BLACK and levels.max() == ntsc.IRE_WHITE
    assert rf.STEPS != rf.TWIN and rf.STEPS != POST and rf.TWIN != POST
    assert math.isclose(sum(x1 - x0 for x0, x1, *_ in rf.STEPS), 1.0)


# ------------------------------------------------- the toy town, and hearing

def test_the_toy_s_signals_leave_the_colorburst_out():
    plain = rf.PlainRaster(9)
    full = MiniRaster(9)
    t = np.linspace(0.0, 18.0, 1801)
    assert np.allclose(plain.level(t), full.level(t)) and np.allclose(plain.beam_x(t), full.beam_x(t))
    assert plain.burst_spans(0.0, 18.0) == [] and np.all(plain.burst_amp(t) == 0.0)
    assert full.burst_spans(0.0, 18.0) and (plain.rows, plain.period) == (full.rows, full.period)


def test_the_toy_town_has_three_stations_and_an_empty_slot_for_a_recorder():
    stations = rf.town(9, cycles=30.0)
    assert [st.channel for st in stations] == [2, 4, 5]
    assert [st.signal.picture for st in stations] == [RAMP, rf.STEPS, rf.TWIN]
    assert [st.carrier.cycles for st in stations] == pytest.approx([rf.toy_cycles(ch, 30.0) for ch in (2, 4, 5)])
    assert all(isinstance(st.signal, rf.PlainRaster) and st.signal.lines == 9 for st in stations)
    late = rf.recorder(9, cycles=30.0, since=40.0)
    assert late.channel == 3 == rf.RECORDER_CHANNEL and late.signal.picture == POST and late.since == 40.0
    assert float(late.power(39.0)) == 0.0 and float(late.power(40.0 + late.ramp)) == 1.0
    tuner = rf.Tuner(stations + [late], channel=3)                          # nobody else is in its slot
    assert tuner.station(30.0) is None and tuner.station(50.0) is late


def test_sound_is_heard_only_from_the_station_that_is_tuned_in():
    stations = rf.town(9, cycles=30.0)
    tuner = rf.Tuner(stations, channel=2)
    tuner.tune(10.0, 3, over=2.0)                                           # to the empty slot
    sound = rf.Sound(3.0)
    heard = rf.Heard(sound, tuner)
    before = np.linspace(0.0, 10.0, 401)
    assert np.allclose(heard.wave(before), sound.wave(before))
    after = np.linspace(12.0, 20.0, 401)
    assert np.all(heard.wave(after) == 0.0)
    during = np.linspace(10.0, 12.0, 101)
    assert np.all(np.abs(heard.wave(during)) <= np.abs(sound.wave(during)) + 1e-12)
    times, values = heard.wave_vertices(9.0, 13.0)
    assert times[0] == 9.0 and times[-1] == 13.0 and np.allclose(values, heard.wave(times))


def test_a_carrier_can_start_plain_and_a_station_can_be_switched_on_later():
    carrier = rf.Carrier(LINE, cycles=30, following=False)
    t = np.linspace(0.0, 50.0, 501)
    assert np.all(carrier.strength(t) == rf.AT_BLANKING) and np.all(carrier.depth(t) == 0.0)
    times, values = carrier.outline_vertices(3.0, 5.0)
    assert np.all(values == rf.AT_BLANKING)
    assert carrier.follow_from(60.0, over=2.0) == 62.0 and float(carrier.strength(62.02)) == 1.0

    late = rf.recorder(9, cycles=30.0, since=math.inf)                      # made, but not yet switched on
    assert np.all(late.power(t) == 0.0) and np.all(late.wave(t) == 0.0) and late.busy() == []
    assert late.switch_on(20.0, ramp=4.0) == 24.0
    assert float(late.power(19.0)) == 0.0 and float(late.power(22.0)) == pytest.approx(0.5) and float(late.power(24.0)) == 1.0
    assert late.busy() == [(20.0, 24.0)]
    with pytest.raises(ValueError):
        late.switch_on(30.0, ramp=0.0)
