"""Radio as a model: a carrier whose strength follows a signal, the table of channels, a tuner, the map of one channel.

Part 1's picture signal lives on a wire. To cross the air it is put on a much
faster wave, the carrier, whose strength it sets from moment to moment. Like
everything else in the series, all of this is a pure function of the one
clock, `tau`, counted in line periods. Places along the dial are in
megahertz.

Numbers and their sources (PDF pages of the reference index; "FCC" is Title
47 of the Code of Federal Regulations, 2008 edition, filed in the index as
`web_rf_broadcast`):

    strength at each level    FCC 73.681, note to "IRE standard scale"; 73.682(a)(12), (13); SMPTE EG 27 p.11
    the channel table         FCC 73.603(a)
    the inside of a channel   FCC 73.682(a)(1) to (5); SMPTE EG 27 pp.9-10; RCA review p.77 Fig. 21; Ennes pp.58-61
    the sound's swing         SMPTE EG 27 p.10; FCC 73.681 "Percentage modulation"

The toy's own simplifications: every station keeps the same line timing; the
tuner's window is exactly one channel wide; and a toy carrier makes a few
dozen waves in a line where a real one makes thousands (`waves_per_line`).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from . import ntsc
from .raster import POST, RAMP, MiniRaster

# ---- how strong the carrier is for each signal level ---------------------------------------------------------------
# The scale is a straight line: sync peaks are the whole carrier, and the carrier would vanish at 120 IRE.
ZERO_CARRIER_IRE = 120.0
_SCALE_IRE = ZERO_CARRIER_IRE - ntsc.IRE_SYNC          # 160 IRE from no carrier to all of it


def strength(ire):
    """The carrier's strength (1 = the most the transmitter sends) for a signal level in IRE. Brighter is weaker."""
    return (ZERO_CARRIER_IRE - np.asarray(ire, dtype=float)) / _SCALE_IRE


def level_of(carrier_strength):
    """The signal level in IRE that a carrier of this strength stands for: what a receiver reads back."""
    return ZERO_CARRIER_IRE - _SCALE_IRE * np.asarray(carrier_strength, dtype=float)


AT_SYNC = float(strength(ntsc.IRE_SYNC))               # 1.0
AT_BLANKING = float(strength(ntsc.IRE_BLANK))          # 0.75
AT_WHITE = float(strength(ntsc.IRE_WHITE))             # 0.125

# Pictures for the toy's other stations, as `raster.RAMP` and `raster.POST` are: pieces (x0, x1, ire0, ire1).
STEPS = ((0.0, 0.25, ntsc.IRE_WHITE, ntsc.IRE_WHITE), (0.25, 0.5, 70.0, 70.0), (0.5, 0.75, 40.0, 40.0),
         (0.75, 1.0, ntsc.IRE_BLACK, ntsc.IRE_BLACK))                    # four steps down from white to black
TWIN = ((0.0, 0.2, 35.0, 35.0), (0.2, 0.32, ntsc.IRE_WHITE, ntsc.IRE_WHITE), (0.32, 0.68, 35.0, 35.0),
        (0.68, 0.8, ntsc.IRE_WHITE, ntsc.IRE_WHITE), (0.8, 1.0, 35.0, 35.0))                     # two white posts on gray

_EDGE = 1e-9                  # how close either side of a step in a signal an outline is sampled
_FINE = 1.0 / 96              # spacing of an outline's points while it is changing shape, in line periods


def _ease(u):
    """0 to 1 as u goes from 0 to 1, starting and ending gently."""
    return (1.0 - np.cos(np.pi * np.clip(u, 0.0, 1.0))) / 2.0


def _eased(tau, at: float, over: float):
    """0 before `at`, 1 from `at + over` on, eased in between. `at` of minus infinity means always 1; of infinity, never."""
    tau = np.asarray(tau, dtype=float)
    if math.isinf(at):
        return np.ones(tau.shape) if at < 0 else np.zeros(tau.shape)
    return _ease((tau - at) / over)


def sample_times(t0: float, t1: float, step: float) -> np.ndarray:
    """Moments to draw a wave through from `t0` to `t1`: the two ends, and every whole multiple of `step` between.

    The multiples are counted from time zero, not from `t0`, so a window
    that moves on reuses the same moments and the drawn wave does not crawl.
    """
    first, last = math.floor(t0 / step) + 1, math.ceil(t1 / step) - 1
    inside = np.arange(first, last + 1) * step
    return np.concatenate([[t0], inside[(inside > t0) & (inside < t1)], [t1]])


