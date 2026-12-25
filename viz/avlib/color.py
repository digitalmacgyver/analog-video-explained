"""Color in the miniature: the ripple that rides on the brightness signal, and ways of taking the two apart again.

Parts 1 to 3 sent one number at each moment, how bright. NTSC color keeps
that signal as it was and adds a small fast ripple on top of it. How big the
ripple is says how strong the color is. When its crests fall, measured
against the colorburst at the start of the line, says which color.

Everything here is a pure function of the one clock, `tau`, in line periods,
and levels are in IRE units, as in `avlib/raster.py`. The arithmetic is the
real one (SMPTE 170M-2004, pp.4, 7 and 16; its own table of color bars, p.18,
is the test). Two things are exaggerated so that they can be seen: the toy
has 36.5 ripples to a line where NTSC has 227.5, and its colorburst is 2
ripples long where NTSC's is 9.

    encode, decode      a color <-> a brightness, a ripple size and a ripple timing
    ColorPicture        what is sent: patches across the width of the picture
    ColorSignal         the signal on the wire: part 1's signal plus the ripple
    Separator           a television's way of pulling the two apart again:
      SimpleSeparator     the smooth part is brightness, the fast part is color
      LineComb            compare each line with the one before (Appendix B2 starts here)
      TwoWires            never mix them in the first place (Appendix B3 starts here)

A ripple's timing is kept as an angle in degrees on the standard's own scale,
on which the colorburst is at 180. `late_of` turns it into the words the
video uses: how far behind the burst's crests this ripple's crests come, as a
fraction of a cycle.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from . import ntsc
from .raster import AE, AS, LineLoop, MiniRaster, Switched, phase_of_x

CYCLES = 36.5                 # ripples to a line in the toy (227.5 in NTSC: SMPTE 170M p.8)
MIN_CYCLES, MAX_CYCLES = 34.5, 60.5      # fewer, and the burst runs into the picture; more, and the ripple is too fine to see
BURST_CYCLES = 2              # ripples in the toy's colorburst (9 in NTSC: p.9)
BURST_ANGLE = 180.0           # the burst's timing on the standard's scale (p.7, note 2)

# SMPTE 170M p.4: how bright a color is.  p.16 and p.7: how far each color-difference signal swings the ripple.
RED, GREEN, BLUE = 0.299, 0.587, 0.114
SETUP_GAIN = (ntsc.IRE_WHITE - ntsc.IRE_BLACK) / 100.0        # 0.925: brightness is squeezed to make room for the setup
K_BLUE = SETUP_GAIN * 0.492111           # IRE of ripple, in step with the reference, for each unit of blue less brightness
K_RED = SETUP_GAIN * 0.877283            # IRE of ripple, a quarter cycle from it, for each unit of red less brightness

DETAIL_RATE = 0.8             # the fine stripes of `detail`: this many light-and-dark pairs to one ripple
FLAT_RGB = (0.85, 0.5, 0.2)   # the one color of `FLAT`: an orange, which turns red or yellow when its timing slips


# ------------------------------------------------------- the arithmetic

def _parts(ire, size, angle):
    """Brightness, blue less brightness and red less brightness (0 to 100 scale) from a level, a ripple size and a timing."""
    ire, size, radians = np.asarray(ire, dtype=float), np.asarray(size, dtype=float), np.radians(angle)
    return (ire - ntsc.IRE_BLACK) / SETUP_GAIN, size * np.cos(radians) / K_BLUE, size * np.sin(radians) / K_RED


def encode(rgb):
    """A color (red, green, blue, each 0 to 1) as the signal carries it: (brightness in IRE, ripple size in IRE, ripple timing in degrees).

    The size is from the middle of the ripple to its crest; the standard's
    tables give twice that, trough to crest. Works on one color or on an
    array of them (..., 3).
    """
    rgb = 100.0 * np.asarray(rgb, dtype=float)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    y = RED * r + GREEN * g + BLUE * b
    u, v = K_BLUE * (b - y), K_RED * (r - y)
    return SETUP_GAIN * y + ntsc.IRE_BLACK, np.hypot(u, v), np.degrees(np.arctan2(v, u)) % 360.0


def decode(ire, size, angle, clip: bool = True):
    """The color a brightness, a ripple size and a ripple timing stand for: `encode` the other way.

    What no screen can show (darker than black, brighter than white) is cut
    off unless `clip` is False.
    """
    y, blue_less, red_less = _parts(ire, size, angle)
    r, b = y + red_less, y + blue_less
    g = (y - RED * r - BLUE * b) / GREEN
    rgb = np.stack([r, g, b], axis=-1) / 100.0
    return np.clip(rgb, 0.0, 1.0) if clip else rgb


def late_of(angle):
    """How far behind the burst's crests a ripple of this timing has its crests, as a fraction of a cycle (0 up to 1)."""
    return ((BURST_ANGLE - np.asarray(angle, dtype=float)) % 360.0) / 360.0


