#!/usr/bin/env python3
"""The time base corrector: how a box with a store puts the lines of a videotape back on time (Manim).

Part 3 of the series. Part 2 ended with lines coming off a tape early and
late, and a television painting them out of place. Here a corrector is put
between the two. It is a black box with one idea in it: no machine can hurry
a line that is late, but any line can be made to wait. Every line goes into
a store as it arrives and is let out again on a steady beat. The acts show
that, then what happens when the tape falls further behind than the store
has in hand, why a bigger store copes, and how the corrector patches a gap
where the tape has lost the signal outright. The errors are made far bigger
than real ones so they can be seen. Nothing stops moving while it is on
screen: captions change over it.

USAGE
    ./venv/bin/python viz/time_base_corrector.py [options]

OPTIONS
    --lines N        Lines per frame in the miniature picture. Odd, from 5 to 63.
                     Default 9.
    --hz F           Lines sent on per second of video. Any number greater than
                     zero, fractions allowed. Default 0.5 (a line every two seconds).
    --pace F         How long each sentence, card and idea stays up, as a multiple of
                     bare reading time. Default 1.5; 1.0 is brisk, 2.0 is leisurely.
                     Any number greater than zero. The file name carries the pace,
                     so cuts can sit side by side.
    --wobble F       The most a line is early or late in the tape's everyday wobble,
                     in line periods. More than 0, at most 0.2. Default 0.12.
    --store F        Acts 2 and 3: how many lines the corrector's store has room
                     for. From 0.5 to 2. Default 1. It is kept half full, so it can
                     make up for half that much either way.
    --bigger F       Acts 4 and 5: the room in the bigger store, in lines. At most 6,
                     and more than --store plus four times --wobble. Default 3.
    --slip F         Acts 3 and 4: how far behind the tape falls at its worst, in
                     lines. It has to run the small store dry (more than half of
                     --store, plus --wobble) and fit in the bigger one (less than
                     half of --bigger, less --wobble). Default 0.8.
    --act NAME       Which part to render: all, hook, 1, 2, 3, 4, 5, 6 or capstone.
                     Default all (every act, joined into one video). "capstone" is
                     the corrector at work with no captions, for looping.
    --frames K       Pictures to show in the capstone. Default 2.
    --quality Q      draft (854x480, 15 fps), low (854x480, 30), medium (1280x720, 30),
                     high (1920x1080, 60) or 4k (3840x2160, 60). Default high.
    --out DIR        Where finished files go.
                     Default /wintmp/analog_video/blog/time_base_correction
    --media-dir DIR  Manim's working folder. Default ./media. Give each of several
                     simultaneous runs its own.
    --jobs N         With --act all: render N acts at a time, each in its own process
                     and its own folder under the media folder. Default 1.
    --stills-only    Skip the video; write one PNG at the end of every beat instead.
                     Fast, for checking layout.
    -h, --help       Show this text.

OUTPUT
    DIR/time_base_corrector[_PART][_linesN][_hzF][_paceF][_wobbleF][_storeF][_biggerF][_slipF][_QUALITY].mp4
                                            PART is hook, act1 ... act6 or capstone; the
                                            other pieces appear only when not the default
    DIR/stills/<same name>/NN_<beat>.png    one still per beat (the folder is emptied first)
    DIR/beats/<same name>.json              caption and time of every beat

EXAMPLES
    ./venv/bin/python viz/time_base_corrector.py                      # the whole video, 1080p60
    ./venv/bin/python viz/time_base_corrector.py --quality draft      # a quick look
    ./venv/bin/python viz/time_base_corrector.py --act 3 --slip 1.2 --quality medium
                                                                      # a harder slip
    ./venv/bin/python viz/time_base_corrector.py --pace 1 --quality medium    # a brisker cut, to compare
    ./venv/bin/python viz/time_base_corrector.py --act capstone --frames 4

Design, storyboard and sources: viz/time_base_corrector_project_plan.md
"""

from __future__ import annotations

import argparse
import math
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402

from avlib import layout, ntsc, overlay, production, scene, style, tape_scene  # noqa: E402
from avlib import tape_layout as tl  # noqa: E402
from avlib import tbc_layout as bl  # noqa: E402
from avlib import tbc_panels as bp  # noqa: E402
from avlib.crt import CRTScreen  # noqa: E402
from avlib.production import QUALITIES, join  # noqa: E402
from avlib.raster import POST, LineLoop, MiniRaster  # noqa: E402
from avlib.scene import reading_time  # noqa: E402,F401
from avlib.tape import Deck, SteadyTV  # noqa: E402
from avlib.tape_scene import AFTERGLOW, screen_panels, wobble_parts  # noqa: E402
from avlib.tbc import Store  # noqa: E402

