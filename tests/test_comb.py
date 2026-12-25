"""The comb model: pictures that change down the screen and from one picture to the next, and four ways of combing them."""

import numpy as np
import pytest

from avlib import color, comb
from avlib.color import BARS, ColorSignal, SimpleSeparator
from avlib.comb import AdaptiveComb, Comb2D, Film, FrameComb, LineComb, MovingSignal
from avlib.raster import FieldLoop, MiniRaster, phase_of_x

C = color.CYCLES
L = 15                                    # lines to a picture
ROWS = L - 1
GRAY = 53.75                              # IRE: the mid gray the patches sit on
GREEN, MAGENTA = 48.2231, 36.1519         # IRE (SMPTE 170M p.18)
SIZE = 81.9253 / 2                        # IRE from the middle of the ripple to its crest, for both of them
EXACT = 1e-7                              # IRE: "exactly", allowing for rounding
# With 15 lines: field 1 paints rows 1, 3, ... 11 on lines 1 to 6 and half of row 13 on line 7; field 2 paints half of
# row 0 on line 8 and rows 2, 4, ... 12 on lines 9 to 14. The patches are on rows 4 to 9: lines 3, 4, 5 and 10, 11, 12.
TOP_LINES, MIDDLE_LINES, LAST_LINES, UNDER_LINES = (3, 10), (4, 11), (5, 12), (6, 13)


def at(line, x, frame=0):
    """The moment the dot is at picture x on a line of a picture."""
    return frame * L + line + float(phase_of_x(x))


def lit_times(signal, per_line=1168, span=None):
    """The moments over the signal's repeat (or the first `span` lines of it) at which the dot is lit, 32 to a ripple.

    They are the moments a separator works the signal out at. Between two
    of them it reads off a straight line, which cuts the corner of a step.
    """
    t = np.arange(round((signal.repeat if span is None else span) * per_line)) / per_line
    return t[signal.scan.beam_on(t)]


def one_ripple(moment):
    """32 of those moments, one whole ripple, centred on `moment`."""
    return (np.round(moment * C * 32) + np.arange(-16, 16)) / (C * 32)


def still(lean=0.0):
    return MovingSignal(L, comb.patch_film(C, ROWS, lean=lean), C)


def moving(step=comb.STEP, lean=comb.LEAN):
    return MovingSignal(L, comb.patch_film(C, ROWS, lean=lean, path=comb.slide(step)), C)


# ------------------------------------------------------------- the clue

def test_the_ripple_is_upside_down_on_the_next_line_and_at_the_same_spot_one_picture_later():
    signal = MovingSignal(L, comb.still_film(color.detail(C), ROWS), C)
    assert (2 * C) % 2 == 1 and L % 2 == 1 and (2 * C * L) % 2 == 1          # a half ripple left over, both ways
    line = 2.0 + np.linspace(0.0, 1.0, 4001, endpoint=False)                 # lines 2 and 3 are whole lines of one field
    assert np.abs(signal.wave(line)).max() == pytest.approx(SIZE, abs=0.05)
    assert np.allclose(signal.wave(line + 1.0), -signal.wave(line), atol=EXACT)
    assert np.array_equal(signal.level(line + 1.0), signal.level(line))      # while the brightness is the same
    picture = np.linspace(0.0, L, 20001, endpoint=False) + 1.23e-4           # (clear of the sync edges)
    assert np.allclose(signal.wave(picture + L), -signal.wave(picture), atol=EXACT)
    assert np.array_equal(signal.level(picture + L), signal.level(picture))
    assert np.allclose(signal.composite(picture + 2 * L), signal.composite(picture), atol=EXACT)
    # Appendix B1's own signal has the same clue in it.
    old = ColorSignal.raster(9, BARS)
    t = np.linspace(0.0, 9.0, 9001, endpoint=False)
    assert np.allclose(old.wave(t + 9.0), -old.wave(t), atol=EXACT)


# ---------------------------------------------------------- the pictures

def test_a_still_film_is_one_picture_on_every_row():
    film = comb.still_film(BARS, ROWS)
    assert (film.rows, film.frames) == (ROWS, 1)
    assert all(film.row(frame, row) is BARS for frame in (0, 1, 7) for row in range(ROWS))
    with pytest.raises(ValueError, match="row"):
        film.row(0, ROWS)
    with pytest.raises(ValueError, match="frames"):
        Film(ROWS, 0, lambda frame, row: BARS)


