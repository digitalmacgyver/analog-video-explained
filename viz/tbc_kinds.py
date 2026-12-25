#!/usr/bin/env python3
"""Kinds of time base corrector: what part 3's corrector cannot do, and the three ways round it (Manim).

Appendix A of the series. Part 3's corrector is a store and a steady beat,
and it copes with a tape that slips and catches up. Here the tape keeps
losing time, and any small store runs dry for good. There are three ways
out, and they are the kinds of corrector there are: steer the tape machine,
so that a few lines of store are enough (the studio time base corrector);
store a whole picture, and now and then send one twice or leave one out
(the frame synchronizer); or record the signal as it comes and correct it
afterwards, with the whole recording to look through (software). It ends on
a ladder that sorts them by how much they store. The errors are made far
bigger than real ones so they can be seen. Nothing stops moving while it is
on screen: captions change over it.

USAGE
    ./venv/bin/python viz/tbc_kinds.py [options]

OPTIONS
    --lines N        Lines per frame in the miniature picture. Odd, from 5 to 63.
                     Default 9.
    --hz F           Lines sent on per second of video. Any number greater than
                     zero, fractions allowed. Default 0.5 (a line every two seconds).
                     Act 3 runs a picture, not a line, in that time.
    --pace F         How long each sentence, card and idea stays up, as a multiple of
                     bare reading time. Default 1.5; 1.0 is brisk, 2.0 is leisurely.
                     Any number greater than zero. The file name carries the pace,
                     so cuts can sit side by side.
    --wobble F       The most a line is early or late in the tape's everyday wobble,
                     in line periods. More than 0, at most 0.2. Default 0.12.
    --store F        Acts 1 and 2 and the opening: how many lines the corrector's
                     store has room for. From 0.5 to 2. Default 1. It is kept half
                     full, as in part 3.
    --drift F        How slow the tape machine runs, as a share of its proper speed.
                     From 0.1 to 0.25. Default 0.2: every line comes a fifth of a
                     line later than the one before, and one picture in five is
                     sent twice in act 3.
    --act NAME       Which part to render: all, hook, 1, 2, 3, 4, 5 or capstone.
                     Default all (every act, joined into one video). "capstone" is
                     the store of whole pictures at work with no captions, for looping.
    --frames K       Pictures to send in the capstone. Default 2.
    --quality Q      draft (854x480, 15 fps), low (854x480, 30), medium (1280x720, 30),
                     high (1920x1080, 60) or 4k (3840x2160, 60). Default high.
    --out DIR        Where finished files go.
                     Default /wintmp/analog_video/blog/tbc_kinds
    --media-dir DIR  Manim's working folder. Default ./media. Give each of several
                     simultaneous runs its own.
    --jobs N         With --act all: render N acts at a time, each in its own process
                     and its own folder under the media folder. Default 1.
    --stills-only    Skip the video; write one PNG at the end of every beat instead.
                     Fast, for checking layout.
    -h, --help       Show this text.

OUTPUT
    DIR/tbc_kinds[_PART][_linesN][_hzF][_paceF][_wobbleF][_storeF][_driftF][_QUALITY].mp4
                                            PART is hook, act1 ... act5 or capstone; the
                                            other pieces appear only when not the default
    DIR/stills/<same name>/NN_<beat>.png    one still per beat (the folder is emptied first)
    DIR/beats/<same name>.json              caption and time of every beat

EXAMPLES
    ./venv/bin/python viz/tbc_kinds.py                      # the whole video, 1080p60
    ./venv/bin/python viz/tbc_kinds.py --quality draft      # a quick look
    ./venv/bin/python viz/tbc_kinds.py --act 3 --drift 0.1 --quality medium
                                                            # a tape that loses time half as fast
    ./venv/bin/python viz/tbc_kinds.py --act 2 --stills-only --quality medium
                                                            # one act's stills, to check layout
    ./venv/bin/python viz/tbc_kinds.py --act capstone --frames 12

Design, storyboard and sources: viz/tbc_kinds_project_plan.md
"""

from __future__ import annotations

