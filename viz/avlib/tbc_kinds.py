"""Kinds of time base corrector as models: what part 3's store cannot do, and three ways round it.

Part 3's corrector (`avlib/tbc.py`) is a store between a tape machine and a
steady beat. It copes with a tape that slips and catches up. It cannot cope
with a tape that keeps losing time: any store that is not endless runs dry,
and stays dry. The three models here are the three ways out, and so the
three kinds of corrector the appendix sorts by how much they store:

    Machine       a tape machine that drifts, and that can be steered: given
                  the corrector's beat, it makes up what it lost and holds
                  its own average speed to it. A few lines of store are then
                  enough (the studio time base corrector).
    PictureStore  a store of a whole picture for a source nobody can steer.
                  When nothing new is ready it sends the last whole picture
                  again; when too much is, it leaves one out (the frame
                  synchronizer).
    Capture       the whole signal recorded as it came, and corrected
                  afterwards by a program that can look as far ahead as it
                  likes (software). `Program` is the order it works in.

Like everything else in the series each is a pure function of the one clock,
`tau`, in line periods; recorded time is `sigma`.
"""

from __future__ import annotations

import math

import numpy as np

from .tape import Deck


class Machine(Deck):
    """A tape machine that can run slow for good, and be steered back onto the beat.

    The clock is the corrector's beat. `Deck`'s own faults all end with the
    machine back in step by itself; these two are a machine left to run at
    its own speed (`drift`) and one told what speed to keep (`steer`).
    """

    MOST = 1.5                   # the fastest (and 1/MOST the slowest) a machine may be asked to run while it is steered

    def drift(self, start: float, slow: float, ramp: float = 1.0) -> None:
        """From `start` the machine runs `slow` of its proper speed too slow (0.2: a fifth slow), and stays so.

        Drum and tape slow together, as the machine's own control makes
        them, so the head stays on its stripe and only the timing suffers.
        A negative `slow` is a machine that runs fast.
        """
        if not (-1.0 < slow < 1.0) or slow == 0:
            raise ValueError(f"slow must be a share of the machine's speed, between -1 and 1 and not 0 (got {slow!r})")
        self._both(start, start + ramp, 1.0 - slow)

    def behind(self, tau):
        """How far behind the beat the machine has fallen, in lines, leaving out its wobble. Negative: it has run ahead.

        (Not called `lost`: that is `Deck`'s word for tape that cannot be read.)
        """
        tau = np.asarray(tau, dtype=float)
        return tau + self.lead - self.drum.total(tau)

    def dry_from(self, hold: float, wobble: float = 0.0) -> float:
        """The moment from which a store with `hold` lines in hand is dry, and stays dry, because of the drift.

        `wobble` is added to what has to be lost first: with the size of the
        everyday wobble it gives the moment from which the store is dry
        whatever the wobble is doing, and with minus that size the moment
        before which it cannot be.
        """
        end = self.drum.end
        speed = float(self.drum.at(end))
        if not speed < 1.0:
            raise ValueError(f"the machine is not losing time: it settles at {speed:g} of full speed")
        need = hold + wobble
        at_end = float(self.behind(end))
        if at_end <= need:
            return end + (need - at_end) / (1.0 - speed)
        lo, hi = 0.0, end                       # it had lost that much while its speed was still changing
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if float(self.behind(mid)) < need else (lo, mid)
        return (lo + hi) / 2

    def steer(self, start: float, over: float | None = None, ramp: float = 1.0, gain: float | None = None) -> float:
        """From `start` the machine is held to the beat: `over` line periods later it is back in step, at full speed.

        It runs fast for exactly as long as it takes to make up what it had
        lost (or slow, if it had run ahead), so a store that was half full
        before the drift is half full again. Give `over`, how long it is to
        take, or `gain`, how much faster than full speed it is to run
        meanwhile (0.2: a fifth fast). Returns when it is over.
        """
        behind, speed = float(self.behind(start)), float(self.drum.at(start))
        owed = behind + ramp * (1.0 - speed) / 2                        # what it loses while turning round is made up too
        if (over is None) == (gain is None):
            raise ValueError("give either over, how long the steering takes, or gain, how fast the machine runs meanwhile")
        if over is None:
            if not owed / gain > 0:
                raise ValueError(f"a machine {behind:g} lines behind does not catch up by running {1 + gain:g} times full speed")
            over = ramp + owed / gain
        if not over > 2 * ramp:
            raise ValueError(f"steering takes longer than its two ramps of {ramp:g} line periods (got over={over!r})")
        gain = owed / (over - ramp)
        if not 1.0 / self.MOST <= 1.0 + gain <= self.MOST:
            raise ValueError(f"making up {behind:g} lines within {over:g} line periods would take {1 + gain:.3g} times full speed")
        self._both(start, start + ramp, 1.0 + gain)
        self._both(start + over - ramp, start + over, 1.0)
        return float(start + over)