def outline_times(knots, t0: float, t1: float, busy=()) -> np.ndarray:
    """Moments through which a strength curve can be drawn exactly from `t0` to `t1`.

    The curve is straight between `knots` (the corners of the signals it
    follows), may step at any of them, and is bending during each `busy`
    stretch (start, end). Each knot gives a moment just either side of it;
    busy stretches are sampled finely.
    """
    knots = np.asarray(knots, dtype=float)
    knots = knots[(knots > t0) & (knots < t1)]
    parts = [np.array([t0, t1]), knots - _EDGE, knots + _EDGE]
    for a, b in busy:
        a, b = max(a, t0), min(b, t1)
        if b > a:
            parts.append(sample_times(a, b, _FINE))
    return np.unique(np.clip(np.concatenate(parts), t0, t1))


def _along(curve, times: np.ndarray) -> np.ndarray:
    """A strength curve at each of `times`, the last of them read from just inside the stretch.

    A signal's value at the very moment of a step is the value after it. A
    stretch that ends exactly on a step must end with the value before it.
    """
    inside = times.copy()
    inside[-1] = max(times[0], times[-1] - _EDGE)
    return curve(inside)


# ------------------------------------------------------------------ carrier

class Carrier:
    """A wave of `cycles` to the line whose strength follows `signal`, upside down (`strength`).

    `signal` is any of the series' signal models (it needs `level` and
    `waveform_vertices`). Until told otherwise the carrier follows it for
    all time; `follow_from` makes it a plain, steady wave of strength `rest`
    before a set moment, and `following=False` leaves it plain until
    `follow_from` says when.
    """

    PER_CYCLE = 16            # points a cycle is drawn through

    def __init__(self, signal, cycles: float, rest: float = AT_BLANKING, following: bool = True):
        if not cycles > 0:
            raise ValueError(f"a carrier needs some waves to the line (got cycles={cycles!r})")
        if not 0 <= rest <= 1:
            raise ValueError(f"a carrier's resting strength is between 0 and 1 (got rest={rest!r})")
        self.signal, self.cycles, self.rest = signal, float(cycles), float(rest)
        self._at, self._over = -math.inf if following else math.inf, 1.0

    def follow_from(self, at: float, over: float) -> float:
        """Leave the carrier plain until `at`, then let the signal take hold of its strength over `over` line periods.

        Returns the moment it follows the signal fully.
        """
        if not over > 0:
            raise ValueError(f"taking hold must take some time (got over={over!r})")
        self._at, self._over = float(at), float(over)
        return self._at + self._over

    def depth(self, tau):
        """How far the signal has taken hold of the strength: 0 (a plain carrier) to 1."""
        return _eased(tau, self._at, self._over)

    def strength(self, tau):
        """The carrier's strength at `tau`: 1 in a sync pulse, 0.125 at white."""
        return self.rest + self.depth(tau) * (strength(self.signal.level(tau)) - self.rest)

    def wave(self, tau):
        """The carrier itself: it swings between plus and minus its strength, `cycles` times a line."""
        tau = np.asarray(tau, dtype=float)
        return self.strength(tau) * np.sin(2 * np.pi * self.cycles * tau)

    def recovered(self, tau):
        """The signal level a receiver reads back off the carrier's outline: the signal's own, once it is followed."""
        return level_of(self.strength(tau))

    def _busy(self) -> list:
        return [] if math.isinf(self._at) else [(self._at, self._at + self._over)]

    def outline_vertices(self, t0: float, t1: float):
        """(times, strengths) through which the carrier's outline from `t0` to `t1` is drawn exactly."""
        times = outline_times(self.signal.waveform_vertices(t0, t1)[0], t0, t1, self._busy())
        return times, _along(self.strength, times)

    def wave_vertices(self, t0: float, t1: float):
        """(times, values) through which the wave from `t0` to `t1` is drawn."""
        times = sample_times(t0, t1, 1.0 / (self.cycles * self.PER_CYCLE))
        return times, self.wave(times)


# --------------------------------------------------------- the channel table

