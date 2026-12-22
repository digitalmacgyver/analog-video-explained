# Fitting a color picture onto tape

*Analog video from the ground up, appendix F.*

[Appendix E](../rf_broadcast/article.md) ended on a map: one television
signal laid out from its slowest wiggles to its fastest, with the picture's
brightness taking most of the room and the color tucked in near the fast end.
It also ended on a promise. Tape cannot hold a signal arranged like that, and
a home video recorder had to rearrange it first.

This post walks through the animation
[`color_under.mp4`](media/color_under.mp4), which shows the rearranging. No
electronics background is needed. By the end you will know why a recorder
writes the brightness as the *speed* of a wave and not as its strength, why a
home tape is a narrow road, where the color goes, why the scheme is called
**color under**, and what it costs the picture.

The toy is the television of the earlier parts: a 9-line picture, painted at
half a line a second. The recorder's wave is slowed down far more than that,
and one thing about it is exaggerated, so that you can see it work. Both are
owned up to in a table further down. The real numbers in this post are those
of VHS, a home cassette format, in its American version.

## A signal that will not go onto tape

![A television painting the picture a recorder is handed](media/stills/color_under_hook/01_a_picture_to_record.png)

Here is the picture a recorder is handed, the white post on gray from the
tape chapters, and the dot that paints it.

![The map of what its signal is made of: brightness, with color near the fast end](media/stills/color_under_hook/02_what_it_is_made_of.png)

And here is the last appendix's map of what its signal is made of. Read it
from left to right as slow to fast: slow changes of brightness (a wall, a
sky) at the left, fast ones (fine detail) at the right. Brightness takes all
of it. Color rides inside the fast end.

That signal will not go onto tape as it is, for two separate reasons. The
video takes them one at a time.

## Speed, not strength

![The picture signal, recorded as it is and played back](media/stills/color_under_act1/01_as_it_is.png)

Start with the simplest thing a recorder could do: write the picture signal
onto the tape just as it is, strong where the signal is high and weak where it
is low, and read it back. The plot shows two lines of the signal: a dip for
the sync pulse, then a ramp from dark to bright. The small television beside
it paints what comes back.

![Over a weak patch of tape the signal sags and the picture dims](media/stills/color_under_act1/02_a_weak_patch.png)

The trouble is that tape does not give strength back evenly. A speck of dust,
a thin spot in the coating, a head riding a hair further from the tape: each
makes a patch that plays back weaker than it was recorded. In the toy, one
stretch of every line is a weak patch that gives back half. Over it the
signal sags, and since the height of this signal *is* the brightness, the
picture gets a dim stripe.

A handbook from one of the makers of studio recorders weighs up carrying
the picture as the strength of a wave, and rules it out: "such systems are
excessively sensitive to head-to-tape spacing". But it also points out what
tape is good at. Losses of that kind
"have the property that variations in them produce no time jitter": whether
the tape is close to the head or far from it, a mark on the tape passes the
head "at precisely the same moment". Tape is poor at *how much*. It is good
at *when*.

![A steady wave on the same tape: a carrier](media/stills/color_under_act1/03_a_plain_carrier.png)

So a recorder does not write the picture signal on the tape at all. It writes
a steady wave: a **carrier**, like the radio wave of the last appendix. Here
it is, played back off the same tape. The weak patch does to it exactly what
it did to the signal above: the waves there are half as tall.

