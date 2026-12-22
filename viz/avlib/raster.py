"""The miniature raster: a scaled-down NTSC signal and the scan it drives.

Everything on screen is a pure function of one clock, `tau`, counted in line
periods. A model is described once, as data:

    pieces   straight segments of the signal level over one repeat
    bursts   intervals carrying colorburst
    vsyncs   intervals of vertical sync
    spans    intervals when the beam is on, and which row it paints
    moves    eased vertical moves of the beam (it holds still in between)

and every query (`level`, `beam_x`, `beam_y`, `phosphor`, ...) reads that
description. Panels never keep their own idea of where things are, so a sync
edge in the signal, the start of flyback and the step to the next row cannot
drift apart.

Horizontal sync edges fall on whole-number `tau` in every model, including
during vertical sync: the horizontal sweep never stops.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np

from . import ntsc

AS = ntsc.ACTIVE_START
AE = ntsc.ACTIVE_END
FRONT_PORCH = 1.0 - AE
X_OVERSCAN = (1.0 - AS) / (AE - AS)     # beam x when the next sync edge arrives (just past the right edge)
_PICTURE_IRE = ntsc.IRE_WHITE - ntsc.IRE_BLACK


def x_of_phase(phase):
    """Picture x (0 = left edge, 1 = right edge) the beam has reached at a line phase."""
    return (phase - AS) / (AE - AS)


def phase_of_x(x):
    """Line phase at which the beam is at picture x."""
    return AS + x * (AE - AS)


# A picture is the same on every line: pieces (x0, x1, ire0, ire1) across the width, x from 0 to 1.
RAMP = ((0.0, 1.0, ntsc.IRE_BLACK, ntsc.IRE_WHITE),)        # chapter 1's test picture: black at the left to white at the right
POST = ((0.0, 0.42, 35.0, 35.0), (0.42, 0.58, ntsc.IRE_WHITE, ntsc.IRE_WHITE), (0.58, 1.0, 35.0, 35.0))   # a white post on gray


def picture_pieces(picture, a: float, b: float) -> list[tuple]:
    """The part of a picture the beam paints between line phases `a` and `b`: [(phase0, phase1, ire0, ire1), ...]."""
    picture = [tuple(float(v) for v in piece) for piece in picture]
    whole = (picture and picture[0][0] == 0.0 and picture[-1][1] == 1.0 and all(p[1] > p[0] for p in picture)
             and all(p[1] == q[0] for p, q in zip(picture, picture[1:])))
    if not whole:
        raise ValueError("a picture's pieces must run from 0 to 1 without gaps")
    out = []
    for x0, x1, v0, v1 in picture:
        # The picture's own two ends are the ends asked for, exactly; edges inside it fall where the beam reaches them.
        p0 = a if x0 == 0.0 else max(phase_of_x(x0), a)
        p1 = b if x1 == 1.0 else min(phase_of_x(x1), b)
        if p1 > p0:
            out.append((p0, p1, *(v0 + (v1 - v0) * ((x_of_phase(p) - x0) / (x1 - x0)) for p in (p0, p1))))
    return out


@dataclass(frozen=True)
class PaintSpan:
    """One stretch of time with the beam switched on."""

    t0: float      # beam on
    t1: float      # beam off
    row: int       # 0 = top row
    x0: float      # picture x at t0
    x1: float      # picture x at t1
    field: int     # 1 or 2
    slot0: float   # the sync edge that began this line

    def shifted(self, dt: float) -> "PaintSpan":
        return replace(self, t0=self.t0 + dt, t1=self.t1 + dt, slot0=self.slot0 + dt)


def _inside(starts: np.ndarray, ends: np.ndarray, t):
    """True where t lies in one of the sorted, non-overlapping intervals [start, end)."""
    if starts.size == 0:
        return np.zeros(np.shape(t), dtype=bool)
    i = np.searchsorted(starts, t, side="right") - 1
    return (i >= 0) & (t < ends[np.maximum(i, 0)])


class ScanModel:
    """Signal and beam as functions of tau. Subclasses supply the description."""

    period: float            # one repeat, in line periods
    rows: int                # rows on the screen
    persistence: float       # phosphor time constant, in line periods

    def __init__(self, *, period, rows, pieces, bursts, vsyncs, spans, moves, rest_row, field_split, persistence):
        self.period = float(period)
        self.rows = int(rows)
        self.persistence = float(persistence)
        self._pieces = np.array(pieces, dtype=float).reshape(-1, 4)      # t0, t1, v0, v1
        self._bursts = np.array(bursts, dtype=float).reshape(-1, 2)
        self._vsyncs = np.array(vsyncs, dtype=float).reshape(-1, 2)
        self._moves = np.array(moves, dtype=float).reshape(-1, 4)        # t0, t1, y0, y1
        self._spans = tuple(spans)
        self._span_t = np.array([(s.t0, s.t1) for s in spans], dtype=float).reshape(-1, 2)
        self._rest_row = float(rest_row)
        self._field_split = float(field_split)
        self._paint_cache: dict[int, tuple] = {}
        ends, starts = self._pieces[:-1, 1], self._pieces[1:, 0]
        assert self._pieces[0, 0] == 0.0 and self._pieces[-1, 1] == self.period and np.array_equal(ends, starts)

    # ------------------------------------------------------------- signal

    def _wrap(self, tau):
        return np.mod(tau, self.period)

    def level(self, tau):
        """Signal level in IRE, without the colorburst. Right-continuous at every edge."""
        tp = self._wrap(tau)
        p = self._pieces
        i = np.clip(np.searchsorted(p[:, 0], tp, side="right") - 1, 0, len(p) - 1)
        return p[i, 2] + (p[i, 3] - p[i, 2]) * (tp - p[i, 0]) / (p[i, 1] - p[i, 0])

    def burst_amp(self, tau):
        """Peak amplitude of the colorburst riding on the level: 20 IRE or nothing."""
        return np.where(_inside(self._bursts[:, 0], self._bursts[:, 1], self._wrap(tau)), ntsc.IRE_BURST_PEAK, 0.0)

    def cvbs(self, tau):
        """The composite signal: level plus burst at the real 227.5 cycles per line."""
        tau = np.asarray(tau, dtype=float)
        return self.level(tau) - self.burst_amp(tau) * np.sin(2 * np.pi * ntsc.CYCLES_PER_LINE * tau)

    def in_vsync(self, tau):
        return _inside(self._vsyncs[:, 0], self._vsyncs[:, 1], self._wrap(tau))

    def field(self, tau):
        return np.where(self._wrap(tau) < self._field_split, 1, 2)

    def waveform_vertices(self, t0: float, t1: float):
        """Exact polyline of `level` over [t0, t1]: (times, values), with doubled times at steps."""
        p, period = self._pieces, self.period
        offsets = np.arange(np.floor(t0 / period), np.floor(t1 / period) + 1) * period
        a = (offsets[:, None] + p[None, :, 0]).ravel()
        b = (offsets[:, None] + p[None, :, 1]).ravel()
        va = np.tile(p[:, 2], offsets.size)
        vb = np.tile(p[:, 3], offsets.size)
        keep = (b > t0) & (a < t1)
        a, b, va, vb = a[keep], b[keep], va[keep], vb[keep]
        ca, cb = np.maximum(a, t0), np.minimum(b, t1)
        times = np.column_stack([ca, cb]).ravel()
        values = np.column_stack([va + (vb - va) * (ca - a) / (b - a), va + (vb - va) * (cb - a) / (b - a)]).ravel()
        fresh = np.ones(times.size, dtype=bool)
        fresh[1:] = (np.diff(times) != 0) | (np.diff(values) != 0)
        return times[fresh], values[fresh]

    def _windowed(self, table: np.ndarray, t0: float, t1: float) -> list[tuple[float, float]]:
        out = []
        for n in range(int(np.floor(t0 / self.period)), int(np.floor(t1 / self.period)) + 1):
            for a, b in table:
                a, b = a + n * self.period, b + n * self.period
                if b > t0 and a < t1:
                    out.append((float(a), float(b)))
        return out

    def burst_spans(self, t0: float, t1: float) -> list[tuple[float, float]]:
        """Whole colorburst intervals that overlap [t0, t1]."""
        return self._windowed(self._bursts, t0, t1)

    def vsync_spans(self, t0: float, t1: float) -> list[tuple[float, float]]:
        """Whole vertical-sync intervals that overlap [t0, t1]."""
        return self._windowed(self._vsyncs, t0, t1)

    # --------------------------------------------------------------- beam

    def beam_x(self, tau):
        """Horizontal deflection: 0 at the picture's left edge, 1 at its right edge.

        A sawtooth locked to the sync edges. Flyback fills the blanking at the
        start of each line; the trace then runs at constant speed until the
        next sync edge, finishing slightly past the right edge.
        """
        tau = np.asarray(tau, dtype=float)
        phase = tau - np.floor(tau)
        flyback = X_OVERSCAN * (1 + np.cos(np.pi * phase / AS)) / 2
        return np.where(phase < AS, flyback, x_of_phase(phase))

    def beam_y(self, tau):
        """Vertical deflection in row units: 0 is the centre of the top row."""
        tp = self._wrap(tau)
        m = self._moves
        if m.size == 0:
            return np.full(np.shape(tp), self._rest_row)
        i = np.searchsorted(m[:, 0], tp, side="right") - 1
        before_first = i < 0                     # still holding where the last move of the previous repeat ended
        i = np.where(before_first, len(m) - 1, i)
        s = np.clip((tp - m[i, 0]) / (m[i, 1] - m[i, 0]), 0.0, 1.0)
        s = np.where(before_first, 1.0, s)
        return m[i, 2] + (m[i, 3] - m[i, 2]) * (1 - np.cos(np.pi * s)) / 2

    def beam_on(self, tau):
        return _inside(self._span_t[:, 0], self._span_t[:, 1], self._wrap(tau))

    @staticmethod
    def _knots(times: np.ndarray, t0: float, t1: float) -> np.ndarray:
        return np.unique(np.concatenate([[t0], times[(times > t0) & (times < t1)], [t1]]))

    def x_knots(self, t0: float, t1: float, per_curve: int = 24) -> np.ndarray:
        """Times through which a polyline of `beam_x` over [t0, t1] is accurate: dense in each flyback."""
        edges = np.arange(np.floor(t0), np.floor(t1) + 1)
        return self._knots((edges[:, None] + AS * np.linspace(0, 1, per_curve)[None, :]).ravel(), t0, t1)

    def y_knots(self, t0: float, t1: float, per_curve: int = 24) -> np.ndarray:
        """Times through which a polyline of `beam_y` over [t0, t1] is accurate: dense in each move."""
        m = self._moves
        repeats = np.arange(np.floor(t0 / self.period), np.floor(t1 / self.period) + 1) * self.period
        ramps = m[:, 0, None] + (m[:, 1, None] - m[:, 0, None]) * np.linspace(0, 1, per_curve)[None, :]
        return self._knots((repeats[:, None, None] + ramps[None, :, :]).ravel(), t0, t1)

    def luma(self, tau):
        """Brightness being painted, 0..1: the signal level between black and white, or 0 with the beam off."""
        painted = (self.level(tau) - ntsc.IRE_BLACK) / _PICTURE_IRE
        return np.where(self.beam_on(tau), np.clip(painted, 0.0, 1.0), 0.0)

    # -------------------------------------------------------------- rows

    def row_spans(self) -> list[PaintSpan]:
        """The paint spans of one repeat, in time order."""
        return list(self._spans)

    def paint_spans(self, t0: float, t1: float) -> list[PaintSpan]:
        """Paint spans, in absolute time, that overlap [t0, t1]."""
        out = []
        for n in range(int(np.floor(t0 / self.period)), int(np.floor(t1 / self.period)) + 1):
            out += [s.shifted(n * self.period) for s in self._spans
                    if s.t1 + n * self.period > t0 and s.t0 + n * self.period < t1]
        return out

    def latest_pass(self, tau: float) -> dict[int, PaintSpan]:
        """For each row, the most recent visit whose line has begun (sync edge reached) by tau, in absolute time."""
        out = {}
        for s in self._spans:
            n = np.floor((tau - s.slot0) / self.period)
            out[s.row] = s.shifted(n * self.period)
        return out

    # ---------------------------------------------------------- phosphor

    def decay(self, age):
        """Fraction of its painted brightness a point still shows `age` line periods later."""
        return np.exp(-np.asarray(age, dtype=float) / self.persistence)

    def _paint_table(self, width: int):
        """Per row and column: when in the repeat it is painted, and how bright."""
        if width not in self._paint_cache:
            cols = (np.arange(width) + 0.5) / width
            when = np.zeros((self.rows, width))
            bright = np.zeros((self.rows, width))
            hit = np.zeros((self.rows, width), dtype=bool)
            for s in self._spans:
                t = s.slot0 + phase_of_x(cols)
                ok = (cols >= s.x0) & (cols < s.x1)
                when[s.row, ok] = t[ok]
                bright[s.row, ok] = self.luma(t[ok])
                hit[s.row, ok] = True
            self._paint_cache[width] = (when, bright, hit)
        return self._paint_cache[width]

    def phosphor(self, tau: float, width: int, t_start: float = 0.0, exposure: float = 0.0, painted=None):
        """Glow left on the screen at tau: an array (rows, width) of brightness 0..1.

        Only paint laid down at or after `t_start` counts, so the screen starts
        dark. With `exposure` > 0 the result is the exact average over the
        preceding `exposure` line periods, which is what a camera with that
        shutter time records. An exposure longer than one repeat is treated
        as one whole repeat: the steady picture.

        `painted(times)` says how bright the beam was at each moment it
        passed. Left out, it is this model's own signal, the same on every
        repeat. A television fed from somewhere else passes its own.
        """
        when, bright, hit = self._paint_table(width)
        last = when + self.period * np.floor((tau - when) / self.period)
        age = tau - last
        if painted is not None:
            bright = painted(last)
        if exposure <= 0:
            return np.where(hit & (last >= t_start), bright * self.decay(age), 0.0)
        shutter = min(float(exposure), self.period)
        # The latest pass counts for the part of the shutter time that came after it...
        latest = np.where(last >= t_start, self.decay(np.maximum(age - shutter, 0.0)) - self.decay(age), 0.0)
        # ...and the pass before it for the part that came before.
        earlier = np.where((age < shutter) & (last - self.period >= t_start),
                           self.decay(self.period + age - shutter) - self.decay(self.period), 0.0)
        if painted is None:
            return np.where(hit, bright * self.persistence * (latest + earlier) / shutter, 0.0)
        return np.where(hit, self.persistence * (bright * latest + painted(last - self.period) * earlier) / shutter, 0.0)


class MiniRaster(ScanModel):
    """NTSC shrunk to `lines` lines per frame (odd), interlaced in two fields.

    Each field is one line period of vertical sync followed by lines/2 - 1
    picture lines, the last (field 1) or first (field 2) of them a half line,
    as in the real 525-line system. See the table in
    `viz/crt_illustration_project_plan.md`.

    `afterglow` is how bright a point of the screen still is when the beam
    returns to it, a whole picture later: 0.03 keeps the eye on the moving
    dot; a larger figure keeps a whole picture in view at once.
    """

    def __init__(self, lines: int = 9, picture=RAMP, afterglow: float = 0.03):
        if not isinstance(lines, (int, np.integer)) or lines < 5 or lines % 2 == 0:
            raise ValueError(f"lines must be an odd whole number, 5 or more (got {lines!r})")
        if not 0 < afterglow < 1:
            raise ValueError(f"afterglow must be between 0 and 1 (got {afterglow!r})")
        self.lines = n = int(lines)
        self.picture = picture
        self.field_len = n / 2
        half = n // 2                       # the line field 1 ends in; field 2's sync starts at its middle
        sync, blank = ntsc.IRE_SYNC, ntsc.IRE_BLANK
        broad = 0.5 - ntsc.SERRATION        # a vertical-sync pulse: low for this long, then a serration

        pieces, bursts, spans, moves = [], [], [], []

        def flat(a, b, v):
            pieces.append((a, b, v, v))

        def ramp(k, a, b):                  # the picture, between two phases of line k
            pieces.extend((k + p0, k + p1, v0, v1) for p0, p1, v0, v1 in picture_pieces(picture, a, b))

        def line_start(k):                  # sync pulse, then the back porch with its burst
            flat(k, k + ntsc.SYNC_END, sync)
            flat(k + ntsc.SYNC_END, k + AS, blank)
            bursts.append((k + ntsc.BURST_START, k + ntsc.BURST_END))

        def broad_pulse(a):
            flat(a, a + broad, sync)
            flat(a + broad, a + 0.5, blank)

        for k in range(n):
            if k == 0:                                  # field 1 vertical sync
                broad_pulse(0.0)
                broad_pulse(0.5)
            elif k == half:                             # field 1's closing half line, then field 2's sync begins
                row = n - 2
                stop = 0.5 - FRONT_PORCH                # picture ends a front porch before mid-line
                line_start(k)
                ramp(k, AS, stop)
                flat(k + stop, k + 0.5, blank)
                broad_pulse(k + 0.5)
                spans.append(PaintSpan(k + AS, k + stop, row, 0.0, x_of_phase(stop), 1, k))
                moves.append((k, k + AS, row - 2, row))
            elif k == half + 1:                         # field 2's sync ends, then its opening half line
                broad_pulse(float(k))
                ramp(k, 0.5, AE)
                flat(k + AE, k + 1, blank)
                spans.append(PaintSpan(k + 0.5, k + AE, 0, x_of_phase(0.5), 1.0, 2, k))
            else:                                       # a full picture line
                in_field_1 = k < half
                row = 2 * k - 1 if in_field_1 else 2 * (k - half - 1)
                line_start(k)
                ramp(k, AS, AE)
                flat(k + AE, k + 1, blank)
                spans.append(PaintSpan(k + AS, k + AE, row, 0.0, 1.0, 1 if in_field_1 else 2, k))
                if k != 1:                              # line 1 starts where the vertical return left the beam
                    moves.append((k, k + AS, row - 2, row))

        # The vertical returns take exactly the vertical-sync line.
        moves.append((0.0, 1.0, n - 3, 1))              # field 2's last row -> field 1's first
        moves.append((half + 0.5, half + 1.5, n - 2, 0))  # field 1's half row -> field 2's half row
        moves.sort()

        super().__init__(
            period=n, rows=n - 1, pieces=pieces, bursts=bursts,
            vsyncs=[(0.0, 1.0), (half + 0.5, half + 1.5)],
            spans=spans, moves=moves, rest_row=0, field_split=self.field_len,
            persistence=n / np.log(1 / afterglow),      # each point is down to `afterglow` when the beam returns to it
        )


class FieldLoop(ScanModel):
    """The first field of a `lines`-line picture, drawn over and over.

    What `MiniRaster` would do if every field were the same: every other row,
    then vertical sync and back to the top, again and again. It lets an act
    stay on the idea of lines stacking into rows for as long as it takes to
    explain, before the second field is brought in. One repeat is the real
    raster's first field, unchanged, followed by half a line of nothing, so
    that the next repeat begins on a sync edge and lands on the same rows.
    """

    def __init__(self, lines: int = 9, picture=RAMP):
        full = MiniRaster(lines, picture)
        self.lines, self.field_len = full.lines, full.field_len
        end = full.field_len                               # where field 1 ends, in the middle of a line
        period = float(np.ceil(end))
        spans = [s for s in full.row_spans() if s.field == 1]
        pieces = [tuple(p) for p in full._pieces if p[1] <= end] + [(end, period, ntsc.IRE_BLANK, ntsc.IRE_BLANK)]
        # The vertical return starts from this field's own last row; the steps between rows are the real ones.
        moves = [(0.0, 1.0, spans[-1].row, spans[0].row)] + [tuple(m) for m in full._moves if 1.0 <= m[0] < end]
        super().__init__(
            period=period, rows=full.rows, pieces=pieces, bursts=[tuple(b) for b in full._bursts if b[1] <= end],
            vsyncs=[(0.0, 1.0)], spans=spans, moves=moves, rest_row=spans[0].row, field_split=period,
            persistence=period / np.log(1 / 0.03),         # each point is down to 3% when the beam returns to it
        )


class LineLoop(ScanModel):
    """One picture line repeated for ever on one row: the model for the early acts.

    `sync=False` leaves the sync pulse out of the signal and `burst=False` the
    colorburst, so those can be introduced one at a time. The beam's path is
    the same either way.
    """

    def __init__(self, rows: int = 8, row: int = 3, sync: bool = True, burst: bool = True, picture=RAMP):
        if not 0 <= row < rows:
            raise ValueError(f"row must be between 0 and {rows - 1} (got {row!r})")
        self.row = row
        pieces = [
            (0.0, ntsc.SYNC_END, ntsc.IRE_SYNC if sync else ntsc.IRE_BLANK, ntsc.IRE_SYNC if sync else ntsc.IRE_BLANK),
            (ntsc.SYNC_END, AS, ntsc.IRE_BLANK, ntsc.IRE_BLANK),
            *picture_pieces(picture, AS, AE),
            (AE, 1.0, ntsc.IRE_BLANK, ntsc.IRE_BLANK),
        ]
        super().__init__(
            period=1.0, rows=rows, pieces=pieces, bursts=[(ntsc.BURST_START, ntsc.BURST_END)] if burst else [],
            vsyncs=[], spans=[PaintSpan(AS, AE, row, 0.0, 1.0, 1, 0.0)], moves=[], rest_row=row, field_split=1.0,
            persistence=1 / np.log(10),                 # the stripe is down to 10% when the dot comes round again
        )


class Switched(ScanModel):
    """A model whose signal changes at set times while the beam carries on unchanged.

    `variants` is [(from_time, model), ...] in time order, the first starting
    at minus infinity. All variants must describe the same scan; only what
    the signal looks like differs.
    """

    def __init__(self, variants):
        times = [t for t, _ in variants]
        if not variants or times[0] != -np.inf or times != sorted(times):
            raise ValueError("variants must be in time order and the first must start at -inf")
        self.__dict__.update(variants[0][1].__dict__)
        self._paint_cache = {}
        self._models = [m for _, m in variants]
        self._from = np.array(times[1:], dtype=float)

    def add(self, from_time: float, model) -> None:
        """From `from_time` on the signal is `model`'s. Changes are added in time order, so the past never changes."""
        if self._from.size and from_time <= self._from[-1]:
            raise ValueError(f"a change must come after the last one, at {self._from[-1]:g} (got {from_time!r})")
        self._models.append(model)
        self._from = np.append(self._from, float(from_time))

    def _each(self, method: str, tau):
        tau = np.asarray(tau, dtype=float)
        which = np.searchsorted(self._from, tau, side="right")
        if tau.ndim == 0:
            return getattr(self._models[int(which)], method)(tau)
        out = np.empty(tau.shape)
        for i, model in enumerate(self._models):
            mine = which == i
            if mine.any():
                out[mine] = getattr(model, method)(tau[mine])
        return out

    def level(self, tau):
        return self._each("level", tau)

    def burst_amp(self, tau):
        return self._each("burst_amp", tau)

    def _stretches(self, t0: float, t1: float):
        """(model, start, end) for each variant active somewhere in [t0, t1]."""
        bounds = [-np.inf, *self._from, np.inf]
        for model, a, b in zip(self._models, bounds[:-1], bounds[1:]):
            a, b = max(a, t0), min(b, t1)
            if b > a:
                yield model, a, b

    def waveform_vertices(self, t0: float, t1: float):
        parts = [model.waveform_vertices(a, b) for model, a, b in self._stretches(t0, t1)]
        if not parts:
            return np.zeros(0), np.zeros(0)
        return np.concatenate([p[0] for p in parts]), np.concatenate([p[1] for p in parts])

    def burst_spans(self, t0: float, t1: float):
        return [span for model, a, b in self._stretches(t0, t1) for span in model.burst_spans(a, b)]


