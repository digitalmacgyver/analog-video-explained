#!/usr/bin/env python3
"""Sending the picture through the air: how a television signal rides a radio wave from a station to a set (Manim).

Appendix E of the series. Part 1's picture signal lives on a wire. To cross
the air it is put on a much faster wave, the carrier, and sets how strong
that wave is from moment to moment: the outline of the carrier is the
picture signal, upside down. Every station has a carrier of its own speed
and a slot of the dial around it, its channel; a tuner lets one slot
through. Inside a slot the picture, the color and the sound each have their
place. A television runs it all backward. The toy carrier makes a few dozen
waves in a line where a real one makes thousands, so that the waves and
their outline can both be seen. Nothing stops moving while it is on screen:
captions change over it.

USAGE
    ./venv/bin/python viz/rf_broadcast.py [options]

OPTIONS
    --lines N        Lines per frame in the miniature picture. Odd, from 5 to 63.
                     Default 9.
    --hz F           Lines of picture signal per second of video. Any number greater
                     than zero, fractions allowed. Default 0.5 (a line every two seconds).
    --pace F         How long each sentence, card and idea stays up, as a multiple of
                     bare reading time. Default 1.5; 1.0 is brisk, 2.0 is leisurely.
                     Any number greater than zero. The file name carries the pace,
                     so cuts can sit side by side.
    --cycles F       Waves the toy carrier of channel 2 makes in one line of picture.
                     From 8 to 60. Default 30. The other channels' carriers are faster
                     in the proportion of the real ones. (A real one makes about 3,500.)
    --swing F        Act 3: how far the sound nudges its carrier along the dial, in
                     megahertz. More than 0, at most 0.3. Default 0.1, which is four
                     times life size (the real figure is 0.025) so that it can be seen.
    --act NAME       Which part to render: all, hook, 1, 2, 3, 4 or capstone.
                     Default all (every act, joined into one video). "capstone" is
                     a television tuning round the dial with no captions, for looping.
    --frames K       Pictures to show in the capstone. Default 2.
    --quality Q      draft (854x480, 15 fps), low (854x480, 30), medium (1280x720, 30),
                     high (1920x1080, 60) or 4k (3840x2160, 60). Default high.
    --out DIR        Where finished files go.
                     Default /wintmp/analog_video/blog/rf_broadcast
    --media-dir DIR  Manim's working folder. Default ./media. Give each of several
                     simultaneous runs its own.
    --jobs N         With --act all: render N acts at a time, each in its own process
                     and its own folder under the media folder. Default 1.
    --stills-only    Skip the video; write one PNG at the end of every beat instead.
                     Fast, for checking layout.
    -h, --help       Show this text.

OUTPUT
    DIR/rf_broadcast[_PART][_linesN][_hzF][_paceF][_cyclesF][_swingF][_QUALITY].mp4
                                            PART is hook, act1 ... act4 or capstone; the
                                            other pieces appear only when not the default
    DIR/stills/<same name>/NN_<beat>.png    one still per beat (the folder is emptied first)
    DIR/beats/<same name>.json              caption and time of every beat

EXAMPLES
    ./venv/bin/python viz/rf_broadcast.py                             # the whole video, 1080p60
    ./venv/bin/python viz/rf_broadcast.py --quality draft             # a quick look
    ./venv/bin/python viz/rf_broadcast.py --act 1 --cycles 16 --quality medium
                                                                      # a slower carrier: fewer, fatter waves
    ./venv/bin/python viz/rf_broadcast.py --act 3 --stills-only --quality medium
                                                                      # the map of one channel, beat by beat
    ./venv/bin/python viz/rf_broadcast.py --act capstone --frames 4

Design, storyboard and sources: viz/rf_broadcast_project_plan.md
"""

from __future__ import annotations

import argparse
import math
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from avlib import overlay, production, rf, scene  # noqa: E402
from avlib import rf_layout as rl  # noqa: E402
from avlib import rf_panels as rp  # noqa: E402
from avlib.production import QUALITIES, join  # noqa: E402
from avlib.raster import LineLoop  # noqa: E402
from avlib.scene import reading_time  # noqa: E402,F401

