"""The time base corrector as a model: a store written as lines arrive and read on a steady beat."""

import numpy as np
import pytest

from avlib import ntsc
from avlib.raster import POST, LineLoop, MiniRaster
from avlib.tape import Deck, OffTape, SteadyTV
from avlib.tbc import Store

F = 4.5                                     # lines on one stripe of the 9-line miniature
SMALL = [(0.08, 4.5 / 1.0002, 0.4), (0.04, 4.5 / 2.0003, 1.3)]      # the everyday wobble: never more than 0.12 of a line


def wobbling(lead):
    deck = Deck(F, lead=lead)
    deck.wobble(-50.0, SMALL, ramp=1.0)
    return deck


# ---------------------------------------------------------------- the store

def test_a_perfect_tape_leaves_the_store_as_full_as_the_machine_runs_ahead():
    store = Store(Deck(F, lead=0.5), room=1.0)
    t = np.linspace(0.0, 30.0, 301)
    assert store.hold == 0.5 and store.window == (-0.5, 0.5)                # it can absorb half a line early or late
    assert np.allclose(store.written(t), t + 0.5)                           # the tape is half a line ahead of the beat...
    assert np.allclose(store.tape_time(t), t)                               # ...and what is read out is exactly on it
    assert np.allclose(store.waiting(t), 0.5) and np.allclose(store.lag(t), 0.0)


def test_the_store_soaks_up_a_wobble_that_fits_in_it():
    deck = wobbling(0.5)
    store = Store(deck, room=1.0)
    t = np.linspace(0.0, 60.0, 2401)
    late = t + 0.5 - deck.tape_time(t)                                      # how late the tape is running against its own beat
    assert late.max() > 0.08 and late.min() < -0.08
    assert np.allclose(store.lag(t), 0.0, atol=1e-12)                       # the output never wavers
    assert np.allclose(store.waiting(t), 0.5 - late)                        # the store breathes instead
    assert store.waiting(t).min() > 0.3 and store.waiting(t).max() < 0.7
    assert not np.any(store.dry(t)) and not np.any(store.full(t))


def test_a_tape_that_falls_further_behind_than_the_store_holds_runs_it_dry():
    deck = Deck(F, lead=0.5)
    deck.fall_behind(10.0, late=0.8, over=12.0)
    store = Store(deck, room=1.0)
    t = np.linspace(0.0, 30.0, 3001)
    late = t + 0.5 - deck.tape_time(t)
    assert late.max() == pytest.approx(0.8, abs=1e-4)
    excess = np.maximum(late - 0.5, 0.0)
    assert np.allclose(store.lag(t), excess, atol=1e-9)                     # only what the store could not absorb gets through
    assert store.lag(t).max() == pytest.approx(0.3, abs=1e-4)
    assert np.array_equal(store.dry(t), late >= 0.5 - 1e-12)
    assert np.all(store.waiting(t) >= 0.0) and np.all(store.waiting(t[store.dry(t)]) == 0.0)
    assert float(store.lag(25.0)) == 0.0 and float(store.waiting(25.0)) == pytest.approx(0.5)     # and it recovers by itself


def test_a_bigger_store_rides_out_the_same_slip():
    deck = Deck(F, lead=1.5)
    deck.fall_behind(10.0, late=0.8, over=12.0)
    store = Store(deck, room=3.0)
    t = np.linspace(0.0, 30.0, 3001)
    assert np.allclose(store.lag(t), 0.0, atol=1e-12) and not np.any(store.dry(t))
    assert store.waiting(t).min() == pytest.approx(0.7, abs=1e-4)


def test_a_tape_that_runs_too_far_ahead_fills_the_store():
    deck = Deck(F, lead=0.5)
    deck.wobble(-100.0, [(0.7, 1e9, -np.pi / 2)], ramp=1.0)                 # as good as a constant 0.7 of a line early
    store = Store(deck, room=1.0)
    t = np.linspace(0.0, 20.0, 201)
    assert np.all(store.full(t)) and np.allclose(store.waiting(t), 1.0)
    assert np.allclose(store.lag(t), -0.2)                                  # the oldest lines are pushed out early