import argparse
import math
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from avlib import layout, ntsc, overlay, production, scene, style, tape_scene  # noqa: E402
from avlib import tape_layout as tl  # noqa: E402
from avlib import tape_panels as tp  # noqa: E402
from avlib import tbc_kinds_layout as kl  # noqa: E402
from avlib import tbc_kinds_panels as kp  # noqa: E402
from avlib import tbc_layout as bl  # noqa: E402
from avlib import tbc_panels as bp  # noqa: E402
from avlib.crt import CRTScreen  # noqa: E402
from avlib.production import QUALITIES, join  # noqa: E402
from avlib.raster import POST, LineLoop, MiniRaster  # noqa: E402
from avlib.scene import reading_time  # noqa: E402
from avlib.tape import SteadyTV  # noqa: E402
from avlib.tape_scene import AFTERGLOW, wobble_parts  # noqa: E402
from avlib.tbc import Store  # noqa: E402
from avlib.tbc_kinds import Capture, Machine, PictureStore, Program  # noqa: E402

DEFAULT_OUT = "/wintmp/analog_video/blog/tbc_kinds"
NAME = "tbc_kinds"
ACT_CHOICES = ("all", "hook", "1", "2", "3", "4", "5", "capstone")
VIDEO_TITLE = "Kinds of time base corrector (TBC)"
VIDEO_SUBTITLE = "Analog video from the ground up \u00b7 Appendix A"
MAX_LINES = 63                # beyond this a row is only a few pixels tall
DEFAULT_HZ = 0.5              # a line every two seconds: slow enough to see what is coming next
DEFAULT_PACE = 1.5            # each sentence stays up half as long again as bare reading time
SIZES = {"wobble": 0.12, "store": 1.0, "drift": 0.2}        # how big each thing is unless told otherwise
CATCH_UP = 1.0                # a steered machine runs this many times as much too fast as it had run too slow


# ---------------------------------------------------------------- arguments

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="tbc_kinds.py", add_help=False)
    parser.add_argument("-h", "--help", action=production.header_action(__doc__), nargs=0)
    parser.add_argument("--lines", type=production.odd_lines(MAX_LINES), default=9)
    parser.add_argument("--hz", type=production.positive("hz"), default=DEFAULT_HZ)
    parser.add_argument("--pace", type=production.positive("pace"), default=DEFAULT_PACE)
    parser.add_argument("--wobble", type=production.between("wobble", 0.0, 0.2), default=SIZES["wobble"])
    parser.add_argument("--store", type=production.between("store", 0.5, 2.0, low_ok=True), default=SIZES["store"])
    parser.add_argument("--drift", type=production.between("drift", 0.1, 0.25, low_ok=True), default=SIZES["drift"])
    parser.add_argument("--act", choices=ACT_CHOICES, default="all")
    parser.add_argument("--frames", type=production.count("frames"), default=2)
    parser.add_argument("--jobs", type=production.count("jobs"), default=1)
    parser.add_argument("--quality", choices=tuple(QUALITIES), default="high")
    parser.add_argument("--out", default=DEFAULT_OUT)
    parser.add_argument("--media-dir", default="media")
    parser.add_argument("--stills-only", action="store_true")
    return parser


def parse_args(argv=None) -> argparse.Namespace:
    return build_parser().parse_args(argv)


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


def tear_drift(drift: float, lines: int, speed: float, crawl: float = 0.6) -> float:
    """The drift nearest `drift` that tears a picture shown at `speed` lines a second in a way the eye can follow.

    At full speed thousands of the miniature's pictures go by each second.
    A tape that loses a whole number of lines in the course of each picture
    tears every picture the same way, so the tear stands still; a shade
    more than a whole number, and it crawls sideways, `crawl` picture
    widths a second. Any other drift is a blur.
    """
    whole = max(1, round(drift * lines))
    return (whole + crawl * lines / speed) / lines


# ------------------------------------------------------------------- scenes

