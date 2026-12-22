"""Build script.md, the narration script, from the video's timing file.

The narration lives here, keyed by the caption it is spoken over. The times
come from the beats file the renderer writes, so after any change of pacing
run this again rather than editing script.md by hand:

    ./venv/bin/python blogs/simple_cvbs_signals/build_script.py [BEATS_JSON [SCRIPT_MD]]

BEATS_JSON defaults to media/beats/crt_illustration.json beside this file
(media is the symlink to the output folder); SCRIPT_MD to script.md beside it.
It refuses to write if a caption has no narration, if a narration line is no
longer used, or if a line is too long to say while its caption is up.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BEATS = HERE / "media" / "beats" / "crt_illustration.json"
OUT = HERE / "script.md"

WORDS_PER_SECOND = 2.6

# caption on screen -> (narration, what the picture is doing)
LINES = {
    "This is a television picture. A tiny one, drawn very fast.":
        ("This is a television picture. A very small one, drawn very fast.",
         "The toy screen alone, showing a steady picture of eight stripes. The speed scale sits at 15,734."),
    "Slow it down about 31,000 times...":
        ("Let's slow it down. Not a little: about thirty-one thousand times. Watch the steady picture start to flicker, then roll.",
         "The marker slides down the speed scale. The stripes flicker, break into rolling bands, then a single dot appears."),
    "...and it turns out to be one moving dot.":
        ("And there it is. The whole picture was one moving dot.",
         "The dot sweeps left to right, row after row, leaving a trail that fades."),
    "A video signal is a voltage that changes over time.":
        ("A video signal is a voltage that changes over time. One number, up and down.",
         "The dot is parked mid-screen. On the right, the signal plot draws a voltage rising and falling."),
    "Higher voltage, brighter dot. Lower voltage, darker dot.":
        ("The dot simply follows it. Higher voltage, brighter dot. Lower voltage, darker dot.",
         "Same again: the dot brightens as the trace climbs and dims as it falls."),
    "Engineers count it in IRE units: near 0 is black, 100 is white.":
        ("Engineers measure it in I-R-E units. Near zero is black. One hundred is white.",
         "The 100 and 0 labels on the plot brighten."),
    "Now sweep the dot from left to right while the voltage climbs.":
        ("Now sweep the dot from left to right while the voltage climbs.",
         "The dot crosses the screen once every two seconds. A gauge above the screen shows its sideways position."),
    "The screen keeps glowing briefly where the dot has been.":
        ("The screen glows briefly wherever the dot has been, leaving a stripe.",
         "The stripe: dark at the left, bright at the right, fading before the dot returns."),
    "Earlier in the signal lands further left. Later lands further right.":
        ("Early in the signal lands on the left. Late in the signal lands on the right.",
         "A second copy of the signal appears above the screen, drawn against position. Its marker rides exactly above the dot."),
    "Timing decides position. Hold on to that idea.":
        ("Timing decides position. Hold on to that idea; we will need it.",
         "A few more sweeps."),
    "At the right edge the dot has to get back. How does it know when?":
        ("At the right edge the dot must return. How does it know when?",
         "The dot keeps snapping back to the left at the end of each sweep."),
    "The signal tells it: a sharp dip below black, the sync pulse.":
        ("The signal tells it, with a sharp dip below black: the sync pulse.",
         "A dip to -40 appears at the start of every line in the signal plot."),
    "The dot is switched off for the trip back, so nothing is drawn.":
        ("The dot is switched off for the trip back, so nothing is drawn.",
         "Each time the dot snaps back it shows only as a hollow ring, while the signal sits at the bottom of the dip."),
    "Now look closely at the gap between one line and the next.":
        ("Look closely at the gap between one line and the next.",
         "A small ripple has joined the dip. A box marks the gap in the signal plot, then the view changes to an enlargement of it."),
    "The dip is the sync pulse. The flat steps beside it are called porches.":
        ("The dip is the sync pulse. The flat steps beside it are called porches.",
         "Enlargement of the gap. Labels appear: front porch, sync pulse, back porch."),
    "The ripple is the colorburst: a reference the television uses for color.":
        ("The little ripple is the colorburst, a reference the television uses for color.",
         "The colorburst label appears over the nine ripples."),
    "Plot the dot's sideways position over time and you get a sawtooth.":
        ("Plot the dot's sideways position over time and you get a sawtooth: slow ramp, quick snap back.",
         "Back to the screen. The plot above it becomes the horizontal sweep history, scrolling upward."),
    "One stripe is not a picture. A second, slower sweep moves the dot down.":
        ("One stripe is not a picture. A second, slower sweep moves the dot down.",
         "A vertical gauge and its history appear at the left. The dot steps down two rows after each line, returns to the top, and starts again."),
    "Each line of signal becomes one row of the picture. Notice the gaps.":
        ("Each line of signal becomes one row of the picture. Notice the gaps.",
         "The Lines table appears: one small copy of the signal per row, level with the row it painted. The same rows are drawn again and again; the rows between stay dark."),
    "At the bottom a much longer dip arrives: vertical sync. Back to the top.":
        ("At the bottom, a much longer dip arrives. Vertical sync: back to the top.",
         "The pass ends, the long pulse arrives in the signal plot, and the dot, switched off, glides back up."),
    "The first pass skipped every other row. The second pass fills them in.":
        ("That first pass skipped every other row. The second pass fills them in.",
         "The first pass finishes. After the long pulse the dot starts half-way along the top row, then paints rows 3, 5 and 7."),
    "Each pass is called a field. Two fields make one complete picture.":
        ("Each pass is called a field. Two fields make one complete picture.",
         "The Right now column appears and the row numbers take the two fields' colors."),
    "Two quick half-pictures flicker less than one slow full one.":
        ("Why bother? Two quick half-pictures flicker less than one slow full one.",
         "The second field again, with its indicator lit."),
    "On a real screen the dot sinks steadily, so every row slopes a little.":
        ("On a real screen the dot sinks steadily, so every row slopes a little.",
         "Full-screen aside: the true path of the first field, as sloping rows."),
    "A field is 4\u00bd lines long, so the next one starts half-way along a line...":
        ("A field is four and a half lines, so the next starts mid-line.",
         "The second field is added, starting at the top center."),
    "...so field 2's rows land half-way between field 1's rows: in the gaps.":
        ("So the second field's rows land half-way between the first's: in the gaps.",
         "Both fields together, interleaved."),
    "Signal in. Two sweeps steering. One dot painting.":
        ("Here is the whole machine. The signal comes in. Two sweeps steer. And one dot does all the painting.",
         "Every panel running together for one complete picture."),
    "Watch one thing at a time: the dot, the two sweeps, the signal, the rows.":
        ("Watch one thing at a time: the dot, the two sweeps, the signal, the rows filling in. They never fall out of step.",
         "A second complete picture."),
    "A real television does the same, with more lines and far faster.":
        ("A real television does the same thing, with more lines, and enormously faster.",
         "Table: the toy beside real NTSC (525 lines, 262\u00bd in each field, 15,734 lines a second)."),
    "Now speed it back up, and the dot becomes a picture again.":
        ("Now speed it back up. The dot blurs into bands, and the bands into a steady picture.",
         "The other panels fade away. The speed scale returns and its marker climbs back to 15,734."),
    "It all depends on exact timing. Next: what happens when the timing slips.":
        ("It all depends on exact timing. Next time: what happens when the timing slips.",
         "The steady picture holds, then fades out."),
}


def clock(t: float) -> str:
    return f"{int(t // 60)}:{t % 60:04.1f}"


def build(record: dict) -> tuple[str, list[str]]:
    """The script as Markdown, and a list of problems (empty if it is fit to write)."""
    used, problems = set(), []
    out = [
        "# Narration script: How a television draws a picture",
        "",
        "Narration for `crt_illustration.mp4`, keyed to the video's clock. Times are minutes:seconds.",
        "",
        "This file is generated. The narration text is in `build_script.py` beside it, and the times come from",
        "`media/beats/crt_illustration.json`, which the renderer writes. After changing either, run",
        "`./venv/bin/python blogs/simple_cvbs_signals/build_script.py`.",
        "",
        f"- Length: {clock(record['seconds'])}. Default settings: 9 lines, one line every two seconds, pace 1.5, 1080p60.",
        "- The picture never pauses. Captions change while it keeps running, so a line may be started a little early or",
        "  finished a little late without anything on screen waiting for it.",
        f"- Each narration line fits the time its caption is on screen at an unhurried {WORDS_PER_SECOND} words a second.",
        "- The caption column is the text on screen; the narration says the same thing in a speaking voice.",
        "- Say IRE as three letters. Say NTSC as four letters.",
        "- There is no recorded voice-over yet. The video is complete without sound: the captions carry it.",
        "",
    ]
    for act in record["acts"]:
        out += [f"## {act['title'] or 'Opening'}  ({clock(act['start'])} to {clock(act['start'] + act['seconds'])})", "",
                "| Time | On screen | Caption | Narration |", "|---|---|---|---|"]
        for caption in act["captions"]:
            text = caption["text"]
            if text not in LINES:
                problems.append(f"no narration for caption: {text!r}")
                continue
            used.add(text)
            narration, picture = LINES[text]
            room = (caption["end"] - caption["start"]) * WORDS_PER_SECOND
            if len(narration.split()) > room + 0.5:
                problems.append(f"too long ({len(narration.split())} words, room for {room:.0f}): {narration!r}")
            out.append(f"| {clock(caption['start'])} to {clock(caption['end'])} | {picture} | {text} | {narration} |")
        out.append("")
    problems += [f"narration never used: {text!r}" for text in LINES if text not in used]
    return "\n".join(out), problems


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    beats = Path(argv[0]) if argv else BEATS
    target = Path(argv[1]) if len(argv) > 1 else OUT
    try:
        record = json.loads(beats.read_text())
    except OSError as exc:
        print(f"error: cannot read the timing file {beats}: {exc.strerror or exc}", file=sys.stderr)
        return 1
    text, problems = build(record)
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    target.write_text(text, encoding="utf-8")
    print(f"wrote {target} ({sum(len(narration.split()) for narration, _ in LINES.values())} words of narration)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
