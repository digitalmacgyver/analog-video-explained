"""Build a narration script (Markdown) from a video's timing file.

Each chapter keeps its narration beside its article, keyed by the caption it
is spoken over, in a small `build_script.py` that calls this. The times come
from the timing file the renderer writes, so after any change of pacing the
script is rebuilt, never edited by hand.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

WORDS_PER_SECOND = 2.6


def clock(t: float) -> str:
    return f"{int(t // 60)}:{t % 60:04.1f}"


def build(record: dict, lines: dict, title: str, video: str, folder: str, defaults: str, notes=()) -> tuple[str, list[str]]:
    """The script as Markdown, and a list of problems (empty if it is fit to write).

    `lines` maps each caption to (narration, what the picture is doing).
    `video` is the video's file name without extension, `folder` the blog
    folder the script lives in, `defaults` a phrase naming the settings the
    times are for, and `notes` extra bullet points for whoever reads it aloud.
    """
    used, problems = set(), []
    out = [
        f"# Narration script: {title}",
        "",
        f"Narration for `{video}.mp4`, keyed to the video's clock. Times are minutes:seconds.",
        "",
        "This file is generated. The narration text is in `build_script.py` beside it, and the times come from",
        f"`media/beats/{video}.json`, which the renderer writes. After changing either, run",
        f"`./venv/bin/python blogs/{folder}/build_script.py`.",
        "",
        f"- Length: {clock(record['seconds'])}. Default settings: {defaults}, 1080p60.",
        "- The picture never pauses. Captions change while it keeps running, so a line may be started a little early or",
        "  finished a little late without anything on screen waiting for it.",
        f"- Each narration line fits the time its caption is on screen at an unhurried {WORDS_PER_SECOND} words a second.",
        "- The caption column is the text on screen; the narration says the same thing in a speaking voice.",
        *[f"- {note}" for note in notes],
        "- There is no recorded voice-over yet. The video is complete without sound: the captions carry it.",
        "",
    ]
    for act in record["acts"]:
        out += [f"## {act['title'] or 'Opening'}  ({clock(act['start'])} to {clock(act['start'] + act['seconds'])})", "",
                "| Time | On screen | Caption | Narration |", "|---|---|---|---|"]
        for caption in act["captions"]:
            text = caption["text"]
            if text not in lines:
                problems.append(f"no narration for caption: {text!r}")
                continue
            used.add(text)
            narration, picture = lines[text]
            room = (caption["end"] - caption["start"]) * WORDS_PER_SECOND
            if len(narration.split()) > room + 0.5:
                problems.append(f"too long ({len(narration.split())} words, room for {room:.0f}): {narration!r}")
            out.append(f"| {clock(caption['start'])} to {clock(caption['end'])} | {picture} | {text} | {narration} |")
        out.append("")
    problems += [f"narration never used: {text!r}" for text in lines if text not in used]
    return "\n".join(out), problems


def main(argv, beats: Path, target: Path, lines: dict, build_text) -> int:
    """Write the script. `argv` may name another timing file and another target. Returns the exit status."""
    argv = sys.argv[1:] if argv is None else argv
    beats = Path(argv[0]) if argv else beats
    target = Path(argv[1]) if len(argv) > 1 else target
    try:
        record = json.loads(beats.read_text())
    except OSError as exc:
        print(f"error: cannot read the timing file {beats}: {exc.strerror or exc}", file=sys.stderr)
        return 1
    text, problems = build_text(record)
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    target.write_text(text, encoding="utf-8")
    print(f"wrote {target} ({sum(len(narration.split()) for narration, _ in lines.values())} words of narration)")
    return 0