class ActScene(tape_scene.ActScene):
    """An act of this appendix: the tape chapters' engine (`avlib.tape_scene`), with the stages of `avlib.tbc_kinds_panels`."""

    ON = 10                       # pictures before time 0 that the everyday wobble began: long since at its full size
    NEAR_END = 0.85               # how far through a sweep of the plots a still is taken, so that most of it is drawn
    NOTICE = 0.5                  # seconds between words that announce a change arriving and the change beginning

    def wobble_on(self, machine: Machine) -> None:
        """The tape's everyday wobble, on since long before the act begins."""
        start = -self.ON * self.s.lines
        machine.wobble(start, wobble_parts(self.s.wobble, self.field, start), ramp=1.0)

    def arrives_for(self, words: str, earliest: float, phase: float, every: float, speed: float | None = None) -> float:
        """When an act's first words should arrive, at or after `earliest`, to have just been read as a landmark comes round.

        The landmark is the clock at `phase` within each `every` line
        periods. An act that opens like this spends no time waiting for its
        first still.
        """
        speed = self.speed if speed is None else speed
        reading = (reading_time(words, self.pace) + 1 / self.fps) * speed
        return self._moment(earliest + reading, phase, every, None) - reading

    def reading(self, words: str) -> float:
        """How far the clock runs between now and `words`, said next, having been read: in line periods."""
        return (self._reading_left() + scene.CAPTION_OUT + scene.CAPTION_IN + reading_time(words, self.pace)
                + 1 / self.fps) * self.speed

    # -- part 3's store, fed by a machine that can drift and be steered

    def store_stage(self, clock: float, hidden=(), drift_from: float | None = None, ramp: float = 1.0) -> scene.PanelStage:
        """Put part 3's corrector on stage, kept half full, with a gauge for its machine's speed.

        With `drift_from` the machine runs slow from that moment, having
        taken `ramp` line periods to slow down.
        """
        room = self.s.store
        self.machine = Machine(self.field, lead=room / 2)
        self.wobble_on(self.machine)
        if drift_from is not None:
            self.machine.drift(drift_from, self.s.drift, ramp=ramp)
        self.store = Store(self.machine, room)
        recording = LineLoop(picture=POST)
        self.tv = SteadyTV(MiniRaster(self.s.lines, picture=POST, afterglow=AFTERGLOW), self.store, recording=recording)
        return self.stage_of(kp.store_panels(self.store, self.tv, recording, CATCH_UP * self.s.drift), period=1.0,
                             clock=clock, hidden=hidden)

    def sweep(self, *changes, until: float | None = None) -> float:
        """Let the caption be read, then run on until the plots' sweep is nearly across (and at least as far as `until`)."""
        return self.watch(*changes, phase=self.NEAR_END * bl.LINES, every=bl.LINES, until=until)

    def look(self, *changes, until: float | None = None, sweep: float = bl.LINES, least: float = 0.4) -> float:
        """Let the caption be read (and the clock reach `until`), then run on only if the plots have too little drawn.

        The plots are swept every `sweep` line periods. A still is worth
        taking once `least` of a sweep is drawn; this waits for that and no
        longer, where `sweep()` waits for the sweep to be nearly across.
        """
        need = (self._reading_left() + 0.5 / self.fps) * self.speed if self._caption is not None else 0.0
        earliest = max(self.clock + need, self.clock if until is None else until)
        short = least * sweep - earliest % sweep
        return self.watch(*changes, until=earliest + max(short, 0.0))

    # -- a store of whole pictures

    OPENING_SWEEP = 3             # sweeps of the pictures stage before the act opens: the drift is long under way
    SPARE = 0.5                   # lines of room in the picture store beyond the most it ever holds

    def pictures_stage(self, words: str | None = None, hidden=(), slow: bool = True) -> scene.PanelStage:
        """Put a store of whole pictures on stage, fed by a machine nobody steers; a picture goes by as a line did.

        The machine runs slow from the start unless `slow` is false: then it
        keeps time until the act gives it a drift. `words` is what the act
        says first: the clock starts so that they have just been read as the
        first sweep is nearly across.
        """
        lines, drift = self.s.lines, self.s.drift
        self.size = size = float(lines)                         # lines in a picture
        self.sweep_len = sweep = kl.PICTURES * size             # line periods across the three plots
        speed = self.s.hz * lines
        self.machine = Machine(self.field)
        self.wobble_on(self.machine)
        if slow:
            self.machine.drift(0.0, drift)
        self.store = PictureStore(self.machine, picture=size, room=(1 + drift) * size + self.SPARE)
        self.tv = SteadyTV(MiniRaster(lines, picture=POST, afterglow=AFTERGLOW), self.store)
        begins = self.OPENING_SWEEP * sweep
        arrives = begins if words is None else self.arrives_for(words, begins, self.NEAR_END * sweep, sweep, speed)
        first = math.floor(float(self.machine.tape_time(sweep * math.floor(arrives / sweep))) / size)
        label = lambda j: str(j - first) if j > first else ""   # noqa: E731  (1 is the first whole picture of the first sweep)
        stage = self.stage_of(kp.pictures_panels(self.store, self.tv, label), period=size, clock=arrives, hidden=hidden)
        self.set_speed(speed)
        stage.seek(arrives - (0.0 if words is None else self.lead_in))
        return stage

    def sweep_pictures(self, *changes, until: float | None = None) -> float:
        return self.watch(*changes, phase=self.NEAR_END * self.sweep_len, every=self.sweep_len, until=until)

    def look_at_pictures(self, *changes, until: float | None = None, least: float = 0.5) -> float:
        return self.look(*changes, until=until, sweep=self.sweep_len, least=least)

    def trial(self, *drifts) -> PictureStore:
        """A store like the one on stage, its machine given these changes of speed [(start, slow)]: to ask what would happen."""
        machine = Machine(self.field)
        self.wobble_on(machine)
        for start, slow in drifts:
            machine.drift(start, slow)
        return PictureStore(machine, picture=self.size, room=self.store.room)

    def change_for(self, wanted, earliest: float, show_from: float, drifts, slow: float) -> tuple[float, int]:
        """When to change the machine's speed so that what the words are about happens as soon as they can be up.

        The machine, whose changes of speed so far are `drifts`, is to run
        at `1 - slow` from some moment at or after `earliest`. Which moment
        decides which picture of the beat first shows the thing wanted
        (`wanted(store, slot)`) beginning at or after `show_from`. Moments a
        quarter of a picture apart are tried over one sweep; the one that
        shows it soonest is returned, with the slot that shows it.
        """
        best = None
        for step in range(4 * int(kl.PICTURES)):
            at = earliest + step * self.size / 4
            store = self.trial(*drifts, (at, slow))
            slot = self.slot_to_show(lambda k: wanted(store, k), max(at, show_from))
            if best is None or slot < best[1]:
                best = (at, slot)
        return best

    def slot_to_show(self, wanted, earliest: float, within: int = 500) -> int:
        """The first picture of the beat, beginning at or after `earliest`, of which `wanted(slot)` is true.

        It is never the first of a sweep: what it is to be compared with,
        the picture before it, is then on show beside it.
        """
        first = math.ceil(earliest / self.size - 1e-9)
        for slot in range(first, first + within):
            if wanted(slot) and slot % int(kl.PICTURES) >= 1:
                return slot
        raise ValueError(f"nothing to show in the {within} pictures after {earliest:g}")


