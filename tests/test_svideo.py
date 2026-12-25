"""Appendix B3's model: the two signals before they are added, the adding, and what each television makes of what it is handed."""

import math

import numpy as np
import pytest

from avlib import color, ntsc, svideo
from avlib.color import ColorSignal, LineComb, SimpleSeparator, TwoWires
from avlib.raster import AE, AS, phase_of_x
from avlib.svideo import Feed, Mix, Pair, Rewired

C = color.CYCLES
GREEN, MAGENTA, GRAY = 48.223125, 36.151875, 53.75      # IRE: SMPTE 170M-2004 p.18 (75% bars), and half gray on the setup
RIPPLE = 40.96266                                       # IRE, middle to crest, of 75% green and of 75% magenta (same table)


def line(cycles=C):
    return ColorSignal.line(color.detail(cycles), cycles)


def raster(lines=9, cycles=C):
    return ColorSignal.raster(lines, color.detail(cycles), cycles)


def moment(x, line=0):
    """The moment, in a given line, when the dot is at picture x."""
    return line + float(phase_of_x(x))


def away(signal, times, places):
    """How far each moment is, in ripples, from the nearest of `places` (picture x) on the row being painted, or from that row's ends.

    Infinite while the dot is off.
    """
    far = np.full(times.shape, np.inf)
    for span in signal.scan.paint_spans(0.0, signal.repeat):
        inside = (times >= span.t0) & (times < span.t1)
        marks = [span.t0, span.t1] + [span.slot0 + float(phase_of_x(x)) for x in places if span.x0 < x < span.x1]
        near = np.abs(times[:, None] - np.array(marks)[None, :]).min(axis=1) * signal.cycles
        far = np.where(inside, np.minimum(far, near), far)
    return far


def named(signal):
    """Where the fine stripes, the green and the magenta are, across the picture: (x0, x1) each."""
    (s0, s1, _), (g0, g1, _), (m0, m1, _) = signal.picture_at(0.0).names
    return (s0, s1), (g0, g1), (m0, m1)


# -------------------------------------------------------- the two signals

@pytest.mark.parametrize("signal", [line(), raster(), line(34.5), raster(5, 60.5)])
def test_one_wire_is_exactly_the_sum_of_the_two(signal):
    pair = Pair(signal)
    times = np.linspace(0.0, signal.repeat, 20_001)
    assert np.array_equal(pair.one_wire(times), pair.brightness(times) + pair.color(times))
    assert np.array_equal(pair.one_wire(times), signal.composite(times))
    assert pair.signal is signal


def test_the_brightness_wire_has_the_sync_pulses_and_no_ripple():
    signal = line()
    pair = Pair(signal)
    (s0, s1), (g0, g1), (m0, m1) = named(signal)
    assert float(pair.brightness(0.03)) == -40.0 and float(pair.brightness(ntsc.SYNC_END + 0.01)) == 0.0       # sync, then the porch
    burst0, burst1 = signal.burst_span(0.0)
    during = np.linspace(burst0, burst1, 200, endpoint=False)
    assert np.array_equal(pair.brightness(during), np.zeros(200))                # the burst is not on this wire
    for (x0, x1), level in (((g0, g1), GREEN), ((m0, m1), MAGENTA)):             # a flat color: a flat level, no ripple at all
        across = pair.brightness(np.linspace(moment(x0) + 1e-6, moment(x1) - 1e-6, 500))
        assert across == pytest.approx(level, abs=1e-9) and np.ptp(across) == 0.0
    stripes = pair.brightness(np.linspace(moment(s0) + 1e-6, moment(s1) - 1e-6, 2000))
    assert set(np.round(stripes, 9)) == {25.0, 75.0}                             # the fine stripes are all here, square
    assert float(pair.brightness(moment(0.5))) == pytest.approx(GRAY)