CHANNEL_MHZ = 6.0             # the width of every channel
PICTURE_UP = 1.25             # the picture carrier, above the channel's lower edge
SOUND_ABOVE_PICTURE = 4.5     # the sound carrier, above the picture carrier
COLOR_ABOVE_PICTURE = ntsc.FSC_HZ / 1e6                # the color carrier, above the picture carrier: 3.579545
SOUND_SWING_MHZ = 0.025       # the most the sound nudges its carrier either way: 25 kHz
CHANNELS = range(2, 70)
_RUNS = ((2, 4, 54.0), (5, 6, 76.0), (7, 13, 174.0), (14, 69, 470.0))       # first channel, last, lower edge of the first


def channel_edges(channel: int) -> tuple[float, float]:
    """The lower and upper edge of a television channel, in megahertz."""
    for first, last, low in _RUNS:
        if channel in range(first, last + 1):
            edge = low + CHANNEL_MHZ * (channel - first)
            return edge, edge + CHANNEL_MHZ
    raise ValueError(f"there is no television channel {channel!r}: they run from 2 to 69")


def channel_at(mhz: float) -> int | None:
    """The channel whose slot holds this place on the dial, or None if it lies between them."""
    for first, last, low in _RUNS:
        number = first + math.floor((mhz - low) / CHANNEL_MHZ)
        if first <= number <= last:
            return number
    return None


def channel_centre(channel: int) -> float:
    low, high = channel_edges(channel)
    return (low + high) / 2


def picture_carrier(channel: int) -> float:
    return channel_edges(channel)[0] + PICTURE_UP


def color_carrier(channel: int) -> float:
    return picture_carrier(channel) + COLOR_ABOVE_PICTURE


def sound_carrier(channel: int) -> float:
    return picture_carrier(channel) + SOUND_ABOVE_PICTURE


def waves_per_line(channel: int) -> float:
    """How many waves a real picture carrier on this channel makes in one line of the picture."""
    return picture_carrier(channel) * 1e6 / ntsc.FH_HZ


def toy_cycles(channel: int, cycles: float, reference: int = 2) -> float:
    """Waves to the line for a toy carrier on `channel`, when the one on `reference` makes `cycles`.

    The toy carriers keep the proportions of the real ones: a channel
    further up the dial has a faster carrier, by the same factor.
    """
    if not cycles > 0:
        raise ValueError(f"a carrier needs some waves to the line (got cycles={cycles!r})")
    return cycles * picture_carrier(channel) / picture_carrier(reference)


# --------------------------------------------------------- stations, the air

class Station:
    """One broadcaster: a picture signal on a carrier of its own, in its own slot of the dial.

    A station that begins at `since` comes up to full power over `ramp` line
    periods; left alone it has always been on the air.
    """

    def __init__(self, channel: int, signal, cycles: float, since: float = -math.inf, ramp: float = 1.0):
        if not ramp > 0:
            raise ValueError(f"coming on the air must take some time (got ramp={ramp!r})")
        self.channel, self.signal = channel, signal
        self.low, self.high = channel_edges(channel)
        self.centre, self.picture = channel_centre(channel), picture_carrier(channel)
        self.carrier = Carrier(signal, cycles)
        self.since, self.ramp = float(since), float(ramp)

    def switch_on(self, at: float, ramp: float | None = None) -> float:
        """Put the station on the air from `at`, coming up over `ramp` line periods. Returns when it is at full power."""
        ramp = self.ramp if ramp is None else float(ramp)
        if not ramp > 0:
            raise ValueError(f"coming on the air must take some time (got ramp={ramp!r})")
        self.since, self.ramp = float(at), ramp
        return self.since + self.ramp

    def power(self, tau):
        """How much of the station is on the air: 0 before it begins, 1 once it is up."""
        return _eased(tau, self.since, self.ramp)

    def strength(self, tau):
        return self.power(tau) * self.carrier.strength(tau)

    def wave(self, tau):
        return self.power(tau) * self.carrier.wave(tau)

    def busy(self) -> list:
        """Stretches of time in which its power is changing."""
        return [] if math.isinf(self.since) else [(self.since, self.since + self.ramp)]


class Air:
    """What an antenna picks up: every station's wave at once."""

    def __init__(self, stations):
        self.stations = list(stations)
        if not self.stations:
            raise ValueError("the air needs at least one station in it")
        self.step = 1.0 / (max(st.carrier.cycles for st in self.stations) * Carrier.PER_CYCLE)

    def wave(self, tau):
        tau = np.asarray(tau, dtype=float)
        return sum(st.wave(tau) for st in self.stations)

    def wave_vertices(self, t0: float, t1: float):
        times = sample_times(t0, t1, self.step)
        return times, self.wave(times)