class PictureStore:
    """A store of whole pictures between a source nobody can steer and the beat: a frame synchronizer.

    The beat is cut into slots one picture long; picture k of the beat goes
    out from `k * picture` to `(k + 1) * picture`. In each slot the store
    sends the newest picture off the tape that is good and can be sent
    whole: every line of it will have arrived before its turn comes. So
    every line leaves on the beat, whatever the tape does. A tape that runs
    slow has, now and then, nothing new ready, and the picture before goes
    out a second time. A tape that runs fast has a picture left out. A
    signal that stops (`lose`) leaves the last good picture going out again
    and again.

    It answers what `SteadyTV` asks of a deck (`tape_time`, `lag`), so a
    television can be fed from it.
    """

    GUARD = 0.02                 # lines: a picture is not sent if any line of it would arrive this close to its turn
    LOOKS = 32                   # looks per line at how late a picture is running

    def __init__(self, deck, picture: float, room: float | None = None):
        if not picture > 0:
            raise ValueError(f"a picture store needs a picture of some lines (got picture={picture!r})")
        if picture != round(picture):
            raise ValueError(f"a picture is a whole number of lines of the beat (got picture={picture!r})")
        room = 1.5 * picture if room is None else room
        if room < picture:
            raise ValueError(f"the store needs room for a whole picture, {picture:g} lines (got room={room!r})")
        self.deck, self.picture, self.room = deck, float(picture), float(room)
        self.field_len = deck.field_len
        self._gaps: list[tuple[float, float]] = []       # stretches of playback time in which no signal arrives
        self._sent: dict[int, int] = {}
        self._worst: dict[int, float] = {}
        self._along = np.linspace(0.0, self.picture, int(self.picture * self.LOOKS) + 1)

    def lose(self, start: float, end: float) -> None:
        """No signal arrives from `start` to `end`: a picture that was coming in during any of it is spoiled."""
        if self._gaps and start < self._gaps[-1][1] or not end > start:
            raise ValueError(f"a gap must come after the last one (got {start!r} to {end!r})")
        self._gaps.append((float(start), float(end)))
        self.forget()

    def forget(self) -> None:
        """Work everything out afresh: call this when the machine has been given a new change of speed.

        What goes out when is a pure function of the clock, but it is kept
        once worked out; a change to the machine makes what was kept for
        later moments wrong.
        """
        self._sent.clear()
        self._worst.clear()

    @property
    def gaps(self) -> list[tuple[float, float]]:
        """The stretches of playback time in which no signal arrived, in order."""
        return list(self._gaps)

    # -- picture by picture

    def span(self, j: int) -> tuple[float, float]:
        """When picture `j` comes off the tape: its first line begins to arrive, its last has arrived."""
        first, last = self.deck.time_of(np.array([j, j + 1]) * self.picture)
        return float(first), float(last)

    def good(self, j: int) -> bool:
        """True if all of picture `j` arrived: no gap in the signal cut into it."""
        first, last = self.span(j)
        return not any(first < end and last > start for start, end in self._gaps)

    def worst(self, j: int) -> float:
        """The most any moment of picture `j` is behind its own place on the beat, in line periods."""
        if j not in self._worst:
            sigma = j * self.picture + self._along
            self._worst[j] = float(np.max(self.deck.time_of(sigma) - sigma))
        return self._worst[j]

    def can_send(self, j: int, k: int) -> bool:
        """True if picture `j` can go out whole in slot `k`: none of it is asked for before it has arrived."""
        return self.worst(j) + self.GUARD <= (k - j) * self.picture

    def sent(self, k: int) -> int:
        """Which picture off the tape goes out in slot `k`: the newest good one that can be sent whole."""
        k = int(k)
        if k not in self._sent:
            j = math.floor(float(self.deck.tape_time((k + 1) * self.picture)) / self.picture) - 1
            for _ in range(100_000):
                if self.can_send(j, k) and self.good(j):
                    break
                j -= 1
            else:
                raise ValueError(f"no picture can be sent in slot {k}: nothing good has arrived")
            self._sent[k] = j
        return self._sent[k]

    def again(self, k: int) -> bool:
        """True if slot `k` sends the picture the slot before it sent."""
        return self.sent(k) == self.sent(k - 1)

    def skipped(self, k: int) -> int:
        """How many pictures off the tape were left out between the slot before and slot `k`."""
        return max(0, self.sent(k) - self.sent(k - 1) - 1)

    def repeats(self, t0: float, t1: float) -> list[int]:
        """The slots beginning from `t0` up to (not at) `t1` that send a picture again."""
        return [k for k in range(math.ceil(t0 / self.picture), math.ceil(t1 / self.picture)) if self.again(k)]

    def next_repeat(self, after: float, within: int = 10_000) -> int:
        """The first slot beginning at or after the time `after` that sends a picture again."""
        first = math.ceil(after / self.picture)
        for k in range(first, first + within):
            if self.again(k):
                return k
        raise ValueError(f"no picture is sent twice in the {within} pictures after {after:g}")

    # -- moment by moment

    def slot(self, tau):
        """Which slot of the beat the time `tau` falls in."""
        return np.floor(np.asarray(tau, dtype=float) / self.picture).astype(int)

    def tape_time(self, tau):
        """The recorded moment going out at `tau`: the same place in the picture as the beat is at, of the picture being sent."""
        tau = np.asarray(tau, dtype=float)
        k = self.slot(tau)
        back = np.zeros(tau.shape)
        for slot in np.unique(k):
            back = np.where(k == slot, (int(slot) - self.sent(int(slot))) * self.picture, back)
        return tau - back

    def lag(self, tau):
        """How far behind the beat's own count the signal going out is: always a whole number of pictures."""
        return np.asarray(tau, dtype=float) - self.tape_time(tau)

    def written(self, tau):
        """The newest recorded moment in the store at `tau`: whatever last came off the tape."""
        tau = np.asarray(tau, dtype=float)
        out = np.asarray(self.deck.tape_time(tau), dtype=float)
        for start, end in self._gaps:
            out = np.where((tau >= start) & (tau < end), float(self.deck.tape_time(start)), out)
        return out

    def waiting(self, tau):
        """How much the store is holding, in lines: how far the signal going out is behind the signal coming in.

        The store has room for no more than `room` lines. When the signal
        coming in gets further ahead than that (it does after a gap, until
        a whole good picture has arrived to be sent), the oldest pictures
        in the store have been written over: whole pictures are taken off
        until what is left fits.
        """
        behind = self.written(tau) - self.tape_time(tau)
        return behind - self.picture * np.ceil(np.maximum(behind - self.room, 0.0) / self.picture)


