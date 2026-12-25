#!/usr/bin/env python3
"""The card at the end of each video: where its article is, and which video comes next (Manim).

Every video of the series ends by sending its viewer on. The card names the
article that goes with the video, gives the site's address and a QR code
that opens the article, and says which video is next. The right of the card
is kept clear for the buttons YouTube lays over the end of a video (its "end
screen"): an empty frame marks where YouTube's picture of the next video
goes. The series' mark, a small television picture that wobbles, keeps
moving while the card is up, so nothing on screen ever stands still.

The card is rendered as a clip of its own and joined to the end of the
finished video without re-encoding, so no act is rendered again and the
finished video itself is left as it is: the joined copy is a new file, the
one to upload. What a card says is read from site/site.yml.

USAGE
    ./venv/bin/python viz/end_card.py [options]

OPTIONS
    --video NAME     Which video's card: all, or one of television, videotape, tbc,
                     tbc-kinds, color, comb, s-video, broadcast, color-under (the pages'
                     ids in site/site.yml). Default all.
    --seconds F      How long the card is up. From 5 to 20, the part of a video that
                     YouTube's end screen may cover. Default 15.
    --quality Q      draft (854x480, 15 fps), low (854x480, 30), medium (1280x720, 30),
                     high (1920x1080, 60) or 4k (3840x2160, 60). Default high. A card is
                     joined to its video only at the video's own size and speed.
    --out DIR        Where finished files go, a folder for each video.
                     Default /wintmp/analog_video/blog/youtube
    --media-dir DIR  Manim's working folder. Default ./media. Give each of several
                     simultaneous runs its own.
    --jobs N         With --video all: render N cards at a time, each in its own process
                     and its own folder under the media folder. Default 1.
    --stills-only    Skip the video; write one PNG of the card instead. Fast, for
                     checking layout.
    --no-join        Make the card's clip and stop: do not join it to its video.
    -h, --help       Show this text.

OUTPUT
    DIR/<video>/end_card[_secondsF][_QUALITY].mp4      the card alone
    DIR/<video>/<file>_with_end_card.mp4               the video with its card joined on: the file to upload
    DIR/<video>/stills/<card's name>/01_end_card.png   a still of the card
    DIR/<video>/beats/<card's name>.json               the card's timing file
    DIR/<video>/beats/<file>_with_end_card.json        the joined video's timing file

EXAMPLES
    ./venv/bin/python viz/end_card.py --video comb --stills-only --quality medium --out /wintmp/analog_video/blog/youtube/drafts
    ./venv/bin/python viz/end_card.py --jobs 3              # every card, each joined to its video (about 2 minutes)
    ./venv/bin/python tools/youtube_meta.py                 # then each video's title, description and end screen notes
"""

from __future__ import annotations

import argparse
import copy
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from avlib import endcard, production, scene                    # noqa: E402
from avlib import endcard_layout as grid                       # noqa: E402
from avlib.scene import CURTAIN, ActScene                      # noqa: E402
from sitegen import config, youtube                            # noqa: E402

DEFAULT_OUT = "/wintmp/analog_video/blog/youtube"
HZ = 0.5                          # the clock's speed: the mark's wave turns once in endcard.TURN / HZ seconds
JOINED = grid.JOINED              # what a video's name gains when its card is joined on


class EndCard(ActScene):
    """One video's card. It fades in already moving and stays to the last frame: YouTube's buttons lie over it."""

    act = "end card"
    title = ""

    def construct(self):
        self.use_stage(endcard.stage(self.s.words))
        self.open()
        self.beat("end card")
        self._roll(self.s.seconds - CURTAIN)        # a fixed length whatever the pace: it is what the end screen is set to


# ---------------------------------------------------------------- arguments

def parse_args(argv=None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(add_help=False, usage=argparse.SUPPRESS)
    parser.add_argument("-h", "--help", action=production.header_action(__doc__), nargs=0)
    parser.add_argument("--video", default="all")
    parser.add_argument("--seconds", type=production.between("--seconds", 5.0, 20.0, low_ok=True), default=grid.SECONDS)
    parser.add_argument("--quality", choices=tuple(production.QUALITIES), default="high")
    parser.add_argument("--out", default=DEFAULT_OUT)
    parser.add_argument("--media-dir", default="media")
    parser.add_argument("--jobs", type=production.count("--jobs"), default=1)
    parser.add_argument("--stills-only", action="store_true")
    parser.add_argument("--no-join", action="store_true")
    return parser.parse_args(argv)


def output_stem(args: argparse.Namespace) -> str:
    stem = "end_card"
    if args.seconds != grid.SECONDS:
        stem += f"_seconds{args.seconds:g}"
    if args.quality != "high":
        stem += f"_{args.quality}"
    return stem


# ---------------------------------------------------------------- joining

def _probe(path: Path, *what: str) -> list[str]:
    done = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", *what, "-of", "csv=p=0", str(path)],
                          capture_output=True, text=True, check=True)
    return done.stdout.strip().rstrip(",").split(",")


def frames(path: Path) -> int:
    """How many pictures a video file holds."""
    return int(_probe(path, "-count_packets", "-show_entries", "stream=nb_read_packets")[0])


def format_of(path: Path) -> dict:
    """What two files must share to be joined without re-encoding."""
    names = ("codec_name", "profile", "level", "refs", "width", "height", "pix_fmt", "r_frame_rate", "time_base")
    found = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                       "stream=" + ",".join(names), "-of", "json", str(path)],
                                      capture_output=True, text=True, check=True).stdout)["streams"][0]
    return {name: found.get(name) for name in names}


