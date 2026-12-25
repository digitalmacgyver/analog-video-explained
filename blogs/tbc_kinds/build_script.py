"""Build script.md, the narration script, from the video's timing file.

The narration lives here, keyed by the caption it is spoken over. The times
come from the beats file the renderer writes, so after any change of pacing
run this again rather than editing script.md by hand:

    ./venv/bin/python blogs/tbc_kinds/build_script.py [BEATS_JSON [SCRIPT_MD]]

BEATS_JSON defaults to media/beats/tbc_kinds.json beside this file (media is
the symlink to the output folder); SCRIPT_MD to script.md beside it. It
refuses to write if a caption has no narration, if a narration line is no
longer used, or if a line is too long to say while its caption is up.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "viz"))

from avlib import narration  # noqa: E402

BEATS = HERE / "media" / "beats" / "tbc_kinds.json"
OUT = HERE / "script.md"


# caption on screen -> (narration, what the picture is doing)
LINES = {
    # ---- opening
    "Part 3's time base corrector: a store, a steady beat, and the picture holds still.":
        ("This is the time base corrector from part three: a store, a steady beat, and the picture holds still.",
         "The toy screen at full speed, a white post standing straight. Lamps beside it say the tape keeps time; under them the store's gauge trembles around half full."),
    "But let the tape run a little slow, all the time, and the store runs dry for good.":
        ("But let the tape run a little slow, all the time, and the store runs dry. For good.",
         "The lamp moves to \"Loses time\". The gauge drops to empty and stays there. The post breaks into pieces that crawl sideways."),
    "There are three ways out, and each is a kind of time base corrector.":
        ("There are three ways out of this. And each one is a kind of time base corrector.",
         "The torn picture keeps crawling."),

    # ---- 1
    "Part 3's corrector, with one new gauge: the tape machine's speed.":
        ("Here is that corrector, slowed down. There is one new gauge: the speed of the tape machine.",
         "The corrector's stage: the signal off the tape, how long each line waits in the store, the signal sent on, and a small television. A gauge for the machine's speed fades in, reading \"in step\"."),
    "Now the machine runs a little slow, and stays slow. The store drains.":
        ("Now the machine runs a little slow, and it stays slow. The store begins to drain.",
         "The speed marker slides to \"slow\". Each line off the tape arrives later than the one before, the wait bars shrink, and the store's gauge sinks."),
    "It has run dry, and stays dry. A bigger store would only have lasted longer.":
        ("It has run dry, and this time it stays dry. A bigger store would only have lasted a little longer.",
         "The gauge is at empty. The wait bars are gone: each line leaves as it arrives."),
    "Every line now leaves later than the last, and the picture slides sideways.":
        ("Every line now leaves later than the one before, and on the screen the picture slides sideways.",
         "On the small television the post is in a different place on every row."),

    # ---- 2
    "One way out: give the machine the corrector's beat, and make it keep time to it.":
        ("The first way out: give the tape machine the corrector's beat, and make it keep time to it.",
         "The same trouble again: the machine at \"slow\", the store draining to empty, the post scattered."),
    "It runs fast until it has made up the time it lost, and the store fills again.":
        ("The machine runs fast until it has made up all the time it lost. And the store fills again.",
         "The speed marker swings to \"fast\". Lines off the tape start arriving sooner, the wait bars return and the gauge climbs."),
    "Back in step, with the store half full: just where part 3 kept it.":
        ("Now it is back in step, with the store half full. Just where part three kept it.",
         "The speed marker settles on \"in step\" and the store's gauge at the middle."),
    "The wobble is still there. But it only swings to and fro, and the store soaks it up.":
        ("The tape's wobble is still there. But a wobble only swings to and fro, and the store soaks it up.",
         "Lines still arrive a little early and a little late, and the wait bars are long and short by turns. Every line leaves on the beat, and the post is straight."),
    "With the machine steered, a store of a few lines is plenty.":
        ("So with the machine steered, a small store is plenty: a few lines.",
         "The corrector carries on, in step."),
    "This is the studio time base corrector. It works only if the machine takes orders.":
        ("This is the studio time base corrector. But it works only if the machine will take orders.",
         "The same picture: machine in step, store about half full, post straight."),

    # ---- 3
    "Some sources take no orders. For those, the corrector stores whole pictures.":
        ("Some sources take no orders at all. For those, there is a corrector that stores whole pictures.",
         "Sped up, so that a picture goes by where a line did: a strip of numbered blocks, one for each picture coming off the tape."),
    "It sends them on at its own steady beat, one whole picture after another.":
        ("It sends them on at its own steady beat, one whole picture after another.",
         "A second strip appears below: the pictures sent on, each a picture later than it arrived."),
    "Now the tape runs slow. Pictures arrive slower than they leave: the store drains.":
        ("Now the tape runs slow. Pictures arrive more slowly than they leave, so the store drains.",
         "A plot of how full the store is appears between the strips, with its gauge. The blocks off the tape are wider than those sent on, and the level falls."),
    "With nothing new ready, it sends the last whole picture a second time.":
        ("When there is nothing new ready, it sends the last whole picture a second time.",
         "In the lower strip the same number appears twice, the second block brighter. The level jumps back up."),
    "That refills the store. The cost: one picture shown twice, a thirtieth of a second.":
        ("That refills the store. The cost is one picture shown twice: a thirtieth of a second.",
         "The level drains again, and again a picture goes out twice."),
    "A source that runs fast fills the store instead. Then one picture is left out.":
        ("A source that runs fast fills the store instead. Then, one picture is left out.",
         "The blocks off the tape are now narrower than those sent on, and the level climbs. One block is crossed out: its number never appears below."),
    "If the signal stops, the corrector keeps sending the last good picture.":
        ("And if the signal stops altogether, the corrector keeps sending the last good picture.",
         "The upper strip turns to noise, marked \"no signal\". Below, the same picture goes out again and again."),
    "This is the frame synchronizer: every line on the beat, whatever its source does.":
        ("This is the frame synchronizer. Every line leaves on the beat, whatever its source does.",
         "The signal is back, and pictures go through again."),

    # ---- 4
    "A third way: correct nothing yet. Record the signal as it comes, wobble and all.":
        ("There is a third way. Correct nothing yet. Just record the signal as it comes, wobble and all.",
         "A plot of the signal sliding in from the right as it is recorded. Its lines are long, and not all the same length."),
    "Later, a program finds every sync pulse in it: the later ones too. All are there.":
        ("Later, a program finds every sync pulse in the recording. The later ones too: they are all there.",
         "The recording stands still. A lamp says \"Finding every sync pulse\". A line crosses the recording, leaving a mark under each sync pulse."),
    "Then it redraws each line between two marks of an evenly spaced grid.":
        ("Then it redraws each line, between two marks of an evenly spaced grid.",
         "The lamp moves to \"Redrawing\". Below, the signal is drawn again under evenly spaced triangles; a band between the plots joins each line's stretch of recording to its place."),
    "Long or short, each line is squeezed or stretched until it fits its place exactly.":
        ("Long or short, each line is squeezed or stretched until it fits its place exactly.",
         "The joins are uneven at the top, where the lines are as they came, and even at the bottom."),
    "It can, because it knows where the next line starts before it draws this one.":
        ("It can do that because it knows where the next line starts before it draws this one.",
         "A dot reads along the recording, with the mark that ends its line already in place ahead of it."),
    "The store is the whole recording. No television is waiting, so it cannot run dry.":
        ("Here the store is the whole recording. No television is waiting for it, so it cannot run dry.",
         "Stretch after stretch is found and redrawn."),

    # ---- 5
    "Every one of them is part 3's idea: a store, and a steady beat.":
        ("Every one of them is the idea from part three: a store, and a steady beat.",
         "Part 3's corrector at work, its machine in step."),
    "They differ in how much they store, and in whether the machine is steered.":
        ("They differ in how much they store, and in whether the machine can be steered.",
         "A card: kinds of time base corrector, smallest store first. Its columns: it stores, it keeps time to, past its range."),
    "The first correctors could hold a line back by only a sliver.":
        ("The first correctors could hold a line back by only a sliver: a millionth of a second.",
         "First rung, adjustable delay: a sliver of a line; the studio's beat, the machine steered; the rest gets through."),
    "A studio corrector stores a few lines, and has its machine steered.":
        ("A studio corrector stores a few lines, and has its machine steered.",
         "Second rung, studio corrector: 1 to 32 lines; the studio's beat, the machine steered; lines are sent twice or left out."),
    "A frame synchronizer stores a whole picture, and lets its source run free.":
        ("A frame synchronizer stores a whole picture, and lets its source run free.",
         "Third rung, frame synchronizer: a whole picture; the studio's beat, the source runs free; a picture is sent twice or left out."),
    "Software stores the whole recording, and corrects it afterwards.":
        ("And software stores the whole recording, and corrects it afterwards.",
         "Fourth rung, software: the whole recording; its own even grid, 910 points to a line; a lost pulse is placed by its neighbors."),
    "\u201cLine\u201d, \u201c2D\u201d, \u201c3D\u201d, \u201cadaptive\u201d: those are ways to separate color. See Appendix B2.":
        ("As for line, two D, three D and adaptive: those are ways of separating color, not kinds of corrector. See appendix B2.",
         "The card has gone. Part 3's corrector carries on."),
}


def build(record: dict) -> tuple[str, list[str]]:
    """The script as Markdown, and a list of problems (empty if it is fit to write)."""
    return narration.build(record, LINES, "Kinds of time base corrector (TBC)", "tbc_kinds", "tbc_kinds",
                           "9 lines, 0.5 lines a second (in act 3, a picture every two seconds), pace 1.5, "
                           "wobble 0.12 of a line, a store of 1 line, a tape that runs a fifth slow",
                           notes=("Say \"time base\" as two words, \"part three\" for the numeral, and \"two D\", \"three D\" "
                                  "for 2D and 3D.",))


def main(argv=None) -> int:
    return narration.main(argv, BEATS, OUT, LINES, build)


if __name__ == "__main__":
    sys.exit(main())