class Capture:
    """The signal recorded off the tape as it came, and an even grid a program lays over it afterwards.

    The recording is laid out against the time it was made, `c`: recorded
    moment `sigma` is at `deck.time_of(sigma)` in it, so its lines are as
    long and as uneven as they arrived. The grid is counted in lines, `g`:
    grid point k is where line k is to start, and every line gets the same
    length. To fill the grid the program first finds where every line
    starts in the recording (`starts`), then reads the recording along a
    smooth curve through those places (`read_from`). So each line's start
    lands exactly on its grid point, and what lies between two starts is
    squeezed or stretched to fit between two grid points. The curve at any
    line runs through the start before it and the two after it: the
    program can look ahead because the whole recording is already there.

    It answers what `OffTape` asks of a deck, with the grid in place of
    time, so the redrawn signal can be plotted like any other.
    """

    def __init__(self, deck):
        self.deck = deck
        self.field_len = deck.field_len
        self._starts: dict[int, float] = {}

    def _table(self, lo: int, hi: int) -> np.ndarray:
        """Where lines `lo` to `hi` start in the recording."""
        missing = [k for k in range(lo, hi + 1) if k not in self._starts]
        if missing:
            self._starts.update(zip(missing, (float(t) for t in self.deck.time_of(np.array(missing, dtype=float)))))
        return np.array([self._starts[k] for k in range(lo, hi + 1)])

    def starts(self, k):
        """Where line `k` starts in the recording: where the program finds its sync pulse."""
        k = np.asarray(k).astype(int)
        lo = int(k.min())
        return self._table(lo, int(k.max()))[k - lo]

    def read_from(self, g):
        """Where in the recording the program reads what it puts at grid position `g`."""
        g = np.asarray(g, dtype=float)
        k = np.floor(g).astype(int)
        u = g - k
        lo = int(k.min()) - 1
        table = self._table(lo, int(k.max()) + 2)
        p0, p1, p2, p3 = (table[k - lo + step] for step in (-1, 0, 1, 2))
        # A smooth curve through the four starts (Catmull-Rom): at u = 0 it is at p1, at u = 1 at p2.
        return p1 + 0.5 * u * ((p2 - p0) + u * ((2 * p0 - 5 * p1 + 4 * p2 - p3) + u * (3 * (p1 - p2) + p3 - p0)))

    def tape_time(self, g):
        """The recorded moment that ends up at grid position `g`."""
        return self.deck.tape_time(self.read_from(g))

    def off(self, g):
        """How far what is at grid position `g` is from where it belongs, in lines: nothing at each line's start."""
        return self.tape_time(g) - np.asarray(g, dtype=float)

    def lag(self, g):
        return -self.off(g)

    def grid_of(self, c):
        """The grid position that is filled from the place `c` in the recording: the inverse of `read_from`."""
        c = np.asarray(c, dtype=float)
        lo = int(np.floor(np.min(self.deck.tape_time(c)))) - 2
        hi = int(np.ceil(np.max(self.deck.tape_time(c)))) + 2
        table = self._table(lo, hi)
        k = np.clip(np.searchsorted(table, c, side="right") - 1, 0, len(table) - 2) + lo     # the line `c` lies in
        low, high = np.zeros(c.shape), np.ones(c.shape)
        for _ in range(48):                                 # the curve climbs all the way: halve the search each time
            mid = (low + high) / 2
            below = self.read_from(k + mid) < c
            low, high = np.where(below, mid, low), np.where(below, high, mid)
        return k + (low + high) / 2

    def time_of(self, sigma, slip: float = 0.0):
        """The grid position at which recorded moment `sigma` ends up."""
        return self.grid_of(self.deck.time_of(np.asarray(sigma, dtype=float)))

    # -- for drawing

    def stretches(self, g0: float, g1: float):
        """[(start, end, recorded moment at start, at end, recorded moment -> grid position)]: one unbroken stretch."""
        return [(float(g0), float(g1), float(self.tape_time(g0)), float(self.tape_time(g1)), self.time_of)]

    def quality(self, g):
        return np.ones(np.shape(g))

    def noise_spans(self, g0: float, g1: float) -> list:
        return []


