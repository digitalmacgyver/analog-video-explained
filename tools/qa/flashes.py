"""Find stretches of a finished video that flash: a check for viewers with photosensitive epilepsy.

    ./venv/bin/python tools/qa/flashes.py VIDEO [VIDEO ...]

Each VIDEO is read at its own frame rate. Check the finished 60-frames-a-second
file: a draft at 15 frames a second cannot show the fastest flicker. The rule
checked is the one in WCAG 2.x, success criterion 2.3.1 ("three flashes or
below threshold"):
nothing flashes more than three times in any one second, unless the flashing
part of the picture is small or the change is slight.

- A flash is a pair of opposing changes in relative luminance, each of a
  tenth of full brightness or more, where the darker of the two is below
  0.80. A red flash is a pair of opposing changes that involve a saturated
  red (red is 0.8 or more of the sum of the three), each changing
  (R - G - B) x 320 by more than 20.
- "Small" is under a quarter of a ten-degree field of view. The usual
  working figure is a quarter of a 341 by 256 rectangle on a 1024 by 768
  screen, so the picture is searched with a window a third of its width
  and a third of its height.

The video is read at 320 by 180, each pixel the average of the pixels it
covers, so fine dots that flicker in step with their neighbors average out
as they do for a viewer at an ordinary distance. Prints every stretch found
and exits 1 if there is one. A clean result here is evidence, not a
certificate: the published tools for this test (the Harding test, PEAT)
differ in detail.
"""

from __future__ import annotations

import subprocess
import sys

import numpy as np

WIDTH, HEIGHT, FPS = 320, 180, 60
MOST = 3                      # flashes allowed in any one second
STEP = 0.1                    # of full brightness: the least change that counts toward a flash
DARK = 0.8                    # the darker side of a change must be below this
RED_STEP = 20.0               # change of (R - G - B) x 320 that counts toward a red flash
RED_SHARE = 0.8               # of the sum of the three: a saturated red
AREA = 0.25                   # of the window: the most that may flash together
WINDOW = 1 / 3                # of the picture's width and of its height: a ten-degree field

_LINEAR = np.array([c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in np.arange(256) / 255.0],
                   dtype=np.float32)


def luminance(frame: np.ndarray) -> np.ndarray:
    """Relative luminance, 0 to 1, of an H x W x 3 frame of 8-bit sRGB."""
    rgb = _LINEAR[frame]
    return rgb[..., 0] * 0.2126 + rgb[..., 1] * 0.7152 + rgb[..., 2] * 0.0722


