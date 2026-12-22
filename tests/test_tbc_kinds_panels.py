"""Appendix A's panels: whole pictures in and out of a store, a recording and its grid, the ladder card."""

import math

import numpy as np
import pytest

from avlib import layout, ntsc, qa, style
from avlib import tape_layout as tl
from avlib import tbc_kinds_layout as kl
from avlib import tbc_kinds_panels as kp
from avlib import tbc_layout as bl
from avlib import tape_panels as tp
from avlib import tbc_panels as bp
from avlib.raster import POST, LineLoop, MiniRaster
from avlib.tape import SteadyTV
from avlib.tbc import Store
from avlib.tbc_kinds import Capture, Machine, PictureStore, Program

F, P = 4.5, 9.0
SMALL = [(0.08, 4.5 / 1.0002, 0.4), (0.04, 4.5 / 2.0003, 1.3)]
SWING = [(0.2, 9.0, 0.4)]
SWEEP = kl.PICTURES * P                     # line periods in one sweep of the pictures stage


def picture_store(slow=0.2, gap=None, wobble=SMALL):
    deck = Machine(F, lead=3.0)
    deck.wobble(-500.0, wobble, ramp=1.0)
    deck.drift(0.0, slow)                                 # Rates begin at time 0: slow from the start
    store = PictureStore(deck, picture=P)
    if gap:
        store.lose(*gap)
    return store


def pictures_stage(store):
    tv = SteadyTV(MiniRaster(9, picture=POST), store)
    return kp.pictures_panels(store, tv, label=str)


def program_of():
    deck = Machine(F)
    deck.wobble(-500.0, SWING, ramp=1.0)
    deck.drift(0.0, 0.2)
    return Program(Capture(deck), lines=kl.GRID_LINES, scan=1.0, width=kl.RECORDED, before=kl.BEFORE)


def sync_edges(model, t0, t1):
    times, values = model.waveform_vertices(t0, t1)
    return np.array([t for t, a, b in zip(times[1:], values[:-1], values[1:]) if a == ntsc.IRE_BLANK and b == ntsc.IRE_SYNC])


# ------------------------------------------------------------------ layout

def test_every_stage_s_boxes_are_in_the_frame_and_clear_of_each_other():
    stages = {
        "store": {"glass": bl.GLASS, "gauge": bl.GAUGE, "machine": kl.MACHINE_SPEED, "in": bl.IN, "shelf": bl.SHELF, "out": bl.OUT},
        "pictures": {"glass": bl.GLASS, "gauge": kl.PICTURE_GAUGE, "came": kl.CAME, "level": kl.LEVEL, "sent": kl.SENT},
        "recording": {"steps": kl.STEPS, "recording": kl.RECORDING, "joins": kl.JOINS, "grid": kl.GRID},
    }
    for stage, boxes in stages.items():
        for name, box in boxes.items():
            assert -layout.SAFE_X - 1e-9 <= box.left < box.right <= layout.SAFE_X + 1e-9, (stage, name)
            assert layout.CAPTION_BAND.top < box.bottom < box.top <= tl.TOP + 1e-9, (stage, name)
        names = list(boxes)
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                assert not boxes[a].overlaps(boxes[b]), (stage, a, b)
    assert kl.CAME.height == pytest.approx(kl.SENT.height)
    assert kl.SENT.bottom > kl.LEGEND_Y + 0.3                   # room for the legend's words under it
    for heading_y, above, below in ((kl.LEVEL_HEADING_Y, kl.CAME, kl.LEVEL), (kl.SENT_HEADING_Y, kl.LEVEL, kl.SENT)):
        assert below.top + 0.15 < heading_y < above.bottom - 0.35        # a heading has its own clear band


