"""Build script.md, the narration script, from the video's timing file.

The narration lives here, keyed by the caption it is spoken over. The times
come from the beats file the renderer writes, so after any change of pacing
run this again rather than editing script.md by hand:

    ./venv/bin/python blogs/ntsc_color/build_script.py [BEATS_JSON [SCRIPT_MD]]

BEATS_JSON defaults to media/beats/ntsc_color.json beside this file
(media is the symlink to the output folder); SCRIPT_MD to script.md beside it.
It refuses to write if a caption has no narration, if a narration line is no
longer used, or if a line is too long to say while its caption is up.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "viz"))

from avlib import narration  # noqa: E402

BEATS = HERE / "media" / "beats" / "ntsc_color.json"
OUT = HERE / "script.md"


# caption on screen -> (narration, what the picture is doing)
LINES = {
    # ---- opening
    "Parts 1 to 3 sent one number down the wire at each moment: how bright.":
        ("In parts one to three, the wire carried one number at each moment: how bright.",
         "The toy screen. Its dot paints a picture of bars in shades of gray, about once a second. A lamp says the "
         "wire carries brightness."),
    "A color picture travels on the same one wire. Where does the color fit?":
        ("But a color picture travels on the same one wire. So where does the color fit?",
         "As the dot comes round again the bars fill with color: white, yellow, cyan, green, magenta, red, blue. "
         "The lamp moves to \"brightness and color\"."),
    "It rides on top, as a fast ripple. And its timing says which color.":
        ("It rides on top of the brightness, as a fast ripple. And the ripple's timing says which color.",
         "The dot goes on painting the color bars."),

    # ---- 1
    "One line of a picture of bars. The signal says how bright.":
        ("Here is one line of that picture of bars. The signal says how bright each one is.",
         "A plot of one line of signal: a staircase stepping down. Under it, on the same axis, two rows being painted, "
         "both in gray."),
    "That signal was left as it was. Color was added as a small fast ripple on top.":
        ("That signal was left exactly as it was. The color was added as a small, fast ripple on top of it.",
         "A ripple grows on every step of the staircase but the first. The upper row turns to color, and the bars' "
         "names appear under it."),
    "A black-and-white set ignores the ripple, so the old sets went on working.":
        ("A black-and-white set ignores the ripple and paints the brightness, so the old sets went on working.",
         "The lower row stays gray, bar for bar, while the upper one is in color. A thin white line inside the ripple "
         "traces the old staircase."),
    "The real ripple is far finer: 227\u00bd to a line. This one is drawn fat, to be seen.":
        ("The real ripple is far finer: two hundred and twenty-seven and a half to a line. "
         "This one is drawn fat, to be seen.",
         "The line is drawn again: about four ripples to each bar."),

    # ---- 2
    "How big the ripple is says how strong the color is.":
        ("How big the ripple is says how strong the color is.",
         "A new line: flat at first, then a ripple that grows steadily toward the right."),
    "No ripple is gray. A small ripple is a pale color, a big one a strong color.":
        ("No ripple at all is gray. A small ripple is a pale color. A big ripple is a strong color.",
         "The color row runs from gray, through pale red, to a strong red where the ripple is biggest."),
    "The brightness underneath has not changed: the black-and-white row is flat.":
        ("The brightness underneath has not changed at all. The black-and-white row is one flat gray.",
         "The thin white line inside the ripple is level, and the lower row is the same gray from end to end."),

    # ---- 3
    "Which color? That is in the ripple's timing: when its crests come.":
        ("Which color? That is in the ripple's timing: exactly when its crests come.",
         "A line with the same size of ripple all the way across. The row under it runs through every color."),
    "Timing against what? Every line begins with a short burst of bare ripple.":
        ("Timing against what? Every line begins with a short burst of bare ripple, always the same.",
         "A frame appears round the two ripples that sit just after the sync pulse."),
    "The television keeps a ripple of its own going, in step with that burst.":
        ("The television keeps a steady ripple of its own going, in step with that burst.",
         "A close-up panel fades in: a gray ripple, the television's own, under a band of color with six names over it."),
    "Up close: across this line, the arriving ripple comes later and later.":
        ("Here it is up close. Across this line, the ripple that arrives comes later and later against the television's own.",
         "In the close-up an amber ripple slides slowly to the right against the gray one, and a pointer on its crest "
         "moves along the band."),
    "Where its crest falls says which color.":
        ("Where its crest falls says which color.",
         "The pointer is between magenta and blue on the band, and the dot on the row above is painting that purple."),
    "The color bars again: each bar's ripple has its own size and its own timing.":
        ("Back to the color bars. Each bar's ripple has its own size, and its own timing.",
         "The bars return. In the close-up the amber ripple jumps to a new size and a new place for each bar."),

    # ---- 4
    "A new picture: fine stripes, and green against magenta.":
        ("A new picture: fine black-and-white stripes, and a green patch against a magenta one.",
         "A small screen shows the picture sent. Beside it the signal of one line: a run of square stripes, then two "
         "blocks of ripple."),
    "The television is handed one signal. It must pull brightness and color apart.":
        ("The television is handed just the one signal. It has to pull the brightness and the color apart again.",
         "The signal is drawn line after line as the dot works down the small screen."),
    "The simple way: what changes slowly is brightness, and the fast ripple is color.":
        ("The simple way is to say: whatever changes slowly is brightness, and the fast ripple is color.",
         "Two more plots fade in under the signal, on the same axis: what is taken as brightness, and what is taken as color."),
    "But fine stripes are fast too. They are taken for color that was never sent.":
        ("But fine stripes are fast too. They are taken for color, color that was never sent.",
         "A second small screen fades in: the picture painted. Its stripes are smeared into bands of false color. "
         "In the bottom plot the stripes show up as ripple."),
    "Where two colors meet, some ripple is left behind in the brightness: dots.":
        ("And where two colors meet, a little ripple is left behind in the brightness. It shows as dots.",
         "A kink in the middle plot where green meets magenta; on the painted picture, a bright or dark mark at that "
         "edge on every row."),
    "Run it faster: the false color shimmers, and the dots flicker.":
        ("Run it faster, and the false color shimmers, and the dots flicker.",
         "The plots fade out and a large copy of the painted picture takes their place. The clock speeds up to five "
         "pictures a second."),
    "Smooth away everything fast, and the fine detail goes with the false color.":
        ("There are three ways out. Smooth away everything fast, and the fine detail goes along with the false color.",
         "A card: three ways of dealing with it. The first row: a simple filter."),
    "Compare each line with its neighbor: a comb filter. That is Appendix B2.":
        ("Or compare each line with its neighbor. That is a comb filter, and it is appendix B2.",
         "The card's second row: a comb filter."),
    "Or never mix the two at all, and use two wires. That is S-Video: Appendix B3.":
        ("Or never mix the two at all, and use two wires. That is S-Video, in appendix B3.",
         "The card's third row: S-Video."),

    # ---- 5
    "One last thing. Color is told by timing, so a timing error is a color error.":
        ("One last thing. Color is told by timing. So an error in timing is an error in color.",
         "One line of flat orange. In the close-up the arriving ripple sits still, its crest between yellow and red."),
    "Here the ripple arrives a tenth of a cycle late, then as far early.":
        ("Here the ripple is made to arrive a tenth of a cycle late, and then just as far early.",
         "The amber ripple drifts to the right in the close-up, and the row turns from orange to pink."),
    "Nothing else about the signal changes. Only the color does.":
        ("Nothing else about the signal changes. Only the color does.",
         "The ripple drifts back the other way. The plot of the signal looks the same as ever."),
    "In the real signal, a few billionths of a second is enough to change a color.":
        ("In the real signal, an error of a few billionths of a second is enough to change a color.",
         "The ripple is now early: its crest is close to yellow, and the row is yellow."),
    "No tape machine holds its timing that steady. Color on tape took more tricks.":
        ("No tape machine can hold its timing that steady. Color on tape took more tricks still.",
         "The row keeps drifting between yellow, orange and pink."),
    "Brightness, and a ripple whose size and timing are the color: all on one wire.":
        ("So that is color: brightness, and a ripple whose size and timing are the color. All on one wire.",
         "The row keeps drifting as the line is drawn again."),
}


def build(record: dict) -> tuple[str, list[str]]:
    """The script as Markdown, and a list of problems (empty if it is fit to write)."""
    return narration.build(record, LINES, "Color and brightness on one wire", "ntsc_color", "ntsc_color",
                           "9 lines, 0.5 lines a second, pace 1.5, 36.5 ripples to a line, a slip of a tenth of a cycle",
                           notes=("Say \"part one\", \"appendix B2\" for the numerals and letters, and \"S video\" for S-Video.",))


def main(argv=None) -> int:
    return narration.main(argv, BEATS, OUT, LINES, build)


if __name__ == "__main__":
    sys.exit(main())
