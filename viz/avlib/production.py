"""Turning acts into files: argument types, rendering one act, several at once, joining, and the timing file.

Shared by every chapter's command-line script. A script supplies its own
parser, its acts and its file names; everything here is the same for all.
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from manim import config, tempconfig

from . import scene, style

QUALITIES = {                 # width, height, frames per second
    "draft": (854, 480, 15),
    "low": (854, 480, 30),
    "medium": (1280, 720, 30),
    "high": (1920, 1080, 60),
    "4k": (3840, 2160, 60),
}


# ---------------------------------------------------------------- arguments

def positive(name: str):
    """An argument type: a finite number greater than zero."""
    def parse(text: str) -> float:
        message = f"{name} must be a finite number greater than zero (got {text!r})"
        try:
            value = float(text)
        except ValueError:
            raise argparse.ArgumentTypeError(message) from None
        if not (math.isfinite(value) and value > 0):
            raise argparse.ArgumentTypeError(message)
        return value
    return parse


def between(name: str, low: float, high: float, low_ok: bool = False, high_ok: bool = True):
    """An argument type: a number above `low` and up to `high` (which ends count is set by the two flags)."""
    def parse(text: str) -> float:
        lower = f"{low:g} or more" if low_ok else f"more than {low:g}"
        upper = f"at most {high:g}" if high_ok else f"less than {high:g}"
        message = f"{name} must be a number, {lower} and {upper} (got {text!r})"
        try:
            value = float(text)
        except ValueError:
            raise argparse.ArgumentTypeError(message) from None
        above = value >= low if low_ok else value > low
        below = value <= high if high_ok else value < high
        if not (math.isfinite(value) and above and below):
            raise argparse.ArgumentTypeError(message)
        return value
    return parse


def count(name: str):
    """An argument type: a whole number, 1 or more."""
    def parse(text: str) -> int:
        message = f"{name} must be a whole number, 1 or more (got {text!r})"
        try:
            value = int(text)
        except ValueError:
            raise argparse.ArgumentTypeError(message) from None
        if value < 1:
            raise argparse.ArgumentTypeError(message)
        return value
    return parse


def odd_lines(most: int):
    """An argument type: lines per frame in a miniature picture, odd, from 5 to `most`."""
    def parse(text: str) -> int:
        message = f"lines must be an odd whole number, 5 or more and at most {most} (got {text!r})"
        try:
            value = int(text)
        except ValueError:
            raise argparse.ArgumentTypeError(message) from None
        if value < 5 or value > most or value % 2 == 0:
            raise argparse.ArgumentTypeError(message)
        return value
    return parse


def header_action(text: str):
    """An argparse action for --help that prints `text` (a script's own header), word for word."""
    class PrintHeader(argparse.Action):
        def __call__(self, parser, namespace, values, option_string=None):
            print(text.strip())
            parser.exit(0)
    return PrintHeader


# ---------------------------------------------------------------- rendering

def render_act(scene_class, settings: scene.Settings, quality: str, media_dir, stills_only: bool) -> Path | None:
    """Render one act. Returns the finished video, or None in stills-only mode."""
    width, height, fps = QUALITIES[quality]
    scene.SETTINGS = settings
    manim_settings = {
        "pixel_width": width, "pixel_height": height, "frame_rate": fps, "media_dir": str(media_dir),
        "background_color": style.BG, "output_file": settings.stem, "disable_caching": True, "verbosity": "ERROR",
        "progress_bar": "display" if sys.stderr.isatty() else "none",
        "write_to_movie": not stills_only, "save_last_frame": stills_only,
    }
    with tempconfig(manim_settings):
        act = scene_class()
        act.render()
        if stills_only:
            return None
        movie = Path(act.renderer.file_writer.movie_file_path)
        partial = Path(config.media_dir) / "videos" / movie.parent.name / "partial_movie_files" / type(act).__name__
    final = settings.out / f"{settings.stem}.mp4"
    shutil.move(str(movie), final)
    shutil.rmtree(partial, ignore_errors=True)      # the working pieces are as big as the result
    return final


def render_side_by_side(script, acts, jobs: int, options: list[str], media_dir, stills_only: bool) -> list[str]:
    """Render acts `jobs` at a time, each in its own process and media folder. Returns the failures.

    `script` is the command-line script to run for each act; `options` are
    the arguments that say how (everything except --act and --media-dir).
    """
    def one(act: str):
        command = [sys.executable, str(Path(script).resolve()), "--act", act, *options,
                   "--media-dir", str(Path(media_dir) / f"job_{act}")]
        return act, subprocess.run(command + (["--stills-only"] if stills_only else []), capture_output=True, text=True)

    failures = []
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        for act, done in pool.map(one, acts):
            if done.returncode == 0:
                print(done.stdout.strip(), flush=True)
            else:
                reason = (done.stderr.strip().splitlines() or ["no message"])[-1]
                failures.append(f"act {act} failed (exit status {done.returncode}): {reason}")
    return failures


def join(videos, final) -> Path:
    """Join videos of the same format end to end, without re-encoding."""
    final = Path(final)
    listing = final.parent / (final.stem + ".parts.txt")
    quoted = [str(Path(v).resolve()).replace("'", "'\\''") for v in videos]
    listing.write_text("".join(f"file '{name}'\n" for name in quoted), encoding="utf-8")
    try:
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(listing),
                        "-c", "copy", str(final)], check=True)
    finally:
        listing.unlink(missing_ok=True)
    return final


