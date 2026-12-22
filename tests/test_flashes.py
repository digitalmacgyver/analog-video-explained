"""The flash check (tools/qa/flashes.py): what it must report and what it must let pass.

The rule is the general and red flash thresholds of WCAG 2.x, success
criterion 2.3.1: no more than three flashes within any one second, unless
the flashing part of the picture is small or the change is slight.
"""

import importlib.util
from pathlib import Path

import numpy as np
import pytest

TOOL = Path(__file__).resolve().parents[1] / "tools" / "qa" / "flashes.py"
H, W, FPS = 36, 64, 60


@pytest.fixture(scope="module")
def flashes():
    spec = importlib.util.spec_from_file_location("flashes", TOOL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def film(a, b, every: int, rows=slice(0, H // 3), cols=slice(0, W // 3), seconds=2.0, ground=(40, 40, 40)):
    """Frames of a gray ground on which one patch swaps between colors `a` and `b` every `every` frames."""
    for i in range(round(seconds * FPS)):
        frame = np.empty((H, W, 3), dtype=np.uint8)
        frame[:] = ground
        frame[rows, cols] = a if (i // every) % 2 == 0 else b
        yield frame


def test_a_steady_picture_does_not_flash(flashes):
    assert flashes.flashing(film((200, 200, 200), (200, 200, 200), 3), FPS) == []


def test_a_large_patch_swapping_black_and_white_ten_times_a_second_is_reported(flashes):
    runs = flashes.flashing(film((0, 0, 0), (255, 255, 255), 3), FPS)
    assert len(runs) == 1
    start, length, share = runs[0]
    assert start < 1.0 and length > 0.5                    # found within the first second, and it lasts
    assert share == pytest.approx(1.0, abs=0.05)           # the whole of the worst part of the view is flashing


def test_one_flash_a_second_is_allowed(flashes):
    assert flashes.flashing(film((0, 0, 0), (255, 255, 255), 30, seconds=4.0), FPS) == []


def test_exactly_three_flashes_a_second_are_allowed_and_four_are_not(flashes):
    assert flashes.flashing(film((0, 0, 0), (255, 255, 255), 10, seconds=3.0), FPS) == []      # 3 a second
    assert flashes.flashing(film((0, 0, 0), (255, 255, 255), 6, seconds=3.0), FPS) != []       # 5 a second


def test_a_small_patch_may_flash(flashes):
    small = dict(rows=slice(0, H // 12), cols=slice(0, W // 12))                               # under 1% of the picture
    assert flashes.flashing(film((0, 0, 0), (255, 255, 255), 3, **small), FPS) == []


def test_a_slight_change_is_not_a_flash(flashes):
    assert flashes.flashing(film((200, 200, 200), (206, 206, 206), 3), FPS) == []


def test_two_bright_levels_swapping_are_not_a_flash(flashes):
    # The darker of the two is above 0.80 of full brightness: outside the rule's definition of a flash.
    assert flashes.flashing(film((236, 236, 236), (255, 255, 255), 3), FPS) == []


def test_saturated_red_swapping_with_a_gray_of_the_same_brightness_is_reported(flashes):
    red, gray = (255, 0, 0), (127, 127, 127)
    assert abs(float(flashes.luminance(np.array([[red]], dtype=np.uint8))[0, 0])
               - float(flashes.luminance(np.array([[gray]], dtype=np.uint8))[0, 0])) < 0.01
    assert flashes.flashing(film(red, gray, 3), FPS) != []


def test_the_worst_part_of_the_view_is_what_counts(flashes):
    # A flashing patch a fifth of the picture wide and high fills well over a quarter of the worst third-by-third window.
    patch = dict(rows=slice(10, 10 + H // 5 + 1), cols=slice(20, 20 + W // 5 + 1))
    runs = flashes.flashing(film((0, 0, 0), (255, 255, 255), 3, **patch), FPS)
    assert runs and 0.25 <= runs[0][2] <= 0.60


def write_video(path, frames, fps: int) -> None:
    """Encode frames (H x W x 3, 8-bit) as a small video file at `fps` frames a second."""
    import subprocess

    frames = list(frames)
    proc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(fps), "-i", "-", "-c:v", "libx264", "-qp", "0", "-pix_fmt", "yuv444p", str(path)],
                            stdin=subprocess.PIPE)
    proc.communicate(b"".join(frame.tobytes() for frame in frames))
    assert proc.returncode == 0


def test_the_command_reads_each_file_at_its_own_frame_rate(flashes, tmp_path, capsys):
    # Swapping every 4 frames is 7.5 flashes a second at 60 frames a second, and under 2 at 15.
    black, white = (0, 0, 0), (255, 255, 255)
    fast, slow, steady = tmp_path / "fast.mp4", tmp_path / "slow.mp4", tmp_path / "steady.mp4"
    write_video(fast, film(black, white, 4, seconds=2.0), 60)
    write_video(slow, film(black, white, 4, seconds=2.0), 15)                # the same 120 frames, lasting 8 seconds
    write_video(steady, film(white, white, 4, seconds=1.0), 60)
    assert flashes.rate_of(str(fast)) == 60 and flashes.rate_of(str(slow)) == 15
    assert flashes.main([str(steady)]) == 0
    assert flashes.main([str(slow)]) == 0
    assert flashes.main([str(fast)]) == 1
    out = capsys.readouterr().out
    assert "fast.mp4: 1 stretch" in out and "slow.mp4: 0 stretches" in out
