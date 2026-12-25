"""Build script.md, the narration script, from the video's timing file.

The narration lives here, keyed by the caption it is spoken over. The times
come from the beats file the renderer writes, so after any change of pacing
run this again rather than editing script.md by hand:

    ./venv/bin/python blogs/time_base_correction/build_script.py [BEATS_JSON [SCRIPT_MD]]

BEATS_JSON defaults to media/beats/time_base_corrector.json beside this file
(media is the symlink to the output folder); SCRIPT_MD to script.md beside it.
It refuses to write if a caption has no narration, if a narration line is no
longer used, or if a line is too long to say while its caption is up.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "viz"))

from avlib import narration  # noqa: E402

BEATS = HERE / "media" / "beats" / "time_base_corrector.json"
OUT = HERE / "script.md"


# caption on screen -> (narration, what the picture is doing)
LINES = {
    # ---- opening
    "A picture played back from a videotape, as in part 2: it wobbles.":
        ("Here is a picture played back from a videotape, as we left it in part two. It wobbles.",
         "The toy screen at full speed: the white post is bent, and the bend rolls through it. A lamp says the signal goes straight from the tape to the television."),
    "Send the same signal through a time base corrector, and the picture holds still.":
        ("Now send the very same signal through a time base corrector on its way to the television. The picture holds still.",
         "The lamp moves to \"through a corrector\". The post straightens and stays straight."),
    "How? Not by hurrying the late lines. By making every line wait.":
        ("How does it do that? Not by hurrying the late lines. By making every line wait.",
         "The lamps go. A second television appears on the right, headed \"Straight from the tape\": the same tape with no corrector, its post still bending. The first, headed \"Through a corrector\", stands still."),

    # ---- 1
    "Slowed down, this is the trouble: lines come off the tape early or late.":
        ("Slow everything down again, and here is the trouble. Lines come off the tape a little early, or a little late.",
         "Part 2's last stage: the television, its sweep, the signal with a faint on-time copy behind it, and a chart with one mark per row, left for early and right for late."),
    "The television sweeps to a steady beat of its own, so each line lands out of place.":
        ("The television sweeps to a steady beat of its own. So a line that is off the beat lands out of place.",
         "The dot crosses the screen at an even pace. Rows whose marks sit right of center are painted too far right, and the others too far left."),
    "That is what bends the post. To straighten it, every line must arrive on the beat.":
        ("That is what bends the post. To straighten it, every line would have to arrive exactly on the beat.",
         "A whole picture has been painted. The post leans one way at the top and the other at the bottom."),
    "No machine can hurry a line that is late. But any line can be made to wait.":
        ("No machine can hurry a late line: it is not off the tape yet. But any line can be made to wait.",
         "The rows go on being painted out of place."),
    "So hold every line back a little, then let each one go exactly on the beat.":
        ("So here is the plan. Hold every line back a little, then let each one go exactly on the beat.",
         "The same stage, still running."),

    # ---- 2
    "Here is the signal off the tape. Each line's sync pulse arrives early or late.":
        ("Here is the signal as it comes off the tape, three lines at a time. Each line's sync pulse arrives early or late.",
         "One plot: the signal off the tape in amber, drawn left to right over a faint copy that is exactly on time. The amber dips do not sit on the faint ones."),
    "The corrector spots each sync pulse as it arrives, and puts that line into a store.":
        ("The corrector spots each sync pulse as it arrives, and puts that line away in a store.",
         "A strip appears under the plot. Under each sync pulse an amber dot marks a line arriving, and a gray bar starts to grow from it."),
    "It lets each line out again on a steady beat of its own.":
        ("And it lets each line out again on a steady beat of its own.",
         "A second plot appears below, in green, with a marker at each beat. Each bar stops at a green dot directly over a beat, and the green sync pulses all sit on the markers."),
    "A line that came early waits longer. A line that came late waits less.":
        ("A line that came early waits longer. A line that came late waits less. Either way, the wait ends on the beat.",
         "The bars are plainly of different lengths, but every one ends on a beat."),
    "What comes out is the same signal, a moment later, with every line on the beat.":
        ("What comes out is the same signal, a moment later, with every line exactly on the beat.",
         "The green trace is a copy of the amber one, shifted right and perfectly regular."),
    "A television fed with it paints every row in its place.":
        ("Feed that to a television, and it paints every row in its place.",
         "A small television appears at the left. Its post is straight."),

    # ---- 3
    "This gauge shows how much is waiting in the store.":
        ("Now look at the store itself. This gauge shows how much is waiting in it.",
         "A gauge appears under the small television, running from empty to full. Its marker sits near the middle and quivers."),
    "It is kept half full, so there is room for early lines and a reserve for late ones.":
        ("The store is kept half full. That leaves room for lines that come early, and a reserve for lines that come late.",
         "The marker drifts a little either side of the middle as lines arrive early and late."),
    "The reserve is only so big. Watch the tape fall further and further behind.":
        ("But the reserve is only so big. Watch what happens when the tape falls further and further behind.",
         "The amber signal slides later with every sweep. The bars get shorter and the marker sinks toward empty."),
    "The store has run dry. Nothing is waiting, so each line leaves late, as it came.":
        ("The store has run dry. Nothing is waiting, so each line has to leave the moment it arrives: late.",
         "The marker is at empty and the bars are gone. The green sync pulses have slipped off the beat markers, and on the small television the post is knocked to the right."),
    "As the tape catches up, the store fills again and the lines are back on the beat.":
        ("As the tape catches up, the store fills again, and the lines are back on the beat.",
         "The bars return and lengthen. The marker climbs back toward the middle."),
    "A store of 1 line, kept half full, makes up for \u00bd line either way.":
        ("So a store of one line, kept half full, can make up for half a line either way, and no more.",
         "The marker is back in the middle. Row by row the small television repaints the post straight."),

    # ---- 4
    "Give the corrector a bigger store: room for 3 lines in place of 1.":
        ("So give the corrector a bigger store, with room for three lines in place of one.",
         "The same stage. The strip now has two rows of bars, because more than one line is waiting at a time."),
    "Still kept half full, it has a bigger reserve. Each line waits longer for its beat.":
        ("It is still kept half full, so it has a bigger reserve. The price is that each line waits longer for its beat.",
         "Each bar is a line and a half long. The green signal runs a line and a half behind the amber one."),
    "Here is the same slip again: the tape falls just as far behind.":
        ("Here is the same slip again. The tape falls just as far behind as before.",
         "The amber signal slides later. The bars shorten and the marker sinks."),
    "The store drains, but never runs dry. Every line still leaves on the beat.":
        ("This time the store drains, but it never runs dry. Every line still leaves on the beat.",
         "The marker stops well short of empty. The green sync pulses stay on their markers and the small television's post stays straight."),
    "The bigger the store, the bigger the slip a corrector can make up for.":
        ("The bigger the store, the bigger the slip a corrector can make up for.",
         "The bars are back to their full length and the marker is in the middle."),
    "Real correctors store anything from one line to a whole picture.":
        ("Real correctors store anything from one line to a whole picture. One with thirty-two lines of store makes up for twenty-eight in all.",
         "A card: the toy's two stores, a studio corrector of 1985 with 32 lines of store, and a frame synchronizer, which holds a whole picture."),

    # ---- 5
    "A tape loses more than its timing. Here a scratch wipes out part of a line.":
        ("A tape can lose more than its timing. Here a scratch on the tape wipes out part of a line: there is simply no signal there.",
         "The stage of act 4. Once in every sweep a stretch of the amber signal turns to noise, right where the white post should be."),
    "It leaves the store on the beat, but still a gap. The post has pieces missing.":
        ("The gap goes through the store like everything else. It leaves on the beat, but it is still a gap. On the television, the post has pieces missing.",
         "The same stretch of noise turns up in the green signal a line and a half later. On the small television two rows have a black hole where the post should be."),
    "The corrector keeps the line it sent before, and patches the gap from that.":
        ("So the corrector keeps a copy of the line it sent before, and patches the gap from that.",
         "The noise still arrives in amber. In green, the gap is filled: a soft green band marks the patch, with a whole post inside it."),
    "A line and the one before it are nearly alike, so the patch hardly shows.":
        ("In most pictures a line and the one before it are nearly alike, so the patch hardly shows.",
         "Row by row the small television repaints the post whole."),
    "Now the scratch takes out a sync pulse. The corrector sends a fresh one.":
        ("Now the scratch takes out a sync pulse instead. The corrector sends out a fresh one of its own, on the beat.",
         "The amber noise has moved onto a sync pulse and the burst after it. In green, a clean sync pulse stands on its beat marker inside a soft green band."),

    # ---- 6
    "Back to the television, fed straight from the tape. The post is bent.":
        ("Back to the big television, fed straight from the tape. The post is bent, as before.",
         "The stage of act 1. A lamp says the signal is going straight in."),
    "Now the signal goes through the corrector first. Watch each row as it is painted.":
        ("Now the signal goes through the corrector first. Watch each row as it is painted.",
         "The lamp moves to \"corrected\". From the top down, each row is repainted with the post in the middle, and its mark on the chart snaps to the center line."),
    "Every line arrives on the beat, so every row lands in its place.":
        ("Every line now arrives on the beat, so every row lands in its place.",
         "The whole picture has been repainted. The post is straight and every mark is on the center line."),
    "Speed back up, and the picture is steady.":
        ("Speed back up to a real television's pace, and the picture is steady.",
         "Everything but the screen fades. A scale shows the speed climbing to 15,734 lines a second. The post stands still."),
    "Beside it, the same tape with no corrector. The post still wobbles.":
        ("And here beside it is the same tape with no corrector. The post still wobbles.",
         "The speed scale goes. A second television appears on the right, headed \"Straight from the tape\": its post bends and the bend rolls. The first, headed \"Through the corrector\", stands still."),
    "It cannot make a noisy picture clean. It mends timing, and patches gaps.":
        ("A corrector cannot make a noisy or a blurred picture clean. What it mends is timing, and it patches the gaps.",
         "The two televisions side by side: one steady, one wobbling."),
    "That is a time base corrector: a store, and a steady beat.":
        ("And that is a time base corrector: a store, and a steady beat.",
         "The two televisions side by side: one steady, one wobbling."),
}


def build(record: dict) -> tuple[str, list[str]]:
    """The script as Markdown, and a list of problems (empty if it is fit to write)."""
    return narration.build(record, LINES, "The time base corrector (TBC)", "time_base_corrector", "time_base_correction",
                           "9 lines, 0.5 lines a second, pace 1.5, wobble 0.12 of a line, a store of 1 line and then "
                           "of 3, the tape falling 0.8 of a line behind",
                           notes=("Say \"time base\" as two words, and \"part two\" for the numeral.",))


def main(argv=None) -> int:
    return narration.main(argv, BEATS, OUT, LINES, build)


if __name__ == "__main__":
    sys.exit(main())
