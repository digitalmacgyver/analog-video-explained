#!/usr/bin/env python3
"""Fitting a color picture onto tape: how a home video recorder rearranges the picture signal ("color under") (Manim).

Appendix D of the series. A home tape cannot take the picture signal as it
is. Tape gives back a signal's strength unevenly, so the recorder puts the
brightness on a carrier whose speed, not strength, follows the signal, and
on playback reads only the speed: a weak patch of tape then does no harm.
That carrier and the room it needs fill a home tape's narrow road, and bring
only the slower part of the picture with them; the fast end, where the color
lives, is left out. So the recorder takes the signal apart and slides the
color down to the empty slow end of the tape, under the brightness. Playback
runs it all backward. The toy carrier makes a dozen waves in a line where a
real one makes more than two hundred, and its swing is exaggerated, so that
the waves can be seen. Nothing stops moving while it is on screen: captions
change over it.

USAGE
    ./venv/bin/python viz/color_under.py [options]

OPTIONS
    --lines N        Lines per frame in the miniature picture. Odd, from 5 to 63.
                     Default 9.
    --hz F           Lines of picture signal per second of video. Any number greater
                     than zero, fractions allowed. Default 0.5 (a line every two seconds).
    --pace F         How long each sentence, card and idea stays up, as a multiple of
                     bare reading time. Default 1.5; 1.0 is brisk, 2.0 is leisurely.
                     Any number greater than zero. The file name carries the pace,
                     so cuts can sit side by side.
    --cycles F       Waves the toy brightness carrier makes in one line of picture at
                     its slowest, in the sync pulse. From 6 to 30. Default 12.
                     (A real one makes about 216.)
    --swing F        How many times faster the toy carrier runs at white than in the
                     sync pulse. More than 1, at most 4. Default 3, so that the change
                     can be seen (a real one runs 1.3 times faster).
    --weak F         How much of a signal's strength the weak patch of tape gives back.
                     More than 0, less than 1. Default 0.5.
    --act NAME       Which part to render: all, hook, 1, 2, 3, 4 or capstone.
                     Default all (every act, joined into one video). "capstone" is
                     one tape played back three ways with no captions, for looping.
    --frames K       Pictures to show in the capstone. Default 2.
    --quality Q      draft (854x480, 15 fps), low (854x480, 30), medium (1280x720, 30),
                     high (1920x1080, 60) or 4k (3840x2160, 60). Default high.
    --out DIR        Where finished files go.
                     Default /wintmp/analog_video/blog/color_under
    --media-dir DIR  Manim's working folder. Default ./media. Give each of several
                     simultaneous runs its own.
    --jobs N         With --act all: render N acts at a time, each in its own process
                     and its own folder under the media folder. Default 1.
    --stills-only    Skip the video; write one PNG at the end of every beat instead.
                     Fast, for checking layout.
    -h, --help       Show this text.

OUTPUT
    DIR/color_under[_PART][_linesN][_hzF][_paceF][_cyclesF][_swingF][_weakF][_QUALITY].mp4
                                            PART is hook, act1 ... act4 or capstone; the
                                            other pieces appear only when not the default
    DIR/stills/<same name>/NN_<beat>.png    one still per beat (the folder is emptied first)
    DIR/beats/<same name>.json              caption and time of every beat

EXAMPLES
    ./venv/bin/python viz/color_under.py                              # the whole video, 1080p60
    ./venv/bin/python viz/color_under.py --quality draft              # a quick look
    ./venv/bin/python viz/color_under.py --act 1 --swing 1.3 --quality medium
                                                                      # the carrier's real swing: too small to see
    ./venv/bin/python viz/color_under.py --act 3 --stills-only --quality medium
                                                                      # the color's slide, beat by beat
    ./venv/bin/python viz/color_under.py --act capstone --frames 4

Design, storyboard and sources: viz/color_under_project_plan.md
"""

from __future__ import annotations

import argparse
import math
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402

from avlib import color_under as cu  # noqa: E402
from avlib import color_under_layout as cl  # noqa: E402
from avlib import color_under_panels as cp  # noqa: E402
from avlib import overlay, production, rf, scene  # noqa: E402
from avlib.production import QUALITIES, join  # noqa: E402
from avlib.rf_scene import ActScene  # noqa: E402
from avlib.scene import reading_time  # noqa: E402,F401

DEFAULT_OUT = "/wintmp/analog_video/blog/color_under"
NAME = "color_under"
ACT_CHOICES = ("all", "hook", "1", "2", "3", "4", "capstone")
VIDEO_TITLE = "Fitting a color picture onto tape"
VIDEO_SUBTITLE = "Analog video from the ground up \u00b7 Appendix D"
MAX_LINES = 63                # beyond this a row is only a few pixels tall
DEFAULT_HZ = 0.5              # a line every two seconds: slow enough to see what is coming next
DEFAULT_PACE = 1.5            # each sentence stays up half as long again as bare reading time
SIZES = {"cycles": 12.0, "swing": 3.0, "weak": 0.5}      # how big each thing is unless told otherwise


