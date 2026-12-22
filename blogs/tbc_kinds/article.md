# Kinds of time base corrector

*Analog video from the ground up, appendix A.*

[Part 3](../time_base_correction/article.md) built a time base corrector out
of two things: a store that holds a little of the signal, and a steady beat on
which every line is let out again. Kept half full, the store made up for a
tape whose lines came a little early or a little late.

That works for a tape that slips and then catches up. This appendix asks what
happens when the tape never catches up, because it runs a little slow all the
time. Part 3's corrector cannot cope with that, and there are three ways out.
Each of them is a kind of time base corrector you can buy, borrow or
download.

This post walks through the animation
[`tbc_kinds.mp4`](media/tbc_kinds.mp4). No electronics background is needed,
but it leans on part 3, so read that first.

The toy is the one from parts 1 to 3: a 9-line picture of a white post on
gray, slowed until half a line goes by each second. The faults are made
enormous so that you can see them.

## A tape that keeps losing time

![Part 3's corrector at work: a steady picture, the store half full](media/stills/tbc_kinds_hook/01_steady.png)

Here is part 3's corrector doing its job at full speed. The tape's lines
arrive early and late, the store takes up the difference, and the picture
holds still. The gauge on the right shows how much is waiting in the store. It
trembles around half full, which is the store at work.

![The tape runs slow: the store is empty and the picture is torn](media/stills/tbc_kinds_hook/02_torn.png)

Now let the tape run a little slow, and stay slow. The gauge drops to empty
and stays there, and the picture tears.

![The corrector slowed down, with a new gauge for the machine's speed](media/stills/tbc_kinds_act1/01_the_machine_s_speed.png)

Slowed down, this is the corrector as part 3 left it: the signal off the tape
on top, the signal sent on at the bottom, and between them how long each line
waited in the store. There is one new gauge, for the speed of the tape
machine. So far it is in step with the beat.

![The machine runs slow, and the store has run dry](media/stills/tbc_kinds_act1/02_run_dry.png)

Slow the machine a little. Every line now arrives a little later than the one
before it. The store gives up some of its reserve for each one, and the
reserve only goes one way. It runs dry, and this time nothing will fill it
again.

A bigger store does not help. Part 3 showed that a bigger store makes up for
a bigger slip, and that is still true. But this is not a slip. A tape that is
always slow falls further behind for as long as it plays, and any store, of
any size, is used up in the end.

![Every line later than the last: the picture slides sideways](media/stills/tbc_kinds_act1/03_sliding.png)

With the store dry, the corrector can only pass lines on as they arrive, each
one later than the last. On the screen the post slides sideways from row to
row.

## Way out one: steer the tape machine

![The machine is given the beat and runs fast to catch up](media/stills/tbc_kinds_act2/02_catching_up.png)

The first way out is not to let the tape lose time at all. Give the tape
machine the corrector's beat, and make the machine keep time to it.

In the animation the machine is slow and the store is dry. Then it is
steered. It runs fast until it has made up all the time it lost, and the
store fills again.

![Back in step, the store half full](media/stills/tbc_kinds_act2/03_in_step.png)

It ends in step with the beat, with the store half full, which is just where
part 3 kept it.

![The wobble is still there, and the store soaks it up](media/stills/tbc_kinds_act2/04_soaks_up_the_wobble.png)

The tape's everyday wobble has not gone away. No machine can be steered
finely enough to remove that, because it changes too quickly. But a wobble
only swings to and fro. It never adds up. So a small store is enough for it:
a few lines, and often less.

This pair, a machine that takes its beat from outside and a corrector with a
store of a few lines, is the **studio time base corrector**. The beat does
not really belong to the corrector: a studio has one beat for everything in
the building, and the corrector and the machine are both given it.

(Two words you will meet elsewhere: the part of a tape machine that holds its
speed is called a *servo*, and making one piece of equipment keep another's
beat is called *genlock*.)

It only works if the machine takes orders.

## Way out two: store a whole picture

Plenty of sources take no orders. A tape machine that was never built to be
steered is one. A picture arriving from a satellite, or over a radio link
from somewhere else, is another. Nobody in the studio can steer those. They
run at their own speed, which is never exactly anyone else's.

![Pictures off the tape above, pictures sent on below](media/stills/tbc_kinds_act3/02_sent_on_the_beat.png)

For those there is a corrector with a much bigger store: room for a whole
picture. The animation is sped up here, so that a whole picture goes by in
the time one line took before. The top strip shows pictures coming off the
tape, numbered. The bottom strip shows pictures being sent on, at the
corrector's own steady beat. While the tape keeps time, each picture goes out
one picture after it came in.

![The tape runs slow and the store drains](media/stills/tbc_kinds_act3/03_draining.png)

Now the tape runs slow. Pictures arrive more slowly than they leave (the
blocks in the top strip are wider than those in the bottom one), and the
store drains, just as the small one did.

![With nothing new ready, picture 13 is sent a second time](media/stills/tbc_kinds_act3/04_sent_twice.png)

The difference is what happens at the bottom. When the store is about to run
dry, there is no new picture ready to send. So the corrector sends the last
whole picture a second time. While it does, a whole new picture's worth of
signal arrives, and the store is full again.

The cost is one picture shown twice. A television picture lasts a thirtieth
of a second, so the hitch is a thirtieth of a second long, and then
everything carries on. If something in the picture is moving steadily, a
sharp eye can sometimes catch it.

![A fast source: picture 27 is left out](media/stills/tbc_kinds_act3/06_left_out.png)

A source that runs fast does the opposite. The store fills, and when it is
about to overflow, one picture is left out.

Either way, every line still leaves exactly on the beat. Nothing is ever sent
half-finished. The only thing given up is, now and then, one whole picture.

![The signal has stopped: the last good picture is sent again and again](media/stills/tbc_kinds_act3/07_last_good_picture.png)

A store that holds a whole picture can do one more thing. Part 3's corrector
patched a short gap in the signal with the same part of the line before it.
This one can do that with whole pictures: if the signal stops altogether, it
keeps sending the last good picture it has, until the signal comes back.

This is the **frame synchronizer**. ("Frame" is the engineer's word for one
whole picture.) It keeps any source on the beat, whatever that source does.

## Way out three: correct it afterwards

Both of those correctors work while the tape plays, with a television waiting
for every line. The third way out is to not do that.

![The signal being recorded as it comes](media/stills/tbc_kinds_act4/01_the_recording.png)

Play the tape, and correct nothing yet. Just record the signal as it comes
off the tape, wobble and all, into a computer.

![A program finding the sync pulses in the recording](media/stills/tbc_kinds_act4/02_every_sync_pulse.png)

Later, a program goes through the recording and finds every sync pulse in it.
Part 3's corrector dealt with each pulse as it arrived. The program has them
all at once, the later ones as well as the earlier ones, because the whole
recording is there.

![Each line redrawn between two marks of an even grid](media/stills/tbc_kinds_act4/03_onto_the_grid.png)

Then it redraws the signal. It lays out an evenly spaced grid, one mark for
the start of each line, and redraws each line between two marks.

![Long or short, each line is made to fit](media/stills/tbc_kinds_act4/04_squeezed_and_stretched.png)

A line that came off the tape long is squeezed to fit. A short one is
stretched. The middle band shows each line on its way from the stretch of
recording it came from to its place on the grid.

Part 3's corrector could not do that. It could only make a whole line wait,
which slides it later without changing its length. The program can change a
line's length because it knows where the *next* line starts before it draws
this one.

And nothing can run dry. The store is the whole recording, and no television
is waiting for the next line. A tape that ran slow from end to end simply
makes a recording with long lines in it, and every one of them is squeezed to
fit.

Free programs work this way: vhs-decode, for videotape, and ld-decode, for
LaserDisc, which it grew out of.

## The ladder

Every one of these is part 3's idea: a store, and a steady beat. They differ
in how much they store, and in whether the machine can be steered.

![The ladder: four kinds of corrector, smallest store first](media/stills/tbc_kinds_act5/06_rung_4.png)

| | It stores | It keeps time to | Past its range |
|---|---|---|---|
| **Adjustable delay** (the first correctors) | a sliver of a line: a millionth of a second | the studio's beat; the machine is steered | the rest gets through |
| **Studio corrector** (with a steered machine) | 1 to 32 lines | the studio's beat; the machine is steered | lines are sent twice or left out |
| **Frame synchronizer** (for any source) | a whole picture | the studio's beat; the source runs free | a picture is sent twice or left out |
| **Software** (on a recording, later) | the whole recording | its own even grid, 910 points to a line | a lost pulse is placed by its neighbors |

The first rung is not in the animation. The earliest correctors could hold a
line back by only about a millionth of a second, which is a sixtieth of one
line. They relied completely on the machine being steered very well.

One more thing. In descriptions of video equipment you will meet the words
"line", "2D", "3D" and "adaptive". They are not rungs of this ladder. They
sort the ways of separating the color in a signal from its brightness, which
is a different job, done after the timing has been put right. That is the
subject of [Appendix C](../comb_filters/article.md).

## What we simplified

The animation is a faithful miniature, but a miniature all the same.

- **The drift is huge.** The toy's tape runs a fifth slow, so one picture in
  five is sent twice. A real source is off by a tiny fraction, and a real
  frame synchronizer goes a long time between one repeated picture and the
  next.
- **The toy's television cannot follow a drift.** A real set follows a slow,
  steady change of timing by itself, so a tape that is merely a little slow
  would not slide across a real screen like this. The trouble is real all the
  same wherever several pictures have to keep one beat, which is everywhere
  in a studio. The toy's set keeps a rigid beat so that the trouble can be
  seen.
- **A dry store in the toy just passes lines on late.** A real store of a few
  lines can do something tidier at the end of its range: send lines twice, or
  leave lines out. The manual of one such corrector describes exactly that
  for a tape being wound slowly or quickly with the picture on. The ladder
  says so; the animation does not show it.
- **Hardware can stretch and squeeze too.** A studio corrector with a line or
  more in its store has the next sync pulse in hand before it sends a line,
  and real ones use it to put right the timing along the line as well as at
  its start. Part 3's toy does not, and this appendix shows stretching only
  in software, where it is easiest to see.
- **The steering is too neat.** The toy's machine runs exactly as fast as it
  ran slow, for exactly long enough, and lands in step. A real machine is
  steered gently and all the time, so that the store stays half full on
  average.
- **The store of pictures is simplified.** It has room for a picture and a
  bit, and it works in whole pictures. Real ones may work in fields (the two
  passes that make up a picture in [part 1](../simple_cvbs_signals/article.md)) and repeat or leave out one of
  those.
- **The gauge is tidied after a gap.** When the signal comes back after
  stopping, the store holds old pictures that will never be sent. The gauge
  leaves those out.
- **The picture-store scenes are sped up,** so that a picture takes two
  seconds instead of eighteen.
- **The recording's wobble is one slow swing,** nine lines long, on top of a
  tape that runs a fifth slow. That keeps the toy program's smooth curve
  through the line starts accurate. A real program copes with rougher timing
  and does more: it also reads the color burst at the start of each line to
  place the line more finely.
- **The toy program takes four lines at a time.** A real one takes one field
  at a time, 263 lines.
- **The top and bottom plots of that scene are at different scales.** The
  recording shows six and a quarter line periods across and the grid shows
  four lines. That is why every line seems to widen on its way down. What
  matters is that the ends are uneven at the top and even at the bottom.
- **"A millionth of a second" and "1 to 32 lines" are examples,** taken from
  the machines in our references, not limits.

## The real numbers, and where they come from

| Quantity | Value | Source |
|---|---|---|
| A television follows a slow change of timing, not a quick one | | Ampex, *Videotape Recording* (1986), p. 78 |
| The first electronic correctors | an adjustable delay with a range of 2.5 to 3.5 millionths of a second; "one microsecond" | Ampex, p. 79 and p. 112 |
| One line lasts | 63.556 millionths of a second | SMPTE 170M-2004, section 11, pp. 7-8 |
| The machine is steered so that the corrector sits in mid-range | "the average delay through the TBC is half the total available, maximizing the correction range" | Ampex, p. 81 (p. 79 for the first correctors) |
| Whose beat a studio corrector keeps | "always derived from the studio's synchronizing generator" | Ampex, p. 81 |
| Store of a studio corrector | "from one horizontal line time to several lines" | Ampex, p. 81 |
| One studio corrector | stores 32 lines; corrects over a window of 28 | Ampex TBC-6 service manual (PAL edition), p. 24; pp. 17 and 21 |
| An earlier one | plus or minus half a line | *AVR-2 Timebase Corrector: a detailed look*, p. 3 |
| At the end of its range, a store of lines | repeats lines, or deletes them (described for a tape wound slowly or quickly with the picture on) | TBC-6 manual, p. 51, p. 53 and p. 60 |
| Correcting the timing along a line, not only at its start | needs the next line's error in advance, "which can be performed with some type of video delay of at least one horizontal line" | Ampex, p. 83 |
| A synchronizer | "a time-base corrector having a correction range of one field or one frame" | Ampex, p. 92 |
| It cannot steer its source | "it cannot be assumed that the synchronizer has any influence over the average timing of the input video" | Ampex, p. 92 |
| Sources it is for | machines that are not steered, pictures arriving by microwave link and by satellite | Ampex, p. 92 |
| A source that runs fast; one that runs slow | a field or frame "is not output at all"; "it becomes necessary to repeat the field or frame just stored" | Ampex, p. 92 |
| Can the hitch be seen | "sometimes visible, depending on the picture content" | Ampex, p. 92 |
| With no signal at all | "will present the last good frame stored within it" | Ampex, p. 93 |
| One picture lasts | 33.3667 thousandths of a second: a thirtieth | SMPTE 170M-2004, Table 3, p. 13 |
| Software: find every pulse, give every line a start, refine it on the color burst, redraw onto a grid, one field at a time | | the reference index's summary of vhs-decode and ld-decode (`decode_projects`), section 2 |
| The grid | 910 points to a line, 263 lines to a field (NTSC) | same, sections 1 and 2 |
| A line whose pulse cannot be found | "the line keeps the estimated location", worked out from its neighbors | same, section 2 |
| "Line", "2D", "3D" and "adaptive" name color separators, not time base correctors | | same, "Vocabulary verdict" |

"A sixtieth of one line" is arithmetic on the second and third rows: one
millionth of a second out of 63.556.

Two of these machines are from PAL-country documents (the TBC-6 manual is the
PAL edition, with 625-line figures; the AVR-2 handout does not depend on the
standard). Their store sizes are given here as examples of scale.

(The engineers' words, once each: the store is a *buffer* or a *memory*; the
grid's points are *samples*; and the tape's small quick timing errors are
*jitter*.)

The project's reference index (see `docs/reference_index.md`) has the page
text behind each of these.

## Make it yourself

```bash
./venv/bin/python viz/tbc_kinds.py --help
./venv/bin/python viz/tbc_kinds.py --quality draft        # a quick look at the whole video
./venv/bin/python viz/tbc_kinds.py --jobs 2               # the full 1080p video
./venv/bin/python viz/tbc_kinds.py --act 3 --drift 0.1 --quality medium   # a tape that loses time half as fast
./venv/bin/python viz/tbc_kinds.py --pace 1 --quality medium    # a brisker cut, to compare
./venv/bin/python viz/tbc_kinds.py --act capstone --frames 12   # the store of pictures alone, for looping
```

`--drift` sets how slow the tape runs, `--store` how many lines the small
store holds and `--wobble` how big the everyday wobble is. `--hz` sets how
fast the toy runs and `--pace` how long each sentence stays up. The design
and storyboard are in
[`viz/tbc_kinds_project_plan.md`](../../viz/tbc_kinds_project_plan.md), and
the narration is in [`script.md`](script.md).