def test_the_opening_has_room_for_the_tape_s_lamps_and_the_store_s_gauge_beside_the_screen():
    lamps, gauge = kl.HOOK_TAPE, kl.HOOK_GAUGE
    for box in (lamps, gauge):
        assert layout.CRT.right + 0.3 < box.left < box.right <= layout.SAFE_X
    assert lamps.height == pytest.approx(2 * tp.ChipColumn.CHIP_HEIGHT + kl.HOOK_TAPE_GAP)       # two lamps, exactly
    assert lamps.top + 0.31 + 0.3 < 1.35 - 0.1                  # the lamps' heading is clear of the line under the title
    assert gauge.top + tl.GAUGE_HEADING_UP + 0.3 < lamps.bottom # the gauge's heading is clear of the lamps
    assert gauge.bottom - tl.GAUGE_FIGURES_DOWN - 0.1 > layout.CAPTION_BAND.top     # and its words of the caption


def test_panels_that_share_an_axis_share_one_mapping_object():
    panels = pictures_stage(picture_store())
    assert panels["came"].axis is kl.PICTURE_AXIS and panels["level"].axis is kl.PICTURE_AXIS
    assert panels["sent"].axis is kl.PICTURE_AXIS
    program = program_of()
    stage = kp.recording_panels(program, LineLoop(picture=POST))
    assert stage["recording"].time_axis is kl.RECORDING_AXIS and stage["grid"].time_axis is kl.GRID_AXIS
    assert stage["joins"].top_axis is kl.RECORDING_AXIS and stage["joins"].bottom_axis is kl.GRID_AXIS
    assert kl.RECORDED > kl.GRID_LINES / 0.75 + kl.BEFORE + 0.5 # the slowest tape the script allows still fits its stretch


# ------------------------------------------------------- the store stage's new gauge

def test_the_machine_gauge_shows_slow_in_step_and_fast():
    machine = Machine(F, lead=0.5)
    machine.drift(10.0, 0.2)
    end = machine.steer(30.0, over=21.0)
    gauge = kp.machine_gauge(machine, 0.2)
    assert list(gauge.words) == ["slow", "in step", "fast"]
    seen = {}
    for name, tau in (("in step", 5.0), ("slow", 20.0), ("fast", 40.0), ("back", end + 5.0)):
        gauge.refresh(tau)
        seen[name] = float(gauge.marker.get_center()[0])
    assert seen["in step"] == pytest.approx(gauge.axis(1.0)) and seen["back"] == pytest.approx(gauge.axis(1.0))
    assert seen["slow"] == pytest.approx(gauge.axis(0.8)) and seen["fast"] == pytest.approx(gauge.axis(1.2))
    assert gauge.box.left < seen["slow"] < seen["in step"] < seen["fast"] < gauge.box.right
    assert gauge.box is kl.MACHINE_SPEED


@pytest.mark.parametrize("tau", [3.0, 14.0, 20.5, 40.0, 70.0])
def test_the_store_stage_with_its_machine_gauge_is_lint_clean(tau):
    machine = Machine(F, lead=0.5)
    machine.wobble(-50.0, SMALL, ramp=1.0)
    machine.drift(10.0, 0.2)
    machine.steer(30.0, over=21.0)
    store = Store(machine, 1.0)
    recording = LineLoop(picture=POST)
    tv = SteadyTV(MiniRaster(9, picture=POST), store, recording=recording)
    panels = kp.store_panels(store, tv, recording, 0.2)
    assert list(panels) == ["screen", "gauge", "machine", "signal_in", "shelf", "signal_out"]
    heading = next(item.mobject for item in panels["shelf"].lint_items() if item.name == "shelf:heading0")
    assert heading.original_text == kp.WAITS == "How long each line waits"      # part 3's words for the strip, said here outright
    for panel in panels.values():
        panel.refresh(tau)
    assert qa.lint([item for panel in panels.values() for item in panel.lint_items()]) == []


# ------------------------------------------------------------ pictures stage

