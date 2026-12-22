"""Build script.md, the narration script, from the video's timing file.

The narration lives here, keyed by the caption it is spoken over. The times
come from the beats file the renderer writes, so after any change of pacing
run this again rather than editing script.md by hand:

    ./venv/bin/python blogs/rf_broadcast/build_script.py [BEATS_JSON [SCRIPT_MD]]

BEATS_JSON defaults to media/beats/rf_broadcast.json beside this file
(media is the symlink to the output folder); SCRIPT_MD to script.md beside it.
It refuses to write if a caption has no narration, if a narration line is no
longer used, or if a line is too long to say while its caption is up.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "viz"))

from avlib import narration  # noqa: E402

BEATS = HERE / "media" / "beats" / "rf_broadcast.json"
OUT = HERE / "script.md"


# caption on screen -> (narration, what the picture is doing)
LINES = {
    # ---- opening
    "In part 1, a picture signal reached this television down a wire.":
        ("In part one, a picture signal reached this television down a wire.",
         "Part 1's toy television paints its picture slowly. Beside it is the signal that steers its dot, under the words \"Down a wire\"."),
    "A broadcast has no wire. The same signal has to cross miles of open air.":
        ("A broadcast has no wire. The same signal has to cross miles of open air to reach the set.",
         "The signal fades away. In its place comes a wave whose height swells and shrinks, under the words \"Through the air\"."),
    "It makes the trip riding on a radio wave. Here is how.":
        ("It makes the trip riding on a radio wave. Here is how that works.",
         "The television keeps painting, and the wave keeps arriving."),

    # ---- 1
    "This is part 1's picture signal: one line of the picture, over and over.":
        ("This is the picture signal from part one: a single line of the picture, drawn over and over.",
         "A small television paints one line, dark to bright. Beside it the line's signal is plotted: a dip for the sync pulse, then a ramp."),
    "A radio wave can cross the air. This one is steady and fast: call it the carrier.":
        ("A radio wave can cross the air. This one is steady and fast. We will call it the carrier.",
         "Under the signal, on the same time axis, a plain wave appears: many quick waves, all the same height."),
    "Now let the picture signal set the carrier's strength, moment by moment.":
        ("Now let the picture signal set the strength of the carrier, moment by moment.",
         "The carrier's waves begin to grow and shrink in step with the signal above. A gauge appears: the carrier's strength, sliding between \"white\" and \"sync pulse\"."),
    "Follow the tops of the waves. Their outline is the shape of the picture signal.":
        ("Follow the tops of the waves. Their outline is the shape of the picture signal.",
         "A line in the signal's color is drawn along the tops of the carrier's waves."),
    "But it is upside down: weakest at white, strongest in the sync pulse.":
        ("But it is upside down. The carrier is weakest where the picture is white, and strongest in the sync pulse.",
         "Two brackets under the carrier: \"strongest in the sync pulse\" where the waves are tallest, \"weakest at white\" where they are smallest."),
    "The toy carrier is slowed down enormously. Its strengths are the real ones.":
        ("This toy carrier is slowed down enormously: a real one makes millions of waves a second. Its strengths are the real ones.",
         "A card, the toy against a real channel 2. Waves of carrier in one line: 30, about 3,500. Each second: 15, and 55,250,000. Strength in the sync pulse 100%, at full white 12½%, the same for both."),

    # ---- 2
    "A town has several stations. Each has a carrier of its own, at its own speed.":
        ("A town has several stations. Each one has a carrier of its own, running at its own speed.",
         "Three strips, Channel 2, Channel 4 and Channel 5: three carriers, each following a different picture. The waves are packed closer in each strip down."),
    "They all send at once. In the air, their waves pile up into one jumble.":
        ("They all send at once. In the air, their waves pile up into a single jumble.",
         "A fourth plot appears below, \"In the air: all of them at once\": an irregular scribble."),
    "Sort the carriers by speed, slower to the left and faster to the right: a dial.":
        ("To sort them out, line the carriers up by speed: slower to the left, faster to the right. That is a dial.",
         "The three strips give way to a bar marked \"slower\" at one end and \"faster\" at the other, numbered 2 to 6. Three blocks stand on it, each with a thin mark for its carrier."),
    "Each station has a slot of this dial to itself. That slot is its channel.":
        ("Each station has a slot of this dial all to itself. That slot is its channel.",
         "Stations stand in slots 2, 4 and 5; slots 3 and 6 are empty. Each carrier's mark bobs as its strength changes."),
    "A tuner is a window one slot wide. Only the station inside it gets through.":
        ("A tuner is a window, one slot wide. Only the station inside the window gets through.",
         "A frame appears around slot 2. A new plot, \"Through the tuner\", shows channel 2's carrier alone, and a list at the left lights \"Channel 2\"."),
    "Slide the window to another slot, and a different station comes through.":
        ("Slide the window along to another slot, and a different station comes through. The rest stay out.",
         "The frame slides from slot 2 to slot 4. What comes through the tuner dies away between slots, then becomes channel 4's carrier."),

    # ---- 3
    "Here is channel 4's slot, enlarged. Every slot is six megahertz wide.":
        ("Here is the slot of channel four, enlarged. Every slot is six megahertz wide: six million waves a second.",
         "Lines fan out from the frame on slot 4 to a large empty map, \"Inside channel 4\". A bracket under it reads 6 MHz. A note at the left: MHz is megahertz, millions of waves each second."),
    "The picture's carrier sits near the slow end of the slot.":
        ("The carrier for the picture sits near the slow end of the slot.",
         "A thin mark, \"picture carrier\", rises a little way in from the left edge of the slot."),
    "Carrying a picture takes room on the dial: a band on each side of the carrier.":
        ("Carrying a picture takes up room on the dial: a band on each side of the carrier.",
         "A wide block, \"the picture\", spreads to both sides of the carrier. Its left side runs out of the slot and off the map."),
    "Both sides hold the same picture, and both will not fit. Most of one is cut off.":
        ("Both sides hold the same picture, and both will not fit in the slot. So most of one side is cut off.",
         "The left side of the block shrinks until it ends at the slot's edge. What is left fits inside the slot."),
    "Color rides near the fast end of that band, a fixed distance from the carrier.":
        ("Color rides near the fast end of that band, at a fixed distance from the picture's carrier.",
         "A smaller green block, \"color\", rises inside the right-hand part of the picture's block."),
    "Sound has a carrier of its own, 4.5 megahertz faster than the picture's.":
        ("Sound has a carrier of its own, four and a half megahertz faster than the picture's.",
         "A pink mark, \"sound carrier\", appears just inside the right edge of the slot. A second bracket, from the picture carrier to it, reads 4.5 MHz."),
    "Sound does not change its carrier's strength. It nudges it faster and slower.":
        ("And sound does not change the strength of its carrier. It nudges the carrier a little faster and a little slower.",
         "The sound carrier's mark sways from side to side at a steady height. The picture carrier's mark bobs up and down and stays where it is."),

    # ---- 4
    "A television runs all of this backward. First, its tuner picks one slot.":
        ("A television runs all of this backward. First, its tuner picks out one slot.",
         "The dial again, with the tuner's frame on slot 2, and under it the carrier that comes through."),
    "It traces the outline of that carrier, and turns it the right way up.":
        ("Then it traces the outline of that carrier, and turns the outline the right way up.",
         "The outline is drawn along the carrier's tops. Below, a plot named \"Picture signal\" shows the same shape flipped over: sync at the bottom, white at the top."),
    "That is part 1's picture signal again. It steers the dot that paints the picture.":
        ("That is the picture signal of part one again. It steers the dot that paints the picture, exactly as before.",
         "A small television appears and paints channel 2's picture, line by line, from the recovered signal."),
    "The sound comes off its own carrier, by a separate path.":
        ("The sound comes off its own carrier, by a separate path.",
         "A small plot named \"Sound\" appears under the television: a slow, wandering curve."),
    "Tune to another slot: another carrier, another picture.":
        ("Tune to another slot, and there is another carrier, and another picture.",
         "The frame slides to slot 5. The carrier through the tuner changes, the picture signal changes with it, and the television paints a different picture."),
    "A video recorder is a tiny station too: it sends its picture on channel 3.":
        ("A video recorder is a tiny station too. It sends its picture down a cable, on channel three. Tune to three, and there it is.",
         "A new block rises in the empty slot 3, under the words \"a video recorder\". The frame slides onto it and the television paints the recorder's picture."),
    "Tape cannot hold this either. How a recorder rearranged it is the next appendix.":
        ("Tape cannot hold a signal arranged like this either. How a recorder rearranged it is the subject of the next appendix.",
         "The television keeps painting the recorder's picture."),
}


def build(record: dict) -> tuple[str, list[str]]:
    """The script as Markdown, and a list of problems (empty if it is fit to write)."""
    return narration.build(record, LINES, "Sending the picture through the air", "rf_broadcast", "rf_broadcast",
                           "9 lines, 0.5 lines a second, pace 1.5, 30 waves of carrier to a line, sound swing 0.1 MHz",
                           notes=("Say \"megahertz\" in full, \"part one\" and \"channel three\" for the numerals, and "
                                  "\"twelve and a half percent\" if the card is read out.",))


def main(argv=None) -> int:
    return narration.main(argv, BEATS, OUT, LINES, build)


if __name__ == "__main__":
    sys.exit(main())
