"""The color model: SMPTE 170M's arithmetic, the toy signal with its ripple, and three ways of taking it apart again."""

import math

import numpy as np
import pytest

from avlib import color, ntsc
from avlib.color import BARS, FLAT, STRENGTH, WHEEL, ColorPicture, ColorSignal, LineComb, SimpleSeparator, TwoWires
from avlib.raster import AE, AS, LineLoop, MiniRaster, phase_of_x

C = color.CYCLES

# SMPTE 170M-2004, p.18, Table 3 (75/7.5/75/7.5 bars): brightness (IRE), ripple from trough to crest (IRE), timing (degrees).
BARS_75 = [
    ("white", (0.75, 0.75, 0.75), 76.8750, 0.0000, None),
    ("yellow", (0.75, 0.75, 0.0), 68.9663, 62.0675, 167.0812),
    ("cyan", (0.0, 0.75, 0.75), 56.1319, 87.7363, 283.4558),
    ("green", (0.0, 0.75, 0.0), 48.2231, 81.9253, 240.7098),
    ("magenta", (0.75, 0.0, 0.75), 36.1519, 81.9253, 60.7098),
    ("red", (0.75, 0.0, 0.0), 28.2431, 87.7363, 103.4558),
    ("blue", (0.0, 0.0, 0.75), 15.4088, 62.0675, 347.0812),
]
# The same page, Table A.2 (100% bars), given there to one decimal.
BARS_100 = [((1, 1, 0), 89.5, 82.8, 167.1), ((0, 1, 1), 72.3, 117.0, 283.5), ((0, 1, 0), 61.8, 109.2, 240.7),
            ((1, 0, 1), 45.7, 109.2, 60.7), ((1, 0, 0), 35.2, 117.0, 103.5), ((0, 0, 1), 18.0, 82.8, 347.1)]


def middle(i, of=7):
    """The moment, in the first line, when the dot is in the middle of bar `i` of `of` equal bars."""
    return float(phase_of_x((i + 0.5) / of))


# ------------------------------------------------------- the arithmetic

@pytest.mark.parametrize("name, rgb, ire, swing, angle", BARS_75)
def test_encode_gives_the_standards_color_bars_to_four_decimals(name, rgb, ire, swing, angle):
    got_ire, size, got_angle = color.encode(rgb)
    assert got_ire == pytest.approx(ire, abs=1e-4)
    assert 2 * size == pytest.approx(swing, abs=1e-4)
    if angle is not None:
        assert got_angle == pytest.approx(angle, abs=1e-4)


@pytest.mark.parametrize("rgb, ire, swing, angle", BARS_100)
def test_encode_gives_the_full_strength_bars_too(rgb, ire, swing, angle):
    got_ire, size, got_angle = color.encode(rgb)
    assert (got_ire, 2 * size, got_angle) == pytest.approx((ire, swing, angle), abs=0.06)


def test_gray_has_no_ripple_and_black_sits_on_the_setup():
    for level in (0.0, 0.3, 1.0):
        ire, size, _ = color.encode((level, level, level))
        assert size == pytest.approx(0.0, abs=1e-12)
        assert ire == pytest.approx(ntsc.IRE_BLACK + (ntsc.IRE_WHITE - ntsc.IRE_BLACK) * level)


def test_decode_undoes_encode():
    rng = np.random.default_rng(7)
    colors = rng.uniform(0.0, 1.0, size=(200, 3))
    ire, size, angle = color.encode(colors)
    assert ire.shape == size.shape == angle.shape == (200,)
    assert np.allclose(color.decode(ire, size, angle), colors, atol=1e-12)
    assert np.allclose(color.decode(*color.encode((0.2, 0.5, 0.9))), (0.2, 0.5, 0.9))


def test_decode_keeps_what_it_paints_between_black_and_white():
    assert np.array_equal(color.decode(120.0, 0.0, 0.0), [1.0, 1.0, 1.0])
    assert np.array_equal(color.decode(-40.0, 0.0, 0.0), [0.0, 0.0, 0.0])
    assert color.decode(50.0, 80.0, 103.0).max() == 1.0


