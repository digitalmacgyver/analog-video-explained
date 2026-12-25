"""Build script.md, the narration script, from the video's timing file.

The narration lives here, keyed by the caption it is spoken over. The times
come from the beats file the renderer writes, so after any change of pacing
run this again rather than editing script.md by hand:

    ./venv/bin/python blogs/comb_filters/build_script.py [BEATS_JSON [SCRIPT_MD]]

BEATS_JSON defaults to media/beats/comb_filters.json beside this file
(media is the symlink to the output folder); SCRIPT_MD to script.md beside it.
It refuses to write if a caption has no narration, if a narration line is no
longer used, or if a line is too long to say while its caption is up.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "viz"))

from avlib import narration  # noqa: E402

BEATS = HERE / "media" / "beats" / "comb_filters.json"
OUT = HERE / "script.md"


# caption on screen -> (narration, what the picture is doing)
LINES = {
    # ---- opening
    "Appendix B1 ended here: false color on fine stripes, and dots where colors meet.":
        ("Appendix B1 ended here. The simple way of taking color out paints false color on fine stripes, and leaves "
         "dots where colors meet.",
         "The toy screen, repainted twice a second. Its stripes are smeared into shimmering bands of color, and the "
         "edge between green and magenta is marked on every row. A lamp says the television uses the simple way."),
    "The cure is a comb filter: it compares each line of the signal with its neighbors.":
        ("The cure is a comb filter. It compares each line of the signal with its neighbors.",
         "The lamp moves to \"a comb filter\". As the dot comes round, the stripes turn black and white and the marks "
         "at the edge go."),
    "There are several kinds. Each one mends a fault of the one before.":
        ("There are several kinds. Each one mends a fault of the one before.",
         "The clean picture goes on being painted."),

    # ---- 1
    "The signal again, a line at a time: this line, drawn over the line before it.":
        ("Here is the signal again, a line at a time. This line, in amber, is drawn over the line before it, in teal.",
         "A small screen shows the picture sent, with a ring on the line above the dot. Beside it a plot: the teal "
         "line is there whole, and the pen writes the amber one over it."),
    "The two are almost the same. Only the ripple differs: it is upside down.":
        ("The two are almost the same. Only the ripple differs. It is upside down.",
         "A close-up fades in under the small screen: two ripples, amber and teal, each the mirror image of the other."),
    "It was built that way: 227\u00bd ripples to a line. The odd half turns the next line over.":
        ("It was built that way: two hundred and twenty-seven and a half ripples to a line. The odd half turns the "
         "next line over.",
         "The pen writes another line. On the stripes amber covers teal exactly; on the colored patches the two "
         "ripples cross."),
    "Add the two lines: the ripples cancel, and what is left is the brightness.":
        ("Add the two lines together. The ripples cancel, and what is left is the brightness.",
         "A second plot fades in: flat across the colored patches, with the stripes whole. In the close-up a level "
         "white line appears between the two ripples."),
    "Take one from the other: the brightness cancels, and what is left is the color.":
        ("Take one from the other. Now the brightness cancels, and what is left is the color.",
         "A third plot fades in: ripple on the colored patches and nothing at all on the stripes."),
    "The fine stripes are the same on both lines, so they are not taken for color.":
        ("The fine stripes are the same on both lines. So they cancel too, and are not taken for color.",
         "The three plots are drawn again, line after line."),
    "Whole pictures, side by side. Comparing lines: no false color, and no dots.":
        ("Now whole pictures, side by side. Comparing lines gives no false color, and no dots.",
         "The plots give way to two large screens, running at two pictures a second. Left, the simple way: colored "
         "bands for stripes. Right, comparing lines: clean stripes, clean patches."),
    "That is a comb filter working one line at a time. Engineers call it a line comb.":
        ("That is a comb filter working one line at a time. Engineers call it a line comb.",
         "The two screens go on being painted."),

    # ---- 2
    "A harder picture: the patches of color now have a top edge and a bottom edge.":
        ("A harder picture. The patches of color now have a top edge and a bottom edge.",
         "The small screen shows green and magenta patches only in the middle rows. The plots are back."),
    "At an edge, the line before is not alike: half the ripple stays in the brightness.":
        ("At an edge, the line before is not alike. So the ripples do not cancel, and half the ripple stays in the "
         "brightness.",
         "The dot is on the top line of a patch. In the top plot this line ripples and the line before it is flat; "
         "in the brightness plot a half-size ripple is left."),
    "The cure: look at the line below as well, and lean on whichever is more alike.":
        ("The cure is to look at the line below as well, and lean on whichever neighbor is more alike.",
         "The plots change over. Line by line, the ring on the small screen sits on whichever neighbor matches. On "
         "a patch's top line that is the line below, and the brightness plot is flat again."),
    "Whole pictures. On the left, dots hang along the edges. On the right, none.":
        ("Whole pictures again. On the left, dots hang along the top and bottom edges. On the right, there are none.",
         "Two large screens. Left, a line comb: the patches' top and bottom rows are dotted and pale. Right: clean."),
    "It looks up and down as well as along the line. Engineers call it a 2D comb.":
        ("It looks up and down, as well as along the line. Engineers call it a two D comb.",
         "The two screens go on being painted."),

    # ---- 3
    "Harder still: fine stripes that lean. Every line now differs from its neighbors.":
        ("Harder still: fine stripes that lean. Now every line differs from its neighbors.",
         "On the small screen the stripes slant. In the top plot the two lines' stripes are out of step."),
    "With no neighbor alike, the comb falls back on the simple way: false color again.":
        ("With no neighbor alike, the comb can only fall back on the simple way. And the false color is back.",
         "The brightness plot shows the stripes blurred; the color plot shows ripple where the stripes are."),
    "One more place to look: the same line, one whole picture earlier.":
        ("There is one more place to look: the same line, one whole picture earlier.",
         "The plots change over. Now the teal line is the same line of the picture before, and it matches the amber "
         "one stripe for stripe."),
    "A picture has 525 lines, an odd number: so there, too, the ripple is upside down.":
        ("A picture has five hundred and twenty-five lines, an odd number. So there, too, the ripple is upside down.",
         "The dot is on a colored patch. In the close-up the two ripples are mirror images again, and the white "
         "line between them is level."),
    "If nothing has moved, the result is exact: no false color, fine stripes and all.":
        ("If nothing has moved, the result is exact. There is no false color, fine stripes and all.",
         "Two large screens. Left, a 2D comb: the leaning stripes are bands of false color. Right, comparing with the "
         "picture before: every stripe clean."),
    "It looks back in time as well. Engineers call it a 3D comb.":
        ("It looks back in time as well. Engineers call it a three D comb.",
         "The two screens go on being painted."),

    # ---- 4
    "But pictures move. Here the patches of color slide across the stripes and back.":
        ("But pictures move. Here the patches of color slide across the stripes, and back.",
         "Two large screens: the picture sent, and what a 3D comb paints. The patches step to the left over the "
         "stripes, pause, and step back."),
    "Where something has moved, this picture and the one before are not alike.":
        ("Where something has moved, this picture and the one before are not alike.",
         "On the right-hand screen the edges of the moving patches break up into stripes and dots."),
    "There the 3D comb leaves a mess, and the mess follows the movement.":
        ("There, the three D comb leaves a mess. And the mess follows the movement.",
         "The broken edges travel with the patches, out and back. Everything that keeps still stays clean."),

    # ---- 5
    "So a good comb chooses, spot by spot, which of these ways to trust.":
        ("So a good comb chooses, spot by spot, which of these ways to trust.",
         "Left, the 3D comb's picture, mess and all. Right, the same moving picture from a comb that chooses: nearly "
         "clean."),
    "On the left, now, a map: which way it used at each spot.":
        ("On the left, now, is a map of which way it used at each spot.",
         "The left-hand screen becomes a map in three colors, with a key under it."),
    "Where nothing has moved, it compares with the picture before.":
        ("Where nothing has moved, it compares with the picture before.",
         "Most of the map is one color: the picture before."),
    "Where something moved: neighboring lines. Failing those: the simple way.":
        ("Where something moved, it uses the neighboring lines. And failing those, the simple way.",
         "Round the moving patches the map shows the second color; in a strip where the leaning stripes have just "
         "been uncovered, the third. On the right, a little false color shows in that strip."),
    "It adapts to the picture. Engineers call it an adaptive comb.":
        ("It adapts to the picture. Engineers call it an adaptive comb.",
         "The map and the picture go on running."),
    "2D and 3D count directions: along the line, up and down, and back in time.":
        ("Two D and three D count the directions a comb looks in: along the line, up and down, and back in time.",
         "A card: four kinds of comb filter, and what each is called."),
    "Comparing lines and pictures needs every line on time. From tape, see Part 3.":
        ("Comparing lines and pictures only works if every line arrives on time. From tape, that takes the corrector "
         "of part three.",
         "The card stays up."),
    "And none of it is needed if brightness and color never share a wire: Appendix B3.":
        ("And none of it is needed if brightness and color never share a wire. That is appendix B3.",
         "The card stays up."),
}


def build(record: dict) -> tuple[str, list[str]]:
    """The script as Markdown, and a list of problems (empty if it is fit to write)."""
    return narration.build(record, LINES, "Color and brightness: comb filters", "comb_filters", "comb_filters",
                           "15 lines, 0.5 lines a second, pace 1.5, 36.5 ripples to a line, whole pictures at two a second",
                           notes=("Say \"two D\" and \"three D\" for 2D and 3D, \"part three\" and \"appendix B3\" for the "
                                  "numerals and letters.",))


def main(argv=None) -> int:
    return narration.main(argv, BEATS, OUT, LINES, build)


if __name__ == "__main__":
    sys.exit(main())