![The picture signal now sets the carrier's speed](media/stills/color_under_act1/04_speed_follows_the_signal.png)

Now let the picture signal take hold of the carrier's *speed*. Where the
picture is bright the carrier runs fast, and its waves crowd together. In the
sync pulse it runs slow, and they spread out. Its strength is not touched.
This is the trick the last appendix's sound used. A broadcast picture set its
carrier's strength; a tape recorder cannot afford to, so it sets the speed.

Engineers call the speed of a wave its *frequency*, and this way of carrying
a signal *frequency modulation*: the FM of FM radio. How far the signal
pushes the carrier's speed is the *deviation*.

![Over the weak patch the waves are smaller, but spaced as before](media/stills/color_under_act1/05_smaller_not_slower.png)

Look at the carrier inside the weak patch. Its waves are smaller. But they
are no closer together and no further apart than they would have been on
good tape. The patch changed how much came back. It did not change when.

![Read back from the carrier's speed, the signal is unharmed](media/stills/color_under_act1/06_read_from_the_speed.png)

On playback the recorder ignores the height of the waves and only times them.
From how closely they follow one another it works out how fast the carrier
was running, and from that, what the picture signal must have been. The
bottom plot is the result: the whole ramp, straight through the weak
patches. The television beside it has no stripe.

(There is a limit. If a patch is so weak that the waves all but vanish, there
is nothing left to time, and the picture breaks up for that stretch. That is
the *dropout* that [part 3](../time_base_correction/article.md) patched.)

![The toy against a VHS recorder](media/stills/color_under_act1/07_the_real_numbers.png)

On a VHS tape the brightness carrier runs at 3.4 megahertz in the bottom of
the sync pulse and 4.4 megahertz at full white, with every level between on a
straight line. A megahertz is a million waves a second, so in the time of one
line of picture the real carrier makes about 216 waves at its slowest and
about 280 at its fastest. The toy makes 12 and 36. That is two cheats: the
toy carrier makes eighteen times too few waves in a line, so that you can
see them, and it runs three times faster at white than in the sync pulse,
where a real one runs only 1.3 times faster. With the real swing you could
hardly see the waves bunch up at all.

## A narrow road

![Two maps on one ruler: the picture signal above, the tape below](media/stills/color_under_act2/01_a_road.png)

That was the first reason. The second is about room. From here on the video
shows two maps, one above the other, on one ruler marked in megahertz. The
upper one is the picture signal: brightness out to 4.2 megahertz, color near
the fast end. The lower one is the tape: how fast a wiggle it can hold.

[Part 2](../helical_scan_timing/article.md) showed where that limit comes
from. A head lays the signal down as a row of marks, and a mark cannot be
made smaller than the head can write and read. The faster the head sweeps
over the tape, the more room each wiggle gets, and the faster a wiggle will
fit.

![A home recorder's road ends at 7 megahertz](media/stills/color_under_act2/02_a_narrow_road.png)

A studio machine of the time swept its heads over the tape at 1,000 inches a
second and could record wiggles up to 15 megahertz. A home recorder, with its
small drum and its slow, thrifty tape, managed 220 inches a second and 7
megahertz. That is the slab in the lower map: a narrow road.

![The brightness carrier on the road, swaying between 3.4 and 4.4](media/stills/color_under_act2/03_the_carrier.png)

Here is the brightness carrier on that road. A carrier is one speed at any
moment, so it is one thin mark, and it sways between 3.4 and 4.4 megahertz as
the picture goes from sync pulse to white. In the video it moves in step with
the dot on the small television.

![What it carries takes room on each side of it](media/stills/color_under_act2/04_room_on_each_side.png)

But a carrier that is carrying something is no longer a single pure wave. As
in the last appendix, what it carries takes up room on *both* sides of it,
and the finer the detail, the further out the room reaches. Engineers call
the two sides *sidebands*. On a VHS tape they reach down to about 1.2
megahertz and up to about 6.4.

![The road is full, and only the slower 3 megahertz of the picture got on](media/stills/color_under_act2/05_three_megahertz.png)

That all but fills the road. And for all that room, the carrier brings with
it only the slower part of the picture: about 3 megahertz of the 4.2 that
was broadcast. One servicing note puts it as 240 lines of detail across the
screen where a broadcast could show 330.

![The fast end is left out, and that is where the color lives](media/stills/color_under_act2/06_left_out.png)

So the fast end of the picture signal is left out. And the fast end is
exactly where the color lives.

## Room for the color

![A box with one wire in and two out: the signal taken apart](media/stills/color_under_act3/01_taken_apart.png)

The recorder's answer starts with taking the picture signal apart:
brightness one way, color the other. In the video this is a box with one
wire in and two out. How a circuit tells the two apart is a story of its own
([appendix B](../ntsc_color/article.md) and [appendix C](../comb_filters/article.md)). Engineers call the
two halves *luminance* and *chrominance*, or luma and chroma, or just Y and
C.

![The color belongs at 3.58 megahertz, where the brightness carrier already is](media/stills/color_under_act3/02_in_the_way.png)

The brightness goes onto the tape on its carrier, as before. The color is
the problem. It belongs at 3.58 megahertz, and on the tape that is right in
the middle of the brightness carrier's sway. It cannot stay there.

(In the upper map the color has also been trimmed. Only a narrow band of it,
about half a megahertz either side of its center, goes any further.)

![The slow end of the road is empty](media/stills/color_under_act3/03_room_at_the_slow_end.png)

But look at the slow end of the road. Below about 1.2 megahertz there is
nothing on it.

![The color slid down to 0.63 megahertz](media/stills/color_under_act3/04_slid_down.png)

So the recorder slides the color down there, from 3.58 megahertz to 0.63.
Nothing about the color is rewritten. Every wiggle in it is simply made
slower by the same amount, 2.95 megahertz, the way a tune can be moved down
the keyboard without changing the tune. On VHS the new place is exactly 40
times the rate at which lines go by, which comes to 629 kilohertz.

Engineers call the sliding *heterodyning*, the circuit that does it a
*mixer* or *frequency converter*, and a slide downward a *down-conversion*.

![Color under: the color at the slow end, the brightness above it](media/stills/color_under_act3/05_color_under.png)

Now both halves are on the tape at once, side by side on the map, and
neither is in the other's way. Engineers count slower as lower, so the color
is *under* the brightness, and that is the name. One servicing note says it
in a single sentence: "Because the color information is recorded at a lower
frequency than the luminance, it is called color under."

The slow end is also a kinder place for the color. The same note lists what
the move buys, and one item is that "the lower frequency inherently has
reduced frequency error": a tape's unsteady speed disturbs a slow wave less
than a fast one.

## Playing it back

![Brightness read back from its carrier's speed](media/stills/color_under_act4/01_brightness_read.png)

Playback runs all of it backward. The upper map is now what comes *off* the
tape. First the brightness: read from its carrier's speed, as in the first
act. It comes back from 0 to 3 megahertz.

![The color slid back up to 3.58 megahertz](media/stills/color_under_act4/02_color_slid_back.png)

Then the color. A television expects to find it at 3.58 megahertz, so the
recorder slides it back up by the 2.95 megahertz it came down.

![A box with two wires in and one out: the signal put back together](media/stills/color_under_act4/03_together_again.png)

And the two are added together again. What leaves the recorder is an
ordinary picture signal that any television can use: the second box, two
wires in and one out. In the servicing note's words, the color is
"heterodyned back up to its original 3.58 MHz frequency" and added to the
brightness, restoring the signal to "its original NTSC form".

### What it costs

![Faint outlines of what was broadcast, behind what came back](media/stills/color_under_act4/04_what_it_costs.png)

Not quite its original form. The faint outlines are the two bands as they
were broadcast. The brightness has lost everything past about 3 megahertz,
which is the fine detail: a VHS picture is softer than the broadcast it was
recorded from. The color kept only its narrow band, half a megahertz either
side, far less than the brightness kept, so colors on tape change slowly
across the screen and smear a little at sharp edges.

![The two halves came back by different routes](media/stills/color_under_act4/05_out_of_step.png)

The other cost is subtler, and it is why this appendix belongs in a series
about time base correctors. A tape's speed is never quite steady
([part 2](../helical_scan_timing/article.md)), and the two halves of the
picture now come off the tape by different routes. The brightness comes back
with all of the tape's wobble in it. The color does not: the wave used to
slide it back up is made to follow the tape's own unsteadiness, which
cancels most of the wobble out of the color. That is a good thing for the
color, and a home television copes with the result. But it leaves the halves
out of step with each other. The studio handbook describes the output as
"relatively stable chrominance encoded with relatively unstable luminance",
so that each half "now contains its own timebase error profile". The simple
corrector of [part 3](../time_base_correction/article.md) took one signal
with one wobble. This is two.

## Two doors out

![The same stage, still running](media/stills/color_under_act4/06_two_doors_out.png)

**S-Video ([appendix D](../s_video/article.md)).** Inside the recorder the brightness and the color
are already apart. Putting them back together only for the television to
pull them apart again is wasted effort, and each time it is done a little
more is lost. A recorder can hand the two over still apart, on two wires in
one cable. The servicing note says of the sharper recorders that came later:
"a Y/C connector is provided to feed the chroma and luminance signals
directly to specially equipped monitors."

**Kinds of corrector ([appendix A](../tbc_kinds/article.md)).** What can be done about a signal whose
timing wanders depends on how much of it a corrector can hold at once.

## What we simplified

The animation is a faithful miniature, but a miniature all the same.

- **The carrier is slowed down, and its swing is exaggerated.** 12 waves to a
  line in the sync pulse against about 216, and three times faster at white
  against 1.3 times. `--swing 1.3` shows the real proportion: the waves hardly
  seem to change.
- **Nothing could really be recorded "as it is".** The first plot is a
  thought experiment. A playback head answers only to change, so a signal
  that sits still at one level gives it nothing to read at all, and the
  studio handbook says flatly of a television signal that "it is impractical
  to record it without modulation". A carrier solves that problem too: it
  never sits still.
- **The weak patch is tidy.** It comes round at the same place on every line
  and gives back exactly half. Real weak patches come when they like.
- **Playback is shown as perfect.** The toy reads the carrier's speed
  exactly. A real circuit does it well, not perfectly, and adds a little
  noise of its own.
- **The maps are schematic.** The bands have straight sloping ends and the
  road ends in a clean edge. The places along the ruler are to scale.
- **The toy picture is black and white.** The toy carrier makes too few
  waves to carry color, so the color appears only on the maps.
- **The halves overlap a little.** The maps show brightness and color lying
  neatly apart on the tape. One servicing note admits that "the lower
  frequencies of the luminance signal mix slightly with the down-converted
  chroma signal."
- **One trick is left out.** Stripes of tape lie packed side by side, and a
  head picks up a little of its neighbors. To keep the neighbors' color out,
  the recorder turns the color wave a step further round on each line, one
  way on one head's stripes and the other way on the other's: "rotating the
  color phase for each horizontal line".
- **"Out of step" is only said.** The video states that the two halves come
  back with different timing. It does not show it.
- **VHS only, American version.** The other cassette formats of the time
  worked the same way with other numbers: Beta's brightness carrier swung
  between 3.6 and 4.8 megahertz, and its color went to 688 kilohertz.

## The real numbers, and where they come from

| Quantity | Value | Source |
|---|---|---|
| A picture signal cannot go onto tape as it is | a recorder has "a null at DC" (it gives back nothing for a level that sits still), so "it is impractical to record it without modulation" | Ampex, *Videotape Recording* (1986), p. 68 |
| A wave's strength is at the mercy of the tape | of a carrier whose strength carries the picture: "such systems are excessively sensitive to head-to-tape spacing" | Ampex, p. 68 |
| Timing is not | such losses "have the property that variations in them produce no time jitter"; a mark passes the head "at precisely the same moment" | Ampex, p. 68, Fig. 67 |
| Brightness is recorded as the speed of a carrier | "The luminance signal is then used to FM modulate a carrier before it is recorded on the video tape." | Sencore Tech Tip 189, "Comparison of VCR Formats" |
| The carrier's two speeds on VHS | 3.4 MHz in the sync pulse, 4.4 MHz at white, a straight line between | Sencore Tech Tip 189; the vhs-decode project's `vhsdecode/format_defs/vhs.py`; U.S. patent 5,606,423 |
| What a tape can hold | studio (Type C): 1,000 inches a second, 15 MHz; home video: 220 inches a second, 7 MHz | Ampex, p. 15, Table 1 |
| Room the brightness takes on tape | down "to about 1.2 MHz", up "to about 6.4 MHz" | U.S. patent 5,606,423 |
| Whole picture signal | brightness to 4.2 MHz; color at 3.579545 MHz | Ennes, *Television Broadcasting: Systems Maintenance*, pp. 60-61; SMPTE 170M, pp. 7-8 |
| Picture detail that survives | "the frequency range limits the resolution to 240 lines. The NTSC signal is capable of 330 lines of resolution."; a 3 MHz filter before recording; "only 2.5 MHz bandwidth" | Sencore Tech Tip 189; a servicing textbook page in the index (`tbc_description_pngs`, p. 52); U.S. patent 5,606,423 |
| The signal is taken apart first | the color "is separated from the NTSC composite video signal by a 3.58 MHz bandpass filter or comb filter" | Sencore Tech Tip 198, "Troubleshooting VCR Chroma Circuits" |
| The color is slid down | to 40 times the line rate, 629 kHz | vhs-decode, `format_defs/vhs.py`; Sencore Tech Tip 189 (table); the index's `decode_projects` entry, section 5 |
| Room the color takes on tape | "approximately 500 kHz on both sides" | U.S. patent 5,606,423 |
| The name | "Because the color information is recorded at a lower frequency than the luminance, it is called color under." | Sencore Tech Tip 198 |
| A slow wave is disturbed less | "the lower frequency inherently has reduced frequency error" | Sencore Tech Tip 198 |
| Playback | "The color-under signal is separated from the FM luminance and then heterodyned back up to its original 3.58 MHz frequency." | Sencore Tech Tip 198 |
| The color's slide back up follows the tape | the sync pulses off the tape "are used to correct the jitter" | Sencore Tech Tip 198 |
| The halves come back out of step | "relatively stable chrominance encoded with relatively unstable luminance"; each "now contains its own timebase error profile" | Ampex, p. 90 |
| The halves overlap a little | "The lower frequencies of the luminance signal mix slightly with the down-converted chroma signal." | Sencore Tech Tip 189 |
| The color wave is turned line by line | "rotating the color phase for each horizontal line", to "minimize chroma crosstalk"; opposite ways on the two heads' stripes (`NTSC_ROTATION = [-1, 1]`) | Sencore Tech Tip 198; vhs-decode, `format_defs/vhs.py` |
| Handing the halves over apart | "a Y/C connector is provided to feed the chroma and luminance signals directly to specially equipped monitors" | Sencore Tech Tip 189 |
| Another format | Beta: carrier 3.6 to 4.8 MHz, color at 688 kHz | Sencore Tech Tip 189 (text and table) |

Some figures are arithmetic on the rows above. A line lasts one 15,734.26th
of a second (SMPTE 170M), so a 3.4 megahertz carrier makes 3,400,000 /
15,734.26 = 216 waves in a line and a 4.4 megahertz one makes 280; 4.4 / 3.4
is 1.29. Forty times 15,734.26 is 629,371 waves a second, 0.63 megahertz, and
3.58 less 0.63 is the 2.95 megahertz of the slide. Half a megahertz either
side of 0.63 runs from 0.13 to 1.13 megahertz, just under the 1.2 where the
brightness begins. And 240 lines of 330 is 73 percent, which of 4.2
megahertz is 3.0.

How sure each of these is. The sources differ on how much brightness
survives: the patent says 2.5 megahertz, the servicing note's 240 lines works
out at 3.0, and the textbook page gives a 3 megahertz filter. This post says
"about 3". The widths of the two bands on tape (1.2 to 6.4 megahertz for
brightness, half a megahertz either side for color) rest on the patent
alone, which could only be read through a web page and not downloaded, so
they are the least certain figures here. How the color's half megahertz
compares with the color detail of a broadcast was not confirmed in any
source read, which is why this post says only that the color keeps far less
than the brightness does. The format's own standard was not read: it is
sold, not published.

Page numbers are pages of the PDF. The project's reference index (see
`docs/reference_index.md`) has the page text behind each row. The two
servicing notes, the decoder's source file and the patent are in the index as
`web_color_under`, with the exact words quoted here. The servicing notes are
machine-read scans in which some words run together; "FM modulate a carrier"
is printed there as "FM modulate acarrier".

## Make it yourself

```bash
./venv/bin/python viz/color_under.py --help
./venv/bin/python viz/color_under.py --quality draft        # a quick look at the whole video
./venv/bin/python viz/color_under.py --jobs 2               # the full 1080p video
./venv/bin/python viz/color_under.py --act 1 --swing 1.3 --quality medium   # the carrier's real swing
./venv/bin/python viz/color_under.py --act 1 --weak 0.2 --quality medium    # a much weaker patch of tape
./venv/bin/python viz/color_under.py --pace 1 --quality medium    # a brisker cut, to compare
./venv/bin/python viz/color_under.py --act capstone --frames 4    # one tape played back three ways, for looping
```

`--cycles` sets how many waves the toy carrier makes in a line at its
slowest, `--swing` how many times faster it runs at white, and `--weak` how
much of a signal's strength the weak patch gives back. `--hz` sets how fast
the toy runs and `--pace` how long each sentence stays up. The design and
storyboard are in
[`viz/color_under_project_plan.md`](../../viz/color_under_project_plan.md),
and the narration is in [`script.md`](script.md).