def test_time_of_says_when_each_moment_of_the_recording_leaves_the_store():
    deck = wobbling(0.5)
    deck.fall_behind(10.0, late=0.8, over=12.0)
    store = Store(deck, room=1.0)
    t = np.linspace(2.0, 30.0, 700)
    assert np.allclose(store.time_of(store.tape_time(t)), t, atol=1e-7)
    sigma = np.array([3.0, 12.0, 16.0, 27.25])
    arrives = deck.time_of(sigma)
    assert np.allclose(store.arrives(sigma), arrives)
    assert np.allclose(store.time_of(sigma), np.maximum(sigma, arrives))    # on its beat, or as soon as it has arrived
    assert np.all(store.time_of(sigma) >= arrives - 1e-12)                  # nothing leaves before it arrives


def test_the_signal_out_of_the_store_starts_every_line_on_the_beat():
    recording = LineLoop(picture=POST)
    deck = wobbling(0.5)
    signal_in, signal_out = OffTape(recording, deck), OffTape(recording, Store(deck, room=1.0))

    def sync_edges(signal, t0, t1):
        times, values = signal.waveform_vertices(t0, t1)
        return np.array([t for t, a, b in zip(times[1:], values[:-1], values[1:])
                         if a == ntsc.IRE_BLANK and b == ntsc.IRE_SYNC])

    out = sync_edges(signal_out, 2.2, 14.2)
    assert len(out) == 12 and np.allclose(out, np.arange(3, 15), atol=1e-7)             # every line leaves on the beat
    came = sync_edges(signal_in, 2.2, 14.2)                                             # half a line sooner, give or take
    assert len(came) == 12 and np.allclose(came, np.arange(3, 15) - 0.5, atol=0.121)
    assert np.abs(came - (np.arange(3, 15) - 0.5)).max() > 0.05
    probe = np.linspace(2.3, 14.1, 400)
    assert np.allclose(signal_out.level(probe), recording.level(probe))
    assert signal_out.noise_spans(2.0, 14.0) == [] and np.all(signal_out.noise(probe) == 0.0)
    assert [(round(a % 1.0, 6), round(b % 1.0, 6)) for a, b in signal_out.burst_spans(2.2, 4.2)] == \
        [(round(ntsc.BURST_START, 6), round(ntsc.BURST_END, 6))] * 2


def test_a_dry_store_lets_the_line_start_late():
    recording = LineLoop(picture=POST)
    deck = Deck(F, lead=0.5)
    deck.fall_behind(10.0, late=0.8, over=12.0)
    store = Store(deck, room=1.0)
    times, values = OffTape(recording, store).waveform_vertices(14.5, 17.5)
    edges = [t for t, a, b in zip(times[1:], values[:-1], values[1:]) if a == ntsc.IRE_BLANK and b == ntsc.IRE_SYNC]
    assert len(edges) == 3
    for line, t in zip((15, 16, 17), edges):
        assert t == pytest.approx(float(deck.time_of(float(line))), abs=1e-6) and t > line + 0.2


def test_a_television_fed_from_the_store_paints_a_straight_post():
    raster = MiniRaster(9, picture=POST)
    recording = LineLoop(picture=POST)
    raw = SteadyTV(raster, wobbling(0.0), recording=recording)
    corrected = SteadyTV(raster, Store(wobbling(0.5), room=1.0), recording=recording)
    assert raw.bend(40.0) > 0.1
    assert corrected.bend(40.0) == pytest.approx(0.0, abs=1e-9)
    assert all(corrected.lateness(row, 40.0) == pytest.approx(0.0, abs=1e-9) for row in range(1, 7))
    width = 300
    glow = corrected.phosphor(40.0, width, t_start=-np.inf, exposure=9.0)
    ideal = SteadyTV(raster, Deck(F), recording=recording).phosphor(40.0, width, t_start=-np.inf, exposure=9.0)
    assert np.allclose(glow, ideal, atol=1e-9)


def test_a_store_needs_room_and_a_machine_that_runs_ahead_within_it():
    with pytest.raises(ValueError, match="room"):
        Store(Deck(F, lead=0.5), room=0.0)
    with pytest.raises(ValueError, match="lead"):
        Store(Deck(F, lead=1.5), room=1.0)
    with pytest.raises(ValueError, match="lead"):
        Store(Deck(F, lead=-0.1), room=1.0)