def test_the_patch_film_is_appendix_b_s_picture_with_its_patches_cut_short():
    film = comb.patch_film(C, ROWS)
    whole = color.detail(C)
    assert film.frames == 1 and film.patch_rows == (4, 10)                    # four rows clear above and below
    for row in range(ROWS):
        names = [name for _, _, name in film.row(0, row).names]
        assert names == (["stripes", "green", "magenta"] if 4 <= row < 10 else ["stripes"]), row
    assert film.row(0, 5).luma == whole.luma                                 # inside, it is that picture exactly
    (s0, s1, _), (g0, g1, _), (m0, m1, _) = whole.names
    assert film.zone == pytest.approx((s0, s1))
    assert np.allclose(film.patches(0), ((g0, g1), (m0, m1)))
    outside = film.row(0, 1)
    assert outside.luma[:len(outside.luma) - 1] == whole.luma[:len(outside.luma) - 1]      # the same stripes,
    size, _ = outside.ripple(np.linspace(0.0, 1.0, 501))
    assert np.all(size == 0.0)                                               # and no color at all
    assert outside.luma[-1][2:] == (GRAY, GRAY)
    assert film.row(0, 6) is film.row(0, 8) and film.row(0, 1) is film.row(0, 12)          # rows alike are one picture
    assert comb.patch_film(C, 20).patch_rows == (5, 15)                      # a taller picture: the middle half
    with pytest.raises(ValueError, match="rows"):
        comb.patch_film(C, 12)                                               # too few rows for a patch to have an inside


def test_leaning_stripes_are_different_on_every_line_of_a_field():
    film = comb.patch_film(C, ROWS, lean=comb.LEAN)
    assert comb.LEAN == 0.125                                                # an eighth of a pair a row
    x0, x1 = film.zone
    x = np.linspace(x0 + 0.01, x1 - 0.01, 400)

    def brightness(row):
        picture = film.row(0, row)
        starts = np.array([piece[0] for piece in picture.luma])
        return np.array([picture.luma[i][2] for i in np.searchsorted(starts, x, side="right") - 1])

    for row in range(ROWS - 8):
        assert set(brightness(row)) == {25.0, 75.0}
        assert 0.3 < np.mean(brightness(row) != brightness(row + 2)) < 0.7   # the next line of the field: half of it differs
        assert np.mean(brightness(row) != brightness(row + 4)) > 0.9         # the line after that: light where this is dark
        assert np.array_equal(brightness(row), brightness(row + 8))          # four lines on, the same again
    for row in range(ROWS):
        assert film.row(0, row).ripple(x)[0].max() == 0.0                    # stripes have no color in them
        assert film.row(0, row).luma[0][:2] == (0.0, x0)                     # and stay inside their zone
    with pytest.raises(ValueError, match="lean"):
        comb.patch_film(C, ROWS, lean=0.5)                                   # half a pair a row: every line of a field alike


def test_the_patches_slide_out_wait_and_slide_back():
    path = comb.slide(0.08)
    assert path == pytest.approx((0.0, 0.08, 0.16, 0.24, 0.32, 0.32, 0.24, 0.16, 0.08, 0.0))
    assert len(path) % 2 == 0 and comb.STEP == 0.08                          # a whole number of the ripple's two pictures
    film = comb.patch_film(C, ROWS, lean=comb.LEAN, path=path)
    assert film.frames == 10
    (g0, g1), (m0, m1) = film.patches(0)
    for frame, moved in enumerate(path):
        assert np.allclose(film.patches(frame), ((g0 - moved, g1 - moved), (m0 - moved, m1 - moved)))
        inside, outside = film.row(frame, 5), film.row(frame, 1)
        assert [name for _, _, name in outside.names] == ["stripes"]         # only the patches' rows change
        size, _ = inside.ripple(np.array([g0 - moved + 0.01, m1 - moved - 0.01, m1 - moved + 0.01]))
        assert size == pytest.approx([SIZE, SIZE, 0.0], abs=1e-3)
    assert film.patches(4)[0][0] < film.zone[1]                              # at the far end they are over the stripes
    assert film.row(4, 5).luma[-4][1] == pytest.approx(g0 - 0.32)            # which stop where the green begins
    assert film.row(13, 5).luma == film.row(3, 5).luma                       # and the film goes round
    with pytest.raises(ValueError, match="step"):
        comb.slide(0.0)
    with pytest.raises(ValueError, match="step"):
        comb.slide(0.2)                                                      # the patches would leave the picture
    with pytest.raises(ValueError, match="path"):
        comb.patch_film(C, ROWS, path=(0.0, 0.6))