# ---------------------------------------------------------- the pictures

@dataclass(frozen=True)
class Patch:
    """One stretch of a picture's width. Brightness, ripple size and ripple timing each run evenly from its left end to its right."""

    x0: float
    x1: float
    ire: tuple[float, float]
    size: tuple[float, float]
    angle: tuple[float, float]
    name: str = ""


def flat(x0: float, x1: float, rgb, name: str = "") -> Patch:
    """A patch of one color."""
    ire, size, angle = (float(v) for v in encode(rgb))
    return Patch(float(x0), float(x1), (ire, ire), (size, size), (angle, angle), name)


class ColorPicture:
    """What is sent: patches across the width of the picture, the same on every line (as part 1's pictures are).

    `luma` is its brightness in the form `avlib.raster`'s models take, so
    sync, blanking and the scan are part 1's own. `ripple(x)` is the size and
    timing of the ripple at a place across the picture (a patch owns its left
    edge). `names` are the stretches that have a name, for labels.
    """

    def __init__(self, patches):
        self.patches = tuple(patches)
        whole = (self.patches and self.patches[0].x0 == 0.0 and self.patches[-1].x1 == 1.0
                 and all(p.x1 > p.x0 for p in self.patches)
                 and all(p.x1 == q.x0 for p, q in zip(self.patches, self.patches[1:])))
        if not whole:
            raise ValueError("a picture's patches must run from 0 to 1 without gaps")
        self.luma = tuple((p.x0, p.x1, p.ire[0], p.ire[1]) for p in self.patches)
        self._x0 = np.array([p.x0 for p in self.patches])
        self._width = np.array([p.x1 - p.x0 for p in self.patches])
        self._size = np.array([p.size for p in self.patches], dtype=float)
        self._angle = np.array([p.angle for p in self.patches], dtype=float)
        self.edges = tuple(p.x0 for p in self.patches[1:])
        names = []
        for p in self.patches:                                  # neighbours of one name are one stretch
            if p.name and names and names[-1][2] == p.name and names[-1][1] == p.x0:
                names[-1] = (names[-1][0], p.x1, p.name)
            elif p.name:
                names.append((p.x0, p.x1, p.name))
        self.names = tuple(names)

    def ripple(self, x):
        """(size, timing) of the ripple at picture x (0 is the left edge, 1 the right)."""
        x = np.asarray(x, dtype=float)
        i = np.clip(np.searchsorted(self._x0, x, side="right") - 1, 0, len(self.patches) - 1)
        along = np.clip((x - self._x0[i]) / self._width[i], 0.0, 1.0)
        size = self._size[i, 0] + (self._size[i, 1] - self._size[i, 0]) * along
        angle = self._angle[i, 0] + (self._angle[i, 1] - self._angle[i, 0]) * along
        return size, angle


