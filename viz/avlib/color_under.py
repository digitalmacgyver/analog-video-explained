"""A home video recorder as a model: brightness on a carrier's speed, a tape with a weak patch, color slid down under it.

Appendix E put the picture signal on a carrier by letting it set the
carrier's strength. A tape recorder cannot do that: tape gives back
strength poorly. It lets the signal set the carrier's speed instead, and on
playback reads only the speed. That carrier and the room it needs fill most
of what a home tape can hold, so the color, which lives at the fast end of
the picture signal, is taken out and slid down to the slow end of the tape,
under the brightness: "color under".

Like everything else in the series, all of this is a pure function of the
one clock, `tau`, counted in line periods. Signal levels are in IRE, places
along a map in megahertz.

Numbers and their sources (PDF pages of the reference index;
`web_color_under` is this appendix's own entry there, files 01 to 04):

    the carrier's speed at each level     web_color_under 01 (a decoder's source), 02, 04: 3.4 MHz at the sync tip,
                                          4.4 MHz at white, a straight line between
    why speed and not strength            Ampex 1986 pp.68-69
    room the brightness takes on tape     web_color_under 04: about 1.2 to about 6.4 MHz
    what a tape can hold                  Ampex 1986 p.15 Table 1: home video 7 MHz, a studio machine 15 MHz
    brightness detail that survives       web_color_under 02 (240 of 330 lines), 04; tbc_description_pngs p.52: about 3 MHz
    the whole picture signal              Ennes pp.60-61: to 4.2 MHz; color at 3.579545 MHz (SMPTE 170M pp.7-8)
    where the color goes                  web_color_under 01, 02, 03: 40 times the line rate, 629 kHz
    room the color takes on tape          web_color_under 04: about 500 kHz either side

The toy's own simplifications: its carrier makes a dozen or so waves in a
line where a real one makes more than two hundred; it runs three times as
fast at white as in the sync pulse, where a real one runs 1.29 times as
fast (`REAL_SWING`); the weak patch of tape comes round on every line; and
the bands are plain shapes whose places, not whose outlines, are to scale.
"""

from __future__ import annotations

import math

import numpy as np

from . import ntsc, rf
from .rf import Band, Morph, _ease

# ---- how fast the brightness carrier runs for each signal level -----------------------------------------------------
SYNC_TIP_MHZ = 3.4            # at the bottom of a sync pulse
WHITE_MHZ = 4.4               # at full white
_SPAN_IRE = ntsc.IRE_WHITE - ntsc.IRE_SYNC             # 140 IRE from one to the other
REAL_SWING = WHITE_MHZ / SYNC_TIP_MHZ                  # how many times faster a real carrier runs at white: 1.29


def speed_of(ire):
    """The brightness carrier's speed, in megahertz, for a signal level in IRE. Brighter is faster, in a straight line."""
    u = (np.asarray(ire, dtype=float) - ntsc.IRE_SYNC) / _SPAN_IRE
    return SYNC_TIP_MHZ * (1.0 - u) + WHITE_MHZ * u


def level_of(mhz):
    """The signal level in IRE that a carrier of this speed stands for: what playback reads back."""
    return ntsc.IRE_SYNC + (np.asarray(mhz, dtype=float) - SYNC_TIP_MHZ) / (WHITE_MHZ - SYNC_TIP_MHZ) * _SPAN_IRE


def waves_per_line(mhz: float) -> float:
    """How many waves a real carrier of this speed makes in one line of the picture."""
    return mhz * 1e6 / ntsc.FH_HZ


_EDGE = 1e-9                  # how close either side of a step a curve is sampled


def _along(curve, times: np.ndarray) -> np.ndarray:
    """A curve at each of `times`, the last of them read from just inside the stretch (a step there belongs to what follows)."""
    inside = times.copy()
    inside[-1] = max(times[0], times[-1] - _EDGE)
    return curve(inside)


def _eased_steps(tau, first: float, steps) -> np.ndarray:
    """A value that starts at `first` and eases to a new one over each of `steps` (start, end, before, after)."""
    tau = np.asarray(tau, dtype=float)
    value = np.full(tau.shape, float(first))
    for t0, t1, a, b in steps:
        value = np.where(tau >= t0, a + (b - a) * _ease((tau - t0) / (t1 - t0)), value)
    return value