# ---------------------------------------------------------------- arguments

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="color_under.py", add_help=False)
    parser.add_argument("-h", "--help", action=production.header_action(__doc__), nargs=0)
    parser.add_argument("--lines", type=production.odd_lines(MAX_LINES), default=9)
    parser.add_argument("--hz", type=production.positive("hz"), default=DEFAULT_HZ)
    parser.add_argument("--pace", type=production.positive("pace"), default=DEFAULT_PACE)
    parser.add_argument("--cycles", type=production.between("cycles", 6.0, 30.0, low_ok=True), default=SIZES["cycles"])
    parser.add_argument("--swing", type=production.between("swing", 1.0, 4.0), default=SIZES["swing"])
    parser.add_argument("--weak", type=production.between("weak", 0.0, 1.0, high_ok=False), default=SIZES["weak"])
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

class TapeAct(ActScene):
    """An act of this appendix: appendix C's kind of act, with a recorder and its tape to put on stage.

    Every act but the opening is built round one `cu.Recorder`: a picture
    signal, a tape, and that signal recorded on it both as it is and as the
    speed of a carrier. Stills are taken on ordinary lines of the picture.
    """

    opens_on = 2                  # the line the first caption arrives on: an ordinary one, and (each act has its own) one
                                  # from which the default cut's stills fall on ordinary lines without waiting for them
    CHANGE = 3.0                  # seconds for a band on a map to change shape or to slide
    IN_VIEW = 1.0                 # line periods of signal a still can show: the line being drawn, or a plot's whole sweep

    def recorder(self, worn: bool = True, following: bool = True) -> cu.Recorder:
        """The recorder this act is about, at the sizes asked for. Unless told otherwise its tape already has its weak patch."""
        s = self.s
        self.machine = machine = cu.Recorder(cp.raster(s.lines), s.cycles, s.cycles * s.swing, s.weak, worn=worn,
                                             following=following)
        self.scan = machine.scan
        return machine

    def maps(self, bands: dict, hidden=("parts",), **how) -> scene.PanelStage:
        """The stage of acts 2 to 4: the recorder's television, the two maps, and the box that parts or joins the signal."""
        machine = self.machine
        return self.stage_of(cp.map_panels(machine.tv_read, machine.carrier, bands, **how), hidden=hidden)

    def sweep(self, *changes, until: float | None = None) -> float:
        """As appendix C's sweep, but no line with vertical sync in it may be anywhere in view, not only under the head.

        A plot here shows two lines at once, and a line that is mostly sync
        pulse in the first of them would be one more thing to explain.
        """
        scan, span = self.scan, self.IN_VIEW

        def ordinary(t):
            first = math.floor(t / span) * span                 # where the sweep in view began
            return not any(bool(scan.in_vsync(line + part)) for line in np.arange(first, t, 1.0)
                           for part in (0.05, self.NEAR_END - 0.05))

        return self.watch(*changes, phase=self.NEAR_END, every=1.0, until=until, ok=ordinary)

    def take(self, chart, key: str, seconds: float = 0.8) -> scene.Change:
        """Take one keyed part of a map out while the clock runs."""
        return scene.Change(chart.dynamic, lambda a: chart.show(key, 1.0 - a), seconds)


class Capstone(TapeAct):
    """One tape played back three ways, with no captions: recorded as it is, as a carrier, and read from the carrier's speed."""

    act = "capstone"

    def construct(self):
        self.stage_of(cp.carrier_panels(self.recorder()), clock=0.0)
        for picture in range(1, self.s.frames + 1):
            self.run(self.s.lines)
            self.beat(f"picture {picture} done")


class Hook(TapeAct):
    """The picture a recorder is handed, and the map of what its signal is made of: it cannot go onto tape like that."""

    act = "hook"
    opens_on = 3

    def construct(self):
        self.scan = tv = cp.raster(self.s.lines, rf.POST)
        stage = self.stage_of(cp.hook_panels(tv, VIDEO_TITLE, VIDEO_SUBTITLE), period=tv.period, hidden=("map",))
        self.open()
        self.say("A home video recorder has to put this picture's signal onto tape.")
        self.sweep()
        self.beat("a picture to record")
        self.say("Mapped from slow to fast, it is mostly brightness, with color near the fast end.")
        self.sweep(self.fade(stage.panels["map"]))
        self.beat("what it is made of")
        self.say("It will not go onto tape like that. The recorder rearranges it.")
        self.sweep()
        self.beat("rearranged")
        self.close()