def test_late_of_says_how_far_behind_the_bursts_crests_a_ripples_crests_come():
    assert color.late_of(color.BURST_ANGLE) == 0.0
    assert color.late_of(167.0812) == pytest.approx(12.9188 / 360)          # yellow: a little later than the burst
    assert color.late_of(240.7098) == pytest.approx(1 - 60.7098 / 360)      # green: almost a whole cycle later
    assert np.allclose(color.late_of(np.array([180.0, 90.0, 0.0, -90.0, -180.0])), [0, 0.25, 0.5, 0.75, 0])
    # "Later" really is later: the crest of a ripple of that angle comes that fraction of a cycle after the burst's.
    for angle in (167.0812, 103.4558, 347.0812):
        t = np.linspace(0.0, 1.0 / C, 20001)
        crest = lambda a: t[np.argmax(np.sin(2 * np.pi * C * t + np.radians(a)))]         # noqa: E731
        assert ((crest(angle) - crest(180.0)) * C) % 1.0 == pytest.approx(color.late_of(angle), abs=1e-4)


# ---------------------------------------------------------- the pictures

def test_a_picture_must_cover_the_width_without_gaps():
    with pytest.raises(ValueError, match="without gaps"):
        ColorPicture([color.flat(0.0, 0.4, (1, 0, 0)), color.flat(0.5, 1.0, (0, 0, 1))])
    with pytest.raises(ValueError, match="without gaps"):
        ColorPicture([color.flat(0.1, 1.0, (1, 0, 0))])
    with pytest.raises(ValueError, match="without gaps"):
        ColorPicture([])


def test_the_color_bars_are_seven_equal_named_bars_in_the_standard_order():
    assert [name for _, _, name in BARS.names] == [row[0] for row in BARS_75]
    assert [(x1 - x0) for x0, x1, _ in BARS.names] == pytest.approx([1 / 7] * 7)
    for i, (_, _, ire, swing, angle) in enumerate(BARS_75):
        size, got = BARS.ripple((i + 0.5) / 7)
        assert float(size) == pytest.approx(swing / 2, abs=1e-4)
        assert BARS.luma[i][2:] == pytest.approx((ire, ire), abs=1e-4)
        if angle is not None:
            assert float(got) == pytest.approx(angle, abs=1e-4)
    size, _ = BARS.ripple(np.array([1 / 7 - 1e-9, 1 / 7, 1.0]))               # a bar owns its left edge
    assert size == pytest.approx([0.0, 31.03375, 31.03375], abs=1e-4)
    LineLoop(picture=BARS.luma)                                               # part 1's model takes the brightness as it is


def test_the_strength_picture_is_one_color_growing_from_gray():
    x = np.linspace(0.0, 1.0, 101)
    size, angle = STRENGTH.ripple(x)
    assert size[0] == 0.0 and size[-1] == pytest.approx(40.0)
    assert np.all(np.diff(size) >= 0) and size[50] == pytest.approx(20.0, abs=1.0)
    assert np.allclose(angle, color.encode((0.75, 0.0, 0.0))[2])              # the red bar's own timing, all the way
    assert {piece[2] for piece in STRENGTH.luma} == {piece[3] for piece in STRENGTH.luma} == {45.0}    # one brightness
    rgb = color.decode(45.0, size, angle, clip=False)
    assert rgb.min() >= 0.0 and rgb.max() <= 1.0                              # nothing a screen cannot show
    assert rgb[0] == pytest.approx([rgb[0, 0]] * 3) and rgb[-1, 0] > 0.85 and rgb[-1, 1] < 0.25


def test_the_wheel_picture_is_one_size_of_ripple_arriving_steadily_later():
    x = np.linspace(0.0, 1.0, 361)
    size, angle = WHEEL.ripple(x)
    assert np.allclose(size, 22.0)
    late = np.unwrap(2 * np.pi * color.late_of(angle)) / (2 * np.pi)
    assert late[0] == pytest.approx(0.0, abs=1e-9) and late[-1] == pytest.approx(1.0, abs=1e-9)
    assert np.allclose(np.diff(late), 1 / 360)                                # a whole cycle later by the right-hand edge
    ire = {piece[2] for piece in WHEEL.luma}
    assert ire == {53.75}
    rgb = color.decode(53.75, size, angle, clip=False)
    assert rgb.min() >= 0.0 and rgb.max() <= 1.0