DEFAULT_OUT = "/wintmp/analog_video/blog/rf_broadcast"
NAME = "rf_broadcast"
ACT_CHOICES = ("all", "hook", "1", "2", "3", "4", "capstone")
VIDEO_TITLE = "Sending the picture through the air"
VIDEO_SUBTITLE = "Analog video from the ground up \u00b7 Appendix E"
MAX_LINES = 63                # beyond this a row is only a few pixels tall
DEFAULT_HZ = 0.5              # a line every two seconds: slow enough to see what is coming next
DEFAULT_PACE = 1.5            # each sentence stays up half as long again as bare reading time
SIZES = {"cycles": 30.0, "swing": 0.1}       # how big each thing is unless told otherwise


# ---------------------------------------------------------------- arguments

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="rf_broadcast.py", add_help=False)
    parser.add_argument("-h", "--help", action=production.header_action(__doc__), nargs=0)
    parser.add_argument("--lines", type=production.odd_lines(MAX_LINES), default=9)
    parser.add_argument("--hz", type=production.positive("hz"), default=DEFAULT_HZ)
    parser.add_argument("--pace", type=production.positive("pace"), default=DEFAULT_PACE)
    parser.add_argument("--cycles", type=production.between("cycles", 8.0, 60.0, low_ok=True), default=SIZES["cycles"])
    parser.add_argument("--swing", type=production.between("swing", 0.0, 0.3), default=SIZES["swing"])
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


# ------------------------------------------------------------------- scenes

class ActScene(scene.ActScene):
    """An act of this appendix: the shared engine (`avlib.scene.ActScene`) with a stage of radio panels on it.

    Lengths of things that happen (a carrier taking up its signal, a tuner
    sliding, a band being cut) are given in seconds and turned into line
    periods at the speed the model is running, so they look the same however
    fast it runs.
    """

    NEAR_END = 0.85               # how far through a line a still is taken, so that the plots show most of a line
    NOTICE = 0.6                  # seconds between the words about a change arriving and the change beginning
    SLIDE = 3.0                   # seconds for the tuner's window to slide from one slot to another
    SOUND = 5.0                   # seconds for the slowest part of the toy sound to come round

    scan = None                   # the scan the stage's signals keep to, if they have vertical sync in them
    opens_on = 0                  # the line of the picture an act opens on (chosen so its landmarks fall on ordinary lines)

    def stage_of(self, panels: dict, period: float = 1.0, clock: float | None = None, hidden=()) -> scene.PanelStage:
        """Put panels on stage. Unless told otherwise the clock starts so the plots begin a sweep as the first caption arrives."""
        clock = 2 * rl.LINES + self.opens_on - self.lead_in if clock is None else clock
        return self.use_stage(scene.PanelStage(panels, period=period, clock=clock, hidden=hidden))

    @property
    def clock(self) -> float:
        return self.stage.clock.get_value()

    def lines(self, seconds: float) -> float:
        """Line periods that go by in `seconds` at the speed the model is running."""
        return seconds * self.speed

    def sweep(self, *changes, until: float | None = None) -> float:
        """Let the caption be read, then run on until the line being drawn is nearly done (and at least as far as `until`).

        A line that is all vertical sync is passed over, so that a still
        shows an ordinary line of picture next to the plots' moving head.
        """
        scan, ok = self.scan, None
        if scan is not None:
            ok = lambda t: not (bool(scan.in_vsync(t - 0.05)) or bool(scan.in_vsync(t - self.NEAR_END + 0.05)))  # noqa: E731
        return self.watch(*changes, phase=self.NEAR_END, every=1.0, until=until, ok=ok)

    def reveal(self, panel, setter, seconds: float = 0.8) -> scene.Change:
        """Bring in a part of a panel that has a setter of its own (0 hidden, 1 fully drawn) while the clock runs."""
        return scene.Change(panel.dynamic, setter, seconds)

    def swap(self, leaving, arriving, seconds: float = 1.4) -> list[scene.Change]:
        """One set of panels makes way for another in the same place while the clock runs.

        The first set is gone before the second begins to arrive, so the
        words of one are never drawn over the words of the other.
        """
        def out(panel, start):
            return scene.Change(panel.static, lambda a: panel.set_presence(start * max(0.0, 1 - 2 * a)), seconds)

        def come(panel):
            return scene.Change(panel.static, lambda a: panel.set_presence(max(0.0, 2 * a - 1)), seconds)

        return [*(out(panel, panel.presence) for panel in leaving), *(come(panel) for panel in arriving)]

    def bring(self, chart, key: str, seconds: float = 0.8) -> scene.Change:
        """Bring in one keyed part of a map while the clock runs."""
        return scene.Change(chart.dynamic, lambda a: chart.show(key, a), seconds)

    def town(self) -> list:
        return rf.town(self.s.lines, self.s.cycles)

    def sound(self) -> rf.Sound:
        return rf.Sound(period=self.lines(self.SOUND))


