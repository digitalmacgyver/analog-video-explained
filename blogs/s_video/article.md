# Color and brightness: S-Video

*Analog video from the ground up, appendix B3.*

[Appendix B1](../ntsc_color/article.md) ended with a problem. A color picture
travels as one signal, brightness with a ripple of color added on top, and
the television has to pull the two apart again. Its simple way of doing so
paints color that was never sent. Appendix B1 listed three ways of dealing
with that. The third was not to add the two in the first place, and to give
each a wire of its own. That is S-Video, and it is the subject of this page.

The video at the top of this page shows it. No electronics background is
needed, but it leans on appendix B1: what the
ripple is, and what "false color" and "dots" are. By the end you will know
what is on each of the two wires, why the television's job becomes easy,
what the four pins of the plug are for, and what two wires cannot do.

The page then goes a step further than the video.
[S-Video in detail](#s-video-in-detail) gives the two signals in volts, says why the
color is still less sharp than the brightness, sets S-Video beside its
three-wire relative, and lists what a second wire cannot put right.
{{page eval-svideo "S-Video in, and the capture card alone"}} has the
measurements of real machines fed on two wires.

The toy is the one from [part 1](../simple_cvbs_signals/article.md) and appendix B1: a small picture drawn slowly,
with a color ripple much coarser than the real one so that it can be seen.
What was changed is listed under [Simplifications in the video](#simplifications-in-the-video).

## Overview: one picture on one wire and on two

![A television painting bands of false color where fine stripes were sent](media/stills/s_video_hook/01_false_color.png)

This is where appendix B1 left its television. The picture sent has fine
black-and-white stripes on the left and a green patch against a magenta one
on the right. The stripes come out as bands of color that nobody sent.

![The same picture arriving on two wires: the stripes are gray](media/stills/s_video_hook/02_a_different_cable.png)

Here is the same picture from the same source, down a different cable. The
stripes are stripes again. Nothing about the television's screen has
changed, and nothing about the picture. What changed is how the picture got
there: on two wires in place of one.

## Composite video: brightness and color added together

![The two signals a color picture starts out as: brightness above, color below](media/stills/s_video_act1/02_the_color.png)

A color picture starts out as two signals.

The upper plot is the first: how bright the picture is, moment by moment
along one line. It is part 1's signal, sync pulse and all, without the
colorburst. You can see the fine stripes as a run of square steps, and then
two flat stretches where the green and magenta patches are. A
black-and-white set needs nothing else.

The lower plot is the second: the color. It is the ripple of appendix B1, by
itself. Where the picture has no color the ripple is absent and the plot is
flat. Under the green patch and the magenta patch there is ripple, and its
size and its timing say which color and how strong. At the start of the line
is the short burst of bare ripple that the television times everything else
against.

To send both down one wire, they are added together.

![The two sliding together into one signal in the middle](media/stills/s_video_act1/03_added_together.png)

In the video a copy of each plot lifts off and the two slide toward each
other until they are one curve: the ripple now rides on top of the
brightness. That sum, in the middle, is the signal of parts 1 to 3 and of
appendix B1. Its name is **composite video**: composite means put together
out of parts.

Nothing has gone wrong yet. Every number in the middle plot is simply the
number above it plus the number below it.

## Separation in the television: a guess

![Only the sum is left](media/stills/s_video_act2/01_only_the_sum.png)

The trouble starts at the far end of the wire. The television is handed only
the sum. The two signals it was made from are gone, and a sum does not say
what it was the sum of. Seven might be three and four, or five and two.

So the television guesses. The simple guess, from appendix B1, goes by speed:
whatever changes slowly is brightness, and whatever changes fast is color.

![What the television takes as brightness and as color, each over a thin line of what was sent](media/stills/s_video_act2/04_dots.png)

The top and bottom plots are now the television's two guesses, and under
each one is a thin line showing what was really sent. Where the guess is
right, the thin line is hidden behind it.

On the green and magenta patches the guess is right. On the fine stripes it
is badly wrong. Fine stripes change fast, so most of each stripe has gone
into the bottom plot, as color. The lower screen shows what the television
paints from its guesses: bands of **false color** where the stripes should
be, and the stripes themselves worn nearly flat.

There is a second, smaller mistake where the green begins and where green
meets magenta. The ripple changes suddenly there, and for a moment some of it
is left behind in the top plot, in the brightness. The screen shows that as
**dots** along the edge.

## S-Video: brightness and color on separate wires

Why were the two added in the first place? Only so that they would fit on
one wire, or, when the picture is broadcast, in one channel on the
air.[@watkinson p.5] That
is a good reason over the air, where a channel is all a station has. It is
not much of a reason for the short cable between two boxes on the same
shelf. A cable can have two wires in it as easily as one.

![The sum has gone; the two signals each have a wire](media/stills/s_video_act3/02_two_wires.png)

So the two are never added. One wire carries the brightness, with the sync
pulses. The other carries the color, with its
burst.[@iec-60933-5; @sony-pvm14l4 p.25] These are the same two
plots that the section on
[composite video](#composite-video-brightness-and-color-added-together)
began with, and the middle of the screen, where
the sum was, is empty.

![The picture painted from two wires matches the picture sent](media/stills/s_video_act3/04_nothing_to_pull_apart.png)

The television now has nothing to pull apart, so it makes no guess, and the
two mistakes of the guess cannot happen. The stripes are painted as stripes,
because the wire they arrive on carries nothing else. In the video you can
watch the lower screen being repainted row by row as the cable is changed,
the false color going as the dot passes.

The maker of one studio monitor put it this way in its instructions: the two
signals "can be input through this connector, eliminating the interference
between the two signals, which tends to occur in a composite video
signal".[@sony-pvm14l4 p.5]

## The S-Video connector

![A drawing of the socket between the two signals it carries](media/stills/s_video_act4/03_the_sizes.png)

The cable ends in a small round plug with four pins. Two of them carry the
two signals. Each of the other two is the return for one of the signals: an
electrical signal needs a way out and a way back, and here each signal has
its own. There is a key at the bottom so that the plug goes in only one way
round. There is no pin for sound: the four are all spoken
for.[@sony-pvm14l4 p.25]

On equipment the two signals are lettered **Y**, for brightness, and **C**,
for color. One home recorder's manual sets the two kinds of socket side by
side: "VIDEO (composite)" and "S VIDEO (Y/C separate
signals)".[@jvc-hrs3800]

The two signals are not the same size. The brightness signal spans one volt
from the bottom of a sync pulse to white, the same as the one-wire signal
measured the same way.[@sony-pvm14l4 p.25; @smpte170m p.19] The color signal
is smaller, and its size is given by its
burst, because the burst is the one part of it that is the same in every
picture: 0.286 volt from trough to crest.[@sony-pvm14l4 p.25]

One thing the two wires do not change: the color is still a ripple, and
which color it means is still told by its timing against the burst.
Everything appendix B1 said about timing still holds. An error of a few
billionths of a second in the ripple's timing is still an error in color,
whichever wire the ripple is on.[@ennes p.150]

## Comparison: one wire and two, on the same picture

![One wire and the simple guess on the left, two wires on the right](media/stills/s_video_act5/02_two_wires.png)

Here are both ways at once, on the same picture, painted in step. On the
left the picture came down one wire and the television made its simple
guess. On the right it came down two. On the right there is no false color
and there are no dots, and the fine stripes are still fine.

Two wires add nothing to the picture. Everything on the right-hand screen
was in the picture that was sent. What two wires do is avoid losing it.

![The right-hand set fed a picture that was on one wire first: the same damage](media/stills/s_video_act5/03_one_wire_first.png)

That has a consequence. Feed the right-hand television a picture that was on
one wire first, and was split onto two by some other box on the way, and it
paints the same damage as the left. The guess has already been made, by
that other box. Two wires carry its answer faithfully, mistakes included.
They cannot undo an adding that has already been done.

So S-Video pays where the two signals are already apart at the source. The
home video recorder is the great example. It does not record the sum. It
takes brightness and color apart and puts them on the tape by two different
methods, and it has them apart again every time it plays. An ordinary
recorder then adds them together at its output socket, only for the
television to guess them apart once more.[@pat-4922331; @sony-svo9500] A
recorder with an S-Video socket
skips both steps.[@pat-4922331] How the recorder stores the two on tape is
the subject of
[appendix D](../color_under/article.md).

That is also where the name comes from. The connection arrived in the late
1980s with a better home recorder format, S-VHS, whose S stood for
"super".[@pat-5032900]
A recorder maker's patent, first filed in June 1987, already speaks of "a
so-called S (super) output terminal".[@pat-4922331] A television maker's,
filed in 1990,
says the socket is commonly called an "S-terminal".[@pat-5032900] The
standard that
defines the connection, published in 1992, is titled for what it carries:
"Y/C connector for video systems".[@iec-60933-5]

## S-Video in detail

The video stops at two wires and a plug. This part gives the real sizes, and
says what the second wire does and does not buy.

### Signals and levels on each wire

The standard's public summary names the two signals. One is "a Y-signal,
consisting of luminance + blanking + sync". The other is "a C-signal, the
same as the modulated chrominance signal of the composite video
signal".[@iec-60933-5] Nothing new was invented for the second wire: it
carries the ripple that would have been added to the first.

One studio monitor's manual gives the sizes at its socket. Brightness is
"1 Vp-p, sync negative": one volt from the lowest point of the signal to the
highest, with the sync pulses pointing down.[@sony-pvm14l4 p.25] That is the
one-wire signal's own scale, on which white is 0.714 volt above the signal's
zero (its blanking level) and the bottom of a sync pulse is 0.286 volt below
it.[@smpte170m p.19] Color is sized by its burst, "286 mVp-p
(NTSC)".[@sony-pvm14l4 p.25] The burst is 40 IRE units, the units of
[part 1](../simple_cvbs_signals/article.md), and 140 of them make one volt:
40 / 140 is 0.286.[@smpte170m p.8; @smpte170m p.19]

Seen from the front with the key at the bottom, that monitor's socket has
its two signal pins on top, color on the left and brightness on the right.
Under each is its own ground: the signal's return.[@sony-pvm14l4 p.25]

### Color bandwidth: why color stays less sharp than brightness

The color is less sharp than the brightness even on a wire of its own,
because it was made that way before the two were ever added. The eye sees
fine detail less well in color than in brightness, so the color is sent with
less.[@tek-ntsc pp.44-45] The standard smooths the color signals to about
1.3 MHz before they go onto the ripple, where a broadcast carries brightness
detail up to 4.2 MHz.[@smpte170m p.5; @watkinson p.11] The second wire
carries that same ripple, so it holds no more color detail than one wire
did.[@iec-60933-5] Home tape holds less. One maker's white paper says the
one-wire signal put narrow limits on the detail in the color, and that VHS
made them narrower.[@sw-decoder p.1] On a standard VHS tape the color keeps
"approximately 500 kHz", which is 0.5 MHz.[@pat-5606423]

What two wires protect is the brightness. The simple one-wire television
cuts a band out of the brightness to be rid of the ripple, "removing high
frequency luminance" with it.[@watkinson p.35] Older sets of that kind kept
about 3 MHz of brightness detail.[@pat-4845547] On a wire of its own the
brightness has no ripple in it, so nothing has to be cut
out.[@iec-60933-5]

### S-Video compared with component video

Taking a one-wire signal apart is two jobs: "One is to separate the
chrominance signal from the luminance; the other is to demodulate the
chrominance into the original colour difference
signals."[@watkinson p.34] The first is the guess. The second is reading
the color off the ripple. The ripple carries two **color-difference
signals** at once, told apart by their timing against the burst, as
[appendix B1](../ntsc_color/article.md) explains.[@tek-ntsc p.45] S-Video
spares a television the first job and leaves it the second.[@iec-60933-5]

A third arrangement spares it both. Before any ripple is made, a color
picture is three signals: brightness and the two color-difference
signals.[@tek-ntsc p.44] Equipment that keeps all three apart, each on a
wire of its own, is called **component** video: a test equipment maker's
primer speaks of "2-wire (Y/C) or 3-wire analog component
systems".[@tek-ntsc p.40] S-Video is the middle rung of three. The top rung
is the one later systems kept: "Digital transmission, DVDs and Internet
delivery all work in the component domain."[@sw-decoder p.1]

### Why tape sources gain the most

The walk-through gave one reason: a recorder has the two signals apart
inside it.[@pat-4922331] There is a second. The better guesses of
[appendix B2](../comb_filters/article.md) compare one line with the next,
and that needs lines that arrive exactly on time. A tape's do not. The
textbook is blunt: signals as unsteady as a home recorder's "can only be
separated with a notch filter", which is its name for the simple
guess.[@watkinson pp.35-36] By that account a tape played down one wire gets
the simple guess, false color and soft picture included. Down two wires it
needs none. A maker of studio decoders says as much: a Y/C input "can help
maintain the quality" when the recorder has the socket.[@sw-decoder p.2]
How well real machines guess when one wire is all they get is in
{{page eval-composite "the measurements of composite decoding"}}.

### Limits: what two wires cannot fix

**A guess made earlier.** A home recorder that is given a one-wire signal
to record, a broadcast for one, takes the color out "by a 3.58 MHz bandpass
filter or comb filter" before recording it: the simple guess, or
appendix B2's.[@sencore-198; @watkinson p.5] Whatever that guess got wrong
is on the tape, and the S-Video socket hands it on faithfully.

**What leaked on the tape.** Even there the two are not perfectly apart. A
servicing note says the lowest frequencies of the brightness "mix slightly"
with the color as recorded.[@sencore-189] One software decoder, given a
tape's two signals, still runs its comb over the color alone, to remove
"any luma left in the chroma": any brightness left in the
color.[@decode-orc-chroma-guide]

**Timing.** A tape's lines come early and late on two wires as on one. Such
sources "can exhibit a far greater degree of instability", and steadying
them is the job of the time base corrector of
[part 3](../time_base_correction/article.md).[@sw-decoder p.2] The two
wires add a timing of their own: the color must arrive in step with the
brightness.[@sony-pvm14l4 p.25] The chart used for this site's
measurements has stripes of color for "Y/C timing tests".[@chart2 p.3]
{{page eval-svideo "S-Video in, and the capture card alone"}} shows what
real machines make of a picture that arrives on two wires.

## Glossary

The video uses plain words. If you read further you will meet these:

| In the video | The engineers' word |
|---|---|
| brightness | luminance, or luma; written Y |
| color, the signal on the second wire | chrominance, or chroma; written C |
| the ripple | the color subcarrier |
| the two added together on one wire | composite video, or CVBS |
| two wires | Y/C, or S-Video |
| guessing the two apart | Y/C separation |
| false color | cross-color |
| dots | cross-luminance |
| one signal leaking into the other | crosstalk |
| the ripple's timing | phase |
| how much fine detail a signal has room for | bandwidth |
| a signal's return | ground |
| the plug | a 4-pin mini-DIN connector |

## Simplifications in the video

- **The ripple is fat.** The toy has 36½ ripples to a line, where the real
  signal has 227½.[@smpte170m p.8] The false color on the left-hand screen is
  correspondingly
  coarse. Real false color appears only on detail about as fine as the real
  ripple: a striped shirt, a herringbone suit.[@watkinson p.35]
- **The one-wire television is the simplest there is.** It takes the average
  over one ripple as the brightness and the rest as color. Televisions with a
  comb filter ([appendix B2](../comb_filters/article.md)) guess better. The monitor whose instructions are
  quoted above has one for its one-wire input, "to make more accurate Y/C
  separation".[@sony-pvm14l4 p.5] Two wires matter most to a set that guesses
  simply.
- **Two wires are not perfect either.** Look closely at the right-hand screen
  and the edges of the green and magenta patches are a little soft. The
  television still has to read the color off a ripple, which takes it about
  one ripple's length, so a change of color is spread over that distance.
  That is true on one wire as well.
- **The sliding together is a picture of an adding.** In a real machine the
  two are added by a circuit, all at once. The video draws the adding as a
  movement so that you can see what goes where.
- **The drawing of the plug is a diagram.** The four pins are laid out as in
  one maker's drawing of its socket, seen from the front: the two signals
  above, each one's return beneath it.[@sony-pvm14l4 p.25] Pins are named by
  what they carry and
  not by number, because the standard that numbers them is sold and was not
  read for this post.
- **The sizes are the North American ones.** In the European system the
  color signal's burst is 0.3 volt.[@sony-pvm14l4 p.25]
- **The two wires must keep step with each other.** If the color arrived
  later than the brightness it would be painted to one side of where it
  belongs. The monitor quoted above asks for the two within a tenth of a
  millionth of a second of each other.[@sony-pvm14l4 p.25] The toy's two
  wires are exactly in
  step.
- **"One wire first" is tidier than life.** The toy splits the one-wire
  picture with the same simple guess as the left-hand television, so the two
  screens match exactly. A real box in the middle might guess better or
  worse. The point stands either way: whatever it got wrong stays wrong.
- **Every line of the picture is the same,** and the screens run slowly: a
  picture every four seconds in the side-by-side, where a real set paints
  about thirty a second.[@smpte170m p.8]
- **Where the two signals come from is left out.** A camera makes three
  signals, one for each of three colors, and turns them into brightness and
  a color signal.[@pritchard p.72; @tek-ntsc p.44] Appendix B1 has a little
  more on that.

## Reference values

| Quantity | Value | Source |
|---|---|---|
| What the two signals are | "a Y-signal, consisting of luminance + blanking + sync, and a C-signal, the same as the modulated chrominance signal of the composite video signal" | [@iec-60933-5] |
| What the connection is for | "the transfer of video signals between two pieces of equipment" | [@iec-60933-5] |
| Its name in the standard | "Y/C connector for video systems" | [@iec-60933-5] |
| Why it helps | "eliminating the interference between the two signals, which tends to occur in a composite video signal" | [@sony-pvm14l4 p.5] |
| The plug | "Y/C IN connector (4-pin mini-DIN)" | [@sony-pvm14l4 p.25] |
| The four pins | a signal pin and a "GND" pin for each of Y and C; in the drawing the two signal pins are the upper pair, color on the left | [@sony-pvm14l4 p.25] |
| Size of the brightness signal | "1 Vp-p, sync negative, 75 ohms" | [@sony-pvm14l4 p.25] |
| Size of the color signal | "286 mVp-p (NTSC)/ 300 mVp-p (PAL)", measured on the burst | [@sony-pvm14l4 p.25] |
| The same two sizes in the series' own units | the one-wire signal is 140 units from the bottom of a sync pulse to white, and "140 IRE units = 1.0 V p-p"; the burst is 40 units, and 40 / 140 = 0.286 | [@smpte170m p.19; @smpte170m p.8] |
| White and sync on that scale | white +0.714 V and sync −0.286 V, measured from the blanking level | [@smpte170m p.19] |
| The two wires in step | "Delay time between Y and C: within 0 ±100 nsec." | [@sony-pvm14l4 p.25] |
| What that monitor does with one wire | "a comb filter activates to make more accurate Y/C separation" | [@sony-pvm14l4 p.5] |
| The two sockets' names on a home recorder | "either VIDEO (composite) or S VIDEO (Y/C separate signals)" | [@jvc-hrs3800] |
| The two mistakes, by name | it "eliminates interference effects such as cross-color and cross-luminance" | [@pat-5032900] |
| A perfect guess does not exist | "Ideal separation is impossible" | [@watkinson p.34] |
| Fine detail read as color | "Herringbone suits and zebras at the right distance from the camera" | [@watkinson p.35] |
| How little timing error changes a color | "a signal time-base accuracy of a few nanoseconds" | [@ennes p.150] |
| Why one wire | "the addition of colour should not increase the bandwidth of the TV channel" | [@watkinson p.5] |
| A recorder keeps the two apart | "a luminance signal and a carrier chrominance signal are separated and then recorded on the magnetic tape", then "mixed or added to each other" on playback "to provide a composite color video signal" | [@pat-4922331] |
| What adding and splitting again costs | "the risk that the quality of the color video signal will be deteriorated in the course of the repeated separation and mixing together" | [@pat-4922331] |
| The two kept apart in a recorder's own specification | brightness: "Luminance FM recording"; the color is listed separately, recorded by another method | [@sony-svo9500] |
| The S | "a so-called S (super) output terminal arrangement"; an output connector "commonly called an", in its words, "S-terminal"; a format name "which stands for", again in its words, "super VHS" | [@pat-4922331; @pat-5032900] |
| The better picture of S-VHS belongs to the tape, not the cable | "horizontal resolution of 400 lines, comparing with the 230 lines of resolution of conventional VHS recordings" | [@jvc-hrs3800] |
| Two-wire and three-wire connections in the trade | "2-wire (Y/C) or 3-wire analog component systems"; "signals in NTSC, Y/B-Y/R-Y and Y/C formats" | [@tek-ntsc p.40] |
| Why color is sent with less detail | "we can't see fine detail nearly as well for changes in coloring as we can for changes in luminance" | [@tek-ntsc p.44] |
| Detail in the color signals | "less than 2 db down at 1.3 MHz" | [@smpte170m p.5] |
| Detail in broadcast brightness | "The composite signal should be band-limited to 4.2 MHz for broadcast." | [@watkinson p.11] |
| Color on one wire, and on home tape | "had to put narrow limits on color bandwidth. This was compounded by the ubiquitous VHS system." | [@sw-decoder p.1] |
| Color on a standard VHS tape | "approximately 500 kHz on both sides" of the frequency it is recorded at | [@pat-5606423] |
| What the simple guess costs the brightness | "removed chroma from the composite signal as well as removing high frequency luminance"; "the 3 MHz utilized in older TV receivers wherein a 3.58 MHz trap is used" | [@watkinson p.35; @pat-4845547] |
| The two jobs of taking one wire apart | "One is to separate the chrominance signal from the luminance; the other is to demodulate the chrominance into the original colour difference signals." | [@watkinson p.34] |
| Two color signals on one ripple | "maintained in phase quadrature (90 degrees apart) so the B-Y and R-Y information can be kept separated" | [@tek-ntsc p.45] |
| Three signals before any ripple | "luminance (Y) and color difference components (B-Y and R-Y)" | [@tek-ntsc p.44] |
| Where three signals are used | "Digital transmission, DVDs and Internet delivery all work in the component domain." | [@sw-decoder p.1] |
| A tape on one wire gets the simple guess | "Unstable signals such as from colour-under VCRs can only be separated with a notch filter." | [@watkinson p.36] |
| A decoder maker's advice | "A choice of Y/C input can help maintain the quality if the VTR is equipped with an S-VHS connector or equivalent Y/C feed." | [@sw-decoder p.2] |
| A recorder guesses too, when it records one wire | the color "is separated from the NTSC composite video signal by a 3.58 MHz bandpass filter or comb filter" | [@sencore-198] |
| The two are not perfectly apart on tape | "The lower frequencies of the luminance signal mix slightly with the down-converted chroma signal." | [@sencore-189] |
| Cleaning the color of a two-signal source | a comb "on the chroma channel alone, where it removes noise (and any luma left in the chroma)" | [@decode-orc-chroma-guide] |
| A tape's unsteady timing | "These sources can exhibit a far greater degree of instability" | [@sw-decoder p.2] |
| Checking that the two wires are in step | stripes of color "useful for chroma resolution and Y/C timing tests" | [@chart2 p.3] |

Page numbers are pages of the PDF files. The books, the booklets and the
SMPTE standard are in the project's reference library. The manuals, the
patents, the servicing notes, the software project's page and the IEC
catalog page were read on the web on 22 December 2026. What was read of
each, with every quotation checked against the text as fetched, is filed in
the reference index, most of it under `web_s_video` (see
`docs/reference_index.md`).

Three cautions about those sources. The IEC standard is sold, and only its
public abstract was read, so its own drawing and pin numbers are not used
here. Three of the patents (4,922,331, 5,032,900 and 5,606,423) and the
abstract could be read only through a fetching
tool and not downloaded, so their quotations were read twice but could not
be checked by program. And nothing here says who built the first S-Video
recorder or when it went on sale: the usual answer (JVC, in 1987) could not
be confirmed from a primary source, so the post says only what the patents
show: the idea had been put forward by June 1987.

The 0.286 volt on screen is not typed in. The model works it out from the
burst's size and the size of a volt in the signal's own units, and the tests
check it against the monitor's figure (`tests/test_svideo.py`).

## Rendering the video

```bash
./venv/bin/python viz/s_video.py --help
./venv/bin/python viz/s_video.py --quality draft          # a quick look at the whole video
./venv/bin/python viz/s_video.py --act 3 --stills-only --quality medium   # one act's stills, in seconds
./venv/bin/python viz/s_video.py --act 5 --picture 8      # the two screens side by side, more slowly
./venv/bin/python viz/s_video.py --ripples 60.5 --act 2   # a finer ripple: finer false color
./venv/bin/python viz/s_video.py --jobs 2                 # the full 1080p60 video
./venv/bin/python blogs/s_video/build_script.py           # rebuild script.md after a render
```

The narration script, timed to the video, is [`script.md`](script.md). The
design, the storyboard and the build plan are in
`viz/s_video_project_plan.md`.