class Act1(TapeAct):
    """Speed, not strength: a weak patch dims a picture recorded as it is; a carrier's speed carries it through unharmed."""

    act = "1"
    title = "1 \u00b7 Speed, not strength"
    opens_on = 12                 # (from here the stills that show the carrier at work fall at the end of a two-line sweep)
    IN_VIEW = cl.LINES            # its plots show two lines at once
    WEAR = 2.0                    # seconds for the weak patch to wear in
    TAKE_HOLD = 2.5               # seconds for the signal to take hold of the carrier's speed

    def construct(self):
        machine = self.recorder(worn=False, following=False)
        tape, carrier = machine.tape, machine.carrier
        stage = self.stage_of(cp.carrier_panels(machine), hidden=cp.CARRIER_LATER)
        self.open()
        self.say("Suppose a recorder put the picture signal on tape just as it is.")
        self.sweep()
        self.beat("as it is")
        self.weak_at = at = self.moment_after(self.NOTICE)
        self.weak_end = end = tape.weaken(at, over=self.lines(self.WEAR))
        self.say("Tape gives back strength unevenly: a weak patch dims the picture.")
        self.sweep(self.fade(stage.patch), until=end + 1.0)       # a whole line played back over the worn patch
        self.beat("a weak patch")
        self.say("So the recorder puts a steady wave on the tape instead: a carrier.")
        self.sweep(self.fade(stage.carrier))
        self.beat("a plain carrier")
        self.follow_at = at = self.moment_after(self.NOTICE)
        self.follow_end = end = carrier.follow_from(at, over=self.lines(self.TAKE_HOLD))
        self.say("The picture signal sets its speed: faster for white, slower in the sync pulse.")
        self.sweep(self.fade(stage.gauge), until=end + 1.0)       # a whole line drawn with the signal in full charge
        self.beat("speed follows the signal")
        self.say("Over the weak patch the waves are smaller, but spaced as before.")
        self.sweep()
        self.beat("smaller, not slower")
        self.say("Playback only times the waves. Out comes the signal, unharmed.")
        self.sweep(self.fade(stage.read), self.fade(stage.tv_read))
        self.beat("read from the speed")
        # The carrier's two speeds on VHS: web_color_under 01, 02, 04. A line lasts 1/15,734.26 s (SMPTE 170M pp.7-8).
        slow, fast, hz = carrier.slow, carrier.fast, self.s.hz
        self.card_in(overlay.TableCard("The toy and the real thing", ("This toy", "A VHS recorder"), [
            ("Waves in a line, sync pulse", f"{slow:g}", f"about {cu.waves_per_line(cu.SYNC_TIP_MHZ):.0f}"),
            ("Waves in a line, white", f"{fast:g}", f"about {cu.waves_per_line(cu.WHITE_MHZ):.0f}"),
            ("Waves a second, sync pulse", f"{slow * hz:g}", f"{cu.SYNC_TIP_MHZ * 1e6:,.0f}"),
            ("Waves a second, white", f"{fast * hz:g}", f"{cu.WHITE_MHZ * 1e6:,.0f}"),
        ]))
        self.say("The toy carrier is slowed down, and its swing is exaggerated so it can be seen.")
        self.linger(6.0)
        self.beat("the real numbers")
        self.card_out()
        self.close()


class Act2(TapeAct):
    """A narrow road: what a home tape can hold, the carrier and the room it takes, and the part of the picture left out."""

    act = "2"
    title = "2 \u00b7 A narrow road"
    opens_on = 3
    OFF_MAP = 0.4                 # seconds for a studio machine's road to draw in as far as the edge of the map

    def construct(self):
        self.recorder()
        signal, tape = cu.signal_bands(), cu.tape_bands()
        self.road, self.room = rf.Morph(tape["studio road"]), rf.Morph(tape["bare carrier"])
        self.kept = rf.Morph(signal["brightness"])
        stage = self.maps({"road": self.road, "room": self.room, "under": tape["color"], "brightness": self.kept,
                           "color": signal["color"]})
        upper, lower = stage.signal_map, stage.tape_map
        for key in ("color whole", "left out"):
            upper.show(key, 0.0)
        for key in ("brightness", "brightness name", "carrier", "color", "color name", "empty"):
            lower.show(key, 0.0)
        self.open()
        self.say("Below: what fits on a tape. The faster the head sweeps, the faster the wiggle.")
        self.sweep()
        self.beat("a road")
        self.narrow_at = at = self.moment_after(self.NOTICE)
        seen = self.road.change(at, rf.Band.flat(0.0, cl.MHZ_END), over=self.lines(self.OFF_MAP))
        end = self.road.change(seen, tape["road"], over=self.lines(self.CHANGE))    # its end comes into view, and draws in
        self.say("A home recorder's head sweeps slowly. Its tape is a narrow road.")
        self.sweep(until=end)
        self.beat("a narrow road")
        self.say("The brightness carrier sways along it: 3.4 megahertz in sync, 4.4 at white.")
        self.sweep(self.bring(lower, "carrier"), self.bring(lower, "brightness"))
        self.beat("the carrier")
        self.grow_at = at = self.moment_after(self.NOTICE)
        end = self.room.change(at, tape["brightness"], over=self.lines(self.CHANGE))
        self.say("What it carries takes room on each side of it, as on the last appendix's dial.")
        self.sweep(until=end)
        self.beat("room on each side")
        self.cut_at = at = self.moment_after(self.NOTICE)
        end = self.kept.change(at, signal["kept"], over=self.lines(self.CHANGE))
        self.say("That fills the road, yet it carries only the slower 3 megahertz of the picture.")
        self.sweep(self.bring(lower, "brightness name"), until=end)
        self.beat("three megahertz")
        self.say("The fast end is left out. And that is where the color lives.")
        self.sweep(self.bring(upper, "left out"))
        self.beat("left out")
        self.close()