class Capstone(ActScene):
    """The store of whole pictures at work on a tape that runs slow, with no captions: `frames` pictures."""

    act = "capstone"

    def construct(self):
        self.pictures_stage()
        for picture in range(1, self.s.frames + 1):
            self.run(self.s.lines)
            self.beat(f"picture {picture} sent")


class Hook(ActScene):
    """Part 3's corrector at full speed: steady, until the tape begins to lose time; then the store is dry and the picture tears.

    Beside the screen is the store's gauge. At full speed the everyday
    wobble makes its marker tremble about half full; when the tape slows
    it drops to empty and stays there.

    The machine is at its slow speed within one picture. While it is
    still slowing, every picture is torn differently from the last, and at
    thousands of pictures a second that is a screen that flashes: half a
    second of it failed the flash check (`tools/qa/flashes.py`). So the
    picture goes from steady to torn in one step, and then crawls.
    """

    act = "hook"
    STEADY = 3.0                  # seconds of steady picture at the least; the pace stretches it
    EASE = 1.0                    # pictures the machine takes to slow down: no more, or the screen flashes meanwhile
    CRAWL = 0.6                   # picture widths a second the torn picture drifts sideways once the machine has slowed
    TORN = 1.2                    # seconds after it has slowed that the still of the torn picture is taken, at the least
    TAPES = [("keeps", "Keeps time", "slips, and catches up", style.TEXT),
             ("loses", "Loses time", "always a little slow", style.TEXT)]
    SLOW = "But let the tape run a little slow, all the time, and the store runs dry for good."

    def construct(self):
        fast = ntsc.FH_HZ
        raster = MiniRaster(self.s.lines, picture=POST, afterglow=AFTERGLOW)
        self.machine = Machine(self.field, lead=self.s.store / 2)
        self.wobble_on(self.machine)
        self.store = Store(self.machine, self.s.store)
        self.tv = tv = SteadyTV(raster, self.store, recording=LineLoop(picture=POST))
        self.drift_at = math.inf                                # when the machine begins to run slow
        tape = tp.ChipColumn("tape", kl.HOOK_TAPE, "The tape", self.TAPES,
                             lambda tau: "loses" if tau >= self.drift_at else "keeps", heading_y=kl.HOOK_TAPE.top + 0.31,
                             pitch=tp.ChipColumn.CHIP_HEIGHT + kl.HOOK_TAPE_GAP)
        self.stage_of({"crt": CRTScreen(tv, layout.X_AXIS, layout.row_axis(tv.rows), -math.inf),
                       "video_title": overlay.VideoTitle(VIDEO_TITLE, VIDEO_SUBTITLE), "tape": tape,
                       "gauge": bp.store_gauge(self.store, kl.HOOK_GAUGE)}, period=raster.period, clock=1.0)
        self.set_speed(fast)
        self.open()
        self.say("Part 3's time base corrector: a store, a steady beat, and the picture holds still.")
        self.linger(self.STEADY)
        self.beat("steady")
        self.drift_at = start = self.moment_after(self.NOTICE)
        self.slow = tear_drift(self.s.drift, self.s.lines, fast, self.CRAWL)
        self.machine.drift(start, self.slow, ramp=self.EASE * self.s.lines)
        self.say(self.SLOW)
        self.watch(until=start + self.EASE * self.s.lines + self.TORN * fast)
        self.beat("torn")
        self.say("There are three ways out, and each is a kind of time base corrector.")
        self.watch()
        self.beat("three ways out")
        self.close()