class Program:
    """The order the program works in, as a function of the clock.

    It takes the recording a stretch of `lines` lines at a time. For the
    first `scan` line periods of the clock it finds the sync pulses of the
    stretch: a mark crosses the `width` line periods of recording on show,
    which begin `before` line periods ahead of the stretch's first line.
    Then it redraws the lines, one each line period of the clock.

    Unless told otherwise it has always been at work. `start` gives it a
    moment to begin: until then the recording is still being made, and the
    stretch on show is the newest, sliding by as the signal arrives.
    """

    def __init__(self, capture: Capture, lines: int = 4, scan: float = 1.0, width: float | None = None,
                 before: float = 0.0):
        speed = float(capture.deck.drum.at(capture.deck.drum.end))
        width = lines / speed + before + 0.5 if width is None else width
        if not width > lines / speed + before:
            raise ValueError(f"{width:g} line periods of recording is too narrow a stretch to hold {lines} lines "
                             f"that came off the tape at {speed:g} of full speed")
        self.capture, self.lines, self.scan, self.width = capture, int(lines), float(scan), float(width)
        self.before = float(before)
        self.period = self.scan + self.lines
        self.begins, self.first_scan = -math.inf, self.scan

    def start(self, begins: float, first_scan: float | None = None) -> None:
        """The program starts work at `begins`; until then the recording is still being made.

        The stretch on show before `begins` is the newest: it slides by at
        the signal's own speed, and comes to rest, at `begins`, as the first
        stretch the program takes. Over that one it spends `first_scan`
        line periods finding the sync pulses (default: no longer than over
        any other), so the search can be followed.
        """
        first_scan = self.scan if first_scan is None else float(first_scan)
        if not first_scan > 0:
            raise ValueError(f"first_scan must be some line periods of the clock (got {first_scan!r})")
        self.begins, self.first_scan = float(begins), first_scan

    def _turn(self, tau: float) -> tuple[int, float, float]:
        """(first line of the stretch in hand at `tau`, line periods into its turn, how long finding its pulses takes)."""
        if math.isinf(self.begins):
            turn = math.floor(tau / self.period)
            return self.lines * turn, tau - self.period * turn, self.scan
        first = self.lines * math.floor(self.begins / self.period + 1e-9)
        into, long = tau - self.begins, self.first_scan + self.lines
        if into < long:
            return first, max(into, 0.0), self.first_scan
        turn = math.floor((into - long) / self.period)
        return first + self.lines * (turn + 1), into - long - self.period * turn, self.scan

    def first_line(self, tau: float) -> int:
        """The first line of the stretch being worked on at `tau` (before the program starts: of the first it will take)."""
        return self._turn(tau)[0]

    def step(self, tau: float) -> str:
        """What is going on: "record" (the program has not started), "find" (the sync pulses) or "redraw" (the lines)."""
        if tau < self.begins:
            return "record"
        _, into, scan = self._turn(tau)
        return "find" if into < scan else "redraw"

    def redraws_from(self, tau: float) -> float:
        """When the redrawing of the stretch in hand at `tau` begins (or began)."""
        _, into, scan = self._turn(tau)
        return max(tau, self.begins) - into + scan

    def grid(self, tau: float) -> float:
        """The grid position being filled in at `tau`."""
        first, into, scan = self._turn(tau)
        return first + float(np.clip(into - scan, 0.0, self.lines))

    def window(self, tau: float) -> tuple[float, float]:
        """The stretch of the recording on show: it begins `before` ahead of where the stretch's first line starts.

        Before the program starts it is the stretch that has just arrived.
        """
        start = float(self.capture.starts(self.first_line(tau))) - self.before - max(self.begins - tau, 0.0)
        return start, start + self.width

    def scan_at(self, tau: float) -> float:
        """How far through the recording the search for sync pulses has got."""
        start, end = self.window(tau)
        _, into, scan = self._turn(tau)
        return start + (end - start) * min(into / scan, 1.0)

    def found(self, tau: float) -> np.ndarray:
        """Where the sync pulses found so far in this stretch are, in the recording: its lines', then any that follow."""
        if tau < self.begins:
            return np.array([])
        reach, out, k = self.scan_at(tau), [], self.first_line(tau)
        while float(self.capture.starts(k)) <= reach:
            out.append(float(self.capture.starts(k)))
            k += 1
        return np.array(out)

    def read_at(self, tau: float) -> float:
        """Where in the recording the program is reading as it redraws."""
        return float(self.capture.read_from(self.grid(tau)))