class Capstone(ActScene):
    """A television tuning round the dial, with no captions: `frames` pictures, a different station for each."""

    act = "capstone"
    ORDER = (2, 4, 5, rf.RECORDER_CHANNEL)

    def construct(self):
        lines = self.s.lines
        stations = [*self.town(), rf.recorder(lines, self.s.cycles, since=-math.inf)]
        self.tuner = tuner = rf.Tuner(stations, channel=self.ORDER[0])
        self.tv = rf.Television(tuner, rp.raster(lines))
        stage = self.stage_of(rp.receiver_panels(stations, tuner, self.tv, rf.Heard(self.sound(), tuner)), clock=0.0)
        stage.tuned.show_outline(1.0)
        for picture in range(1, self.s.frames + 1):
            if picture < self.s.frames:                         # arrive on the next station as the next picture begins
                tuner.tune(self.clock + lines - 1.5, self.ORDER[picture % len(self.ORDER)], over=1.0)
            self.run(lines)
            self.beat(f"picture {picture} done")


class Hook(ActScene):
    """Part 1's television and its signal on a wire; then the same signal as it crosses the air, riding a wave."""

    act = "hook"

    def construct(self):
        self.scan = tv = rp.raster(self.s.lines)
        stage = self.stage_of(rp.hook_panels(tv, rf.Carrier(tv, self.s.cycles), VIDEO_TITLE, VIDEO_SUBTITLE),
                              period=tv.period, hidden=("air",))
        self.open()
        self.say("In part 1, a picture signal reached this television down a wire.")
        self.sweep()
        self.beat("down a wire")
        self.say("A broadcast has no wire. The same signal has to cross miles of open air.")
        self.sweep(*self.swap([stage.wire], [stage.air]))
        self.beat("through the air")
        self.say("It makes the trip riding on a radio wave. Here is how.")
        self.sweep()
        self.beat("riding a wave")
        self.close()


class Act1(ActScene):
    """A wave to ride on: a plain carrier, the picture signal taking hold of its strength, and the outline, upside down."""

    act = "1"
    title = "1 \u00b7 A wave to ride on"
    TAKE_HOLD = 2.5               # seconds for the signal to take hold of the carrier's strength

    def construct(self):
        self.signal = signal = LineLoop(burst=False)
        self.carrier = carrier = rf.Carrier(signal, self.s.cycles, following=False)
        stage = self.stage_of(rp.wave_panels(signal, carrier), hidden=("carrier", "gauge", "strongest", "weakest"))
        trace = stage.carrier
        self.open()
        self.say("This is part 1's picture signal: one line of the picture, over and over.")
        self.sweep()
        self.beat("the signal")
        self.say("A radio wave can cross the air. This one is steady and fast: call it the carrier.")
        self.sweep(self.fade(trace))
        self.beat("a plain wave")
        self.follow_at = at = self.moment_after(self.NOTICE)
        self.follow_end = end = carrier.follow_from(at, over=self.lines(self.TAKE_HOLD))
        self.say("Now let the picture signal set the carrier's strength, moment by moment.")
        self.sweep(self.fade(stage.gauge), until=end + 1.0)       # a whole line drawn with the signal in full charge
        self.beat("strength follows the signal")
        self.say("Follow the tops of the waves. Their outline is the shape of the picture signal.")
        self.sweep(self.reveal(trace, trace.show_outline))
        self.beat("the outline")
        self.say("But it is upside down: weakest at white, strongest in the sync pulse.")
        self.sweep(self.fade(stage.weakest), self.fade(stage.strongest))
        self.beat("upside down")
        # Channel 2's picture carrier is 55.25 MHz (47 CFR 73.603(a), 73.682(a)(2)); a line lasts 1/15,734.26 s (SMPTE 170M).
        # Sync peaks are 100% of the carrier and reference white 12.5% (47 CFR 73.681, 73.682(a)(13); SMPTE EG 27 p.11).
        cycles, real = self.s.cycles, rf.waves_per_line(2)
        self.card_in(overlay.TableCard("The toy and the real thing", ("This toy", "A real channel 2"), [
            ("Waves of carrier in one line", f"{cycles:g}", f"about {round(real, -2):,.0f}"),
            ("Waves of carrier each second", f"{cycles * self.s.hz:g}", f"{rf.picture_carrier(2) * 1e6:,.0f}"),
            ("Strength in the sync pulse", "100%", "100%"),
            ("Strength at full white", "12\u00bd%", "12\u00bd%"),
        ]))
        self.say("The toy carrier is slowed down enormously. Its strengths are the real ones.")
        self.linger(6.0)
        self.beat("the real numbers")
        self.card_out()
        self.close()