class Act3(TapeAct):
    """Room for the color: the signal taken apart, the color with nowhere to go, its slide down to the empty end of the road."""

    act = "3"
    title = "3 \u00b7 Room for the color"
    opens_on = 4

    def construct(self):
        self.recorder()
        signal, tape = cu.signal_bands(), cu.tape_bands()
        self.under = under = cu.color_slide()
        self.trimmed = trimmed = rf.Morph(signal["color"])        # the color in the signal's map: all of it, then what is kept
        stage = self.maps({"road": tape["road"], "room": tape["brightness"], "under": under, "brightness": signal["kept"],
                           "color": trimmed})
        lower = stage.tape_map
        for key in ("color", "color name", "empty"):
            lower.show(key, 0.0)
        self.open()
        self.say("So the recorder takes the signal apart: brightness one way, color the other.")
        self.sweep(self.fade(stage.parts))
        self.beat("taken apart")
        end = trimmed.change(self.moment_after(self.NOTICE), signal["color kept"], over=self.lines(self.CHANGE))
        self.say("The color belongs at 3.58 megahertz. On the tape, the carrier is in its way.")
        self.sweep(self.bring(lower, "color"), until=end)
        self.beat("in the way")
        self.say("But the slow end of the road is empty.")
        self.sweep(self.bring(lower, "empty"))
        self.beat("room at the slow end")
        self.slide_at = at = self.moment_after(self.NOTICE)
        self.slide_end = end = under.move(at, cu.SLIDE, over=self.lines(self.CHANGE))
        self.say("So the color is slid down there: from 3.58 megahertz to 0.63.")
        self.sweep(self.take(lower, "empty"), until=end)
        self.beat("slid down")
        self.say("Engineers count slower as lower, so this is called color under.")
        self.sweep(self.bring(lower, "color name"))
        self.beat("color under")
        self.close()


class Act4(TapeAct):
    """Playing it back: brightness read from the carrier's speed, color slid back up, the two joined; the cost; the doors out."""

    act = "4"
    title = "4 \u00b7 Playing it back"

    def construct(self):
        self.recorder()
        signal, tape = cu.signal_bands(), cu.tape_bands()
        self.back = back = cu.color_slide(on_tape=True)
        stage = self.maps({"road": tape["road"], "room": tape["brightness"], "under": tape["color"],
                           "brightness": signal["kept"], "color": back}, joins=True, signal_heading="Played back")
        upper = stage.signal_map
        for key in cp.SIGNAL_PARTS:
            upper.show(key, 0.0)
        stage.tape_map.show("empty", 0.0)
        self.open()
        self.say("Playback runs it all backward. Brightness is read from its carrier's speed.")
        self.sweep(self.bring(upper, "brightness"), self.bring(upper, "brightness name"))
        self.beat("brightness read")
        self.back_at = at = self.moment_after(self.NOTICE + 0.8)   # the color is first seen where the tape has it
        end = back.move(at, -cu.SLIDE, over=self.lines(self.CHANGE))
        self.say("The color is slid back up to 3.58 megahertz, where a television expects it.")
        self.sweep(self.bring(upper, "color"), until=end)
        self.beat("color slid back")
        self.say("The two are put back together: a picture signal once more.")
        self.sweep(self.fade(stage.parts), self.bring(upper, "color name"))
        self.beat("together again")
        self.say("It costs detail. Brightness keeps 3 megahertz of its 4.2, and color far less.")
        self.sweep(self.bring(upper, "whole"), self.bring(upper, "color whole"))
        self.beat("what it costs")
        self.say("They came back by two routes, so the tape's wobble leaves them out of step.")
        self.sweep()
        self.beat("out of step")
        self.say("Handing the two over apart is S-Video (appendix B3). Correctors are appendix A.")
        self.sweep()
        self.beat("two doors out")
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