def _bars() -> ColorPicture:
    """Color bars at three-quarter strength, in the standard order (SMPTE 170M p.18, Table 3)."""
    colors = [("white", (1, 1, 1)), ("yellow", (1, 1, 0)), ("cyan", (0, 1, 1)), ("green", (0, 1, 0)),
              ("magenta", (1, 0, 1)), ("red", (1, 0, 0)), ("blue", (0, 0, 1))]
    edges = [i / len(colors) for i in range(len(colors))] + [1.0]
    return ColorPicture(flat(edges[i], edges[i + 1], 0.75 * np.array(rgb), name) for i, (name, rgb) in enumerate(colors))


def _strength() -> ColorPicture:
    """One color growing from none at all to strong, at one brightness: gray at the left, red at the right."""
    ire, most, angle = 45.0, 40.0, float(encode((0.75, 0.0, 0.0))[2])
    return ColorPicture([Patch(0.0, 0.12, (ire, ire), (0.0, 0.0), (angle, angle)),
                         Patch(0.12, 0.88, (ire, ire), (0.0, most), (angle, angle)),
                         Patch(0.88, 1.0, (ire, ire), (most, most), (angle, angle))])


def _wheel() -> ColorPicture:
    """One size of ripple arriving steadily later across the line: in step with the burst at the left, a whole cycle late at the right."""
    return ColorPicture([Patch(0.0, 1.0, (53.75, 53.75), (22.0, 22.0), (BURST_ANGLE, BURST_ANGLE - 360.0))])


def detail(cycles: float = CYCLES, pairs: int = 9) -> ColorPicture:
    """The picture that defeats a simple television: fine black-and-white stripes, and two opposite colors side by side.

    The stripes are a little coarser than the ripple (`DETAIL_RATE` pairs of
    light and dark to one ripple), so their size depends on how many ripples
    there are to a line.
    """
    gray = float(encode((0.5, 0.5, 0.5))[0])
    stripe = 0.5 / (DETAIL_RATE * cycles * (AE - AS))           # one stripe, as a share of the picture's width
    start = 0.07
    patches = [Patch(0.0, start, (gray, gray), (0.0, 0.0), (BURST_ANGLE, BURST_ANGLE))]
    for k in range(2 * pairs):
        level = 75.0 if k % 2 == 0 else 25.0
        patches.append(Patch(start + k * stripe, start + (k + 1) * stripe, (level, level), (0.0, 0.0),
                             (BURST_ANGLE, BURST_ANGLE), "stripes"))
    end = patches[-1].x1
    patches += [Patch(end, 0.54, (gray, gray), (0.0, 0.0), (BURST_ANGLE, BURST_ANGLE)),
                flat(0.54, 0.75, (0.0, 0.75, 0.0), "green"), flat(0.75, 0.96, (0.75, 0.0, 0.75), "magenta"),
                Patch(0.96, 1.0, (gray, gray), (0.0, 0.0), (BURST_ANGLE, BURST_ANGLE))]
    return ColorPicture(patches)


BARS = _bars()
STRENGTH = _strength()
WHEEL = _wheel()
FLAT = ColorPicture([flat(0.0, 1.0, FLAT_RGB, "orange")])


# ------------------------------------------------------------ the signal

def _smoothstep(s):
    s = np.clip(s, 0.0, 1.0)
    return s * s * (3.0 - 2.0 * s)


