"""S-Video in the miniature: the two signals a color picture starts as, the adding of them for one wire, and leaving them apart.

Appendix B1's signal (`avlib/color.py`) is a brightness with a ripple on top.
That sum is what travels on one wire. Before the sum there are two signals:

    brightness    part 1's signal: sync pulses, blanking and how bright (the plug's "Y")
    color         the ripple, with the burst that times it, and nothing else (the plug's "C")

S-Video is a cable with a wire for each, so the sum is never made and the
television has nothing to take apart. What the standard says the two wires
carry is exactly this pair: "a Y-signal, consisting of luminance + blanking
+ sync, and a C-signal, the same as the modulated chrominance signal of the
composite video signal" (IEC 60933-5:1992, abstract).

    Pair       the two signals, and their sum, with the viewer's names
    Mix        the adding as something that can be watched: apart, sliding together, added
    Feed       what a television is being handed, which can change at a set moment
    Rewired    a picture that went down one wire first, and was only then put on two

Everything is a pure function of the one clock, in line periods, and levels
are in IRE units, as in `avlib/color.py`. What each television paints is one
of that module's `Separator`s: `SimpleSeparator` for one wire and the simple
way, `TwoWires` for two.
"""

from __future__ import annotations

import math

import numpy as np

from . import ntsc
from .color import ColorSignal, Separator

IRE_PER_VOLT = 140.0          # "140 IRE units = 1.0 V p-p": SMPTE 170M-2004, p.19


def volts(ire):
    """A size in IRE units as a voltage."""
    return ire / IRE_PER_VOLT


# The sizes a maker gives for the two signals at the plug (Sony PVM-14L4 operating instructions, 2001, p.25):
# Y "1 Vp-p, sync negative", C "286 mVp-p (NTSC) ... burst". They are the sizes the signal already has.
BRIGHTNESS_VOLTS = volts(ntsc.IRE_WHITE - ntsc.IRE_SYNC)      # from the tip of a sync pulse to white: 1
BURST_VOLTS = volts(2 * ntsc.IRE_BURST_PEAK)                  # the burst, trough to crest: 0.2857


def _smoothstep(s):
    s = np.clip(s, 0.0, 1.0)
    return s * s * (3.0 - 2.0 * s)


class Pair:
    """The two signals a color picture starts as, before anything is added: `brightness` and `color`.

    `one_wire` is their sum, the signal of parts 1 to 3 and appendix B1. The
    three `..._vertices(t0, t1)` give each as a polyline, (times, values),
    for a plot; `vertices` gives the two through one list of moments, so that
    drawn added together they are the one-wire signal's own polyline.
    """

    def __init__(self, signal: ColorSignal):
        self.signal = signal

    def brightness(self, tau):
        """The brightness signal, in IRE: sync, blanking and picture, with no ripple."""
        return self.signal.level(tau)

    def color(self, tau):
        """The color signal, in IRE about zero: the burst and the ripple, with no sync."""
        return self.signal.wave(tau)

    def one_wire(self, tau):
        """The two added together: what one wire carries."""
        return self.signal.composite(tau)

    def vertices(self, t0: float, t1: float):
        """(times, brightness, color) at the moments the one-wire signal is drawn through over [t0, t1].

        Exact at every step: a moment given twice has the values just before
        it and just after it.
        """
        times, whole = self.signal.vertices(t0, t1)
        if times.size == 0:
            return times, whole, whole.copy()
        side = np.zeros(times.size)                           # which side of its moment each point stands for
        side[1:][np.diff(times) == 0] = 1.0                   # the second of a pair: just after
        side[:-1][np.diff(times) == 0] = -1.0                 # the first of a pair: just before
        side[0], side[-1] = 1.0, -1.0                         # and the two ends look inward
        bright = self.signal.level(times + side * self.signal.EPS)
        return times, bright, whole - bright

    def brightness_vertices(self, t0: float, t1: float):
        """The exact polyline of the brightness signal over [t0, t1]."""
        return self.signal.level_vertices(t0, t1)

    def color_vertices(self, t0: float, t1: float):
        """A polyline of the color signal over [t0, t1]."""
        times, _, part = self.vertices(t0, t1)
        return times, part

    def one_wire_vertices(self, t0: float, t1: float):
        """A polyline of the one-wire signal over [t0, t1]."""
        return self.signal.vertices(t0, t1)


