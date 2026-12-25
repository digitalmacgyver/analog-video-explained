# Fitting a color picture onto tape

*Analog video from the ground up, appendix D.*

[Appendix C](../rf_broadcast/article.md) ended on a map: one television
signal laid out from its slowest wiggles to its fastest, with the picture's
brightness taking most of the room and the color tucked in near the fast end.
It also ended on a promise. Tape cannot hold a signal arranged like that, and
a home video recorder had to rearrange it first.

The video at the top of this page shows the rearranging. No electronics
background is needed. By the end you will know why a recorder writes the
brightness as the *speed* of a wave and not as its strength, why a home tape
is a narrow road, where the color goes, why the scheme is called
**color under**, and what it costs the picture.

The page then goes a step further than the video.
[Color-under recording in detail](#color-under-recording-in-detail) gives the real frequencies, shows how a signal
is slid down and back, and says how a recorder keeps the neighboring
stripe's color out, what S-VHS changes, and why a tape's color defeats a
comb filter. That last point may explain something measured on real video
processors: see {{page eval-tbc-on "What \"TBC on\" does to a clean signal"}}.

The toy is the television of the earlier parts: a 9-line picture, painted at
half a line a second. The recorder's wave is slowed down far more than that,
and one thing about it is exaggerated, so that you can see it work. Both are
owned up to in a table further down. The real numbers in this post are those
of VHS, a home cassette format, in its American version.

## Overview: why the picture signal cannot be recorded as it is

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

## Frequency modulation: brightness as a carrier's speed

![The picture signal, recorded as it is and played back](media/stills/color_under_act1/01_as_it_is.png)

Start with the simplest thing a recorder could do: write the picture signal
onto the tape just as it is, strong where the signal is high and weak where it
is low, and read it back. The plot shows two lines of the signal: a dip for
the sync pulse, then a ramp from dark to bright. The small television beside
it paints what comes back.

![Over a weak patch of tape the signal sags and the picture dims](media/stills/color_under_act1/02_a_weak_patch.png)

The trouble is that tape does not give strength back evenly. A speck of dust,
a thin spot in the coating, a head riding a hair further from the tape: each
makes a patch that plays back weaker than it was
recorded.[@backman p.1; @ampex1986 p.24; @ampex1986 p.68] In the toy, one
stretch of every line is a weak patch that gives back half. Over it the
signal sags, and since the height of this signal *is* the brightness, the
picture gets a dim stripe.

A handbook from one of the makers of studio recorders weighs up carrying
the picture as the strength of a wave, and rules it out: "such systems are
excessively sensitive to head-to-tape spacing". But it also points out what
tape is good at. Losses of that kind
"have the property that variations in them produce no time jitter": whether
the tape is close to the head or far from it, a mark on the tape passes the
head "at precisely the same moment".[@ampex1986 p.68] Tape is poor at
*how much*. It is good at *when*.

![A steady wave on the same tape: a carrier](media/stills/color_under_act1/03_a_plain_carrier.png)

So a recorder does not write the picture signal on the tape at all. It writes
a steady wave: a **carrier**, like the radio wave of the last
appendix.[@ampex1986 p.14] Here it is, played back off the same tape. The
weak patch does to it exactly what it did to the signal above: the waves
there are half as tall.

![The picture signal now sets the carrier's speed](media/stills/color_under_act1/04_speed_follows_the_signal.png)

Now let the picture signal take hold of the carrier's *speed*. Where the
picture is bright the carrier runs fast, and its waves crowd together. In the
sync pulse it runs slow, and they spread out.[@sencore-189] Its strength is
not touched. This is the trick the last appendix's sound used. A broadcast
picture set its carrier's strength; a tape recorder cannot afford to, so it
sets the speed.[@cfr-73-681; @ampex1986 p.68]

Engineers call the speed of a wave its *frequency*, and this way of carrying
a signal *frequency modulation*: the FM of FM radio. How far the signal
pushes the carrier's speed is the *deviation*.[@cfr-73-681; @sencore-189]

![Over the weak patch the waves are smaller, but spaced as before](media/stills/color_under_act1/05_smaller_not_slower.png)

Look at the carrier inside the weak patch. Its waves are smaller. But they
are no closer together and no further apart than they would have been on
good tape. The patch changed how much came back. It did not change when.

![Read back from the carrier's speed, the signal is unharmed](media/stills/color_under_act1/06_read_from_the_speed.png)

On playback the recorder ignores the height of the waves and only times them.
From how closely they follow one another it works out how fast the carrier
was running, and from that, what the picture signal must have
been.[@ampex1986 p.76] The bottom plot is the result: the whole ramp,
straight through the weak patches. The television beside it has no stripe.

(There is a limit. If a patch is so weak that the waves all but vanish, there
is nothing left to time, and the picture breaks up for that
stretch.[@ampex1986 p.68] That is the *dropout* that
[part 3](../time_base_correction/article.md) patched.)

![The toy against a VHS recorder](media/stills/color_under_act1/07_the_real_numbers.png)

On a VHS tape the brightness carrier runs at 3.4 megahertz in the bottom of
the sync pulse and 4.4 megahertz at full white, with every level between on a
straight line.[@sencore-189; @vhs-decode-vhs-py] A megahertz is a million
waves a second, so in the time of one line of picture the real carrier makes
about 216 waves at its slowest and about 280 at its fastest. The toy makes 12
and 36. That is two cheats: the toy carrier makes eighteen times too few
waves in a line, so that you can see them, and it runs three times faster at
white than in the sync pulse, where a real one runs only 1.3 times faster.
With the real swing you could hardly see the waves bunch up at all.

## The tape's bandwidth: too narrow for the whole signal

![Two maps on one ruler: the picture signal above, the tape below](media/stills/color_under_act2/01_a_road.png)

That was the first reason. The second is about room. From here on the video
shows two maps, one above the other, on one ruler marked in megahertz. The
upper one is the picture signal: brightness out to 4.2 megahertz, color near
the fast end.[@ennes pp.60-61; @smpte170m p.7] The lower one is the tape:
how fast a wiggle it can hold.

[Part 2](../helical_scan_timing/article.md) showed where that limit comes
from. A head lays the signal down as a row of marks, and a mark cannot be
made smaller than the head can write and read. The faster the head sweeps
over the tape, the more room each wiggle gets, and the faster a wiggle will
fit.[@ampex1986 p.15]

![A home recorder's road ends at 7 megahertz](media/stills/color_under_act2/02_a_narrow_road.png)

A studio machine of the time swept its heads over the tape at 1,000 inches a
second and could record wiggles up to 15 megahertz. A home recorder, with its
small drum and its slow, thrifty tape, managed 220 inches a second and 7
megahertz.[@ampex1986 p.15] That is the slab in the lower map: a narrow
road.

![The brightness carrier on the road, swaying between 3.4 and 4.4](media/stills/color_under_act2/03_the_carrier.png)

Here is the brightness carrier on that road. A carrier is one speed at any
moment, so it is one thin mark, and it sways between 3.4 and 4.4 megahertz as
the picture goes from sync pulse to white.[@sencore-189] In the video it
moves in step with the dot on the small television.

![What it carries takes room on each side of it](media/stills/color_under_act2/04_room_on_each_side.png)

But a carrier that is carrying something is no longer a single pure wave. As
in the last appendix, what it carries takes up room on *both* sides of it,
and the finer the detail, the further out the room reaches. Engineers call
the two sides *sidebands*.[@ampex1986 p.69] On a VHS tape they reach down to
about 1.2 megahertz and up to about 6.4.[@pat-5606423]

![The road is full, and only the slower 3 megahertz of the picture got on](media/stills/color_under_act2/05_three_megahertz.png)

That all but fills the road. And for all that room, the carrier brings with
it only the slower part of the picture: about 3 megahertz of the 4.2 that
was broadcast.[@servicing p.52] One servicing note puts it as 240 lines of
detail across the screen where a broadcast could show 330.[@sencore-189]

![The fast end is left out, and that is where the color lives](media/stills/color_under_act2/06_left_out.png)

So the fast end of the picture signal is left out. And the fast end is
exactly where the color lives.

## Color-under: moving the color below the brightness

![A box with one wire in and two out: the signal taken apart](media/stills/color_under_act3/01_taken_apart.png)

The recorder's answer starts with taking the picture signal apart:
brightness one way, color the other.[@sencore-189; @sencore-198] In the
video this is a box with one wire in and two out. How a circuit tells the two
apart is a story of its own
([appendix B1](../ntsc_color/article.md) and [appendix B2](../comb_filters/article.md)). Engineers call the
two halves *luminance* and *chrominance*, or luma and chroma, or just Y and
C.[@sencore-189; @pat-5606423; @vhs-decode-vhs-py]

![The color belongs at 3.58 megahertz, where the brightness carrier already is](media/stills/color_under_act3/02_in_the_way.png)

The brightness goes onto the tape on its carrier, as before. The color is
the problem. It belongs at 3.58 megahertz,[@smpte170m p.7] and on the tape
that is right in the middle of the brightness carrier's sway. It cannot stay
there.

(In the upper map the color has also been trimmed. Only a narrow band of it,
about half a megahertz either side of its center, goes any
further.[@pat-5606423])

![The slow end of the road is empty](media/stills/color_under_act3/03_room_at_the_slow_end.png)

But look at the slow end of the road. Below about 1.2 megahertz there is
nothing on it.[@pat-5606423]

![The color slid down to 0.63 megahertz](media/stills/color_under_act3/04_slid_down.png)

So the recorder slides the color down there, from 3.58 megahertz to 0.63.
Nothing about the color is rewritten. Every wiggle in it is simply made
slower by the same amount, 2.95 megahertz, the way a tune can be moved down
the keyboard without changing the tune. On VHS the new place is exactly 40
times the rate at which lines go by, which comes to 629
kilohertz.[@vhs-decode-vhs-py; @sencore-189]

Engineers call the sliding *heterodyning*, the circuit that does it a
*mixer* or *frequency converter*, and a slide downward a
*down-conversion*.[@sencore-189; @sencore-198; @src-vhsdecode-chroma]

![Color under: the color at the slow end, the brightness above it](media/stills/color_under_act3/05_color_under.png)

Now both halves are on the tape at once, side by side on the map, and
neither is in the other's way. Engineers count slower as lower, so the color
is *under* the brightness, and that is the name. One servicing note says it
in a single sentence: "Because the color information is recorded at a lower
frequency than the luminance, it is called color under."[@sencore-198]

The slow end is also a kinder place for the color. The same note lists what
the move buys, and one item is that "the lower frequency inherently has
reduced frequency error": a tape's unsteady speed disturbs a slow wave less
than a fast one.[@sencore-198]

## Playback: restoring the color

![Brightness read back from its carrier's speed](media/stills/color_under_act4/01_brightness_read.png)

Playback runs all of it backward.[@sencore-198] The upper map is now what
comes *off* the tape. First the brightness: read from its carrier's speed,
as in the first act. It comes back from 0 to 3 megahertz.

![The color slid back up to 3.58 megahertz](media/stills/color_under_act4/02_color_slid_back.png)

Then the color. A television expects to find it at 3.58 megahertz, so the
recorder slides it back up by the 2.95 megahertz it came down.

![A box with two wires in and one out: the signal put back together](media/stills/color_under_act4/03_together_again.png)

And the two are added together again. What leaves the recorder is an
ordinary picture signal that any television can use: the second box, two
wires in and one out. In the servicing note's words, the color is
"heterodyned back up to its original 3.58 MHz frequency" and added to the
brightness, restoring the signal to "its original NTSC
form".[@sencore-198]

### What the scheme costs the picture

![Faint outlines of what was broadcast, behind what came back](media/stills/color_under_act4/04_what_it_costs.png)

What comes back is not quite the original form. The faint outlines are the
two bands as they
were broadcast. The brightness has lost everything past about 3 megahertz,
which is the fine detail: a VHS picture is softer than the broadcast it was
recorded from.[@sencore-189; @servicing p.52] The color kept only its narrow
band, half a megahertz either side, far less than the brightness kept, so
colors on tape change slowly across the screen and smear a little at sharp
edges.[@pat-5606423]

![The two halves came back by different routes](media/stills/color_under_act4/05_out_of_step.png)

The other cost is subtler, and it is why this appendix belongs in a series
about time base correctors. A tape's speed is never quite steady
([part 2](../helical_scan_timing/article.md)), and the two halves of the
picture now come off the tape by different routes. The brightness comes back
with all of the tape's wobble in it. The color does not: the wave used to
slide it back up is made to follow the tape's own unsteadiness, which
cancels most of the wobble out of the color.[@sencore-198] That is a good
thing for the color, and a home television copes with the
result.[@ampex1986 p.90] But it leaves the halves out of step with each
other. The studio handbook describes the output as
"relatively stable chrominance encoded with relatively unstable luminance",
so that each half "now contains its own timebase error
profile".[@ampex1986 p.90] The simple corrector of
[part 3](../time_base_correction/article.md) took one signal with one
wobble. This is two.

## Related topics: S-Video and kinds of corrector

![The same stage, still running](media/stills/color_under_act4/06_two_doors_out.png)

**S-Video ([appendix B3](../s_video/article.md)).** Inside the recorder the brightness and the color
are already apart. Putting them back together only for the television to
pull them apart again is wasted effort, and each time it is done a little
more is lost.[@pat-4922331] A recorder can hand the two over still apart, on
two wires in one cable. The servicing note says of the sharper recorders
that came later: "a Y/C connector is provided to feed the chroma and
luminance signals directly to specially equipped monitors."[@sencore-189]

**Kinds of corrector ([appendix A](../tbc_kinds/article.md)).** What can be done about a signal whose
timing wanders depends on how much of it a corrector can hold at once.

## Color-under recording in detail

The video stops at where each half of the picture goes on the tape. This
part is for a reader who wants the real numbers, and the two tricks the
video leaves out.

### Carrier frequencies in VHS

The height of a picture signal is counted in IRE units, with white at 100
and the bottom of the sync pulse at −40.[@smpte170m p.8] A working VHS
decoder puts white at 4.4 MHz and moves the brightness carrier 1 MHz for
those 140 units: about 7,143 Hz for each.[@vhs-decode-vhs-py] One patent
adds the level between: sync tips "at about 3.4 MHz, black level is at about
3.7 MHz and white level is at about 4.4 MHz."[@pat-5606423] A studio
recorder had more room: its carrier ran at 8 to 10 MHz, for detail up to
about 5 MHz.[@ampex1986 p.69]

The color sits at 40 times the line rate. There are 15,734.26 lines a
second,[@smpte170m pp.7-8] so that is about 629,370 Hz.[@vhs-decode-vhs-py]

The servicing note says every standard cassette format of its day recorded
this way, each with its own numbers.[@sencore-189] The European version of
VHS is one: its carrier runs from 3.8 to
4.8 MHz.[@vhs-decode-vhs-py; @servicing p.52]

### Frequency conversion: moving the color down and back

Mix a signal with a steady wave and two copies of it come out: one at the
sum of the two frequencies and one at the
difference.[@src-vhsdecode-chroma] The recorder keeps the lower copy: "A low
pass filter after the frequency converter passes only the difference, or
color-under signal."[@sencore-198] Playback mixes again and keeps the copy
that lands back at 3.58 MHz.[@sencore-198; @src-vhsdecode-chroma]

The color is steadied in that second mixing. The sync pulses that come off
the tape "have jitter (fast frequency changes) caused by the mechanical
instabilities of the VCR. These pulses are used to correct the
jitter."[@sencore-198] The steady wave is made to wobble with them, and the
difference between two things that wobble together holds still. The note
counts this among the gains of moving the color: it "can be referenced to
other signals for near-perfect phase and frequency
reproduction".[@sencore-198]

### Crosstalk: keeping the neighboring stripe's color out

The stripes of [part 2](../helical_scan_timing/article.md) lie side by side,
and a head picks up a little of its neighbors.[@ampex1986 p.24] VHS leaves
little or no gap between them. It tilts the gaps of its two heads at
different angles, which the studio handbook calls **azimuth recording**: it
"permits the reduction or elimination of inter-track guard
bands".[@ampex1986 p.104; @sony-svo9500]

In the handbook's formula, what a tilted head loses shrinks as the marks on
the tape get longer,[@ampex1986 p.23] and it calls reading a neighbor "a
long wavelength phenomenon".[@ampex1986 p.25] The color's marks are several
times longer than the brightness carrier's, so the tilt protects the color
least.

The color gets a defense of its own: "Color-under formats use phase
shifting to minimize chroma crosstalk by rotating the color phase for each
horizontal line."[@sencore-198] On American VHS the step is a quarter turn
of the wave, forward on one head's stripes and backward on the
other's.[@src-vhsdecode-chroma] Playback turns its own stripe's color
back.[@src-vhsdecode-chroma] A neighbor's leak was turned the other way, so
it comes out a further half turn round on every line: against the wanted
color, it turns over from each line to the next. That is what a line comb of
[appendix B2](../comb_filters/article.md) works on, and one software decoder
applies such a comb here with the note "VCRs do this to reduce
crosstalk."[@src-vhsdecode-chroma]

### Comb filters and a tape's color: why they fail

The comb filters of [appendix B2](../comb_filters/article.md) depend on a
count: exactly 227½ ripples of color to every line.[@smpte170m p.8] Off a
tape that count no longer holds. The color has been steadied and the lines
have not, so the recorder puts out a "color subcarrier which is not coherent
with horizontal sync".[@ampex1986 p.90] As the lines stretch and shrink, the
number of ripples in each one changes.

A television copes: "a high quality picture can be obtained by viewing this
signal on a color monitor".[@ampex1986 p.90] A comb does not. One textbook
says that comparing lines or pictures "cannot be used on PAL or NTSC signals
unless they are perfectly stable", and goes on: "Unstable signals such as
from colour-under VCRs can only be separated with a notch
filter."[@watkinson p.36] A notch filter is the simple way of
[appendix B1](../ntsc_color/article.md).
{{page eval-tbc-on "What \"TBC on\" does to a clean signal"}} quotes the
same passage. It measures processors whose way of separating color changes
when their corrector is switched on, and offers this as a possible reason
and no more.

A corrector has both halves to steady. The handbook's plainest method
separates them, corrects each by its own measure, and puts them together
again.[@ampex1986 pp.90-91]

### S-VHS: what it changes

S-VHS is the same scheme with more room for the brightness. Its carrier
swings from 5.4 to 7.0 MHz, in the American and European versions
alike.[@vhs-decode-vhs-py; @servicing p.52] That needs a wider road than the
walk-through's 7 MHz, a figure printed in 1986.[@ampex1986 p.15] What
changed in the tape and heads to make the room is not in the sources read
for this page.

The filter ahead of the carrier passes 5 MHz of brightness where the one in
VHS passes 3.[@servicing p.52] One S-VHS recorder's manual claims
"horizontal resolution of 400 lines, comparing with the 230 lines of
resolution of conventional VHS recordings".[@jvc-hrs3800]

The color does not move: the decoder's S-VHS settings start from its VHS
ones and leave the color at 40 times the line rate.[@vhs-decode-vhs-py] So
S-VHS is still color under, and a maker of studio decoders lists it beside
VHS as a source of unsteady signals.[@sw-decoder p.2] What its recorders add
is the two-wire connection of
[appendix B3](../s_video/article.md).[@jvc-hrs3800; @sencore-189]

## Glossary

The video uses plain words. If you read further you will meet these:

| In the video | The engineers' word | Source |
|---|---|---|
| a steady wave that carries a signal | a carrier | [@sencore-189] |
| the speed of a wave | frequency | [@cfr-73-681] |
| the picture setting the carrier's speed | frequency modulation, or FM | [@cfr-73-681; @ampex1986 p.68] |
| how far the carrier's speed is pushed | deviation | [@sencore-189] |
| the bottom of the sync pulse | the sync tip | [@sencore-189] |
| the room on each side of a carrier | sidebands | [@ampex1986 p.69; @pat-5606423] |
| a patch too weak to read | a dropout | [@backman p.1] |
| brightness | luminance, or luma; written Y | [@sencore-189; @vhs-decode-vhs-py] |
| color | chrominance, or chroma; written C | [@pat-5606423; @sencore-189] |
| the ripple that carries the color | the color subcarrier | [@ampex1986 p.90] |
| taking the two apart | Y/C separation | [@watkinson p.36] |
| sliding the color down | heterodyning; down-conversion | [@sencore-189; @sencore-198] |
| the circuit that slides it | a frequency converter, or mixer | [@sencore-198; @src-vhsdecode-chroma] |
| color at the slow end, below the brightness | color under | [@sencore-198] |
| a stripe on the tape | a track | [@ampex1986 p.104] |
| a neighbor's signal leaking in | crosstalk | [@ampex1986 p.24; @sencore-198] |
| tilting the two heads' gaps differently | azimuth recording | [@ampex1986 p.104] |
| a gap left between stripes | a guard band | [@ampex1986 p.104] |
| turning the color wave a step on each line | chroma phase rotation | [@sencore-198] |
| the tape's wobble | time base error; from one line to the next, jitter | [@ampex1986 p.90; @sencore-198] |
| color that keeps step with the lines | coherent with horizontal sync | [@ampex1986 p.90] |
| the two halves handed over apart | Y/C, or S-Video | [@sencore-189; @jvc-hrs3800] |

## Simplifications in the video

The animation is a faithful miniature, but a miniature all the same.

- **The carrier is slowed down, and its swing is exaggerated.** 12 waves to a
  line in the sync pulse against about 216, and three times faster at white
  against 1.3 times. `--swing 1.3` shows the real proportion: the waves hardly
  seem to change.
- **Nothing could really be recorded "as it is".** The first plot is a
  thought experiment. A playback head answers only to change, so a signal
  that sits still at one level gives it nothing to read at
  all,[@ampex1986 p.15] and the studio handbook says flatly of a television
  signal that "it is impractical to record it without
  modulation".[@ampex1986 p.68] A carrier solves that problem too: it never
  sits still.
- **The weak patch is tidy.** It comes round at the same place on every line
  and gives back exactly half. Real weak patches come when they
  like.[@backman p.3]
- **Playback is shown as perfect.** The toy reads the carrier's speed
  exactly. A real circuit does it well, not perfectly, and adds a little
  noise of its own.[@ampex1986 p.68]
- **The maps are schematic.** The bands have straight sloping ends and the
  road ends in a clean edge. The places along the ruler are to scale.
- **The toy picture is black and white.** The toy carrier makes too few
  waves to carry color, so the color appears only on the maps.
- **The halves overlap a little.** The maps show brightness and color lying
  neatly apart on the tape. One servicing note admits that "the lower
  frequencies of the luminance signal mix slightly with the down-converted
  chroma signal."[@sencore-189]
- **One trick is left out.** Stripes of tape lie packed side by side, and a
  head picks up a little of its neighbors. To keep the neighbors' color out,
  the recorder turns the color wave a step further round on each line, one
  way on one head's stripes and the other way on the other's: "rotating the
  color phase for each horizontal
  line".[@sencore-198; @src-vhsdecode-chroma]
  [Crosstalk: keeping the neighboring stripe's color out](#crosstalk-keeping-the-neighboring-stripes-color-out)
  has more.
- **"Out of step" is only said.** The video states that the two halves come
  back with different timing. It does not show it.
- **VHS only, American version.** The other cassette formats of the time
  worked the same way with other numbers: Beta's brightness carrier swung
  between 3.6 and 4.8 megahertz, and its color went to 688
  kilohertz.[@sencore-189]

## Reference values

| Quantity | Value | Source |
|---|---|---|
| A picture signal cannot go onto tape as it is | a recorder has "a null at DC" (it gives back nothing for a level that sits still), so "it is impractical to record it without modulation" | [@ampex1986 p.68] |
| A wave's strength is at the mercy of the tape | of a carrier whose strength carries the picture: "such systems are excessively sensitive to head-to-tape spacing" | [@ampex1986 p.68] |
| Where weak patches come from | head tips hit particles on the tape, which can "throw the tape briefly out of contact with the head tips" | [@backman p.1] |
| Timing is not at its mercy | such losses "have the property that variations in them produce no time jitter"; a mark passes the head "at precisely the same moment" | [@ampex1986 pp.68-69] |
| Brightness is recorded as the speed of a carrier | "The luminance signal is then used to FM modulate a carrier before it is recorded on the video tape." | [@sencore-189] |
| Reading the speed back (a studio machine) | "a pulse is formed at each cross-over of the limited RF" | [@ampex1986 p.76] |
| The carrier's two speeds on VHS | 3.4 MHz in the sync pulse, 4.4 MHz at white, a straight line between | [@sencore-189; @vhs-decode-vhs-py; @pat-5606423] |
| How far the carrier moves for each unit of signal | 1 MHz for the 140 IRE units from sync tip to white: about 7,143 Hz a unit | [@vhs-decode-vhs-py; @smpte170m p.8] |
| The carrier at black | "black level is at about 3.7 MHz" | [@pat-5606423] |
| A studio recorder's carrier | "the highest modulation frequency is around 5 MHz, and carrier frequencies are in the 8 to 10 MHz range" | [@ampex1986 p.69] |
| What a tape can hold | studio (Type C): 1,000 inches a second, 15 MHz; home video: 220 inches a second, 7 MHz | [@ampex1986 p.15] |
| Room the brightness takes on tape | down "to about 1.2 MHz", up "to about 6.4 MHz" | [@pat-5606423] |
| Whole picture signal | brightness to 4.2 MHz; color at 3.579545 MHz | [@ennes pp.60-61; @smpte170m pp.7-8] |
| Picture detail that survives | "the frequency range limits the resolution to 240 lines. The NTSC signal is capable of 330 lines of resolution."; a 3 MHz filter before recording; "only 2.5 MHz bandwidth" | [@sencore-189; @servicing p.52; @pat-5606423] |
| The signal is taken apart first | the color "is separated from the NTSC composite video signal by a 3.58 MHz bandpass filter or comb filter" | [@sencore-198] |
| The color is slid down | to 40 times the line rate, 629 kHz | [@vhs-decode-vhs-py; @sencore-189; @pat-5606423] |
| How the slide is done | "Mixing the signals will produce waves at the difference and sum of the frequencies."; "A low pass filter after the frequency converter passes only the difference, or color-under signal." | [@src-vhsdecode-chroma; @sencore-198] |
| Room the color takes on tape | "approximately 500 kHz on both sides" | [@pat-5606423] |
| The name | "Because the color information is recorded at a lower frequency than the luminance, it is called color under." | [@sencore-198] |
| A slow wave is disturbed less | "the lower frequency inherently has reduced frequency error" | [@sencore-198] |
| Playback | "The color-under signal is separated from the FM luminance and then heterodyned back up to its original 3.58 MHz frequency." | [@sencore-198] |
| The color's slide back up follows the tape | the sync pulses off the tape "are used to correct the jitter" | [@sencore-198] |
| The halves come back out of step | "relatively stable chrominance encoded with relatively unstable luminance"; each "now contains its own timebase error profile" | [@ampex1986 p.90] |
| The color no longer keeps step with the lines | the standard signal has 227½ ripples to a line; a recorder's output has a "color subcarrier which is not coherent with horizontal sync" | [@smpte170m p.8; @ampex1986 p.90] |
| A television copes | such machines give "a video signal which can be monitored directly without the use of a timebase corrector" | [@ampex1986 p.90] |
| A comb filter does not | "Unstable signals such as from colour-under VCRs can only be separated with a notch filter." | [@watkinson p.36] |
| Tapes as a maker of decoders sees them | color-under recorders "can exhibit a far greater degree of instability" | [@sw-decoder p.2] |
| What a corrector must do | "stabilize two non-coherent and uniquely unstable components into one coherent composite video signal" | [@ampex1986 p.90] |
| The halves overlap a little | "The lower frequencies of the luminance signal mix slightly with the down-converted chroma signal." | [@sencore-189] |
| Stripes with little or no gap between them | azimuth recording "permits the reduction or elimination of inter-track guard bands"; one recorder's specification: "Rotary 2-head azimuth recording, VHS format" | [@ampex1986 p.104; @sony-svo9500] |
| A tilt protects short marks more than long ones | the loss has the wavelength underneath; reading a neighbor "is a long wavelength phenomenon" | [@ampex1986 p.23; @ampex1986 p.25] |
| The color wave is turned line by line | "rotating the color phase for each horizontal line", to "minimize chroma crosstalk"; a quarter turn, opposite ways on the two heads' stripes ("VHS NTSC: Track1 +90, Track2 -90"; `NTSC_ROTATION = [-1, 1]`) | [@sencore-198; @src-vhsdecode-chroma; @vhs-decode-vhs-py] |
| A comb takes the neighbor's color out | "VCRs do this to reduce crosstalk." | [@src-vhsdecode-chroma] |
| A format that leaves gaps instead | "The U-Matic format does not use chroma phase rotation. Instead, guards bands exist between tracks to minimize crosstalk." | [@sencore-198] |
| Handing the halves over apart | "a Y/C connector is provided to feed the chroma and luminance signals directly to specially equipped monitors" | [@sencore-189] |
| Taking apart and adding again costs a little each time | "the repeated separation and mixing together of the luminance signal and the carrier chrominance signal" puts the picture's quality at risk | [@pat-4922331] |
| Another format | Beta: carrier 3.6 to 4.8 MHz, color at 688 kHz | [@sencore-189] |
| The European version of VHS | carrier 3.8 to 4.8 MHz | [@vhs-decode-vhs-py; @servicing p.52] |
| S-VHS | carrier 5.4 to 7.0 MHz in both versions; a 5 MHz filter where VHS has 3; "horizontal resolution of 400 lines" against 230; color still at 40 times the line rate | [@vhs-decode-vhs-py; @servicing p.52; @jvc-hrs3800] |

Some figures are arithmetic on the rows above. A line lasts one 15,734.26th
of a second,[@smpte170m pp.7-8] so a 3.4 megahertz carrier makes 3,400,000 /
15,734.26 = 216 waves in a line and a 4.4 megahertz one makes 280; 4.4 / 3.4
is 1.29. Forty times 15,734.26 is about 629,370 waves a second, 0.63 megahertz, and
3.58 less 0.63 is the 2.95 megahertz of the slide. Half a megahertz either
side of 0.63 runs from 0.13 to 1.13 megahertz, just under the 1.2 where the
brightness begins. And 240 lines of 330 is 73 percent, which of 4.2
megahertz is 3.0. One megahertz shared among 140 units is 7,143 hertz a
unit. A mark on the tape is as long as the head's speed divided by the
frequency,[@ampex1986 p.15] so a mark of color at 0.63 megahertz is between
five and seven times as long as a mark of the brightness carrier. A quarter
turn one way and a quarter turn the other make the half turn by which a
neighbor's color differs from line to line.

How sure each of these is. The sources differ on how much brightness
survives: the patent says 2.5 megahertz, the servicing note's 240 lines works
out at 3.0, and the textbook page gives a 3 megahertz filter. This post says
"about 3". They differ a little on the lines too: the servicing note gives
VHS 240, and the S-VHS recorder's manual gives it 230. The widths of the two
bands on tape (1.2 to 6.4 megahertz for brightness, half a megahertz either
side for color) rest on the patent alone, which could only be read through a
web page and not downloaded, so they are the least certain figures here. How
the color's half megahertz compares with the color detail of a broadcast was
not confirmed in any source read, which is why this post says only that the
color keeps far less than the brightness does. The servicing textbook is a
British one, and the carrier figures it gives for VHS are the European
ones. Two steps in
[Color-under recording in detail](#color-under-recording-in-detail) are this
page's own reasoning from the
sources and are not spelled out in them: that the heads' tilt protects the
color least, which is read off the handbook's formula, and that a neighbor's
color turns over from line to line, which is arithmetic on the decoder's two
quarter turns. The format's own standard was not read: it is sold, not
published.

Page numbers are pages of the PDF, except for the servicing textbook, where
they are the book's own. The two servicing notes, the decoder's source
files, the patents and the two recorders' manuals were read on 22 December
2026. The servicing notes are machine-read scans in which some words run
together or carry stray spaces; "FM modulate a carrier" is printed there as
"FM modulate acarrier".

## Rendering the video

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