# -------------------------------------------------------------------- the tape

class Tape:
    """How much of what was put on a tape it gives back: all of it, except over a weak patch.

    The patch lies from `start` to `end` within each `every` line periods
    (the toy's patch comes round on every line, so that it is always in
    view) and gives back the share `weak`. A tape is good until `weaken`
    wears the patch in; `mend` takes it away again; `worn=True` is a tape
    whose patch was always there.
    """

    def __init__(self, start: float, end: float, weak: float = 0.5, every: float = 1.0, worn: bool = False):
        if not every > 0:
            raise ValueError(f"the patch must come round after some time (got every={every!r})")
        if not 0 <= start < end <= every:
            raise ValueError(f"the patch must begin before it ends, within one round of {every:g} (got {start!r} to {end!r})")
        if not 0 < weak < 1:
            raise ValueError(f"a weak patch gives back some of the signal but not all of it (got weak={weak!r})")
        self.start, self.end, self.weak, self.every = float(start), float(end), float(weak), float(every)
        self._first = 1.0 if worn else 0.0
        self._steps: list[tuple[float, float, float, float]] = []      # start, end, depth before, depth after

    def _change(self, at: float, over: float, to: float) -> float:
        if not over > 0:
            raise ValueError(f"a tape cannot change in no time (got over={over!r})")
        if self._steps and at < self._steps[-1][1]:
            raise ValueError(f"the tape is still changing until {self._steps[-1][1]:g} (got at={at!r})")
        before = self._steps[-1][3] if self._steps else self._first
        self._steps.append((float(at), float(at + over), before, to))
        return float(at + over)

    def weaken(self, at: float, over: float) -> float:
        """Wear the patch in, starting at `at` and taking `over` line periods. Returns when it is fully worn."""
        return self._change(at, over, 1.0)

    def mend(self, at: float, over: float) -> float:
        """Take the patch away again. Returns when the tape is whole."""
        return self._change(at, over, 0.0)

    def depth(self, tau):
        """How far the patch is worn in: 0 (good tape everywhere) to 1."""
        return _eased_steps(tau, self._first, self._steps)

    def in_patch(self, tau):
        """True while the head is over the patch, worn or not."""
        phase = np.mod(np.asarray(tau, dtype=float), self.every)
        return (phase >= self.start) & (phase < self.end)

    def strength(self, tau):
        """The share of what was recorded that comes back at `tau`: 1 on good tape, `weak` over the worn patch."""
        return 1.0 - np.where(self.in_patch(tau), self.depth(tau) * (1.0 - self.weak), 0.0)

    def patches(self, t0: float, t1: float) -> list[tuple[float, float]]:
        """The stretches of [t0, t1] during which the head is over the patch."""
        out = []
        for n in range(math.floor(t0 / self.every) - 1, math.floor(t1 / self.every) + 1):
            a, b = max(n * self.every + self.start, t0), min(n * self.every + self.end, t1)
            if b > a:
                out.append((a, b))
        return out

    def edges(self, t0: float, t1: float) -> np.ndarray:
        """The moments strictly inside [t0, t1] at which the head comes onto the patch or leaves it."""
        rounds = np.arange(math.floor(t0 / self.every) - 1, math.floor(t1 / self.every) + 1) * self.every
        edges = np.concatenate([rounds + self.start, rounds + self.end])
        return np.sort(edges[(edges > t0) & (edges < t1)])

    def busy(self) -> list[tuple[float, float]]:
        """Stretches of time in which the patch is wearing in or being mended."""
        return [(t0, t1) for t0, t1, _, _ in self._steps]


