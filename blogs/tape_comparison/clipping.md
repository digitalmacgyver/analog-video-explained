# Black and white clipping on a home tape

*Analog video from the ground up. Measuring VCRs, TBCs and video processors, part 2.*

A device that takes in analog video has to fit it into a fixed range of
numbers. Whatever is darker than the bottom of that range, or brighter than
its top, is cut off and cannot be put back.
[Clipping: the fault that cannot be mended](../evaluation/levels_and_clipping.md#clipping-the-fault-that-cannot-be-mended)
shows it on a test chart, where every level is known in advance.

This page compares how much of one scene of a home tape was cut off on its
way through different decks and processors. It is the scene on
{{page tape-edge "The left edge of a home tape, path by path"}}.
{{tape-count measured}} of the {{tape-count used}} recordings there were
counted together and can be compared here. {{tape-count clipping words capital}}
more were counted in another way and have a section of their own.

## Purpose of the comparison: detail kept, not correct brightness

The question on this page is not which recording has the correct
brightness. For a home tape nobody knows what that is, and it matters less
than it may seem. A picture that is too dark or too bright, but whole, can
be put right later by a colorist or a restorer. Every shade is still there,
only in the wrong place. A shade that was cut off during the capture is
gone, and no later work brings it back.

So the thing to compare is how much each path lost at the dark end and at
the bright end, beside the other paths. A path that loses little has left
room between the picture and the ends of the range. Engineers call that
room **headroom**. A recording can look flat and dull and still be the
better one to work from, because nothing in it was cut off.

What the recordings show is how much headroom each path left at the
settings it was used at. Where a recording's name gives a setting, the
charts give it too.

The second thing to look for is what a deck's own time base corrector does.
On one of the {{tape-count decks words}} decks here, switching it on lowered
the whole picture and pushed more of the dark end out of range.

## Method: samples stuck at the end of the range

The figures come from a report made for the recordings' owner on the
captures themselves, before anything was done to them. Some of the captures
were counted again for this page and gave the same figures.

A recording stores the brightness of each point of the picture as a whole
number, called a code here. The report counts how often each code occurs.
If the last code at either end holds a pile of samples, that pile is
picture that would have been darker or brighter and was stopped there. This
page calls it **stuck**, and gives it as a share of the picture. "None"
means the picture tails off with no pile.

Every recording was matched to the others by its pictures and counted over
the same {{tape-fact clipping-frames}} frames, which is
{{tape-fact clipping-seconds}} seconds of the scene. The area counted is
rows {{tape-fact clipping-rows}} and columns {{tape-fact clipping-columns}}
of each frame, which keeps the blank edges out. Only brightness was
counted, not color.

**Black, white and the room beyond them.** The digital standard puts black
at code {{tape-fact range-black}} and white at code
{{tape-fact range-white}}, and lets the signal go a little past both at
times.[@bt601 p.10] The charts count the first as zero percent and the
second as one hundred. Codes beyond them are the headroom of a digital
recording. A picture that strays there is out of place and still whole.

## Results: Panasonic AG-DS555

Each row is one recording. The thick bar is the picture, the thin line
shows how far the recording's codes reach, and the two columns say how much
is stuck. Under each setting of the deck, the recording that lost least
comes first. That is an order of these recordings, not of the devices.

{{tape-levels ds555}}

**With the deck's corrector off, little is lost.** The share stuck at black
runs from {{tape-span ds555 black tbc=off}}%. The largest loss is through
the Panasonic ES35V into the capture card's component inputs, and it is
nearly all at white: {{tape-span of=ds555tbc0-es35v-component-04 white}}%
of the picture.

**With the corrector on, the loss moves to black.** The picture sits lower,
so less of it reaches the top of the range and more of it falls off the
bottom. The share stuck at black runs from
{{tape-span ds555 black tbc=on}}%. The largest loss on this page is the
deck with no processor, connected straight to the capture card's S-Video
input.

**The least was lost where the picture takes up least of the range.** The
recordings through the Snell & Wilcox MACH I M.Sc with its enhancements on lost least
at both settings of the deck they were made at. Their picture also takes up
less of the range than any other beside them. That is headroom at work: a
picture with less contrast fits inside the range, and contrast can be put
back later. Among the recordings with the corrector on and no enhancements,
the one through the For.A FA-9100 lost least.

## Results: Panasonic AG-1980

{{tape-levels ag1980}}

**The least was lost where the picture is smallest, here too.** With the
corrector off and with it on, nothing is stuck in the recording that went
through the Snell & Wilcox MACH I M.Sc and on by composite to the Leitch X75-PQM
with its TBC Mode on. Its picture takes up little more than half of the range.
The recording through the For.A FA-9100 lost least after that path, with a
picture of nearly full size.

**The most was lost through the capture card's analog inputs, and through
one converter.** With the corrector off, the recordings that lost most are
the ones that reached the card through its analog inputs, and the one through
the DataVideo STC-100 lost the most of all. With the corrector on, those
recordings lost more than the rest again, but for one that came by SDI: the
recording through the Blackmagic Design Mini Converter Analog to SDI lost
more than any of them. [Headroom of each connection](#headroom-of-each-connection-analog-input-and-sdi)
has more on it.

## Results: JVC SRMV50

{{tape-levels srmv50}}

**The most was lost straight into the capture card.** Something is stuck at
both ends of that recording. The other decks were recorded the same way with their
correctors on, so the three can be compared on that connection. Stuck at
black is {{tape-span of=ag1980tbc1-direct-04-01 black}}% of the picture from
the Panasonic AG-1980, {{tape-span of=srmv50tbc1-04 black}}% from the JVC
SRMV50 and {{tape-span of=ds555tbc1-direct-04 black}}% from the Panasonic
AG-DS555. The JVC's is the recording that broke off as the tape began to
play, described under
[The recordings](left_edge.md#the-recordings-the-scene-the-decks-and-the-paths).
The figures are of its second part, which holds the whole scene.

**Through the For.A FA-9100 little was lost.** With the deck's corrector on,
nothing is stuck at black and next to nothing at white.

## Effect of the deck's own corrector on level and clipping

Some paths were recorded twice, once with the deck's own corrector off and
once with it on. The table puts each such pair on one row.

{{tape-pairs ds555 ag1980 srmv50}}

**On the AG-DS555 every pair moved the same way.** On all
{{tape-count pairs ds555 words}} paths the middle level of the picture fell
when the corrector was switched on, by {{tape-change ds555 middle fall}}
percentage points of the range. On all of them more of the picture was
stuck at black, and on none was more stuck at white.

**On the AG-1980 there was no common direction.** On its
{{tape-count pairs ag1980 words}} paths the change runs from
{{tape-change ag1980 middle}} points. Only through the Panasonic ES35V was
more stuck at black with the corrector on.

**On the JVC SRMV50 the picture rose.** One path was recorded both ways, and
with the corrector on nothing was stuck at black any more. So a deck's
corrector does not always cost detail. Which way it moves the picture
depends on the deck and on what comes after it.

For scale, two takes of the same path with nothing changed differ by up to
{{tape-takes middle}} points.

## Possible cause: replaced sync pulses and automatic gain control

Why would a circuit that corrects timing change the brightness? The
recordings' owner offers an explanation, and the figures fit it.

An analog signal does not say in numbers how bright it is. The device that
receives it has to work out two things: which level is black, and how far
above it white is. It reads both from the gaps between the lines and
between the pictures (the blanking intervals), which carry no picture.
Black is taken from the short stretch just after a line's sync
pulse.[@ennes p.284] The size of the picture can be taken
from the sync pulse itself. **Automatic gain control (AGC)** is a circuit
that turns a whole signal up or down until it is a standard size, and the
manual of one broadcast unit says what its own aims at: "Normally, the AGC
targets the sync tip at -40 IRE, which would result in white at 100
IRE."[@leitch-dps-575-manual p.84] IRE is the scale that the level of an
analog signal is measured on, and the sync tip is the bottom of the pulse.
A circuit that works this way does not measure the picture at all. It takes
the picture to be in proportion to the pulse.

Those are the very parts that a corrector does not pass on. "Since the TBC
always replaces the sync and burst of the recorded signal", as one guide
puts it,[@tek-ntsc p.25] a deck or a processor with an analog output and
its corrector on sends out the tape's picture between new pulses. If the new pulses do not
stand in the same proportion to the picture as the tape's own did, the next
device sets the whole picture too low or too high. What that pushes past
the end of its range is lost, although neither device is faulty.

**What fits this explanation:**

- **The change depends on the next device.** The deck and its switch are
  the same in every pair of the table above for that deck. If the deck
  alone set the level, each device after it would show about the same
  change. The changes differ by more than two takes of one path do.
- **One device moved two decks' pictures alike.** The For.A FA-9100 follows
  both the AG-1980 and the JVC SRMV50 with the corrector off and on. The
  picture rose each time, by nearly the same amount.
- **Black moved, and not only the size of the picture.** If only the gain
  had changed, dark parts would hardly have moved. On the AG-DS555 the dark
  end came down too, by {{tape-change ds555 low fall}} points. So the
  picture also stood differently against the level that the next device took
  for black.
- **A second corrector with an analog output lowered the picture too.** One recording
  has the AG-DS555 between the AG-1980 and the capture card, as a
  processor with its corrector on. The picture sits lower than it does with
  the AG-1980 straight into the same input, and more of it is stuck at
  black: {{tape-span of=ag1980tbc1-ds555tbc1-direct-04 black}}% against
  {{tape-span of=ag1980tbc1-direct-04-01 black}}%.
- **A corrector with no analog signal after it changed little.** The Leitch
  X75-PQM has a corrector of its own, and its output here is digital, so no
  later device had to read a level from its pulses. Switching that
  corrector on or off moved the middle level by no more than two takes of
  one path differ.

**What it leaves open.** Nobody measured the sync pulses of these signals,
or the gain of the devices that took them in. In the pairs marked in the
table the deck's noise reduction was changed as well. And on
{{page tape-commercial-clipping "the commercial tape"}} the corrector of
the same model of deck moved the picture up instead of down, so the
direction is not a fixed property of the deck.

## Headroom of each connection: analog input and SDI

The capture card's analog inputs, S-Video and component, keep nothing
beyond black and next to nothing beyond white. In every recording made
through them the lowest code is {{tape-fact range-black}}, and at most about
one sample in a thousand lies above {{tape-fact range-white}}. SDI carries the
picture as numbers, and most of the recordings that came that way hold
codes beyond both ends.

The AG-DS555 with its corrector on shows what that is worth. Its picture
sits low, and part of it lies below black:

- Straight into the card's S-Video input,
  {{tape-span of=ds555tbc1-direct-04 black}}% of the picture is stuck on
  code {{tape-fact range-black}}. All the shades in that part have become
  one.
- Through the AJA FS1 and SDI the picture sits at nearly the same level,
  and {{tape-span of=ds555tbc1-aja-04 below}}% of it lies below code
  {{tape-fact range-black}}. Only {{tape-span of=ds555tbc1-aja-04 black}}%
  is stuck. The rest is too dark and can be lifted later.

The same deck setting gives a similar result by SDI through the DataVideo
SE-900, the DPS 470, the Snell & Wilcox MACH I M.Sc and the Leitch X75-PQM,
where their enhancements were not on:
{{tape-span of=ds555tbc1-dvtbc1-04,ds555tbc1nr1-dpsnormal-04,ds555tbc1nr1-dpsextreme-04,ds555tbc1-sw-04,ds555tbc1-leitchtbc0-04-01,ds555tbc1-leitchtbc1-04-01,ds555tbc1-lg-leitchtbc1-04 below}}%
of the picture below black and
{{tape-span of=ds555tbc1-dvtbc1-04,ds555tbc1nr1-dpsnormal-04,ds555tbc1nr1-dpsextreme-04,ds555tbc1-sw-04,ds555tbc1-leitchtbc0-04-01,ds555tbc1-leitchtbc1-04-01,ds555tbc1-lg-leitchtbc1-04 black}}%
stuck.

**One recording that came by SDI has no headroom either.** The Blackmagic
Design Mini Converter Analog to SDI made the signal of the AG-1980 digital and
sent it to the card by SDI. That recording ends on code
{{tape-fact range-black}} and on code {{tape-fact range-white}}, as the ones
through the card's analog inputs do, with
{{tape-span of=ag1980tbc1-bmasdi-04 black}}% of the picture stuck on the first
and {{tape-span of=ag1980tbc1-bmasdi-04 white}}% on the second. The card kept
codes beyond both ends when other devices sent them by SDI, so here they were
most likely cut in the converter. SDI can only carry what the device before it
sends.

**An analog link inside a path moves the level too.** Some paths have an
analog cable between two processors:

- From the For.A FA-9100 by component to the Leitch X75-PQM, the picture
  sits lower than from the FA-9100 by SDI, and more of it is stuck at black:
  {{tape-span of=ag1980tbc0-fora-component-leitch-tbc1-04 black}}% against
  {{tape-span of=ag1980tbc0-fora-04-01 black}}%.
- From the Snell & Wilcox MACH I M.Sc by composite to the Leitch X75-PQM, the
  picture takes up far less of the range than from the MACH I M.Sc by SDI.
  Nothing is stuck, and the contrast has to be put back later.

The recordings do not show whether the device that sent the signal or the
one that took it in made the difference.

## The later recordings, counted in another way

The recordings of {{tape-fact later-round}} have figures from an earlier
report, made with the program that the owner uses to check
captures.[@capture-eval] All of them are of the AG-DS555 with its corrector
off, sent by S-Video through one processor. That report counted other
frames and a larger area, {{tape-fact samples}} samples of each frame, so
its figures must not be set beside the ones above. It gives samples stuck
in each frame, with their share of the area. In all of these recordings the
lowest code is {{tape-fact black-code}} and the highest is
{{tape-fact white-code}}, and both hold a pile.

{{tape-clipping 10-25}}

The Harris X50 with its Analog TBC on is in the report for one stretch
only. The next table is that stretch.

{{tape-clipping 10-20}}

{{tape-clipping 20-25}}

In every table the recording through the Snell & Wilcox MACH HD has the
fewest samples stuck at black and at white, and the one through the Harris
X75-A3D has the most. The two recordings through the Harris X50, with its
Analog TBC off and on, lie between those and close to each other. The later
part of the scene clips more than the earlier part through each path that
has a figure for both, so a figure belongs to a stretch of tape as well as
to a path. The report records the Snell & Wilcox MACH HD's settings:
"Analog pedestal in" enabled, and black level and contrast at zero.

## Interpretation of the figures

- **Compare, and do not grade.** Small differences mean nothing: two takes
  of one path are not alike either. Most paths were recorded once.
- **A small share means that a path left room, at the settings it had.** It
  does not show that the device copes better than another with a picture at
  the same level. The same device set lower or higher would give another
  figure.
- **A share is of samples, not of visible damage.** Noise, and the
  overshoot at a sharp edge, reach the ends of the range as well as real
  detail in the picture.
- **What is stuck is lost, and the rest can be moved.**
  [Which faults can be corrected afterward](../evaluation/levels_and_clipping.md#which-faults-can-be-corrected-afterward)
  sets the two apart.

## Source of the figures: the recordings before preparation

The clips on the left-edge page were prepared for viewing, and part of that
preparation confines brightness to the legal range. That cuts off
everything a recording held beyond the range, including picture that was
still whole. The owner ran the earlier report's program on prepared copies
of recordings in its first table, and it found no clipping in them at all.
So clipping has to be measured on a recording as it was captured. The owner
then found the original captures of all the recordings in the charts above,
and the new report was made from those.

## Limitations

This page cannot tell you:

- **Whether the loss can be seen**, or where in the picture it is. No
  picture of the stuck samples has been made.
- **What was lost early in a chain.** The count finds picture stuck at the
  end of the finished recording. If one device cut the picture and the next
  one changed its level, the cut may no longer show as a pile.
- **How a device behaves at other settings**, or on a tape recorded at
  other levels.
- **Which recording's brightness is correct.** There is nothing to compare
  it with.