def test_the_color_wire_has_the_burst_and_no_sync():
    signal = line()
    pair = Pair(signal)
    (s0, s1), (g0, g1), (m0, m1) = named(signal)
    burst0, burst1 = signal.burst_span(0.0)
    assert burst1 - burst0 == pytest.approx(2 / C)                               # the toy's burst is two ripples long
    blank = np.concatenate([np.linspace(0.0, burst0 - 1e-9, 300), np.linspace(burst1 + 1e-9, AS - 1e-9, 100)])
    assert np.array_equal(pair.color(blank), np.zeros(400))                      # nothing during the sync pulse or the porches
    during = pair.color(np.linspace(burst0, burst1, 2001))
    assert during.max() == pytest.approx(20.0, abs=1e-3) and during.min() == pytest.approx(-20.0, abs=1e-3)
    for x0, x1 in ((g0, g1), (m0, m1)):                                          # the two colors: ripples of the standard's size
        across = pair.color(np.linspace(moment(x0) + 1e-6, moment(x1) - 1e-6, 20_001))
        assert across.max() == pytest.approx(RIPPLE, abs=1e-3) and across.min() == pytest.approx(-RIPPLE, abs=1e-3)
    gray_parts = np.concatenate([np.linspace(moment(0.0) + 1e-6, moment(g0) - 1e-6, 2000),
                                 np.linspace(moment(m1) + 1e-6, moment(1.0) - 1e-6, 100)])
    assert np.array_equal(pair.color(gray_parts), np.zeros(2100))                # stripes and gray have no color in them


def test_the_two_signals_sizes_in_volts_are_the_plug_s():
    # Sony PVM-14L4 operating instructions, p.25: Y "1 Vp-p, sync negative"; C "286 mVp-p (NTSC) ... burst".
    # SMPTE 170M-2004, p.19: 140 IRE units = 1.0 V.
    assert svideo.volts(140.0) == 1.0
    assert svideo.BRIGHTNESS_VOLTS == 1.0 == svideo.volts(ntsc.IRE_WHITE - ntsc.IRE_SYNC)
    assert svideo.BURST_VOLTS == pytest.approx(0.2857, abs=5e-5) and f"{svideo.BURST_VOLTS:.3f}" == "0.286"
    signal = line()
    pair = Pair(signal)
    during = pair.color(np.linspace(*signal.burst_span(0.0), 4001))
    assert svideo.volts(np.ptp(during)) == pytest.approx(svideo.BURST_VOLTS, abs=1e-5)          # the toy's burst is that size


@pytest.mark.parametrize("signal, t0, t1", [(line(), 2.0, 3.0), (line(), 2.37, 2.81), (raster(), 4.0, 5.6), (raster(), 0.0, 1.2)])
def test_the_two_are_drawn_through_the_same_moments_exact_at_every_step(signal, t0, t1):
    pair = Pair(signal)
    times, bright, part = pair.vertices(t0, t1)
    same, whole = signal.vertices(t0, t1)
    assert np.array_equal(times, same) and times[0] == t0 and times[-1] == t1
    assert np.all(np.diff(times) >= 0)
    assert bright + part == pytest.approx(whole, abs=1e-12)                      # drawn added, they are the one-wire signal
    # The brightness is exact between its points too: it is made of straight pieces, and every corner is there.
    rng = np.random.default_rng(3)
    at = rng.uniform(t0, t1, 4000)
    at = at[np.abs(at[:, None] - times[None, :]).min(axis=1) > 1e-6]
    assert np.interp(at, times, bright) == pytest.approx(signal.level(at), abs=1e-9)
    # At a step a moment is given twice, with the value just before and the value just after.
    twice = np.flatnonzero(np.diff(times) == 0)
    assert len(twice) >= 4
    for i in twice:
        assert bright[i] == pytest.approx(float(signal.level(times[i] - 1e-9)), abs=1e-6)
        assert bright[i + 1] == pytest.approx(float(signal.level(times[i] + 1e-9)), abs=1e-6)
        assert part[i] == pytest.approx(float(signal.wave(times[i] - 1e-9)), abs=1e-3)
        assert part[i + 1] == pytest.approx(float(signal.wave(times[i] + 1e-9)), abs=1e-3)
    # Each wire by itself is the same thing again.
    assert all(np.array_equal(a, b) for a, b in zip(pair.color_vertices(t0, t1), (times, part)))
    assert all(np.array_equal(a, b) for a, b in zip(pair.one_wire_vertices(t0, t1), (same, whole)))
    assert all(np.array_equal(a, b) for a, b in zip(pair.brightness_vertices(t0, t1), signal.level_vertices(t0, t1)))