# -------------------------------------------------------------------- tuner

class Tuner:
    """A window one channel wide that can be slid along the dial. What lies inside it comes through.

    A station comes through in full when the window sits squarely on its
    slot and not at all when the window is half a slot or more away
    (`response`); the set takes it for a picture while more than half of it
    is coming through (`station`).
    """

    HALF = CHANNEL_MHZ / 2
    _LOOK = 1.0 / 64          # how finely `stretches` looks for a change of station, in line periods

    def __init__(self, stations, channel: int):
        self.stations = list(stations)
        slots = [st.channel for st in self.stations]
        if len(set(slots)) != len(slots):
            raise ValueError("two stations cannot share a slot")
        self._start = channel_centre(channel)
        self._moves: list[tuple[float, float, float, float]] = []      # start, end, centre before, centre after
        self.step = 1.0 / (max(st.carrier.cycles for st in self.stations) * Carrier.PER_CYCLE)

    # -- where the window is

    def tune(self, at: float, channel: int, over: float) -> float:
        """Slide the window to `channel`'s slot, starting at `at` and taking `over` line periods. Returns when it is there."""
        if not over > 0:
            raise ValueError(f"sliding the window must take some time (got over={over!r})")
        if self._moves and at < self._moves[-1][1]:
            raise ValueError(f"the window is still sliding until {self._moves[-1][1]:g} (got at={at!r})")
        before = self._moves[-1][3] if self._moves else self._start
        self._moves.append((float(at), float(at + over), before, channel_centre(channel)))
        return float(at + over)

    def centre(self, tau):
        """The middle of the window, in megahertz."""
        tau = np.asarray(tau, dtype=float)
        centre = np.full(tau.shape, self._start)
        for t0, t1, a, b in self._moves:
            centre = np.where(tau >= t0, a + (b - a) * _ease((tau - t0) / (t1 - t0)), centre)
        return centre

    def window(self, tau: float) -> tuple[float, float]:
        centre = float(self.centre(tau))
        return centre - self.HALF, centre + self.HALF

    def channel(self, tau: float) -> int | None:
        """The channel whose slot the window is (more than half) on, whether or not a station is there."""
        centre = float(self.centre(tau))
        number = channel_at(centre)
        return number if number is not None and abs(centre - channel_centre(number)) <= self.HALF / 2 else None

    # -- what comes through it

    def response(self, station: Station, tau):
        """How much of a station's slot is inside the window: 1 squarely on it, 0 from half a slot away."""
        return np.clip(1.0 - np.abs(self.centre(tau) - station.centre) / self.HALF, 0.0, 1.0)

    def _which(self, tau) -> np.ndarray:
        """For each moment, the index of the station that comes through as a picture, or -1."""
        tau = np.asarray(tau, dtype=float)
        got = np.stack([self.response(st, tau) * st.power(tau) for st in self.stations])
        best = np.argmax(got, axis=0)
        return np.where(np.take_along_axis(got, best[None], axis=0)[0] >= 0.5, best, -1)

    def station(self, tau: float) -> Station | None:
        """The station that comes through at `tau`, or None between slots and on an empty one."""
        index = int(self._which(tau))
        return None if index < 0 else self.stations[index]

    def strength(self, tau):
        """The strength of the carrier that comes through."""
        tau = np.asarray(tau, dtype=float)
        return sum(self.response(st, tau) * st.strength(tau) for st in self.stations)

    def wave(self, tau):
        """The wave that comes through: the tuned station's, or part of it while the window is sliding."""
        tau = np.asarray(tau, dtype=float)
        return sum(self.response(st, tau) * st.wave(tau) for st in self.stations)

    def wave_vertices(self, t0: float, t1: float):
        times = sample_times(t0, t1, self.step)
        return times, self.wave(times)

    def _busy(self) -> list:
        return [(t0, t1) for t0, t1, _, _ in self._moves] + [span for st in self.stations for span in st.busy()]

    def outline_vertices(self, t0: float, t1: float):
        """(times, strengths) through which the outline of what comes through is drawn."""
        knots = np.concatenate([st.signal.waveform_vertices(t0, t1)[0] for st in self.stations])
        times = outline_times(knots, t0, t1, self._busy())
        return times, _along(self.strength, times)

    def stretches(self, t0: float, t1: float) -> list[tuple[float, float, Station | None]]:
        """[(start, end, station or None)]: who comes through as a picture, stretch by stretch, from `t0` to `t1`."""
        times = sample_times(t0, t1, self._LOOK)
        who = self._which(times)
        out, start = [], float(t0)
        for i in np.flatnonzero(np.diff(who)):
            a, b = float(times[i]), float(times[i + 1])
            for _ in range(40):                                  # close in on the moment of the change
                middle = (a + b) / 2
                if int(self._which(middle)) == who[i]:
                    a = middle
                else:
                    b = middle
            out.append((start, b, None if who[i] < 0 else self.stations[who[i]]))
            start = b
        out.append((start, float(t1), None if who[-1] < 0 else self.stations[who[-1]]))
        return out


