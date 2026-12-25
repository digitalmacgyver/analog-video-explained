"""Nothing in these videos may flash faster than is safe to watch (WCAG 2.x, criterion 2.3.1).

A toy television repaints each row once a picture, and between passes the
row fades: run fast, that is a flash for every picture. Marks on a tape that
race past a point are the same. These tests drive the panels the way the
acts do and put what they draw through the flash check the finished videos
are put through (`tools/qa/flashes.py`).
"""

import importlib.util
import math
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

import helical_scan
from avlib import color, crt, scene, style
from avlib import color_panels as cp
from avlib import tape_panels as tp
from avlib.color import ColorSignal, SimpleSeparator
from avlib.color_scene import AFTERGLOW
from avlib.crt import exposure_for
from avlib.draw import Panel
from avlib.raster import MiniRaster
from avlib.stage import Stage
from avlib.tape import Writing

FPS = 60
TOOL = Path(__file__).resolve().parents[1] / "tools" / "qa" / "flashes.py"


@pytest.fixture(scope="module")
def flashes():
    spec = importlib.util.spec_from_file_location("flashes", TOOL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sliding(speed_from: float, speed_to: float, seconds: float):
    """Each video frame's (lines of clock gone by, lines a second) while the speed slides as `ActScene.drive` slides it."""
    k = math.log(speed_to / speed_from)
    for n in range(round(seconds * FPS) + 1):
        a = n / (seconds * FPS)
        yield speed_from * seconds * (a if k == 0 else math.expm1(k * a) / k), speed_from * math.exp(k * a)


def small(image: np.ndarray, most: int = 160) -> np.ndarray:
    """A panel's picture as a frame for the flash check: its colors, averaged down to at most `most` pixels across."""
    rgb = image[..., :3].astype(float)
    step = max(1, rgb.shape[1] // most)
    rows, cols = rgb.shape[0] // step * step or rgb.shape[0], rgb.shape[1] // step * step
    if rgb.shape[0] >= step:
        rgb = rgb[:rows].reshape(rows // step, step, rgb.shape[1], 3).mean(1)
    rgb = rgb[:, :cols].reshape(rgb.shape[0], cols // step, step, 3).mean(2)
    return np.clip(np.rint(rgb), 0, 255).astype(np.uint8)


# ------------------------------------------------------------ the rule itself

def test_a_screen_is_drawn_as_it_is_while_it_repaints_slowly():
    # Part 1's nine lines at half a line a second: a picture every eighteen seconds.
    assert crt.held(0.0, 0.5, 9.0) == 0.0
    assert crt.held(0.0, 9.0, 9.0) == 0.0                         # a picture a second: one flash a second, shown as it is
    assert crt.held(0.3, 9.0, 9.0) == 0.3                         # and the camera's shutter is left alone


def test_a_screen_holds_a_whole_picture_once_it_repaints_too_fast_to_be_safe():
    # More than three repaints a second would be more than three flashes a second.
    for period in (1.0, 5.0, 9.0, 63.0):
        assert crt.held(0.0, crt.HOLD_BY * period, period) == pytest.approx(period)
        assert crt.held(0.0, 3.0 * period, period) == pytest.approx(period)
        assert crt.held(0.0, 15734.0, period) >= period
    assert crt.HOLD_BY < 3.0


def test_the_hold_comes_on_smoothly_and_never_shortens_the_shutter():
    period = 9.0
    speeds = np.geomspace(0.5, 15734.0, 400)
    held = np.array([crt.held(exposure_for(v / FPS), v, period) for v in speeds])
    assert np.all(np.diff(held) >= -1e-12)                        # it only ever lengthens as the speed rises
    assert np.all(held >= [exposure_for(v / FPS) for v in speeds])
    assert np.max(np.diff(np.minimum(held, period))) < 0.12 * period          # no jump on the way to a whole picture


def test_a_stage_tells_every_panel_how_fast_the_clock_is_running():
    class Stub(Panel):
        name = "stub"

        def __init__(self):
            super().__init__()
            self._add_text("word", style.put(style.label("stub"), 0.0, 0.0))

        def refresh(self, tau):
            self.at = self.lines_per_second

    assert Panel.lines_per_second == 0.0                                     # a panel nobody has told draws as it always did
    stub = Stub()
    stage = scene.PanelStage({"stub": stub}, period=9.0)
    assert stage.lines_per_second == 0.0 and stub.at == 0.0
    stage.lines_per_second = 30.0
    stage.seek(1.0)
    assert stub.at == 30.0


# ------------------------------------------------- part 1's television, changing speed

@pytest.mark.parametrize("lines", [9, 5])
def test_a_television_slowing_down_and_speeding_up_never_flashes(flashes, lines):
    stage = Stage(MiniRaster(lines), hz=0.5, panels=("crt",), t_start=-math.inf, clock=0.0)
    frames, clock = [], 0.0
    for speed_from, speed_to in ((15734.0, 0.5), (0.5, 15734.0)):                # the opening, then the finale
        start = clock
        for gone, speed in sliding(speed_from, speed_to, 6.0):
            stage.lines_per_second = speed
            stage.exposure.set_value(exposure_for(speed / FPS))
            stage.seek(start + gone)
            frames.append(small(stage.crt.image.pixel_array))
            clock = start + gone
    assert flashes.flashing(frames, FPS) == []
    # It is still a dot painting a picture when slow, and a whole steady picture when fast.
    def lit(frame):
        return float((frame.astype(float).max(axis=2) > 40).mean())

    assert lit(frames[0]) > 0.5 and lit(frames[-1]) > 0.5 and lit(frames[len(frames) // 2]) < 0.8 * lit(frames[0])


# ------------------------------------------------- appendix B1's false color, run fast

def test_false_color_run_fast_shimmers_without_flashing(flashes):
    lines, cycles = 9, color.CYCLES
    signal = ColorSignal.raster(lines, color.detail(cycles), cycles, afterglow=AFTERGLOW)
    panels = cp.separation_stage(signal, SimpleSeparator(signal))
    stage = scene.PanelStage(panels, period=lines, clock=2.0 * lines)
    big = stage.big
    fast = 5.0 * lines                                                           # five pictures a second, as act 4 runs it
    frames, start = [], stage.clock.get_value()
    for gone, speed in sliding(0.5, fast, 3.75):
        stage.lines_per_second = speed
        stage.exposure.set_value(exposure_for(speed / FPS))
        stage.seek(start + gone)
        frames.append(small(big.image.pixel_array))
    start = stage.clock.get_value()
    for n in range(1, 4 * FPS):                                                  # then four seconds at speed
        stage.seek(start + n * fast / FPS)
        frames.append(small(big.image.pixel_array))
    assert flashes.flashing(frames, FPS) == []
    # The shimmer is still there to be seen: the false color differs from one picture to the next.
    at_speed = np.array(frames[-2 * FPS:], dtype=float)
    assert (at_speed.max(axis=0) - at_speed.min(axis=0)).max() > 40


# ------------------------------------------------- part 2's marks on a tape

def act_one_writing(hz: float = 0.5):
    """The tape of part 2's first act, with both of its speed-ups scheduled: the signal's, then the tape's."""
    act = helical_scan.Act1
    writing = Writing(pitch=act.SWINGS / hz, speed=act.TAPE / hz, since=0.0)
    me = SimpleNamespace(FASTER=act.FASTER, DOUBLING=act.DOUBLING, s=SimpleNamespace(hz=hz))
    signal_done = act.climb(me, writing.pitch, 10.0 * hz, act.SWINGS / hz)
    tape_from = signal_done + 6.0 * hz
    tape_done = act.climb(me, writing.tape, tape_from, act.TAPE / hz)
    return writing, tape_from, tape_done


def test_a_mark_s_passing_rate_is_the_tape_s_speed_over_the_length_it_was_written_at():
    hz = 0.5
    writing, tape_from, tape_done = act_one_writing(hz)
    act = helical_scan.Act1
    # Before the tape speeds up, every mark passes a point as often as the signal swung when it was written.
    before = tape_from - 0.5
    assert float(writing.passing(writing.gone(before), before)) * hz == pytest.approx(act.FASTER * act.SWINGS)
    # A mark written just before the tape sped up is carried past twelve times as often once it has.
    after = tape_done + 0.1
    assert float(writing.passing(writing.gone(tape_from - 0.01), after)) * hz == pytest.approx(act.FASTER ** 2 * act.SWINGS, rel=0.01)
    # And the marks being written now pass exactly as often as the signal swings.
    assert float(writing.passing(writing.gone(after), after)) * hz == pytest.approx(act.FASTER * act.SWINGS)


def test_marks_racing_past_too_fast_to_be_safe_are_drawn_blurred_away(flashes):
    hz = 0.5
    writing, tape_from, tape_done = act_one_writing(hz)
    strip = tp.WritingStrip(writing)
    strip.lines_per_second = hz
    frames = []
    for n in range(round((tape_done + 3.0 * hz) / hz * FPS)):                    # the whole of both speed-ups, and after
        strip.refresh(n * hz / FPS)
        frames.append(np.repeat(small(strip.image.pixel_array[:1]), 24, axis=0))
    assert flashes.flashing(frames, FPS) == []

    # While the tape is still speeding up, the plot is flat wherever the marks are racing...
    during = 0.5 * (tape_from + tape_done)
    strip.refresh(during)
    lengths = float(writing.gone(during)) - (strip._xs - strip._xs[0]) / strip.SCALE
    rate = writing.passing(lengths, during) * hz
    drawn = strip.drawn(lengths, during)
    assert np.abs(drawn[rate > tp.WritingStrip.BLURRED]).max() < 1e-9
    assert (rate > tp.WritingStrip.BLURRED).mean() > 0.25                     # a good part of what is in view
    # ...and once it has settled, the long marks it is making now are drawn in full.
    settled = tape_done + 2.0 * hz
    strip.refresh(settled)
    lengths = float(writing.gone(settled)) - (strip._xs - strip._xs[0]) / strip.SCALE
    fresh = lengths > float(writing.gone(tape_done + 0.01))
    assert fresh.mean() > 0.5
    assert np.allclose(strip.drawn(lengths, settled)[fresh], writing.mark(lengths)[fresh])
    assert np.abs(strip.drawn(lengths, settled)[fresh]).max() > 0.9


def test_slow_marks_are_drawn_exactly_as_before():
    writing = Writing()
    strip = tp.WritingStrip(writing)
    lengths = np.linspace(0.0, 3.0, 50)
    for speed in (0.0, 0.5):                                                     # told nothing, or the usual half a line a second
        strip.lines_per_second = speed
        assert np.array_equal(strip.drawn(lengths, 20.0), writing.mark(lengths))


def test_a_panel_may_still_be_called_speed():
    # Parts 2 and 3 put their speed scale on stage under that name; what the stage tells its panels must not take it.
    class Scale(Panel):
        name = "speed"

        def __init__(self):
            super().__init__()
            self._add_text("word", style.put(style.label("scale"), 0.0, 0.0))

        def refresh(self, tau):
            self.told = self.lines_per_second

    scale = Scale()
    stage = scene.PanelStage({"speed": scale}, period=9.0)
    assert stage.speed is scale
    stage.lines_per_second = 12.0
    stage.seek(2.0)
    assert scale.told == 12.0 and stage.speed is scale
    with pytest.raises(ValueError, match="cannot be called 'lines_per_second'"):
        scene.PanelStage({"lines_per_second": Scale()}, period=9.0)
