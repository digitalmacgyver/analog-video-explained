# Kinds of time base corrector (TBC)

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

The video at the top of this page shows all three. By the end you will know
what each kind stores, what it can keep in step, and what it gives up to do
so. No electronics background is needed, but it leans on part 3, so read
that first.

The page then goes a step further than the video.
[Real correctors in detail](#real-correctors-in-detail) gives the size of the store in real machines
of each kind, says what else a real frame synchronizer has to do and what
the small corrector inside a recorder or a chip does, follows the software
through its steps, and sorts out the names: "line" and "frame" on one side,
"2D" and "3D" on the other.
{{page eval-tbc-on "A page of measurements"}} shows what switching a real
corrector on does to a signal that needs no correcting.

The toy is the one from parts 1 to 3: a 9-line picture of a white post on
gray, slowed until half a line goes by each second. The faults are made
enormous so that you can see them.

## The limit of a small store: a source that drifts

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
any size, is used up in the end. Ampex's handbook on videotape recording
says the same of the real thing. With a constant error in speed, the error
in timing is "forever increasing, requiring an infinite time window" in the
corrector.[@ampex1986 p.88]

![Every line later than the last: the picture slides sideways](media/stills/tbc_kinds_act1/03_sliding.png)

With the store dry, the corrector can only pass lines on as they arrive, each
one later than the last. On the screen the post slides sideways from row to
row.

## Method 1: steering the tape machine

![The machine is given the beat and runs fast to catch up](media/stills/tbc_kinds_act2/02_catching_up.png)

The first way out is not to let the tape lose time at all. Give the tape
machine the corrector's beat, and make the machine keep time to
it.[@ampex1986 p.81; @ampex1986 p.112]

In the animation the machine is slow and the store is dry. Then it is
steered. It runs fast until it has made up all the time it lost, and the
store fills again.

![Back in step, the store half full](media/stills/tbc_kinds_act2/03_in_step.png)

It ends in step with the beat, with the store half full, which is just where
part 3 kept it.

![The wobble is still there, and the store soaks it up](media/stills/tbc_kinds_act2/04_soaks_up_the_wobble.png)

The tape's everyday wobble has not gone away. No machine can be steered
finely enough to remove that, because it changes too
quickly.[@ampex1986 p.78] But a wobble only swings to and fro. It never adds
up. So a small store is enough for it: a few lines, and often
less.[@ampex1986 p.81; @avr2 p.3]

This pair, a machine that takes its beat from outside and a corrector with a
store of a few lines, is the **studio time base corrector**. The beat does
not really belong to the corrector: a studio has one beat for everything in
the building, and the corrector and the machine are both given
it.[@ampex1986 p.81; @gvg p.11]

(Two words you will meet elsewhere: the part of a tape machine that holds its
speed is called a *servo*, and making one piece of equipment keep another's
beat is called *genlock*.)[@ampex1986 p.78; @tek-ntsc p.23]

It only works if the machine takes orders.

## Method 2: storing a whole picture

Plenty of sources take no orders. A tape machine that was never built to be
steered is one. A picture arriving from a satellite, or over a radio link
from somewhere else, is another. Nobody in the studio can steer those. They
run at their own speed, which is never exactly anyone
else's.[@ampex1986 p.92]

![Pictures off the tape above, pictures sent on below](media/stills/tbc_kinds_act3/02_sent_on_the_beat.png)

For those there is a corrector with a much bigger store: room for a whole
picture.[@ampex1986 p.92] The animation is sped up here, so that a whole
picture goes by in the time one line took before. The top strip shows
pictures coming off the tape, numbered. The bottom strip shows pictures
being sent on, at the corrector's own steady beat. While the tape keeps
time, each picture goes out one picture after it came in.

![The tape runs slow and the store drains](media/stills/tbc_kinds_act3/03_draining.png)

Now the tape runs slow. Pictures arrive more slowly than they leave (the
blocks in the top strip are wider than those in the bottom one), and the
store drains, just as the small one did.

![With nothing new ready, picture 13 is sent a second time](media/stills/tbc_kinds_act3/04_sent_twice.png)

The difference is what happens at the bottom. When the store is about to run
dry, there is no new picture ready to send. So the corrector sends the last
whole picture a second time.[@ampex1986 p.92] While it does, a whole new
picture's worth of signal arrives, and the store is full again.

The cost is one picture shown twice. A television picture lasts a thirtieth
of a second,[@smpte170m p.13] so the hitch is a thirtieth of a second long,
and then everything carries on. If something in the picture is moving
steadily, a sharp eye can sometimes catch it.[@ampex1986 p.92]

![A fast source: picture 27 is left out](media/stills/tbc_kinds_act3/06_left_out.png)

A source that runs fast does the opposite. The store fills, and when it is
about to overflow, one picture is left out.[@ampex1986 p.92]

Either way, every line still leaves exactly on the beat. Nothing is ever sent
half-finished. The only thing given up is, now and then, one whole picture.

![The signal has stopped: the last good picture is sent again and again](media/stills/tbc_kinds_act3/07_last_good_picture.png)

A store that holds a whole picture can do one more thing. Part 3's corrector
patched a short gap in the signal with the same part of the line before it.
This one can do that with whole pictures: if the signal stops altogether, it
keeps sending the last good picture it has, until the signal comes
back.[@ampex1986 p.93]

This is the **frame synchronizer**. ("Frame" is the engineer's word for one
whole picture.) It keeps any source on the beat, whatever that source
does.[@ampex1986 p.92] What else a real one has to do is under
[Frame synchronizer and time base corrector: the difference](#frame-synchronizer-and-time-base-corrector-the-difference).

## Method 3: correcting a recording afterward

Both of those correctors work while the tape plays, with a television waiting
for every line. The third way out is to not do that.

![The signal being recorded as it comes](media/stills/tbc_kinds_act4/01_the_recording.png)

Play the tape, and correct nothing yet. Just record the signal as it comes
off the tape, wobble and all, into a computer.

![A program finding the sync pulses in the recording](media/stills/tbc_kinds_act4/02_every_sync_pulse.png)

Later, a program goes through the recording and finds every sync pulse in
it.[@vhs-decode-wiki-technical] Part 3's corrector dealt with each pulse as
it arrived. The program has them all at once, the later ones as well as the
earlier ones, because the whole recording is there.

![Each line redrawn between two marks of an even grid](media/stills/tbc_kinds_act4/03_onto_the_grid.png)

Then it redraws the signal. It lays out an evenly spaced grid, one mark for
the start of each line, and redraws each line between two
marks.[@src-lddecode-core]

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
LaserDisc, which it grew out
of.[@vhs-decode-readme; @ld-decode-readme; @src-lddecode-core] Their
steps are set out under
[Software correction: what is measured and redrawn](#software-correction-what-is-measured-and-redrawn).

## Comparison of the kinds of corrector

Every one of these is part 3's idea: a store, and a steady beat. They differ
in how much they store, and in whether the machine can be steered. Set out
in order of the size of the store, they make a ladder with four rungs.

![The ladder: four kinds of corrector, smallest store first](media/stills/tbc_kinds_act5/06_rung_4.png)

| | It stores | It keeps time to | Past its range |
|---|---|---|---|
| **Adjustable delay** (the first correctors) | a sliver of a line: a millionth of a second | the studio's beat; the machine is steered | the rest gets through |
| **Studio corrector** (with a steered machine) | 1 to 32 lines | the studio's beat; the machine is steered | lines are sent twice or left out |
| **Frame synchronizer** (for any source) | a whole picture | the studio's beat; the source runs free | a picture is sent twice or left out |
| **Software** (on a recording, later) | the whole recording | its own even grid, 910 points to a line | a lost pulse is placed by its neighbors |

The first rung is not in the animation. The earliest correctors could hold a
line back by only about a millionth of a second, which is a sixtieth of one
line. They relied completely on the machine being steered very
well.[@ampex1986 p.112] The real machines behind each rung are under
[Store sizes in real machines](#store-sizes-in-real-machines).

One more thing. In descriptions of video equipment you will meet the words
"2D", "3D" and "adaptive". They are not rungs of this ladder. They sort the
ways of separating the color in a signal from its brightness, which is a
different job, done after the timing has been put
right.[@vhs-decode-wiki; @vhs-decode-wiki-technical] That is the subject of
[Appendix B2](../comb_filters/article.md). The words "line" and "frame" are
used of both jobs, which is where the muddle starts:
[Terminology: line, frame, 2D and 3D](#terminology-line-frame-2d-and-3d)
sorts them out.

## Real correctors in detail

This part puts real machines on each rung and sorts out the names they are
sold under.

### Store sizes in real machines

The first electronic correctors were an adjustable delay with a range of 2.5
to 3.5 µs (millionths of a second): "only one microsecond" of
correction.[@ampex1986 p.79; @ampex1986 p.112] One line lasts
63.556 µs.[@smpte170m p.9]

Recorders with a spinning drum, as in
[part 2](../helical_scan_timing/article.md), needed "a correction range of
tens of microseconds".[@ampex1986 p.81] That became practical in 1973, when
the store became digital memory.[@ampex1986 p.66; @ampex1986 p.81]

The Ampex AVR-2's corrector could move a line by "plus or minus half a line
period", in a memory of "just under 2 horizontal
lines".[@avr2 p.3; @avr2 p.6] The Ampex TBC-6 of 1985 stores 32 lines and
gives its range as "28 horizontal lines".[@tbc6 p.24; @tbc6 p.21] Both
documents describe PAL versions.

A long store is for slow motion and fast play. At twice normal speed, an
NTSC studio recorder builds up "slightly more than five horizontal lines" of
error in each **field** (one of a picture's two passes), so its corrector
needs at least six.[@ampex1986 p.81; @ampex1986 p.88]

A synchronizer's range is "one field or one frame", and a frame is 525
lines.[@ampex1986 p.92; @smpte170m p.8]

### Frame synchronizer and time base corrector: the difference

A studio corrector counts on a machine steered until the store sits half
full.[@ampex1986 p.81] A synchronizer counts on nothing: the rate coming in
"may be permanently different from the output rate".[@ampex1986 p.92]

A real one can give up less than the toy does. Dropping or repeating one
field, not a whole frame,
makes the jerk smaller, though the machine must then build a field that
keeps odd and even in turn.[@ampex1986 p.92]

It makes the picture late, so the sound "must also be delayed to avoid
lip-sync errors".[@gvg p.11]

It hitches rarely when both beats are good ones. The studio standard lets a
signal's color subcarrier, the frequency it counts everything else from, be
off by 10 Hz either way in 3,579,545 Hz.[@smpte170m pp.7-8] Two sources at
opposite ends of that allowance drift one picture apart in about 100
minutes. That is arithmetic, not a measurement.

### Correctors built into recorders and chips

Away from a studio there may be no outside beat to keep. A cheaper corrector
makes its own from the tape: "the stable frequency may be derived from the
playback signal", averaged over a long time.[@ampex1986 p.81]

The corrector built into a camcorder or home recorder, in one servicing
textbook, writes the signal into "line memories" and reads it out "in a
stable timing sequence". It puts right where each line starts (**jitter**)
and how long it lasts (**velocity error**).[@servicing p.53]

A **video decoder**, the chip that turns an analog signal into numbers in a
television or a capture device, can do a similar job. Texas Instruments lists
"Line-Based Time Base Correction (TBC)" among one chip's
features.[@ti-tvp5160] Analog Devices says how its chips do it: they
measure the signal 54 million times a second (each measurement is a
**sample**), then work out new ones (**resampling**) so that "a fixed number
of samples per line is consistently output".[@an850 p.6]

The lines do not leave on a fixed beat. The output rate follows the incoming
signal, within 5 percent either way, and only the quick wobble is smoothed
out.[@an850 p.6] {{page eval-tbc-on "The measurements"}} show what a real
device's corrector does to a signal that needs none.

### Software correction: what is measured and redrawn

vhs-decode and ld-decode work through one field at a time, in five
steps.[@src-lddecode-core; @src-lddecode-field-upstream]

1. **Find the pulses:** wherever the signal dips below a level half-way down
   a sync pulse.[@vhs-decode-wiki-technical]
2. **Give every line a start.** Each is expected one average line length
   after the one before, and takes the nearest real pulse. With none near,
   "the line keeps the estimated location".[@src-vhsdecode-sync]
3. **Refine it on the pulse's edge.** vhs-decode prefers the trailing edge:
   the leading one "tends to be more affected by
   overshoot".[@vhs-decode-wiki-technical]
4. **Refine it on the color burst,** a short piece of the color reference at
   the start of each NTSC line.[@src-lddecode-core; @src-vhsdecode-field]
5. **Redraw.** A smooth curve through "expected vs. actual line locations"
   says where in the recording to read each new sample, worked out from the
   16 samples around that place.[@src-lddecode-core; @src-lddecode-utils]

Every NTSC line comes out 910 samples long.[@ld-decode-docs-formats]

The software is no frame synchronizer. It is "not a frame store": a picture
missing from the tape stays missing.[@vhs-decode-wiki-formats] The most
vhs-decode does is repeat or drop one field, to keep the two kinds of field
in turn.[@src-vhsdecode-main]

### Terminology: line, frame, 2D and 3D

The words that sort correctors say how much is stored. A Texas Instruments
chip has a "Line-Based" corrector, and Ampex gives a synchronizer's range as
"one field or one frame".[@ti-tvp5160; @ampex1986 p.92] The vhs-decode
project sorts them the same way, by line, by frame or by "entire signal",
and puts its own software last.[@vhs-decode-wiki-acronyms]

"2D" and "3D" are names of comb filters, which separate color from
brightness: see [appendix B2](../comb_filters/article.md). The same project
lists "1D/2D/3D" among its "Chroma-Decoders
(Comb-Filter)".[@vhs-decode-wiki] None of the sources behind this page
describes a 2D or a 3D time base corrector.

The two jobs can share a chip. In one VHS recorder the chips "responsible
for the TBC are also part of the three dimensional Y/C separation", the
engineers' name for that job.[@servicing p.52] And comparing lines or
pictures "cannot be used on PAL or NTSC signals unless they are perfectly
stable", so the timing has to be put right first.[@watkinson p.36]

## Glossary

The video uses plain words. If you read further you will meet these:

| In the video | The engineers' word |
|---|---|
| the store | memory, or buffer |
| the steady beat | the reference; in a studio it comes from the synchronizing generator |
| making one machine keep another's beat | genlock |
| the part of a tape machine that holds its speed | a servo |
| the tape's small, quick timing errors | jitter |
| a line that comes off the tape too long or too short | velocity error |
| a whole picture | a frame |
| one of a picture's two passes | a field |
| a corrector that stores a whole picture | a frame synchronizer |
| the grid's points | samples |
| redrawing a line onto the grid | resampling |
| telling color from brightness (a different job) | Y/C separation; a comb filter is one way of doing it |

## Simplifications in the video

The animation is a faithful miniature, but a miniature all the same.

- **The drift is huge.** The toy's tape runs a fifth slow, so one picture in
  five is sent twice. A real source is off by a tiny fraction, and a real
  frame synchronizer goes a long time between one repeated picture and the
  next. The arithmetic for two studio sources is under
  [Frame synchronizer and time base corrector: the difference](#frame-synchronizer-and-time-base-corrector-the-difference).
- **The toy's television cannot follow a drift.** A real set follows a slow,
  steady change of timing by itself,[@ampex1986 p.78] so a tape that is
  merely a little slow would not slide across a real screen like this. The
  trouble is real all the same wherever several pictures have to keep one
  beat, which is everywhere in a studio. The toy's set keeps a rigid beat so
  that the trouble can be seen.
- **A dry store in the toy just passes lines on late.** A real store of a few
  lines can do something tidier at the end of its range: send lines twice, or
  leave lines out. The manual of one such corrector describes exactly that
  for a tape being wound backward or forward with the picture
  on.[@tbc6 p.51; @tbc6 p.53] The ladder says so; the animation does not
  show it.
- **Hardware can stretch and squeeze too.** A studio corrector with a line or
  more in its store has the next sync pulse in hand before it sends a line,
  and real ones use it to put right the timing along the line as well as at
  its start.[@ampex1986 p.83; @tbc6 p.53] Part 3's toy does not, and this
  appendix shows stretching only in software, where it is easiest to see.
- **The steering is too neat.** The toy's machine runs exactly as fast as it
  ran slow, for exactly long enough, and lands in step. A real machine is
  steered gently and all the time, so that the store stays half full on
  average.[@ampex1986 p.81]
- **The store of pictures is simplified.** It has room for a picture and a
  bit, and it works in whole pictures. Real ones may work in fields (the two
  passes that make up a picture in [part 1](../simple_cvbs_signals/article.md)) and repeat or leave out one of
  those.[@ampex1986 p.92]
- **The gauge is tidied after a gap.** When the signal comes back after
  stopping, the store holds old pictures that will never be sent. The gauge
  leaves those out.
- **The picture-store scenes are sped up,** so that a picture takes two
  seconds instead of eighteen.
- **The recording's wobble is one slow swing,** nine lines long, on top of a
  tape that runs a fifth slow. That keeps the toy program's smooth curve
  through the line starts accurate. A real program copes with rougher timing
  and does more: it also reads the color burst at the start of each line to
  place the line more finely.[@src-lddecode-core; @src-vhsdecode-field]
- **The toy program takes four lines at a time.** A real one takes one field
  at a time, 263 lines.[@src-lddecode-core]
- **The top and bottom plots of that scene are at different scales.** The
  recording shows six and a quarter line periods across and the grid shows
  four lines. That is why every line seems to widen on its way down. What
  matters is that the ends are uneven at the top and even at the bottom.
- **"A millionth of a second" and "1 to 32 lines" are examples,** taken from
  the machines in our references, not limits.

## Reference values

| Quantity | Value | Source |
|---|---|---|
| A television follows a slow change of timing, not a quick one | its sweep "could follow a slowly changing phase, but not a rapidly varied one" | [@ampex1986 p.78] |
| The first electronic correctors | an adjustable delay with a range of 2.5 to 3.5 µs (millionths of a second); "only one microsecond correction range" | [@ampex1986 p.79; @ampex1986 p.112] |
| One line lasts | 63.556 µs | [@smpte170m p.9] |
| A tape that stays slow or fast | the error is "forever increasing, requiring an infinite time window in the TBC", unless the machine is locked to the studio's beat | [@ampex1986 p.88] |
| What steering a machine cannot remove | "Only slowly changing perturbations were corrected" | [@ampex1986 p.78] |
| The machine is steered so that the corrector sits in mid-range | "the average delay through the TBC is half the total available, maximizing the correction range" | [@ampex1986 p.81; @ampex1986 p.79] |
| Whose beat a studio corrector keeps | "always derived from the studio's synchronizing generator" | [@ampex1986 p.81; @gvg p.11] |
| Keeping that beat | equipment synchronized by a master generator is "genlocked" | [@tek-ntsc p.23] |
| A corrector with no studio beat | "the stable frequency may be derived from the playback signal" | [@ampex1986 p.81] |
| Store of a studio corrector | "from one horizontal line time to several lines" | [@ampex1986 p.81] |
| What recorders with a spinning drum needed | "a correction range of tens of microseconds" | [@ampex1986 p.81] |
| The store becomes digital memory | 1973; it allowed "far wider windows in time base correctors than was practical in analog correctors" | [@ampex1986 p.66] |
| One studio corrector (Ampex TBC-6, 1985, PAL edition) | stores 32 lines; correction range "28 horizontal lines"; one passage of the same manual says "a 14-line window" | [@tbc6 p.24; @tbc6 p.21; @tbc6 p.17] |
| An earlier one (Ampex AVR-2, PAL version) | "plus or minus half a line period"; a memory of "just under 2 horizontal lines" | [@avr2 p.3; @avr2 p.6] |
| Memory needed to play at twice normal speed (NTSC, Type C recorder) | the error over a field is "slightly more than five horizontal lines", which "sets a lower bound of six" lines | [@ampex1986 p.88] |
| At the end of its range, a store of lines | repeats lines, or deletes them (described for a tape wound backward or forward with the picture on) | [@tbc6 p.51; @tbc6 p.53; @tbc6 p.60] |
| Correcting the timing along a line, not only at its start | needs the next line's error in advance, "which can be performed with some type of video delay of at least one horizontal line" | [@ampex1986 p.83] |
| A synchronizer | "a time-base corrector having a correction range of one field or one frame" | [@ampex1986 p.92] |
| It cannot steer its source | "it cannot be assumed that the synchronizer has any influence over the average timing of the input video" | [@ampex1986 p.92] |
| Sources it is for | machines that are not steered, pictures arriving by microwave link and by satellite | [@ampex1986 p.92] |
| A source that runs fast; one that runs slow | a field or frame "is not output at all"; "it becomes necessary to repeat the field or frame just stored" | [@ampex1986 p.92] |
| Can the hitch be seen | "sometimes visible, depending on the picture content"; it "can be lessened by adjusting only one field at a time" | [@ampex1986 p.92] |
| With no signal at all | "will present the last good frame stored within it" | [@ampex1986 p.93] |
| A synchronizer delays the picture | the sound "must also be delayed to avoid lip-sync errors" | [@gvg p.11] |
| How far a studio signal's frequency may be off | 3.579545 MHz, give or take 10 Hz; the line rate and the picture rate are counted from it | [@smpte170m pp.7-8] |
| One picture lasts | 33.3667 ms (thousandths of a second): a thirtieth of a second | [@smpte170m p.13] |
| Lines to a picture | 525 | [@smpte170m p.8] |
| The corrector built into a camcorder or recorder | "line memories", read out "in a stable timing sequence" | [@servicing p.53] |
| The corrector in a decoder chip | "Line-Based Time Base Correction (TBC)" | [@ti-tvp5160] |
| How one maker's chips do it | the signal is measured at 54 MHz; "a fixed number of samples per line is consistently output"; samples leave at 27 MHz, 5% either way | [@an850 p.6] |
| What such a chip leaves in | "the long-term clock jitter is still present on the output clock" | [@an850 p.6] |
| Software: finding the pulses | where the signal crosses "the half-way point between sync tip/0 ire" | [@vhs-decode-wiki-technical] |
| Software: one field at a time | 263 lines to a field (NTSC); the same steps are in ld-decode's own current code | [@src-lddecode-core; @src-lddecode-field-upstream] |
| A line whose pulse cannot be found | "the line keeps the estimated location", which is counted in average line lengths from a good pulse; the ld-decode code inside vhs-decode spaces such lines evenly between the good lines on either side | [@src-vhsdecode-sync; @src-lddecode-core] |
| Which edge of the pulse | "Using the right edge is usually better as the left one tends to be more affected by overshoot" | [@vhs-decode-wiki-technical] |
| Refining on the color burst | the ld-decode code adjusts each NTSC line by its burst; vhs-decode's tape code does the same for NTSC, with an option that "Disables using the color burst phase to refine hsync". The project's wiki says of tape that this is "not added as of now"; the source code we read has it | [@src-lddecode-core; @src-lddecode-field-upstream; @src-vhsdecode-field; @src-vhsdecode-main; @vhs-decode-wiki-technical] |
| The redrawing | a curve through "expected vs. actual line locations"; each new sample is worked out from 16 of the recording's | [@src-lddecode-core; @src-lddecode-utils] |
| The grid | 910 samples to a line (NTSC); "Sample rate is always 4fsc", which is "Four times the frequency of sub-carrier" | [@ld-decode-docs-formats; @vhs-decode-wiki-formats; @vhs-decode-wiki-acronyms] |
| The software is not a synchronizer | "not a frame store"; when two fields of the same kind come in a row, vhs-decode can "duplicate" or "drop" a field to put them back in turn | [@vhs-decode-wiki-formats; @src-vhsdecode-main] |
| The names that sort correctors | "on a line level, 4fsc frame level, or entire signal level" | [@vhs-decode-wiki-acronyms] |
| "2D", "3D" and "adaptive" name color separators, not time base correctors | "1D/2D/3D NTSC and PAL Transform 2D & Transform 3D Chroma-Decoders (Comb-Filter)"; a chip with "3D Y/C Separation, or 2D 5-Line (5H) Adaptive Comb" lists its time base correction as a separate feature | [@vhs-decode-wiki; @ti-tvp5160] |
| Both jobs in one set of chips | the circuits "responsible for the TBC are also part of the three dimensional Y/C separation" | [@servicing p.52] |
| A color separator needs steady timing | "Line and field based separation cannot be used on PAL or NTSC signals unless they are perfectly stable." | [@watkinson p.36] |
| It cannot put the timing right itself | "Chroma decoding cannot correct a wrong video standard, poor time-base correction, or a bad colour burst." | [@decode-orc-chroma-guide] |

The software projects' pages and the chip maker's page were read on
22 December 2026.

"A sixtieth of one line" is arithmetic on two rows of the table: one
millionth of a second out of 63.556. "About 100 minutes" is arithmetic too.
Two sources 10 Hz off in opposite directions differ by 20 Hz in
3,579,545 Hz, which is 5.6 parts in a million. One picture of 33.3667 ms,
divided by that, is about 5,970 seconds.

Two of these machines are described in PAL documents. The TBC-6 manual is
the PAL edition, with 625-line figures. The AVR-2 handout describes the PAL
machine too; its appendix says the NTSC version has the same half-line
range, in a memory half the size.[@avr2 p.14] Their store sizes are given
here as examples of scale.

The project's reference index (see `docs/reference_index.md`) has the page
text behind each of these.

## Rendering the video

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