# ------------------------------------------------------------ the signal

def test_the_signal_follows_the_row_and_the_picture():
    signal = moving(step=0.08)
    plain = MiniRaster(L)
    t = np.linspace(0.0, 2.0 * L, 5001)
    assert np.array_equal(signal.scan.beam_on(t), plain.beam_on(t)) and signal.scan.rows == ROWS
    assert np.array_equal(signal.scan.beam_x(t), plain.beam_x(t)) and signal.scan.period == L
    assert (signal.lines, signal.cycles, signal.film.frames) == (L, C, 10)
    x = 0.65                                                                 # in the green patch when the film starts
    assert float(signal.level(at(1, x))) == GRAY and float(signal.ripple(at(1, x))[0]) == 0.0
    assert float(signal.level(at(3, x))) == pytest.approx(GREEN, abs=1e-4)
    assert float(signal.ripple(at(3, x))[0]) == pytest.approx(SIZE, abs=1e-4)
    assert signal.rgb(at(3, x)) == pytest.approx((0.0, 0.75, 0.0), abs=EXACT)
    assert float(signal.level(at(3, x, frame=2))) == pytest.approx(MAGENTA, abs=1e-4)      # two pictures on: 0.16 further left
    assert signal.rgb(at(3, x, frame=2)) == pytest.approx((0.75, 0.0, 0.75), abs=EXACT)
    assert float(signal.level(at(3, x, frame=12))) == pytest.approx(MAGENTA, abs=1e-4)     # and again when it has gone round
    assert (signal.frame_of(at(3, x)), signal.frame_of(at(3, x, frame=12)), signal.frame_of(-0.5)) == (0, 2, 9)
    assert (signal.row_of(1.5), signal.row_of(3.5), signal.row_of(9.5), signal.row_of(0.5)) == (1, 5, 2, None)
    assert signal.picture_at(at(3, x, frame=2)) is signal.film.row(2, 5)
    assert np.array_equal(signal.rgb(0.5), [0.0, 0.0, 0.0])                  # vertical sync: nothing painted
    assert signal.scan.decay(L) == pytest.approx(comb.AFTERGLOW)             # the glow left when the dot comes back
    with pytest.raises(ValueError, match="rows"):
        MovingSignal(L + 2, comb.patch_film(C, ROWS), C)


def test_the_signal_comes_round_when_the_film_and_the_ripple_both_have():
    assert still().repeat == 2 * L                                           # one picture, and the ripple's two
    assert moving().repeat == 10 * L                                         # ten pictures: an even number already
    odd = MovingSignal(L, Film(ROWS, 3, lambda frame, row: BARS), C)
    assert odd.repeat == 6 * L
    signal = moving()
    t = np.linspace(0.0, signal.repeat, 30001, endpoint=False)
    assert np.allclose(signal.composite(t + signal.repeat), signal.composite(t), atol=EXACT)
    assert not np.allclose(signal.composite(t + 2 * L), signal.composite(t), atol=1.0)
    for change in (lambda: signal.show(5.0, BARS), lambda: signal.fade_in(5.0, 1.0), lambda: signal.slip(5.0, 0.1, 8.0)):
        with pytest.raises(NotImplementedError, match="film"):
            change()


def test_the_polyline_of_the_signal_is_right_across_a_change_of_row_and_of_picture():
    signal = moving()
    for t0, t1 in ((1.2, 3.4), (L - 0.7, L + 2.6), (4 * L + 8.5, 4 * L + 10.5)):
        times, values = signal.vertices(t0, t1)
        assert times[0] == t0 and times[-1] == t1 and np.all(np.diff(times) >= 0)
        probe = np.random.default_rng(5).uniform(t0, t1, 3000)
        assert np.abs(np.interp(probe, times, values) - signal.composite(probe)).max() < 0.5
        t_level, v_level = signal.level_vertices(t0, t1)
        assert np.allclose(np.interp(probe, t_level, v_level), signal.level(probe), atol=EXACT)