def test_a_picture_s_block_off_the_tape_starts_and_ends_where_its_lines_arrive():
    store = picture_store()
    came = pictures_stage(store)["came"]
    tau = 10 * SWEEP + 0.9 * SWEEP                              # most of a sweep done
    came.refresh(tau)
    start = came.window_start(tau)
    assert start == 10 * SWEEP
    blocks = came.blocks(tau)
    assert len(blocks) >= 4
    for number, x0, x1, state in blocks:
        first, last = store.span(number)
        assert x0 == pytest.approx(float(kl.PICTURE_AXIS((max(first, start) - start) / P)))
        assert x1 == pytest.approx(float(kl.PICTURE_AXIS((min(last, tau) - start) / P)))
        assert state == "came"
    whole = [(x0, x1) for number, x0, x1, _ in blocks if store.span(number)[0] >= start and store.span(number)[1] <= tau]
    widths = np.array([x1 - x0 for x0, x1 in whole])
    assert np.all(widths > 1.15 * kl.PICTURE_AXIS.scale)        # a slow tape: every picture takes longer than a beat's worth
    assert [n for n, *_ in blocks] == sorted(n for n, *_ in blocks)


def test_a_picture_sent_on_sits_exactly_on_its_beat():
    store = picture_store()
    sent = pictures_stage(store)["sent"]
    tau = 10 * SWEEP + 4.5 * P
    sent.refresh(tau)
    blocks = sent.blocks(tau)
    assert [x for _, x0, x1, _ in blocks for x in (x0, x1)] == pytest.approx(
        [float(kl.PICTURE_AXIS(edge)) for i in range(5) for edge in (float(i), min(i + 1, 4.5))])
    assert [number for number, *_ in blocks] == [store.sent(60 + i) for i in range(5)]
    drawn = sent.fills["sent"].get_left()[0], sent.fills["sent"].get_right()[0]
    assert drawn[0] == pytest.approx(kl.PICTURE_AXIS(0.0) + sent.GAP, abs=1e-6)
    assert kl.SENT.left < drawn[0] < drawn[1] < kl.SENT.right


def test_a_picture_sent_twice_is_marked_the_second_time():
    store = picture_store()
    slot = store.next_repeat(10 * SWEEP)
    panels = pictures_stage(store)
    sent = panels["sent"]
    tau = (slot + 0.6) * P
    sent.refresh(tau)
    states = {round((x0 - kl.PICTURE_AXIS(0.0)) / kl.PICTURE_AXIS.scale): state for _, x0, _, state in sent.blocks(tau)}
    here = slot - round(sent.window_start(tau) / P)
    assert states[here] == "again"
    assert all(state == "sent" for place, state in states.items() if place != here and not store.again(slot - here + place))
    assert sent.fills["again"].has_points() and sent.fills["again"].get_left()[0] == pytest.approx(
        float(kl.PICTURE_AXIS(float(here))) + sent.GAP, abs=1e-6)
    numbers = [number for number, *_ in sent.blocks(tau)]
    assert numbers[here] == numbers[here - 1]                   # the same picture as the block before it


def test_a_picture_left_out_is_marked_once_the_next_one_has_gone_instead():
    store = picture_store(slow=-0.2)
    slot = next(k for k in range(600, 700) if store.skipped(k))
    missed = store.sent(slot) - 1
    came = pictures_stage(store)["came"]
    before, after = slot * P - 0.5, slot * P + 0.5
    if came.window_start(before) == came.window_start(after):
        assert dict((n, s) for n, _, _, s in came.blocks(before)).get(missed, "came") == "came"
    assert dict((n, s) for n, _, _, s in came.blocks(after + 3.0)).get(missed) in ("left out", None)
    marked = [n for tau in np.arange(after, after + SWEEP, 1.0) for n, _, _, s in came.blocks(float(tau)) if s == "left out"]
    assert missed in marked


def test_a_gap_in_the_signal_spoils_the_pictures_it_cuts_and_the_last_good_one_goes_on_being_sent():
    gap = (10 * SWEEP + 1.2 * P, 10 * SWEEP + 3.4 * P)
    store = picture_store(gap=gap)
    panels = pictures_stage(store)
    came, sent = panels["came"], panels["sent"]
    tau = 10 * SWEEP + 5.5 * P
    came.refresh(tau)
    sent.refresh(tau)
    spoiled = [n for n, _, _, state in came.blocks(tau) if state == "spoiled"]
    assert spoiled and all(not store.good(n) for n in spoiled)
    assert len(came.gaps(tau)) == 1 and came.gaps(tau)[0] == pytest.approx((float(kl.PICTURE_AXIS(1.2)), float(kl.PICTURE_AXIS(3.4))))
    again = [n for n, _, _, state in sent.blocks(tau) if state == "again"]
    assert len(again) >= 2 and len(set(again)) == 1 and store.good(again[0])     # one good picture, over and over