DEFAULT_OUT = "/wintmp/analog_video/blog/time_base_correction"
NAME = "time_base_corrector"
ACT_CHOICES = ("all", "hook", "1", "2", "3", "4", "5", "6", "capstone")
VIDEO_TITLE = "The time base corrector (TBC)"
VIDEO_SUBTITLE = "Analog video from the ground up \u00b7 Part 3"
MAX_LINES = 63                # beyond this a row is only a few pixels tall
DEFAULT_HZ = 0.5              # a line every two seconds: slow enough to see what is coming next
DEFAULT_PACE = 1.5            # each sentence stays up half as long again as bare reading time
SIZES = {"wobble": 0.12, "store": 1.0, "bigger": 3.0, "slip": 0.8}       # how big each thing is unless told otherwise
STEEPEST = 0.3                # the most the slip alone may slow the head, as a share of its speed. (The everyday wobble
#                               adds to it: at the default sizes the head never falls below half speed, but with
#                               few lines and the biggest wobble allowed it can come close to stopping.)
QUARTERS = ("", "\u00bc", "\u00bd", "\u00be")


# ---------------------------------------------------------------- arguments

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="time_base_corrector.py", add_help=False)
    parser.add_argument("-h", "--help", action=production.header_action(__doc__), nargs=0)
    parser.add_argument("--lines", type=production.odd_lines(MAX_LINES), default=9)
    parser.add_argument("--hz", type=production.positive("hz"), default=DEFAULT_HZ)
    parser.add_argument("--pace", type=production.positive("pace"), default=DEFAULT_PACE)
    parser.add_argument("--wobble", type=production.between("wobble", 0.0, 0.2), default=SIZES["wobble"])
    parser.add_argument("--store", type=production.between("store", 0.5, 2.0, low_ok=True), default=SIZES["store"])
    parser.add_argument("--bigger", type=production.between("bigger", 0.5, 6.0), default=SIZES["bigger"])
    parser.add_argument("--slip", type=production.positive("slip"), default=SIZES["slip"])
    parser.add_argument("--act", choices=ACT_CHOICES, default="all")
    parser.add_argument("--frames", type=production.count("frames"), default=2)
    parser.add_argument("--jobs", type=production.count("jobs"), default=1)
    parser.add_argument("--quality", choices=tuple(QUALITIES), default="high")
    parser.add_argument("--out", default=DEFAULT_OUT)
    parser.add_argument("--media-dir", default="media")
    parser.add_argument("--stills-only", action="store_true")
    return parser


def parse_args(argv=None) -> argparse.Namespace:
    """Parse, and check the sizes against one another: the slip must run the small store dry and fit in the bigger one."""
    parser = build_parser()
    args = parser.parse_args(argv)
    least = args.store + 4 * args.wobble
    if not args.bigger > least:
        parser.error(f"bigger must be more than {least:g}: the {args.store:g} of --store and room for the wobble "
                     f"both ways in each (got {args.bigger:g})")
    dry, fits = args.store / 2 + args.wobble, args.bigger / 2 - args.wobble
    if not dry < args.slip < fits:
        parser.error(f"slip must be more than {dry:g}, to run a store of {args.store:g} dry whatever the wobble is doing, "
                     f"and less than {fits:g}, to fit in a store of {args.bigger:g} (got {args.slip:g})")
    return args


def output_stem(args: argparse.Namespace, act: str | None = None) -> str:
    """File name (without extension) for an act rendered with these settings."""
    act = args.act if act is None else act
    part = "" if act == "all" else f"_{act}" if act in ("hook", "capstone") else f"_act{act}"
    lines = "" if args.lines == 9 else f"_lines{args.lines}"
    hz = "" if args.hz == DEFAULT_HZ else f"_hz{args.hz:g}"
    pace = "" if args.pace == DEFAULT_PACE else f"_pace{args.pace:g}"
    sizes = "".join(f"_{name}{getattr(args, name):g}" for name, usual in SIZES.items() if getattr(args, name) != usual)
    quality = "" if args.quality == "high" else f"_{args.quality}"
    return f"{NAME}{part}{lines}{hz}{pace}{sizes}{quality}"


# ------------------------------------------------------------------- stages