class Act1(ActScene):
    """A tape that keeps losing time: the machine runs slow and stays slow, and part 3's store runs dry for good."""

    act = "1"
    title = "1 \u00b7 A tape that keeps losing time"

    FIRST = "Part 3's corrector, with one new gauge: the tape machine's speed."

    def construct(self):
        arrives = self.arrives_for(self.FIRST, 2 * bl.LINES, self.NEAR_END * bl.LINES, bl.LINES)
        stage = self.store_stage(clock=arrives - self.lead_in, hidden=("machine",))
        machine, hold = self.machine, self.s.store / 2
        self.open()
        self.say(self.FIRST)
        self.sweep(self.fade(stage.machine))
        self.beat("the machine's speed")
        self.drift_at = start = self.moment_after(self.NOTICE)
        machine.drift(start, self.s.drift)
        self.dry_at = machine.dry_from(hold, self.s.wobble)     # dry from then on, whatever the wobble is doing
        self.say("Now the machine runs a little slow, and stays slow. The store drains.")
        self.watch(until=self.dry_at)
        self.say("It has run dry, and stays dry. A bigger store would only have lasted longer.")
        self.look()
        self.beat("run dry")
        self.say("Every line now leaves later than the last, and the picture slides sideways.")
        self.look(until=self.dry_at + self.field)               # a field's rows painted since: each further over
        self.beat("sliding")
        self.close()