class ColorSignal:
    """The signal on the wire: part 1's signal (`scan`, which also says where the dot is) with the color ripple on top.

    `level` is the brightness part, exactly as parts 1 to 3 had it. `wave` is
    the ripple: the colorburst after each sync pulse, and during the picture
    whatever the picture asks for at the place the dot has reached.
    `composite` is their sum, which is all a television is given.

    `scan_of(luma)` builds the scan for a picture's brightness; `line` and
    `raster` are the two the series uses. The scan is a `raster.Switched`, so
    a screen panel can be handed `signal.scan` as its model.
    """

    EPS = 1e-9                    # how close to an edge "just before" and "just after" are, in line periods
    PER_CYCLE = 24                # points drawn to each ripple by `vertices`

    def __init__(self, scan_of, picture: ColorPicture, cycles: float = CYCLES):
        ok = (isinstance(cycles, (int, float)) and math.isfinite(cycles) and MIN_CYCLES <= cycles <= MAX_CYCLES
              and (2 * cycles) % 2 == 1)
        if not ok:
            raise ValueError(f"cycles must be a whole number and a half, from {MIN_CYCLES:g} to {MAX_CYCLES:g}, so that "
                             f"the ripple turns over from line to line and the burst fits (got {cycles!r})")
        self.cycles = float(cycles)
        self._scan_of = scan_of
        self._pictures = [picture]
        self._from = np.zeros(0)              # when each later picture takes over
        self.scan = Switched([(-np.inf, scan_of(picture.luma))])
        self._fade = None                     # (at, over): the color comes in
        self._slip = None                     # (at, late, period): the picture's ripple swings late and early
        self.burst_length = BURST_CYCLES / self.cycles

    @classmethod
    def line(cls, picture: ColorPicture, cycles: float = CYCLES, afterglow: float = 0.8) -> "ColorSignal":
        """One picture line over and over, painted on a screen one row tall.

        `afterglow` is how bright a point still is when the dot comes back to
        it a line later: high, so the whole row stays in view and its colors can be read.
        """
        def scan_of(luma):
            model = LineLoop(rows=1, row=0, picture=luma)
            model.persistence = 1.0 / math.log(1.0 / afterglow)
            return model
        return cls(scan_of, picture, cycles)

    @classmethod
    def raster(cls, lines: int, picture: ColorPicture, cycles: float = CYCLES, afterglow: float = 0.3) -> "ColorSignal":
        """Part 1's whole miniature picture, `lines` lines to a frame in two fields."""
        return cls(lambda luma: MiniRaster(lines, picture=luma, afterglow=afterglow), picture, cycles)

    # ---------------------------------------------------- changes over time

    def fade_in(self, at: float, over: float) -> None:
        """No color before `at`; all of it `over` line periods later. The burst and the brightness are there throughout."""
        if not over > 0:
            raise ValueError(f"the color must come in over some time: over must be greater than zero (got {over!r})")
        self._fade = (float(at), float(over))

    def show(self, at: float, picture: ColorPicture) -> None:
        """From `at` on, the picture sent is another one. Changes are added in time order."""
        self.scan.add(at, self._scan_of(picture.luma))
        self._pictures.append(picture)
        self._from = np.append(self._from, float(at))

    def slip(self, at: float, late: float, period: float) -> None:
        """From `at` on, the picture's ripple swings up to `late` cycles late, then as far early, once every `period` lines.

        The burst is left alone, so against the television's own ripple the
        color's timing is wrong. It stands for a timing error that built up
        between a line's burst and its picture, as on a tape. The slip in the
        brightness that would go with it is `late / cycles` of a line, far
        too small to draw.
        """
        if not period > 0:
            raise ValueError(f"period must be greater than zero (got {period!r})")
        self._slip = (float(at), float(late), float(period))

    def gain(self, tau):
        """How much of the color is there: 0 to 1."""
        tau = np.asarray(tau, dtype=float)
        if self._fade is None:
            return np.ones(tau.shape)
        at, over = self._fade
        return _smoothstep((tau - at) / over)

    def late(self, tau):
        """How late the picture's ripple is running against the burst, in cycles (negative is early)."""
        tau = np.asarray(tau, dtype=float)
        if self._slip is None:
            return np.zeros(tau.shape)
        at, late, period = self._slip
        return np.where(tau >= at, late * np.sin(2 * np.pi * (tau - at) / period), 0.0)

    def picture_at(self, tau: float) -> ColorPicture:
        """The picture being sent at one moment."""
        return self._pictures[int(np.searchsorted(self._from, tau, side="right"))]

    @property
    def flips(self) -> bool:
        """True if the ripple turns over from one line to the next (it has an odd half cycle to a line), as NTSC's does."""
        return (2 * self.cycles) % 2 == 1

    @property
    def repeat(self) -> float | None:
        """Line periods after which the whole signal comes round again, or None if it never does."""
        if self._fade is not None or self._slip is not None or len(self._pictures) > 1:
            return None
        period = self.scan.period
        for times in (1, 2):
            if abs(self.cycles * period * times - round(self.cycles * period * times)) < 1e-9:
                return period * times
        return None

    # ------------------------------------------------------------ the parts

    def level(self, tau):
        """The brightness part, in IRE: sync, blanking and picture, as in parts 1 to 3."""
        return self.scan.level(tau)

    def burst_span(self, tau: float) -> tuple[float, float] | None:
        """When the colorburst of the line that `tau` is in starts and ends, or None if that line has none."""
        line = math.floor(tau)
        if not float(self.scan.burst_amp(line + ntsc.BURST_START + self.EPS)) > 0:
            return None
        return line + ntsc.BURST_START, line + ntsc.BURST_START + self.burst_length

    def _in_burst(self, tau):
        line = np.floor(tau)
        phase = tau - line
        has = self.scan.burst_amp(line + ntsc.BURST_START + self.EPS) > 0
        return has & (phase >= ntsc.BURST_START) & (phase < ntsc.BURST_START + self.burst_length)

    def ripple(self, tau):
        """(size, timing) of the ripple on the wire: IRE from its middle to its crest, and degrees on the standard's scale."""
        tau = np.asarray(tau, dtype=float)
        size = np.zeros(tau.shape)
        angle = np.full(tau.shape, BURST_ANGLE)
        lit = np.asarray(self.scan.beam_on(tau))
        if lit.any():
            x = np.clip(np.asarray(self.scan.beam_x(tau)), 0.0, 1.0)
            which = np.searchsorted(self._from, tau, side="right")
            for i, picture in enumerate(self._pictures):
                mine = lit & (which == i)
                if mine.any():
                    s, a = picture.ripple(x[mine] if tau.ndim else x)
                    size[mine], angle[mine] = s, a
            size = np.where(lit, size * self.gain(tau), 0.0)
            angle = np.where(lit, angle - 360.0 * self.late(tau), BURST_ANGLE)
        burst = self._in_burst(tau)
        return np.where(burst, ntsc.IRE_BURST_PEAK, size), np.where(burst, BURST_ANGLE, angle)

    def reference(self, tau):
        """The steady ripple a television keeps going in step with the burst, at the burst's own size."""
        tau = np.asarray(tau, dtype=float)
        return ntsc.IRE_BURST_PEAK * np.sin(2 * np.pi * self.cycles * tau + np.radians(BURST_ANGLE))

    def wave(self, tau):
        """The ripple itself, in IRE about zero."""
        tau = np.asarray(tau, dtype=float)
        size, angle = self.ripple(tau)
        return size * np.sin(2 * np.pi * self.cycles * tau + np.radians(angle))

    def composite(self, tau):
        """The signal on the wire: brightness plus ripple."""
        return self.level(tau) + self.wave(tau)

    def rgb(self, tau):
        """What a television that could take the signal apart perfectly paints, (..., 3); black while the dot is off."""
        tau = np.asarray(tau, dtype=float)
        size, angle = self.ripple(tau)
        lit = np.asarray(self.scan.beam_on(tau))
        return np.where(lit[..., None], decode(self.level(tau), size, angle), 0.0)

    def gray(self, tau):
        """What a black-and-white television paints: the brightness and nothing else."""
        tau = np.asarray(tau, dtype=float)
        lit = np.asarray(self.scan.beam_on(tau))
        return np.where(lit[..., None], decode(self.level(tau), 0.0, 0.0), 0.0)

    # ------------------------------------------------------------- drawing

    def _edges(self, t0: float, t1: float) -> np.ndarray:
        """Every moment in [t0, t1] at which the brightness or the ripple may step, with both ends."""
        times = [np.array([t0, t1]), self.level_vertices(t0, t1)[0], self._from]
        for line in range(math.floor(t0), math.floor(t1) + 1):
            span = self.burst_span(float(line))
            if span:
                times.append(np.array(span))
        for span in self.scan.paint_spans(t0, t1):
            picture = self.picture_at(span.t0)
            inside = np.array([x for x in picture.edges if span.x0 < x < span.x1])
            times.append(np.array([span.t0, span.t1]))
            times.append(span.slot0 + phase_of_x(inside))
        if self._fade:
            times.append(np.array([self._fade[0], self._fade[0] + self._fade[1]]))
        times = np.unique(np.concatenate(times))
        return times[(times >= t0) & (times <= t1)]

    def _stretches(self, t0: float, t1: float):
        """(a, b, has ripple?) for each stretch of [t0, t1] between two edges."""
        edges = self._edges(t0, t1)
        for a, b in zip(edges[:-1], edges[1:]):
            if b - a > 2 * self.EPS:
                inside = a + (b - a) * np.array([0.02, 0.5, 0.98])
                yield float(a), float(b), bool(np.any(self.ripple(inside)[0] > 0))

    def vertices(self, t0: float, t1: float):
        """A polyline of `composite` over [t0, t1]: (times, values). Exact at every step (a time given twice), close in between."""
        times, values = [], []
        for a, b, rippled in self._stretches(t0, t1):
            count = max(2, math.ceil((b - a) * self.cycles * self.PER_CYCLE) + 1) if rippled else 2
            t = np.linspace(a, b, count)
            inside = t.copy()
            inside[0], inside[-1] = a + self.EPS, b - self.EPS      # just after the step that begins it, just before the next
            times.append(t)
            values.append(self.composite(inside))
        if not times:
            return np.zeros(0), np.zeros(0)
        times, values = np.concatenate(times), np.concatenate(values)
        fresh = np.ones(times.size, dtype=bool)
        fresh[1:] = (np.diff(times) != 0) | (np.diff(values) != 0)
        return times[fresh], values[fresh]

    def level_vertices(self, t0: float, t1: float):
        """The exact polyline of the brightness part over [t0, t1], as `raster.ScanModel.waveform_vertices` gives it."""
        return self.scan.waveform_vertices(t0, t1)

    def band(self, t0: float, t1: float, points: int = 9) -> list[tuple]:
        """The room the ripple takes up over [t0, t1]: for each stretch that has one, (times, lowest, highest)."""
        shapes = []
        for a, b, rippled in self._stretches(t0, t1):
            if rippled:
                t = np.linspace(a, b, points)
                inside = np.clip(t, a + self.EPS, b - self.EPS)
                level, size = self.level(inside), self.ripple(inside)[0]
                shapes.append((t, level - size, level + size))
        return shapes