def store_panels(store: Store, tv: SteadyTV, recording) -> dict:
    """The corrector at work: the signal in, the lines waiting, the signal out (one axis), how full the store is, a television.

    The recording is the same line over and over, so the faint "on time"
    traces and the marks of the steady beat stand still while the live
    traces slip against them.
    """
    signal_in = bp.signal_in(store, recording)
    return {"screen": bp.small_screen(tv), "gauge": bp.store_gauge(store), "signal_in": signal_in,
            "shelf": bp.Shelf(store, signal_in), "signal_out": bp.signal_out(store, recording)}


def lines_word(amount: float) -> str:
    """An amount of lines as a viewer reads it at a glance: "\u00bd line", "1 line", "1\u00bd lines", "3 lines"."""
    return f"{figure(amount)} {'line' if amount <= 1 else 'lines'}"


def figure(amount: float) -> str:
    """A number of lines with its quarters as fractions: 0.5 is "\u00bd", 1.5 is "1\u00bd", 3 is "3"."""
    quarters = round(amount * 4)
    if abs(amount * 4 - quarters) > 1e-9:
        return f"{amount:g}"
    whole, part = divmod(quarters, 4)
    return f"{whole or ''}{QUARTERS[part]}" or "0"


def dry_share(slip: float, hold: float) -> tuple[float, float]:
    """Of a slip that reaches `slip` lines at its worst: how far through it first is `hold` lines behind, and for what share it stays so.

    The slip is `Deck.fall_behind`'s: half a turn of a cosine out and half
    back. Both answers are shares of its whole length.
    """
    first = math.acos(1.0 - 2.0 * hold / slip) / (2 * math.pi)
    return first, 1.0 - 2 * first


# ------------------------------------------------------------------- scenes

class ActScene(tape_scene.ActScene):
    """An act of this chapter: the tape chapters' engine (`avlib.tape_scene`), with a corrector's store to put on stage."""

    ON = 10                       # pictures before time 0 that the everyday wobble began: long since at its full size
    NEAR_END = 0.85               # how far through a sweep of the plots a still is taken, so that most of it is drawn

    def wobble_on(self, deck: Deck | None = None) -> None:
        """The tape's everyday wobble, on since long before the act begins (on the act's deck, unless given another)."""
        start = -self.ON * self.s.lines
        (self.deck if deck is None else deck).wobble(start, wobble_parts(self.s.wobble, self.field, start), ramp=1.0)

    def store_stage(self, room: float, hidden=(), clock: float | None = None) -> scene.PanelStage:
        """Put a corrector with `room` lines of store on stage, fed by a wobbling tape that runs half that far ahead.

        Unless told otherwise the clock starts so that the plots begin a
        sweep as the act's first caption arrives.
        """
        self.deck = Deck(self.field, lead=room / 2)
        self.wobble_on()
        self.store = Store(self.deck, room)
        recording = LineLoop(picture=POST)
        self.tv = SteadyTV(MiniRaster(self.s.lines, picture=POST, afterglow=AFTERGLOW), self.store, recording=recording)
        return self.stage_of(store_panels(self.store, self.tv, recording), period=1.0,
                             clock=2 * bl.LINES - self.lead_in if clock is None else clock, hidden=hidden)

    def sweep(self, *changes, until: float | None = None) -> float:
        """Let the caption be read, then run on until the plots' sweep is nearly across (and at least as far as `until`)."""
        return self.watch(*changes, phase=self.NEAR_END * bl.LINES, every=bl.LINES, until=until)

    def worst_of_slip(self, start: float, over: float) -> float:
        """A moment to show a slip (begun at `start`, lasting `over`) at its worst.

        The plots' sweep is nearly across and the fall alone has the small
        store dry whatever the wobble is doing. If no sweep gets that far
        while that is so, it is the moment the tape is furthest behind.
        """
        first, _ = dry_share(self.s.slip, self.s.store / 2 + self.s.wobble)
        moment = self._moment(max(self.clock, start + first * over), self.NEAR_END * bl.LINES, bl.LINES, None)
        return moment if moment <= start + (1.0 - first) * over else max(self.clock, start + over / 2)

    def slip_plan(self) -> tuple[float, float]:
        """How long the slip of acts 3 and 4 lasts, in line periods, and how far through it the small store runs dry.

        It is long enough for the words announcing it to be read before the
        small store runs dry, for the words that say it has run dry to be
        read while it still is, and never so quick as to stop the head.
        """
        first, share = dry_share(self.s.slip, self.s.store / 2)
        warned = (scene.reading_time(Act3.FALLING, self.pace) - Act3.NOTICE) * self.speed
        dry = (scene.reading_time(Act3.DRY, self.pace) + scene.CAPTION_OUT + scene.CAPTION_IN + 2 / self.fps) * self.speed
        return max(warned / first, dry / share, self.s.slip * math.pi / STEEPEST), first