def redness(frame: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(R - G - B) x 320, never below zero, and where the frame is a saturated red."""
    rgb = _LINEAR[frame]
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    total = r + g + b
    return np.maximum(0.0, r - g - b) * 320.0, (total > 0) & (r >= RED_SHARE * total)


class _Swings:
    """Counts, for every pixel, the opposing changes of one quantity within the last second."""

    def __init__(self, first: np.ndarray, step: float, fps: int):
        self.step = step
        self.low = first.copy()                 # lowest value since the last change (while falling or undecided)
        self.high = first.copy()                # highest value since the last change (while rising or undecided)
        self.way = np.zeros(first.shape, dtype=np.int8)       # +1 after a rise, -1 after a fall, 0 before any
        self.ring = np.zeros((fps,) + first.shape, dtype=bool)
        self.count = np.zeros(first.shape, dtype=np.int16)
        self.at = 0

    def add(self, value: np.ndarray, allowed_rise=None, allowed_fall=None) -> np.ndarray:
        """Take the next frame's values; return how many changes each pixel has made within the last second."""
        rise = (self.way <= 0) & (value - self.low >= self.step)
        fall = (self.way >= 0) & (self.high - value >= self.step)
        if allowed_rise is not None:
            rise &= allowed_rise(self.low, value)
        if allowed_fall is not None:
            fall &= allowed_fall(self.high, value)
        fall &= ~rise
        self.way[rise], self.way[fall] = 1, -1
        np.maximum(self.high, value, out=self.high)
        np.minimum(self.low, value, out=self.low)
        self.high[rise | fall] = value[rise | fall]
        self.low[rise | fall] = value[rise | fall]
        event = rise | fall
        self.count += event.astype(np.int16) - self.ring[self.at].astype(np.int16)
        self.ring[self.at] = event
        self.at = (self.at + 1) % len(self.ring)
        return self.count


def _worst_window(mask: np.ndarray) -> float:
    """The largest share of any window (a third of the picture each way) that `mask` covers."""
    if not mask.any():
        return 0.0
    h, w = mask.shape
    wh, ww = max(1, round(h * WINDOW)), max(1, round(w * WINDOW))
    total = np.zeros((h + 1, w + 1), dtype=np.int32)
    total[1:, 1:] = mask.cumsum(0).cumsum(1)
    inside = total[wh:, ww:] - total[:-wh, ww:] - total[wh:, :-ww] + total[:-wh, :-ww]
    return float(inside.max()) / (wh * ww)


def flashing(frames, fps: int = FPS, most: int = MOST) -> list[tuple[float, float, float]]:
    """Stretches in which too large a part of the picture flashes more than `most` times within a second.

    `frames` yields H x W x 3 arrays of 8-bit sRGB. Each stretch is (when it
    starts, how long it lasts, the largest share of a window that was
    flashing), times in seconds. A flash is two opposing changes, so a pixel
    is over the limit once it has made more than `2 * most` changes within a
    second.
    """
    light = red = was_red = None
    bad: list[tuple[int, float]] = []
    for n, frame in enumerate(frames):
        lum = luminance(frame)
        level, is_red = redness(frame)
        if light is None:
            light, red, was_red = _Swings(lum, STEP, fps), _Swings(level, RED_STEP, fps), is_red
            continue
        changes = light.add(lum, allowed_rise=lambda low, now: low < DARK, allowed_fall=lambda high, now: now < DARK)
        involved = is_red | was_red
        red_changes = red.add(level, allowed_rise=lambda low, now: involved, allowed_fall=lambda high, now: involved)
        was_red = is_red
        share = _worst_window((changes > 2 * most) | (red_changes > 2 * most))
        if share >= AREA:
            bad.append((n, share))
    runs: list[tuple[float, float, float]] = []
    start = last = None
    worst = 0.0
    for n, share in bad + [(None, 0.0)]:
        if start is not None and (n is None or n != last + 1):
            runs.append((round(start / fps, 2), round((last - start + 1) / fps, 2), round(worst, 3)))
            start, worst = None, 0.0
        if n is not None:
            start = n if start is None else start
            last, worst = n, max(worst, share)
    return runs


def rate_of(video: str) -> int:
    """Frames a second of a video file, to the nearest whole number."""
    text = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                           "-of", "csv=p=0", video], capture_output=True, text=True, check=True).stdout.strip()
    over, _, under = text.partition("/")
    return max(1, round(float(over) / float(under or 1)))


def frames_of(video: str):
    """The frames of a video file, scaled down to WIDTH by HEIGHT by averaging."""
    size = WIDTH * HEIGHT * 3
    proc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", video, "-vf", f"scale={WIDTH}:{HEIGHT}:flags=area",
                             "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    try:
        while True:
            raw = proc.stdout.read(size)
            if len(raw) < size:
                break
            yield np.frombuffer(raw, dtype=np.uint8).reshape(HEIGHT, WIDTH, 3)
    finally:
        proc.stdout.close()
        proc.wait()


def main(argv=None) -> int:
    videos = sys.argv[1:] if argv is None else argv
    if not videos or videos[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if videos else 2
    found = False
    for video in videos:
        runs = flashing(frames_of(video), rate_of(video))
        found = found or bool(runs)
        print(f"{video}: {len(runs)} {'stretch flashes' if len(runs) == 1 else 'stretches flash'} "
              f"more than {MOST} times a second over too large an area")
        for start, length, share in runs:
            print(f"  {start:8.2f} s for {length:5.2f} s, up to {share:.0%} of a tenth-of-the-view window")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
