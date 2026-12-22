"""Find stretches of a finished video in which nothing on screen moves.

The clock is never to stand still while the stage can be seen, and a test
checks that of every act's model. This checks the pixels of the file itself.

    ./venv/bin/python tools/qa/stalls.py VIDEO [BEATS_JSON]

VIDEO is taken to be 60 frames a second. With the video's timing file
(`<out>/beats/<name>.json`) as BEATS_JSON, a still stretch that lies wholly
behind a full-screen card is marked as such: that is the one place the clock
may wait.
"""
import json, subprocess, sys
import numpy as np
video = sys.argv[1]
W, H, FPS = 640, 360, 60
proc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", video, "-vf", f"scale={W}:{H}", "-pix_fmt", "gray",
                         "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
prev, still, n = None, [], 0
while True:
    raw = proc.stdout.read(W * H)
    if len(raw) < W * H:
        break
    frame = np.frombuffer(raw, dtype=np.uint8).astype(np.int16)
    if prev is not None:
        still.append(int((np.abs(frame - prev) > 6).sum()) == 0)
    prev, n = frame, n + 1
runs, start = [], None
for i, s in enumerate(still + [False]):
    if s and start is None:
        start = i
    elif not s and start is not None:
        if i - start >= 12:
            runs.append((round(start / FPS, 2), round((i - start) / FPS, 2)))
        start = None
print("frames", n, "still runs of 0.2 s or more:", len(runs))
cards = []
if len(sys.argv) > 2:
    r = json.load(open(sys.argv[2]))
    cards = [(c["in"], c["out"]) for a in r.get("acts", [r]) for c in a["cards"]]
for t, d in runs:
    inside = any(a - 0.05 <= t and t + d <= b + 0.05 for a, b in cards)
    print(f"  {t:8.2f} s for {d:5.2f} s", "(behind a card)" if inside else "")