class Capstone(ActScene):
    """The corrector at work on a wobbling tape, with no captions: `frames` pictures."""

    act = "capstone"

    def construct(self):
        self.store_stage(self.s.store, clock=0.0)
        for picture in range(1, self.s.frames + 1):
            self.run(self.s.lines)
            self.beat(f"picture {picture} done")


class Hook(ActScene):
    """The same tape twice at full speed: straight to the television, wobbling; through a corrector, steady."""

    act = "hook"
    WOBBLING = 3.0                # seconds of wobbling picture at the least; the pace stretches it
    EASE = 0.8                    # seconds for the wobble to die away
    PATHS = [("straight", "Straight from the tape", "early and late", style.SIGNAL),
             ("corrected", "Through a corrector", "on a steady beat", style.STEADY)]

    def construct(self):
        fast = ntsc.FH_HZ
        raster = MiniRaster(self.s.lines, picture=POST, afterglow=AFTERGLOW)
        self.tv = tv = SteadyTV(raster, self.deck)
        self.wobble_on()
        self.switch_at = math.inf                               # when the signal starts to go through the corrector
        path = bp.path_column(lambda tau: tau >= self.switch_at, box=tl.SOURCE, heading="To the television",
                              heading_y=tl.SOURCE.top + 0.31, specs=self.PATHS)
        # For the last words: a second television, fed straight from the same tape, wobbling on beside the steady one.
        raw = Deck(self.field)
        self.wobble_on(raw)
        self.raw_tv = SteadyTV(MiniRaster(self.s.lines, picture=POST, afterglow=AFTERGLOW), raw)
        beside = bp.beside_screen(self.raw_tv, here="Through a corrector")
        self.stage_of({"crt": CRTScreen(tv, layout.X_AXIS, layout.row_axis(tv.rows), -math.inf),
                       "video_title": overlay.VideoTitle(VIDEO_TITLE, VIDEO_SUBTITLE), "path": path, "beside": beside},
                      period=raster.period, clock=1.0, hidden=("beside",))
        self.set_speed(fast)
        self.open()
        self.say("A picture played back from a videotape, as in part 2: it wobbles.")
        self.linger(self.WOBBLING)
        self.run_to(self.most_bent(tv, self.clock))
        self.beat("wobbling")
        self.switch_at = at = self.moment_after(0.4)
        self.deck.calm(at, ramp=self.EASE * fast)
        self.say("Send the same signal through a time base corrector, and the picture holds still.")
        self.watch(until=at + (self.EASE + 0.6) * fast)
        self.beat("steady")
        # A steady picture at full speed does not move at all, so the last words are said over a comparison.
        self.say("How? Not by hurrying the late lines. By making every line wait.")
        self.linger(0.6, self.fade(path, 0.0))
        self.linger(0.6, self.fade(beside))
        self.watch()
        self.run_to(self.most_bent(self.raw_tv, self.clock))    # the still shows the uncorrected post at its most bent
        self.beat("make every line wait")
        self.close()


class Act1(ActScene):
    """Where part 2 left off: lines arrive early and late, the television paints them out of place, and a line can only wait."""

    act = "1"
    title = "1 \u00b7 Late lines, early lines"
    DONE = 0.02                   # line periods before a field ends: its last row has been painted, the next not begun

    def construct(self):
        lines, field = self.s.lines, self.field
        self.tv = tv = SteadyTV(MiniRaster(lines, picture=POST, afterglow=AFTERGLOW), self.deck)
        self.wobble_on()
        self.stage_of(screen_panels(tv), period=lines, clock=lines - self.lead_in)
        self.open()
        self.say("Slowed down, this is the trouble: lines come off the tape early or late.")
        self.watch(phase=0.6, every=1.0)
        self.beat("early or late")
        self.say("The television sweeps to a steady beat of its own, so each line lands out of place.")
        self.watch(phase=0.6, every=1.0)
        self.beat("out of place")
        self.say("That is what bends the post. To straighten it, every line must arrive on the beat.")
        self.watch(phase=field - self.DONE, every=field)        # every row painted, none half done
        self.beat("bent")
        self.say("No machine can hurry a line that is late. But any line can be made to wait.")
        self.watch(phase=0.6, every=1.0)
        self.beat("a line can wait")
        self.say("So hold every line back a little, then let each one go exactly on the beat.")
        self.watch(phase=0.6, every=1.0)
        self.beat("the plan")
        self.close()