# ------------------------------------------------- taking it apart again

class Separator:
    """A television's way of pulling a signal apart into brightness and color, and what it then paints.

    The work is done once, over one repeat of the signal, at `PER_CYCLE`
    moments to each ripple (`times`), and read off between those moments
    afterwards; so every answer is still a pure function of the clock. A
    subclass says only how the signal is split (`_split`). The color part is
    then read the way every color television reads it: against a steady
    ripple of the television's own, in step with the burst, averaged over
    one cycle.
    """

    PER_CYCLE = 32

    def __init__(self, signal: ColorSignal):
        if signal.repeat is None:
            raise ValueError("a separator needs a signal that comes round again: this one never does repeat")
        self.signal, self.repeat = signal, signal.repeat
        count = round(self.repeat * signal.cycles * self.PER_CYCLE)
        self._step = self.repeat / count
        self.times = np.arange(count) * self._step
        bright, part = self._split(signal.composite(self.times), signal.level(self.times), signal.wave(self.times))
        turn = 2 * np.pi * signal.cycles * self.times
        self._bright, self._part = bright, part
        self._u = 2.0 * self._smooth(part * np.sin(turn))
        self._v = 2.0 * self._smooth(part * np.cos(turn))

    def _split(self, composite, level, wave):
        """(what is taken as brightness, what is taken as color), given the signal and, for those that are sent them, its two parts."""
        raise NotImplementedError

    def _smooth(self, values: np.ndarray) -> np.ndarray:
        """The average over exactly one ripple, centred on each moment. A steady ripple averages to nothing."""
        half = self.PER_CYCLE // 2
        weights = np.ones(self.PER_CYCLE + 1)
        weights[[0, -1]] = 0.5
        return np.convolve(np.concatenate([values[-half:], values, values[:half]]), weights / self.PER_CYCLE, mode="valid")

    def _back(self, values: np.ndarray, lines: float) -> np.ndarray:
        """The same thing `lines` line periods earlier."""
        return np.roll(values, round(lines * self.signal.cycles * self.PER_CYCLE))

    def _read(self, table: np.ndarray, tau):
        at = (np.asarray(tau, dtype=float) % self.repeat) / self._step
        i = np.floor(at).astype(int) % table.size
        share = at - np.floor(at)
        return table[i] * (1.0 - share) + table[(i + 1) % table.size] * share

    def brightness(self, tau):
        """What is taken as brightness, in IRE."""
        return self._read(self._bright, tau)

    def color_part(self, tau):
        """What is taken as color: a ripple about zero, in IRE."""
        return self._read(self._part, tau)

    def ripple(self, tau):
        """(size, timing) of the color part as the television reads it."""
        u, v = self._read(self._u, tau), self._read(self._v, tau)
        return np.hypot(u, v), np.degrees(np.arctan2(v, u)) % 360.0

    def rgb(self, tau):
        """What the television paints, (..., 3); black while the dot is off."""
        tau = np.asarray(tau, dtype=float)
        size, angle = self.ripple(tau)
        lit = np.asarray(self.signal.scan.beam_on(tau))
        return np.where(lit[..., None], decode(self.brightness(tau), size, angle), 0.0)

    def vertices(self, part: str, t0: float, t1: float):
        """A polyline of one of the two parts over [t0, t1]: (times, values). `part` is "brightness" or "color"."""
        read = {"brightness": self.brightness, "color": self.color_part}.get(part)
        if read is None:
            raise ValueError(f"part must be brightness or color (got {part!r})")
        inside = np.arange(math.floor(t0 / self._step) + 1, math.ceil(t1 / self._step)) * self._step
        times = np.concatenate([[t0], inside[(inside > t0) & (inside < t1)], [t1]])
        return times, read(times)