class Television:
    """A television fed through a tuner: it paints the picture of whichever station comes through.

    Its dot goes exactly where `raster`'s dot goes, and every station's
    signal must be that same scan (the toy's stations all keep one timing).
    With no station it gets nothing: blanking level, a dark screen. It
    answers everything the screen and the signal plot ask of a scan model.
    """

    def __init__(self, tuner: Tuner, raster):
        for st in tuner.stations:
            if getattr(st.signal, "period", None) != raster.period or getattr(st.signal, "rows", None) != raster.rows:
                raise ValueError(f"channel {st.channel}'s signal is not the scan this television makes")
        self.tuner, self.raster = tuner, raster
        self.rows, self.persistence, self.period = raster.rows, raster.persistence, raster.period

    def __getattr__(self, name):
        # Where the dot is, when it is on, the fields: the television's own scan, whatever is tuned.
        if name in ("tuner", "raster"):
            raise AttributeError(name)
        return getattr(self.raster, name)

    def _from_station(self, method: str, tau, nothing: float):
        tau = np.asarray(tau, dtype=float)
        which = self.tuner._which(tau)
        out = np.full(tau.shape, nothing)
        for i, st in enumerate(self.tuner.stations):
            mine = which == i
            if mine.any():
                out[mine] = getattr(st.signal, method)(tau[mine])
        return out

    def level(self, tau):
        """The picture signal the set has recovered, in IRE: the tuned station's, or blanking level with none."""
        return self._from_station("level", tau, ntsc.IRE_BLANK)

    def burst_amp(self, tau):
        return self._from_station("burst_amp", tau, 0.0)

    def station(self, tau: float) -> Station | None:
        return self.tuner.station(tau)

    def waveform_vertices(self, t0: float, t1: float):
        """Exact polyline of `level` over [t0, t1], as the signal models give it."""
        times, values = [], []
        for a, b, st in self.tuner.stretches(t0, t1):
            if b <= a:
                continue
            ts, vs = st.signal.waveform_vertices(a, b) if st else (np.array([a, b]), np.full(2, ntsc.IRE_BLANK))
            times.append(ts)
            values.append(vs)
        return np.concatenate(times), np.concatenate(values)

    def burst_spans(self, t0: float, t1: float) -> list[tuple[float, float]]:
        spans = []
        for a, b, st in self.tuner.stretches(t0, t1):
            if st is not None and b > a:
                spans += [(max(x, a), min(y, b)) for x, y in st.signal.burst_spans(a, b) if min(y, b) > max(x, a)]
        return spans

    def luma(self, tau):
        """Brightness being painted, 0..1: the recovered signal between black and white, or 0 with the dot switched off."""
        painted = (self.level(tau) - ntsc.IRE_BLACK) / (ntsc.IRE_WHITE - ntsc.IRE_BLACK)
        return np.where(self.raster.beam_on(tau), np.clip(painted, 0.0, 1.0), 0.0)

    def phosphor(self, tau: float, width: int, t_start: float = 0.0, exposure: float = 0.0):
        """Glow left on the screen at tau, as `ScanModel.phosphor`: each point as bright as the signal was when the dot passed."""
        return self.raster.phosphor(tau, width, t_start=t_start, exposure=exposure, painted=self.luma)


# ------------------------------------------------------------------- bands