class Act2(ActScene):
    """Make every line wait: each line goes into a store as it arrives and is let out again on a steady beat."""

    act = "2"
    title = "2 \u00b7 Make every line wait"

    def construct(self):
        stage = self.store_stage(self.s.store, hidden=("shelf", "signal_out", "screen", "gauge"))
        self.open()
        self.say("Here is the signal off the tape. Each line's sync pulse arrives early or late.")
        self.sweep()
        self.beat("off the tape")
        self.say("The corrector spots each sync pulse as it arrives, and puts that line into a store.")
        self.sweep(self.fade(stage.shelf))
        self.beat("into the store")
        self.say("It lets each line out again on a steady beat of its own.")
        self.sweep(self.fade(stage.signal_out))
        self.beat("out on the beat")
        self.say("A line that came early waits longer. A line that came late waits less.")
        self.sweep()
        self.beat("early waits longer")
        self.say("What comes out is the same signal, a moment later, with every line on the beat.")
        self.sweep()
        self.beat("the same signal")
        self.say("A television fed with it paints every row in its place.")
        self.sweep(self.fade(stage.screen))
        self.beat("in place")
        self.close()


class Act3(ActScene):
    """When the store runs dry: it is kept half full, the tape falls further behind than that, and the lateness gets through.

    The slip is one slow fall behind and back (`Deck.fall_behind`), so the
    machine ends where it would have been and the store half full again.
    How long it lasts is worked out from the words (`slip_plan`): run the toy
    faster or leave the words up longer and the slip is longer too, so that
    the store is dry while the caption that says so is being read.
    """

    act = "3"
    title = "3 \u00b7 When the store runs dry"
    NOTICE = 0.5                  # seconds between the words about the tape falling behind arriving and the fall beginning
    FALLING = "The reserve is only so big. Watch the tape fall further and further behind."
    DRY = "The store has run dry. Nothing is waiting, so each line leaves late, as it came."

    def construct(self):
        stage = self.store_stage(self.s.store, hidden=("gauge",))
        store, hold = self.store, self.s.store / 2
        self.open()
        self.say("This gauge shows how much is waiting in the store.")
        self.sweep(self.fade(stage.gauge))
        self.beat("the gauge")
        self.say("It is kept half full, so there is room for early lines and a reserve for late ones.")
        self.sweep()
        self.beat("half full")
        self.slip_start = start = self.moment_after(self.NOTICE)
        self.over, first = self.slip_plan()
        end = self.deck.fall_behind(start, self.s.slip, self.over)
        self.say(self.FALLING)
        self.watch(until=start + first * self.over)             # the fall alone has now used up the reserve
        self.say(self.DRY)
        self.run_to(self.worst_of_slip(start, self.over))
        self.beat("run dry")
        self.watch(until=start + (1.0 - first) * self.over)
        self.say("As the tape catches up, the store fills again and the lines are back on the beat.")
        self.watch(until=end)
        self.beat("filling again")
        # The rows painted while the store was dry stay on the small screen until they are painted again, a picture later.
        times = np.linspace(start, end, 2000)
        last_dry = float(times[np.flatnonzero(store.dry(times))[-1]])
        self.say(f"A store of {lines_word(self.s.store)}, kept half full, makes up for {lines_word(hold)} either way.")
        self.sweep(until=max(end, last_dry + self.s.lines + 1.0))
        self.beat("filled again")
        self.close()


