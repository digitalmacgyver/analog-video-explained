# Why videotape wobbles

*Analog video from the ground up, part 2.*

[Part 1](../simple_cvbs_signals/article.md) ended on one idea: a television
decides *where* to paint each piece of the picture purely from *when* it
arrives. Feed it a signal with perfect timing and the picture is rock steady.

A videotape cannot give it perfect timing. Play a tape straight into a
television and anything that ought to be straight up and down, such as the
edge of a door, comes out a little bent, and the bend wanders. Nothing is
wrong with the picture that was recorded. What slips is its timing.

This post walks through the animation
[`helical_scan.mp4`](media/helical_scan.mp4), which builds a toy video
recorder and slows it down until you can watch it happen. No electronics
background is needed. By the end you will know how a tape holds a picture, why
the heads have to spin, and what a *time base error* is. Fixing it is the job
of [part 3](../time_base_correction/article.md).

The toy matches the toy television of part 1: a 9-line picture, with half a
line coming off the tape each second. The faults are made enormous so that you
can see them. A real machine's errors are far smaller, and still enough to
spoil a picture.

## The same picture, twice

![A steady picture of a white post on gray](media/stills/helical_scan_hook/01_steady_picture.png)

The picture this time is as plain as can be: a white post on a gray
background. Straight from a camera, it stands perfectly straight.

![The same picture off a tape: the post is bent](media/stills/helical_scan_hook/02_wobbling.png)

Played back from a tape, the same post bends like a reed in a stream, and the
bend rolls slowly through the picture. Every line of the picture is intact.
Each has simply been painted a little too far left or a little too far right.

To see why, we need to know how the picture got onto the tape.

## Why the head spins

![A signal being written onto tape as it slides past a head](media/stills/helical_scan_act1/02_one_mark_each.png)

Start with sound. A tape recorder slides tape past a small electromagnet
called a head. As the signal rises and falls, the head leaves a magnetic mark
on the tape: one mark for each rise and fall. Play the tape past the head
again and the marks turn back into the signal.

![A faster signal: the marks crowd together and fade out](media/stills/helical_scan_act1/04_blurred_away.png)

Video changes far faster than sound. A faster signal, written on tape moving
at the same speed, makes smaller marks, and a head can only make marks so
small. Below that size they blur into nothing.

![The tape running twelve times faster: the marks are back](media/stills/helical_scan_act1/05_faster_tape.png)

The cure is to spread the marks out again by moving the tape past the head
faster. But look at how much faster:

| | Tape passing the head each second |
|---|---|
| Sound, on an audio cassette | 1⅞ inches |
| Video, on a home video recorder | 220 inches |

At 220 inches a second, an hour of video would use about twelve miles of
tape.

So a video recorder does something clever. It gets the speed by moving the
*head* instead. The head spins, fast, and the tape only has to creep.

## A slanted stripe

![A drum with two heads, and the first stripe being laid on the tape](media/stills/helical_scan_act2/03_first_stripe.png)

The heads ride on the rim of a spinning drum. The toy has two, on opposite
sides: head A in green and head B in violet. The tape is wrapped halfway
around the drum, and it is wrapped on a slant, like the stripe on a barber's
pole. (That spiral shape is a helix, which is why engineers call this
*helical scan*.)

Because of the slant, a head meets the tape at its bottom edge and leaves at
its top edge. Unwrap the tape and lay it flat, and the path the head took is a
long, slanted stripe.

![Four stripes side by side on the tape](media/stills/helical_scan_act2/05_taking_turns.png)

Meanwhile the tape creeps along, slowly. By the time the next head comes
round, the tape has moved on by just the width of one stripe, so the new
stripe lands beside the last one. As one head leaves the tape, the other
arrives, so nothing is missed. The tape fills up with slanted stripes, side
by side, each one many times longer than the tape is wide.

## One stripe, one field

![Playback: the head traces a stripe while the signal plot draws one field](media/stills/helical_scan_act3/02_one_field.png)

To play the tape back, the heads trace the same stripes and read the signal
off. The machine is arranged so that one sweep of a head covers exactly one
*field*, one of the two passes that make up a picture in part 1. So one
stripe holds one field, the next stripe holds the next field, and so on.

Here is the idea the rest of this post leans on. **Along a stripe, distance is
time.** The start of the field is at the bottom of the stripe and the end is
at the top. A point a little further along the stripe is a moment a little
later in the field. The tape is a ruler, marked off in time.