def test_the_detail_picture_has_fine_stripes_with_no_color_and_two_colors_that_meet():
    picture = color.detail(C)
    kinds = [name for _, _, name in picture.names]
    assert kinds == ["stripes", "green", "magenta"]
    (s0, s1, _), (g0, g1, _), (m0, m1, _) = picture.names
    assert g1 == m0                                                           # the two colors touch
    stripes = [p for p in picture.patches if s0 <= p.x0 and p.x1 <= s1]
    assert len(stripes) % 2 == 0 and len(stripes) >= 12
    assert all(p.size == (0.0, 0.0) for p in stripes)                         # the stripes are black and white
    widths = np.array([p.x1 - p.x0 for p in stripes])
    pair = 2 * widths.mean() * (AE - AS)                                      # one light and one dark stripe, in line periods
    assert np.allclose(widths, widths[0]) and pair * C == pytest.approx(1 / color.DETAIL_RATE)
    assert 0.7 <= color.DETAIL_RATE <= 0.9                                    # a little coarser than the ripple: fine detail
    assert {p.ire[0] for p in stripes} == {25.0, 75.0}
    green, magenta = picture.ripple(np.array([(g0 + g1) / 2, (m0 + m1) / 2]))[1]
    assert (green - magenta) % 360 == pytest.approx(180.0)                    # opposite colors: the ripple turns right over


# ------------------------------------------------------------ the signal

def test_the_brightness_part_is_part_1s_signal_untouched():
    signal = ColorSignal.line(BARS)
    plain = LineLoop(rows=1, row=0, picture=BARS.luma)
    t = np.linspace(-1.0, 3.0, 4001)
    assert np.array_equal(signal.level(t), plain.level(t))
    assert np.array_equal(signal.scan.beam_x(t), plain.beam_x(t))
    assert signal.cycles == C == 36.5 and signal.scan.rows == 1


def test_the_burst_is_two_whole_cycles_of_bare_ripple_where_part_1_put_it():
    signal = ColorSignal.line(BARS)
    start, end = ntsc.BURST_START, ntsc.BURST_START + color.BURST_CYCLES / C
    assert color.BURST_CYCLES == 2 and end < AS
    assert signal.burst_span(0.0) == pytest.approx((start, end))
    t = np.linspace(start, end, 400, endpoint=False)
    size, angle = signal.ripple(t)
    assert np.all(size == ntsc.IRE_BURST_PEAK) and np.all(angle == color.BURST_ANGLE)
    assert np.allclose(signal.wave(t), -ntsc.IRE_BURST_PEAK * np.sin(2 * np.pi * C * t))      # part 1's convention
    assert np.all(signal.level(t) == ntsc.IRE_BLANK)
    quiet = np.concatenate([np.linspace(0.0, start, 50, endpoint=False), np.linspace(end, AS, 50, endpoint=False)])
    assert np.all(signal.wave(quiet) == 0.0)                                  # sync and the porches carry none
    assert (signal.composite(t).max() - signal.composite(t).min()) == pytest.approx(40.0, abs=0.05)   # 40 IRE trough to crest


def test_a_ripple_that_does_not_leave_room_for_the_burst_is_refused():
    for bad in (0.0, -3.0, 20.5, 34.0, 36.0, 61.5, math.nan):
        with pytest.raises(ValueError, match="cycles"):
            ColorSignal.line(BARS, cycles=bad)
    assert ColorSignal.line(BARS, cycles=34.5).burst_span(0.0)[1] < AS
    assert ColorSignal.line(BARS, cycles=60.5).cycles == 60.5