# ---------------------------------------------------------- the line comb

def test_the_line_comb_is_exact_where_neighboring_lines_are_alike_stripes_and_all():
    signal = MovingSignal(L, comb.still_film(color.detail(C), ROWS), C)
    apart = LineComb(signal)
    t = lit_times(signal)
    assert np.allclose(apart.brightness(t), signal.level(t), atol=EXACT)
    assert np.allclose(apart.color_part(t), signal.wave(t), atol=EXACT)
    for x, rgb in ((0.65, comb.GREEN), (0.85, comb.MAGENTA), (0.5, (0.5, 0.5, 0.5))):
        assert apart.rgb(at(4, x)) == pytest.approx(rgb, abs=1e-5)           # (a color is read over one whole ripple)
    simple = SimpleSeparator(signal)                                         # which the simple way cannot say
    assert np.abs(simple.brightness(t) - signal.level(t)).max() > 15.0
    # It works on appendix B1's own signal too.
    old = ColorSignal.raster(9, color.detail(C))
    t = lit_times(old)
    assert old.repeat == 18 and np.allclose(LineComb(old).brightness(t), old.level(t), atol=EXACT)


def test_the_first_line_of_each_field_is_compared_with_the_line_after():
    signal = still()
    apart = LineComb(signal)
    for line in range(L):
        want = 1.0 if line in (1, 8) else -1.0
        assert float(apart.offset(line + 0.6)) == want, line
        assert float(apart.offset(line + 0.6 + L)) == want
    assert apart.weights(1.6) == pytest.approx([0.0, 0.0, 1.0, 0.0]) and apart.weights(2.6) == pytest.approx([0.0, 1.0, 0.0, 0.0])
    assert comb.WAYS == ("picture", "above", "below", "simple")


def test_at_a_color_edge_the_line_comb_is_wrong_only_on_the_lines_at_the_edge():
    signal = still()
    apart = LineComb(signal)
    t = lit_times(signal, span=L)
    error = np.abs(apart.brightness(t) - signal.level(t))
    wrong = sorted({int(line) for line in np.floor(t[error > 1e-6])})
    assert wrong == sorted(TOP_LINES + UNDER_LINES)                          # a patch's top line, and the line under it
    (g0, _), (_, m1) = signal.film.patches(0)
    x = signal.scan.beam_x(t[error > 1e-6])
    assert x.min() == pytest.approx(g0, abs=2e-3) and x.max() == pytest.approx(m1, abs=2e-3)       # and only across the patches
    for line in MIDDLE_LINES + LAST_LINES:
        inside = t[np.floor(t) == line]
        assert np.allclose(apart.color_part(inside), signal.wave(inside), atol=EXACT)


@pytest.mark.parametrize("line, was, now", [(3, GRAY, MAGENTA), (10, GRAY, MAGENTA), (6, MAGENTA, GRAY), (13, MAGENTA, GRAY)])
def test_at_the_edge_half_the_ripple_is_left_in_the_brightness_and_half_the_color_is_lost(line, was, now):
    signal = still()
    apart = LineComb(signal)
    (_, _), (m0, m1) = signal.film.patches(0)
    middle = at(line, (m0 + m1) / 2)
    cycle = one_ripple(middle)                                               # one whole ripple, inside the magenta patch
    error = apart.brightness(cycle) - signal.level(cycle)
    assert error.mean() == pytest.approx((was - now) / 2, abs=1e-3)          # half way between the two lines' brightness,
    left = error - error.mean()
    assert np.sqrt(2 * np.mean(left ** 2)) == pytest.approx(SIZE / 2, abs=1e-3)          # with half a ripple on top: dots
    assert float(apart.ripple(middle)[0]) == pytest.approx(SIZE / 2, abs=1e-3)           # and half a color, sent or not
    assert float(signal.ripple(middle)[0]) == pytest.approx(SIZE if now == MAGENTA else 0.0, abs=1e-3)


# ----------------------------------------------------------- the 2D comb

