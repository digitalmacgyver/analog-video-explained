# How a television draws a picture

*Analog video from the ground up, part 1.*

An old picture-tube television never shows you a whole picture. At any instant
it shows you **one glowing dot**. The dot moves so fast, and the screen keeps
glowing for just long enough, that your eye fills in the rest.

This post walks through the animation
[`crt_illustration.mp4`](media/crt_illustration.mp4), which slows a toy
television down until you can watch the dot work. No electronics background is
needed. By the end you will know what the wiggly line called a *video signal*
actually says, and why its **timing** matters so much. That last point is what
the rest of this series is about.

The toy is a shrunken copy of the American broadcast system, called NTSC. It
has 9 lines instead of 525, and draws one line per second instead of 15,734.
The proportions inside each line are the real ones.

## One moving dot

![A steady picture of eight gray stripes](media/stills/crt_illustration_hook/01_steady_picture.png)

At full speed the toy's picture looks steady: eight stripes, each fading from
black on the left to white on the right. Slow it down about 16,000 times and
the stripes start to flicker, then roll, and finally you can see what is really
there: a single dot, sweeping from left to right, leaving a glowing trail that
fades behind it.

![The same screen slowed down, with one bright dot and a fading trail](media/stills/crt_illustration_hook/03_one_moving_dot.png)

Everything else in this post is about how that dot knows where to go and how
bright to be.

## Voltage in, brightness out

![A dot on the screen and a plot of voltage over time](media/stills/crt_illustration_act1/02_bright_dot.png)

A video signal is a voltage that changes over time. That is all it is: one
number, going up and down.

Park the dot in the middle of the screen and feed it a voltage that rises and
falls. Higher voltage, brighter dot. Lower voltage, darker dot.

Engineers measure the signal in **IRE units**, a scale made for television.
Near 0 is black and 100 is white. (The scale also goes below zero, down to
−40. We will see what lives down there shortly.)

## When becomes where

![The dot sweeping across the screen with the signal plotted above it](media/stills/crt_illustration_act2/03_when_is_where.png)

Now sweep the dot steadily from left to right while the voltage climbs. The
screen keeps glowing briefly wherever the dot has been, so the dot leaves a
stripe: dark on the left, where the voltage was low, bright on the right, where
it was high.

This is the central idea. The signal has no notion of "left" or "right". It
only has *earlier* and *later*. The steady sweep turns time into position:
whatever the voltage was early in the sweep lands on the left of the screen,
and whatever it was late in the sweep lands on the right. In the still above,
the same signal is drawn twice: on the right against time, and directly above
the screen against position. The marker sits exactly over the dot.

**Timing decides position.** Hold on to that.

## Getting back

At the right-hand edge the dot has to return to the left and start again. How
does the television know when?

![The signal with a dip below zero at the start of each line](media/stills/crt_illustration_act3/02_sync_pulse.png)

The signal tells it. At the start of every line there is a sharp dip, well
below black: the **sync pulse** (short for synchronizing). When the television
sees it, it throws the dot back to the left edge. The dot's beam is switched
off for the trip back, so nothing is drawn on the way.

Zoom in on the gap between one line and the next and there is a little more
going on:

![The gap between two lines, enlarged and labeled](media/stills/crt_illustration_act3/06_colorburst.png)

- The **sync pulse** is the dip, down at −40.
- The flat steps on either side of it are called the **front porch** and the
  **back porch**. They give the television a moment to settle before and after
  the pulse.
- The short ripple on the back porch is the **colorburst**. It is a reference
  the television uses to get color right. Color is a story of its own; for
  this series, that one sentence is enough.

The whole gap is about one-sixth of the line. The remaining five-sixths
carries picture.