def test_the_color_wire_s_drawing_is_flat_where_there_is_no_color():
    signal = line()
    pair = Pair(signal)
    (s0, s1), _, _ = named(signal)
    times, values = pair.color_vertices(3.0, 4.0)
    on_stripes = (times > moment(s0, 3)) & (times < moment(s1, 3))
    assert on_stripes.sum() >= 18 and np.array_equal(values[on_stripes], np.zeros(on_stripes.sum()))
    assert values.max() == pytest.approx(RIPPLE, abs=0.4) and values.min() == pytest.approx(-RIPPLE, abs=0.4)


# --------------------------------------------------------------- the adding

def test_the_adding_runs_from_apart_to_added_and_ends_as_exactly_the_sum():
    signal = line()
    pair = Pair(signal)
    mix = Mix(pair)
    times = np.linspace(0.0, 2.0, 4001)
    assert float(mix.amount(1e9)) == 0.0                                         # until it is asked for, the two stay apart
    mix.join(at=10.0, over=4.0)
    assert (mix.at, mix.done) == (10.0, 14.0)
    assert [float(mix.amount(t)) for t in (-5.0, 10.0, 12.0, 14.0, 99.0)] == [0.0, 0.0, 0.5, 1.0, 1.0]
    amounts = mix.amount(np.linspace(9.0, 15.0, 601))
    assert np.all(np.diff(amounts) >= 0) and amounts[0] == 0.0 and amounts[-1] == 1.0
    assert np.max(np.diff(amounts)) < 0.005                                      # it eases: no jump anywhere
    assert np.array_equal(mix.partly(times, 0.0), pair.color(times))
    assert np.array_equal(mix.partly(times, 1.0), pair.one_wire(times))
    assert mix.partly(times, 0.25) == pytest.approx(pair.color(times) + 0.25 * pair.brightness(times), abs=1e-12)
    # With no amount given it is the amount at that moment.
    assert float(mix.partly(11.3)) == pytest.approx(float(pair.color(11.3) + mix.amount(11.3) * pair.brightness(11.3)))
    # Drawn: the color's own points, with that share of the brightness under each.
    t, bright, part = pair.vertices(2.0, 3.0)
    for amount in (0.0, 0.4, 1.0):
        drawn_t, drawn = mix.vertices(2.0, 3.0, amount)
        assert np.array_equal(drawn_t, t) and drawn == pytest.approx(part + amount * bright, abs=1e-12)
    assert mix.vertices(2.0, 3.0, 1.0)[1] == pytest.approx(signal.vertices(2.0, 3.0)[1], abs=1e-12)


def test_an_adding_already_done_and_a_bad_one():
    pair = Pair(line())
    done = Mix(pair, joined=True)
    assert [float(done.amount(t)) for t in (-1e6, 0.0, 1e6)] == [1.0, 1.0, 1.0]
    for over in (0.0, -1.0):
        with pytest.raises(ValueError, match="over must be greater than zero"):
            Mix(pair).join(3.0, over)


# ------------------------------------------- what each television paints

@pytest.mark.parametrize("signal", [line(), raster(), line(34.5), raster(5, 60.5), raster(13)])
def test_on_two_wires_the_brightness_comes_back_exactly_fine_stripes_and_all(signal):
    two = TwoWires(signal)
    times = two.times
    lit = np.asarray(signal.scan.beam_on(times))
    (s0, s1), (g0, g1), (m0, m1) = named(signal)
    assert two.brightness(times) == pytest.approx(signal.level(times), abs=1e-9)             # everywhere: so there are no dots
    wrong = np.abs(two.rgb(times) - signal.rgb(times)).max(axis=1)
    # The color is read off a ripple, so it is soft for half a ripple either side of a place where the color changes...
    far = away(signal, times, [g0, g1, m1]) > 0.5
    assert wrong[lit & far].max() < 1e-9
    assert 0.3 < wrong[lit & ~far].max() < 0.6
    # ...and nowhere else. Fine stripes are painted as they were sent: no color in them at all.
    x = np.clip(np.asarray(signal.scan.beam_x(times)), 0.0, 1.0)
    on_stripes = lit & (x > s0) & (x < s1)
    painted = two.rgb(times[on_stripes])
    assert on_stripes.sum() > 500 and np.ptp(painted, axis=1).max() < 1e-9
    assert np.ptp(painted[:, 0]) == pytest.approx((75.0 - 25.0) / 92.5, abs=1e-9)             # and all of their contrast