![Ticks along the tape's edge, with one under the fixed head that reads them](media/stills/helical_scan_act3/04_ticks.png)

One more thing is recorded: a row of ticks along the edge of the tape, one for
every turn of the drum. They are how the machine finds the stripes again when
the tape is played.

A real recorder works the same way, only finer and far faster:

| | This toy | A home video recorder |
|---|---|---|
| Heads on the drum | 2 | 2 |
| Lines on one stripe | 4½ | 262½ |
| Time for one turn of the drum | 18 seconds | 1/30 of a second |
| Slant of a stripe | about 32° | about 6° |

## Staying on the stripe

![The tape running at double speed: the head cuts across stripes and the signal breaks up](media/stills/helical_scan_act4/01_between_stripes.png)

Everything depends on the head staying on its stripe. In the animation the
tape speeds up to double its proper speed. Now the stripes slide out from
under the head as it climbs, and it cuts across them. Each time it crosses
from one stripe to the next, the signal breaks up into noise.

![Back in step: the head is on a stripe again](media/stills/helical_scan_act4/02_back_in_step.png)

A real machine guards against this. It watches the ticks along the tape's
edge and trims the tape's speed until each tick arrives exactly when it
should. That keeps the head on its stripe.

But this guard is slow. It can catch a drift like the one shown here. Small,
quick slips in speed get through, and they are what the rest of this post is
about.

## Distance becomes time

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
pulled. So in real life every line comes off the tape a little early or a
little late, by an amount that is always changing. That is a **time base
error**.
(The "time base" is the steady beat the lines are supposed to keep.)

## What the television does

![The television with perfect timing: the post is straight](media/stills/helical_scan_act6/01_perfect_timing.png)

Back to the television from part 1. There, the sync pulse told the dot when
to go back and start a new line. That is true, but a real set does not obey
each pulse on the spot. It keeps a steady beat of its own for sweeping the dot
across the screen, and the sync pulses only steer that beat, slowly. It can
follow a slow drift in the signal's timing. It cannot jump for one late line.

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
it arrives, early or late, and sends it out again exactly on a steady beat.
How it does that is part 3.

## What we simplified

The animation is a faithful miniature, but a miniature all the same.

- **The faults are huge.** A drum at half speed, tape running at double
  speed, tape stretched to one and a half times its length, and lines up to an
  eighth of a line early or late. Real errors are tiny fractions of these.
  They are drawn large so that they can be seen.
- **Far fewer lines, far slower.** 4½ lines on a stripe and a drum that turns
  once in 18 seconds, against 262½ lines and 30 turns a second.
- **Stripes are fat and steep.** The toy's stripes slant at about 32 degrees.
  On a VHS tape the slant is about 6 degrees and the stripes are far finer.
- **How the signal is put on the tape is skipped.** A real recorder does not
  write the picture voltage directly as marks. It first turns it into a form
  better suited to tape. That changes nothing about the timing story, so it is
  left out.
- **Sound is skipped, and so is color.** A real tape carries both.
- **The writing demonstration is a sketch.** In "Why the head spins" the fast
  signal is 12 times faster than the slow one. Real video changes hundreds of
  times faster than sound (7 million swings a second against 20 thousand), and
  the reason small marks are lost is put very simply.
- **The control ticks do only one job.** Real machines use them in more ways,
  and use more than one control loop to hold the drum and the tape in step.
- **The fast tape is shown as lost signal only.** In "Staying on the stripe"
  the drum is left alone, so the lines stay on time while the head wanders.
  On a real machine the two faults mix.
- **In "Distance becomes time" every line is the same,** so that the faint
  "on time" trace can stand still while the live one slips against it. The
  ruler shows three lines at a time, not a whole stripe of four and a half,
  which is why its head is drawn in white rather than in the color of the
  head on the drum. The slow drum and the stretch are each sized to cost
  exactly three lines, so the ruler and the plot line up again afterwards.
- **The television keeps a perfectly rigid beat.** A real set's beat is
  steered slowly by the sync pulses, so it follows slow changes in timing and
  only the quick ones show. The toy's beat never moves at all.
- **The wobble is tidy.** The toy's small errors are two smooth swings, timed
  so that the bend holds still when slowed down and rolls slowly at full
  speed. Real errors are less regular.

## The real numbers, and where they come from

| Quantity | Value | Source |
|---|---|---|
| Speed of head over tape, home video recorder | 220 inches per second | Ampex, *Videotape Recording* (1986), Table 1, p. 15 |
| Tape speed, audio cassette | 1⅞ inches per second | same |
| Fastest signal each must record | video 7 million swings a second; cassette sound 20 thousand | same |
| Why the head must move fast | the shortest mark a head can make and read sets the speed needed | Ampex, pp. 14-15 |
| Tape wrapped on a slant around a drum; slanted stripes | | Ampex, p. 64 and p. 99 |
| Two heads, half-wrap, one field per stripe | drum turns 30 times a second (525-line systems) | Ampex, p. 99; Fig. 102, p. 100 |
| Lines on one stripe | 262½ | Ampex, p. 100 |
| Slant of a stripe on VHS | about 6 degrees | *Video Signal Dropouts*, p. 10 |
| Ticks along the tape's edge (the "control track") | one cycle per turn of the drum; used to steer the tape's speed | Ampex, p. 113 and p. 116 |
| The tape-speed guard is slow | it acts only on changes slower than a few tens of times a second | Ampex, p. 145 |
| Tape stretches when the pull on it changes | "Tape is a flexible medium" | Ampex, p. 145 |
| A television follows slow timing changes, not quick ones | | Ampex, p. 78 |
| Helical recorders were kept off the air by their timing until digital correctors arrived | 1973 | Ampex, p. 66 |
| Lines per frame, line rate | 525; 15,734.27 lines per second | SMPTE 170M-2004, section 11 |

"An hour of video would use about twelve miles of tape" is arithmetic on the
first row: 220 inches a second for 3,600 seconds is 792,000 inches, or 12.5
miles.

The project's reference index (see `docs/reference_index.md`) has the page
text and the figures behind each of these.

## Make it yourself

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
