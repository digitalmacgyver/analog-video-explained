"""Build script.md, the narration script, from the video's timing file.

The narration lives here, keyed by the caption it is spoken over. The times
come from the beats file the renderer writes, so after any change of pacing
run this again rather than editing script.md by hand:

    ./venv/bin/python blogs/s_video/build_script.py [BEATS_JSON [SCRIPT_MD]]

BEATS_JSON defaults to media/beats/s_video.json beside this file
(media is the symlink to the output folder); SCRIPT_MD to script.md beside it.
It refuses to write if a caption has no narration, if a narration line is no
longer used, or if a line is too long to say while its caption is up.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "viz"))

from avlib import narration  # noqa: E402

BEATS = HERE / "media" / "beats" / "s_video.json"
OUT = HERE / "script.md"


# caption on screen -> (narration, what the picture is doing)
LINES = {
    # ---- opening
    "Appendix B showed this: a television painting color that was never sent.":
        ("Appendix B showed this: a television painting color that was never sent.",
         "The toy screen. Its dot paints a picture about once a second: fine stripes smeared into bands of color, "
         "then a green patch and a magenta one. Of two lamps beside it, \"One wire\" is lit."),
    "The same picture, down a different cable. The false color has gone.":
        ("Here is the same picture, sent down a different cable. The false color has gone.",
         "The lamp moves to \"Two wires\". As the dot comes round again, row by row, the stripes come out clean: "
         "light gray and dark gray."),
    "The cable is S-Video. It keeps brightness and color on two wires, not one.":
        ("The cable is S-Video. It keeps brightness and color on two wires, instead of one.",
         "The dot goes on painting the clean picture."),

    # ---- 1
    "A color picture starts out as two signals. One says how bright.":
        ("A color picture starts out as two signals. One says how bright.",
         "A small screen shows the picture sent. Beside it a plot of one line of signal, written by a pen: a sync "
         "pulse, a run of square stripes, then two flat steps."),
    "The other is the color: a ripple, with a short burst to time it by.":
        ("The other is the color: a ripple, with a short burst at the start of each line to time it by.",
         "A second plot fades in below, on the same axis: flat, with a short burst after the sync pulse and a block "
         "of ripple under each of the two colored patches."),
    "To travel on one wire, the two are added together.":
        ("To travel on one wire, the two are added together.",
         "A copy of each plot lifts off and the two slide toward each other, into a new plot that fades in between "
         "them. There they become one curve: the ripple riding on the brightness."),
    "That sum is the signal of parts 1 to 3 and Appendix B: composite video.":
        ("That sum is the signal of parts one to three, and of appendix B. It is called composite video.",
         "Three plots, written in step: brightness, the sum in amber, and color."),

    # ---- 2
    "The far end is handed only the sum. The two it was made from are gone.":
        ("The far end is handed only the sum. The two signals it was made from are gone.",
         "The brightness and color plots fade away. Only the amber sum is left, still being written."),
    "The television must guess them apart: slow changes as brightness, fast as color.":
        ("The television must guess them apart. The simple guess: slow changes are brightness, and fast ones are color.",
         "Two plots fade in, above and below the sum: what the television takes as brightness, and what it takes as "
         "color. Under each is a thin line, what was really sent."),
    "Fine stripes are fast too. They are taken as color: false color.":
        ("But fine stripes are fast too. They are taken as color: false color.",
         "A second small screen fades in: the picture painted. Its stripes are bands of color. In the bottom plot "
         "the stripes show up as ripple; in the top one they have almost gone."),
    "And where two colors meet, ripple is left in the brightness: dots.":
        ("And where two colors meet, a little ripple is left in the brightness. It shows as dots.",
         "In the top plot a kink leaves the thin line where the green begins and where green meets magenta."),

    # ---- 3
    "The two were only added to fit on one wire, or one channel on the air.":
        ("The two were only ever added to fit on one wire, or on one channel on the air.",
         "The sum, the two guesses and the two small screens, as before."),
    "A cable between two boxes has room for two wires. So never add them.":
        ("But a cable between two boxes has room for two wires. So never add them.",
         "The sum and the two guesses fade out. The brightness and color plots return, now headed wire 1 and wire 2, "
         "with nothing between them. The painted picture starts to come out clean, row by row."),
    "One carries brightness and the sync pulses. The other, the color and its burst.":
        ("One wire carries the brightness, with the sync pulses. The other carries the color, with its burst.",
         "The two plots are written in step. The dot works down the painted picture, leaving gray stripes behind it."),
    "The television has nothing to pull apart: no guess, no false color, no dots.":
        ("The television has nothing to pull apart. No guess, so no false color and no dots.",
         "The picture painted now matches the picture sent on every row."),

    # ---- 4
    "The plug has four pins: each signal has one, and one more for its return.":
        ("The plug has four pins. Each signal has a pin, and one more for its return.",
         "Between the two plots a drawing of the socket fades in: a round shell with four pins. The upper two are "
         "named color and brightness; the pin under each is its return."),
    "On equipment the two are lettered Y, for brightness, and C, for color.":
        ("On equipment the two are lettered Y, for brightness, and C, for color.",
         "The drawing's labels read \"Brightness (Y)\" and \"Color (C)\"."),
    "Brightness spans one volt, sync pulse to white. The color's burst is 0.286 volt.":
        ("The brightness signal spans one volt, from sync pulse to white. The color's burst is a little over a quarter "
         "of a volt.",
         "Under each name on the drawing is its size: \"1 volt, sync pulse to white\" and \"burst: 0.286 volt\"."),
    "Color is still a ripple timed against its burst. Timing matters as much as ever.":
        ("Nothing else has changed. Color is still a ripple, timed against its burst, and timing matters as much as ever.",
         "The color wire's plot goes on being written: the burst, then the two blocks of ripple."),

    # ---- 5
    "The same picture, sent both ways. Left: one wire, and the simple guess.":
        ("Now the same picture, sent both ways. On the left: one wire, and the simple guess.",
         "Two large screens side by side, painted in step, a picture every four seconds. The left one has bands of "
         "color where the stripes should be."),
    "Right: two wires. No false color, no dots, and the fine stripes stay fine.":
        ("On the right: two wires. No false color, no dots, and the fine stripes stay fine.",
         "The right-hand screen paints clean gray stripes beside the green and the magenta."),
    "Now feed the right-hand set a picture that was on one wire first.":
        ("Now feed the right-hand set a picture that was on one wire first, and only then split onto two.",
         "The right-hand screen's name changes to \"One wire first, then two wires\". As its dot comes round, its "
         "stripes fill with the same false color as the left."),
    "The damage is already in it. Two wires cannot undo an adding already done.":
        ("The damage is already in it. Two wires cannot undo an adding that has already been done.",
         "The two screens now paint the same damaged picture."),
    "It pays where the two are already apart: a video recorder's tape. See Appendix F.":
        ("So it pays where the two are already apart, as they are on a video recorder's tape. That is appendix F.",
         "The right-hand screen's name goes back to \"Two wires\", and row by row its stripes come out clean again."),
    "Brightness on one wire, color on another, and nothing to guess: S-Video.":
        ("Brightness on one wire, color on another, and nothing to guess. That is S-Video.",
         "The two screens side by side: bands of false color on the left, clean stripes on the right."),
}


def build(record: dict) -> tuple[str, list[str]]:
    """The script as Markdown, and a list of problems (empty if it is fit to write)."""
    return narration.build(record, LINES, "S-Video: color on a wire of its own", "s_video", "s_video",
                           "9 lines, 0.5 lines a second, pace 1.5, 36.5 ripples to a line, "
                           "four seconds to a picture on the two large screens",
                           notes=("Say \"part one\", \"appendix F\" for the numerals and letters, and \"S video\" for S-Video.",))


def main(argv=None) -> int:
    return narration.main(argv, BEATS, OUT, LINES, build)


if __name__ == "__main__":
    sys.exit(main())