def write_combined_beats(out: Path, stems, whole: str, record: dict) -> Path:
    """One timing file for the whole video: each act's captions and beats, on the joined video's clock.

    `stems` are the acts' file names in order, `whole` the joined video's,
    and `record` what to say about the run (lines, hz, pace, ...).
    """
    start, combined = 0.0, []
    for stem in stems:
        found = json.loads((out / "beats" / f"{stem}.json").read_text(encoding="utf-8"))
        for entry in found["captions"]:
            entry["start"], entry["end"] = round(entry["start"] + start, 4), round(entry["end"] + start, 4)
        for entry in found["cards"]:
            entry["in"], entry["out"] = round(entry["in"] + start, 4), round(entry["out"] + start, 4)
        for entry in found["beats"]:
            entry["seconds"] = round(entry["seconds"] + start, 4)
        combined.append({"act": found["act"], "title": found["title"], "start": round(start, 4),
                         "seconds": found["seconds"], "captions": found["captions"], "cards": found["cards"],
                         "beats": found["beats"]})
        start += found["seconds"]
    path = out / "beats" / f"{whole}.json"
    path.write_text(json.dumps({"name": whole, **record, "seconds": round(start, 4), "acts": combined}, indent=1),
                    encoding="utf-8")
    return path


def layout_problems(record) -> list[str]:
    """What the layout check found, read from a timing file (one act's or the whole video's): a line per problem."""
    found = json.loads(Path(record).read_text(encoding="utf-8"))
    problems = []
    for act in found.get("acts", [found]):
        name = f"act {act['act']}" if str(act["act"]).isdigit() else act["act"]
        for beat in act["beats"]:
            problems += [f'{name}, "{beat["name"]}": {problem}' for problem in beat["lint"]]
    return problems


def writable(folder: Path) -> str | None:
    """Return None if files can be created in `folder` (creating it if need be), else the reason."""
    try:
        folder.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryFile(dir=folder):         # its own name each time: several jobs may check at once
            pass
    except OSError as exc:
        return exc.strerror or str(exc)
    return None


def warn_of_layout_problems(record: Path) -> None:
    """Say out loud, naming the act and the still, anything the layout check found. The files are written all the same."""
    problems = layout_problems(record)
    if problems:
        print("warning: the layout check found problems; look at these stills before using the result:\n  "
              + "\n  ".join(problems), file=sys.stderr)