class Act2(ActScene):
    """Steer the tape machine: given the corrector's beat, it makes up what it lost and holds its own speed to it.

    The act opens on act 1's trouble: the machine slow, the store draining,
    and dry by the time the first words have been read. The machine then
    runs fast for exactly as long as it takes to make up the time it lost
    (`Machine.steer`), and ends in step with the store half full: what is
    left for the store is the everyday wobble, as in part 3.
    """

    act = "2"
    title = "2 \u00b7 Steer the tape machine"
    RAMP = 1.0                    # line periods the machine takes to change speed
    SLOWED = 0.05                 # line periods it took to slow down, before the act opens
    DRY = 0.3                     # line periods the store has been dry when the first still is taken, at the least
    PLAN = "One way out: give the machine the corrector's beat, and make it keep time to it."

    def construct(self):
        hold, wobble, drift = self.s.store / 2, self.s.wobble, self.s.drift
        slowed = Machine(self.field, lead=hold)                 # the same machine, to ask when its store runs dry
        slowed.drift(0.0, drift, ramp=self.SLOWED)
        dry = slowed.dry_from(hold, wobble) + self.DRY
        reading = (reading_time(self.PLAN, self.pace) + 1 / self.fps) * self.speed
        arrives = max(dry - reading, self.lead_in + 2 * self.SLOWED)        # slow already as the curtain lifts
        self.store_stage(clock=arrives - self.lead_in, drift_from=0.0, ramp=self.SLOWED)
        machine = self.machine
        self.open()
        self.say(self.PLAN)
        self.look(until=dry)
        self.beat("dry again")
        # "The playback timing of the VTR is adjusted so that the average delay through the TBC is half the total
        # available": Ampex (1986), p.81.
        self.steer_at = start = self.moment_after(self.NOTICE)
        self.steer_end = end = machine.steer(start, gain=CATCH_UP * drift, ramp=self.RAMP)
        self.say("It runs fast until it has made up the time it lost, and the store fills again.")
        fast = self._moment(max(self.clock, start + self.RAMP), self.NEAR_END * bl.LINES, bl.LINES, None)
        self.run_to(fast if fast < end - self.RAMP else max(self.clock, (start + end) / 2))
        self.beat("catching up")
        self.watch(until=end)
        self.say("Back in step, with the store half full: just where part 3 kept it.")
        self.watch()
        self.beat("in step")
        self.say("The wobble is still there. But it only swings to and fro, and the store soaks it up.")
        self.look(until=end + self.s.lines + 1.0)               # every row of the small screen painted since
        self.beat("soaks up the wobble")
        # "Delay lengths range from one horizontal line time to several lines": Ampex (1986), p.81.
        self.say("With the machine steered, a store of a few lines is plenty.")
        self.watch()
        self.beat("a few lines is plenty")
        self.say("This is the studio time base corrector. It works only if the machine takes orders.")
        self.look()
        self.beat("only if it takes orders")
        self.close()


