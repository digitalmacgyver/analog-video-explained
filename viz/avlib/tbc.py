"""The time base corrector as a model: a store that is written as lines arrive and read on a steady beat.

The corrector is a black box here (the series brief's "Note 2"): whatever
comes off the tape goes into a store the moment it arrives, early or late,
and is read out again at exactly one line per line period. Like everything
else in the series it is a pure function of the one clock, `tau`.

The clock is the beat the corrector sends lines out on. The tape machine
feeding it is kept a little ahead of that beat (`Deck(lead=...)`), so the
store has something in hand; a real corrector does the same by sending the
machine its timing early. If the tape falls further behind than the store
has in hand, the store runs dry and the line goes out late after all; if it
runs further ahead than the store has room for, the oldest of it is pushed
out early.
"""

from __future__ import annotations

import math

import numpy as np


class Store:
    """What a tape machine's signal becomes on its way through a corrector with `room` lines of store.

    It answers what `OffTape` and `SteadyTV` ask of a deck (`tape_time`,
    `time_of`, `lag`, `stretches`, `quality`, `noise_spans`), so the signal
    out of the corrector can be plotted, and painted by a television, in
    exactly the way the signal off the tape is.
    """

    def __init__(self, deck, room: float):
        if not room > 0:
            raise ValueError(f"a store must have room for something (got room={room!r})")
        if not 0 <= deck.lead <= room:
            raise ValueError(f"the machine must lead the beat by between 0 and the room in the store, {room:g} lines "
                             f"(got lead={deck.lead!r})")
        self.deck, self.room = deck, float(room)
        self.field_len = deck.field_len
        self.mends_from = math.inf           # when it begins to patch what the tape has lost: never, until `mend`

    @property
    def hold(self) -> float:
        """Lines in the store when the tape is exactly on time: how long each line then waits."""
        return self.deck.lead

    @property
    def window(self) -> tuple[float, float]:
        """The earliest and the latest a line may arrive and still leave on the beat, in line periods off its proper time."""
        return (self.hold - self.room, self.hold)

    # -- the store, moment by moment

    def written(self, tau):
        """The recorded moment going into the store at `tau`: whatever is coming off the tape."""
        return self.deck.tape_time(tau)

    def tape_time(self, tau):
        """The recorded moment coming out of the store at `tau`: the beat's, unless the store is dry or full."""
        written = self.written(tau)
        return np.clip(np.asarray(tau, dtype=float), written - self.room, written)

    def waiting(self, tau):
        """How much is in the store at `tau`, in lines: 0 (dry) to `room` (full)."""
        return self.written(tau) - self.tape_time(tau)

    def lag(self, tau):
        """How late the signal going out is, in line periods: 0 while the store copes."""
        return np.asarray(tau, dtype=float) - self.tape_time(tau)

    def dry(self, tau):
        """True while there is nothing in the store to send: the tape is further behind than the store had in hand."""
        return self.written(tau) <= np.asarray(tau, dtype=float)

    def full(self, tau):
        """True while the store has no room left: the tape is further ahead than the store can take."""
        return self.written(tau) - self.room >= np.asarray(tau, dtype=float)

    # -- line by line

    def arrives(self, sigma):
        """When recorded moment `sigma` comes off the tape and goes into the store."""
        return self.deck.time_of(sigma)

    def time_of(self, sigma, slip: float = 0.0):
        """When recorded moment `sigma` leaves the store: on its beat, but never before it arrives.

        `slip` is accepted because a deck's `time_of` takes it, and is not
        used: a store is only ever fed by a tape that stays on its stripes.
        """
        sigma = np.asarray(sigma, dtype=float)
        return np.clip(sigma, self.deck.time_of(sigma), self.deck.time_of(sigma + self.room))

    # -- for drawing

    def stretches(self, t0: float, t1: float):
        """[(start, end, recorded moment at start, at end, recorded moment -> time)]: one unbroken stretch.

        Always one: the store is only ever fed by a tape that stays on its
        stripes, so what it sends on never jumps from one stripe to another.
        A store fed by a tape that does would have to pass the pieces on.
        """
        return [(float(t0), float(t1), float(self.tape_time(t0)), float(self.tape_time(t1)), self.time_of)]

    def quality(self, tau):
        """How strong the signal sent on is: full strength throughout. (What the tape lost outright is `lost`.)"""
        return np.ones(np.shape(tau))

    # -- what the tape lost

    def mend(self, at: float) -> None:
        """From `at` on, fill each gap in the signal with the same part of the line sent before it.

        Adjacent lines are usually alike, so the patch hardly shows
        ("previous line dropout compensation": Ampex 1986, p.84). The sync
        pulse and burst a corrector sends are its own in any case (Tektronix,
        NTSC Video Measurements, p.25), so a gap over those is made good too.
        """
        self.mends_from = float(at)

    def _gaps(self, t0: float, t1: float) -> list[tuple[float, float]]:
        """When each lost stretch of tape is on its way out, within [t0, t1]."""
        if not t1 > t0:
            return []
        spans = [(max(t0, float(self.time_of(a))), min(t1, float(self.time_of(b))))
                 for a, b in self.deck.losses(float(self.tape_time(t0)), float(self.tape_time(t1)))]
        return [(a, b) for a, b in spans if b > a]

    def lost(self, tau):
        """True while what is being sent on at `tau` is a gap: lost on the tape, and not patched."""
        tau = np.asarray(tau, dtype=float)
        return (tau < self.mends_from) & self.deck.missing(self.tape_time(tau))

    def noise_spans(self, t0: float, t1: float) -> list:
        """Intervals within [t0, t1] during which a gap is sent on as it came."""
        return self._gaps(t0, min(t1, self.mends_from))

    def patched_spans(self, t0: float, t1: float) -> list:
        """Intervals within [t0, t1] during which a gap is sent on patched."""
        return self._gaps(max(t0, self.mends_from), t1)