class ParkedDot(ScanModel):
    """A beam that stays put while a demonstration voltage rises and falls: brightness only.

    One rise and fall takes `period` line periods: black, a climb to white, white, a fall, black.
    """

    def __init__(self, rows: int = 8, row: int = 3, x: float = 0.5, period: float = 6.0):
        if not period > 0:
            raise ValueError(f"period must be greater than zero (got {period!r})")
        self.row, self.x = row, x
        black, white = ntsc.IRE_BLACK, ntsc.IRE_WHITE
        at = [float(period) * part / 6.0 for part in (0.0, 1.0, 2.5, 3.5, 5.0)] + [float(period)]
        pieces = [(at[0], at[1], black, black), (at[1], at[2], black, white), (at[2], at[3], white, white),
                  (at[3], at[4], white, black), (at[4], at[5], black, black)]
        super().__init__(
            period=period, rows=rows, pieces=pieces, bursts=[], vsyncs=[],
            spans=[PaintSpan(0.0, float(period), row, x, x, 1, 0.0)], moves=[], rest_row=row, field_split=period,
            persistence=1.0,
        )

    def beam_x(self, tau):
        return np.full(np.shape(tau), self.x)

    def phosphor(self, tau: float, width: int, t_start: float = 0.0, exposure: float = 0.0):
        """No trail: just a soft patch at the dot, as bright as the signal says right now."""
        cols = (np.arange(width) + 0.5) / width
        glow = np.zeros((self.rows, width))
        sigma = 0.14 / self.rows                     # about as wide as a row is tall, on a 4:3 screen
        glow[self.row] = float(self.luma(tau)) * np.exp(-0.5 * ((cols - self.x) / sigma) ** 2)
        return glow