class Act4(ActScene):
    """A bigger store: the same slip drains it but never runs it dry; and how big the stores of real correctors are."""

    act = "4"
    title = "4 \u00b7 A bigger store"
    SAME = "Here is the same slip again: the tape falls just as far behind."

    def construct(self):
        small, big = self.s.store, self.s.bigger
        self.store_stage(big)
        self.open()
        self.say(f"Give the corrector a bigger store: room for {figure(big)} lines in place of {figure(small)}.")
        self.sweep()
        self.beat("a bigger store")
        self.say("Still kept half full, it has a bigger reserve. Each line waits longer for its beat.")
        self.sweep()
        self.beat("waits longer")
        self.slip_start = start = self.moment_after(Act3.NOTICE)
        self.over, first = self.slip_plan()
        end = self.deck.fall_behind(start, self.s.slip, self.over)
        self.say(self.SAME)
        self.watch(until=start + first * self.over)             # where the small store ran dry
        self.say("The store drains, but never runs dry. Every line still leaves on the beat.")
        self.run_to(self.worst_of_slip(start, self.over))       # the moment the small store's still was taken
        self.beat("rides it out")
        self.watch(until=end)
        self.say("The bigger the store, the bigger the slip a corrector can make up for.")
        self.sweep()
        self.beat("full again")
        # Ampex TBC-6 manual (PAL edition, August 1985): 32 lines of store, p.24; correction range 28 lines, p.21.
        # A frame synchronizer is "a time-base corrector having a correction range of one field or one frame", and
        # drops or repeats a whole one when that runs out: Ampex, "Videotape Recording" (1986), pp.92-93.
        self.card_in(overlay.TableCard("How much can a corrector make up for?", ("Its store holds", "It makes up for"), [
            ("This toy's small store", lines_word(small), f"{lines_word(small / 2)} either way"),
            ("This toy's bigger store", lines_word(big), f"{lines_word(big / 2)} either way"),
            ("A studio corrector of 1985", "32 lines", "28 lines in all"),
            ("A frame synchronizer", "a whole picture", "a whole picture in all"),
        ]))
        # "Delay lengths range from one horizontal line time to several lines": Ampex (1986), p.81.
        self.say("Real correctors store anything from one line to a whole picture.")
        self.linger(6.0)
        self.beat("the real numbers")
        self.card_out()
        self.close()


class Act5(ActScene):
    """Patching a gap: the tape has lost part of a line outright, and the corrector fills it from the line before.

    The scratch comes round once in every sweep of the plots, so each sweep
    shows it once coming off the tape and once being sent on. It is laid on
    whichever line of the sweep keeps both of those clear of the plots'
    edges at the moment a still is taken (`gap_line`). First it wipes out
    the post; then, once the corrector is patching, a sync pulse and the
    colorburst after it.
    """

    act = "5"
    title = "5 \u00b7 Patching a gap"
    NOTICE = 0.5                  # seconds between the words about a change arriving and the change, at the least
    STILL = 0.95                  # how far through a sweep its stills are taken: later than usual, so that a gap is whole
    MARGIN = 0.04                 # line periods a gap must stand clear of the ends of what a still shows
    GAP = (0.44, 0.70)            # the part of each line the scratch wipes out, in line periods: the post and a little more
    SYNC = (0.97, 1.14)           # ...and then: the end of one line and the start of the next, sync pulse and colorburst

    def gap_line(self, part: tuple[float, float]) -> int:
        """Which line of the plots' sweep to lay a scratch on, so that a still shows it whole both coming in and going out.

        Going out it is at the same place in every sweep. Coming in it is
        earlier by as far as the machine runs ahead, give or take the wobble.
        """
        a, b = part
        lead, wobble, end = self.deck.lead, self.s.wobble, self.STILL * bl.LINES - self.MARGIN

        def slack(k: int) -> float:
            came = (k + a - lead - wobble) % bl.LINES
            return min(k + a - self.MARGIN, end - (k + b), came - self.MARGIN, end - (came + b - a + 2 * wobble))

        best = max(range(int(bl.LINES)), key=slack)
        if slack(best) < 0:
            raise ValueError(f"no line of the sweep shows a gap of {a:g} to {b:g} whole in both plots")
        return best

    def scratch(self, part: tuple[float, float], after: float, ending=None) -> tuple:
        """A scratch across `part` of a line, once every sweep, none of it off the tape before the time `after`.

        `ending` is the scratch it takes the place of, which stops as this
        one starts: nothing already seen is changed. Returns the new loss
        and the recorded moment its first sweep begins.
        """
        offset = self.gap_line(part) + part[0]
        first = offset if ending is None else min(offset, ending.s0 % bl.LINES)
        begin = bl.LINES * math.ceil((after + self.deck.lead + self.s.wobble - first) / bl.LINES)
        if ending is not None:
            ending.until = begin
        return self.deck.lose(begin + offset, begin + offset + part[1] - part[0], every=bl.LINES), begin

    def look(self, until: float | None = None) -> float:
        """Let the caption be read, then run on until the plots' sweep is all but across (and at least as far as `until`)."""
        return self.watch(phase=self.STILL * bl.LINES, every=bl.LINES, until=until)

    def construct(self):
        lines = self.s.lines
        self.store_stage(self.s.bigger)
        store = self.store
        self.open()
        # "A section of the previous line can be substituted for the section of the line affected by the dropout.
        # Since the two lines will tend to be similar, the substitution is nearly invisible": Ampex (1986), p.84.
        gap, begin = self.scratch(self.GAP, self.moment_after(self.NOTICE))
        self.say("A tape loses more than its timing. Here a scratch wipes out part of a line.")
        self.look(until=gap.s1 + 0.05)                          # the first of them has been sent on
        self.beat("a gap")
        self.say("It leaves the store on the beat, but still a gap. The post has pieces missing.")
        self.look(until=gap.s0 + lines)                         # a whole picture painted with the gaps in it
        self.beat("a hole")
        at = self.line_after(self.NOTICE)                       # at the start of a line: no gap is half patched
        store.mend(at)
        self.say("The corrector keeps the line it sent before, and patches the gap from that.")
        self.look(until=bl.LINES * math.ceil(at / bl.LINES) + 0.1)      # a sweep begun since: no gap in what is sent on
        self.beat("patched")
        self.say("A line and the one before it are nearly alike, so the patch hardly shows.")
        self.look(until=at + lines)                             # a whole picture painted since
        self.beat("hardly shows")
        # "Since the TBC always replaces the sync and burst of the recorded signal": Tektronix, NTSC Video
        # Measurements (2003), p.25.
        _, begin = self.scratch(self.SYNC, self.moment_after(self.NOTICE), ending=gap)
        self.say("Now the scratch takes out a sync pulse. The corrector sends a fresh one.")
        self.look(until=begin + 0.1)                            # a sweep with nothing but the new scratch in it
        self.beat("fresh sync")
        self.close()


