"""Build script.md, the narration script, from the video's timing file.

The narration lives here, keyed by the caption it is spoken over. The times
come from the beats file the renderer writes, so after any change of pacing
run this again rather than editing script.md by hand:

    ./venv/bin/python blogs/color_under/build_script.py [BEATS_JSON [SCRIPT_MD]]

BEATS_JSON defaults to media/beats/color_under.json beside this file
(media is the symlink to the output folder); SCRIPT_MD to script.md beside it.
It refuses to write if a caption has no narration, if a narration line is no
longer used, or if a line is too long to say while its caption is up.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "viz"))

from avlib import narration  # noqa: E402

BEATS = HERE / "media" / "beats" / "color_under.json"
OUT = HERE / "script.md"


# caption on screen -> (narration, what the picture is doing)
LINES = {
    # ---- opening
    "A home video recorder has to put this picture's signal onto tape.":
        ("A home video recorder has to get the signal for this picture onto tape.",
         "The tape chapters' toy television paints its picture slowly: a white post on gray. The title is above it."),
    "Mapped from slow to fast, it is mostly brightness, with color near the fast end.":
        ("Map that signal from slow wiggles to fast ones, and it is mostly brightness, with the color tucked in near the fast end.",
         "Beside the television a map appears, \"What its signal is made of\": a wide yellow band named brightness, and inside its right-hand end a smaller green band named color. Under it, \"slower\" at the left and \"faster\" at the right."),
    "It will not go onto tape like that. The recorder rearranges it.":
        ("It will not go onto tape like that. So the recorder rearranges it first. Here is how.",
         "The television keeps painting beside the map."),

    # ---- 1
    "Suppose a recorder put the picture signal on tape just as it is.":
        ("Suppose a recorder put the picture signal onto the tape just as it is, and played it back.",
         "A plot, \"Recorded as it is, and played back\": two lines of the picture signal, each a dip for the sync pulse and a ramp from dark to bright. Beside it a small television paints the picture."),
    "Tape gives back strength unevenly: a weak patch dims the picture.":
        ("Tape does not give strength back evenly. Here is a weak patch: the signal sags over it, and the picture gets a dim stripe.",
         "A stretch of each line is shaded and named \"weak tape\". Inside it the played-back signal drops toward the bottom, and the small television's picture has a dark stripe down it."),
    "So the recorder puts a steady wave on the tape instead: a carrier.":
        ("So the recorder puts a steady wave on the tape instead: a carrier, like the one in the last appendix.",
         "A second plot appears under the first, on the same time axis: \"A carrier, played back off the same tape\". Even blue waves, half as tall where the tape is weak."),
    "The picture signal sets its speed: faster for white, slower in the sync pulse.":
        ("The picture signal sets how fast the carrier runs: faster where the picture is white, slower in the sync pulse. Its strength is left alone.",
         "The carrier's waves bunch together where the signal above is high and spread out where it dips. A gauge, \"Carrier speed\", slides between \"sync pulse\" and \"white\"."),
    "Over the weak patch the waves are smaller, but spaced as before.":
        ("Over the weak patch the waves are smaller. But they are spaced exactly as they would have been.",
         "In the shaded stretches the carrier's waves are half as tall, and no closer together or further apart than the signal asks."),
    "Playback only times the waves. Out comes the signal, unharmed.":
        ("On playback the recorder only times the waves. Out comes the picture signal, unharmed, weak patch or not.",
         "A third plot, \"Read back from the carrier's speed\": the whole ramp, straight through the shaded stretches. The television beside it paints the picture with no stripe."),
    "The toy carrier is slowed down, and its swing is exaggerated so it can be seen.":
        ("The toy carrier is slowed down, and its swing is exaggerated so that you can see it. A real one swings far less.",
         "A card, the toy against a VHS recorder. Waves in a line: 12 in the sync pulse and 36 at white, against about 216 and about 280. Waves a second: 6 and 18, against 3,400,000 and 4,400,000."),

    # ---- 2
    "Below: what fits on a tape. The faster the head sweeps, the faster the wiggle.":
        ("Under the signal's map is the tape's: how fast a wiggle it can hold. The faster the head sweeps, the faster that is.",
         "Two maps, one above the other, on one ruler marked 0 to 8 megahertz. Above, the picture signal: brightness and color. Below, \"On the tape\", a slab that runs the whole width."),
    "A home recorder's head sweeps slowly. Its tape is a narrow road.":
        ("A home recorder's head sweeps slowly, so its tape is a narrow road: it ends at about seven megahertz.",
         "The slab's right-hand end draws in until it stops at 7."),
    "The brightness carrier sways along it: 3.4 megahertz in sync, 4.4 at white.":
        ("Here is the brightness carrier on that road. It sways between three point four megahertz in the sync pulse and four point four at white.",
         "A blue upright mark, \"the carrier\", sways left and right over a yellow block that runs from 3.4 to 4.4, in step with the television's dot."),
    "What it carries takes room on each side of it, as on the last appendix's dial.":
        ("And what it carries takes room on each side of it, just as a station's picture did on the dial in the last appendix.",
         "The yellow block spreads out into a broad shape that reaches from about 1.2 to about 6.4."),
    "That fills the road, yet it carries only the slower 3 megahertz of the picture.":
        ("That all but fills the road. And for all that room, it carries only the slower three megahertz of the picture.",
         "In the upper map the brightness band is cut back from 4.2 to 3, leaving a faint outline where it was. The broad shape below is named \"brightness\"."),
    "The fast end is left out. And that is where the color lives.":
        ("The fast end of the picture signal is left out. And the fast end is where the color lives.",
         "A bracket under the upper map, from 3 to 4.5, reads \"left out\". The green color band sits right above it."),

    # ---- 3
    "So the recorder takes the signal apart: brightness one way, color the other.":
        ("So the recorder takes the picture signal apart. Brightness goes one way, and color goes the other.",
         "Under the television a small diagram appears, \"Taken apart\": one wire, \"picture signal\", goes into a box, and two come out, a yellow one named brightness and a green one named color."),
    "The color belongs at 3.58 megahertz. On the tape, the carrier is in its way.":
        ("The color belongs at three point five eight megahertz. But on the tape, that is right where the brightness carrier is.",
         "The color band appears in the tape's map at its own place, around 3.58, on top of the brightness. In the upper map it is trimmed to the narrow part that is kept."),
    "But the slow end of the road is empty.":
        ("But look at the slow end of the road. It is empty.",
         "The word \"empty\" appears at the left of the tape's map, where nothing is."),
    "So the color is slid down there: from 3.58 megahertz to 0.63.":
        ("So the color is slid down there: from three point five eight megahertz to zero point six three.",
         "The green band slides left along the tape's map, out from over the brightness, and comes to rest between 0 and 1.2."),
    "Engineers count slower as lower, so this is called color under.":
        ("Engineers count slower as lower. The color is now under the brightness, and this is called color under.",
         "The band at the slow end is named \"color\". Brightness and color now lie side by side on the tape, color at the slow end."),

    # ---- 4
    "Playback runs it all backward. Brightness is read from its carrier's speed.":
        ("Playback runs all of it backward. The brightness is read from the speed of its carrier, as in the first act.",
         "The upper map is now \"Played back\", and starts empty. The brightness band appears in it, from 0 to 3."),
    "The color is slid back up to 3.58 megahertz, where a television expects it.":
        ("The color is slid back up to three point five eight megahertz, which is where a television expects to find it.",
         "A green band appears in the upper map directly above the tape's color, then slides right until it is centered on 3.58."),
    "The two are put back together: a picture signal once more.":
        ("Then the two are put back together, and there is a picture signal once more, fit for any television.",
         "Under the television a diagram, \"Put back together\": two wires, brightness and color, go into a box and one, \"picture signal\", comes out."),
    "It costs detail. Brightness keeps 3 megahertz of its 4.2, and color far less.":
        ("All of this costs detail. The brightness keeps about three megahertz of its four point two, and the color keeps far less than that.",
         "Faint outlines of the two bands as they were broadcast appear behind what came back: the brightness's outline runs on to 4.2, and the color's reaches further toward the slow end."),
    "They came back by two routes, so the tape's wobble leaves them out of step.":
        ("And the two came back by different routes. So the tape's wobble, from part two, leaves them out of step with each other.",
         "Nothing new appears. The carrier's mark keeps swaying and the television keeps painting."),
    "Handing the two over apart is S-Video (appendix B3). Correctors are appendix A.":
        ("A recorder can also hand the two over still apart: that is S-Video, in appendix B3. And the kinds of corrector are in appendix A.",
         "The same picture, still running."),
}


def build(record: dict) -> tuple[str, list[str]]:
    """The script as Markdown, and a list of problems (empty if it is fit to write)."""
    return narration.build(record, LINES, "Fitting a color picture onto tape", "color_under", "color_under",
                           "9 lines, 0.5 lines a second, pace 1.5, a toy carrier of 12 waves to a line in the sync pulse and "
                           "36 at white, a weak patch that gives back half",
                           notes=("Say \"megahertz\" in full, the figures as \"three point five eight\" and \"zero point six "
                                  "three\", and \"part two\" and \"appendix B3\" as written.",))


def main(argv=None) -> int:
    return narration.main(argv, BEATS, OUT, LINES, build)


if __name__ == "__main__":
    sys.exit(main())