def test_a_block_s_number_stays_put_at_its_left_edge():
    store = picture_store()
    panels = pictures_stage(store)
    for strip in (panels["came"], panels["sent"]):
        tau = 10 * SWEEP + 3.6 * P
        strip.refresh(tau)
        first = {text: x for text, x in strip.labels(tau)}
        assert len(first) >= 3
        blocks = {str(n): x0 for n, x0, x1, _ in strip.blocks(tau) if x1 - x0 > 0.6}
        for text, x in first.items():
            if text in blocks and list(t for t, _ in strip.labels(tau)).count(text) == 1:
                assert x == pytest.approx(blocks[text] + strip.GAP + strip.INSET)
        strip.refresh(tau + 0.7 * P)
        later = dict(strip.labels(tau + 0.7 * P))
        for text, x in first.items():
            if list(t for t, _ in strip.labels(tau)).count(text) == 1 and text in later:
                assert later[text] == pytest.approx(x)          # nothing with a number on it moves
        assert all(item.mobject.font_size >= style.MIN_FONT - 0.01 for item in strip.lint_items() if item.kind == "text")


def test_numbers_can_be_counted_from_any_picture():
    store = picture_store()
    tv = SteadyTV(MiniRaster(9, picture=POST), store)
    first = math.ceil(float(store.written(10 * SWEEP)) / P)
    panels = kp.pictures_panels(store, tv, label=lambda j: str(j - first + 1) if j >= first else "")
    tau = 10 * SWEEP + 3.6 * P
    panels["came"].refresh(tau)
    assert [text for text, _ in panels["came"].labels(tau)][:3] == ["1", "2", "3"]


def test_the_level_plot_draws_what_the_gauge_shows():
    store = picture_store()
    panels = pictures_stage(store)
    level, gauge = panels["level"], panels["gauge"]
    slot = store.next_repeat(10 * SWEEP + 2 * P)
    for tau in ((slot - 0.3) * P, (slot + 0.3) * P):
        if level.window_start(tau) != level.window_start(slot * P):
            continue
        level.refresh(tau)
        gauge.refresh(tau)
        xs, ys = level.points(tau)
        assert xs[-1] == pytest.approx(float(kl.PICTURE_AXIS((tau - level.window_start(tau)) / P)))
        assert ys[-1] == pytest.approx(float(level.level_axis(float(store.waiting(tau)))))
        share = float(store.waiting(tau)) / store.room
        assert (ys[-1] - level.level_axis(0.0)) / (level.level_axis(store.room) - level.level_axis(0.0)) == pytest.approx(share)
        assert (gauge.marker.get_center()[0] - gauge.axis(0.0)) / (gauge.axis(store.room) - gauge.axis(0.0)) == pytest.approx(share)
    tau = (slot + 0.3) * P
    if level.window_start(tau) == level.window_start((slot - 0.3) * P):
        xs, ys = level.points(tau)
        jump = np.diff(ys).max()                                # sending a picture again gives the store a picture's worth back
        assert jump == pytest.approx(level.level_axis(P) - level.level_axis(0.0), rel=0.02)
        assert xs[int(np.argmax(np.diff(ys)))] == pytest.approx(float(kl.PICTURE_AXIS((slot * P - level.window_start(tau)) / P)), abs=0.01)
    assert set(level.words) == {"full", "empty"}


@pytest.mark.parametrize("slow, gap", [(0.2, None), (-0.2, None), (0.11, None), (0.2, (10 * SWEEP + 10.0, 10 * SWEEP + 31.0))])
def test_the_pictures_stage_is_lint_clean_while_it_runs(slow, gap):
    store = picture_store(slow=slow, gap=gap)
    panels = pictures_stage(store)
    for tau in np.linspace(10 * SWEEP, 12 * SWEEP, 41):
        for panel in panels.values():
            panel.refresh(float(tau))
        problems = qa.lint([item for panel in panels.values() for item in panel.lint_items()])
        assert problems == [], (float(tau), problems)