@dataclass(frozen=True)
class Band:
    """A stretch of the slow-to-fast axis that something takes up.

    It is at full strength from `low` to `high` and dies away to nothing at
    `foot_low` and `foot_high`. Units are whatever the axis is in.
    """

    foot_low: float
    low: float
    high: float
    foot_high: float

    def __post_init__(self):
        if not self.foot_low <= self.low <= self.high <= self.foot_high:
            raise ValueError(f"a band's edges must be in order along the axis (got {self})")

    @classmethod
    def flat(cls, low: float, high: float) -> "Band":
        """A band with straight sides: a slot."""
        return cls(low, low, high, high)

    @property
    def width(self) -> float:
        """All the room it takes, foot to foot."""
        return self.foot_high - self.foot_low

    @property
    def centre(self) -> float:
        return (self.low + self.high) / 2

    def share(self, x: float) -> float:
        """How strong the band is at `x`: 1 on its flat top, 0 outside it."""
        if self.low <= x <= self.high:
            return 1.0
        if x < self.low:
            return max(0.0, (x - self.foot_low) / (self.low - self.foot_low)) if x > self.foot_low else 0.0
        return max(0.0, (self.foot_high - x) / (self.foot_high - self.high)) if x < self.foot_high else 0.0

    def moved(self, by: float) -> "Band":
        """The same shape, `by` further up the axis (down it, if negative)."""
        return Band(self.foot_low + by, self.low + by, self.high + by, self.foot_high + by)

    def blend(self, other: "Band", a: float) -> "Band":
        """Part-way from this band to `other`: 0 is this one, 1 is the other, edge by edge."""
        if a <= 0:
            return self
        if a >= 1:
            return other
        mix = lambda p, q: p + (q - p) * a                       # noqa: E731
        return Band(mix(self.foot_low, other.foot_low), mix(self.low, other.low), mix(self.high, other.high),
                    mix(self.foot_high, other.foot_high))

    def corners(self) -> list[tuple[float, float]]:
        """Its outline as (place, share) corners, low end first."""
        return [(self.foot_low, 0.0), (self.low, 1.0), (self.high, 1.0), (self.foot_high, 0.0)]


class Morph:
    """A band that changes its shape or its place at set times. `morph(tau)` is the band at that moment.

    `change` eases it into another band; `move` slides it along the axis as
    it is. Changes are given in time order and each must end before the
    next begins.
    """

    def __init__(self, band: Band):
        self.first = band
        self._steps: list[tuple[float, float, Band, Band]] = []       # start, end, band before, band after

    @property
    def final(self) -> Band:
        """The band once every change is over."""
        return self._steps[-1][3] if self._steps else self.first

    def change(self, at: float, to: Band, over: float) -> float:
        """Ease into the band `to`, starting at `at` and taking `over`. Returns when it is done."""
        if not over > 0:
            raise ValueError(f"a change must take some time (got over={over!r})")
        if self._steps and at < self._steps[-1][1]:
            raise ValueError(f"the last change is not over until {self._steps[-1][1]:g} (got at={at!r})")
        self._steps.append((float(at), float(at + over), self.final, to))
        return float(at + over)

    def move(self, at: float, by: float, over: float) -> float:
        """Slide the band `by` along the axis without changing its shape. Returns when it has arrived."""
        return self.change(at, self.final.moved(by), over)

    def __call__(self, tau: float) -> Band:
        band = self.first
        for t0, t1, before, after in self._steps:
            if tau < t0:
                break
            band = before.blend(after, float(_ease((tau - t0) / (t1 - t0))))
        return band

    def offset(self, tau: float) -> float:
        """How far the band's middle is from where it started."""
        return self(tau).centre - self.first.centre


# The inside of one channel, in megahertz above its lower edge.
CARRIERS_UP = {"picture": PICTURE_UP, "color": PICTURE_UP + COLOR_ABOVE_PICTURE, "sound": PICTURE_UP + SOUND_ABOVE_PICTURE}
LOWER_FULL, LOWER_GONE = 0.75, 1.25        # the lower side of the picture: still whole this far below its carrier, gone by here
UPPER_FULL, UPPER_GONE = 4.2, 4.5          # the upper side: whole to here above the carrier, gone by here
COLOR_FULL = 0.5                           # the color signal is whole this far either side of its carrier
COLOR_LOW_GONE = 1.3                       # and reaches this far below it


