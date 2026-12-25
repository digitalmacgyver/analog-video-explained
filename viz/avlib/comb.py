"""Comb filters in the miniature: telling color from brightness by comparing a line with its neighbors.

Appendix B1 (`avlib/color.py`) put a ripple on the brightness signal and took
the two apart again the simple way: whatever is smooth is brightness,
whatever is fast is color. That paints fine stripes in false color and leaves
dots where two colors meet. The cure rests on one fact about the signal: with
a whole number and a half of ripples to a line, and an odd number of lines to
a picture, the ripple arrives upside down on the next line and upside down
again at the same spot one picture later, while the picture itself has
mostly stayed as it was. Add the two and the ripple cancels; take one from
the other and the brightness cancels.

Appendix B1's pictures are the same on every line and never change. A comb is
only interesting where lines differ and where things move, so this module
adds pictures that do both:

    Film            what is sent: a picture for each row of the screen, in each picture of a short loop
    still_film      one of appendix B1's pictures, on every row, for ever
    patch_film      appendix B1's stripes and two patches of color; the patches have a top and a bottom
                    edge, the stripes can lean, and the patches can slide across them and back
    MovingRaster    part 1's scan, carrying a film's brightness
    MovingSignal    the signal on the wire for a film: an `avlib.color.ColorSignal`

and four ways of combing them, each an `avlib.color.Separator`:

    LineComb        this line and the line before it (a line comb)
    Comb2D          the line above and the line below, each as far as it can be trusted (a 2D comb)
    FrameComb       the same spot one picture earlier (a 3D comb)
    AdaptiveComb    the picture before where nothing has moved, the lines above and below where
                    something has, and the simple way where even those are no help (an adaptive comb)

A comb is given the signal on the wire and nothing else. What it knows
besides is what any television knows from the sync pulses: which stretches
of the signal are picture lines, and which are vertical sync. Every answer
is a pure function of the one clock, in line periods; levels are in IRE.

"Above" and "below" mean the line before and the line after on the wire. The
toy is interlaced, as the real signal is, so on the screen those are two
rows away.
"""

from __future__ import annotations

import math

import numpy as np

from . import color, ntsc
from .color import BURST_ANGLE, CYCLES, ColorPicture, ColorSignal, Patch, Separator
from .raster import AE, AS, MiniRaster

LEAN = 0.125                  # how far a film's stripes lean: pairs of light and dark to the right for each row down
STEP = 0.08                   # how far the patches slide from one picture to the next, as a share of the picture's width
MOST_STEP = 0.1               # further, and four steps would carry the patches off the stripes' side of the picture
STEPS = 4                     # steps out, and as many back
MIN_ROWS = 14                 # fewer rows than this, and a patch has no line inside it in each field
AFTERGLOW = 0.6               # how bright a point of the screen still is when the dot comes back to it
WAYS = ("picture", "above", "below", "simple")      # what a comb can lean on, in the order `weights` gives them

GREEN, MAGENTA = (0.0, 0.75, 0.0), (0.75, 0.0, 0.75)          # appendix B1's two opposite colors


# ---------------------------------------------------------------- films

class Film:
    """What is sent: for each picture of a loop of `frames` pictures and each row of the screen, a line's worth of picture.

    `row_of(frame, row)` gives the `ColorPicture` (patches across the width)
    for one row of one picture; it is asked once for each and the answer
    kept, so the same row is always the same object.
    """

    def __init__(self, rows: int, frames: int, row_of):
        if not isinstance(rows, (int, np.integer)) or rows < 1:
            raise ValueError(f"rows must be a whole number, 1 or more (got {rows!r})")
        if not isinstance(frames, (int, np.integer)) or frames < 1:
            raise ValueError(f"frames must be a whole number of pictures, 1 or more (got {frames!r})")
        self.rows, self.frames = int(rows), int(frames)
        self._row_of = row_of
        self._made: dict[tuple[int, int], ColorPicture] = {}

    def row(self, frame: int, row: int) -> ColorPicture:
        """What is sent on one row (0 is the top) of one picture. The loop goes round: picture `frames` is picture 0 again."""
        if not 0 <= row < self.rows:
            raise ValueError(f"row must be from 0 to {self.rows - 1} (got {row!r})")
        key = (int(frame) % self.frames, int(row))
        if key not in self._made:
            self._made[key] = self._row_of(*key)
        return self._made[key]