![The dot's sideways position plotted over time: a sawtooth](media/stills/crt_illustration_act3/07_sawtooth.png)

Plot the dot's sideways position over time and you get a **sawtooth**: a slow,
steady ramp to the right, then a quick snap back. Engineers call this steering
*deflection*; the animation calls it the *horizontal sweep*.

## Stacking lines

![A second sweep moves the dot down the screen, row by row](media/stills/crt_illustration_act4/02_rows.png)

One stripe is not a picture. So there is a second sweep, much slower, that
moves the dot down the screen. Each time the dot snaps back to the left, it is
a little lower, and the next line of signal becomes the next row of the
picture. The table on the right of the animation keeps a copy of each line of
signal, level with the row it painted.

At the bottom, a much longer dip arrives: **vertical sync**. It is the same
idea as the sync pulse at the start of a line, only longer, and it means "back
to the top".

![The long vertical sync pulse, with the dot on its way back to the top](media/stills/crt_illustration_act4/03_vertical_sync.png)

## Two passes

You may have noticed that the first pass down the screen skipped every other
row. That is deliberate. The second pass fills in the rows the first one
missed.

![The second pass filling in the skipped rows](media/stills/crt_illustration_act5/02_fields.png)

Each pass is called a **field**, and two fields make one complete picture,
called a **frame**. The trick is called *interlacing*. It exists because the
glow fades quickly: two quick half-pictures flicker less than one slow full
one, and they need no more signal.

How does the second pass manage to land in the gaps? A real beam does not move
down in steps as the toy's does. It sinks steadily as it sweeps, so every line
slopes a little:

![The true path of the beam: sloping lines, the second pass between the lines of the first](media/stills/crt_illustration_act5/05_in_the_gaps.png)

Each pass is four and a half lines long, not four or five. So the first pass
ends half-way along a line, and the second pass starts half-way along one.
Because the beam is sinking steadily the whole time, that half-line shift puts
every line of the second pass half a step lower than the matching line of the
first: exactly in the gaps. A real television does the same with 262½ lines in
each pass.

## The whole machine

![All the panels running together](media/stills/crt_illustration_act6/01_first_picture.png)

Here is everything at once. Signal in, on the top right. Two sweeps steering:
the fast horizontal sawtooth above the screen, the slow vertical one to its
left. One dot painting. Watch one thing at a time and you can see each part
doing its job in step with the others.

A real television does exactly this, with more lines and far faster:

| | This toy | A real (NTSC) television |
|---|---|---|
| Lines in one complete picture | 9 | 525 |
| Lines in each pass | 4½ | 262½ |
| Lines drawn each second | 1 | 15,734 |
| Time to draw one line | 1 second | 63.6 millionths of a second |
| Time for one pass | 4.5 seconds | 1/59.94 of a second |

The animation ends by speeding the toy back up. The dot blurs into rolling
bands, and the bands settle into the steady stripes we started with. Nothing
about the machine has changed; it is simply too fast to follow again.

![The toy back at full speed: a steady picture again](media/stills/crt_illustration_act6/04_a_picture_again.png)

Every part of this depends on timing. The television finds the left edge of
each line, and the top of each picture, purely from *when* the sync pulses
arrive. If they arrive a little early or a little late, the picture lands in
the wrong place.

That is exactly what goes wrong with videotape, and it is where the next part
picks up.

## What we simplified

The animation is a faithful miniature, but a miniature all the same. Here is
what it leaves out or changes.

- **Far fewer lines, far slower.** 9 lines and 1 line per second, against 525
  and 15,734. The "16,000 times slower" in the opening compares line rates
  only.
- **Rows are flat.** The toy moves the dot down in steps, so each row is
  level. A real beam sinks steadily, so real lines slope very slightly. The
  aside in "Two passes" shows the true path.
- **Vertical sync is shrunk.** The toy spends one line per pass on vertical
  sync, as one long pulse with brief notches in it. The real system
  spends about 20 lines per pass on it: three lines of narrow "equalizing"
  pulses, three lines of long pulses, three more lines of equalizing pulses,
  then blank lines before the picture begins.
- **The picture is as simple as possible.** Every line is the same ramp from
  black to white. A real picture's voltage wiggles in whatever way the scene
  demands.
- **Color is one sentence.** How the colorburst is used, and how color rides
  on the signal, is not covered.
- **Edges are perfectly sharp, and the snap-back is tidy.** Real pulses take a
  moment to rise and fall, and a real snap-back is not the neat curve drawn
  here.
- **The glow is tuned to be watchable.** The toy's screen fades to about 3% in
  the time the dot takes to come round again. Real screens differ.
- **Black is not quite zero.** In NTSC, black sits at 7.5 IRE, slightly above
  the 0 IRE resting level of the gaps. The animation draws this correctly; the
  text rounds it to "near 0".
- **One standard was used for the numbers.** Proportions come from SMPTE
  170M-2004. Older documents give slightly different widths for the gap
  between lines (10.9 or 11.1 millionths of a second instead of 10.7). The
  difference is far too small to see here.

## The real numbers, and where they come from

| Quantity | Value | Source |
|---|---|---|
| Lines per frame | 525, in two interlaced fields | SMPTE 170M-2004, section 11, pp. 7-8 |
| Line rate | 15,734.27 lines per second | same |
| Time for one line | 63.556 µs | SMPTE 170M-2004, Table 2, p. 9 |
| Field rate | 59.94 fields per second | SMPTE 170M-2004, section 11 |
| White, black, resting level, sync tip | 100, 7.5, 0, −40 IRE | SMPTE 170M-2004, Table 1, p. 8 |
| Front porch | 1.5 µs (2.4% of a line) | SMPTE 170M-2004, Table 2, p. 9 |
| Sync pulse | 4.7 µs (7.4% of a line) | same |
| Colorburst | 9 cycles, starting 19 cycles after the sync pulse begins | same |
| Picture starts | 9.2 µs after the sync pulse begins (14.5% of a line) | same |
| Where each field starts on the screen | first field top-left, second field top-center | AT&T, *Television Signal Analysis* (1963), p. 10; Grass Valley, *NTSC Studio Timing*, p. 8 |

The project's reference index (see `docs/reference_index.md`) has the page
text and the figures behind each of these.

## Make it yourself

```bash
./venv/bin/python viz/crt_illustration.py --help
./venv/bin/python viz/crt_illustration.py --quality draft        # a quick look at the whole video
./venv/bin/python viz/crt_illustration.py --jobs 3               # the full 1080p video
./venv/bin/python viz/crt_illustration.py --act capstone --lines 13 --hz 0.5
```

`--lines` sets the number of lines in the toy (any odd number from 5 to 63) and
`--hz` how many lines it draws per second. The narration script for the video
is in [`script.md`](script.md).