def channel_bands() -> dict[str, Band]:
    """The bands inside a channel, in megahertz above its lower edge.

    "picture" is what is sent: all of the upper side and a stub of the lower.
    "both sides" is what the picture would take if neither side were cut.
    "color" is the color signal, inside the upper part of the picture's band.
    """
    p, c = CARRIERS_UP["picture"], CARRIERS_UP["color"]
    return {
        "picture": Band(p - LOWER_GONE, p - LOWER_FULL, p + UPPER_FULL, p + UPPER_GONE),
        "both sides": Band(p - UPPER_GONE, p - UPPER_FULL, p + UPPER_FULL, p + UPPER_GONE),
        "color": Band(c - COLOR_LOW_GONE, c - COLOR_FULL, c + COLOR_FULL, p + UPPER_FULL),
    }


# -------------------------------------------------------------------- sound

class Sound:
    """A toy sound: a slow wave between -1 and 1, two tones that drift against each other so it never looks stuck."""

    TONES = ((0.6, 1.0, 0.0), (0.4, 2.7, 1.0))       # share, how many times faster than the first, where it starts
    PER_CYCLE = 24

    def __init__(self, period: float = 3.0):
        if not period > 0:
            raise ValueError(f"a sound's slowest tone needs a period (got period={period!r})")
        self.period = float(period)
        self.step = self.period / (max(rate for _, rate, _ in self.TONES) * self.PER_CYCLE)

    def wave(self, tau):
        tau = np.asarray(tau, dtype=float)
        return sum(share * np.sin(2 * np.pi * rate * tau / self.period + phase) for share, rate, phase in self.TONES)

    def wave_vertices(self, t0: float, t1: float):
        times = sample_times(t0, t1, self.step)
        return times, self.wave(times)


class Sway:
    """How far a sound nudges its carrier along the dial: `amount` megahertz at the most, faster and slower.

    The carrier's strength never changes; only its place does.
    """

    def __init__(self, sound: Sound, amount: float):
        if not amount >= 0:
            raise ValueError(f"the nudge cannot be less than nothing (got amount={amount!r})")
        self.sound, self.amount = sound, float(amount)

    def __call__(self, tau):
        return self.amount * self.sound.wave(tau)


class Heard:
    """A station's sound as the set gives it out: the sound, as far as its station is coming through the tuner."""

    def __init__(self, sound: Sound, tuner: Tuner):
        self.sound, self.tuner, self.step = sound, tuner, sound.step

    def volume(self, tau):
        """0 with no station in the window, 1 with one squarely in it."""
        tau = np.asarray(tau, dtype=float)
        return np.clip(sum(self.tuner.response(st, tau) * st.power(tau) for st in self.tuner.stations), 0.0, 1.0)

    def wave(self, tau):
        return self.volume(tau) * self.sound.wave(tau)

    def wave_vertices(self, t0: float, t1: float):
        times = sample_times(t0, t1, self.step)
        return times, self.wave(times)


# ----------------------------------------------------------- the toy town

class PlainRaster(MiniRaster):
    """The series' miniature picture with the colorburst left out of its signal.

    A toy carrier makes a few dozen waves in a line; the burst is faster
    than that, so a toy carrier could not carry it. The signals of this
    appendix therefore go without.
    """

    def __init__(self, lines: int = 9, picture=RAMP, afterglow: float = 0.03):
        super().__init__(lines, picture=picture, afterglow=afterglow)
        self._bursts = np.zeros((0, 2))


RECORDER_CHANNEL = 3          # the slot a video recorder sends its picture on: empty in the toy town
TOWN = ((2, RAMP), (4, STEPS), (5, TWIN))            # channel and picture of each of the town's stations


def town(lines: int, cycles: float) -> list[Station]:
    """The toy town's three stations. Channel 2's carrier makes `cycles` waves in a line; the others are faster in proportion."""
    return [Station(channel, PlainRaster(lines, picture=picture), toy_cycles(channel, cycles)) for channel, picture in TOWN]


def recorder(lines: int, cycles: float, since: float, ramp: float = 2.0) -> Station:
    """A video recorder: a tiny station of its own on channel 3, switched on at `since`, sending the tape chapters' picture."""
    return Station(RECORDER_CHANNEL, PlainRaster(lines, picture=POST), toy_cycles(RECORDER_CHANNEL, cycles), since=since,
                   ramp=ramp)