class Direct:
    """A picture signal recorded on a tape as it is, and played back: its height is whatever strength the tape gives back.

    The height is measured from the bottom of the sync pulse, the lowest
    the signal goes. It answers what a signal plot asks of a signal.
    """

    def __init__(self, signal, tape: Tape):
        self.signal, self.tape, self.period = signal, tape, float(signal.period)

    def level(self, tau):
        return ntsc.IRE_SYNC + self.tape.strength(tau) * (self.signal.level(tau) - ntsc.IRE_SYNC)

    def burst_amp(self, tau):
        return np.zeros(np.shape(tau))

    def waveform_vertices(self, t0: float, t1: float):
        """(times, levels) through which the played-back signal from `t0` to `t1` is drawn exactly."""
        knots = np.concatenate([self.signal.waveform_vertices(t0, t1)[0], self.tape.edges(t0, t1)])
        times = rf.outline_times(knots, t0, t1, self.tape.busy())
        return times, _along(self.level, times)

    def burst_spans(self, t0: float, t1: float) -> list:
        return []


# ------------------------------------------------------------------ the carrier

class _Area:
    """The running total of a signal's level: the exact area under it since time zero, in IRE times line periods."""

    def __init__(self, signal):
        self.period = float(signal.period)
        self._t, self._v = signal.waveform_vertices(0.0, self.period)
        self._sum = np.concatenate([[0.0], np.cumsum(0.5 * (self._v[1:] + self._v[:-1]) * np.diff(self._t))])
        self.whole = float(self._sum[-1])

    def __call__(self, tau):
        tau = np.asarray(tau, dtype=float)
        rounds = np.floor(tau / self.period)
        t = tau - rounds * self.period
        i = np.clip(np.searchsorted(self._t, t, side="right") - 1, 0, len(self._t) - 2)
        dt, width = t - self._t[i], self._t[i + 1] - self._t[i]
        slope = (self._v[i + 1] - self._v[i]) / np.where(width > 0, width, 1.0)
        return rounds * self.whole + self._sum[i] + self._v[i] * dt + 0.5 * slope * dt * dt


class _TakingHold:
    """The area under a signal's level times an ease from 0 to 1, from `at` to `at + over`: exact, piece by piece."""

    def __init__(self, signal, at: float, over: float):
        self.at, self.w = float(at), math.pi / over
        self._t, self._v = signal.waveform_vertices(at, at + over)
        self._sum = np.concatenate([[0.0], np.cumsum(self._piece(np.arange(len(self._t) - 1), self._t[1:]))])
        self.whole = float(self._sum[-1])

    def _piece(self, i, upto):
        """The eased area of piece `i`, from where the piece begins as far as `upto`."""
        t0, p = self._t[i], self._v[i]
        width = self._t[i + 1] - t0
        q = (self._v[i + 1] - p) / np.where(width > 0, width, 1.0)
        s, w, angle = upto - t0, self.w, self.w * (t0 - self.at)
        plain = p * s + 0.5 * q * s * s
        turning = (((p + q * s) * np.sin(w * s + angle) - p * np.sin(angle)) / w
                   + q * (np.cos(w * s + angle) - np.cos(angle)) / (w * w))
        return 0.5 * (plain - turning)

    def __call__(self, tau):
        tau = np.asarray(tau, dtype=float)
        i = np.clip(np.searchsorted(self._t, tau, side="right") - 1, 0, len(self._t) - 2)
        return self._sum[i] + self._piece(i, tau)


