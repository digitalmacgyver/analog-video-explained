"""Kinds of time base corrector as models: a tape that drifts, a machine that is steered, a store of whole pictures, a grid."""

import math

import numpy as np
import pytest

from avlib import ntsc
from avlib.raster import POST, LineLoop, MiniRaster
from avlib.tape import Deck, OffTape, SteadyTV
from avlib.tbc import Store
from avlib.tbc_kinds import Capture, Machine, PictureStore, Program

F = 4.5                                     # lines on one stripe of the 9-line miniature
P = 9.0                                     # lines in one picture
SMALL = [(0.08, 4.5 / 1.0002, 0.4), (0.04, 4.5 / 2.0003, 1.3)]      # the everyday wobble: never more than 0.12 of a line
SWING = [(0.2, 9.0, 0.4)]                   # one slow swing, a picture long: uneven lines, but smoothly so


def drifting(slow=0.2, lead=0.0, wobble=None, start=0.0):
    """A machine that runs `slow` of its speed too slow from `start` on: by time t it has read lead + slow/2 + (1 - slow) t."""
    deck = Machine(F, lead=lead)
    if wobble:
        deck.wobble(-50.0, wobble, ramp=1.0)
    deck.drift(start, slow, ramp=1.0)
    return deck


# ------------------------------------------------------- a tape that drifts

def test_a_drifting_machine_loses_time_at_a_steady_rate_and_never_gets_it_back():
    deck = Machine(F, lead=0.5)
    deck.drift(10.0, slow=0.2, ramp=1.0)
    t = np.array([5.0, 10.0, 11.0, 15.0, 30.0, 110.0])
    lost = np.array([0.0, 0.0, 0.1, 0.9, 3.9, 19.9])        # a tenth of a line while it slows, then a fifth of a line a line
    assert deck.behind(t) == pytest.approx(lost)
    assert deck.lag(t) == pytest.approx(lost - 0.5)         # it began half a line ahead of the beat
    assert float(deck.drum.at(50.0)) == pytest.approx(0.8) and float(deck.tape.at(50.0)) == pytest.approx(0.8)
    assert np.abs(deck.off_track(np.linspace(0.0, 60.0, 601))).max() < 1e-9       # drum and tape together: only the timing suffers
    fast = Machine(F)
    fast.drift(10.0, slow=-0.2)                             # a machine that runs fast gains time instead
    assert float(fast.behind(30.0)) == pytest.approx(-3.9)


def test_a_machine_that_is_behind_still_sends_its_whole_picture():
    """Being behind the beat is not missing signal: `Deck` keeps the word `lost` for tape that cannot be read."""
    deck = Machine(F, lead=0.5)
    deck.drift(10.0, slow=0.2, ramp=1.0)
    off = OffTape(LineLoop(picture=POST), deck)
    t = np.linspace(40.0, 60.0, 4001)                       # well behind by now: 5.9 lines and more
    assert float(deck.behind(40.0)) == pytest.approx(5.9)
    post = off.level(t) > ntsc.IRE_WHITE - 1.0
    assert post.any() and np.all(off.brightness(t)[post] == 1.0)                # the post is still painted white
    assert "lost" not in vars(Machine)


def test_under_a_steady_drift_a_small_store_is_dry_from_a_computable_moment_on():
    deck = Machine(F, lead=0.5)
    deck.drift(10.0, slow=0.2)
    store = Store(deck, room=1.0)
    assert deck.dry_from(0.5) == pytest.approx(13.0)        # half a line in hand lasts 2.5 lines at a fifth of a line a line
    t = np.linspace(0.0, 60.0, 6001)
    assert not np.any(store.dry(t[t < 13.0 - 1e-6])) and np.all(store.dry(t[t > 13.0 + 1e-6]))
    late = t[t > 13.0]
    assert np.allclose(store.lag(late), 0.2 * (late - 13.0))                # each line leaves later than the last, for good
    assert np.all(store.waiting(late) == 0.0)
    assert deck.dry_from(0.05) == pytest.approx(10.0 + np.sqrt(0.5))        # a sliver in hand is gone while the machine is still slowing
    bigger = Machine(F, lead=1.5)
    bigger.drift(10.0, slow=0.2)
    assert bigger.dry_from(1.5) == pytest.approx(18.0)      # three times the store only puts the moment off
    assert np.all(Store(bigger, room=3.0).dry(t[t > 18.0 + 1e-6]))