class Act2(ActScene):
    """Sharing the air: three carriers of different speeds pile up; sorted by speed along a dial, a tuner lets one through."""

    act = "2"
    title = "2 \u00b7 Sharing the air"
    opens_on = 2

    def construct(self):
        self.stations = stations = self.town()
        self.scan = stations[0].signal
        self.tuner = tuner = rf.Tuner(stations, channel=2)
        stage = self.stage_of(rp.air_panels(stations, rf.Air(stations), tuner), hidden=("air", *rp.AIR_DIAL))
        strips = [stage.panels[name] for name in rp.AIR_STRIPS]
        self.open()
        self.say("A town has several stations. Each has a carrier of its own, at its own speed.")
        self.sweep()
        self.beat("three stations")
        self.say("They all send at once. In the air, their waves pile up into one jumble.")
        self.sweep(self.fade(stage.air))
        self.beat("the jumble")
        self.say("Sort the carriers by speed, slower to the left and faster to the right: a dial.")
        self.sweep(*self.swap(strips, [stage.dial]))
        self.beat("the dial")
        self.say("Each station has a slot of this dial to itself. That slot is its channel.")
        self.sweep()
        self.beat("slots")
        self.say("A tuner is a window one slot wide. Only the station inside it gets through.")
        self.sweep(self.fade(stage.window), self.fade(stage.tuned), self.fade(stage.chips))
        self.beat("the tuner")
        self.tune_at = at = self.moment_after(self.NOTICE)
        self.tune_end = end = tuner.tune(at, 4, over=self.lines(self.SLIDE))
        self.say("Slide the window to another slot, and a different station comes through.")
        self.sweep(until=end + 1.0)                             # a whole line of the new station's carrier
        self.beat("another station")
        self.close()


