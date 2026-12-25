"""Build script.md, the narration script, from the video's timing file.

The narration lives here, keyed by the caption it is spoken over. The times
come from the beats file the renderer writes, so after any change of pacing
run this again rather than editing script.md by hand:

    ./venv/bin/python blogs/helical_scan_timing/build_script.py [BEATS_JSON [SCRIPT_MD]]

BEATS_JSON defaults to media/beats/helical_scan.json beside this file
(media is the symlink to the output folder); SCRIPT_MD to script.md beside it.
It refuses to write if a caption has no narration, if a narration line is no
longer used, or if a line is too long to say while its caption is up.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "viz"))

from avlib import narration  # noqa: E402

BEATS = HERE / "media" / "beats" / "helical_scan.json"
OUT = HERE / "script.md"


# caption on screen -> (narration, what the picture is doing)
LINES = {
    # ---- opening
    "A television picture, as in part 1: steady as a rock.":
        ("Here is a television picture, like the one in part one. It is steady as a rock.",
         "The toy screen at full speed: a white post on gray, perfectly straight. A lamp says the picture comes from a camera."),
    "The same picture played back from a videotape: it wobbles.":
        ("Here is the same picture played back from a videotape. It wobbles.",
         "The lamp moves to \"a videotape\". The post bends, and the bend rolls slowly through the picture."),
    "Nothing is wrong with the picture. What slips is its timing.":
        ("Nothing is wrong with the picture itself. What slips is its timing.",
         "The post keeps bending and straightening."),

    # ---- 1
    "To record sound, a tape slides past a magnetic head, which leaves marks on it.":
        ("Start with sound. To record it, a tape slides past a magnetic head, and the head leaves marks on the tape.",
         "A marker rises and falls with a slow signal. Blank tape slides past a head; behind the head the tape carries light and dark bands, plotted above it as a wave."),
    "Each rise and fall of the signal becomes one mark along the tape.":
        ("Each rise and fall of the signal becomes one mark along the tape.",
         "More bands flow out from under the head, one to each swing of the marker."),
    "Video changes far faster than sound. A faster signal makes smaller marks...":
        ("Video changes far faster than sound. And a faster signal, on the same tape, makes smaller marks.",
         "The marker speeds up, doubling and doubling again. The bands leaving the head get narrower and fainter."),
    "...and a head can only make marks so small. Below that, they blur away.":
        ("A head can only make marks so small. Below that size, they blur away to nothing.",
         "The marker is a blur. The tape leaving the head is plain, and the wave above it is a flat line."),
    "Run the tape faster and the marks stretch out again. But that takes miles of tape.":
        ("Run the tape faster and the marks stretch out again. But that takes miles of tape.",
         "A tape-speed gauge appears and climbs to twelve times faster. The tape rushes past and the bands return."),
    "At that speed an hour of video would need about twelve miles of tape.":
        ("A cassette moves under two inches of tape a second. Video needs two hundred and twenty: twelve miles of tape an hour.",
         "A card: tape passing the head each second. Sound on an audio cassette, 1 7/8 inches. Video on a home video recorder, 220 inches."),
    "So a video recorder moves the head instead: it spins, and the tape just creeps.":
        ("So a video recorder moves the head instead. The head spins, and the tape just creeps.",
         "The tape is still rushing past the head."),

    # ---- 2
    "A video recorder's heads ride on a spinning drum. This one has two.":
        ("A video recorder's heads ride on the rim of a spinning drum. This one has two heads, on opposite sides.",
         "A drum turns slowly, with a green head and a violet head going round it. Beside it, the signal to be recorded is drawn."),
    "The tape wraps halfway around the drum, on a slant.":
        ("The tape wraps halfway around the drum, and it wraps on a slant.",
         "The tape slopes across the front of the drum. A second panel shows the tape laid flat, with a head climbing a slanted path across it."),
    "So each head sweeps a long, slanted stripe across the tape.":
        ("So each time a head crosses the tape, it sweeps out a long, slanted stripe.",
         "On the flat tape, the first stripe grows behind the head as it climbs from the bottom edge to the top."),
    "The tape creeps along slowly, so the next stripe lands beside the last.":
        ("Meanwhile the tape creeps along, slowly. So the next stripe lands right beside the last one.",
         "The finished stripe drifts to the right. The other head lays a second stripe next to it, then the first head a third."),
    "As one head leaves the tape, the other arrives. Nothing is missed.":
        ("As one head leaves the tape, the other arrives. Nothing is missed.",
         "On the drum, one head goes off the right edge of the tape as the other comes on at the left."),

    # ---- 3
    "To play the tape back, the heads trace the same stripes and read the signal off.":
        ("To play the tape back, the heads trace over the same stripes and read the signal off.",
         "The tape is now full of stripes, green and violet in turn. A head climbs along one, and the signal plot draws what it reads."),
    "One sweep of a head is one stripe, and one stripe holds one field of the picture.":
        ("One sweep of a head is one stripe. And one stripe holds exactly one field of the picture.",
         "The plot finishes one sweep, a whole field of four and a half lines, just as the head reaches the top of its stripe."),
    "Along a stripe, distance is time: a little further along is a little later.":
        ("So along a stripe, distance is time. A little further along the stripe is a little later in the field.",
         "The head is halfway up a stripe and the plot is halfway across."),
    "Ticks along the tape's edge keep count: one tick for every turn of the drum.":
        ("Along the edge of the tape runs a row of ticks: one tick for every turn of the drum.",
         "Ticks appear along the bottom of the tape and ride along with it. A fixed head lights up as each one passes."),
    "A real recorder works the same way, only finer and far faster.":
        ("A real recorder works the same way, only finer and far faster: thirty turns of the drum every second.",
         "A card, the toy beside a home video recorder: heads, lines on one stripe, time for one turn, slant of a stripe."),

    # ---- 4
    "Everything depends on the head staying on its stripe. Watch the tape speed up.":
        ("All of this depends on the head staying on its stripe. Watch what happens when the tape speeds up.",
         "Two gauges show drum speed and tape speed, both at normal. Then the tape-speed marker starts to climb."),
    "The head now cuts across the stripes. The signal breaks up at every crossing.":
        ("The stripes slide out from under the head, so it cuts across them. And at every crossing, the signal breaks up.",
         "Tape speed is at double. The head's trail slants across the stripes, and the plot fills with noise wherever it is between two."),
    "The machine watches those ticks and trims the tape speed to match.":
        ("The machine guards against this. It watches those ticks, and trims the tape's speed to match.",
         "The tape-speed marker comes back to normal and the head settles on a stripe again."),
    "It catches slow drifts like this one. Small, quick slips get through.":
        ("It catches slow drifts like this one. But small, quick slips get through.",
         "Everything back in step: clean signal, a tick under the fixed head that reads them once a turn."),

    # ---- 5
    "Lay one stripe out straight. The head reads along it at a steady speed.":
        ("Now lay one stripe out straight, like a ruler. The head reads along it at a steady speed.",
         "A ruler of three recorded lines: dark sync, gray, white post. A head moves along it, and the plot underneath draws the signal directly below."),
    "Each line should begin exactly on a steady beat. Right now it does.":
        ("Each line should begin exactly on a steady beat, marked here by the triangles. Right now, it does.",
         "Each triangle brightens as the trace reaches it, exactly as a new line begins."),
    "Slow the drum, and the head takes longer over each line. Every line arrives late.":
        ("Slow the drum, and the head takes longer over each line. Every line arrives late, and falls further behind.",
         "The drum-speed marker drops to half. The head crawls along the ruler while the plot draws long, stretched lines over the faint on-time ones."),
    "Back at full speed, the lines fit the beat again.":
        ("Back at full speed, the lines fit the beat again.",
         "Drum speed is normal. The bright trace lies on the faint one once more."),
    "Stretch the tape and the same thing happens: a longer line takes longer to read.":
        ("Now stretch the tape instead. The same thing happens: a longer line takes longer to read.",
         "The cells on the ruler are half as long again, and a tape-length gauge reads 1.5 times. The lines in the plot come out long again."),
    "No machine holds its speeds perfectly, and tape stretches a little as it is pulled.":
        ("Those were huge faults. But no machine holds its speeds perfectly, and tape stretches a little as it is pulled.",
         "Both gauges read normal, but the bright trace now runs slightly ahead of the faint one, then slightly behind."),
    "So every line arrives a little early or a little late. That is a time base error.":
        ("So every line arrives a little early, or a little late. That is called a time base error.",
         "Line after line starts just before or just after its triangle."),

    # ---- 6
    "Back to the television from part 1. Its sweep keeps a steady beat of its own.":
        ("Back to the television from part one. Its sweep across the screen keeps a steady beat of its own.",
         "The toy television: screen, its sideways sweep above it, the signal off the tape. The post is painted straight."),
    "Sync pulses steer that beat, but only slowly. It cannot jump for one late line.":
        ("The sync pulses from part one steer that beat, but only slowly. It cannot jump for one late line.",
         "The sweep above the screen draws the same even sawtooth, line after line."),
    "A line that arrives late is painted too far to the right. An early one, to the left.":
        ("So a line that arrives late gets painted too far to the right. And an early one, too far to the left.",
         "A chart marks how late each row's line was, and lamps say late, on time or early. Row by row, the marks move off center and the post moves with them."),
    "So anything straight up and down, like this post, comes out bent.":
        ("So anything that should be straight up and down, like this post, comes out bent.",
         "A whole picture painted with the errors: the marks on the chart trace the same curve as the post on the screen."),
    "Speed back up, and the bend becomes a wobble.":
        ("Now speed it back up, and the bend becomes a wobble.",
         "The other panels fade. The speed scale climbs to 15,734 lines a second and the bent post starts to sway."),
    "The cure is a time base corrector: it sends each line out again on a steady beat.":
        ("The cure is a machine called a time base corrector. It catches each line and sends it out again, exactly on the beat.",
         "The post keeps swaying."),
    "How it does that is part 3.":
        ("How it does that is part three.",
         "The post keeps swaying."),
}


def build(record: dict) -> tuple[str, list[str]]:
    """The script as Markdown, and a list of problems (empty if it is fit to write)."""
    return narration.build(record, LINES, "Why videotape playback wobbles", "helical_scan", "helical_scan_timing",
                           "9 lines, 0.5 lines a second, pace 1.5, tape at double speed, drum at half speed, "
                           "tape stretched 1.5 times, wobble 0.12 of a line",
                           notes=("Say \"time base\" as two words, and \"part one\", \"part three\" for the numerals.",))


def main(argv=None) -> int:
    return narration.main(argv, BEATS, OUT, LINES, build)


if __name__ == "__main__":
    sys.exit(main())