@pytest.mark.parametrize("i", range(7))
def test_over_each_bar_the_ripple_has_that_bars_size_and_timing(i):
    signal = ColorSignal.line(BARS)
    _, rgb, ire, swing, angle = BARS_75[i]
    t = middle(i)
    size, got = signal.ripple(t)
    assert float(signal.level(t)) == pytest.approx(ire, abs=1e-4)
    assert float(size) == pytest.approx(swing / 2, abs=1e-4)
    around = np.linspace(t - 0.5 / C, t + 0.5 / C, 2001)                      # one whole cycle, inside the bar
    wave = signal.wave(around)
    assert wave.max() - wave.min() == pytest.approx(swing, abs=1e-3)
    assert np.allclose(signal.composite(around), signal.level(around) + wave)
    if angle is not None:
        assert float(got) == pytest.approx(angle, abs=1e-4)
        burst = -np.sin(2 * np.pi * C * around)                               # the television's own ripple, carried on
        lag = (around[np.argmax(wave)] - around[np.argmax(burst)]) * C
        assert lag % 1.0 == pytest.approx(color.late_of(angle), abs=2e-3)
    assert signal.rgb(t) == pytest.approx(rgb, abs=1e-9)                      # a perfect television gets the bar back
    gray = (ire - 7.5) / 92.5
    assert signal.gray(t) == pytest.approx([gray] * 3, abs=1e-5)              # a black-and-white one, its brightness


def test_nothing_is_painted_while_the_dot_is_off():
    signal = ColorSignal.line(BARS)
    for t in (0.01, ntsc.BURST_START + 0.01, AS - 1e-6, AE + 1e-6, 0.999):
        assert np.array_equal(signal.rgb(t), [0.0, 0.0, 0.0]) and np.array_equal(signal.gray(t), [0.0, 0.0, 0.0])
    assert signal.rgb(np.array([0.01, middle(1)])).shape == (2, 3)


def test_the_ripple_turns_over_from_one_line_to_the_next():
    signal = ColorSignal.line(BARS)
    t = np.linspace(0.0, 1.0, 3001, endpoint=False)
    assert signal.flips and signal.repeat == 2.0
    assert np.allclose(signal.wave(t + 1.0), -signal.wave(t), atol=1e-9)
    assert np.allclose(signal.composite(t + 2.0), signal.composite(t), atol=1e-9)
    whole = ColorSignal.line(BARS, cycles=36.5)
    assert np.abs(whole.wave(t)).max() == pytest.approx(43.868, abs=0.05)     # red and cyan are the biggest


def test_vertices_trace_the_signal_exactly_at_steps_and_closely_in_between():
    signal = ColorSignal.line(BARS)
    times, values = signal.vertices(0.25, 2.5)
    assert times[0] == 0.25 and times[-1] == 2.5 and np.all(np.diff(times) >= 0)
    probe = np.random.default_rng(3).uniform(0.25, 2.5, 4000)
    assert np.abs(np.interp(probe, times, values) - signal.composite(probe)).max() < 0.5          # IRE
    doubled = times[1:][np.diff(times) == 0]
    edge = 1.0 + ntsc.SYNC_END                                                # the end of a sync pulse: a step
    assert np.any(np.isclose(doubled, edge))
    at = np.flatnonzero(np.isclose(times, edge))
    assert values[at[0]] == ntsc.IRE_SYNC and values[at[-1]] == ntsc.IRE_BLANK
    bars = 1.0 + phase_of_x(np.arange(1, 7) / 7)                              # where one bar meets the next
    assert all(np.any(np.isclose(doubled, t)) for t in bars)
    assert len(times) < 2600                                                  # cheap enough to redraw on every frame
    t_level, v_level = signal.level_vertices(0.25, 2.5)
    assert np.allclose(np.interp(probe, t_level, v_level), signal.level(probe), atol=1e-9)


def test_the_band_is_the_room_the_ripple_takes_up():
    signal = ColorSignal.line(BARS)
    shapes = signal.band(0.0, 1.0)
    assert len(shapes) == 7                                                   # the burst and the six colored bars
    times, low, high = shapes[0]
    assert (times[0], times[-1]) == pytest.approx(signal.burst_span(0.0))
    assert np.allclose(low, -20.0) and np.allclose(high, 20.0)
    times, low, high = shapes[1]                                              # yellow
    assert (times[0], times[-1]) == pytest.approx((phase_of_x(1 / 7), phase_of_x(2 / 7)))
    assert np.allclose(high - low, 62.0675, atol=1e-3) and np.allclose((high + low) / 2, 68.9663, atol=1e-3)
    assert signal.band(0.0, 0.05) == []