def test_the_wobble_moves_the_moment_the_store_runs_dry_by_no_more_than_its_own_size():
    deck = Machine(F, lead=0.5)
    deck.wobble(-50.0, SMALL, ramp=1.0)
    deck.drift(10.0, slow=0.2)
    store = Store(deck, room=1.0)
    never, surely = deck.dry_from(0.5, -0.12), deck.dry_from(0.5, 0.12)
    assert (never, surely) == pytest.approx((12.4, 13.6))
    t = np.linspace(0.0, 60.0, 6001)
    assert not np.any(store.dry(t[t < never])) and np.all(store.dry(t[t > surely]))


def test_a_machine_that_is_not_losing_time_never_runs_a_store_dry():
    with pytest.raises(ValueError, match="not losing time"):
        Machine(F, lead=0.5).dry_from(0.5)
    for slow in (0.0, 1.0, 1.5, -1.0):
        with pytest.raises(ValueError, match="slow"):
            Machine(F).drift(5.0, slow)


# ---------------------------------------------------- a machine that is steered

def test_a_steered_machine_makes_up_what_it_lost_and_ends_in_step_with_the_store_half_full():
    deck = Machine(F, lead=0.5)
    deck.wobble(-50.0, SMALL, ramp=1.0)
    deck.drift(10.0, slow=0.2)
    store = Store(deck, room=1.0)
    assert float(deck.behind(30.0)) == pytest.approx(3.9) and bool(store.dry(29.0))
    end = deck.steer(30.0, over=20.0, ramp=1.0)
    assert end == 50.0
    assert float(deck.drum.at(40.0)) == pytest.approx(1.0 + 4.0 / 19.0)    # 3.9 lost, and 0.1 more while it turns round
    assert float(deck.tape.at(40.0)) == pytest.approx(float(deck.drum.at(40.0)))
    after = np.linspace(50.0, 110.0, 1201)
    assert np.abs(deck.behind(after)).max() < 1e-9 and np.all(deck.drum.at(after) == 1.0)     # in step, at full speed, for good
    assert np.all(store.lag(after) == 0.0)                                  # every line leaves on the beat again
    assert np.abs(store.waiting(after) - 0.5).max() <= 0.12 + 1e-9          # half full, give or take the wobble
    assert np.abs(store.waiting(after) - 0.5).max() > 0.08                  # which is still there for the store to soak up
    assert np.all(deck.head_speed(np.linspace(0.0, 110.0, 2201)) > 0.5)     # the head never comes near stopping
    assert np.abs(deck.off_track(np.linspace(0.0, 110.0, 1101))).max() < 1e-9


def test_steering_can_be_sized_by_how_fast_the_machine_is_to_run():
    deck = Machine(F, lead=0.5)
    deck.drift(10.0, slow=0.2)
    end = deck.steer(30.0, gain=0.2, ramp=1.0)              # as much too fast as it was too slow
    assert end == pytest.approx(30.0 + 1.0 + 4.0 / 0.2)     # 3.9 lost and 0.1 more while it turns round, at a fifth of a line a line
    assert float(deck.drum.at(40.0)) == pytest.approx(1.2)
    assert abs(float(deck.behind(end))) < 1e-9 and float(deck.drum.at(end + 1.0)) == 1.0
    for wrong in ({}, {"over": 20.0, "gain": 0.2}):
        with pytest.raises(ValueError, match="either over"):
            Machine(F).steer(5.0, **wrong)
    with pytest.raises(ValueError, match="does not catch up"):
        deck2 = Machine(F)
        deck2.drift(1.0, 0.2)
        deck2.steer(20.0, gain=-0.1)