class SpeedCarrier:
    """A wave whose speed follows `signal`: `slow` waves a line in the sync pulse, `fast` at white, a straight line between.

    Its strength never changes on its own account. Played back off a `tape`
    it is as strong as the tape gives back, and that is all a weak patch
    does to it: the waves come no sooner and no later (`crossings`), so the
    signal read back from their speed (`read`, `counted`) is untouched.

    Until told otherwise the carrier follows the signal for all time.
    `follow_from` makes it a plain, steady wave (the speed it has at
    blanking level, `rest`) before a set moment, and `following=False`
    leaves it plain until `follow_from` says when.
    """

    PER_CYCLE = 16            # points the fastest wave is drawn through

    def __init__(self, signal, slow: float, fast: float, tape: Tape | None = None, following: bool = True):
        if not slow > 0:
            raise ValueError(f"a carrier needs some waves to the line (got slow={slow!r})")
        if not fast > slow:
            raise ValueError(f"the carrier must run faster at white than in the sync pulse (got {slow!r} and {fast!r})")
        self.signal, self.slow, self.fast, self.tape = signal, float(slow), float(fast), tape
        self._per_ire = (self.fast - self.slow) / _SPAN_IRE
        self.rest = float(self.cycles_of(ntsc.IRE_BLANK))
        self._area = _Area(signal)
        self._at, self._over, self._hold = -math.inf if following else math.inf, 1.0, None

    # -- its speed

    def cycles_of(self, ire):
        """Waves the toy carrier makes in a line while the signal is at this level."""
        return self.slow + self._per_ire * (np.asarray(ire, dtype=float) - ntsc.IRE_SYNC)

    def follow_from(self, at: float, over: float) -> float:
        """Leave the carrier plain until `at`, then let the signal take hold of its speed over `over` line periods.

        Returns the moment it follows the signal fully.
        """
        if not over > 0:
            raise ValueError(f"taking hold must take some time (got over={over!r})")
        self._at, self._over = float(at), float(over)
        self._hold = _TakingHold(self.signal, self._at, self._over)
        return self._at + self._over

    def depth(self, tau):
        """How far the signal has taken hold of the speed: 0 (a plain carrier) to 1."""
        return rf._eased(tau, self._at, self._over)

    def busy(self) -> list[tuple[float, float]]:
        """The stretch of time in which the signal is taking hold, if there is one."""
        return [] if math.isinf(self._at) else [(self._at, self._at + self._over)]

    def cycles(self, tau):
        """The carrier's speed at `tau`, in waves to the line."""
        depth, followed = self.depth(tau), self.cycles_of(self.signal.level(tau))
        return np.where(depth >= 1.0, followed, self.rest + depth * (followed - self.rest))

    def read(self, tau):
        """The signal level the carrier's speed stands for at `tau`: the signal's own, once it is followed."""
        return ntsc.IRE_SYNC + (self.cycles(tau) - self.slow) / self._per_ire

    def mhz(self, tau):
        """Where a real carrier would be on the map at `tau`: 3.4 MHz in a sync pulse, 4.4 at white."""
        return speed_of(self.read(tau))

    def phase(self, tau):
        """How many waves the carrier has made since time zero: the exact running total of its speed."""
        tau = np.asarray(tau, dtype=float)
        if math.isinf(self._at):
            carried = self._area(tau) if self._at < 0 else 0.0
        else:
            end = self._at + self._over
            during = self._hold(np.clip(tau, self._at, end))
            after = self._hold.whole + self._area(np.maximum(tau, end)) - self._area(end)
            carried = np.where(tau <= self._at, 0.0, np.where(tau < end, during, after))
        return self.rest * tau + self._per_ire * carried

    # -- the wave

    def strength(self, tau):
        """How strong the wave is: 1 as recorded, less where the tape gives less back."""
        return np.ones(np.shape(tau)) if self.tape is None else self.tape.strength(tau)

    def wave(self, tau):
        """The carrier itself: it swings between plus and minus its strength, faster where the signal is brighter."""
        tau = np.asarray(tau, dtype=float)
        return self.strength(tau) * np.sin(2 * np.pi * self.phase(tau))

    def wave_vertices(self, t0: float, t1: float):
        """(times, values) through which the wave from `t0` to `t1` is drawn, with a point either side of each edge of the patch."""
        times = rf.sample_times(t0, t1, 1.0 / (self.fast * self.PER_CYCLE))
        if self.tape is not None:
            edges = self.tape.edges(t0, t1)
            times = np.unique(np.concatenate([times, edges - _EDGE, edges + _EDGE]))
        return times, self.wave(times)

    # -- reading it back

    def _knots(self, t0: float, t1: float) -> np.ndarray:
        """Moments between which the phase is one smooth curve."""
        marks = [t for span in self.busy() for t in span]
        inside = np.concatenate([self.signal.waveform_vertices(t0, t1)[0], np.array(marks, dtype=float)])
        return np.unique(np.concatenate([[t0, t1], inside[(inside > t0) & (inside < t1)]]))

    def crossings(self, t0: float, t1: float) -> np.ndarray:
        """Every moment from `t0` to `t1` at which the wave passes through zero: twice in each wave.

        These are all a playback circuit keeps of the carrier. A weak patch
        of tape does not move one of them.
        """
        knots = self._knots(t0, t1)
        at_knots = self.phase(knots)
        halves = np.arange(math.ceil(2 * at_knots[0] - 1e-9), math.floor(2 * at_knots[-1] + 1e-9) + 1) / 2.0
        if halves.size == 0:
            return halves
        i = np.clip(np.searchsorted(at_knots, halves, side="right") - 1, 0, len(knots) - 2)
        low, high = knots[i], knots[i + 1]
        t = low + (high - low) * np.clip((halves - at_knots[i]) / (at_knots[i + 1] - at_knots[i]), 0.0, 1.0)
        for _ in range(12):                                     # Newton's method, kept inside the piece
            inside = np.clip(t, low + 1e-12, high - 1e-12)
            t = np.clip(t - (self.phase(t) - halves) / self.cycles(inside), low, high)
        return t

    def counted(self, t0: float, t1: float):
        """(moments, levels): the signal read by timing the wave, one reading for each half wave from `t0` to `t1`.

        Each reading is the level whose speed would make half a wave last
        exactly as long as that one did, placed at the middle of it.
        """
        crossings = self.crossings(t0, t1)
        speeds = 0.5 / np.diff(crossings)
        return (crossings[:-1] + crossings[1:]) / 2, ntsc.IRE_SYNC + (speeds - self.slow) / self._per_ire