class Act3(ActScene):
    """Inside one channel: six megahertz, the picture carrier near the bottom, one side cut off, color, and sound."""

    act = "3"
    title = "3 \u00b7 Inside one channel"
    CHANNEL = 4
    CUT = 3.0                     # seconds for the lower side of the picture's band to be cut off
    PARTS = ("width", "picture carrier", "picture", "color", "sound carrier", "sound gap")

    def construct(self):
        stations = self.town()
        station = next(st for st in stations if st.channel == self.CHANNEL)
        self.tuner = tuner = rf.Tuner(stations, channel=self.CHANNEL)
        inside = rf.channel_bands()
        self.picture = picture = rf.Morph(inside["both sides"])
        sway = rf.Sway(self.sound(), self.s.swing)
        tv = rf.Television(tuner, rp.raster(self.s.lines))
        stage = self.stage_of(rp.map_panels(stations, tuner, station, picture, sway, tv), hidden=("gloss",))
        chart = stage.panels["map"]
        for key in self.PARTS:
            chart.show(key, 0.0)
        self.open()
        self.say(f"Here is channel {self.CHANNEL}'s slot, enlarged. Every slot is six megahertz wide.")
        self.watch(self.bring(chart, "width"), self.fade(stage.gloss))
        self.beat("six megahertz")
        self.say("The picture's carrier sits near the slow end of the slot.")
        self.watch(self.bring(chart, "picture carrier"))
        self.beat("picture carrier")
        self.say("Carrying a picture takes room on the dial: a band on each side of the carrier.")
        self.watch(self.bring(chart, "picture"))
        self.beat("both sides")
        self.cut_at = at = self.moment_after(self.NOTICE)
        self.cut_end = end = picture.change(at, inside["picture"], over=self.lines(self.CUT))
        self.say("Both sides hold the same picture, and both will not fit. Most of one is cut off.")
        self.watch(until=end)
        self.beat("one side cut")
        self.say("Color rides near the fast end of that band, a fixed distance from the carrier.")
        self.watch(self.bring(chart, "color"))
        self.beat("color")
        self.say("Sound has a carrier of its own, 4.5 megahertz faster than the picture's.")
        self.watch(self.bring(chart, "sound carrier"), self.bring(chart, "sound gap"))
        self.beat("sound carrier")
        self.say("Sound does not change its carrier's strength. It nudges it faster and slower.")
        self.watch()
        self.beat("sound nudges")
        self.close()


class Act4(ActScene):
    """Back to a picture: tuner, outline, right way up, the dot; the sound; another channel; a recorder on channel 3; the door."""

    act = "4"
    title = "4 \u00b7 Back to a picture"
    opens_on = 4
    COME_ON = 1.5                 # seconds for the recorder's little station to come on the air

    def construct(self):
        lines, field = self.s.lines, self.s.lines / 2
        self.recorder = recorder = rf.recorder(lines, self.s.cycles, since=math.inf)
        self.stations = stations = [*self.town(), recorder]
        self.tuner = tuner = rf.Tuner(stations, channel=2)
        self.tv = self.scan = tv = rf.Television(tuner, rp.raster(lines))
        stage = self.stage_of(rp.receiver_panels(stations, tuner, tv, rf.Heard(self.sound(), tuner)),
                              hidden=("signal", "screen", "sound", "recorder"))
        tuned = stage.tuned
        self.tunes = []
        self.open()
        self.say("A television runs all of this backward. First, its tuner picks one slot.")
        self.sweep()
        self.beat("pick a slot")
        self.say("It traces the outline of that carrier, and turns it the right way up.")
        self.sweep(self.reveal(tuned, tuned.show_outline), self.fade(stage.signal))
        self.beat("the outline")
        self.say("That is part 1's picture signal again. It steers the dot that paints the picture.")
        self.sweep(self.fade(stage.screen))
        self.beat("the signal again")
        self.say("The sound comes off its own carrier, by a separate path.")
        self.sweep(self.fade(stage.sound))
        self.beat("the sound")
        at = self.moment_after(self.NOTICE)
        end = tuner.tune(at, 5, over=self.lines(self.SLIDE))
        self.tunes.append((at, end, 5))
        self.say("Tune to another slot: another carrier, another picture.")
        self.sweep(until=end + field)                           # every other row painted with the new picture
        self.beat("another picture")
        on = recorder.switch_on(self.moment_after(self.NOTICE), ramp=self.lines(self.COME_ON))
        at = on + self.lines(self.NOTICE)
        end = tuner.tune(at, rf.RECORDER_CHANNEL, over=self.lines(self.SLIDE))
        self.tunes.append((at, end, rf.RECORDER_CHANNEL))
        self.say("A video recorder is a tiny station too: it sends its picture on channel 3.")
        self.sweep(self.fade(stage.recorder), until=end + field)
        self.beat("on channel 3")
        self.say("Tape cannot hold this either. How a recorder rearranged it is the next appendix.")
        self.sweep()
        self.beat("the next appendix")
        self.close()


ACTS: dict[str, type[ActScene]] = {"capstone": Capstone, "hook": Hook, "1": Act1, "2": Act2, "3": Act3, "4": Act4}
ALL_ACTS = ("hook", "1", "2", "3", "4")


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