def still_film(picture: ColorPicture, rows: int) -> Film:
    """One picture, the same on every row, that never changes: what appendix B1 sent."""
    return Film(rows, 1, lambda frame, row: picture)


def slide(step: float = STEP, steps: int = STEPS) -> tuple[float, ...]:
    """How far to the left the patches are in each picture of a film in which they slide out, wait, and slide back.

    Each end is held for two pictures, so nothing ever jumps back to where
    it was two pictures ago, and the loop is an even number of pictures
    long, so the ripple comes round with it.
    """
    if not (isinstance(step, (int, float)) and 0 < step <= MOST_STEP):
        raise ValueError(f"step must be more than 0 and at most {MOST_STEP:g} of the picture's width (got {step!r})")
    out = [k * float(step) for k in range(steps + 1)]
    return tuple(out + out[::-1])


class PatchFilm(Film):
    """Appendix B1's hardest picture, given a top, a bottom, a lean and a movement.

    Fine black-and-white stripes at the left (`zone`), and at the right a
    patch of green beside a patch of magenta, on gray. The patches are only
    on the middle rows (`patch_rows`: the first, and one past the last).
    From each row to the next the stripes are `lean` pairs further right. In
    picture `f` the patches are `path[f]` of the width further left than in
    appendix B1, in front of the stripes where they reach them.
    """

    def __init__(self, cycles: float, rows: int, lean: float, path):
        if not isinstance(rows, (int, np.integer)) or rows < MIN_ROWS:
            raise ValueError(f"rows must be {MIN_ROWS} or more, so that a patch has a line inside it in each field (got {rows!r})")
        if not (isinstance(lean, (int, float)) and 0 <= lean <= 0.25):
            raise ValueError(f"lean must be from 0 to 0.25 of a pair a row: at half a pair, every line of a field is alike "
                             f"again (got {lean!r})")
        whole = color.detail(cycles)
        stripes = [p for p in whole.patches if p.name == "stripes"]
        green, magenta = (next(p for p in whole.patches if p.name == name) for name in ("green", "magenta"))
        self.zone = (stripes[0].x0, stripes[-1].x1)
        self.path = tuple(float(moved) for moved in path)
        room = green.x0 - self.zone[0]
        if not self.path or any(not 0 <= moved < room for moved in self.path):
            raise ValueError(f"each step of the path must be from 0 to less than {room:g} of the width, or the patches leave "
                             f"the picture (got {path!r})")
        top = max(4, int(rows) // 4)
        self.patch_rows = (top, int(rows) - top)
        self.lean = float(lean)
        self._stripe = 0.5 / (color.DETAIL_RATE * cycles * (AE - AS))        # one stripe, as `color.detail` sizes it
        self._gray = float(color.encode((0.5, 0.5, 0.5))[0])
        self._pair = (green.x0, green.x1, magenta.x1)
        self._pictures: dict[tuple, ColorPicture] = {}
        super().__init__(rows, len(self.path), self._row)

    def patches(self, frame: int) -> tuple[tuple[float, float], tuple[float, float]]:
        """Where across the picture the green patch and the magenta patch are in one picture: ((x0, x1), (x0, x1))."""
        g0, g1, m1 = (x - self.path[int(frame) % self.frames] for x in self._pair)
        return (g0, g1), (g1, m1)

    def _row(self, frame: int, row: int) -> ColorPicture:
        inside = self.patch_rows[0] <= row < self.patch_rows[1]
        key = ((self.lean * row) % 1.0, inside, self.path[frame] if inside else 0.0)
        if key not in self._pictures:
            self._pictures[key] = self._picture(*key)
        return self._pictures[key]

    def _picture(self, shift: float, inside: bool, moved: float) -> ColorPicture:
        (z0, z1), stripe, gray = self.zone, self._stripe, self._gray
        g0, g1, m1 = (x - moved for x in self._pair)

        def plain(a, b):
            return Patch(a, b, (gray, gray), (0.0, 0.0), (BURST_ANGLE, BURST_ANGLE))

        end = min(z1, g0) if inside else z1                 # the patches are in front of the stripes
        patches = [plain(0.0, z0)]
        turned = 2.0 * shift                                # the lean, in stripes
        k = math.floor(-turned)
        while z0 + (turned + k) * stripe < end:
            a, b = max(z0, z0 + (turned + k) * stripe), min(end, z0 + (turned + k + 1) * stripe)
            if b > a:
                level = 75.0 if k % 2 == 0 else 25.0
                patches.append(Patch(a, b, (level, level), (0.0, 0.0), (BURST_ANGLE, BURST_ANGLE), "stripes"))
            k += 1
        if not inside:
            return ColorPicture(patches + [plain(end, 1.0)])
        if g0 > end:
            patches.append(plain(end, g0))
        return ColorPicture(patches + [color.flat(g0, g1, GREEN, "green"), color.flat(g1, m1, MAGENTA, "magenta"),
                                       plain(m1, 1.0)])


def patch_film(cycles: float = CYCLES, rows: int = MIN_ROWS, lean: float = 0.0, path=(0.0,)) -> PatchFilm:
    """Stripes and two patches of color (`PatchFilm`): upright and still unless `lean` and `path` say otherwise."""
    return PatchFilm(cycles, rows, lean, path)


# ------------------------------------------------------------ the signal

class MovingRaster(MiniRaster):
    """Part 1's miniature picture (the scan, the two fields, the glow) with a brightness that follows a film.

    The scan repeats every picture, as it always did. Only the signal level
    has a longer repeat: the film's.
    """

    def __init__(self, lines: int, film: Film, afterglow: float = AFTERGLOW):
        if film.rows != lines - 1:
            raise ValueError(f"a picture of {lines} lines has {lines - 1} rows, and the film has {film.rows}")
        super().__init__(lines, picture=film.row(0, 0).luma, afterglow=afterglow)
        self.film = film
        on_line = {int(span.slot0): span.row for span in self._spans}
        self.line_rows = tuple(on_line.get(k) for k in range(self.lines))     # the row each line paints; None for vertical sync
        tables, pieces = {}, []
        for frame in range(film.frames):
            for k, row in enumerate(self.line_rows):
                picture = film.row(frame, 0 if row is None else row)
                if id(picture) not in tables:
                    tables[id(picture)] = MiniRaster(lines, picture=picture.luma)._pieces
                table = tables[id(picture)]
                mine = table[(table[:, 0] >= k) & (table[:, 0] < k + 1)]
                pieces.append(mine + np.array([frame * lines, frame * lines, 0.0, 0.0]))
        self._film_pieces = np.concatenate(pieces)
        self._film_period = float(film.frames * lines)

    def level(self, tau):
        """Signal level in IRE, without the colorburst, for the row and the picture the moment is in."""
        tp = np.mod(tau, self._film_period)
        p = self._film_pieces
        i = np.clip(np.searchsorted(p[:, 0], tp, side="right") - 1, 0, len(p) - 1)
        return p[i, 2] + (p[i, 3] - p[i, 2]) * (tp - p[i, 0]) / (p[i, 1] - p[i, 0])

    def waveform_vertices(self, t0: float, t1: float):
        """Exact polyline of `level` over [t0, t1]: (times, values), with doubled times at steps."""
        p, period = self._film_pieces, self._film_period
        offsets = np.arange(np.floor(t0 / period), np.floor(t1 / period) + 1) * period
        a = (offsets[:, None] + p[None, :, 0]).ravel()
        b = (offsets[:, None] + p[None, :, 1]).ravel()
        va, vb = np.tile(p[:, 2], offsets.size), np.tile(p[:, 3], offsets.size)
        keep = (b > t0) & (a < t1)
        a, b, va, vb = a[keep], b[keep], va[keep], vb[keep]
        ca, cb = np.maximum(a, t0), np.minimum(b, t1)
        times = np.column_stack([ca, cb]).ravel()
        values = np.column_stack([va + (vb - va) * (ca - a) / (b - a), va + (vb - va) * (cb - a) / (b - a)]).ravel()
        fresh = np.ones(times.size, dtype=bool)
        fresh[1:] = (np.diff(times) != 0) | (np.diff(values) != 0)
        return times[fresh], values[fresh]


class MovingSignal(ColorSignal):
    """The signal on the wire for a film: part 1's signal for each row's brightness, with that row's ripple on top.

    Everything appendix B1's panels ask a `ColorSignal` for is answered:
    `level`, `wave`, `composite`, `rgb`, `vertices`, and `scan` for a screen.
    What is sent is the film's to say, so `show`, `fade_in` and `slip` are
    not offered.
    """

    def __init__(self, lines: int, film: Film, cycles: float = CYCLES, afterglow: float = AFTERGLOW):
        raster = MovingRaster(lines, film, afterglow)
        super().__init__(lambda luma: raster, film.row(0, 0), cycles)
        self.lines, self.film, self._raster = raster.lines, film, raster

    @property
    def repeat(self) -> float:
        """Line periods after which the whole signal comes round again: the film's loop, twice over if the ripple needs it."""
        span = self.film.frames * self.lines
        return float(span if (self.cycles * span) % 1 == 0 else 2 * span)

    def frame_of(self, tau: float) -> int:
        """Which picture of the film is being sent at one moment."""
        return int(math.floor(tau / self.lines)) % self.film.frames

    def row_of(self, tau: float) -> int | None:
        """The row of the screen that the line this moment is in paints, or None for a line of vertical sync."""
        return self._raster.line_rows[int(math.floor(tau)) % self.lines]

    def picture_at(self, tau: float) -> ColorPicture:
        """What is being sent across the line this moment is in."""
        row = self.row_of(tau)
        return self.film.row(self.frame_of(tau), 0 if row is None else row)

    def ripple(self, tau):
        """(size, timing) of the ripple on the wire: IRE from its middle to its crest, and degrees on the standard's scale."""
        tau = np.asarray(tau, dtype=float)
        flat = tau.reshape(-1)
        size, angle = np.zeros(flat.shape), np.full(flat.shape, BURST_ANGLE)
        lit = np.asarray(self.scan.beam_on(flat))
        if lit.any():
            x = np.clip(np.asarray(self.scan.beam_x(flat[lit])), 0.0, 1.0)
            key = np.mod(np.floor(flat[lit]), self.film.frames * self.lines).astype(int)      # the picture and the line
            s, a = np.zeros(x.shape), np.full(x.shape, BURST_ANGLE)
            for k in np.unique(key):
                mine = key == k
                picture = self.film.row(k // self.lines, self._raster.line_rows[k % self.lines])
                s[mine], a[mine] = picture.ripple(x[mine])
            size[lit], angle[lit] = s, a
        burst = self._in_burst(flat)
        size, angle = np.where(burst, ntsc.IRE_BURST_PEAK, size), np.where(burst, BURST_ANGLE, angle)
        return size.reshape(tau.shape), angle.reshape(tau.shape)

    def _no(self, *args, **kwargs):
        raise NotImplementedError("what is sent is the film's to say: make another film instead")

    show = fade_in = slip = _no


# ------------------------------------------------------------- the combs

class Comb(Separator):
    """A comb filter: a way of taking the signal apart by comparing it with itself a line or a picture away.

    Besides what every `Separator` answers, a comb says what it leaned on at
    each moment. `weights(tau)` is how much of each of `WAYS` went into the
    color it took out: the same spot a picture before, the line above, the
    line below, the simple way. They add up to one. `offset(tau)` is how far
    away, in line periods, the one it leaned on most is (0 for the simple way).

    For showing the comparison itself: `compared(tau)` is how far away the
    stretch of signal this moment was held against is (never 0: where a
    comb leaned on nothing, it is the neighbor it tried first), and `other`
    is that stretch of signal.

    Lines are compared only where they are picture lines; a line of vertical
    sync is nobody's neighbor (`_normal`).
    """

    ALIKE, UNLIKE = 1.0, 5.0      # IRE: two lines that differ by less than the first are alike, by more than the second are not

    def __init__(self, signal: ColorSignal):
        self.frame = float(signal.scan.period)              # line periods to a picture
        super().__init__(signal)

    def _normal(self) -> np.ndarray:
        """1 at each of `times` that is part of a picture line, 0 in the vertical interval.

        A whole line counts from its sync pulse to the next. Of the half
        line that ends a field only the part up to the end of its picture
        counts, and of the half line that begins one only its picture and
        what follows.
        """
        scan = self.signal.scan
        normal = np.zeros(self.times.shape)
        for span in scan.paint_spans(0.0, self.repeat):
            start = span.slot0 if span.x0 <= 0.0 else span.t0
            end = span.slot0 + 1.0 if span.x1 >= 1.0 else span.t1
            normal[(self.times >= start) & (self.times < end)] = 1.0
        return normal

    def _differ(self, one: np.ndarray, other: np.ndarray, both: np.ndarray) -> np.ndarray:
        """How unlike two stretches of signal are around each moment, in IRE: their difference averaged over one ripple.

        Only moments at which `both` is 1 count. Where there are none within
        half a ripple, nothing vouches for the two being alike.
        """
        room = self._smooth(both)
        apart = self._smooth(np.abs(one - other) * both)
        return np.where(room > 1e-9, apart / np.maximum(room, 1e-9), np.inf)

    def _like(self, differ: np.ndarray) -> np.ndarray:
        """1 where two things are alike, 0 where they are not, and a smooth step in between."""
        return 1.0 - color._smoothstep((differ - self.ALIKE) / (self.UNLIKE - self.ALIKE))

    def _lean(self, picture, above, below, simple) -> None:
        self._weights = np.column_stack([np.broadcast_to(np.asarray(part, dtype=float), self.times.shape)
                                         for part in (picture, above, below, simple)])

    def _hold(self, compared, other) -> None:
        self._compared = np.broadcast_to(np.asarray(compared, dtype=float), self.times.shape)
        self._other = other

    def compared(self, tau):
        """How far away, in line periods, the stretch of signal this moment was held against is: -1, +1 or a picture back."""
        at = np.rint((np.asarray(tau, dtype=float) % self.repeat) / self._step).astype(int) % self.times.size
        return self._compared[at]

    def other(self, tau):
        """The signal this moment was held against, in IRE."""
        return self._read(self._other, tau)

    def other_vertices(self, t0: float, t1: float):
        """A polyline of `other` over [t0, t1]: (times, values), as `vertices` gives the two parts."""
        inside = np.arange(math.floor(t0 / self._step) + 1, math.ceil(t1 / self._step)) * self._step
        times = np.concatenate([[t0], inside[(inside > t0) & (inside < t1)], [t1]])
        return times, self.other(times)

    def weights(self, tau):
        """How much of each of `WAYS` the comb leaned on, (..., 4)."""
        return np.stack([self._read(self._weights[:, way], tau) for way in range(len(WAYS))], axis=-1)

    def offset(self, tau):
        """How far away, in line periods, what the comb leaned on most is: -1 the line above, +1 the line below, a picture back, or 0."""
        return np.array([-self.frame, -1.0, 1.0, 0.0])[np.argmax(self.weights(tau), axis=-1)]


class LineComb(Comb):
    """This line and the line before it: half their sum is taken as brightness, half their difference as color.

    Exact wherever the two lines carry the same picture, fine detail and
    all. Wrong wherever they do not. The first line of each field has no
    line before it, and is compared with the line after.
    """

    def _split(self, composite, level, wave):
        normal = self._normal()
        after = (self._back(normal, 1) == 0) & (self._back(normal, -1) == 1)
        other = np.where(after, self._back(composite, -1), self._back(composite, 1))
        self._lean(0.0, ~after, after, 0.0)
        self._hold(np.where(after, 1.0, -1.0), other)
        return (composite + other) / 2.0, (composite - other) / 2.0


class Comb2D(Comb):
    """The line above and the line below, each as far as it can be trusted to be like this one.

    The ripple on a neighboring line is upside down, so the two cannot be
    held against each other directly. Lines two apart can: their ripples
    are the same way up. So a neighbor is trusted where the lines either
    side of this one are alike (the picture is the same all the way down
    here), or where this line is like the line beyond that neighbor (the
    picture is the same on that side). Where neither neighbor can be
    trusted, the simple way is all that is left.
    """

    def _split(self, composite, level, wave):
        part, (above, below, simple), held = self._lines(composite)
        self._lean(0.0, above, below, simple)
        self._hold(*held)
        return composite - part, part

    def _lines(self, composite):
        """(what is taken as color; how much the line above, the line below and the simple way went into it; what was held against what).

        The last is (how far away, the signal there) for `_hold`: the
        neighbor leaned on more, or where neither was, the line above if
        there is one.
        """
        normal = self._normal()
        above, below, above2, below2 = (self._back(composite, lines) for lines in (1, -1, 2, -2))
        is_above, is_below, is_above2, is_below2 = (self._back(normal, lines) for lines in (1, -1, 2, -2))
        around = self._like(self._differ(above, below, normal * is_above * is_below))
        beyond_up = self._like(self._differ(composite, above2, normal * is_above * is_above2))
        beyond_down = self._like(self._differ(composite, below2, normal * is_below * is_below2))
        up = normal * is_above * np.maximum(around, beyond_up)
        down = normal * is_below * np.maximum(around, beyond_down)
        share = np.maximum(up, down)
        total = np.maximum(up + down, 1e-12)
        w_up, w_down, w_simple = share * up / total, share * down / total, 1.0 - share
        part = (w_up * (composite - above) / 2.0 + w_down * (composite - below) / 2.0
                + w_simple * (composite - self._smooth(composite)))
        after = (w_down > w_up) | ((share == 0.0) & (is_above == 0.0) & (is_below == 1.0))
        return part, (w_up, w_down, w_simple), (np.where(after, 1.0, -1.0), np.where(after, below, above))


def _turns_over_each_picture(signal: ColorSignal) -> None:
    if (2 * signal.cycles * signal.scan.period) % 2 != 1:
        raise ValueError("a comb over one picture needs the ripple to turn over in that time, and it does not")


class FrameComb(Comb):
    """The same spot one picture earlier, always: half the sum is brightness, half the difference is color.

    Exact on anything that has not moved, however fine. Where something has
    moved, the two pictures are not alike, and half of each is left in the other.
    """

    def __init__(self, signal: ColorSignal):
        _turns_over_each_picture(signal)
        super().__init__(signal)

    def _split(self, composite, level, wave):
        before = self._back(composite, self.frame)
        self._lean(1.0, 0.0, 0.0, 0.0)
        self._hold(-self.frame, before)
        return (composite + before) / 2.0, (composite - before) / 2.0


class AdaptiveComb(Comb2D):
    """Decided spot by spot: the picture before where nothing has moved, `Comb2D` where something has.

    Two pictures back the ripple is the same way up again, so this picture
    can be held against that one directly: where they are alike, nothing has
    moved lately and the picture before can be trusted.
    """

    def __init__(self, signal: ColorSignal):
        _turns_over_each_picture(signal)
        super().__init__(signal)

    def _split(self, composite, level, wave):
        lines, (above, below, simple), (neighbor, other) = self._lines(composite)
        before, before2 = self._back(composite, self.frame), self._back(composite, 2 * self.frame)
        still = self._like(self._smooth(np.abs(composite - before2)))
        part = still * (composite - before) / 2.0 + (1.0 - still) * lines
        self._lean(still, (1.0 - still) * above, (1.0 - still) * below, (1.0 - still) * simple)
        self._hold(np.where(still >= 0.5, -self.frame, neighbor), np.where(still >= 0.5, before, other))
        return composite - part, part