class Act3(ActScene):
    """Store a whole picture: with no say over the source, send a picture twice when nothing new is ready, or leave one out.

    Sped up so that a picture goes by in the time a line did. The tape keeps
    time at first, and pictures go out as they came in, one picture later.
    Then it runs slow, the store drains, and a picture goes out twice; then
    it is made to run fast, the store fills, and a picture is left out; then
    the signal stops, and the last good picture goes on being sent. Each
    still is taken at a moment the model names (`PictureStore.again`,
    `skipped`).
    """

    act = "3"
    title = "3 \u00b7 Store a whole picture"
    SHOWN = 0.7                   # how far through a picture's turn its still is taken
    GAP = 2.6                     # pictures the signal is lost for, at the least
    GAP_SHOWN = 2.0               # pictures of the sweep on show, at the least, in the still of the signal lost
    REFILLED = 0.4                # of a picture: the store holds more than this in the still of it full again
    FIRST = "Some sources take no orders. For those, the corrector stores whole pictures."
    SLOW = "Now the tape runs slow. Pictures arrive slower than they leave: the store drains."
    TWICE = "With nothing new ready, it sends the last whole picture a second time."
    FAST = "A source that runs fast fills the store instead. Then one picture is left out."
    STOPS = "If the signal stops, the corrector keeps sending the last good picture."

    def construct(self):
        stage = self.pictures_stage(self.FIRST, hidden=("sent", "level", "gauge"), slow=False)
        store, size, sweep, drift = self.store, self.size, self.sweep_len, self.s.drift
        notice, swap = self.NOTICE * self.speed, (scene.CAPTION_OUT + scene.CAPTION_IN) * self.speed
        self.open()
        self.say(self.FIRST)
        self.sweep_pictures()
        self.beat("pictures off the tape")
        self.say("It sends them on at its own steady beat, one whole picture after another.")
        self.look_at_pictures(self.fade(stage.sent))
        self.beat("sent on the beat")
        # Now the machine runs slow, and a picture goes out twice: the first to do so once the words about the
        # store draining have been read, and those about it can be up.
        again = lambda store, k: store.again(k)                 # noqa: E731
        show_from = self.clock + self.reading(self.SLOW) + swap + notice
        self.drift_at, slot = self.change_for(again, self.moment_after(self.NOTICE), show_from, [], drift)
        self.machine.drift(self.drift_at, drift)
        store.forget()
        self.repeat_slot = slot
        self.say(self.SLOW)
        self.watch(self.fade(stage.level), self.fade(stage.gauge), until=slot * size - notice - swap)
        self.beat("draining")
        self.say(self.TWICE)
        self.run_to((slot + self.SHOWN) * size)
        self.beat("sent twice")
        # A picture is a thirtieth of a second: SMPTE 170M-2004, Table 3, p.13 (frame period 33.3667 ms).
        self.say("That refills the store. The cost: one picture shown twice, a thirtieth of a second.")
        self.watch(phase=self.SHOWN * size, every=size, ok=lambda tau: float(store.waiting(tau)) > self.REFILLED * size)
        self.beat("full again")
        # Now the machine runs as much too fast as it ran too slow: the store fills, and a picture is passed over.
        left_out = lambda store, k: store.skipped(k) == 1       # noqa: E731
        show_from = self.clock + self.reading(self.FAST) - self.SHOWN * size
        self.fast_at, slot = self.change_for(left_out, self.moment_after(self.NOTICE), show_from,
                                             [(self.drift_at, drift)], -drift)
        self.machine.drift(self.fast_at, -drift)
        store.forget()
        self.skip_slot = slot
        self.say(self.FAST)
        self.watch(until=(slot + self.SHOWN) * size)
        self.beat("left out")
        # Then nothing arrives at all, for long enough to read the words that say so.
        up = self.moment_after()
        start = up + notice
        read = up + (reading_time(self.STOPS, self.pace) + 2 / self.fps) * self.speed
        end = max(start + self.GAP * size, read + 0.3 * size)
        still = end - 0.2 * size                                # the still: taken just before the signal comes back
        phase = still % sweep                                   # it is to have some of the gap on show, and its end
        if not self.GAP_SHOWN * size <= phase <= sweep - 0.5 * size:
            end += (self.GAP_SHOWN * size - phase) % sweep
        self.gap = (start, end)
        store.lose(*self.gap)
        self.say(self.STOPS)
        self.watch(until=end - 0.2 * size)
        self.beat("last good picture")
        # "A synchronizer may be thought of as a time-base corrector having a correction range of one field or one
        # frame ... it cannot be assumed that the synchronizer has any influence over the average timing of the input
        # video": Ampex (1986), p.92. "...will present the last good frame stored within it": p.93.
        self.say("This is the frame synchronizer: every line on the beat, whatever its source does.")
        self.look_at_pictures(until=end + size, least=0.3)
        self.beat("frame synchronizer")
        self.close()