def test_the_2d_comb_is_exact_at_those_edges():
    signal = still()
    apart = Comb2D(signal)
    t = lit_times(signal)
    assert np.allclose(apart.brightness(t), signal.level(t), atol=EXACT)
    assert np.allclose(apart.color_part(t), signal.wave(t), atol=EXACT)
    assert np.allclose(apart.brightness(apart.times) + apart.color_part(apart.times), signal.composite(apart.times), atol=EXACT)
    line = LineComb(signal)
    assert np.abs(line.brightness(t) - signal.level(t)).max() > 20.0         # where the line comb was out by this much


def test_the_2d_comb_leans_on_whichever_neighbor_is_more_like_this_line():
    signal = still()
    apart = Comb2D(signal)
    (_, _), (m0, m1) = signal.film.patches(0)
    x = (m0 + m1) / 2
    for line in TOP_LINES:                                                   # above is gray, below is the patch
        assert apart.weights(at(line, x)) == pytest.approx([0.0, 0.0, 1.0, 0.0], abs=EXACT)
        assert float(apart.offset(at(line, x))) == 1.0
    for line in MIDDLE_LINES:                                                # both are the patch: half each
        assert apart.weights(at(line, x)) == pytest.approx([0.0, 0.5, 0.5, 0.0], abs=EXACT)
        assert float(apart.offset(at(line, x))) == -1.0
    for line in LAST_LINES:                                                  # the patch's last line: above only
        assert apart.weights(at(line, x)) == pytest.approx([0.0, 1.0, 0.0, 0.0], abs=EXACT)
    for line in UNDER_LINES + (2, 9):                                        # gray, between a patch and something else:
        assert apart.weights(at(line, x)) == pytest.approx([0.0, 0.0, 0.0, 1.0], abs=EXACT)        # nothing vouches for either
        assert float(apart.offset(at(line, x))) == 0.0
    assert apart.weights(at(1, 0.5)) == pytest.approx([0.0, 0.0, 1.0, 0.0], abs=EXACT)     # a field's first line: below only
    weights = apart.weights(lit_times(signal))
    assert weights.shape[1] == 4 and np.allclose(weights.sum(axis=1), 1.0) and weights.min() >= 0.0


def test_a_line_of_vertical_sync_is_nobody_s_neighbor():
    signal = still()
    apart = Comb2D(signal)
    half = L // 2
    for line, phase, want in ((1, 0.3, [0.0, 0.0, 1.0, 0.0]),               # the first line of field 1: nothing above
                              (half, 0.3, [0.0, 1.0, 0.0, 0.0]),            # the half line that ends it: nothing below
                              (half + 1, 0.55, [0.0, 0.0, 1.0, 0.0]),       # the half line that begins field 2
                              (L - 1, 0.3, [0.0, 1.0, 0.0, 0.0])):          # the last line of the picture
        assert apart.weights(line + phase) == pytest.approx(want, abs=EXACT), line
    # The half line's picture stops short; the comb is right up to its last moment, and at the other half line's first.
    spans = {span.row: span for span in signal.scan.row_spans()}
    for moment in (spans[ROWS - 1].t1 - 1e-3, spans[0].t0 + 1e-3):
        assert float(apart.brightness(moment)) == pytest.approx(float(signal.level(moment)), abs=EXACT)
    simple = SimpleSeparator(signal)
    assert abs(float(simple.brightness(spans[ROWS - 1].t1 - 1e-3) - signal.level(spans[ROWS - 1].t1 - 1e-3))) > 5.0