class Reading:
    """The picture signal as playback reads it from a carrier's speed. It answers what a signal plot asks of a signal."""

    def __init__(self, carrier: SpeedCarrier):
        self.carrier, self.period = carrier, float(carrier.signal.period)

    def level(self, tau):
        return self.carrier.read(tau)

    def burst_amp(self, tau):
        return np.zeros(np.shape(tau))

    def waveform_vertices(self, t0: float, t1: float):
        """(times, levels) through which what is read back from `t0` to `t1` is drawn exactly."""
        if float(self.carrier.depth(t0)) >= 1.0:                # followed in full throughout: the signal's own corners
            return self.carrier.signal.waveform_vertices(t0, t1)
        times = rf.outline_times(self.carrier.signal.waveform_vertices(t0, t1)[0], t0, t1, self.carrier.busy())
        return times, _along(self.level, times)

    def burst_spans(self, t0: float, t1: float) -> list:
        return []


class Painted:
    """A television whose dot keeps to `scan` while it paints some other signal: one recorded on tape and played back.

    `source` is anything with `level` and `waveform_vertices` (`Direct`,
    `Reading`). The dot goes exactly where the scan's dot goes. It answers
    everything the screen and the signal plot ask of a scan model.
    """

    def __init__(self, scan, source):
        self.scan, self.source = scan, source
        self.rows, self.persistence, self.period = scan.rows, scan.persistence, scan.period

    def __getattr__(self, name):
        # Where the dot is, when it is on, the fields: the television's own scan, whatever it is fed.
        if name in ("scan", "source"):
            raise AttributeError(name)
        return getattr(self.scan, name)

    def level(self, tau):
        return self.source.level(tau)

    def burst_amp(self, tau):
        return np.zeros(np.shape(tau))

    def waveform_vertices(self, t0: float, t1: float):
        return self.source.waveform_vertices(t0, t1)

    def burst_spans(self, t0: float, t1: float) -> list:
        return []

    def luma(self, tau):
        """Brightness being painted, 0..1: the signal it is fed between black and white, or 0 with the dot switched off."""
        painted = (self.level(tau) - ntsc.IRE_BLACK) / (ntsc.IRE_WHITE - ntsc.IRE_BLACK)
        return np.where(self.scan.beam_on(tau), np.clip(painted, 0.0, 1.0), 0.0)

    def phosphor(self, tau: float, width: int, t_start: float = 0.0, exposure: float = 0.0):
        """Glow left on the screen at tau, as `ScanModel.phosphor`: each point as bright as its signal was when the dot passed."""
        return self.scan.phosphor(tau, width, t_start=t_start, exposure=exposure, painted=self.luma)