class Act6(ActScene):
    """A steady picture: the television of act 1 again, the signal switched through the corrector, and back up to speed."""

    act = "6"
    title = "6 \u00b7 A steady picture"
    SPEEDING_UP = 7.0             # seconds, before the pace stretches it
    NOTICE = 1.0                  # seconds between the words about the corrector arriving and the switch, at the least
    CALM = 0.9                    # line periods for the wobble to be gone: within the vertical sync the switch is made in
    DONE = 0.02                   # line periods before a field ends: its last row has been painted, the next not begun
    SETTLE = 1.0                  # seconds the first words are up before the still of the bent post is taken

    def construct(self):
        lines, field, fast, slow = self.s.lines, self.field, ntsc.FH_HZ, self.s.hz
        self.tv = tv = SteadyTV(MiniRaster(lines, picture=POST, afterglow=AFTERGLOW), self.deck)
        self.wobble_on()
        # For the ending: a second television, fed straight from the same tape to the last.
        raw = Deck(field)
        self.wobble_on(raw)
        self.raw_tv = SteadyTV(MiniRaster(lines, picture=POST, afterglow=AFTERGLOW), raw)
        self.switch_at = math.inf
        panels = screen_panels(tv, signal_heading="Signal to the television")
        del panels["verdict"]                                   # in its place: which way the signal is going
        scale = overlay.SpeedScale(slow, fast)
        scale.set(slow)
        beside = bp.beside_screen(self.raw_tv)
        # The act begins so that a field ends just after its first words arrive: the still of the bent post is taken
        # there, and the switch can be made a field later, which is about when those words have been read.
        settle = self.SETTLE * self.speed + 2 * self.DONE
        stage = self.stage_of({**panels, "path": bp.path_column(lambda tau: tau >= self.switch_at), "speed": scale,
                               "beside": beside}, period=lines, clock=lines * math.ceil(1 + settle / lines) - self.lead_in - settle,
                              hidden=("speed", "beside"))
        self.open()
        self.say("Back to the television, fed straight from the tape. The post is bent.")
        bent = field * math.ceil((self.after(self.SETTLE) + self.DONE) / field)
        # The signal is switched through the corrector as a vertical sync begins, while nothing is being painted. What a
        # corrector that copes sends on is the tape with its wobble gone (its delay is left out: see the project plan).
        # The words that announce it wait for that moment, so that the switch comes just after them.
        self.switch_at = at = max(field * math.ceil(self.moment_after(self.NOTICE) / field), bent + field)
        self.run_to(bent - self.DONE)                           # every row painted, none half done
        self.beat("bent")
        self.run_to(at - (scene.CAPTION_OUT + scene.CAPTION_IN + self.NOTICE) * self.speed)
        self.deck.calm(at, ramp=self.CALM)
        self.say("Now the signal goes through the corrector first. Watch each row as it is painted.")
        self.watch(phase=0.6, every=1.0, until=at + 0.55 * lines)
        self.beat("row by row")
        self.say("Every line arrives on the beat, so every row lands in its place.")
        self.watch(until=at + lines - self.DONE)                # a whole picture painted since the switch
        self.beat("in place")
        self.say("Speed back up, and the picture is steady.")
        others = [panel for name, panel in stage.panels.items() if name not in ("crt", "speed")]
        self.linger(1.0, *(self.fade(panel, 0.0) for panel in others))
        self.linger(0.8, self.fade(scale))
        self.drive(self.SPEEDING_UP * self.pace, slow, fast, on_speed=scale.set)
        self.watch()
        self.beat("steady")
        # A steady picture at full speed does not move at all. The words that sum up are said over a comparison instead:
        # the same tape with no corrector, still wobbling, beside it.
        self.say("Beside it, the same tape with no corrector. The post still wobbles.")
        self.linger(0.8, self.fade(scale, 0.0))
        self.linger(0.8, self.fade(beside))
        self.watch()
        self.beat("side by side")
        # "VTR-TBC system signal-to-noise ratio is determined primarily by VTR performance": TBC-6 manual, p.21.
        self.say("It cannot make a noisy picture clean. It mends timing, and patches gaps.")
        self.watch()
        self.beat("what it mends")
        self.say("That is a time base corrector: a store, and a steady beat.")
        self.watch()
        self.beat("ending")
        self.close()


