# The time base corrector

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

This post walks through the animation
[`time_base_corrector.mp4`](media/time_base_corrector.mp4). As before, no
electronics background is needed, and as before everything is slowed down and
exaggerated: the same toy television with a 9-line picture, half a line
arriving each second, and timing errors far bigger than any real tape's.

## The same tape, twice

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
The rest of this post is about what is inside the box that makes the
difference.

## Late lines, early lines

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
you have to do is hold on to it for a while.

So that is the plan. Hold *every* line back a little, and then let each one
go exactly on the beat.

## Make every line wait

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
soaks up the difference, and that is the whole trick.

![The corrected signal: the same shape, a moment later, on the beat](media/stills/time_base_corrector_act2/05_the_same_signal.png)

What comes out is the same signal, a moment later, with every line on the
beat. A television fed with it paints every row in its place:

![A small television fed from the corrector shows a straight post](media/stills/time_base_corrector_act2/06_in_place.png)

## When the store runs dry

![A gauge shows how much is waiting in the store](media/stills/time_base_corrector_act3/02_half_full.png)

How much is waiting in the store at any moment? The gauge under the small
television shows it. Notice where the marker sits: in the middle. The
corrector deliberately keeps its store about *half full*. That gives it room
to take in lines that turn up early, and a reserve to pay out when lines
turn up late.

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

## A bigger store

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
fraction of a line. Digital correctors start at about one line of store,
covering half a line either way like the toy's small one. A studio corrector
of 1985 stored 32 lines and could make up for 28 in all. A *frame
synchronizer* stores a whole picture, and can make up for a whole picture's
worth of lateness.

## Patching a gap

![A stretch of the signal off the tape has turned to noise](media/stills/time_base_corrector_act5/01_a_gap.png)

So far the tape has delivered everything it recorded, only at the wrong
moment. A tape can also lose a piece of the signal outright. A scratch, a
speck of dust or a worn patch passes under the head, and for a moment there
is nothing to read. Engineers call that a *dropout*. Here one wipes out the
same part of a line, once in every three lines.

![The gap leaves the store on the beat; on the small television two rows have a hole where the post should be](media/stills/time_base_corrector_act5/02_a_hole.png)

The store does not care what it is storing. The gap goes in, waits its turn
and leaves exactly on the beat, and it is still a gap. On the small
television two rows have a black hole where the post should be.

![The corrected signal with the gap filled in; a soft green band marks the patch](media/stills/time_base_corrector_act5/03_patched.png)

The cure uses something the corrector is already good at: keeping lines for
later. Besides the lines waiting their turn, it keeps a copy of the line it
sent last. When a gap comes along, it fills that stretch with the same
stretch of the line before. The soft green band marks the patch.