def test_a_picture_store_can_be_told_the_machine_has_changed():
    deck = drifting(0.2, lead=3.0)
    store = PictureStore(deck, picture=P)
    slow = [store.sent(k) for k in range(20, 40)]
    deck.drift(200.0, -0.2)                                 # from slot 22 on the tape runs fast instead
    assert [store.sent(k) for k in range(20, 40)] == slow   # what was worked out is kept...
    store.forget()
    fast = [store.sent(k) for k in range(20, 40)]
    assert fast[:2] == slow[:2] and fast != slow            # ...until it is told
    assert not any(store.again(k) for k in range(26, 40)) and any(store.skipped(k) for k in range(26, 40))
    t = np.linspace(180.0, 360.0, 1801)
    assert np.all(deck.time_of(store.tape_time(t)) <= t + 1e-9)
    assert store.waiting(t).min() >= 0.0 and store.waiting(t).max() <= 1.2 * P + 0.5


def test_steering_refuses_what_a_machine_could_not_do():
    deck = Machine(F, lead=0.5)
    deck.drift(10.0, slow=0.2)
    with pytest.raises(ValueError, match="two ramps"):
        deck.steer(30.0, over=1.5, ramp=1.0)
    with pytest.raises(ValueError, match="times full speed"):
        deck.steer(30.0, over=5.0, ramp=1.0)                # 4 lines to make up in 4 line periods: double speed
    ahead = Machine(F)
    ahead.drift(10.0, slow=-0.2)
    ahead.steer(30.0, over=20.0)                            # a machine that ran fast is held back instead
    assert float(ahead.drum.at(40.0)) < 1.0 and abs(float(ahead.behind(60.0))) < 1e-9


# -------------------------------------------------- a store of whole pictures

def test_every_line_the_picture_store_sends_leaves_on_the_beat():
    store = PictureStore(drifting(0.2, lead=3.0, wobble=SMALL), picture=P)
    t = np.linspace(20.0, 500.0, 4801)
    behind = store.lag(t) / P                               # how far behind the beat's own count the signal sent is
    assert np.allclose(behind, np.round(behind), atol=1e-9)             # always a whole number of pictures: never part of a line
    edges = t[1:][np.diff(np.round(behind)) != 0]
    assert len(edges) > 5 and np.allclose(edges % P, 0.0, atol=0.11)    # and it changes only as a picture begins
    assert float(store.tape_time(47.25)) == pytest.approx(store.sent(5) * P + 2.25)


def test_the_picture_store_never_sends_a_line_before_it_has_arrived():
    for slow in (0.2, 0.11, -0.2):
        deck = drifting(slow, lead=3.0, wobble=SMALL)
        store = PictureStore(deck, picture=P)
        t = np.linspace(20.0, 600.0, 11601)
        assert np.all(deck.time_of(store.tape_time(t)) <= t + 1e-9), slow
        waiting = store.waiting(t)
        assert waiting.min() >= 0.0 and waiting.max() <= store.room, slow
        assert waiting.min() < 0.25 * P and waiting.max() > 0.9 * P      # it uses the whole of its store, both ways


def test_a_slow_tape_s_pictures_are_sent_in_order_with_exactly_the_predicted_repeats():
    lead, slow = 3.0, 0.2
    store = PictureStore(drifting(slow, lead=lead), picture=P)
    slots = np.arange(2, 62)
    # Picture j has all arrived at ((j + 1) P - lead - slow / 2) / (1 - slow); slot k can send it if that is before the slot ends.
    predicted = np.floor(((1 - slow) * ((slots + 1) * P - store.GUARD) + lead + slow / 2) / P).astype(int) - 1
    sent = np.array([store.sent(int(k)) for k in slots])
    assert np.array_equal(sent, predicted)
    assert set(np.diff(sent)) == {0, 1}                     # in order: the next one, or the same one again
    again = [int(k) for k in slots[1:] if store.again(int(k))]
    assert again == [int(k) for k in slots[1:][np.diff(predicted) == 0]]
    assert len(again) == 12 and set(np.diff(again)) == {5}  # a fifth slow: one picture in five goes out twice
    assert store.repeats(2 * P, 62 * P) == ([2] if store.again(2) else []) + again
    assert store.next_repeat(again[0] * P + 0.5) == again[1]