def plays(path: Path, last: float | None = None) -> bool:
    """Whether a video decodes without a fault: all of it, or only its last `last` seconds."""
    seek = [] if last is None else ["-sseof", f"-{last:g}"]
    done = subprocess.run(["ffmpeg", "-v", "error", "-xerror", *seek, "-i", str(path), "-f", "null", "-"],
                          capture_output=True, text=True)
    return done.returncode == 0 and not done.stderr.strip()


def joined(video: Path, card: Path, final: Path) -> Path:
    """The video with the card after it, as a new file. Refuses two files that are not of the same format,
    and a result that has lost a picture or whose end (the card, and the join before it) does not play."""
    a, b = format_of(video), format_of(card)
    if a != b:
        differ = ", ".join(f"{name} {a[name]} and {b[name]}" for name in a if a[name] != b[name])
        raise ValueError(f"{Path(card).name} and {Path(video).name} are not the same format ({differ}); "
                         f"render the card at the video's quality")
    production.join([video, card], final)
    if frames(final) != frames(video) + frames(card):
        final.unlink(missing_ok=True)
        raise ValueError(f"{final.name} does not hold every picture of {Path(video).name} and its card")
    rate = Fraction(b["r_frame_rate"])
    if not plays(final, last=float(frames(card) / rate) + 2.0):
        final.unlink(missing_ok=True)
        raise ValueError(f"the end of {final.name} does not play back cleanly")
    return final


def timing_with_card(timing: dict, card: dict, name: str) -> dict:
    """The joined video's timing file: the video's own, with the card as one more act after it."""
    whole = copy.deepcopy(timing)
    start = whole["seconds"]
    beats = [{**beat, "seconds": round(beat["seconds"] + start, 4)} for beat in card["beats"]]
    whole["acts"].append({"act": card["act"], "title": card["title"], "start": round(start, 4), "seconds": card["seconds"],
                          "captions": [], "cards": [], "beats": beats})
    whole["name"], whole["seconds"] = name, round(start + card["seconds"], 4)
    return whole


# ---------------------------------------------------------------- rendering

def render(v: youtube.Video, words: endcard.Words, args: argparse.Namespace, out: Path) -> int:
    """Render one video's card into `out`/<video>/ and, at the video's own quality, join it on. Returns an exit status."""
    folder, stem = out / v.id, output_stem(args)
    folder.mkdir(parents=True, exist_ok=True)
    settings = scene.Settings(out=folder, stem=stem, hz=HZ, pace=1.0, words=words, seconds=args.seconds,
                              record={"video": v.id, "seconds_asked": args.seconds, "hz": HZ})
    card = production.render_act(EndCard, settings, args.quality, args.media_dir, args.stills_only)
    record = folder / "beats" / f"{stem}.json"
    print(card if card else folder / "stills" / stem, flush=True)
    production.warn_of_layout_problems(record)
    if card is None or args.no_join:
        return 0
    if args.quality != "high":
        print(f"not joined to {v.file.name}: a card is joined only at the video's own quality (high)", flush=True)
        return 0
    if not v.file.exists():
        print(f"error: the finished video {v.file} is not there to join the card to", file=sys.stderr)
        return 1
    name = v.file.stem + JOINED
    try:
        print(joined(v.file, card, folder / f"{name}.mp4"), flush=True)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"error: could not join the card to {v.file.name}: {exc}", file=sys.stderr)
        return 1
    whole = timing_with_card(json.loads(v.timing.read_text(encoding="utf-8")), json.loads(record.read_text(encoding="utf-8")), name)
    (folder / "beats" / f"{name}.json").write_text(json.dumps(whole, indent=1), encoding="utf-8")
    return 0


def render_side_by_side(args: argparse.Namespace, out: Path, names) -> list[str]:
    """Render the cards `args.jobs` at a time, each in its own process and media folder. Returns the failures."""
    def one(name: str):
        command = [sys.executable, str(Path(__file__).resolve()), "--video", name, "--seconds", repr(args.seconds),
                   "--quality", args.quality, "--out", str(out), "--media-dir", str(Path(args.media_dir) / f"job_{name}"),
                   *(["--stills-only"] if args.stills_only else []), *(["--no-join"] if args.no_join else [])]
        return name, subprocess.run(command, capture_output=True, text=True)

    failures = []
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for name, done in pool.map(one, names):
            if done.returncode == 0:
                print(done.stdout.strip(), flush=True)
                if done.stderr.strip():
                    print(done.stderr.strip(), file=sys.stderr, flush=True)
            else:
                reason = (done.stderr.strip().splitlines() or ["no message"])[-1]
                failures.append(f"the card of {name} failed (exit status {done.returncode}): {reason}")
    return failures


def main(argv=None) -> int:
    args = parse_args(argv)
    out = Path(args.out)
    problem = production.writable(out)
    if problem:
        print(f"error: cannot write to the output folder {out}: {problem}", file=sys.stderr)
        return 1
    site = config.load_site(ROOT)
    videos = youtube.videos(site)
    known = [v.id for v in videos]
    if args.video != "all" and args.video not in known:
        print(f"error: --video must be all or one of {', '.join(known)} (got {args.video!r})", file=sys.stderr)
        return 2
    chosen = videos if args.video == "all" else [v for v in videos if v.id == args.video]
    if len(chosen) > 1 and args.jobs > 1:
        failures = render_side_by_side(args, out, [v.id for v in chosen])
        if failures:
            print("error: " + "; ".join(failures), file=sys.stderr)
            return 1
        return 0
    status = 0
    for v in chosen:
        status = max(status, render(v, endcard.words_for(site, videos, v), args, out))
    return status


if __name__ == "__main__":
    sys.exit(main())