class Mix:
    """The adding of the two signals, as something that can be watched.

    `amount(tau)` runs from 0, the two apart, to 1, the two added, easing
    over the time given to `join`. `partly` is the color signal with that
    share of the brightness under it: the color alone at 0, and exactly the
    one-wire signal at 1. Nothing real is ever half added; the amounts in
    between are there so that the eye can follow one becoming the other.
    """

    def __init__(self, pair: Pair, joined: bool = False):
        self.pair = pair
        self.at, self.over = (-math.inf, 1.0) if joined else (math.inf, 1.0)

    def join(self, at: float, over: float) -> None:
        """Apart until `at`; added `over` line periods later."""
        if not over > 0:
            raise ValueError(f"the two must be added over some time: over must be greater than zero (got {over!r})")
        self.at, self.over = float(at), float(over)

    @property
    def done(self) -> float:
        """The moment from which the two are added."""
        return self.at + self.over

    def amount(self, tau):
        """How far the adding has got: 0 apart, 1 added."""
        tau = np.asarray(tau, dtype=float)
        if math.isinf(self.at):
            return np.full(tau.shape, 1.0 if self.at < 0 else 0.0)
        return _smoothstep((tau - self.at) / self.over)

    def partly(self, tau, amount=None):
        """The color signal with a share of the brightness under it; the share is `amount`, or the amount at that moment."""
        amount = self.amount(tau) if amount is None else amount
        return amount * self.pair.brightness(tau) + self.pair.color(tau)

    def vertices(self, t0: float, t1: float, amount: float):
        """A polyline of `partly` over [t0, t1] at one amount: (times, values)."""
        times, bright, part = self.pair.vertices(t0, t1)
        return times, part + amount * bright


class Rewired(Separator):
    """A picture that went down one wire first: taken apart by `first`, and only then put on two wires.

    Whatever `first` took for brightness is what the brightness wire now
    carries, and whatever it took for color is on the color wire. The
    television at the far end has nothing to pull apart, and paints exactly
    what `first` would have painted: two wires cannot undo an adding that
    has already happened.
    """

    def __init__(self, first: Separator):
        if not isinstance(first, Separator):
            raise TypeError(f"Rewired needs a way of taking a signal apart, to send its two parts on (got {first!r})")
        self.first = first
        super().__init__(first.signal)

    def _split(self, composite, level, wave):
        return self.first.brightness(self.times), self.first.color_part(self.times)


class Feed:
    """What a television is being handed, as a function of the clock: one way until a set moment, another from it.

    A way is a `Separator`: how the television comes by its brightness and
    its color. Every way of one feed is a way with the same signal, so the
    dot is where it was whichever is in use; only what it paints differs.
    `name_at(tau)` is the name the way in use was given, for a lamp.
    """

    def __init__(self, first: Separator, name: str = ""):
        self.signal = first.signal
        self._ways, self._names = [first], [name]
        self._from = np.zeros(0)              # when each later way takes over

    def change(self, at: float, way: Separator, name: str = "") -> None:
        """From `at` on the television is handed `way`. Changes are added in time order, so the past never changes."""
        if way.signal is not self.signal:
            raise ValueError("every way a feed changes to must be a way with the same signal")
        if self._from.size and at <= self._from[-1]:
            raise ValueError(f"a change must come after the last one, at {self._from[-1]:g} (got {at!r})")
        self._ways.append(way)
        self._names.append(name)
        self._from = np.append(self._from, float(at))

    @property
    def changes(self) -> tuple:
        """The moments at which the feed changes."""
        return tuple(float(at) for at in self._from)

    def _which(self, tau):
        return np.searchsorted(self._from, tau, side="right")

    def way_at(self, tau: float) -> Separator:
        """The way in use at one moment."""
        return self._ways[int(self._which(tau))]

    def name_at(self, tau: float) -> str:
        """The name of the way in use at one moment."""
        return self._names[int(self._which(tau))]

    def _each(self, method: str, tau):
        tau = np.asarray(tau, dtype=float)
        which = self._which(tau)
        if tau.ndim == 0:
            return getattr(self._ways[int(which)], method)(tau)
        out = None
        for i, way in enumerate(self._ways):
            mine = which == i
            if mine.any():
                values = getattr(way, method)(tau[mine])
                if out is None:
                    out = np.zeros(tau.shape + values.shape[1:])
                out[mine] = values
        return np.zeros(tau.shape) if out is None else out

    def rgb(self, tau):
        """What the television paints, (..., 3); black while the dot is off."""
        tau = np.asarray(tau, dtype=float)
        if tau.size == 0:
            return np.zeros(tau.shape + (3,))                 # no moments asked for: no colors, but still colors
        return self._each("rgb", tau)

    def brightness(self, tau):
        """What the television has for brightness, in IRE."""
        return self._each("brightness", tau)

    def color_part(self, tau):
        """What the television has for color: a ripple about zero, in IRE."""
        return self._each("color_part", tau)

    def vertices(self, part: str, t0: float, t1: float):
        """A polyline of one of the two parts over [t0, t1]: (times, values). `part` is "brightness" or "color"."""
        if part not in ("brightness", "color"):
            raise ValueError(f"part must be brightness or color (got {part!r})")
        bounds = [-np.inf, *self._from, np.inf]
        pieces = [way.vertices(part, max(a, t0), min(b, t1))
                  for way, a, b in zip(self._ways, bounds[:-1], bounds[1:]) if min(b, t1) > max(a, t0)]
        if not pieces:
            return np.zeros(0), np.zeros(0)
        return np.concatenate([p[0] for p in pieces]), np.concatenate([p[1] for p in pieces])


def damage(way, tau):
    """How far what a television paints is from the picture that was sent: the largest of the three colors' errors, 0 to 1."""
    tau = np.asarray(tau, dtype=float)
    return np.abs(way.rgb(tau) - way.signal.rgb(tau)).max(axis=-1)