def test_on_leaning_stripes_no_neighbor_is_alike_and_the_2d_comb_is_back_to_the_simple_way():
    signal = still(lean=comb.LEAN)
    apart, simple = Comb2D(signal), SimpleSeparator(signal)
    z0, z1 = signal.film.zone
    for line in TOP_LINES + MIDDLE_LINES + LAST_LINES:
        stripes = line + phase_of_x(np.linspace(z0 + 0.03, z1 - 0.03, 500))
        assert apart.weights(stripes)[:, 3].min() == pytest.approx(1.0, abs=EXACT)
        assert np.allclose(apart.brightness(stripes), simple.brightness(stripes), atol=EXACT)
        assert apart.ripple(stripes)[0].min() > 20.0                         # false color, as in appendix B1
    upright = Comb2D(still())                                                # stripes that stand up straight are no trouble
    stripes = 4.0 + phase_of_x(np.linspace(z0 + 0.03, z1 - 0.03, 500))
    assert upright.ripple(stripes)[0].max() < 1e-6
    # The patches are still told apart exactly, top line and all.
    (g0, _), (_, m1) = signal.film.patches(0)
    t = lit_times(signal, span=L)
    x = signal.scan.beam_x(t)
    patches = t[(x > g0 - 0.02) & (x < m1 + 0.02) & np.isin(np.floor(t), TOP_LINES + MIDDLE_LINES + LAST_LINES)]
    assert patches.size > 2000 and np.allclose(apart.brightness(patches), signal.level(patches), atol=EXACT)


def test_a_comb_says_what_it_held_this_line_against():
    signal = still()
    (_, _), (m0, m1) = signal.film.patches(0)
    x = (m0 + m1) / 2
    line, two, frame = LineComb(signal), Comb2D(signal), FrameComb(signal)
    t = lit_times(signal, span=L)
    for apart in (line, two, frame, AdaptiveComb(signal)):
        held = apart.compared(t)
        assert np.all(held != 0.0) and np.allclose(apart.other(t), signal.composite(t + held), atol=EXACT)
        times, values = apart.other_vertices(4.2, 4.9)
        assert times[0] == 4.2 and times[-1] == 4.9 and np.all(np.diff(times) > 0)
        assert np.allclose(values, apart.other(times))
    assert [float(line.compared(k + 0.6)) for k in (1, 2, 8, 9)] == [1.0, -1.0, 1.0, -1.0]
    assert float(frame.compared(at(4, x))) == -L
    # The 2D comb: the neighbor it leaned on more (above when it is a tie); where it leaned on neither, the line above.
    assert [float(two.compared(at(k, x))) for k in TOP_LINES + MIDDLE_LINES + LAST_LINES] == [1.0, 1.0, -1.0, -1.0, -1.0, -1.0]
    assert float(two.compared(at(UNDER_LINES[0], x))) == -1.0 and float(two.weights(at(UNDER_LINES[0], x))[3]) == 1.0
    assert float(two.compared(at(1, x))) == 1.0                              # (a field's first line has nothing above it)
    moved = moving()
    adaptive = AdaptiveComb(moved)
    t = lit_times(moved)
    back = adaptive.compared(t)
    assert set(np.unique(back)) == {-float(L), -1.0, 1.0}
    assert np.array_equal(back == -L, adaptive.weights(t)[:, 0] >= 0.5)


# ----------------------------------------------------------- the 3D comb

def test_the_3d_comb_is_exact_on_a_still_picture_leaning_stripes_included():
    signal = still(lean=comb.LEAN)
    apart = FrameComb(signal)
    t = lit_times(signal)
    assert np.allclose(apart.brightness(t), signal.level(t), atol=EXACT)
    assert np.allclose(apart.color_part(t), signal.wave(t), atol=EXACT)
    for x, rgb in ((0.65, comb.GREEN), (0.85, comb.MAGENTA), (0.5, (0.5, 0.5, 0.5))):
        assert apart.rgb(at(4, x)) == pytest.approx(rgb, abs=1e-5)
    z0, z1 = signal.film.zone
    stripes = 4.0 + phase_of_x(np.linspace(z0, z1, 500))
    assert apart.ripple(stripes)[0].max() < 1e-6                             # no false color at all
    assert float(apart.offset(3.4)) == -L and apart.weights(3.4) == pytest.approx([1.0, 0.0, 0.0, 0.0])
    everywhere = apart.times                                                 # sync and blanking too: nothing has moved
    assert everywhere[-1] > 2 * L - 0.01 and np.allclose(apart.brightness(everywhere), signal.level(everywhere), atol=EXACT)


def test_a_comb_over_a_picture_needs_the_ripple_to_turn_over_in_that_time():
    eight = ColorSignal(lambda luma: FieldLoop(15, picture=luma), BARS)      # a "picture" of eight lines: 292 ripples
    assert eight.scan.period == 8 and eight.repeat == 8
    for kind in (FrameComb, AdaptiveComb):
        with pytest.raises(ValueError, match="turn over"):
            kind(eight)