class SimpleSeparator(Separator):
    """The simplest way: the average over one ripple is the brightness, and whatever that leaves is the color.

    A patch of flat color comes back exactly. Fine detail is fast too, so it
    is smoothed out of the brightness and turns up as color that was never
    sent. And where the ripple changes suddenly, where two colors meet, one
    cycle of it does not average away and stays in the brightness as a dot.
    """

    def _split(self, composite, level, wave):
        smooth = self._smooth(composite)
        return smooth, composite - smooth


class LineComb(Separator):
    """Compare each line with the one before: the ripple has turned over, the picture mostly has not.

    Half their sum is taken as brightness and half their difference as
    color. It is exact wherever two neighbouring lines carry the same
    picture, fine detail and all, and wrong wherever they do not.
    """

    def __init__(self, signal: ColorSignal, lines: int = 1):
        if (2 * signal.cycles * lines) % 2 != 1:
            raise ValueError(f"a comb over {lines} lines needs the ripple to turn over in that time, and it does not")
        self.lines = lines
        super().__init__(signal)

    def _split(self, composite, level, wave):
        before = self._back(composite, self.lines)
        return (composite + before) / 2.0, (composite - before) / 2.0


class TwoWires(Separator):
    """Never mixed in the first place: the brightness on one wire and the color on another (S-Video)."""

    def _split(self, composite, level, wave):
        return level, wave