def test_a_fast_tape_has_a_picture_left_out_instead():
    lead, slow = 3.0, -0.2
    store = PictureStore(drifting(slow, lead=lead), picture=P)
    slots = np.arange(2, 62)
    predicted = np.floor(((1 - slow) * (slots * P - store.GUARD) + lead + slow / 2) / P).astype(int)
    sent = np.array([store.sent(int(k)) for k in slots])
    assert np.array_equal(sent, predicted)
    assert set(np.diff(sent)) == {1, 2}
    assert [store.skipped(int(k)) for k in slots[1:]] == list(np.diff(sent) - 1)
    assert sum(store.skipped(int(k)) for k in slots[1:]) == 12
    assert not any(store.again(int(k)) for k in slots)


def test_a_tape_that_keeps_time_is_sent_picture_for_picture():
    deck = Machine(F, lead=3.0)
    deck.wobble(-50.0, SMALL, ramp=1.0)
    store = PictureStore(deck, picture=P)
    assert [store.sent(k) for k in range(-3, 40)] == list(range(-3, 40))
    assert store.repeats(0.0, 40 * P) == []


def test_with_no_signal_the_picture_store_keeps_sending_the_last_good_picture():
    deck = Machine(F, lead=3.0)                             # picture j comes off the tape from 9 j - 3 to 9 j + 6
    store = PictureStore(deck, picture=P)
    store.lose(40.0, 70.0)                                  # pictures 4 to 8 are cut into
    assert [store.good(j) for j in range(2, 11)] == [True, True, False, False, False, False, False, True, True]
    assert [store.sent(k) for k in range(2, 12)] == [2, 3, 3, 3, 3, 3, 3, 9, 10, 11]
    assert [store.again(k) for k in range(3, 10)] == [False, True, True, True, True, True, False]
    assert store.skipped(9) == 5
    assert float(store.written(39.0)) == pytest.approx(42.0)
    assert np.allclose(store.written(np.array([40.0, 55.0, 69.9])), 43.0)       # nothing arrives while the signal is gone
    assert float(store.written(71.0)) == pytest.approx(74.0)
    t = np.linspace(20.0, 100.0, 801)
    assert np.all(deck.time_of(store.tape_time(t)) <= t + 1e-9)
    waiting = store.waiting(t)                              # the store never holds more than it has room for
    assert waiting.min() >= 0.0 and waiting.max() <= store.room
    assert float(store.waiting(75.0)) == pytest.approx(78.0 - (3 * P + 3.0) - 4 * P)     # 3 into slot 8, still sending picture 3: four written over
    with pytest.raises(ValueError, match="after the last"):
        store.lose(60.0, 80.0)


def test_a_television_fed_from_the_picture_store_paints_a_perfect_tape_s_picture():
    raster = MiniRaster(9, picture=POST)
    store = PictureStore(drifting(0.2, lead=3.0, wobble=SMALL), picture=P)
    tau = float(store.next_repeat(200.0) * P + 6.3)         # part-way through a picture that is going out a second time
    ideal = SteadyTV(raster, Deck(F)).phosphor(tau, 300, t_start=-np.inf)
    for recording in (None, LineLoop(picture=POST)):        # the tape holds whole pictures, or one line over and over
        tv = SteadyTV(raster, store, recording=recording)
        assert np.allclose(tv.phosphor(tau, 300, t_start=-np.inf), ideal, atol=1e-9)
    raw = SteadyTV(raster, store.deck, recording=LineLoop(picture=POST))
    assert not np.allclose(raw.phosphor(tau, 300, t_start=-np.inf), ideal, atol=0.05)       # straight off the tape it is torn


def test_a_picture_store_needs_a_picture_and_room_for_it():
    with pytest.raises(ValueError, match="picture"):
        PictureStore(Machine(F), picture=0.0)
    with pytest.raises(ValueError, match="whole number"):
        PictureStore(Machine(F), picture=4.5)               # the beat is counted in lines: a picture is a whole number of them
    with pytest.raises(ValueError, match="room"):
        PictureStore(Machine(F), picture=P, room=8.0)
    assert PictureStore(Machine(F), picture=P).room == 1.5 * P


