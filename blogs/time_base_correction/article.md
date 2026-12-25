# The time base corrector (TBC)

*Analog video from the ground up, part 3.*

[Part 1](../simple_cvbs_signals/article.md) showed that a television decides
*where* to paint each piece of the picture purely from *when* it arrives.
[Part 2](../helical_scan_timing/article.md) showed why a videotape cannot
deliver its lines exactly on time: the drum, the tape and the stretch of the
tape all nudge each line a little early or a little late. Put the two
together and a tape's picture wobbles.

The machine that cures the wobble is called a *time base corrector*, and it
is the subject this whole series has been heading for. It sounds as if it
ought to be complicated. The idea at its heart fits in one sentence:

> No machine can hurry a line that is late. But any line can be made to wait.

This post walks through the video at the top of this page. As before, no
electronics background is needed, and as before everything is slowed down and
exaggerated: the same toy television with a 9-line picture, half a line
arriving each second, and timing errors that swing far more from one line to
the next than a healthy recorder's.

The page then goes a step further than the video. [Time base correctors in detail](#time-base-correctors-in-detail)
says how a real corrector knows when to write and when to read, how much
real stores hold, how an error inside a line and a gap in the signal are
dealt with, and what a corrector leaves alone. {{page eval-tbc-on}} measures
that last point on real devices.

## Overview: one tape, with and without a corrector

![The picture off the tape: the post is bent](media/stills/time_base_corrector_hook/01_wobbling.png)

Here is where part 2 ended: a white post on a gray background, played back
from a tape. The post should be straight. It is bent, and the bend rolls
through the picture.

![The same signal sent through a corrector: the post is straight](media/stills/time_base_corrector_hook/02_steady.png)

Send the very same signal through a time base corrector on its way to the
television, and the picture holds still. Nothing was done to the tape or to
the television.

![Two televisions fed from the same tape: through a corrector the post is straight, without one it is bent](media/stills/time_base_corrector_hook/03_make_every_line_wait.png)

Here are the two side by side, fed from the same tape at the same moment.
The rest of this post is about what is inside the device that makes the
difference.

## The fault: lines that arrive early or late

![The television painting lines that arrive early and late](media/stills/time_base_corrector_act1/03_bent.png)

Slowed down, the trouble is plain. The television sweeps its dot across the
screen to a steady beat of its own, one sweep per line, and paints whatever
is arriving at that moment. A line that comes off the tape a little late
gets painted a little too far to the right. A line that comes early lands too
far to the left. The chart on the left keeps one mark for each row: left of
the center line for early, right of it for late.

To straighten the post, every line would have to arrive exactly on the beat.

There are only two ways to move a line in time. You could make a late line
come sooner, but that is impossible: it is still on the tape, and has not
been read yet. Or you could make a line come *later*, and that is easy. All
you have to do is hold on to it for a while.[@gvg p.11]

So that is the plan. Hold *every* line back a little, and then let each one
go exactly on the beat.

## The principle: store every line and send it on a steady beat

![The signal off the tape, with each line's sync pulse early or late](media/stills/time_base_corrector_act2/01_off_the_tape.png)

Here is the signal as it comes off the tape, three lines at a time. The
amber trace is the real thing. The faint trace behind it is the same signal
exactly on time. Look at the sync pulses, the deep dips that start each line
(part 1): the amber ones never quite sit on the faint ones.

![Each line goes into a store when its sync pulse arrives](media/stills/time_base_corrector_act2/02_into_the_store.png)

The corrector watches for each sync pulse. When one arrives, it knows a new
line has begun, and it starts putting that line away in a *store*. The strip
under the plot shows it: an amber dot where each line arrives, and a gray bar
that grows for as long as the line is kept waiting.

![Each line leaves the store on a steady beat](media/stills/time_base_corrector_act2/03_out_on_the_beat.png)

The corrector also has a steady beat of its own, marked by the triangles.
On each beat it lets one line out. Every bar ends at a green dot directly
above a beat, and the green signal at the bottom, the one sent on to the
television, has every sync pulse sitting on a triangle.

![Bars of different lengths, all ending on a beat](media/stills/time_base_corrector_act2/04_early_waits_longer.png)

Look at the bars. They are not the same length. A line that came early has
to wait longer for its beat. A line that came late waits less. The waiting
soaks up the difference, and that is the whole trick.[@avr2 p.3]

![The corrected signal: the same shape, a moment later, on the beat](media/stills/time_base_corrector_act2/05_the_same_signal.png)

What comes out is the same signal, a moment later, with every line on the
beat. A television fed with it paints every row in its place:

![A small television fed from the corrector shows a straight post](media/stills/time_base_corrector_act2/06_in_place.png)

## The limit of a store: its correction range

![A gauge shows how much is waiting in the store](media/stills/time_base_corrector_act3/02_half_full.png)

How much is waiting in the store at any moment? The gauge under the small
television shows it. Notice where the marker sits: in the middle. The
corrector deliberately keeps its store about *half full*. That gives it room
to take in lines that turn up early, and a reserve to pay out when lines
turn up late.[@ampex1986 p.81]

The reserve is only so big. The toy's store holds one line, so half full
means half a line in hand. Now watch what happens when the tape falls
further behind than that.

![The store has run dry and the corrected signal is off the beat](media/stills/time_base_corrector_act3/03_run_dry.png)

The amber signal slides later and later. The bars shrink, the marker sinks,
and then the store is empty. There is nothing left to pay out. Each line now
has to leave the moment it arrives, which is late, and the green sync pulses
slip off their triangles.

![The store is filling again; on the small television the rows painted meanwhile are out of place](media/stills/time_base_corrector_act3/04_filling_again.png)

The television shows what that cost. The rows that were painted while the
store was dry landed too far to the right, and the post has a kink in it.

![The tape has caught up, the store is half full and the post is straight](media/stills/time_base_corrector_act3/05_filled_again.png)

As the tape catches up, the store fills again and the lines are back on the
beat. So a store of one line, kept half full, can make up for half a line
either way, and no more.

## A larger store and what it costs

![A store three times the size, with longer bars](media/stills/time_base_corrector_act4/02_waits_longer.png)

The cure is obvious: a bigger store. This one has room for three lines, so
half full is a line and a half. The price is that every line now waits
longer, a line and a half on average, before it is sent on. The picture
reaches the television a little later. Nobody watching can tell.

![The same slip: the bigger store drains but does not run dry](media/stills/time_base_corrector_act4/03_rides_it_out.png)

Here is exactly the same slip as before. The store drains, the marker sinks,
but it never reaches empty. Every line still leaves on the beat, and the
post never moves.

The bigger the store, the bigger the slip a corrector can make up for. That
one sentence is most of what separates one kind of time base corrector from
another.

![A table of stores: the toy's, a studio corrector's, a frame synchronizer's](media/stills/time_base_corrector_act4/05_the_real_numbers.png)

Real ones come in every size. The first electronic correctors, before
digital memory, could shift a line by about a millionth of a second, a tiny
fraction of a line.[@ampex1986 p.79; @ampex1986 p.112] Digital correctors
start at about one line of store, covering half a line either way like the
toy's small one.[@ampex1986 p.81; @avr2 p.3] A studio corrector of 1985
stored 32 lines and could make up for 28 in all.[@tbc6 p.24; @tbc6 p.21] A
*frame synchronizer* stores a whole picture, and can make up for a whole
picture's worth of lateness.[@ampex1986 p.92]

## Dropouts: patching a gap in the signal

![A stretch of the signal off the tape has turned to noise](media/stills/time_base_corrector_act5/01_a_gap.png)

So far the tape has delivered everything it recorded, only at the wrong
moment. A tape can also lose a piece of the signal outright. A scratch, a
speck of dust or a worn patch passes under the head, and for a moment there
is nothing to read. Engineers call that a *dropout*.[@ampex1986 p.83; @backman p.3]
Here one wipes out the same part of a line, once in every three lines.

![The gap leaves the store on the beat; on the small television two rows have a hole where the post should be](media/stills/time_base_corrector_act5/02_a_hole.png)

The store does not care what it is storing. The gap goes in, waits its turn
and leaves exactly on the beat, and it is still a gap. On the small
television two rows have a black hole where the post should be.

![The corrected signal with the gap filled in; a soft green band marks the patch](media/stills/time_base_corrector_act5/03_patched.png)

The cure uses something the corrector is already good at: keeping lines for
later. Besides the lines waiting their turn, it keeps a copy of the line it
sent last. When a gap comes along, it fills that stretch with the same
stretch of the line before.[@ampex1986 p.84] The soft green band marks the
patch.

![The small television's post is whole again](media/stills/time_base_corrector_act5/04_hardly_shows.png)

This works because of what pictures are like. A line and the line above it
are nearly always almost the same, so a piece borrowed from next door is a
very good guess.[@ampex1986 p.84] The post is whole again.

![A scratch across a sync pulse: the corrector sends a fresh one, on its beat](media/stills/time_base_corrector_act5/05_fresh_sync.png)

A gap can also land on a sync pulse, the very thing the corrector times each
line by, or on the colorburst after it. That turns out to be the easy case.
A corrector does not pass the tape's sync pulses on at all. It makes fresh
ones, on its own beat, for every line it sends.[@tek-ntsc p.25; @tbc6 p.23]
When a pulse goes missing off the tape, all it has to do is assume that line
arrived about when its neighbors say it should have.[@src-vhsdecode-sync]

## The result: a steady picture

![Back at the television: the post is bent](media/stills/time_base_corrector_act6/01_bent.png)

Back to the big television of part 2, fed straight from the tape. The post
is bent.

![Fed through the corrector, each new row is painted in place](media/stills/time_base_corrector_act6/02_row_by_row.png)

Now the signal goes through the corrector first. From the top of the
picture down, each row is repainted with the post where it belongs, and on
the chart each row's mark snaps to the center line: neither early nor late.

![Every row in place: the post is straight](media/stills/time_base_corrector_act6/03_in_place.png)

![At full speed the picture is steady](media/stills/time_base_corrector_act6/04_steady.png)

Speed everything back up to a real television's pace, 15,734 lines a
second,[@smpte170m p.8] and the picture is steady.

![Two televisions: through the corrector the post is straight; straight from the tape it still wobbles](media/stills/time_base_corrector_act6/05_side_by_side.png)

Beside it is the same tape played with no corrector. Its post still wobbles.

Notice how little the corrector did to get there. It did not sharpen
anything or brighten anything. It changed *when* each line arrives, and that
is what the name means: the "time base" is the beat the lines are supposed
to keep, and the box corrects it.

## Limits of time base correction

A corrector cannot make a poor picture good. Noise in the picture stays noise, and a
blurred picture stays blurred: one maker's specification says outright that
the noise of the recorder-plus-corrector "is determined primarily by" the
recorder.[@tbc6 p.21]

Its patches are guesses. A patch is a copy of a neighboring line, not the
piece that was lost. Where the picture is full of fine detail, or the damage
runs on for many lines, the patch can be seen.[@ampex1986 p.85; @backman p.6]

And it can only make up for as much lateness as its store allows. That is
why the size of the store matters so much, and why there are so many kinds
of corrector ([appendix A](../tbc_kinds/article.md) takes them in turn).

## Time base correctors in detail

This part says how real machines carry out the video's idea, and with what
numbers. Two of its examples are Ampex correctors in their versions for
Europe's PAL system, the one inside the AVR-2 recorder and the
TBC-6.[@avr2 p.2; @tbc6 p.17] Their figures are marked PAL.

### Write clock and read clock

A digital corrector measures the signal many times along each line and
stores the measurements as numbers (engineers call this
**sampling**).[@tbc6 p.18] It has two clocks, one for writing the numbers
into the store and one for reading them out: "one is derived from the
time-unstable playback, and the other from a stable
reference".[@ampex1986 p.81]

Color is carried by a small, fast ripple in the signal (the **color
subcarrier**, the subject of [appendix B1](../ntsc_color/article.md)), and a
short sample of it, the colorburst, begins every line.[@gvg p.13] The write
clock follows the tape: it is set right by each colorburst, and it runs at
three or four times the ripple's frequency.[@ampex1986 p.81] In the North
American system the ripple is 3.579545 MHz,[@smpte170m p.7] so four times is
14.318 MHz, or 910 samples to a line: the form the vhs-decode software's
corrected files take.[@vhs-decode-wiki-acronyms; @ld-decode-docs-formats]
The PAL ripple is faster: the AVR-2 samples at three times it, 13.3 MHz, and
the TBC-6 at four times it, 17.7 MHz.[@avr2 p.2; @tbc6 p.23]

The read clock is the same multiple of a steady ripple.[@ampex1986 p.81] In
a studio that comes from the master generator, "so that the output video may
be mixed with other video sources".[@ampex1986 p.81] The reference handed to
a corrector is often **black burst**: sync pulses and colorburst with a
black picture.[@tek-ntsc pp.23-24] A lower-cost corrector may instead take
its steady clock from the tape's own average pace.[@ampex1986 p.81]

### Store size in real machines (the window)

How much lateness a store can make up for is called its **window**, or
correction range.[@tbc6 p.17; @tbc6 p.21] The recorders of part 2 need a big
one: their error builds up over a whole field, so a corrector needs a range
of "tens of microseconds", where a line lasts
63.556 µs.[@ampex1986 p.81; @smpte170m p.9]

The AVR-2's memory (PAL) holds just under two lines and corrects half a line
either way.[@avr2 p.6; @avr2 p.3] The TBC-6 (PAL) holds 32 lines and
corrects over 28.[@tbc6 p.24; @tbc6 p.21] Extra room is what lets a recorder
play in slow or fast motion.[@ampex1986 p.81] At twice normal speed a
professional recorder on the North American system is "slightly more than
five horizontal lines" out by the end of each field, so its corrector needs
at least six lines of memory.[@ampex1986 p.88]

### Velocity error: timing drift within a line

The toy times each line by its start. A real tape's timing also drifts
within a line, because the head's speed over the tape is not quite what it
was during recording: engineers call this **velocity
error**.[@ampex1986 p.83] Sync and burst come once a line, so the error can
be measured only there.[@ampex1986 p.79] With only the start of each line
put right, the color is "correct at the outset of a horizontal scan" and at
its worst at the right-hand edge of the picture.[@ampex1986 p.79] On a
camcorder the same fault makes the right-hand side of the picture
jagged.[@servicing p.53]

The cure is to wait for the next line's measurement, which a store makes
possible, and spread the change evenly along the line in
between.[@ampex1986 p.83] The AVR-2 and the TBC-6 do it by speeding up or
slowing the read clock along the line.[@avr2 p.13; @tbc6 p.23]

### Dropout detection and compensation

A real machine watches the strength of the signal off the tape: the
detector in Ampex's textbook of 1986 trips when it falls by more than 16 dB,
to less than a sixth.[@ampex1986 p.74]

With color, the line above will not do as it stands: in the North American
system its ripple is the other way up.[@ampex1986 p.85] Taking the patch
from two lines up gives the right color but a poorer match, and the textbook
rates that "marginally acceptable".[@ampex1986 p.85] A better design takes
the brightness from the line above and the color from two lines up, because
the eye minds misplaced color far less than misplaced
brightness.[@ampex1986 p.86]

A patch is a repeat, and on a badly damaged tape a cassette recorder's
patching circuit may repeat one piece five to eight times, leaving "a
blurred slice of picture".[@backman pp.4-5]

### What a corrector does not change

A corrector changes when each line arrives. It does not sharpen the picture
or clean up its noise, and all its correcting does for color is steady the
color's timing. What it stores is "read out of memory in the same sequence
as it is written",[@tbc6 p.18] and the noise that comes out is mostly the
recorder's.[@tbc6 p.21] The AVR-2's corrector "does not transcode or decode
the signal",[@avr2 p.2] and telling color from brightness is a separate job
([appendix B2](../comb_filters/article.md)).[@vhs-decode-wiki-technical]

Many correctors also carry knobs for black level, gain, color strength and
hue, set by hand to suit each tape.[@tek-ntsc p.24] Those share the box, and
are no part of correcting the time base.

On a signal that is already steady there is nothing to correct: with no
timing errors the TBC-6's memory is only a delay, and each line is read out
a set number of lines after it was written.[@tbc6 p.24] The signal has still
been turned into numbers and back, and the AVR-2 handout names what that
costs: "quantizing errors", the rounding of each sample to one of 256
levels.[@avr2 p.2; @avr2 p.3] {{page eval-tbc-on}} measures this on real
devices.

## Glossary

The video uses plain words. If you read further you will meet these:

| In the video | The engineers' word |
|---|---|
| lines arriving early or late | time base error; from one line to the next, jitter |
| the store | memory, or buffer |
| how much lateness the store can make up for | the window, or correction range |
| keeping the store half full | centering the memory |
| the steady beat | the reference |
| locking a machine to the studio's beat | genlock |
| the signal that carries the studio's beat | black burst, or color black |
| measuring the signal and keeping numbers | sampling |
| the clock that follows the tape | the tape clock |
| the clock that follows the beat | the read clock |
| the color ripple | the color subcarrier |
| the short piece of ripple that starts each line | the colorburst, or burst |
| an error that changes within a line | velocity error |
| a gap | a dropout |
| patching a gap | dropout compensation; the circuit is a dropout compensator, or DOC |
| a corrector that stores a whole picture | a frame synchronizer |

## Simplifications in the video

- **The errors are sudden.** The toy's lines are up to an eighth of a line
  early or late, and the slip is four fifths of a line, in a picture of only
  9 lines. A real tape's error is not small, but it builds up gradually: on
  the kind of recorder in part 2 it accumulates over a whole field of 262½
  lines to tens of microseconds, where one line lasts
  63.556 µs.[@ampex1986 p.81; @smpte170m pp.8-9] Spread over that many
  lines, the change from one line to the next is far smaller than the toy's.
  The toy's errors are drawn that way so that they can be seen.
- **Far fewer lines, far slower.** 9 lines to a picture and half a line a
  second, against 525 lines and 15,734 lines a second.[@smpte170m p.8]
- **What happens when the store runs dry is tidied up.** In the toy, the
  lateness simply gets through for a moment. A real corrector must still send
  *something* on every beat, so at the end of its range it repeats or skips
  whole lines, and a frame synchronizer drops or repeats a whole field or
  frame.[@tbc6 p.51; @tbc6 p.53; @ampex1986 p.92]
  The idea is the same: past its range, a corrector cannot hide the error.
- **The store is a black box.** A real digital corrector measures the signal
  many times along each line, keeps the measurements as numbers in memory,
  and turns them back into a signal on the way out. It also times each line
  more finely than by its sync pulse alone, using the colorburst (the short
  band after each sync pulse, from part 1).[@tbc6 p.18; @ampex1986 p.81] None
  of that changes the idea.
- **The gaps are huge, and far too regular.** The toy loses a quarter of a
  line in every third line, so that there is always one to look at. Real
  dropouts "might occur once every few seconds and last for a small fraction
  of a scan line".[@ampex1986 p.83]
- **The toy's patch is perfect.** Every line of the toy's picture is the
  same, so the line before is exactly right. In a real picture it is only
  nearly right.
- **How a gap is noticed is skipped.** The playback circuits see the signal
  off the tape fade, and flag that stretch as missing.[@ampex1986 p.74]
- **With color, the line before will not do as it stands,** because of the
  way color is carried. The patch comes from two lines away, or takes only
  its color from there and its brightness from the line
  before.[@ampex1986 pp.85-86] The reason belongs to the appendix on color.
- **Patching is drawn as part of the corrector.** The circuit that does it is
  called a *dropout compensator*. Many correctors have one built in, as the
  studio corrector of 1985 above does; in other machines it is a separate
  part.[@ampex1986 p.86; @tbc6 p.27; @backman p.6]
- **The store only ever runs dry.** It can also overflow, if lines come too
  *early* for too long.[@ampex1986 p.92; @tbc6 p.60] The toy shows one
  direction; the other is its mirror image.
- **The corrector's own beat comes from nowhere.** A real one takes it from
  a steady reference, such as the studio's master timing
  signal.[@ampex1986 p.81]
- **In the last scene the corrector's delay is left out.** The corrected
  picture really arrives a line or so later than the uncorrected one. The
  scene swaps one for the other on the spot so that the two can be compared.
- **The tape machine is not told anything.** With a real corrector the tape
  machine's own timing is adjusted so that the store stays half
  full.[@ampex1986 p.81] The toy's tape simply starts out the right amount
  ahead.
- **Sound and color are skipped,** as in parts 1 and 2. Color makes timing
  far more demanding,[@ampex1986 pp.78-79] and is the subject of an appendix.

## Reference values

| Quantity | Value | Source |
|---|---|---|
| What a corrector does | the signal is "written into the memories at a rate containing the timebase error, but read out of them at a stable reference rate" | [@avr2 p.3] |
| Its two clocks | "one is derived from the time-unstable playback, and the other from a stable reference" | [@ampex1986 p.81] |
| How often it samples | at three or four times the color subcarrier; each sample is an 8-bit number | [@ampex1986 p.81] |
| The color subcarrier in North America | 3.579545 MHz; four times it is 14.31818 MHz, or 910 samples to a line | [@smpte170m p.7; @vhs-decode-wiki-acronyms; @ld-decode-docs-formats] |
| Two PAL correctors' sampling | the AVR-2's: three times the subcarrier, 13.3 MHz; the TBC-6: four times, 17.7 MHz | [@avr2 p.2; @tbc6 p.18; @tbc6 p.23] |
| What the steady clock is locked to | in a studio, "the studio's synchronizing generator, so that the output video may be mixed with other video sources"; in lower-cost correctors, the playback signal itself, averaged | [@ampex1986 p.81] |
| Why a studio needs that | sources out of step "roll, jump, tear, and/or have incorrect colors" when combined; its recorders have "time base correctors that lock to the color black reference" | [@gvg p.11; @gvg p.15] |
| Black burst | "a composite signal with a horizontal sync pulse and a small packet of 3.58 MHz color subcarrier", its picture black; it goes to the corrector, not to the recorder | [@tek-ntsc pp.23-24] |
| No line can be hurried | "Advance or negative time delay does not exist." | [@gvg p.11] |
| The store is kept half full | "the average delay through the TBC is half the total available, maximizing the correction range" | [@ampex1986 p.81] |
| How big a store | "from one horizontal line time to several lines" | [@ampex1986 p.81] |
| What part 2's recorders need | a "correction range of tens of microseconds", where a line lasts 63.556 µs; a long digital delay "involved only additional memory" | [@ampex1986 p.81; @smpte170m p.9] |
| One digital corrector's range | the AVR-2's (PAL): plus or minus half a line, from a memory of just under 2 lines | [@avr2 p.3; @avr2 p.6] |
| A studio corrector of 1985 | the TBC-6 (PAL): stores 32 lines; corrects over a 28-line window | [@tbc6 p.24; @tbc6 p.17; @tbc6 p.21] |
| Room for double speed | the error over a field is "slightly more than five horizontal lines", so the memory needs at least six lines (a professional recorder on the North American system) | [@ampex1986 p.88] |
| A frame synchronizer | stores a picture; past its range it drops or repeats one field or one frame; with no signal coming in it shows the last good frame | [@ampex1986 pp.92-93] |
| Before digital memory | an adjustable delay with a range of 2.5 to 3.5 millionths of a second; elsewhere "only one microsecond correction range" | [@ampex1986 p.79; @ampex1986 p.112] |
| Timing by the sync pulse, then by the burst | analog correctors: to less than 30 ns by the sync pulse, "adequate for monochrome, but not for color"; to about 4 ns by the burst | [@ampex1986 p.79] |
| When digital correction arrived | 1973; until then the timing of part 2's kind of recorder kept it almost entirely off the air | [@ampex1986 p.66] |
| An error inside the line | with only the line starts corrected, color "became progressively worse as the line proceeded"; "a progressive chroma phase shift throughout each horizontal line" | [@ampex1986 p.79; @ampex1986 p.83] |
| Its cure | the line-by-line measurements are joined by "linear interpolation", which needs "video delay of at least one horizontal line"; the AVR-2 and the TBC-6 vary the read clock | [@ampex1986 p.83; @avr2 p.13; @tbc6 p.23] |
| The same error on a camcorder | changes in the drum's speed alter a line's length, "making the right-hand side of the picture jagged" | [@servicing p.53] |
| Noise is not corrected | "VTR-TBC system signal-to-noise ratio is determined primarily by VTR performance" | [@tbc6 p.21] |
| The store hands back what it was given | "Stored data is subsequently read out of memory in the same sequence as it is written." | [@tbc6 p.18] |
| Color is not decoded | "the timebase corrector does not transcode or decode the signal" (the AVR-2's); in the vhs-decode software the color decoder is a separate, later step | [@avr2 p.2; @vhs-decode-wiki-technical] |
| The knobs on a corrector | "Setup (or black level), video gain, chrominance gain, and hue are commonly used adjustments on TBCs" | [@tek-ntsc p.24] |
| What sampling costs | "apart from quantizing errors, inherent in the A-D and D-A process, no other losses in quality are suffered"; 8 bits give 256 levels | [@avr2 p.2; @avr2 p.3] |
| With a steady tape | the TBC-6's memory "acts as a buffer": each line is read out a set number of lines after it is written | [@tbc6 p.24] |
| How a gap is noticed | a drop in the strength of the signal off the tape "greater than 16 dB"; in the AVR-2 (PAL), a loss of 20 dB | [@ampex1986 p.74; @avr2 p.5] |
| Missing pieces are patched | the parts of the signal with dropouts "are first detected, then replaced with a video signal which is dropout-free" | [@ampex1986 p.83] |
| The patch comes from the line before | "a section of the previous line can be substituted for the section of the line affected by the dropout"; "the substitution is nearly invisible"; "the most common form of dropout compensation in use today" | [@ampex1986 p.84] |
| A gap longer than a line | the patching circuit always holds "the most recent video that contains no dropouts even if it is from many lines previous" | [@ampex1986 p.84] |
| How common gaps are | "once every few seconds", lasting "a small fraction of a scan line" | [@ampex1986 p.83] |
| With color, from two lines away | the TBC-6 "also provides dropout replacement from two lines away"; the vhs-decode tools copy from two lines away in the North American system | [@tbc6 p.17; @src-ld-dropout-correct] |
| With color, a better patch | two lines away alone is "marginally acceptable"; better is "luminance from the previous line and chroma from two lines earlier" | [@ampex1986 pp.85-86] |
| A patch repeated | on a badly damaged tape, the same piece "5 to 8 times", leaving "a blurred slice of picture" (cassette recorders; the paper's examples are on the 625-line system) | [@backman pp.4-5] |
| The sync pulses sent on are fresh ones | "the TBC always replaces the sync and burst of the recorded signal" | [@tek-ntsc p.25] |
| A line whose sync pulse is missing | it "keeps the estimated location" worked out from the lines around it (a software corrector) | [@src-vhsdecode-sync] |
| Past its range a corrector repeats or drops lines | lines are repeated when the store runs out; "it is often necessary to delete video lines" | [@tbc6 p.51; @tbc6 p.53; @tbc6 p.60] |
| Line rate | 15,734.26 lines per second | [@smpte170m pp.7-8] |

The AVR-2 handout and the TBC-6 manual both describe machines for the
625-line PAL system used in Europe. Their figures are given here as examples
of size and of method, not as figures for North American machines. The TBC-6
manual gives the window as 28 lines in its specification and its overview
(pp. 21 and 17) and as 14 lines in one later passage (p. 24); the
specification's figure is the one used here.

14.31818 MHz is 4 times 3.579545 MHz, and 910 is 4 times the 227½ ripples
of one line.[@smpte170m p.8] A fall of 16 dB in strength is a fall to less
than a sixth, and 20 dB is a fall to a tenth. The software projects' pages
were read on 22 December 2026.

## Rendering the video

```bash
./venv/bin/python viz/time_base_corrector.py --help
./venv/bin/python viz/time_base_corrector.py --quality draft        # a quick look at the whole video
./venv/bin/python viz/time_base_corrector.py --jobs 3               # the full 1080p video
./venv/bin/python viz/time_base_corrector.py --act 3 --slip 0.7 --quality medium     # a smaller slip
./venv/bin/python viz/time_base_corrector.py --act 4 --bigger 4 --slip 1.2 --quality medium   # a bigger store, a bigger slip
./venv/bin/python viz/time_base_corrector.py --act 5 --quality medium               # patching a gap, on its own
./venv/bin/python viz/time_base_corrector.py --pace 1 --quality medium    # a brisker cut, to compare
./venv/bin/python viz/time_base_corrector.py --act capstone --frames 4    # the corrector alone, for looping
```

`--store` and `--bigger` set the size of the two stores in lines, `--slip`
how far the tape falls behind, and `--wobble` how early or late a line may
ordinarily be. The slip has to be more than the small store can make up for
and less than the bigger one can, or the script says so and stops. `--hz`
sets how fast the toy runs and `--pace` how long each sentence stays up. The
design and storyboard are in
[`viz/time_base_corrector_project_plan.md`](../../viz/time_base_corrector_project_plan.md),
and the narration is in [`script.md`](script.md).