def test_fade_in_brings_the_color_in_after_a_set_moment():
    signal = ColorSignal.line(BARS)
    signal.fade_in(4.0, over=2.0)
    assert signal.repeat is None                                              # it is no longer the same on every line
    red = middle(5)
    assert float(signal.ripple(red + 3)[0]) == 0.0 and signal.rgb(red + 3) == pytest.approx(signal.gray(red + 3))
    assert float(signal.ripple(red + 6)[0]) == pytest.approx(87.7363 / 2, abs=1e-4)
    assert 0.0 < float(signal.ripple(red + 4)[0]) < float(signal.ripple(red + 5)[0]) < 87.7363 / 2
    assert float(signal.gain(5.0)) == pytest.approx(0.5)
    assert float(signal.ripple(ntsc.BURST_START + 0.01 + 3)[0]) == 20.0       # the burst is there from the start
    assert signal.level(np.array([red + 3, red + 6])) == pytest.approx([28.243125, 28.243125])  # brightness never changes
    with pytest.raises(ValueError, match="over"):
        signal.fade_in(1.0, over=0.0)


def test_show_changes_the_picture_at_a_set_moment():
    signal = ColorSignal.line(WHEEL)
    signal.show(3.0, BARS)
    assert signal.repeat is None
    assert float(signal.level(2.5)) == 53.75 and float(signal.level(3.5)) != 53.75
    assert float(signal.ripple(2 + middle(1))[0]) == pytest.approx(22.0)
    assert float(signal.ripple(3 + middle(1))[0]) == pytest.approx(62.0675 / 2, abs=1e-4)
    assert signal.picture_at(2.99) is WHEEL and signal.picture_at(3.0) is BARS
    with pytest.raises(ValueError):
        signal.show(2.0, WHEEL)                                               # changes are added in time order


def test_slip_makes_the_pictures_ripple_late_and_early_but_not_the_bursts():
    signal = ColorSignal.line(FLAT)
    before = [float(v) for v in signal.ripple(middle(0, of=1))]
    signal.slip(2.0, late=0.1, period=80.0)
    assert signal.repeat is None
    assert [float(v) for v in signal.ripple(1.0 + middle(0, of=1))] == pytest.approx(before)     # nothing has happened yet
    t = np.linspace(2.0, 82.0, 801)
    assert signal.late(t).max() == pytest.approx(0.1, abs=1e-4) and signal.late(t).min() == pytest.approx(-0.1, abs=1e-4)
    assert float(signal.late(22.0)) == pytest.approx(0.1) and float(signal.late(1.9)) == 0.0
    worst = 22.0 + middle(0, of=1)
    size, angle = signal.ripple(worst)
    assert float(size) == pytest.approx(before[0])                            # no bigger, no smaller,
    assert (color.late_of(float(angle)) - color.late_of(before[1])) % 1.0 == pytest.approx(0.1, abs=2e-3)   # only later
    assert float(signal.ripple(22.0 + ntsc.BURST_START + 0.01)[1]) == color.BURST_ANGLE
    assert np.abs(signal.rgb(worst) - np.array(color.FLAT_RGB)).max() > 0.12  # and that is a different color
    assert float(signal.level(worst)) == pytest.approx(color.encode(color.FLAT_RGB)[0])
    with pytest.raises(ValueError, match="period"):
        signal.slip(20.0, late=0.1, period=0.0)


