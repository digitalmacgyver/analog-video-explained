# Why videotape playback wobbles

*Analog video from the ground up, part 2.*

[Part 1](../simple_cvbs_signals/article.md) ended on one idea: a television
decides *where* to paint each piece of the picture purely from *when* it
arrives. Feed it a signal with perfect timing and the picture is rock steady.

A videotape cannot give it perfect timing. Play a tape straight into a
television and anything that ought to be straight up and down, such as the
edge of a door, comes out a little bent, and the bend
wanders.[@servicing p.53; @vhs-decode-wiki-formats] Nothing is wrong with the
picture that was recorded. What slips is its timing.

The video at the top of this page builds a toy video recorder and slows it
down until you can watch it happen. No electronics background is needed. By
the end you will know how a tape holds a picture, why the heads have to spin,
and what a *time base error* is. Fixing it is the job of
[part 3](../time_base_correction/article.md).

The page then goes a step further than the video.
[Helical-scan recording in detail](#helical-scan-recording-in-detail) gives the real speeds of broadcast and home
machines, says what one stripe holds on each, names the kinds of timing error
as engineers do, says how big they are, and says what a television can and
cannot follow.

The toy matches the toy television of part 1: a 9-line picture, with half a
line coming off the tape each second. The faults it demonstrates are made
enormous so that you can see them. A real machine's slips in speed are far
smaller, and still enough to spoil a picture.[@ampex1986 p.66]

## The symptom: a picture bent by tape playback

![A steady picture of a white post on gray](media/stills/helical_scan_hook/01_steady_picture.png)

The picture this time is as plain as can be: a white post on a gray
background. Straight from a camera, it stands perfectly straight.

![The same picture off a tape: the post is bent](media/stills/helical_scan_hook/02_wobbling.png)

Played back from a tape, the same post bends like a reed in a stream, and the
bend rolls slowly through the picture. Every line of the picture is intact.
Each has simply been painted a little too far left or a little too far right.

To see why, we need to know how the picture got onto the tape.

## Head-to-tape speed: why the head spins

![A signal being written onto tape as it slides past a head](media/stills/helical_scan_act1/02_one_mark_each.png)

Start with sound. A tape recorder slides tape past a small electromagnet
called a head. As the signal rises and falls, the head leaves a magnetic mark
on the tape: one mark for each rise and fall. Play the tape past the head
again and the marks turn back into the signal.[@ampex1986 p.14]

![A faster signal: the marks crowd together and fade out](media/stills/helical_scan_act1/04_blurred_away.png)

Video changes far faster than sound. A faster signal, written on tape moving
at the same speed, makes smaller marks, and a head can only make marks so
small. Below that size they blur into nothing.[@ampex1986 p.15; @ampex1986 p.21]

![The tape running twelve times faster: the marks are back](media/stills/helical_scan_act1/05_faster_tape.png)

The cure is to spread the marks out again by moving the tape past the head
faster. But look at how much faster:[@ampex1986 p.15]

| | Tape passing the head each second |
|---|---|
| Sound, on an audio cassette | 1⅞ inches |
| Video, on a home video recorder | 220 inches |

At 220 inches a second, an hour of video would use about twelve miles of
tape.

So a video recorder does something clever. It gets the speed by moving the
*head* instead. The head spins, fast, and the tape only has to
creep.[@ampex1986 p.14]

## Helical scanning: slanted stripes on the tape

![A drum with two heads, and the first stripe being laid on the tape](media/stills/helical_scan_act2/03_first_stripe.png)

The heads ride on the rim of a spinning drum. The toy has two, on opposite
sides: head A in green and head B in violet. The tape is wrapped halfway
around the drum, and it is wrapped on a slant, like the stripe on a barber's
pole. (That spiral shape is a helix, which is why engineers call this
*helical scan*.)[@ampex1986 p.99]

Because of the slant, a head meets the tape at its bottom edge and leaves at
its top edge.[@ampex1986 p.100] Unwrap the tape and lay it flat, and the path
the head took is a long, slanted stripe.

![Four stripes side by side on the tape](media/stills/helical_scan_act2/05_taking_turns.png)

Meanwhile the tape creeps along, slowly. By the time the next head comes
round, the tape has moved on by just the width of one stripe, so the new
stripe lands beside the last one. As one head leaves the tape, the other
arrives, so nothing is missed.[@ampex1986 p.99] The tape fills up with
slanted stripes, side by side, each one many times longer than the tape is
wide.

## One stripe for each field

![Playback: the head traces a stripe while the signal plot draws one field](media/stills/helical_scan_act3/02_one_field.png)

To play the tape back, the heads trace the same stripes and read the signal
off. The machine is arranged so that one sweep of a head covers exactly one
*field*, one of the two passes that make up a picture in
part 1.[@ampex1986 p.99] So one stripe holds one field, the next stripe holds
the next field, and so on.

Here is the idea the rest of this post leans on. **Along a stripe, distance is
time.** The start of the field is at the bottom of the stripe and the end is
at the top. A point a little further along the stripe is a moment a little
later in the field. The tape is a ruler, marked off in time.

![Ticks along the tape's edge, with one under the fixed head that reads them](media/stills/helical_scan_act3/04_ticks.png)

One more thing is recorded: a row of ticks along the edge of the tape, one for
every turn of the drum. They are how the machine finds the stripes again when
the tape is played.[@ampex1986 pp.112-113]

A real recorder works the same way, only finer and far
faster:[@ampex1986 p.99; @backman p.10]

| | This toy | A home video recorder |
|---|---|---|
| Heads on the drum | 2 | 2 |
| Lines on one stripe | 4½ | 262½ |
| Time for one turn of the drum | 18 seconds | 1/30 of a second |
| Slant of a stripe | about 32° | about 6° |

## Tracking: keeping the head on its stripe

![The tape running at double speed: the head cuts across stripes and the signal breaks up](media/stills/helical_scan_act4/01_between_stripes.png)

Everything depends on the head staying on its stripe. In the animation the
tape speeds up to double its proper speed. Now the stripes slide out from
under the head as it climbs, and it cuts across them. Each time it crosses
from one stripe to the next, the signal breaks up into noise.

![Back in step: the head is on a stripe again](media/stills/helical_scan_act4/02_back_in_step.png)

A real machine guards against this. It watches the ticks along the tape's
edge and trims the tape's speed until each tick arrives exactly when it
should. That keeps the head on its stripe.[@ampex1986 p.113]

But this guard is slow. It can catch a drift like the one shown here. Small,
quick slips in speed get through,[@ampex1986 p.145] and they are what the
rest of this post is about.

## How distance along a stripe becomes timing

![One stripe laid out straight, with the signal plotted underneath](media/stills/helical_scan_act5/01_laid_out_straight.png)

Lay one stripe out straight, like a ruler. Each cell on the ruler is one line
of the picture: the dark sliver is its sync pulse, the white block is the
post. The head reads along the ruler at a steady speed, and underneath, the
signal it reads is drawn against time.

The triangles along the top of the plot mark a steady beat: the moments at
which each line *should* begin. The faint trace shows where the signal should
be. With nothing wrong, the bright trace lies exactly on the faint one.

![The drum at half speed: each line takes twice as long](media/stills/helical_scan_act5/03_slow_drum.png)

Now slow the drum to half speed. The head takes twice as long to cross each
line on the ruler, so each line takes twice as long to come out. Every line
arrives late, and falls further behind the beat.

![A stretched piece of tape: longer cells, longer lines](media/stills/helical_scan_act5/05_stretched_tape.png)

Stretch the tape and the same thing happens for a different reason. The head
is back at its proper speed, but the lines themselves are now longer, and a
longer line takes longer to read.

Either way the rule is the same. Playback turns distance back into time by
moving a head along the tape. **Anything that changes a speed or a length
changes the timing.**

![Small errors: each line starts a little off its beat](media/stills/helical_scan_act5/08_time_base_error.png)

No machine holds its speeds perfectly, and tape stretches a little as it is
pulled.[@ampex1986 p.145] So in real life every line comes off the tape a
little early or a little late, by an amount that is always changing. That is
a **time base error**.[@ampex1986 p.78]
(The "time base" is the steady beat the lines are supposed to keep.)

## The television's response to timing errors

![The television with perfect timing: the post is straight](media/stills/helical_scan_act6/01_perfect_timing.png)

Back to the television from part 1. There, the sync pulse told the dot when
to go back and start a new line. That is true, but a real set does not obey
each pulse on the spot. It keeps a steady beat of its own for sweeping the dot
across the screen, and the sync pulses only steer that beat, slowly. It can
follow a slow drift in the signal's timing. It cannot jump for one late
line.[@ampex1986 p.78]

![Late lines land to the right, early lines to the left](media/stills/helical_scan_act6/03_bent.png)

So when a line arrives late, the dot is already part-way across the screen by
the time that line's picture begins. The whole line is painted a little too
far to the right. A line that arrives early is painted too far to the left.
The chart beside the screen marks how late each row's line was, and you can
see that it matches the picture row for row.

Anything straight up and down, like the post, comes out bent.

![At full speed the bend is a wobble](media/stills/helical_scan_act6/04_a_wobble.png)

Speed the toy back up and the errors keep changing from one picture to the
next, so the bend moves. That is the wobble we started with.

The cure is a machine called a **time base corrector**. It takes each line as
it arrives, early or late, and sends it out again exactly on a steady
beat.[@ampex1986 p.81] How it does that is part 3.

## Helical-scan recording in detail

The video stops at the idea: along a stripe, distance is time. This part
adds real figures and the engineers' names. Most of the figures come from a
book by the builders of broadcast recorders, so each is labeled with its
machine. A broadcast machine's figure is not a home recorder's.

### Head speed and recorded wavelength

The length of one mark on the tape (engineers call it the **wavelength**) is
the speed of the head over the tape divided by the signal's
frequency:[@ampex1986 p.15]

```
wavelength = speed / frequency
```

The quadruplex recorder, the 2-inch broadcast machine of
1956,[@ampex1986 p.64] writes at 1,500 inches per second and records up to
15 MHz: its shortest mark is 100 millionths of an inch. Type C, the 1-inch
broadcast format that followed:[@ampex1986 p.66] 1,000 inches per second,
the same 15 MHz, 70 millionths. "Consumer video": 220 inches per second, up
to 7 MHz, 30 millionths. An audio cassette: 1⅞ inches per second, 20 kHz, 94
millionths.[@ampex1986 p.15]

So a home recorder's marks are a third the size of a cassette's, from a head
moving over a hundred times as fast. The tape itself can crawl: 15 inches
per second on the quadruplex machine.[@ampex1986 p.64]

### What one track holds on real formats

Engineers call a stripe a **track**. On the toy, and on VHS, one track holds
one field,[@backman p.9] called **field per scan**.[@ampex1986 p.99] The
quadruplex machine's four heads swept straight across the tape, 240 turns a
second,[@ampex1986 p.64] and a track held only 16 or 17
lines.[@ampex1986 p.79] One-inch Type C is field per
scan.[@ampex1986 p.66] Its track is over 16 inches
long,[@ampex1986 p.129] at 2.34 degrees to the tape's
edge.[@ampex1986 p.67] A VHS track lies at about 6
degrees.[@backman p.10]

Where one head hands over to the next, the timing can
jump.[@ampex1986 p.105] On a quadruplex machine that came every 16 or 17
lines.[@ampex1986 p.79] Helical machines are "relatively free of sharp time discontinuities
in the active part of the picture."[@ampex1986 p.81] On a two-headed drum
the tape is wrapped slightly more than halfway around, so the heads change
while both touch it, "such that no dropout occurs".[@ampex1986 p.99] A maker
of decoder chips, writing about home recorders, reports the opposite: at the
change of heads "all video and synchronization is lost", and the top of the
picture bends ("top curl").[@an850 p.5] The software decoder vhs-decode
looks for the change at the bottom of each field.[@src-vhsdecode-chroma]

### Names for the errors: time base error and jitter

All of a tape's timing error together is called **time base
error**.[@ampex1986 p.78]

**Jitter** is the part from line to line: each line starts a little early or
late. A servicing textbook on home machines: "Dragging the video tape
through a mechanical system causes timing errors in line syncs, called
jitter".[@servicing p.53]

**Velocity error** is the part inside a line. When the head's speed over the
tape differs between recording and playback, a line comes out too long or
too short.[@ampex1986 p.83; @servicing p.53] A machine can check its timing
only at each sync pulse, so the error builds along the line and is greatest
at the right-hand edge of the picture.[@ampex1986 p.79] Jitter makes upright
edges jagged on the left of the picture, velocity error on the
right.[@servicing p.53]

**Skew** is a jump where the heads change over. On quadruplex machines a
tape guide out of place caused "a particularly objectionable time
disturbance called skewing".[@ampex1986 p.78]

A repairer's note on home recorders puts the errors down to "changing tape
tension, friction, and inherent imperfections in the servos" (the control
loops).[@sencore-198]

### Size of the errors

On early quadruplex machines, what the machine's own control loops left
"was on the order of a few microseconds".[@ampex1986 p.78] A line lasts
63.556 µs,[@smpte170m p.9] so that is a few hundredths of a line. Checking
every line's sync pulse, not one pulse a field, brought the slow part under
1 µs.[@ampex1986 p.79]

Helical machines, the family of the toy and of home recorders, were worse. A
head reads a whole field in one pass, and the error "accumulated for an
entire field", so a corrector needed "a correction range of tens of
microseconds".[@ampex1986 pp.79-81] That all but kept them out of
broadcasting until 1973.[@ampex1986 p.66]

For home recorders the sources behind this page give no figure. A maker of
broadcast decoders says only that VHS, S-VHS, Hi8 and U-matic "can exhibit a
far greater degree of instability" than broadcast
machines.[@sw-decoder p.2]

### What a television can follow

Real sets of the first videotape years kept time with a **phase-locked
oscillator**: a steady beat that the sync pulses only steer. It shrugs off
noise, but such sets "could follow a slowly changing phase, but not a
rapidly varied one."[@ampex1986 p.78] So a television hides the slow part of
a tape's error and shows the quick part.

Color asks for far more: timing "orders of magnitude" steadier than a
mechanism can hold.[@ampex1986 p.78] On quadruplex machines an error under
30 ns "was adequate for monochrome, but not for color", and one more
corrector brought it to about 4 ns.[@ampex1986 p.79] Home recorders get
around this by handling the color separately
([appendix D](../color_under/article.md)).[@sw-decoder p.2] What comes out is "relatively
stable chrominance encoded with relatively unstable luminance": steady color
on an unsteady picture.[@ampex1986 p.90]

Such a signal can be watched,[@ampex1986 p.90] but it cannot be mixed with
other pictures in a studio,[@ampex1986 p.79] and a
[comb filter](../comb_filters/article.md) cannot work on
it.[@watkinson p.36] Putting every line back on the beat is the job of the
time base corrector, in [part 3](../time_base_correction/article.md).

## Glossary

The video uses plain words. If you read further you will meet these:

| In the video | The engineers' word | Source |
|---|---|---|
| a mark on the tape | one wavelength of the recorded signal | [@ampex1986 p.15] |
| the drum | the scanner, or head drum; on a quadruplex machine, the headwheel | [@ampex1986 p.99; @servicing p.53; @ampex1986 p.78] |
| a stripe | a video track | [@ampex1986 p.99] |
| the slant of a stripe | the track angle | [@ampex1986 p.100] |
| the tape wrapped halfway around the drum | half-wrap | [@ampex1986 p.99] |
| one stripe, one field | field per scan | [@ampex1986 p.99] |
| the speed of the head over the tape | writing speed, or head-to-tape speed | [@ampex1986 p.99] |
| the heads taking turns | head switching | [@ampex1986 p.105; @an850 p.5] |
| the ticks along the tape's edge | the control track | [@ampex1986 pp.112-113] |
| the guard that trims the tape's speed | the capstan servo | [@ampex1986 pp.112-113] |
| a line that starts early or late | time base error; from one line to the next, jitter | [@ampex1986 p.78; @servicing p.53] |
| a line that comes out too long or too short | velocity error | [@ampex1986 p.83] |
| the television's own steady beat | a phase-locked oscillator | [@ampex1986 p.78] |

The capstan is the turning shaft that pulls the tape along, and a servo is a
control loop: it measures an error and acts to make it
smaller.[@ampex1986 p.108; @ampex1986 p.113]

## Simplifications in the video

The animation is a faithful miniature, but a miniature all the same.

- **The demonstrated faults are huge.** A drum at half speed, tape running at
  double speed and tape stretched to one and a half times its length. Real
  slips are tiny fractions of these: even a timing error of tens of
  microseconds, built up over one field, is a speed out by a few parts in a
  thousand.[@ampex1986 pp.79-81; @smpte170m p.13] They are drawn large so
  that they can be seen.
- **The everyday wobble is nearer to life.** The toy's lines are up to an
  eighth of a line early or late. An eighth of a real line is about
  8 µs,[@smpte170m p.9] and the broadcast machines under
  [Size of the errors](#size-of-the-errors) were out by a few
  microseconds to tens of microseconds. What the toy overstates is how much
  of that reaches the screen, because its television follows none of it.
- **Far fewer lines, far slower.** 4½ lines on a stripe and a drum that turns
  once in 18 seconds, against 262½ lines and 30 turns a
  second.[@ampex1986 p.99]
- **Stripes are fat and steep.** The toy's stripes slant at about 32 degrees.
  On a VHS tape the slant is about 6 degrees[@backman p.10] and the stripes
  are far finer: the heads most home recorders use can write a stripe under a
  thousandth of an inch wide.[@ampex1986 p.53]
- **How the signal is put on the tape is skipped.** A real recorder does not
  write the picture voltage directly as marks. It first turns it into a form
  better suited to tape.[@ampex1986 p.14] That changes nothing about the
  timing story, so it is left out.
- **Sound is skipped, and so is color.** A real tape carries
  both.[@ampex1986 p.64; @ampex1986 p.90]
- **The writing demonstration is a sketch.** In the act "Why the head spins" the fast
  signal is 12 times faster than the slow one. Real video changes hundreds of
  times faster than sound (7 million swings a second against 20
  thousand),[@ampex1986 p.15] and the reason small marks are lost is put very
  simply.
- **The control ticks do only one job.** Real machines use them in more ways,
  and use more than one control loop to hold the drum and the tape in
  step.[@ampex1986 pp.112-113]
- **The fast tape is shown as lost signal only.** In the act "Staying on the stripe"
  the drum is left alone, so the lines stay on time while the head wanders.
  On a real machine the two faults mix.[@ampex1986 p.88]
- **In the act "Distance becomes time" every line is the same,** so that the faint
  "on time" trace can stand still while the live one slips against it. The
  ruler shows three lines at a time, not a whole stripe of four and a half,
  which is why its head is drawn in white rather than in the color of the
  head on the drum. The slow drum and the stretch are each sized to cost
  exactly three lines, so the ruler and the plot line up again afterward.
- **The television keeps a perfectly rigid beat.** A real set's beat is
  steered slowly by the sync pulses, so it follows slow changes in timing and
  only the quick ones show.[@ampex1986 p.78] The toy's beat never moves at
  all.
- **The wobble is tidy.** The toy's small errors are two smooth swings, timed
  so that the bend holds still when slowed down and rolls slowly at full
  speed. Real errors are less regular.[@ampex1986 p.78]

## Reference values

| Quantity | Value | Source |
|---|---|---|
| Speed of head over tape, home video recorder | 220 inches per second ("Consumer Video" in the book's Table 1) | [@ampex1986 p.15] |
| Tape speed, audio cassette | 1⅞ inches per second | [@ampex1986 p.15] |
| Fastest signal each must record | video 7 million swings a second (7 MHz); cassette sound 20 thousand (20 kHz) | [@ampex1986 p.15] |
| Why the head must move fast | the shortest mark a head can make and read sets the speed needed | [@ampex1986 pp.14-15; @ampex1986 p.21] |
| Length of one mark | wavelength = speed / frequency | [@ampex1986 p.15] |
| Shortest mark, home video recorder and audio cassette | 30 and 94 millionths of an inch | [@ampex1986 p.15] |
| Quadruplex (broadcast, 2-inch tape): speed of head over tape | 1,500 inches per second in the book's table, 1,550 in its chapter on the machine; up to 15 MHz; shortest mark 100 millionths of an inch | [@ampex1986 p.15; @ampex1986 p.64] |
| Quadruplex: heads, wheel and tape | four heads; 240 turns a second (60 Hz systems); tape at 15 inches per second; first shown in 1956 | [@ampex1986 p.64] |
| Type C (broadcast, 1-inch tape): speed of head over tape | 1,000 inches per second; up to 15 MHz; shortest mark 70 millionths of an inch | [@ampex1986 p.15; @ampex1986 p.66] |
| Tape wrapped on a slant around a drum; slanted stripes | "the tracks are laid diagonally across the tape" | [@ampex1986 p.64; @ampex1986 p.99] |
| Two heads, half-wrap, one field per stripe | drum turns 30 times a second (525-line systems) | [@ampex1986 pp.99-100] |
| Half-wrap in cassette machines | "used almost universally in cassette-loaded systems" | [@ampex1986 p.99] |
| Lines on one stripe | 262½ (field per scan) | [@ampex1986 p.100] |
| On VHS, one stripe is one field | "each video track or video field" | [@backman p.9] |
| Slant of a stripe on VHS | about 6 degrees | [@backman p.10] |
| Lines on one quadruplex stripe | 16 or 17 | [@ampex1986 p.79] |
| A Type C stripe | 2.34 degrees to the tape's edge; over 16 inches long | [@ampex1986 p.67; @ampex1986 p.129] |
| Where the heads change over | the wrap is "slightly greater than 180° to provide some overlap"; errors in the heads' positions "will result in step-errors in video timing" | [@ampex1986 p.99; @ampex1986 p.105] |
| The change of heads on a home recorder | "When head switching occurs, all video and synchronization is lost."; looked for in the "headswitching area (bottom of field)" | [@an850 p.5; @src-vhsdecode-chroma] |
| Ticks along the tape's edge (the "control track") | one cycle per turn of the drum; used to steer the tape's speed | [@ampex1986 p.113; @ampex1986 p.116] |
| The tape-speed guard is slow | it acts only on changes slower than a few tens of times a second | [@ampex1986 p.145] |
| The part of the guard that reads the ticks | follows changes up to about 5 a second on one-inch helical machines, 10 to 15 on quadruplex | [@ampex1986 p.115] |
| Tape stretches when the pull on it changes | "Tape is a flexible medium" | [@ampex1986 p.145] |
| Jitter | "timing errors in line syncs, called jitter" | [@servicing p.53] |
| Velocity error | "the difference in the effective head-to-tape speed between record and playback"; greatest "at the right edge of the picture" | [@ampex1986 p.83; @ampex1986 p.79] |
| Skew (quadruplex) | "a particularly objectionable time disturbance called skewing" | [@ampex1986 p.78] |
| Causes in a home recorder | "changing tape tension, friction, and inherent imperfections in the servos" | [@sencore-198] |
| Error left by the first quadruplex control loops | "on the order of a few microseconds"; under 1 µs once every line's sync pulse was compared | [@ampex1986 pp.78-79] |
| Error of helical machines | builds up over a whole field; "a correction range of tens of microseconds" | [@ampex1986 pp.79-81] |
| Home formats (VHS, S-VHS, Hi8, U-matic) | "can exhibit a far greater degree of instability"; no figure | [@sw-decoder p.2] |
| One line lasts; one field lasts | 63.556 µs; 16.6833 ms | [@smpte170m p.9; @smpte170m p.13] |
| A television follows slow timing changes, not quick ones | "They could follow a slowly changing phase, but not a rapidly varied one." | [@ampex1986 p.78] |
| "Top curl" | "lock in errors in the downstream HSYNC PLL" after the heads change | [@an850 p.5] |
| Color needs steadier timing (quadruplex) | under 30 ns "was adequate for monochrome, but not for color"; about 4 ns with one more corrector | [@ampex1986 p.79] |
| What a home recorder (a "color-under" machine) puts out | "relatively stable chrominance encoded with relatively unstable luminance"; it can be watched "without the use of a timebase corrector" | [@ampex1986 p.90; @sw-decoder p.2] |
| What cannot use an unsteady signal | "Line and field based separation cannot be used on PAL or NTSC signals unless they are perfectly stable." | [@watkinson p.36] |
| Helical recorders were hardly used on the air, because of their timing, until digital correctors arrived | 1973 | [@ampex1986 p.66] |
| Lines per frame, line rate | 525; 15,734.26 lines per second | [@smpte170m p.8] |

"An hour of video would use about twelve miles of tape" is arithmetic on the
first row: 220 inches a second for 3,600 seconds is 792,000 inches, or 12.5
miles.

An eighth of a line is 63.556 µs divided by 8, or 7.9 µs. Tens of
microseconds in one field of 16,683 µs is between about one and five parts
in a thousand.

The vhs-decode pages and the Sencore note were read on 22 December 2026.

The project's reference index (see `docs/reference_index.md`) has the page
text and the figures behind each of these.

## Rendering the video

```bash
./venv/bin/python viz/helical_scan.py --help
./venv/bin/python viz/helical_scan.py --quality draft        # a quick look at the whole video
./venv/bin/python viz/helical_scan.py --jobs 3               # the full 1080p video
./venv/bin/python viz/helical_scan.py --act 5 --drum 0.7 --stretch 2 --quality medium   # other fault sizes
./venv/bin/python viz/helical_scan.py --pace 1 --quality medium    # a brisker cut, to compare
./venv/bin/python viz/helical_scan.py --act capstone --frames 4    # the machine alone, for looping
```

`--tape`, `--drum`, `--stretch` and `--wobble` set how big each fault is.
`--hz` sets how fast the toy runs and `--pace` how long each sentence stays
up. The design and storyboard are in
[`viz/helical_scan_project_plan.md`](../../viz/helical_scan_project_plan.md),
and the narration is in [`script.md`](script.md).
