# How a television draws a picture

*Analog video from the ground up, part 1.*

An old picture-tube television never shows you a whole picture. At any instant
it shows you **one glowing dot**. The dot moves so fast, and the screen keeps
glowing for just long enough, that your eye fills in the
rest.[@watkinson p.22; @gvg p.8] (The dot is where a thin beam of electrons
strikes the inside of the glass.[@gvg p.8] Here it is simply called the dot.)

The video at the top of this page slows a toy television down until you can
watch the dot work. No electronics background is needed. By the end you will
know what the wiggly line called a *video signal* actually says, and why its
**timing** matters so much. That last point is what the rest of this series
is about.

The page then goes a step further than the video.
[The NTSC signal in detail](#the-ntsc-signal-in-detail) gives the real times and levels of one line,
says why a real television sweeps down its screen 59.94 times a second and
not 60, opens up the gap between one sweep down the screen and the next, and
works out how fine a detail the signal can carry.
{{page numbers "NTSC in numbers"}} keeps the figures on one page.

The toy is a shrunken copy of the American broadcast system, called NTSC. It
has 9 lines instead of 525, and draws one line every two seconds instead of
15,734 lines a second.[@smpte170m p.8]
The proportions inside each line are the real ones.

## Scanning: one moving dot draws the picture

![A steady picture of eight gray stripes](media/stills/crt_illustration_hook/01_steady_picture.png)

At full speed the toy's picture looks steady: eight stripes, each fading from
black on the left to white on the right. The top and bottom stripes are only
half as long as the rest. That is not a mistake; real television does the
same,[@att1963 p.10] and the section on
[interlacing](#video-field-structure-interlacing) below explains why. Slow it down about 31,000 times and
the stripes start to flicker, then roll, and finally you can see what is really
there: a single dot, sweeping from left to right, leaving a glowing trail that
fades behind it.

![The same screen slowed down, with one bright dot and a fading trail](media/stills/crt_illustration_hook/03_one_moving_dot.png)

Everything else on this page is about how that dot knows where to go and how
bright to be.

## The video signal: voltage sets brightness

![A dot on the screen and a plot of voltage over time](media/stills/crt_illustration_act1/02_bright_dot.png)

A video signal is a voltage that changes over time. That is all it is: one
number, going up and down.

Park the dot in the middle of the screen and feed it a voltage that rises and
falls. Higher voltage, brighter dot. Lower voltage, darker dot.[@att1963 p.8]

Engineers measure the signal in **IRE units**, a scale made for
television.[@smpte170m p.19] Near 0 is black and 100 is white. (The signal
also goes below zero, down to −40. We will see what lives down there
shortly.)[@smpte170m p.8]

## Horizontal scanning: time along a line becomes position

![The dot sweeping across the screen with the signal plotted above it](media/stills/crt_illustration_act2/03_when_is_where.png)

Now sweep the dot steadily from left to right while the voltage climbs. The
screen keeps glowing briefly wherever the dot has been, so the dot leaves a
stripe: dark on the left, where the voltage was low, bright on the right, where
it was high.

This is the central idea. The signal has no notion of "left" or "right". It
only has *earlier* and *later*. The steady sweep turns time into position:
whatever the voltage was early in the sweep lands on the left of the screen,
and whatever it was late in the sweep lands on the right.[@smpte170m p.2] In the still above,
the same signal is drawn twice: on the right against time, and directly above
the screen against position. The marker sits exactly over the dot.

**Timing decides position.** Hold on to that.

## Horizontal sync and retrace

At the right-hand edge the dot has to return to the left and start again. How
does the television know when?

![The signal with a dip below zero at the start of each line](media/stills/crt_illustration_act3/02_sync_pulse.png)

The signal tells it. At the start of every line there is a sharp dip, well
below black: the **sync pulse** (short for synchronizing). When the television
sees it, it throws the dot back to the left edge.[@gvg p.9] The dot is switched off for
the trip back, so nothing is drawn on the way.[@gvg p.10]

Zoom in on the gap between one line and the next and there is a little more
going on:

![The gap between two lines, enlarged and labeled](media/stills/crt_illustration_act3/06_colorburst.png)

- The **sync pulse** is the dip, down at −40.[@smpte170m p.8]
- The flat steps on either side of it are called the **front porch** and the
  **back porch**. They give the television a moment to settle before and after
  the pulse.[@att1963 pp.9-10]
- The short ripple on the back porch is the **colorburst**. It is a reference
  the television uses to get color right.[@smpte170m p.5] Color is a story of its own,
  told in [appendix B1](../ntsc_color/article.md).

The whole gap is about one-sixth of the line. The remaining five-sixths
carries picture.[@smpte170m p.9]

![The dot's sideways position plotted over time: a sawtooth](media/stills/crt_illustration_act3/07_sawtooth.png)

Plot the dot's sideways position over time and you get a **sawtooth**: a slow,
steady ramp to the right, then a quick snap back. Engineers call this steering
*deflection*;[@att1963 p.56] the animation calls it the *horizontal sweep*. The plot grows from
the bottom: the newest position is nearest the screen and older ones drift
upward, which is why its small arrow labeled *time* points down.

## Vertical scanning: lines stacked into a picture

![A second sweep moves the dot down the screen, row by row](media/stills/crt_illustration_act4/02_rows.png)

One stripe is not a picture. So there is a second sweep, much slower, that
moves the dot down the screen.[@gvg p.8] Each time the dot snaps back to the left, it is
a little lower, and the next line of signal becomes the next row of the
picture. The table on the right of the animation keeps a copy of each line of
signal, level with the row it painted. Notice that the rows are drawn with
gaps between them. We will come back to that.

In this part of the animation the same pass down the screen is drawn again and
again, so you can watch the rows appear, see the gaps stay empty, and learn to
expect what comes at the bottom.

At the bottom, a much longer dip arrives: **vertical sync**. It is the same
idea as the sync pulse at the start of a line, only longer, and it means "back
to the top".[@gvg p.9]

![The long vertical sync pulse, with the dot on its way back to the top](media/stills/crt_illustration_act4/03_vertical_sync.png)

## Video field structure: interlacing

A full picture in the NTSC system is drawn in two passes down the screen.
You may have noticed that the first pass skipped every other row. That is
deliberate. The second pass fills in the rows the first one missed.

![The second pass filling in the skipped rows](media/stills/crt_illustration_act5/02_fields.png)

Each pass is called a **field**, and two fields make one complete picture,
called a **frame**. The trick is called *interlacing*.[@gvg p.8] It exists because the
glow fades quickly: two quick half-pictures flicker less than one slow full
one, and they need no more signal.

How does the second field manage to land in the gaps? On a real screen the dot
does not move down in steps as the toy's does. It sinks steadily as it
sweeps,[@gvg p.8] so every row slopes a little:

![The true path of the dot: sloping rows, the second field's between the first field's](media/stills/crt_illustration_act5/05_in_the_gaps.png)

Each field is four and a half lines long, not four or five. So the first field
ends half-way along a line, and the second field starts half-way along one.
Because the dot is sinking steadily the whole time, that half-line shift puts
every row of the second field half-way between two rows of the first: exactly
in the gaps. A real television does the same with 262½ lines in each
field.[@gvg p.8; @att1963 p.10]

## Summary: signal, sweeps and dot together

![All the panels running together](media/stills/crt_illustration_act6/01_first_picture.png)

Here is everything at once. Signal in, on the top right. Two sweeps steering:
the fast horizontal sawtooth above the screen, the slow vertical one to its
left. One dot painting. Watch one thing at a time and you can see each part
doing its job in step with the others.

A real television does exactly this, with more lines and far
faster:[@smpte170m pp.8-13]

| | This toy | A real (NTSC) television |
|---|---|---|
| Lines in one complete picture | 9 | 525 |
| Lines with no picture in them | 2 | 40 |
| Lines in each field | 4½ | 262½ |
| Lines drawn each second | 0.5 | 15,734 |
| Time to draw one line | 2 seconds | 63.6 millionths of a second |
| Time for one field | 9 seconds | 1/59.94 of a second |

Count the rows on the toy's screen and you will find eight, not nine. One line
of each field is spent on vertical sync and carries no picture. That leaves
seven lines of picture, and because one field ends with half a line and the
other starts with half a line, those seven lines land on eight rows: six full
ones and two halves. A real television sets aside 20 lines of each field in the
same way.[@smpte170m p.13]

The animation ends by speeding the toy back up. The dot blurs into rolling
bands, and the bands settle into the steady stripes we started with. Nothing
about the machine has changed; it is simply too fast to follow again.

![The toy back at full speed: a steady picture again](media/stills/crt_illustration_act6/04_a_picture_again.png)

Every part of this depends on timing. The television finds the left edge of
each line, and the top of each picture, purely from *when* the sync pulses
arrive.[@att1963 p.8] If they arrive a little early or a little late, the picture lands in
the wrong place.

That is exactly what goes wrong with videotape, and it is where [the next part](../helical_scan_timing/article.md)
picks up.

## The NTSC signal in detail

The video shows the shape of the signal. This part gives its real sizes, for
a reader who wants the numbers and the engineers' names for the parts.

### Line timing: the parts of one line

One line lasts 63.556 µs (millionths of a second).[@smpte170m p.9] The gap
between two lines
(engineers call it the **horizontal blanking interval**) takes 10.7 µs of
that: a front porch of 1.5 µs, a sync pulse of 4.7 µs and a back porch of
4.5 µs.[@smpte170m p.9; @tpg20 p.47] That leaves 52.86 µs, about 83% of the
line, for picture.

Each piece has a job. The front porch keeps the end of the picture away from
the sync pulse, so that a sharp edge in the picture cannot set the sweep off
early.[@att1963 p.9] The back porch gives the dot time to finish its trip
back before the next line of picture begins.[@att1963 p.10] No edge is
instant: each takes about 140 ns (billionths of a second) to rise or
fall.[@smpte170m p.9]

### Signal levels: IRE units in volts

The unit is named for the Institute of Radio Engineers.[@tek-ntsc p.10] It
is a relative scale, with no fixed voltage of its own. Zero is the resting
level of the gaps (the **blanking level**), white is 100 and the bottom of
the sync pulse (the **sync tip**) is −40.[@smpte170m p.19] From sync tip to
white is therefore 140 IRE, and on a studio cable those 140 IRE are
1 V.[@smpte170m p.15] One IRE is then 1/140 of a volt, about 7.14 mV
(thousandths of a volt).[@tek-ntsc p.10] White sits
0.714 V above the blanking level, and the sync tip 0.286 V below
it.[@smpte170m p.19]

Black is not at zero. It sits at 7.5 IRE, a small step above the blanking
level that engineers call **setup**.[@smpte170m p.8; @att1963 p.8] That
leaves 92.5 IRE for the picture, from black to white.[@att1963 p.9]

### Field rate: why 59.94 a second and not 60

A frame has 525 lines, so a field has 262½.[@gvg p.8] Divide the line rate
by 262½ and you have the field rate: 59.94 fields a
second.[@smpte170m p.8] A field lasts 16.68 ms (thousandths of a second)
and a frame 33.37 ms.[@smpte170m p.13]

Black-and-white television ran at rounder figures: 15,750 lines and 60
fields a second.[@att1963 p.12] Color changed them. The color rides on the
signal as a fine ripple, and a broadcast station sends its sound on a radio
wave of its own, 4.5 MHz (4.5 million cycles a second) above the
picture's.[@pritchard p.77; @cfr-73-682] Together the ripple and the sound
can make a pattern that shows in the picture. To make it hard to see, the
line rate was set at exactly 4.5 MHz divided by 286, about 15,734 lines a
second, and the field rate followed it down. The change was small: the new
rates "fell within the previous tolerance ranges" of black-and-white
television.[@pritchard p.77] [Appendix B1](../ntsc_color/article.md) is about
the ripple, and [appendix C](../rf_broadcast/article.md) tells this story
with the whole broadcast channel in view.

### The gap between fields (vertical blanking interval)

The toy spends one line on vertical sync. The real signal sets aside 20
lines in every field, the **vertical blanking interval**.[@smpte170m p.13]
The first nine hold the sync, in three groups of three lines: six narrow
**equalizing pulses**, then the long vertical sync pulse, cut by six notches
called **serrations**, then six more equalizing pulses.[@smpte170m p.13]
All of these come twice in every line.[@att1963 p.11]

The equalizing pulses are there because of the half line. One field ends
with a whole line and the other with half a line, so vertical sync arrives
half a line sooner after one than after the other. Left alone, that
difference would upset the interlace. The pulses make the run-up to vertical
sync the same after either field, so that the sweep down the screen starts
at the same moment each
time.[@att1963 pp.10-11; @att1963 p.56] The serrations "keep the television
receiver's horizontal sync circuitry from drifting off frequency" while the
long pulse lasts.[@gvg p.10; @att1963 p.11]

The lines that remain give the dot time to get back to the
top.[@att1963 p.11] Take 20 lines from each field and 485 of the 525 are
left for picture.

### Bandwidth: the finest detail the signal can carry

Up and down, detail is fixed by the number of lines.[@att1963 p.59] Along a
line it depends on how fast the voltage is allowed to change. Engineers call
that limit the **bandwidth** and give it in MHz, where one cycle is one
swing up and back down.[@ennes p.64] The studio
standard sets no limit, but a signal sent out for broadcast is cut off at
4.2 MHz.[@smpte170m p.5; @watkinson p.11]

One cycle at 4 MHz lasts 0.25 µs and draws one dark stripe and one light
one, so the narrowest stripe lasts 0.125 µs.[@ennes p.74] The 52.86 µs of
picture in a line has room for about 420 of them. Engineers count the
stripes that fit in three quarters of the picture's width, and call the
count **TV lines**.[@att1963 p.59; @ennes p.64] A rule of thumb is 80 TV lines for each
MHz, which makes 320 at 4 MHz.[@att1963 p.36; @ennes p.64]
{{page eval-measures "Reading the measures"}} shows what such figures look
like in a picture.

## Glossary

| In the video | The engineers' word | Source |
|---|---|---|
| the dot | the spot where the electron beam strikes the screen | [@gvg p.8] |
| a row of the picture | a scanning line | [@att1963 p.8] |
| the lit area the rows fill | the raster | [@att1963 p.10] |
| the sweep | scanning; the steering that does it is deflection | [@gvg p.8; @att1963 p.56] |
| the trip back | retrace | [@att1963 p.10] |
| the dip that starts each line | the horizontal sync pulse | [@gvg p.9] |
| the bottom of the sync pulse | sync tip | [@smpte170m p.19] |
| the gap between two lines | the horizontal blanking interval | [@att1963 p.8; @smpte170m p.9] |
| the resting level of the gaps | blanking level | [@smpte170m p.19] |
| the flat step before the dip, and the one after it | the front porch and the back porch | [@att1963 pp.9-10] |
| the short ripple on the back porch | colorburst, or burst | [@smpte170m p.5] |
| black sitting a little above the resting level | setup | [@smpte170m p.8; @att1963 p.8] |
| the scale the signal is measured on | IRE units | [@smpte170m p.19] |
| one pass down the screen | a field | [@gvg p.8] |
| two passes, one complete picture | a frame | [@gvg p.8] |
| the second pass filling the gaps of the first | interlaced scanning, or interlace | [@gvg p.8; @att1963 p.10] |
| the long dip that means "back to the top" | vertical sync | [@gvg p.9] |
| the gap between two fields | the vertical blanking interval | [@smpte170m p.13; @att1963 p.10] |
| the narrow pulses on either side of vertical sync | equalizing pulses | [@smpte170m p.13] |
| the notches in the long pulse | serrations | [@smpte170m p.13] |
| how fast the voltage may change | bandwidth | [@ennes p.64] |
| how many stripes fit across the picture | horizontal resolution, counted in TV lines | [@att1963 p.59; @ennes p.64] |

## Simplifications in the video

The animation is a faithful miniature, but a miniature all the same. Here is
what it leaves out or changes.

- **Far fewer lines, far slower.** 9 lines and one line every two seconds,
  against 525 lines and 15,734 lines a second.[@smpte170m p.8] The "31,000 times slower" in
  the opening compares line rates only.
- **The first pass on repeat.** In the act "Stacking lines" the
  animation draws the first pass over and over, with half a line of nothing
  added so that each repeat lands on the same rows. A real signal goes
  straight on to the second pass, as the animation does from the act
  "Two passes" onward.
- **Rows are flat.** The toy moves the dot down in steps, so each row is
  level. On a real screen the dot sinks steadily, so real rows slope very
  slightly.[@gvg p.8] The aside in the act "Two passes" shows the true path.
- **Vertical sync is shrunk.** The toy spends one line per field on vertical
  sync, as one long pulse with brief notches in it. The real system sets aside
  20 lines per field: three lines of narrow "equalizing" pulses, three lines
  of long pulses, three more lines of equalizing pulses, then blank lines
  before the picture begins.[@smpte170m p.13]
- **The picture is as simple as possible.** Every line is the same ramp from
  black to white. A real picture's voltage wiggles in whatever way the scene
  demands.
- **Color is one sentence.** How the colorburst is used, and how color rides
  on the signal, is left to [appendix B1](../ntsc_color/article.md).
- **Edges are perfectly sharp, and the snap-back is tidy.** Real pulses take a
  moment to rise and fall,[@smpte170m p.9] and a real snap-back is not the neat curve drawn
  here.
- **The glow is tuned to be watchable.** The toy's screen fades to about 3% in
  the time the dot takes to come round again. Real screens differ.
- **Black is not quite zero.** In NTSC, black sits at 7.5 IRE, slightly above
  the 0 IRE resting level of the gaps.[@smpte170m p.8] The animation draws this correctly; the
  text rounds it to "near 0".
- **One standard was used for the numbers.** Proportions come from SMPTE
  170M-2004.[@smpte170m p.9] Older documents give slightly different widths for the gap
  between lines (10.9 or 11.1 millionths of a second instead of
  10.7).[@tek-tv p.13; @att1963 p.12] The
  difference is far too small to see here.

## Reference values

| Quantity | Value | Source |
|---|---|---|
| Lines per frame | 525, in two interlaced fields | [@smpte170m p.8] |
| Lines per field | 262½ | [@gvg p.8] |
| Line rate | 15,734.26 lines per second | [@smpte170m p.8] |
| Time for one line | 63.556 µs | [@smpte170m p.9] |
| Field rate | 59.94 fields per second | [@smpte170m p.8] |
| Time for one field, and for one frame | 16.6833 ms and 33.3667 ms | [@smpte170m p.13] |
| The rates before color | 15,750 lines and 60 fields per second | [@att1963 p.12] |
| Where a station's sound is sent | 4.5 MHz above its picture | [@pritchard p.77; @cfr-73-682] |
| Why the rates changed | the line rate was set at 4.5 MHz divided by 286; the new rates "fell within the previous tolerance ranges" | [@pritchard p.77] |
| White, black, resting level, sync tip | 100, 7.5, 0, −40 IRE | [@smpte170m p.8] |
| Sync tip to white | 140 IRE, which is 1 V on a studio cable | [@smpte170m p.15] |
| One IRE | 1/140 of that: about 7.14 mV | [@tek-ntsc p.10] |
| White and sync tip in volts | 0.714 V above the resting level and 0.286 V below it | [@smpte170m p.19] |
| Front porch | 1.5 µs (2.4% of a line) | [@smpte170m p.9] |
| Sync pulse | 4.7 µs (7.4% of a line) | [@smpte170m p.9] |
| Back porch | 4.5 µs (7.1% of a line) | [@tpg20 p.47] |
| Colorburst | 9 cycles, starting 19 cycles after the sync pulse begins | [@smpte170m p.9] |
| Picture starts | 9.2 µs after the sync pulse begins (14.5% of a line) | [@smpte170m p.9] |
| The whole gap between lines | 10.7 µs (16.8% of a line); 10.9 µs and 11.1 µs in other documents | [@tpg20 p.47; @tek-tv p.13; @att1963 p.12] |
| What the porches are for | the front porch keeps the picture's last edges off the sync pulse; the back porch gives time for the trip back | [@att1963 pp.9-10] |
| Time for an edge to rise or fall | 140 ns | [@smpte170m p.9] |
| Lines with no picture | 20 in each field | [@smpte170m p.13] |
| Vertical sync | nine lines: six equalizing pulses 2.3 µs wide, a long pulse with six serrations 4.7 µs wide, six more equalizing pulses | [@smpte170m p.13] |
| What the equalizing pulses are for | "to cause the video fields to begin at the proper points to achieve interlace" | [@gvg p.10] |
| What the serrations are for | "six serrations provided to maintain horizontal synchronization" | [@smpte170m p.13] |
| Where each field starts on the screen | first field top-left, second field top-center | [@att1963 p.10; @gvg p.8] |
| The limit on detail when broadcast | 4.2 MHz | [@smpte170m p.5; @watkinson p.11] |
| The narrowest stripe at 4 MHz | 0.125 µs | [@ennes p.74] |
| Detail for each MHz | about 80 TV lines, so 320 at 4 MHz | [@att1963 p.36; @ennes p.64] |

The project's reference index (see `docs/reference_index.md`) has the page
text and the figures behind each of these.

## Rendering the video

```bash
./venv/bin/python viz/crt_illustration.py --help
./venv/bin/python viz/crt_illustration.py --quality draft        # a quick look at the whole video
./venv/bin/python viz/crt_illustration.py --jobs 3               # the full 1080p video
./venv/bin/python viz/crt_illustration.py --pace 1 --quality medium   # a brisker cut, to compare
./venv/bin/python viz/crt_illustration.py --act capstone --lines 13 --hz 0.25
```

`--lines` sets the number of lines in the toy (any odd number from 5 to 63),
`--hz` how many lines it draws per second (0.5 unless you say otherwise), and
`--pace` how long each sentence stays on screen (1.5 is the default; 1.0 is
brisk, 2.0 leisurely). The picture never pauses: captions change while it
keeps running. The narration script for the video is in
[`script.md`](script.md).