# ------------------------------------------------ a recording, and a grid

def test_the_grid_places_every_line_s_start_on_a_grid_point():
    deck = drifting(0.2, wobble=SWING)
    capture = Capture(deck)
    k = np.arange(20, 60)
    starts = deck.time_of(k.astype(float))
    lengths = np.diff(starts)
    assert lengths.min() < 1.1 and lengths.max() > 1.4      # the lines came off the tape long, and unevenly so
    assert capture.starts(k) == pytest.approx(starts)
    assert capture.read_from(k.astype(float)) == pytest.approx(starts, abs=1e-9)    # grid point k reads where line k starts
    assert capture.tape_time(k.astype(float)) == pytest.approx(k, abs=1e-6)         # so line k starts exactly on it
    g = np.linspace(20.0, 59.0, 3901)
    assert np.all(np.diff(capture.read_from(g)) > 0)        # it never reads backward
    assert np.abs(capture.off(g)).max() < 0.01              # and inside a line nothing is more than a hundredth of a line out
    assert np.allclose(capture.time_of(capture.tape_time(g)), g, atol=1e-6)
    # Sliding each line into place without changing its length would leave its far end out by all it was too long.
    slid = deck.tape_time(starts[:-1] + 0.999) - k[:-1]
    assert np.abs(slid - 0.999).max() > 0.2


def test_the_redrawn_signal_has_every_sync_pulse_on_the_grid_and_every_line_the_same_length():
    recording = LineLoop(picture=POST)
    capture = Capture(drifting(0.2, wobble=SWING))
    times, values = OffTape(recording, capture).waveform_vertices(20.2, 32.2)
    edges = np.array([t for t, a, b in zip(times[1:], values[:-1], values[1:]) if a == ntsc.IRE_BLANK and b == ntsc.IRE_SYNC])
    assert len(edges) == 12 and np.allclose(edges, np.arange(21, 33), atol=1e-6)
    probe = np.linspace(20.3, 32.1, 500)
    assert np.abs(capture.lag(probe)).max() < 0.01
    came = OffTape(recording, capture.deck).waveform_vertices(*capture.deck.time_of(np.array([20.2, 32.2])))
    arrived = np.array([t for t, a, b in zip(came[0][1:], came[1][:-1], came[1][1:]) if a == ntsc.IRE_BLANK and b == ntsc.IRE_SYNC])
    assert np.diff(arrived).max() - np.diff(arrived).min() > 0.3            # as recorded, the same pulses were unevenly spaced


def test_the_program_finds_the_sync_pulses_of_a_stretch_and_then_redraws_its_lines():
    capture = Capture(drifting(0.2, wobble=SWING))
    program = Program(capture, lines=4, scan=1.0, width=5.5)
    assert program.period == 5.0
    assert [program.step(t) for t in (50.0, 50.9, 51.0, 54.9, 55.5)] == ["find", "find", "redraw", "redraw", "find"]
    assert [program.first_line(t) for t in (49.9, 50.0, 54.9, 55.0)] == [36, 40, 40, 44]
    assert [float(program.grid(t)) for t in (50.0, 50.5, 51.0, 52.25, 54.999, 55.0)] == pytest.approx([40, 40, 40, 41.25, 43.999, 44])
    start = float(capture.starts(40))
    assert program.window(52.0) == pytest.approx((start, start + 5.5))
    assert program.scan_at(50.25) == pytest.approx(start + 5.5 / 4) and program.scan_at(53.0) == pytest.approx(start + 5.5)
    found = program.found(53.0)                             # every pulse in the stretch, the later ones too
    assert len(found) >= 5 and found == pytest.approx(capture.starts(np.arange(40, 40 + len(found))))
    so_far = int(np.searchsorted(found, program.scan_at(50.25), side="right"))    # the scan has only got so far
    assert 1 <= so_far <= 2 and program.found(50.25) == pytest.approx(found[:so_far]) and len(program.found(50.0)) == 1
    assert program.read_at(52.25) == pytest.approx(float(capture.read_from(41.25)))
    assert found[1] < program.read_at(52.25) < found[2] < found[4] < start + 5.5   # the pulse two lines on is already found
    with pytest.raises(ValueError, match="too narrow"):
        Program(capture, lines=4, scan=1.0, width=4.0)      # four slow lines do not fit in four line periods of recording


