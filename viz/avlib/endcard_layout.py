"""Where everything on a video's end card sits. Nothing here needs Manim, so the site's tools can read it too.

    y  3.60  +--------+
             | MARK   |  series' name            "Next: Part 2"
    y  2.55  +--------+                          next video's title
    y  1.75  "The article that goes with ..."    +---------------------------+
    y  1.05  the article's title (one or two     | NEXT: kept for YouTube's  |
    y  0.40  lines)                              | own picture of the next   |
             +------+                            | video (16:9)              |
             | CODE |  "Scan the code, or go to" +---------------------------+
             |      |  the site's address
             +------+  "The link is in ..."      (kept clear: YouTube's round button)

YouTube lays its own buttons over the last seconds of a video (its "end
screen"): a picture of another video, a round button for the channel. The
right of the card is kept for them. `NEXT` is where the picture of the next
video goes; the card draws an empty frame there, which that picture covers.
"""

from __future__ import annotations

from .layout import FRAME_H, FRAME_W, SAFE_X, SAFE_Y, Box

SECONDS = 15.0                    # how long the card is up: YouTube's end screen may cover the last 5 to 20 seconds
JOINED = "_with_end_card"         # what a video's file name gains when its card is joined on
COLUMN = 0.90                     # where the left column ends and the room kept for YouTube begins (scene x)

# ---- left: the article ---------------------------------------------------------------------------
MARK = Box(-SAFE_X, -SAFE_X + 1.40, SAFE_Y - 1.05, SAFE_Y)        # the wobbling picture, 4:3
SERIES_X = MARK.right + 0.28
SERIES_Y = MARK.cy - 0.10
WORDS_X = -SAFE_X
WORDS_WIDTH = COLUMN - WORDS_X    # the widest a line of the left column may be
LEAD_Y = 1.78                     # "The article that goes with this video"
TITLE_Y = (1.02, 0.34)            # the article's title: its first line and, if it needs one, its second

# The QR code. Every card's is the same size (one version of the code holds the longest address), and a
# square of it is 8 pixels of a 1080-line frame, so that every edge falls between two pixels of the
# finished video and none is blurred.
MODULE = 8 * FRAME_H / 1080       # one square of the code
QUIET = 4                         # the white margin a reader needs round the code, in squares
CODE_VERSION = 7                  # 45 squares a side: room for 122 characters at the level that mends about 15% damage
CODE_SQUARES = 17 + 4 * CODE_VERSION
CODE_SIDE = (CODE_SQUARES + 2 * QUIET) * MODULE
CODE = Box(-SAFE_X, -SAFE_X + CODE_SIDE, -SAFE_Y, -SAFE_Y + CODE_SIDE)       # the code with its white margin
BESIDE_X = CODE.right + 0.32
BESIDE_WIDTH = COLUMN - BESIDE_X
BESIDE_Y = (-1.20, -1.90, -2.42, -3.30)   # "Scan the code, or go to"; the address, two lines; "The link is ..."

# ---- right: the next video, and room for YouTube's buttons -----------------------------------------
NEXT_X = COLUMN + 0.45
NEXT_LABEL_Y = SERIES_Y           # "Next: Part 2", level with the series' name
NEXT_TITLE_Y = (2.32, 1.80)       # the next video's title: one line or two
NEXT = Box(NEXT_X, SAFE_X, 1.30 - (SAFE_X - NEXT_X) * 9 / 16, 1.30)
NEXT_WIDTH = NEXT.width


def pixels(box: Box, height: int = 1080) -> tuple[int, int, int, int]:
    """A box as (left, top, width, height) in pixels of a frame `height` pixels tall, counted from the top left."""
    per_unit = height / FRAME_H
    return (round((box.left + FRAME_W / 2) * per_unit), round((FRAME_H / 2 - box.top) * per_unit),
            round(box.width * per_unit), round(box.height * per_unit))


def percent(box: Box) -> tuple[float, float, float, float]:
    """A box as (left, top, width, height) in hundredths of the frame's width and height."""
    return (round(100 * (box.left + FRAME_W / 2) / FRAME_W, 1), round(100 * (FRAME_H / 2 - box.top) / FRAME_H, 1),
            round(100 * box.width / FRAME_W, 1), round(100 * box.height / FRAME_H, 1))