def changed(signal, t, back=1):
    """True at each moment whose spot is not as it was `back` pictures earlier."""
    flip = -1.0 if back % 2 else 1.0
    return ~(np.isclose(signal.level(t), signal.level(t - back * L), atol=EXACT)
             & np.isclose(signal.wave(t), flip * signal.wave(t - back * L), atol=EXACT))


def test_on_a_moving_picture_the_3d_comb_is_wrong_exactly_where_the_picture_changed():
    signal = moving()
    apart = FrameComb(signal)
    t = lit_times(signal)
    error = np.abs(apart.brightness(t) - signal.level(t))
    moved = changed(signal, t)
    assert 0.02 < moved.mean() < 0.2                                         # strips at the patches' edges, not the whole picture
    assert error[~moved].max() < EXACT                                        # nothing moved: exact
    assert np.mean(error[moved] > 1e-6) > 0.98 and error[moved].mean() > 8.0  # moved: wrong (but for the odd instant)
    rows = {signal.row_of(float(moment)) for moment in t[error > 1e-6]}
    assert rows == set(range(4, 10))                                         # only on the patches' rows
    # Just behind the magenta patch in the second picture: gray now, magenta one picture ago.
    (_, _), (_, m1) = signal.film.patches(1)
    spot = at(4, m1 + comb.STEP / 2, frame=1)
    cycle = one_ripple(spot)
    left = apart.brightness(cycle) - signal.level(cycle)
    assert left.mean() == pytest.approx((MAGENTA - GRAY) / 2, abs=1e-3)      # a shadow of it,
    assert np.sqrt(2 * np.mean((left - left.mean()) ** 2)) == pytest.approx(SIZE / 2, abs=1e-3)     # dots,
    assert float(apart.ripple(spot)[0]) == pytest.approx(SIZE / 2, abs=1e-3)                        # and half its color


# ------------------------------------------------------ the adaptive comb

def test_on_a_still_picture_the_adaptive_comb_is_the_3d_comb():
    signal = still(lean=comb.LEAN)
    apart = AdaptiveComb(signal)
    t = lit_times(signal)
    assert np.allclose(apart.weights(t), [1.0, 0.0, 0.0, 0.0], atol=EXACT)
    assert np.allclose(apart.brightness(t), signal.level(t), atol=EXACT)
    assert np.allclose(apart.color_part(t), signal.wave(t), atol=EXACT)


def spread(mask, t, cycles):
    """True at each moment within `cycles` ripples, along its own line, of a moment where `mask` is true."""
    out = mask.copy()
    reach = int(np.ceil(cycles / C / (t[1] - t[0])))
    for shift in range(1, reach + 1):
        near = np.abs(t[shift:] - t[:-shift]) <= cycles / C
        out[shift:] |= mask[:-shift] & near
        out[:-shift] |= mask[shift:] & near
    return out


def test_the_adaptive_comb_is_the_3d_comb_where_the_picture_is_still_and_the_2d_comb_where_it_moved():
    signal = moving()
    adaptive, frame, lines = AdaptiveComb(signal), FrameComb(signal), Comb2D(signal)
    t = lit_times(signal)
    moved = changed(signal, t)
    lately = moved | changed(signal, t, back=2)
    quiet = ~spread(lately, t, 0.75)                                         # still, and not within a ripple of a change
    weights = adaptive.weights(t)
    assert quiet.mean() > 0.6 and moved.mean() > 0.02
    assert np.allclose(weights[quiet, 0], 1.0, atol=EXACT)
    assert np.allclose(adaptive.brightness(t[quiet]), frame.brightness(t[quiet]), atol=EXACT)
    assert np.allclose(adaptive.brightness(t[quiet]), signal.level(t[quiet]), atol=EXACT)
    assert np.allclose(weights[moved, 0], 0.0, atol=EXACT)
    assert np.allclose(adaptive.brightness(t[moved]), lines.brightness(t[moved]), atol=EXACT)
    assert np.allclose(weights[moved, 1:], lines.weights(t[moved])[:, 1:], atol=EXACT)
    assert np.allclose(weights.sum(axis=1), 1.0)
    # So the mess the 3D comb left is gone,
    worst = lambda apart: np.abs(apart.brightness(t) - signal.level(t))      # noqa: E731
    assert worst(frame)[moved].mean() > 8.0
    over_flat = moved & (np.abs(lines.brightness(t) - signal.level(t)) < EXACT)
    assert over_flat.sum() > 0.3 * moved.sum() and worst(adaptive)[over_flat].max() < EXACT
    # except where the patches have just uncovered leaning stripes: no line is alike there, so it is the simple way.
    simple_way = moved & (weights[:, 3] > 0.99)
    assert simple_way.sum() > 0.1 * moved.sum()
    z0, z1 = signal.film.zone
    x = signal.scan.beam_x(t[simple_way])
    assert np.mean((x > z0 - 0.01) & (x < z1 + 0.01)) > 0.9
    assert worst(adaptive)[simple_way].mean() > 3.0
    assert worst(adaptive).mean() < 0.4 * worst(frame).mean() < 0.1 * worst(lines).mean()