def test_the_pictures_stage_fades_with_its_panels():
    panels = pictures_stage(picture_store())
    tau = 10 * SWEEP + 3.6 * P
    for name in ("came", "level", "sent"):
        panel = panels[name]
        panel.set_presence(0.0)
        panel.refresh(tau)
        assert all(part.get_fill_opacity() == 0 and (part.get_stroke_opacity() == 0 or part.get_stroke_width() == 0)
                   for part in panel.dynamic.family_members_with_points()), name
        assert panel.lint_items() == [] or all(item.kind != "text" or item.mobject in panel.static for item in panel.lint_items())


# ----------------------------------------------------------- recording stage

def test_the_marks_sit_under_the_sync_pulses_the_program_has_found():
    program = program_of()
    stage = kp.recording_panels(program, LineLoop(picture=POST))
    plot = stage["recording"]
    tau = 12 * program.period + 2.5                             # a stretch's pulses all found, its second line being redrawn
    plot.refresh(tau)
    start, end = program.window(tau)
    edges = sync_edges(plot.model, start - 1e-6, end)
    assert len(edges) >= 5                                      # the four lines of the stretch, and whatever follows them
    assert plot.marks(tau) == pytest.approx([float(kl.RECORDING_AXIS(t - start)) for t in edges], abs=1e-4)
    assert plot.marks(12 * program.period + 0.5) == pytest.approx(plot.marks(tau)[:len(plot.marks(12 * program.period + 0.5))])
    assert 1 <= len(plot.marks(12 * program.period + 0.5)) < 4  # while it is still looking, only those it has passed
    assert plot.scan_x(12 * program.period + 0.5) == pytest.approx(float(kl.RECORDING_AXIS(kl.RECORDED / 2)))
    assert plot.read_x(tau) == pytest.approx(float(kl.RECORDING_AXIS(program.read_at(tau) - start)))
    assert plot.marks(tau)[1] < plot.read_x(tau) < plot.marks(tau)[2]


def test_before_the_program_starts_the_recording_slides_by_with_nothing_marked():
    program = program_of()
    begins = 12 * program.period
    program.start(begins, first_scan=3.0)
    stage = kp.recording_panels(program, LineLoop(picture=POST))
    plot, steps = stage["recording"], stage["steps"]
    tau = begins - 2.0
    for panel in stage.values():
        panel.refresh(tau)
    assert plot.marks(tau) == [] and len(plot.found.points) == 0 and plot.scan.get_stroke_opacity() == 0
    assert not any(chip.lit for chip in steps.chips.values())                  # the program is not doing anything yet
    assert stage["joins"].joins(tau) == []
    start, end = program.window(tau)
    right = float(kl.RECORDING_AXIS(kl.RECORDED))                               # the newest signal is at the right-hand end
    assert plot.dot.get_center()[0] == pytest.approx(right) and plot.dot.get_fill_opacity() == 1
    assert plot.dot.get_center()[1] == pytest.approx(float(plot.ire_axis(float(plot.model.level(end)))))
    edges = sync_edges(plot.model, start, end)                                  # the signal moves left as more arrives
    assert plot.x_of(float(edges[1]), tau) == pytest.approx(float(kl.RECORDING_AXIS(edges[1] - start)))
    assert plot.x_of(float(edges[1]), tau) - plot.x_of(float(edges[1]), tau + 0.5) == pytest.approx(
        0.5 * (kl.RECORDING_AXIS(1.0) - kl.RECORDING_AXIS(0.0)))
    # When the program starts, the stretch it takes first is the one the recording came to rest on.
    plot.refresh(begins + 2.9)
    assert plot.scan.get_stroke_opacity() > 0 and len(plot.marks(begins + 2.9)) >= 5
    assert plot.window_start(begins - 1e-9) == pytest.approx(plot.window_start(begins + 2.9))
    assert qa.lint([item for panel in stage.values() for item in panel.lint_items()]) == []