PATCH = (0.50, 0.72)          # where in each line the toy's weak patch of tape lies: inside the picture part


class Recorder:
    """One tape and one picture signal recorded on it both ways, for comparing them side by side.

    `direct` is the signal recorded as it is and `carrier` the carrier whose
    speed follows it; `reading` is what playback reads from that carrier's
    speed. `tv_direct` and `tv_read` are televisions painting the two. The
    one `tape` plays both back, weak patch and all.
    """

    def __init__(self, scan, slow: float, fast: float, weak: float, patch=PATCH, worn: bool = False, following: bool = True):
        self.scan = scan
        self.tape = Tape(*patch, weak=weak, worn=worn)
        self.direct = Direct(scan, self.tape)
        self.carrier = SpeedCarrier(scan, slow, fast, tape=self.tape, following=following)
        self.reading = Reading(self.carrier)
        self.tv_direct, self.tv_read = Painted(scan, self.direct), Painted(scan, self.reading)


# -------------------------------------------------------------------- the maps
# Places along the slow-to-fast axis, in megahertz.

COLOR_MHZ = ntsc.FSC_HZ / 1e6                          # where the color sits in a picture signal: 3.579545
COLOR_UNDER_MHZ = 40 * ntsc.FH_HZ / 1e6                # where a home recorder puts it on the tape: 0.629371
SLIDE = COLOR_UNDER_MHZ - COLOR_MHZ                    # how far the color is slid: 2.95 MHz, downward
COLOR_KEPT = 0.5                                       # the color that goes onto tape: this far either side of its middle
BRIGHTNESS_KEPT = 3.0                                  # the brightness that goes onto tape: the slower this much of it
SHARP = 0.04                                           # a band cut off by the recorder dies away over this much
ROAD_HOME, ROAD_STUDIO = 7.0, 15.0                     # the fastest wiggle a home tape holds, and a studio machine's
CARRIER_LOW, CARRIER_HIGH = 1.2, 6.4                   # how far the brightness carrier's band reaches down and up


def signal_bands() -> dict[str, Band]:
    """The bands of a picture signal, in megahertz.

    "brightness" and "color" are the signal as broadcast (appendix E's
    channel, measured from its slow end). "kept" is the part of the
    brightness a home recorder puts on tape, "color kept" the part of the
    color, and "nothing" where "kept" starts from: no detail at all.
    """
    return {
        "brightness": Band(0.0, 0.0, rf.UPPER_FULL, rf.UPPER_GONE),
        "color": rf.channel_bands()["color"].moved(-rf.PICTURE_UP),
        "nothing": Band(0.0, 0.0, 0.0, 0.0),
        "kept": Band(0.0, 0.0, BRIGHTNESS_KEPT, BRIGHTNESS_KEPT + SHARP),
        "color kept": Band(COLOR_MHZ - COLOR_KEPT - SHARP, COLOR_MHZ - COLOR_KEPT, COLOR_MHZ + COLOR_KEPT,
                           COLOR_MHZ + COLOR_KEPT + SHARP),
    }


def tape_bands() -> dict[str, Band]:
    """What is where on a home tape, in megahertz.

    "road" is all a home tape can hold and "studio road" what a studio
    machine's can. "bare carrier" is the stretch the brightness carrier
    sways over, "brightness" the room it takes once it carries the picture,
    and "color" the color, slid down under it.
    """
    return {
        "road": Band.flat(0.0, ROAD_HOME),
        "studio road": Band.flat(0.0, ROAD_STUDIO),
        "bare carrier": Band.flat(SYNC_TIP_MHZ, WHITE_MHZ),
        "brightness": Band(CARRIER_LOW, SYNC_TIP_MHZ, WHITE_MHZ, CARRIER_HIGH),
        "color": signal_bands()["color kept"].moved(SLIDE),
    }


def color_slide(on_tape: bool = False) -> Morph:
    """The color's band, ready to be slid: from its place in the signal, or (`on_tape`) from its place on the tape.

    `move(at, SLIDE, over)` takes it down; `move(at, -SLIDE, over)` brings
    it back as it went.
    """
    return Morph(tape_bands()["color"] if on_tape else signal_bands()["color kept"])