@pytest.mark.parametrize("kind", [LineComb, Comb2D, FrameComb, AdaptiveComb])
def test_every_comb_throws_nothing_away_and_paints_nothing_while_the_dot_is_off(kind):
    signal = moving()
    apart = kind(signal)
    t = apart.times
    assert len(t) == round(signal.repeat * C * apart.PER_CYCLE)
    assert np.allclose(apart.brightness(t) + apart.color_part(t), signal.composite(t), atol=EXACT)
    assert np.array_equal(apart.rgb(0.5), [0.0, 0.0, 0.0])
    assert apart.rgb(np.array([0.5, 3.6])).shape == (2, 3)
    assert apart.weights(np.array([0.5, 3.6])).shape == (2, 4) and apart.offset(np.array([0.5, 3.6])).shape == (2,)
    weights = apart.weights(t)
    assert np.allclose(weights.sum(axis=1), 1.0) and weights.min() >= 0.0


@pytest.mark.parametrize("lines, cycles", [(15, 34.5), (21, 60.5)])
def test_the_ladder_holds_for_other_pictures_and_other_ripples(lines, cycles):
    rows = lines - 1
    signal = MovingSignal(lines, comb.patch_film(cycles, rows, lean=comb.LEAN, path=comb.slide(0.05)), cycles)
    per_line = round(cycles * 32)
    t = np.arange(round(signal.repeat * per_line)) / per_line
    t = t[signal.scan.beam_on(t)]
    error = lambda apart: np.abs(apart.brightness(t) - signal.level(t)).mean()            # noqa: E731
    simple, two, three, adaptive = (error(kind(signal)) for kind in (SimpleSeparator, Comb2D, FrameComb, AdaptiveComb))
    assert adaptive < three < simple and adaptive < 0.25 * two and two <= simple + 1e-9
    plain = MovingSignal(lines, comb.patch_film(cycles, rows), cycles)        # still, stripes upright
    t = np.arange(round(plain.repeat * per_line)) / per_line
    t = t[plain.scan.beam_on(t)]
    assert np.abs(LineComb(plain).brightness(t) - plain.level(t)).max() > 15.0
    for kind in (Comb2D, FrameComb, AdaptiveComb):
        assert np.allclose(kind(plain).brightness(t), plain.level(t), atol=EXACT), kind.__name__


def test_the_article_s_table_of_how_far_out_each_one_is():
    # blogs/comb_filters/article.md, "The ladder in numbers": the mean error in the brightness, in IRE, at the defaults.
    table = {"edges": (still(), (8.1, 1.8, 0.0, 0.0, 0.0)),
             "leaning": (still(lean=comb.LEAN), (8.3, 6.4, 7.5, 0.0, 0.0)),
             "sliding": (moving(), (7.5, 5.8, 6.8, 1.6, 0.5))}
    for name, (signal, printed) in table.items():
        t = lit_times(signal)
        for kind, figure in zip((SimpleSeparator, LineComb, Comb2D, FrameComb, AdaptiveComb), printed):
            apart = kind(signal)
            out_by = float(np.abs(apart.brightness(t) - signal.level(t)).mean())
            assert round(out_by, 1) == figure, (name, kind.__name__, out_by)
            if figure == 0.0:
                assert out_by < EXACT, (name, kind.__name__)                 # a nought in the table is exact, not rounded