def test_a_whole_picture_has_ripple_only_where_the_dot_is_lit_and_a_burst_only_on_picture_lines():
    signal = ColorSignal.raster(9, BARS)
    plain = MiniRaster(9, picture=BARS.luma)
    t = np.linspace(0.0, 18.0, 18001, endpoint=False)
    assert np.array_equal(signal.level(t), plain.level(t)) and signal.scan.rows == 8
    assert signal.repeat == 18.0                                              # two pictures: the ripple turns over each one
    assert np.allclose(signal.composite(t + 18.0), signal.composite(t), atol=1e-9)
    assert not np.allclose(signal.composite(t + 9.0), signal.composite(t), atol=1.0)
    size, _ = signal.ripple(t)
    lit = plain.beam_on(t)
    in_burst = np.array([signal.burst_span(float(x)) is not None and
                         signal.burst_span(float(x))[0] <= x < signal.burst_span(float(x))[1] for x in t])
    assert np.all(size[~lit & ~in_burst] == 0.0)
    assert np.all(size[in_burst] == 20.0)
    assert signal.burst_span(0.3) is None and signal.burst_span(5.2) is None  # the two lines of vertical sync
    assert signal.burst_span(4.7) is not None                                 # the closing half line has one
    assert np.count_nonzero(size[lit]) > 0.8 * lit.sum()                      # six bars in seven are colored
    assert ColorSignal.raster(9, BARS, afterglow=0.3).scan.decay(9.0) == pytest.approx(0.3)
    assert ColorSignal.line(BARS, afterglow=0.5).scan.decay(1.0) == pytest.approx(0.5)


# ------------------------------------------------- taking it apart again

@pytest.mark.parametrize("kind", [SimpleSeparator, LineComb, TwoWires])
def test_every_separator_gets_a_patch_of_flat_color_back_exactly(kind):
    signal = ColorSignal.line(BARS)
    apart = kind(signal)
    for i, (_, rgb, ire, swing, angle) in enumerate(BARS_75):
        t = 1.0 + middle(i)
        assert float(apart.brightness(t)) == pytest.approx(ire, abs=1e-4)
        size, got = apart.ripple(t)
        assert float(size) == pytest.approx(swing / 2, abs=1e-4)
        if angle is not None:
            assert float(got) % 360 == pytest.approx(angle, abs=1e-3)
        assert apart.rgb(t) == pytest.approx(rgb, abs=1e-5)
        assert float(apart.color_part(t)) == pytest.approx(float(signal.wave(t)), abs=0.3)      # (read between two points)
    assert np.array_equal(apart.rgb(1.02), [0.0, 0.0, 0.0])                   # nothing painted while the dot is off
    assert apart.rgb(np.array([1.02, 1.5])).shape == (2, 3)
    t = apart.times                                                           # the moments it was worked out for
    assert len(t) == round(apart.repeat * C * apart.PER_CYCLE) and t[0] == 0.0 and t[-1] < apart.repeat
    assert np.allclose(apart.brightness(t) + apart.color_part(t), signal.composite(t), atol=1e-9)    # nothing is thrown away


def test_a_separator_needs_a_signal_that_repeats():
    signal = ColorSignal.line(BARS)
    signal.fade_in(2.0, 1.0)
    with pytest.raises(ValueError, match="repeat"):
        SimpleSeparator(signal)


def stripes_and_edge(signal):
    """Moments in the second line: a spread over the middle of the stripes, and the instant green meets magenta."""
    (s0, s1, _), (g0, g1, _), _ = signal.picture_at(0.0).names
    inner = np.linspace(s0 + 0.15 * (s1 - s0), s1 - 0.15 * (s1 - s0), 600)
    return 1.0 + phase_of_x(inner), 1.0 + float(phase_of_x(g1))


def test_the_simple_separator_takes_fine_stripes_for_color():
    signal = ColorSignal.line(color.detail(C))
    apart = SimpleSeparator(signal)
    stripes, _ = stripes_and_edge(signal)
    assert np.all(signal.ripple(stripes)[0] == 0.0)                           # no color was sent there
    false = apart.ripple(stripes)[0]
    assert false.min() > 15.0                                                 # about a burst's worth of color that never was
    late = np.unwrap(2 * np.pi * color.late_of(apart.ripple(stripes)[1])) / (2 * np.pi)
    assert abs(late[-1] - late[0]) > 1.0                                      # and it runs through the whole wheel
    sent = signal.level(stripes)
    kept = apart.brightness(stripes)
    assert sent.max() - sent.min() == 50.0
    assert kept.max() - kept.min() < 0.4 * 50.0                               # while the stripes themselves are smoothed away
    painted = apart.rgb(stripes)
    assert (painted.max(axis=1) - painted.min(axis=1)).max() > 0.25           # so the television paints color