def test_the_stretch_on_show_can_begin_a_little_before_its_first_line():
    capture = Capture(drifting(0.2, wobble=SWING))
    program = Program(capture, lines=4, scan=1.0, width=6.25, before=0.2)
    start = float(capture.starts(40))
    assert program.window(52.0) == pytest.approx((start - 0.2, start + 6.05))
    assert len(program.found(50.0)) == 0 and len(program.found(50.2)) == 1     # the scan has to reach the first pulse
    for stretch in range(8, 40):                            # whatever the swing is doing, the pulse that ends the stretch is on show
        tau = stretch * program.period + 3.0
        found = program.found(tau)
        assert len(found) >= 5 and found[4] < program.window(tau)[1] - 0.1, stretch
    with pytest.raises(ValueError, match="too narrow"):
        Program(capture, lines=4, scan=1.0, width=5.1, before=0.2)


def test_the_gaps_in_a_picture_store_s_signal_can_be_read_back():
    store = PictureStore(Machine(F, lead=3.0), picture=P)
    assert store.gaps == []
    store.lose(40.0, 70.0)
    assert store.gaps == [(40.0, 70.0)]


def test_until_the_program_starts_the_recording_is_still_arriving_and_its_first_search_can_be_slow():
    capture = Capture(drifting(0.2, wobble=SWING))
    program = Program(capture, lines=4, scan=1.0, width=6.25, before=0.2)
    assert program.begins == -math.inf and program.step(-300.0) == "find"       # not told when to start: always at work
    program.start(begins=50.0, first_scan=3.5)
    first = float(capture.starts(40))
    # Before it starts: the newest stretch of the recording slides by as it arrives, with nothing found in it.
    assert [program.step(t) for t in (30.0, 49.999)] == ["record", "record"]
    assert len(program.found(49.9)) == 0 and program.first_line(42.0) == 40
    assert program.window(48.0) == pytest.approx((first - 0.2 - 2.0, first + 6.05 - 2.0))
    assert program.window(49.0)[0] - program.window(48.0)[0] == pytest.approx(1.0)          # at the signal's own speed
    assert program.window(50.0 - 1e-9) == pytest.approx(program.window(50.0))               # and it stops where the work starts
    assert program.window(50.0) == pytest.approx((first - 0.2, first + 6.05))
    assert program.window(57.4) == pytest.approx((first - 0.2, first + 6.05))
    # The first stretch: its pulses are found slowly, then its lines redrawn at the usual speed.
    assert [program.step(t) for t in (50.0, 53.4, 53.5, 57.4)] == ["find", "find", "redraw", "redraw"]
    assert program.scan_at(51.75) == pytest.approx(first - 0.2 + 6.25 / 2)
    assert 2 <= len(program.found(51.75)) < len(program.found(53.5)) and len(program.found(53.5)) >= 5
    assert [float(program.grid(t)) for t in (50.0, 53.5, 54.75, 57.4999)] == pytest.approx([40, 40, 41.25, 43.9999])
    assert program.redraws_from(40.0) == program.redraws_from(51.0) == program.redraws_from(55.0) == pytest.approx(53.5)
    # Every stretch after it takes the usual time.
    assert [program.first_line(t) for t in (57.4999, 57.5, 62.4999, 62.5)] == [40, 44, 44, 48]
    assert [program.step(t) for t in (57.5, 58.4, 58.5, 62.4, 62.5)] == ["find", "find", "redraw", "redraw", "find"]
    assert float(program.grid(59.75)) == pytest.approx(45.25) and program.redraws_from(58.0) == pytest.approx(58.5)
    assert program.window(58.0)[0] == pytest.approx(float(capture.starts(44)) - 0.2)
    with pytest.raises(ValueError, match="first_scan"):
        program.start(begins=50.0, first_scan=0.0)