ACTS: dict[str, type[ActScene]] = {"capstone": Capstone, "hook": Hook, "1": Act1, "2": Act2, "3": Act3, "4": Act4,
                                   "5": Act5, "6": Act6}
ALL_ACTS = ("hook", "1", "2", "3", "4", "5", "6")


# ---------------------------------------------------------------- rendering

def run_record(args: argparse.Namespace) -> dict:
    """What a timing file says about the run that made it."""
    return {"lines": args.lines, "hz": args.hz, "pace": args.pace, **{name: getattr(args, name) for name in SIZES}}


def render_act(act: str, args: argparse.Namespace, out: Path) -> Path | None:
    """Render one act. Returns the finished video, or None in stills-only mode."""
    settings = scene.Settings(out=out, stem=output_stem(args, act), hz=args.hz, pace=args.pace, record=run_record(args),
                              lines=args.lines, frames=args.frames, **{name: getattr(args, name) for name in SIZES})
    return production.render_act(ACTS[act], settings, args.quality, args.media_dir, args.stills_only)


def render_side_by_side(args: argparse.Namespace, out: Path, acts) -> list[str]:
    """Render acts `args.jobs` at a time, each in its own process and media folder. Returns the failures."""
    options = ["--lines", str(args.lines), "--hz", repr(args.hz), "--pace", repr(args.pace), "--frames", str(args.frames),
               *(part for name in SIZES for part in (f"--{name}", repr(getattr(args, name)))),
               "--quality", args.quality, "--out", str(out)]
    return production.render_side_by_side(__file__, acts, args.jobs, options, args.media_dir, args.stills_only)


def main(argv=None) -> int:
    args = parse_args(argv)
    out = Path(args.out)
    problem = production.writable(out)
    if problem:
        print(f"error: cannot write to the output folder {out}: {problem}", file=sys.stderr)
        return 1

    acts = ALL_ACTS if args.act == "all" else (args.act,)
    videos = []
    if args.act == "all" and args.jobs > 1:
        failures = render_side_by_side(args, out, acts)
        if failures:
            print("error: " + "; ".join(failures), file=sys.stderr)
            return 1
        videos = [out / f"{output_stem(args, act)}.mp4" for act in acts]
    else:
        for act in acts:
            video = render_act(act, args, out)
            videos.append(video)
            print(video if video else out / "stills" / output_stem(args, act), flush=True)
    record = out / "beats" / f"{output_stem(args)}.json"
    if args.act == "all":
        print(production.write_combined_beats(out, [output_stem(args, act) for act in acts], output_stem(args),
                                              run_record(args)))
    production.warn_of_layout_problems(record)      # the files are written all the same: say so, and say where to look
    if args.act == "all" and not args.stills_only:
        try:
            print(join(videos, out / f"{output_stem(args)}.mp4"))
        except (OSError, subprocess.CalledProcessError) as exc:
            print(f"error: could not join the acts into one video: {exc}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