def test_each_line_s_join_runs_from_its_stretch_of_the_recording_to_its_place_on_the_grid():
    program = program_of()
    stage = kp.recording_panels(program, LineLoop(picture=POST))
    joins, plot = stage["joins"], stage["recording"]
    tau = 12 * program.period + 3.5
    joins.refresh(tau)
    found = plot.marks(tau)
    got = joins.joins(tau)
    assert [line for line, *_ in got] == [program.first_line(tau) + i for i in range(4)]
    for i, (line, top0, top1, bottom0, bottom1, state) in enumerate(got):
        assert (top0, top1) == pytest.approx((found[i], found[i + 1]), abs=1e-4)
        assert (bottom0, bottom1) == pytest.approx((float(kl.GRID_AXIS(float(i))), float(kl.GRID_AXIS(float(i + 1)))))
        assert state == ("done" if i < 2 else "now" if i == 2 else "found")
    tops = np.array([top1 - top0 for _, top0, top1, *_ in got])
    assert tops.max() - tops.min() > 0.1                        # uneven above
    assert np.ptp([b1 - b0 for *_, b0, b1, _ in got]) < 1e-9    # even below
    assert len(joins.joins(12 * program.period + 0.3)) < 4      # a line is joined up once both its ends are found


def test_the_redrawn_signal_has_its_sync_pulses_on_the_grid_s_marks():
    program = program_of()
    stage = kp.recording_panels(program, LineLoop(picture=POST))
    grid = stage["grid"]
    tau = 12 * program.period + 4.9                             # nearly four lines redrawn
    grid.refresh(tau)
    first = program.first_line(tau)
    edges = sync_edges(grid.model, first - 1e-6, program.grid(tau))
    assert len(edges) == 4 and np.allclose(edges, first + np.arange(4), atol=1e-6)
    assert [grid.x_of(float(t), program.grid(tau)) for t in edges] == pytest.approx(
        [float(kl.GRID_AXIS(float(i))) for i in range(4)], abs=1e-4)
    assert grid.color == style.STEADY and stage["recording"].color == style.SIGNAL
    assert grid.trace.get_right()[0] == pytest.approx(float(kl.GRID_AXIS(3.9)), abs=1e-3)
    assert len(grid.beat_marks) == kl.GRID_LINES + 1


def test_the_lamps_say_what_the_program_is_doing():
    program = program_of()
    steps = kp.recording_panels(program, LineLoop(picture=POST))["steps"]
    for tau, lit in ((12 * program.period + 0.5, "find"), (12 * program.period + 2.5, "redraw")):
        steps.refresh(tau)
        assert [key for key, chip in steps.chips.items() if chip.lit] == [lit]


def test_the_recording_stage_is_lint_clean_while_it_runs():
    program = program_of()
    stage = kp.recording_panels(program, LineLoop(picture=POST))
    assert list(stage) == ["steps", "recording", "joins", "grid"]
    for tau in np.linspace(12 * program.period, 14 * program.period, 41):
        for panel in stage.values():
            panel.refresh(float(tau))
        problems = qa.lint([item for panel in stage.values() for item in panel.lint_items()])
        assert problems == [], (float(tau), problems)


# -------------------------------------------------------------------- the card

def test_the_ladder_card_has_a_rung_for_each_kind_and_fits():
    card = kp.LadderCard()
    assert [rung[0][0] for rung in card.RUNGS] == ["Adjustable delay", "Studio corrector", "Frame synchronizer", "Software"]
    assert len(card.layers) == 1 + len(card.RUNGS)              # the heads, then a rung at a time
    for shown in range(1, len(card.layers) + 1):
        items = card.lint_items(shown)
        assert qa.lint(items) == [], shown
        assert all(item.mobject.font_size >= style.MIN_FONT - 0.01 for item in items if item.kind == "text")
    for item in card.lint_items(len(card.layers)):              # clear of the caption said over it
        assert item.mobject.get_bottom()[1] > layout.CAPTION_BAND.top + 0.1, item.name
    words = " ".join(part for rung in card.RUNGS for cell in rung for part in cell)
    for banned in ("buffer", "memory", "clock", "sample", "servo", "genlock", "jitter", "2D", "3D"):
        assert banned not in words
