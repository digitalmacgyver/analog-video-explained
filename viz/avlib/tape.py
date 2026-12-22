"""The tape machine as a model: a spinning drum, a creeping tape, and what comes off it.

Like the raster model, everything here is a pure function of one clock,
`tau`, the playback time in line periods. Recorded time, the moment of the
programme that a point of the tape holds, is called `sigma`. When nothing is
wrong the head reads recorded moment `tau` at time `tau`. Faults are
described as data (speed ramps, stretched lengths, a wobble), are added in
time order so the past never changes, and every panel reads the same
description, so the head on the tape, the signal in the plot and the row on
the screen cannot drift apart.

The machine is the two-head, half-wrap, one-field-per-stripe kind (Ampex,
"Videotape Recording", 1986, pp.99-100): each head pass reads one stripe, one
stripe holds one field, and the heads take turns.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from . import ntsc
from .raster import phase_of_x

_PICTURE_IRE = ntsc.IRE_WHITE - ntsc.IRE_BLACK


class Rate:
    """A speed that changes only in straight ramps, and its exact running total.

    Before the first change and after the last the speed is constant. The
    total is measured from time 0, where it stands at `start`.
    """

    def __init__(self, value: float = 1.0, start: float = 0.0):
        self._t = np.array([0.0])
        self._r = np.array([float(value)])
        self._sum = np.array([float(start)])     # total at each breakpoint

    @property
    def end(self) -> float:
        """The time of the last change."""
        return float(self._t[-1])

    def ramp(self, t0: float, t1: float, value: float) -> None:
        """Hold the present speed until `t0`, then slide in a straight line to `value` by `t1`."""
        if t0 < self._t[-1] - 1e-9 or not t1 > t0:
            raise ValueError(f"a change must come after the last change, at {self._t[-1]:g} (got {t0!r} to {t1!r})")
        if not value > 0:
            raise ValueError(f"a speed must be greater than zero (got {value!r})")
        for t, r in ((t0, self._r[-1]), (t1, float(value))):
            if t > self._t[-1]:
                self._sum = np.append(self._sum, self._sum[-1] + (self._r[-1] + r) / 2 * (t - self._t[-1]))
                self._t, self._r = np.append(self._t, t), np.append(self._r, r)

    def at(self, t):
        """The speed at time t."""
        return np.interp(t, self._t, self._r)

    def total(self, t):
        """The total at time t: `start`, and the area under the speed from time 0 to t."""
        t = np.asarray(t, dtype=float)
        i = np.clip(np.searchsorted(self._t, t, side="right") - 1, 0, len(self._t) - 1)
        since = t - self._t[i]
        return self._sum[i] + (self._r[i] + self.at(t)) / 2 * since

    def when(self, total):
        """The time at which the running total reaches `total`: the exact inverse of `total`."""
        total = np.asarray(total, dtype=float)
        last = len(self._t) - 1
        i = np.clip(np.searchsorted(self._sum, total, side="right") - 1, 0, last)
        nxt = np.minimum(i + 1, last)
        span = self._t[nxt] - self._t[i]
        need = total - self._sum[i]
        # Within a ramp the speed changes steadily; before the first change and after the last it is constant.
        ramping = (span > 0) & (need > 0) & (self._r[nxt] != self._r[i])
        slope = np.where(ramping, (self._r[nxt] - self._r[i]) / np.where(span > 0, span, 1.0), 1.0)
        r0 = self._r[i]
        curved = (np.sqrt(np.maximum(r0 * r0 + 2 * slope * need, 0.0)) - r0) / slope       # need = r0 dt + slope dt^2 / 2
        return self._t[i] + np.where(ramping, curved, need / r0)


def _crossings(value, t0: float, t1: float, step: float = 1 / 64) -> np.ndarray:
    """Times in (t0, t1) at which `value(t)` changes sign, found on a fine grid and then closed in on."""
    grid = np.linspace(t0, t1, max(2, int(np.ceil((t1 - t0) / step)) + 1))
    sign = value(grid) > 0
    out = []
    for i in np.flatnonzero(sign[1:] != sign[:-1]):
        lo, hi = grid[i], grid[i + 1]
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if (value(mid) > 0) == sign[i] else (lo, mid)
        out.append((lo + hi) / 2)
    return np.array(out)


def _ease(x):
    """A smooth step from 0 at x <= 0 to 1 at x >= 1."""
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


@dataclass
class Loss:
    """A stretch of tape that cannot be read (a dropout): recorded moments `s0` to `s1`.

    With `every` it comes round again that many lines later, and again, for
    as long as a stretch begins before recorded moment `until`. Setting
    `until` later on brings a recurring loss to an end.
    """

    s0: float
    s1: float
    every: float | None = None
    until: float = math.inf

    def _turns(self, a: float, b: float) -> range:
        """Which of its turns can touch recorded moments a..b."""
        if self.every is None:
            return range(0, 1 if self.s0 < self.until else 0)
        last = min(b, np.nextafter(self.until, -math.inf))
        return range(max(0, math.floor((a - self.s1) / self.every) + 1), math.floor((last - self.s0) / self.every) + 1)

    def within(self, a: float, b: float) -> list[tuple[float, float]]:
        """The lost stretches between recorded moments a and b, cut off at those two."""
        step = self.every or 0.0
        spans = [(max(a, self.s0 + k * step), min(b, self.s1 + k * step)) for k in self._turns(a, b)]
        return [(x, y) for x, y in spans if y > x]

    def covers(self, sigma):
        """True where recorded moment `sigma` is lost."""
        sigma = np.asarray(sigma, dtype=float)
        turn = np.zeros(sigma.shape) if self.every is None else np.maximum(np.floor((sigma - self.s0) / self.every), 0.0)
        start = self.s0 + turn * (self.every or 0.0)
        return (sigma >= start) & (sigma < start + (self.s1 - self.s0)) & (start < self.until)


class Deck:
    """Drum and tape as functions of the playback clock.

    `field_len` is the number of lines one stripe holds. `drum` and `tape`
    are speeds, 1.0 when all is well: the drum then makes one head pass, and
    the tape creeps one stripe's width, every `field_len` line periods.

    `lead` is how far ahead of the clock the whole machine runs, in line
    periods: with a lead of 1 it reads recorded moment `tau + 1` at time
    `tau`. A machine feeding a time base corrector is run like this, so that
    the corrector has lines in hand (`avlib/tbc.py`).
    """

    GOOD, GONE = 0.25, 0.45      # distance off the stripe (in stripes) up to which the signal is whole, and by which it is all noise

    def __init__(self, field_len: float, lead: float = 0.0):
        if not field_len > 0:
            raise ValueError(f"field_len must be greater than zero (got {field_len!r})")
        self.field_len = float(field_len)
        self.lead = float(lead)
        self.drum = Rate(1.0, start=self.lead)
        self.tape = Rate(1.0, start=self.lead)
        self._stretches: list[tuple[float, float, float]] = []      # recorded lines s0..s1 are `factor` times as long
        self._knots_s = np.zeros(0)          # where the tape's stretch changes, in recorded time...
        self._knots_l = np.zeros(0)          # ...and the same places as lengths along the tape
        self._wobbles: list[tuple[float, float, np.ndarray]] = []
        self._slips: list[tuple[float, float, float]] = []          # (start, lines late at the worst, line periods it lasts)
        self._calm: tuple[float, float] | None = None               # (when the wobbles begin to die away, over how long)
        self._losses: list[Loss] = []                               # stretches of tape that cannot be read

    # ------------------------------------------------------------- motion

    def passes(self, tau):
        """Head passes made since time 0, as a real number: the whole part counts them, the rest is `sweep`."""
        return self.drum.total(tau) / self.field_len

    def sweep(self, tau):
        """How far along its sweep of the tape the head now on it has got, 0 to 1."""
        passes = self.passes(tau)
        return passes - np.floor(passes)

    def head(self, tau):
        """Which head is on the tape: 0 or 1. They take turns, one pass each."""
        return np.mod(np.floor(self.passes(tau)), 2).astype(int)

    def turns(self, tau):
        """Turns of the drum since time 0. One turn is two head passes."""
        return self.passes(tau) / 2

    def pitches(self, tau):
        """How far the tape has crept since time 0, in stripe widths."""
        return self.tape.total(tau) / self.field_len

    def _ahead(self, tau):
        return self.pitches(tau) - self.passes(tau)

    def slip(self, tau):
        """Whole stripes by which the tape has run ahead of the drum: the head reads the stripe that many further on."""
        return np.round(self._ahead(tau))

    def off_track(self, tau):
        """How far the head is from the middle of the nearest stripe, in stripe widths: -0.5 to 0.5."""
        ahead = self._ahead(tau)
        return ahead - np.round(ahead)

    def quality(self, tau):
        """How much of the signal the head picks up: 1 on its stripe, 0 between two."""
        return np.clip((self.GONE - np.abs(self.off_track(tau))) / (self.GONE - self.GOOD), 0.0, 1.0)

    # ------------------------------------------------------ stretch, wobble

    def stretch(self, s0: float, s1: float, factor: float) -> None:
        """The tape holding recorded lines `s0` to `s1` is `factor` times as long as it should be."""
        if not factor > 1:
            raise ValueError(f"a stretch factor must be greater than 1 (got {factor!r})")
        if self._stretches and s0 < self._stretches[-1][1] or s1 <= s0:
            last = self._stretches[-1][1] if self._stretches else s0
            raise ValueError(f"a stretch must come after the last one, which ends at {last:g} (got {s0!r} to {s1!r})")
        self._stretches.append((float(s0), float(s1), float(factor)))
        ends = np.array([edge for a, b, _ in self._stretches for edge in (a, b)])
        self._knots_s, self._knots_l = ends, self._place(ends)

    def _place(self, sigma):
        sigma = np.asarray(sigma, dtype=float)
        out = sigma.copy()
        for s0, s1, factor in self._stretches:
            out = out + (factor - 1.0) * np.clip(sigma - s0, 0.0, s1 - s0)
        return out

    def place(self, sigma):
        """Where recorded moment `sigma` lies along the tape, in line lengths (a line's proper length is 1)."""
        return self._place(sigma)

    def recorded(self, length):
        """The recorded moment held at `length` along the tape: the inverse of `place`."""
        length = np.asarray(length, dtype=float)
        if not self._stretches:
            return length.copy()
        inside = np.interp(length.ravel(), self._knots_l, self._knots_s).reshape(length.shape)
        extra = self._knots_l[-1] - self._knots_s[-1]
        return np.where(length <= self._knots_l[0], length, np.where(length >= self._knots_l[-1], length - extra, inside))

    def stretched(self, tau):
        """How long the tape under the head is for what it holds: 1 where it is as recorded, 1.5 where half as long again."""
        sigma = np.asarray(self.tape_time(tau), dtype=float)
        out = np.ones(sigma.shape)
        for s0, s1, factor in self._stretches:
            out = np.where((sigma >= s0) & (sigma < s1), factor, out)
        return out

    def wobble(self, start: float, parts, ramp: float = 1.0) -> None:
        """From `start` on the head runs late by a sum of sines, eased in over `ramp` line periods.

        `parts` is [(amplitude, period, phase), ...]: lines late at the peak,
        line periods per cycle, and the phase (radians) at `start`.
        """
        self._wobbles.append((float(start), float(ramp), np.array(parts, dtype=float).reshape(-1, 3)))

    def calm(self, at: float, ramp: float = 1.0) -> None:
        """From `at` the wobbles die away, and are gone `ramp` line periods later: the signal as a corrector sends it on."""
        self._calm = (float(at), float(ramp))

    def fall_behind(self, start: float, late: float, over: float) -> float:
        """One slow slip: from `start` the head falls up to `late` lines behind and catches up again, all within `over` line periods.

        Returns the time at which it is over. Unlike `slow_drum` it leaves
        the tape exactly where it would have been, as a machine does when its
        own control pulls it back.
        """
        if not (late > 0 and over > 0):
            raise ValueError(f"late and over must be greater than zero (got {late!r} and {over!r})")
        if late * np.pi / over >= 1.0:
            raise ValueError(f"falling {late:g} lines behind within {over:g} line periods would run the head backward")
        self._slips.append((float(start), float(late), float(over)))
        return float(start + over)

    def _wobble(self, tau):
        tau = np.asarray(tau, dtype=float)
        out = np.zeros(tau.shape)
        for start, ramp, parts in self._wobbles:
            since = tau - start
            wave = sum(a * np.sin(2 * np.pi * since / p + ph) for a, p, ph in parts)
            out = out + _ease(since / ramp) * wave
        if self._calm is not None:
            at, ramp = self._calm
            out = out * (1.0 - _ease((tau - at) / ramp))
        for start, late, over in self._slips:
            out = out + late / 2 * (1.0 - np.cos(2 * np.pi * np.clip((tau - start) / over, 0.0, 1.0)))
        return out

    # ------------------------------------------------------------ reading

    def _steady(self, tau):
        """How far the head has read along the tape, leaving out any jumps from one stripe to another."""
        return self.drum.total(tau) - self._wobble(tau)

    def head_speed(self, tau):
        """How fast the head is moving along the recording, in line lengths a line period: the drum's speed, give or take the wobble."""
        tau, h = np.asarray(tau, dtype=float), 1e-3
        return self.drum.at(tau) - (self._wobble(tau + h) - self._wobble(tau - h)) / (2 * h)

    def travel(self, tau):
        """How far along the recording the head has got, in line lengths of tape."""
        return self._steady(tau) + self.field_len * self.slip(tau)

    def tape_time(self, tau):
        """The recorded moment under the head at playback time `tau`."""
        return self.recorded(self.travel(tau))

    def lag(self, tau):
        """How late the signal is running, in line periods: positive is late, negative early."""
        return np.asarray(tau, dtype=float) - self.tape_time(tau)

    def time_of(self, sigma, slip: float = 0.0):
        """The playback time at which recorded moment `sigma` is read, with the tape `slip` whole stripes ahead."""
        target = self._place(sigma) - self.field_len * slip
        lo, hi = target - 1.0, target + 1.0
        for _ in range(60):                  # widen until the answer is bracketed
            low, high = self._steady(lo) > target, self._steady(hi) < target
            if not (np.any(low) or np.any(high)):
                break
            lo, hi = np.where(low, lo - 2 * (hi - lo), lo), np.where(high, hi + 2 * (hi - lo), hi)
        for _ in range(60):
            mid = (lo + hi) / 2
            below = self._steady(mid) < target
            lo, hi = np.where(below, mid, lo), np.where(below, hi, mid)
        return (lo + hi) / 2

    # -------------------------------------------------------- for drawing

    def stretches(self, t0: float, t1: float) -> list:
        """[t0, t1] cut wherever the head moves from one stripe to the next.

        Each piece is (start, end, the recorded moment at its start, at its
        end, a function from recorded moments to the times they are read):
        within a piece the signal is unbroken.
        """
        cuts = _crossings(lambda t: np.sin(np.pi * (self._ahead(t) - 0.5)), t0, t1)       # zero at each half stripe
        edges = [float(t0), *(float(c) for c in cuts), float(t1)]
        out = []
        for a, b in zip(edges[:-1], edges[1:]):
            if b > a:
                slip = float(self.slip((a + b) / 2))
                s_a, s_b = (float(self.recorded(self._steady(t) + self.field_len * slip)) for t in (a, b))
                out.append((a, b, s_a, s_b, lambda sigma, slip=slip: self.time_of(sigma, slip=slip)))
        return out

    def noise_spans(self, t0: float, t1: float) -> list[tuple[float, float]]:
        """Intervals within [t0, t1] during which signal is lost: the head is too far off its stripe, or the tape is damaged."""
        off = lambda t: np.abs(self.off_track(t)) - self.GOOD       # noqa: E731
        edges = [t0, *_crossings(off, t0, t1), t1]
        spans = [(float(a), float(b)) for a, b in zip(edges[:-1], edges[1:]) if b > a and off((a + b) / 2) > 0]
        return sorted(spans + self.lost_spans(t0, t1)) if self._losses else spans

    # ------------------------------------------------------- lost signal

    def lose(self, s0: float, s1: float, every: float | None = None, until: float = math.inf) -> Loss:
        """A scratch: recorded moments `s0` to `s1` cannot be read. With `every`, the same again that many lines on, and on.

        Returns the loss, whose `until` can be set to bring a recurring one to an end.
        """
        if not s1 > s0:
            raise ValueError(f"a lost stretch that ends before it begins (from {s0!r} to {s1!r})")
        if every is not None and not every > s1 - s0:
            raise ValueError(f"a lost stretch longer than the {every:g} lines between its turns (from {s0!r} to {s1!r})")
        loss = Loss(float(s0), float(s1), None if every is None else float(every), float(until))
        self._losses.append(loss)
        return loss

    def losses(self, a: float, b: float) -> list[tuple[float, float]]:
        """The lost stretches between recorded moments `a` and `b`, in order."""
        return sorted(span for loss in self._losses for span in loss.within(a, b))

    def missing(self, sigma):
        """True where recorded moment `sigma` cannot be read."""
        out = np.zeros(np.shape(sigma), dtype=bool)
        for loss in self._losses:
            out = out | loss.covers(sigma)
        return out

    def lost(self, tau):
        """True while what is under the head at `tau` cannot be read."""
        return self.missing(self.tape_time(tau))

    def lost_spans(self, t0: float, t1: float) -> list[tuple[float, float]]:
        """Intervals within [t0, t1] during which the head is over a lost stretch."""
        out = []
        for a, b, s_a, s_b, to_time in self.stretches(t0, t1):
            for x, y in self.losses(s_a, s_b):
                span = (max(a, float(to_time(x))), min(b, float(to_time(y))))
                if span[1] > span[0]:
                    out.append(span)
        return out

    # ------------------------------------------------------ demonstrations

    def _both(self, t0: float, t1: float, value: float) -> None:
        self.drum.ramp(t0, t1, value)
        self.tape.ramp(t0, t1, value)

    def slow_drum(self, start: float, factor: float, back_in_step: float, ramp: float = 1.0) -> float:
        """Run the drum at `factor` of its speed for a while, the tape slowing with it. Returns when it is over.

        The tape follows the drum, as the machine's own control makes it, so
        the head stays on its stripe; only the timing suffers. The slow
        stretch is as long as it takes to fall exactly `back_in_step` lines
        behind, so with a whole number the lines end up on the beat again.
        """
        if not 0 < factor < 1:
            raise ValueError(f"the slow drum's speed must be between 0 and 1 (got {factor!r})")
        hold = back_in_step / (1.0 - factor) - ramp
        if hold < 0:
            raise ValueError(f"{back_in_step:g} lines is too little to lose at {factor:g} of full speed with ramps of {ramp:g}")
        self._both(start, start + ramp, factor)
        self._both(start + ramp + hold, start + 2 * ramp + hold, 1.0)
        return start + 2 * ramp + hold

    def fast_tape(self, start: float, factor: float, stripes: int, ramp: float = 1.0) -> float:
        """Run the tape alone at `factor` times its speed until it is `stripes` whole stripes ahead. Returns when it is over."""
        if not factor > 1:
            raise ValueError(f"the fast tape's speed must be greater than 1 (got {factor!r})")
        hold = stripes * self.field_len / (factor - 1.0) - ramp
        if hold < 0:
            raise ValueError(f"{stripes} stripes is too few to gain at {factor:g} times the speed with ramps of {ramp:g}")
        self.tape.ramp(start, start + ramp, factor)
        self.tape.ramp(start + ramp + hold, start + 2 * ramp + hold, 1.0)
        return start + 2 * ramp + hold

    def settle_tape(self, after: float, ramp: float = 1.0) -> float:
        """Bring a tape that is running ahead back to the drum's speed. Returns when it is over.

        It slows, over `ramp` line periods, at the first moment from `after`
        on that leaves it a whole number of drum turns ahead. That is an even
        number of stripes, so each head ends up in the middle of one of its
        own stripes again, and the ticks pass the control head as head A
        starts: where the machine's own control would put it.
        """
        after = max(float(after), self.tape.end, self.drum.end)
        drum = float(self.drum.at(after))
        gain = float(self.tape.at(after)) - drum                    # line lengths gained each line period
        if not gain > 0:
            raise ValueError(f"the tape is not running ahead of the drum at {after:g}")
        ahead = float(self._ahead(after)) + gain * ramp / 2 / self.field_len     # where it would end up if it slowed now
        start = after + (2 * np.ceil((ahead - 1e-9) / 2) - ahead) * self.field_len / gain
        self.tape.ramp(start, start + ramp, drum)
        return float(start + ramp)

    def stretch_patch(self, start_sigma: float, factor: float, back_in_step: float) -> float:
        """Stretch the tape from recorded moment `start_sigma` for long enough to add `back_in_step` lines of lag.

        Returns the playback time at which the head leaves the stretched part.
        """
        lines = back_in_step / (factor - 1.0)
        self.stretch(start_sigma, start_sigma + lines, factor)
        return float(self.time_of(start_sigma + lines, slip=float(self.slip(self.time_of(start_sigma)))))


class OffTape:
    """The signal coming off the tape: the recording, read at whatever moment the head is over.

    It answers the questions the signal plot asks of a model (`level`,
    `waveform_vertices`, `burst_spans`), so a plot can show it directly.
    `deck` is a `Deck`, or anything else that says which recorded moment is
    coming out when (`avlib.tbc.Store`: the same signal after a corrector).
    """

    def __init__(self, recording, deck: Deck):
        self.recording, self.deck = recording, deck
        self.period = recording.period

    def level(self, tau):
        return self.recording.level(self.deck.tape_time(tau))

    def burst_amp(self, tau):
        return self.recording.burst_amp(self.deck.tape_time(tau))

    def lost(self, tau):
        """True while the signal is missing outright: a damaged stretch of tape, not patched by anything on the way."""
        lost = getattr(self.deck, "lost", None)
        return np.zeros(np.shape(tau), dtype=bool) if lost is None else lost(tau)

    def brightness(self, tau):
        """What the signal would paint, 0 (black or below) to 1 (white). Missing signal paints nothing."""
        return np.where(self.lost(tau), 0.0, np.clip((self.level(tau) - ntsc.IRE_BLACK) / _PICTURE_IRE, 0.0, 1.0))

    def noise(self, tau):
        """How much of the signal is lost to noise because the head is off its stripe: 0 to 1."""
        return 1.0 - self.deck.quality(tau)

    # -- for drawing

    def waveform_vertices(self, t0: float, t1: float, step: float = 0.05):
        """Polyline of `level` over [t0, t1]: (times, values), with doubled times at steps."""
        times, values = [], []
        for a, b, s_a, s_b, to_time in self.deck.stretches(t0, t1):
            sigma, v = self.recording.waveform_vertices(s_a, s_b)
            if sigma.size == 0:
                continue
            # A sloping piece is no longer straight once time is warped: give it points to bend at.
            fine_s, fine_v = [sigma[:1]], [v[:1]]
            for i in range(1, sigma.size):
                extra = int((sigma[i] - sigma[i - 1]) / step) if v[i] != v[i - 1] else 0
                part = np.linspace(sigma[i - 1], sigma[i], extra + 2)[1:]
                fine_s.append(part)
                fine_v.append(v[i - 1] + (v[i] - v[i - 1]) * (part - sigma[i - 1]) / max(sigma[i] - sigma[i - 1], 1e-300)
                              if sigma[i] > sigma[i - 1] else np.full(part.shape, v[i]))
            sigma, v = np.concatenate(fine_s), np.concatenate(fine_v)
            t = np.clip(to_time(sigma), a, b)
            t[0], t[-1] = a, b
            times.append(t)
            values.append(v)
        if not times:
            return np.zeros(0), np.zeros(0)
        return np.concatenate(times), np.concatenate(values)

    def burst_spans(self, t0: float, t1: float) -> list[tuple[float, float]]:
        """Whole colorburst intervals, in playback time, that overlap [t0, t1]."""
        out = []
        for a, b, s_a, s_b, to_time in self.deck.stretches(t0, t1):
            for s0, s1 in self.recording.burst_spans(s_a, s_b):
                out.append((max(a, float(to_time(s0))), min(b, float(to_time(s1)))))
        return [(a, b) for a, b in out if b > a]

    def noise_spans(self, t0: float, t1: float) -> list[tuple[float, float]]:
        """Intervals within [t0, t1] during which the signal is lost to noise."""
        return self.deck.noise_spans(t0, t1)

    def patched_spans(self, t0: float, t1: float) -> list[tuple[float, float]]:
        """Intervals within [t0, t1] in which lost signal has been filled in on the way (`avlib.tbc.Store.mend`)."""
        patched = getattr(self.deck, "patched_spans", None)
        return [] if patched is None else patched(t0, t1)


class SteadyTV(OffTape):
    """A television fed from the tape, sweeping to its own steady beat.

    A real set's sideways sweep is a phase-locked oscillator: it follows slow
    changes in the timing of the signal but not quick ones (Ampex, p.78).
    This one is the limiting case. Its beam goes exactly where `raster`'s
    beam goes, at exactly the nominal rate, and paints whatever is coming off
    the tape at that moment. So a line that arrives late is painted further
    right, and one that arrives early further left.

    It answers everything the screen and the plots ask of a scan model.
    """

    def __init__(self, raster, deck: Deck, recording=None):
        super().__init__(raster if recording is None else recording, deck)
        self.raster = raster
        self.rows, self.persistence, self.period = raster.rows, raster.persistence, raster.period

    def __getattr__(self, name):
        # Beam geometry, paint spans, fields: the television's own, whatever the tape does.
        if name in ("raster", "recording", "deck"):
            raise AttributeError(name)
        return getattr(self.raster, name)

    def lateness(self, row: int, tau: float, since: float = -np.inf):
        """How late the line most recently painted on `row` arrived, in line periods.

        A line counts from the moment the middle of its picture is painted,
        which is when what is on the screen at the middle of that row
        changes. None if no line has been painted on that row since the time
        `since`.
        """
        found = None
        for span in self.raster.row_spans():
            if span.row != row:
                continue
            painted = float(np.clip(span.slot0 + phase_of_x(0.5), span.t0, span.t1))
            ahead = self.period * np.floor((tau - painted) / self.period)
            if span.t0 + ahead >= since:
                middle = self.deck.time_of(span.slot0 + ahead + phase_of_x(0.5))    # when the middle of its picture came off the tape
                found = float(self.deck.lag(middle))
        return found

    def bend(self, tau: float) -> float:
        """How unevenly the lines now on the screen's full rows arrived: the latest less the earliest, in line periods."""
        late = [self.lateness(row, tau) for row in range(1, self.rows - 1)]
        return max(late) - min(late)

    def luma(self, tau):
        """Brightness being painted, 0..1: what is coming off the tape, or 0 while the beam is on its way back."""
        return np.where(self.raster.beam_on(tau), self.brightness(tau), 0.0)

    def phosphor(self, tau: float, width: int, t_start: float = 0.0, exposure: float = 0.0):
        """Glow left on the screen at tau, as `ScanModel.phosphor`: each point as bright as the signal was when the beam passed."""
        return self.raster.phosphor(tau, width, t_start=t_start, exposure=exposure, painted=self.brightness)


class Writing:
    """A signal being laid down on tape that passes a fixed head: why the head has to move fast.

    `pitch` is how fast the signal wiggles (cycles per line period) and
    `tape` how fast the tape passes the head (lengths per line period).
    A head cannot make a mark much shorter than `LIMIT`: where the wiggles
    come closer together than that along the tape, they are not recorded.
    `since` is when recording began.
    """

    LIMIT = 0.12

    def __init__(self, pitch: float = 0.5, speed: float = 0.3, since: float = -np.inf):
        self.pitch = Rate(pitch)
        self.tape = Rate(speed)
        self.since = float(since)            # when recording began: tape that passed the head earlier is blank

    def signal(self, tau):
        """The signal at the head, -1 to 1."""
        return np.sin(2 * np.pi * self.pitch.total(tau))

    def gone(self, tau):
        """Length of tape that has passed the head since time 0."""
        return self.tape.total(tau)

    def written_at(self, length):
        """When the point of the tape now `length` along passed the head: the inverse of `gone`."""
        return self.tape.when(length)

    def wavelength(self, tau):
        """Length of tape one wiggle of the signal takes up when written at `tau`."""
        return self.tape.at(tau) / self.pitch.at(tau)

    def strength(self, tau):
        """How strongly a wiggle written at `tau` is recorded, 0 to 1: full when its marks are long, nothing when too short."""
        return np.exp(-(self.LIMIT / self.wavelength(tau)) ** 2)

    def passing(self, length, tau):
        """How many marks a line period are carried past a fixed point at `tau`, for the marks at `length` along the tape.

        A mark keeps the length it was written with; the tape's speed now
        says how often such marks go by.
        """
        return self.tape.at(tau) / self.wavelength(self.written_at(length))

    def mark(self, length):
        """What is recorded at `length` along the tape, -1 to 1."""
        when = self.written_at(length)
        return np.where(when >= self.since, self.signal(when) * self.strength(when), 0.0)