@pytest.mark.parametrize("signal", [line(), raster(), line(34.5), raster(5, 60.5)])
def test_on_one_wire_the_simple_way_is_wrong_on_fine_stripes_and_where_colors_meet(signal):
    simple, two = SimpleSeparator(signal), TwoWires(signal)
    times = simple.times
    assert np.array_equal(times, two.times)
    lit = np.asarray(signal.scan.beam_on(times))
    (s0, s1), (g0, g1), (m0, m1) = named(signal)
    picture = signal.picture_at(0.0)
    wrong = np.abs(simple.rgb(times) - signal.rgb(times)).max(axis=1)
    # Right wherever nothing in the picture changes within a ripple: flat color comes back as it was sent.
    assert wrong[lit & (away(signal, times, picture.edges) > 1.0)].max() < 1e-9
    # Wrong on the stripes: color that was never sent, and most of their contrast gone.
    x = np.clip(np.asarray(signal.scan.beam_x(times)), 0.0, 1.0)
    on_stripes = lit & (x > s0 + 0.1 * (s1 - s0)) & (x < s1 - 0.1 * (s1 - s0))
    assert wrong[on_stripes].mean() > 0.4 and wrong[on_stripes].max() > 0.7
    assert np.ptp(simple.rgb(times[on_stripes]), axis=1).max() > 0.6             # strong color, where gray was sent
    assert np.ptp(signal.rgb(times[on_stripes]), axis=1).max() < 1e-12
    # And where green meets magenta, ripple is left in the brightness: a dot.
    edge = lit & (away(signal, times, [g1]) <= 0.5)
    left = np.abs(simple.brightness(times[edge]) - signal.level(times[edge])).max()
    assert left > 10.0                                                           # IRE: a tenth of black to white
    # Over the whole picture: a good part of it wrong on one wire (the stripes are narrower the finer the ripple),
    # a few soft edges on two.
    assert (wrong[lit] > 0.02).mean() > (0.6 if signal.cycles == C else 0.35)
    assert (np.abs(two.rgb(times) - signal.rgb(times)).max(axis=1)[lit] > 0.02).mean() < 0.12


def test_the_simple_way_s_damage_on_one_line_in_figures():
    signal = line()
    simple = SimpleSeparator(signal)
    times = simple.times
    (s0, s1), (g0, g1), _ = named(signal)
    x = np.asarray(signal.scan.beam_x(times))
    on_stripes = np.asarray(signal.scan.beam_on(times)) & (x > s0 + 0.1 * (s1 - s0)) & (x < s1 - 0.1 * (s1 - s0))
    assert svideo.damage(simple, times[on_stripes]).min() > 0.3                   # no moment on the stripes is painted right
    assert np.ptp(simple.brightness(times[on_stripes])) == pytest.approx(12.5, abs=0.1)       # of the 50 IRE that were sent
    near = np.abs(times - moment(g1)) * C <= 0.5
    assert np.abs(simple.brightness(times[near]) - signal.level(times[near])).max() == pytest.approx(12.51, abs=0.05)
    assert svideo.damage(TwoWires(signal), times[on_stripes]).max() < 1e-9
    assert np.array_equal(svideo.damage(simple, times), np.abs(simple.rgb(times) - signal.rgb(times)).max(axis=1))


@pytest.mark.parametrize("signal", [line(), raster(), raster(5, 60.5)])
def test_two_wires_cannot_undo_an_adding_that_has_already_happened(signal):
    simple = SimpleSeparator(signal)
    late = Rewired(simple)                  # on one wire first, taken apart the simple way, and only then put on two
    assert late.first is simple and late.signal is signal and late.repeat == signal.repeat
    times = np.concatenate([simple.times, np.random.default_rng(5).uniform(0.0, signal.repeat, 3000)])
    assert late.rgb(times) == pytest.approx(simple.rgb(times), abs=1e-8)         # the television paints the same damage
    assert late.brightness(times) == pytest.approx(simple.brightness(times), abs=1e-8)
    assert late.color_part(times) == pytest.approx(simple.color_part(times), abs=1e-8)
    for part in ("brightness", "color"):
        t, v = late.vertices(part, 2.0, 3.0)
        assert np.array_equal(t, simple.vertices(part, 2.0, 3.0)[0])
        assert v == pytest.approx(simple.vertices(part, 2.0, 3.0)[1], abs=1e-8)
    # Whereas two wires all the way change nothing however often it is done...
    never = TwoWires(signal)
    again = Rewired(Rewired(never))
    assert again.rgb(times) == pytest.approx(never.rgb(times), abs=1e-8)
    # ...and a better guess upstream is a better picture downstream: the wires carry whatever they are given.
    comb = LineComb(signal)
    assert Rewired(comb).rgb(times) == pytest.approx(comb.rgb(times), abs=1e-8)