![The small television's post is whole again](media/stills/time_base_corrector_act5/04_hardly_shows.png)

This works because of what pictures are like. A line and the line above it
are nearly always almost the same, so a piece borrowed from next door is a
very good guess. The post is whole again.

![A scratch across a sync pulse: the corrector sends a fresh one, on its beat](media/stills/time_base_corrector_act5/05_fresh_sync.png)

A gap can also land on a sync pulse, the very thing the corrector times each
line by, or on the colorburst after it. That turns out to be the easy case.
A corrector does not pass the tape's sync pulses on at all. It makes fresh
ones, on its own beat, for every line it sends. When a pulse goes missing off
the tape, all it has to do is assume that line arrived about when its
neighbors say it should have.

## A steady picture

![Back at the television: the post is bent](media/stills/time_base_corrector_act6/01_bent.png)

Back to the big television of part 2, fed straight from the tape. The post
is bent.

![Fed through the corrector, each new row is painted in place](media/stills/time_base_corrector_act6/02_row_by_row.png)

Now the signal goes through the corrector first. From the top of the
picture down, each row is repainted with the post where it belongs, and on
the chart each row's mark snaps to the center line: neither early nor late.

![Every row in place: the post is straight](media/stills/time_base_corrector_act6/03_in_place.png)

![At full speed the picture is steady](media/stills/time_base_corrector_act6/04_steady.png)

Speed everything back up to a real television's pace, 15,734 lines a second,
and the picture is steady.

![Two televisions: through the corrector the post is straight; straight from the tape it still wobbles](media/stills/time_base_corrector_act6/05_side_by_side.png)

Beside it is the same tape played with no corrector. Its post still wobbles.

Notice how little the corrector did to get there. It did not sharpen
anything or brighten anything. It changed *when* each line arrives, and that
is what the name means: the "time base" is the beat the lines are supposed
to keep, and the box corrects it.

## What a corrector cannot do

It cannot make a poor picture good. Noise in the picture stays noise, and a
blurred picture stays blurred: one maker's specification says outright that
the noise of the recorder-plus-corrector "is determined primarily by" the
recorder.

Its patches are guesses. A patch is a copy of a neighboring line, not the
piece that was lost. Where the picture is full of fine detail, or the damage
runs on for many lines, the patch can be seen.

And it can only make up for as much lateness as its store allows. That is
why the size of the store matters so much, and why there are so many kinds
of corrector ([appendix A](../tbc_kinds/article.md) takes them in turn).

## What we simplified

- **The errors are huge.** The toy's lines are up to an eighth of a line
  early or late, and the slip is four fifths of a line. Real errors from a
  healthy machine are a tiny fraction of a line. They are drawn large so that
  they can be seen.
- **Far fewer lines, far slower.** 9 lines to a picture and half a line a
  second, against 525 lines and 15,734 lines a second.
- **What happens when the store runs dry is tidied up.** In the toy, the
  lateness simply gets through for a moment. A real corrector must still send
  *something* on every beat, so at the end of its range it repeats or skips
  whole lines, and a frame synchronizer drops or repeats a whole field or
  frame.
  The idea is the same: past its range, a corrector cannot hide the error.
- **The store is a black box.** A real digital corrector measures the signal
  many times along each line, keeps the measurements as numbers in memory,
  and turns them back into a signal on the way out. It also times each line
  more finely than by its sync pulse alone, using the colorburst (the short
  band after each sync pulse, from part 1). None of that changes the idea.
- **The gaps are huge, and far too regular.** The toy loses a quarter of a
  line in every third line, so that there is always one to look at. Real
  dropouts "might occur once every few seconds and last for a small fraction
  of a scan line".
- **The toy's patch is perfect.** Every line of the toy's picture is the
  same, so the line before is exactly right. In a real picture it is only
  nearly right.
- **How a gap is noticed is skipped.** The playback circuits see the signal
  off the tape fade, and flag that stretch as missing.
- **With color, the patch comes from two lines away,** not one, because of
  the way color is carried. That belongs to the appendix on color.
- **Patching is drawn as part of the corrector.** The circuit that does it is
  called a *dropout compensator*. Many correctors have one built in, as the
  studio corrector of 1985 above does; in other machines it is a separate
  part.
- **The store only ever runs dry.** It can also overflow, if lines come too
  *early* for too long. The toy shows one direction; the other is its mirror
  image.
- **The corrector's own beat comes from nowhere.** A real one takes it from
  a steady reference, such as the studio's master timing signal.
- **In the last scene the corrector's delay is left out.** The corrected
  picture really arrives a line or so later than the uncorrected one. The
  scene swaps one for the other on the spot so that the two can be compared.
- **The tape machine is not told anything.** With a real corrector the tape
  machine's own timing is adjusted so that the store stays half full. The
  toy's tape simply starts out the right amount ahead.
- **Sound and color are skipped,** as in parts 1 and 2. Color makes timing
  far more demanding, and is the subject of an appendix.

## The real numbers, and where they come from

| Quantity | Value | Source |
|---|---|---|
| What a corrector does | the signal is "written into the memories at a rate containing the timebase error, but read out of them at a stable reference rate" | Ampex AVR-2 time base corrector handout (1981), p. 3 |
| The store is kept half full | "the average delay through the TBC is half the total available, maximizing the correction range" | Ampex, *Videotape Recording* (1986), p. 81 |
| How big a store | "from one horizontal line time to several lines" | same |
| One digital corrector's range | plus or minus half a line | AVR-2 handout, p. 3 |
| A studio corrector of 1985 | stores 32 lines; corrects over a 28-line window | Ampex TBC-6 manual (PAL edition, 1985), p. 24, and pp. 17 and 21 |
| A frame synchronizer | stores a picture; past its range it drops or repeats one field or one frame; with no signal coming in it shows the last good frame | Ampex (1986), pp. 92-93 |
| Before digital memory | an adjustable delay with a range of 2.5 to 3.5 millionths of a second; elsewhere "only one microsecond correction range" | Ampex (1986), p. 79 and p. 112 |
| When digital correction arrived | 1973; until then the timing of part 2's kind of recorder kept it almost entirely off the air | Ampex (1986), p. 66 |
| Noise is not corrected | "VTR-TBC system signal-to-noise ratio is determined primarily by VTR performance" | Ampex TBC-6 manual, p. 21 (footnote) |
| Missing pieces are patched | the parts of the signal with dropouts "are first detected, then replaced with a video signal which is dropout-free" | Ampex (1986), p. 83 |
| The patch comes from the line before | "a section of the previous line can be substituted for the section of the line affected by the dropout. Since the two lines will tend to be similar, the substitution is nearly invisible"; "the most common form of dropout compensation in use today" | Ampex (1986), p. 84 |
| A gap longer than a line | the patching circuit always holds "the most recent video that contains no dropouts even if it is from many lines previous" | Ampex (1986), p. 84 |
| How common gaps are | "once every few seconds", lasting "a small fraction of a scan line" | Ampex (1986), p. 83 |
| With color, from two lines away | the TBC-6 "also provides dropout replacement from two lines away"; the vhs-decode tools copy from two lines away in the North American system | TBC-6 manual, p. 17; index entry `decode_projects` |
| The sync pulses sent on are fresh ones | "the TBC always replaces the sync and burst of the recorded signal" | Tektronix, *NTSC Video Measurements* (2003), p. 25 |
| A line whose sync pulse is missing | it "keeps the estimated location" worked out from the lines around it (a software corrector) | vhs-decode source, index entry `decode_projects` |
| Past its range a corrector repeats or drops lines | lines are repeated when the store runs out; "it is often necessary to delete video lines" | Ampex TBC-6 manual, pp. 51, 53 and 60 |
| Line rate | 15,734.27 lines per second | SMPTE 170M-2004, section 11, pp. 7-8 |

The TBC-6 figures are from the manual's edition for the 625-line system used
in Europe; they are given here as an example of size, not as a figure for
North American machines. That manual gives the window as 28 lines in its
specification and its overview (pp. 21 and 17) and as 14 lines in one later
passage (p. 24); the specification's figure is the one used here.

The project's reference index (see `docs/reference_index.md`) has the page
text and the figures behind each of these.

## Make it yourself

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