def test_the_simple_separator_leaves_a_bump_where_two_colors_meet_and_it_alternates():
    signal = ColorSignal.line(color.detail(C))
    apart = SimpleSeparator(signal)
    _, edge = stripes_and_edge(signal)
    near = np.linspace(edge - 0.5 / C, edge + 0.5 / C, 201)
    error = apart.brightness(near) - signal.level(near)
    next_line = apart.brightness(near + 1.0) - signal.level(near + 1.0)
    bump = error - (error + next_line) / 2                                    # the part that is ripple left behind
    assert np.abs(bump).max() > 10.0                                          # IRE: a dot anyone can see
    assert np.allclose(next_line - (error + next_line) / 2, -bump, atol=1e-6)    # bright on one line, dark on the next
    far = np.array([edge - 3 / C, edge + 3 / C])
    assert np.allclose(apart.brightness(far), signal.level(far), atol=1e-4)   # and nothing a few cycles away


def test_the_line_comb_keeps_the_stripes_and_invents_no_color_when_every_line_is_alike():
    signal = ColorSignal.line(color.detail(C))
    comb = LineComb(signal)
    t = comb.times
    assert np.allclose(comb.brightness(t), signal.level(t), atol=1e-9)
    assert np.allclose(comb.color_part(t), signal.wave(t), atol=1e-9)
    stripes, _ = stripes_and_edge(signal)
    assert comb.ripple(stripes)[0].max() < 0.5
    with pytest.raises(ValueError, match="turn over"):
        LineComb(ColorSignal.line(BARS, cycles=36.5 + 0.0), lines=2)          # two lines back, the ripple is the same again


def test_the_line_comb_goes_wrong_where_one_line_differs_from_the_next():
    signal = ColorSignal.raster(9, BARS)
    comb = LineComb(signal)
    first = 1.0 + middle(5)                                                   # the first picture line: before it, vertical sync
    assert abs(float(comb.brightness(first)) - 28.2431) > 5.0
    inside = 3.0 + middle(5)
    assert float(comb.brightness(inside)) == pytest.approx(28.2431, abs=1e-3)


def test_two_wires_get_everything_back_stripes_edges_and_all():
    signal = ColorSignal.line(color.detail(C))
    wires = TwoWires(signal)
    t = wires.times
    assert np.allclose(wires.brightness(t), signal.level(t), atol=1e-9)
    assert np.allclose(wires.color_part(t), signal.wave(t), atol=1e-9)
    stripes, _ = stripes_and_edge(signal)
    assert wires.ripple(stripes)[0].max() < 1e-9
    painted = wires.rgb(stripes)
    assert (painted.max(axis=1) - painted.min(axis=1)).max() < 1e-9           # gray stripes stay gray


def test_separators_work_on_a_whole_picture_too():
    signal = ColorSignal.raster(9, color.detail(C))
    apart = SimpleSeparator(signal)
    assert apart.repeat == 18.0
    t = np.linspace(0.0, 18.0, 4000, endpoint=False)
    painted = apart.rgb(t)
    assert painted.shape == (4000, 3)
    assert np.all(painted[~signal.scan.beam_on(t)] == 0.0)
    assert np.allclose(apart.rgb(t + 18.0), painted, atol=1e-9)
    # The false color on the stripes is the other way round one picture later: that is what makes it shimmer.
    (s0, s1, _), _, _ = signal.picture_at(0.0).names
    t = 2.0 + phase_of_x(np.linspace(s0 + 0.3 * (s1 - s0), s1 - 0.3 * (s1 - s0), 50))
    now, later = apart.ripple(t), apart.ripple(t + 9.0)
    assert np.allclose((now[1] - later[1]) % 360, 180.0, atol=1e-3) and np.allclose(now[0], later[0], atol=1e-6)
    times, values = apart.vertices("brightness", 2.0, 3.0)
    assert times[0] == 2.0 and times[-1] == 3.0 and len(times) == len(values) > 500
    assert np.allclose(values, apart.brightness(times))
    with pytest.raises(ValueError, match="brightness or color"):
        apart.vertices("hue", 2.0, 3.0)