def test_rewired_needs_a_television_s_two_parts_to_send_on():
    with pytest.raises(TypeError, match="a way of taking a signal apart"):
        Rewired(line())


# ------------------------------------------------------ changing the cable

def test_a_feed_changes_at_its_moment_and_not_before():
    signal = raster()
    simple, two = SimpleSeparator(signal), TwoWires(signal)
    feed = Feed(simple, "one")
    assert feed.signal is signal and feed.way_at(1e9) is simple and feed.name_at(-1e9) == "one"
    feed.change(40.0, two, "two")
    assert feed.way_at(39.999) is simple and feed.way_at(40.0) is two
    assert [feed.name_at(t) for t in (0.0, 39.999, 40.0, 77.0)] == ["one", "one", "two", "two"]
    times = np.linspace(38.0, 42.0, 801)
    before = times < 40.0
    for read in ("rgb", "brightness", "color_part"):
        got = getattr(feed, read)(times)
        assert np.array_equal(got[before], getattr(simple, read)(times[before])), read
        assert np.array_equal(got[~before], getattr(two, read)(times[~before])), read
    assert feed.rgb(times).shape == (801, 3) and feed.rgb(40.3).shape == (3,)
    assert np.array_equal(feed.rgb(40.3), two.rgb(40.3)) and float(feed.brightness(39.3)) == float(simple.brightness(39.3))
    # Drawn: one way's curve up to the moment, the other's from it.
    for part in ("brightness", "color"):
        t, v = feed.vertices(part, 39.5, 40.5)
        assert t[0] == 39.5 and t[-1] == 40.5 and np.all(np.diff(t) >= 0)
        a, b = simple.vertices(part, 39.5, 40.0), two.vertices(part, 40.0, 40.5)
        assert np.array_equal(t, np.concatenate([a[0], b[0]])) and np.array_equal(v, np.concatenate([a[1], b[1]]))
        whole = feed.vertices(part, 41.0, 42.0)
        assert all(np.array_equal(x, y) for x, y in zip(whole, two.vertices(part, 41.0, 42.0)))
    # And back again, later.
    feed.change(60.0, Rewired(simple), "one first")
    assert feed.name_at(59.0) == "two" and feed.name_at(60.0) == "one first"
    assert np.array_equal(feed.rgb(np.array([61.2])), feed.way_at(61.2).rgb(np.array([61.2])))
    assert feed.changes == (40.0, 60.0)


def test_a_feed_refuses_changes_out_of_order_and_other_signals():
    signal = raster()
    feed = Feed(SimpleSeparator(signal), "one")
    feed.change(10.0, TwoWires(signal), "two")
    with pytest.raises(ValueError, match="must come after the last one"):
        feed.change(10.0, SimpleSeparator(signal), "one")
    with pytest.raises(ValueError, match="the same signal"):
        feed.change(20.0, TwoWires(raster()), "two")
    with pytest.raises(ValueError, match="part must be brightness or color"):
        feed.vertices("hue", 0.0, 1.0)


def test_what_a_feed_paints_goes_dark_with_the_dot():
    signal = raster()
    feed = Feed(TwoWires(signal), "two")
    in_sync = 0.5                           # the first line of a picture is vertical sync: the dot is off
    assert not bool(signal.scan.beam_on(in_sync)) and np.array_equal(feed.rgb(in_sync), np.zeros(3))
    lit = moment(0.65, line=2)
    assert bool(signal.scan.beam_on(lit)) and feed.rgb(lit) == pytest.approx(color.decode(*color.encode((0, 0.75, 0))), abs=1e-9)
    assert math.isinf(away(signal, np.array([in_sync]), [0.5])[0])