class Act4(ActScene):
    """Correct it afterwards: the signal is recorded as it came, and a program redraws each line onto an even grid.

    The recording's lines are long (the tape ran slow) and uneven (a slow
    swing, nine lines long). First it is seen arriving. Then the program
    starts (`Program.start`): it takes four lines at a time, finds their
    sync pulses (slowly the first time, while the words about it are read),
    then redraws each line between two marks of the grid.
    """

    act = "4"
    title = "4 \u00b7 Correct it afterwards"
    SWING = (0.2, 9.0, 0.4)       # the recording's unevenness: lines early or late at most, line periods a swing, phase
    SCAN = 1.0                    # line periods of the clock the program spends finding a stretch's sync pulses
    BEFORE = 3                    # stretches of recording before the act opens
    FIRST_REDRAWN = 3.4           # lines of the first stretch redrawn in the still of it, at the least
    REDRAWN = 1.5                 # lines of a stretch redrawn in any later still, at the least
    FIRST = "A third way: correct nothing yet. Record the signal as it comes, wobble and all."
    FIND = "Later, a program finds every sync pulse in it: the later ones too. All are there."

    def redrawing(self, *changes, least: float | None = None) -> float:
        """Let the caption be read, then run on until at least `least` lines of the stretch in hand have been redrawn."""
        least, program = self.REDRAWN if least is None else least, self.program
        need = (self._reading_left() + 0.5 / self.fps) * self.speed if self._caption is not None else 0.0
        tau = self.clock + need
        if program.grid(tau) - program.first_line(tau) < least:
            tau = program.redraws_from(tau) + least
        return self.watch(*changes, until=tau)

    def construct(self):
        self.machine = machine = Machine(self.field)
        machine.wobble(-self.ON * self.s.lines, [self.SWING], ramp=1.0)
        machine.drift(0.0, self.s.drift)
        self.capture = Capture(machine)
        self.program = program = Program(self.capture, lines=kl.GRID_LINES, scan=self.SCAN, width=kl.RECORDED,
                                         before=kl.BEFORE)
        # When things happen is worked out before the act opens, since the recording slides to rest on the stretch
        # the program takes first. The program starts a moment after the words about it are up; it takes as long
        # over its first search as they take to read; and it begins to redraw a moment after the next can be up.
        notice, swap = self.NOTICE * self.speed, (scene.CAPTION_OUT + scene.CAPTION_IN) * self.speed
        read = lambda words: (reading_time(words, self.pace) + 3 / self.fps) * self.speed      # noqa: E731
        arrives = self.BEFORE * program.period
        recorded = arrives + read(self.FIRST)                   # the first words have been read
        begins = recorded + swap + notice
        found = begins - notice + read(self.FIND)
        self.redraws_at = found + swap + notice
        program.start(begins, first_scan=self.redraws_at - begins)
        stage = self.stage_of(kp.recording_panels(program, LineLoop(picture=POST)), period=program.period,
                              clock=arrives - self.lead_in, hidden=("steps", "joins", "grid"))
        self.open()
        self.say(self.FIRST)
        self.watch(until=recorded)
        self.beat("the recording")
        self.say(self.FIND)
        self.watch(self.fade(stage.steps), until=found)
        self.beat("every sync pulse")
        self.say("Then it redraws each line between two marks of an evenly spaced grid.")
        self.redrawing(self.fade(stage.joins), self.fade(stage.grid), least=self.FIRST_REDRAWN)
        self.beat("onto the grid")
        self.say("Long or short, each line is squeezed or stretched until it fits its place exactly.")
        self.redrawing()
        self.beat("squeezed and stretched")
        self.say("It can, because it knows where the next line starts before it draws this one.")
        self.redrawing()
        self.beat("looking ahead")
        self.say("The store is the whole recording. No television is waiting, so it cannot run dry.")
        self.redrawing()
        self.beat("software")
        self.close()


class Act5(ActScene):
    """The ladder: the kinds of corrector side by side, smallest store first; and where "line, 2D, 3D, adaptive" belong.

    Before the card and after it, part 3's corrector is at work with its
    machine in step: the store and the beat that every rung has.
    """

    act = "5"
    title = "5 \u00b7 The ladder"
    RUNGS = ["The first correctors could hold a line back by only a sliver.",
             "A studio corrector stores a few lines, and has its machine steered.",
             "A frame synchronizer stores a whole picture, and lets its source run free.",
             "Software stores the whole recording, and corrects it afterwards."]
    LOOK = 2.0                    # seconds the whole ladder stays up once its last words have been read

    def construct(self):
        self.store_stage(clock=2 * bl.LINES - self.lead_in)
        self.open()
        self.say("Every one of them is part 3's idea: a store, and a steady beat.")
        self.look()
        self.beat("a store and a beat")
        card = kp.LadderCard()
        self.card_in(card)
        self.say("They differ in how much they store, and in whether the machine is steered.")
        self.beat("the ladder")
        for rung, words in enumerate(self.RUNGS, start=1):
            self.say(words)
            self.card_more()
            self.beat(f"rung {rung}")
        self.linger(self.LOOK)
        self.card_out()
        self.say("\u201cLine\u201d, \u201c2D\u201d, \u201c3D\u201d, \u201cadaptive\u201d: those are ways to separate color. See Appendix B2.")
        self.look()
        self.beat("appendix c")
        self.close()


ACTS: dict[str, type[ActScene]] = {"capstone": Capstone, "hook": Hook, "1": Act1, "2": Act2, "3": Act3, "4": Act4, "5": Act5}
ALL_ACTS = ("hook", "1", "2", "3", "4", "5")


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
