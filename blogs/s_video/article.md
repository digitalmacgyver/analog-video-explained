# S-Video: color on a wire of its own

*Analog video from the ground up, appendix D.*

[Appendix B](../ntsc_color/article.md) ended with a problem. A color picture
travels as one signal, brightness with a ripple of color added on top, and
the television has to pull the two apart again. Its simple way of doing so
paints color that was never sent. Appendix B listed three ways of dealing
with that. The third was not to add the two in the first place, and to give
each a wire of its own. That is S-Video, and it is the subject of this post.

The post walks through the animation [`s_video.mp4`](media/s_video.mp4). No
electronics background is needed, but it leans on appendix B: what the
ripple is, and what "false color" and "dots" are. By the end you will know
what is on each of the two wires, why the television's job becomes easy,
what the four pins of the plug are for, and what two wires cannot do.

The toy is the one from [part 1](../simple_cvbs_signals/article.md) and appendix B: a small picture drawn slowly,
with a color ripple much coarser than the real one so that it can be seen.
What was changed is listed under [What we simplified](#what-we-simplified).

## The same picture, down a different cable

![A television painting bands of false color where fine stripes were sent](media/stills/s_video_hook/01_false_color.png)

This is where appendix B left its television. The picture sent has fine
black-and-white stripes on the left and a green patch against a magenta one
on the right. The stripes come out as bands of color that nobody sent.

![The same picture arriving on two wires: the stripes are gray](media/stills/s_video_hook/02_a_different_cable.png)

Here is the same picture from the same source, down a different cable. The
stripes are stripes again. Nothing about the television's screen has
changed, and nothing about the picture. What changed is how the picture got
there: on two wires in place of one.

## Added together

![The two signals a color picture starts out as: brightness above, color below](media/stills/s_video_act1/02_the_color.png)

A color picture starts out as two signals.

The upper plot is the first: how bright the picture is, moment by moment
along one line. It is part 1's signal, sync pulse and all, without the
colorburst. You can see the fine stripes as a run of square steps, and then
two flat stretches where the green and magenta patches are. A
black-and-white set needs nothing else.

The lower plot is the second: the color. It is the ripple of appendix B, by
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
appendix B. Its name is **composite video**: composite means put together
out of parts.

Nothing has gone wrong yet. Every number in the middle plot is simply the
number above it plus the number below it.

## Guessed apart

![Only the sum is left](media/stills/s_video_act2/01_only_the_sum.png)

The trouble starts at the far end of the wire. The television is handed only
the sum. The two signals it was made from are gone, and a sum does not say
what it was the sum of. Seven might be three and four, or five and two.

So the television guesses. The simple guess, from appendix B, goes by speed:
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

## Two wires

Why were the two added in the first place? Only so that they would fit on
one wire, or, when the picture is broadcast, in one channel on the air. That
is a good reason over the air, where a channel is all a station has. It is
not much of a reason for the short cable between two boxes on the same
shelf. A cable can have two wires in it as easily as one.

![The sum has gone; the two signals each have a wire](media/stills/s_video_act3/02_two_wires.png)

So the two are never added. One wire carries the brightness, with the sync
pulses. The other carries the color, with its burst. These are the same two
plots that "Added together" began with, and the middle of the screen, where
the sum was, is empty.

![The picture painted from two wires matches the picture sent](media/stills/s_video_act3/04_nothing_to_pull_apart.png)

The television now has nothing to pull apart, so it makes no guess, and the
two mistakes of the guess cannot happen. The stripes are painted as stripes,
because the wire they arrive on carries nothing else. In the video you can
watch the lower screen being repainted row by row as the cable is changed,
the false color going as the dot passes.

The maker of one studio monitor put it this way in its instructions: the two
signals "can be input through this connector, eliminating the interference
between the two signals, which tends to occur in a composite video signal".

## The plug

![A drawing of the socket between the two signals it carries](media/stills/s_video_act4/03_the_sizes.png)

The cable ends in a small round plug with four pins. Two of them carry the
two signals. Each of the other two is the return for one of the signals: an
electrical signal needs a way out and a way back, and here each signal has
its own. There is a key at the bottom so that the plug goes in only one way
round. There is no pin for sound: the four are all spoken for.

On equipment the two signals are lettered **Y**, for brightness, and **C**,
for color. One home recorder's manual sets the two kinds of socket side by
side: "VIDEO (composite)" and "S VIDEO (Y/C separate signals)".

The two signals are not the same size. The brightness signal spans one volt
from the bottom of a sync pulse to white, the same as the one-wire signal
measured the same way. The color signal is smaller, and its size is given by its
burst, because the burst is the one part of it that is the same in every
picture: 0.286 volt from trough to crest.

One thing the two wires do not change: the color is still a ripple, and
which color it means is still told by its timing against the burst.
Everything appendix B said about timing still holds. An error of a few
billionths of a second in the ripple's timing is still an error in color,
whichever wire the ripple is on.

## Side by side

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
television to guess them apart once more. A recorder with an S-Video socket
skips both steps. How the recorder stores the two on tape is the subject of
[appendix F](../color_under/article.md).

That is also where the name comes from. The connection arrived in the late
1980s with a better home recorder format, S-VHS, whose S stood for "super".
A recorder maker's patent, first filed in June 1987, already speaks of "a
so-called S (super) output terminal". A television maker's, filed in 1990,
says the socket is commonly called an "S-terminal". The standard that
defines the connection, published in 1992, is titled for what it carries:
"Y/C connector for video systems".

## What the engineers call it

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
| the ripple's timing | its phase |
| how much fine detail a signal has room for | its bandwidth |
| a signal's return | its ground |
| the plug | a 4-pin mini-DIN connector |

## What we simplified

- **The ripple is fat.** The toy has 36½ ripples to a line, where the real
  signal has 227½. The false color on the left-hand screen is correspondingly
  coarse. Real false color appears only on detail about as fine as the real
  ripple: a striped shirt, a herringbone suit.
- **The one-wire television is the simplest there is.** It takes the average
  over one ripple as the brightness and the rest as color. Televisions with a
  comb filter ([appendix C](../comb_filters/article.md)) guess better. The monitor whose instructions are
  quoted above has one for its one-wire input, "to make more accurate Y/C
  separation". Two wires matter most to a set that guesses simply.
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
  above, each one's return beneath it. Pins are named by what they carry and
  not by number, because the standard that numbers them is sold and was not
  read for this post.
- **The sizes are the North American ones.** In the European system the
  color signal's burst is 0.3 volt.
- **The two wires must keep step with each other.** If the color arrived
  later than the brightness it would be painted to one side of where it
  belongs. The monitor quoted above asks for the two within a tenth of a
  millionth of a second of each other. The toy's two wires are exactly in
  step.
- **"One wire first" is tidier than life.** The toy splits the one-wire
  picture with the same simple guess as the left-hand television, so the two
  screens match exactly. A real box in the middle might guess better or
  worse. The point stands either way: whatever it got wrong stays wrong.
- **Every line of the picture is the same,** and the screens run slowly: a
  picture every four seconds in the side-by-side, where a real set paints
  about thirty a second.
- **Where the two signals come from is left out.** A camera makes three
  signals, one for each of three colors, and turns them into brightness and
  a color signal. Appendix B has a little more on that.

## The real numbers, and where they come from

| Quantity | Value | Source |
|---|---|---|
| What the two signals are | "a Y-signal, consisting of luminance + blanking + sync, and a C-signal, the same as the modulated chrominance signal of the composite video signal" | IEC 60933-5:1992, catalogue abstract (the standard itself was not read) |
| What the connection is for | "the transfer of video signals between two pieces of equipment" | same |
| Its name in the standard | "Y/C connector for video systems" | same |
| Why it helps | "eliminating the interference between the two signals, which tends to occur in a composite video signal" | Sony PVM-14L4 monitor, operating instructions (2001), p. 5 |
| The plug | "Y/C IN connector (4-pin mini-DIN)" | same, p. 25 |
| The four pins | a signal pin and a "GND" pin for each of Y and C | same, p. 25 |
| Size of the brightness signal | "1 Vp-p, sync negative, 75 ohms" | same, p. 25 |
| Size of the color signal | "286 mVp-p (NTSC)/ 300 mVp-p (PAL)", measured on the burst | same, p. 25 |
| The same two sizes in the series' own units | the one-wire signal is 140 units from the bottom of a sync pulse to white, and "140 IRE units = 1.0 V p-p"; the burst is 40 units, and 40 / 140 = 0.286 | SMPTE 170M-2004, p. 19 and p. 8 |
| The two wires in step | "Delay time between Y and C: within 0 ±100 nsec." | Sony PVM-14L4, p. 25 |
| What that monitor does with one wire | "a comb filter activates to make more accurate Y/C separation" | same |
| The two sockets' names on a home recorder | "either VIDEO (composite) or S VIDEO (Y/C separate signals)" | JVC HR-S3800U video recorder, instructions |
| The two mistakes, by name | it "eliminates interference effects such as cross-color and cross-luminance" | U.S. patent 5,032,900 (filed 30 April 1990) |
| A perfect guess does not exist | "Ideal separation is impossible" | Watkinson, *The Engineer's Guide to Decoding & Encoding* (1994), p. 34 |
| Fine detail read as color | "Herringbone suits and zebras at the right distance from the camera" | Watkinson, p. 35 |
| How little timing error changes a color | "a signal time-base accuracy of a few nanoseconds" | Ennes, *Television Broadcasting: Systems Maintenance* (1978), p. 150 |
| A recorder keeps the two apart | "a luminance signal and a carrier chrominance signal are separated and then recorded on the magnetic tape", then "mixed or added to each other" on playback "to provide a composite color video signal" | U.S. patent 4,922,331 (priority date 23 June 1987) |
| What adding and splitting again costs | "the risk that the quality of the color video signal will be deteriorated in the course of the repeated separation and mixing together" | same |
| The two kept apart in a recorder's own specification | brightness: "Luminance FM recording"; the color is listed separately, recorded by another method | Sony SVO-9500MDP video recorder, operating instructions |
| The S | "a so-called S (super) output terminal arrangement"; an output connector "commonly called an", in its words, "S-terminal"; a format name "which stands for", again in its words, "super VHS" | U.S. patent 4,922,331; U.S. patent 5,032,900 |
| The better picture of S-VHS belongs to the tape, not the cable | "horizontal resolution of 400 lines, comparing with the 230 lines of resolution of conventional VHS recordings" | JVC HR-S3800U, instructions |
| Two-wire connections in the trade | "2-wire (Y/C)" | Tektronix, *NTSC Video Measurements* (2003), p. 40 |

Page numbers are pages of the PDF files. The books and the SMPTE standard are
in the project's reference library. The manuals, the patents and the IEC
catalogue page were found on the web for this appendix. What was read of
each, with every quotation checked against the text as fetched, is filed in
the reference index under `web_s_video` (see `docs/reference_index.md`).

Three cautions about those sources. The IEC standard is sold, and only its
public abstract was read, so its own drawing and pin numbers are not used
here. The two patents and the abstract could be read only through a fetching
tool and not downloaded, so their quotations were read twice but could not
be checked by program. And nothing here says who built the first S-Video
recorder or when it went on sale: the usual answer (JVC, in 1987) could not
be confirmed from a primary source, so the post says only what the patents
show: the idea had been put forward by June 1987.

The 0.286 volt on screen is not typed in. The model works it out from the
burst's size and the size of a volt in the signal's own units, and the tests
check it against the monitor's figure (`tests/test_svideo.py`).

## Make it yourself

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
