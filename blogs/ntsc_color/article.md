# Color on one wire

*Analog video from the ground up, appendix B.*

[Part 1](../simple_cvbs_signals/article.md) built a television signal out of
one number: at each moment, how bright the dot on the screen should be. Part
2 put that signal on a tape, and [part 3](../time_base_correction/article.md) is about straightening out its timing
on the way back. None of them says a word about color, although a short
"colorburst" has sat at the start of every line since part 1 without being
explained.

This post walks through the animation
[`ntsc_color.mp4`](media/ntsc_color.mp4), which explains it. No electronics
background is needed. By the end you will know how a color picture rides on
the old black-and-white signal, what the colorburst is for, and why getting
the color back out again is harder than putting it in. That last problem is
taken further in [appendix C](../comb_filters/article.md) (comb filters) and [appendix D](../s_video/article.md) (S-Video).

The toy is the one from part 1: a single line of picture drawn slowly, half a
line each second. The color signal is drawn much coarser than the real one so
that it can be seen. What was changed is listed under
[What we simplified](#what-we-simplified).

## One wire, and it was full

![Color bars on the toy screen, in black and white](media/stills/ntsc_color_hook/01_how_bright.png)

A black-and-white television signal carries one number at a time. A color
picture needs three: how much red, how much green and how much blue. Color
television in the United States was approved in December 1953.
Black-and-white sets were already in use, so the new signal had to travel
down the same single wire, fit in the same broadcast channel, and still make
a proper picture on a set that knew nothing about color.

![The same bars in color](media/stills/ntsc_color_hook/02_color_on_the_same_wire.png)

## A ripple on top

![One line of color bars as a brightness signal: a staircase](media/stills/ntsc_color_act1/01_brightness.png)

Here is one line of a picture of colored bars, as part 1 would have sent it.
The signal steps down from bar to bar because each bar is a little darker
than the one before. The row under the plot is what a television paints from
it. With brightness alone, both televisions paint gray bars.

The engineers left that signal exactly as it was. They added the color as a
small, fast ripple riding on top of it.

![The same line with a ripple on each bar; the color row is now in color](media/stills/ntsc_color_act1/02_a_ripple_on_top.png)

The thin white line inside the ripple is the brightness signal, still there
and still the same staircase. A color television reads the ripple and paints
the bars in color. A black-and-white set was never built to look for a ripple,
so it paints the brightness and carries on as before. That is how the old sets
went on working.

The real ripple is far finer than the one drawn here. There are 227½ ripples
to every line of the picture, about three and a half million a second. The
toy has 36½ to a line.

## How big: how strong the color is

![A line that goes from gray to strong red: the ripple grows across it](media/stills/ntsc_color_act2/02_pale_to_strong.png)

Two things about a ripple can be changed without touching the brightness
under it. The first is its size.

This line starts gray and ends a strong red. The brightness is the same all
the way across, so the black-and-white row is one flat gray. Only the ripple
changes: none at all at the left, small in the middle, big at the right. No
ripple means no color. The bigger the ripple, the stronger the color.

## When: which color

The second thing is the ripple's timing: when its crests come.

Timing has to be measured against something. That is what the colorburst is
for. Every line begins, just after the sync pulse, with a short burst of bare
ripple, the same every time.

![The burst at the start of the line, framed](media/stills/ntsc_color_act3/02_the_burst.png)

The television keeps a steady ripple of its own going, and uses each burst to
keep it exactly in step. For the rest of the line it compares the ripple that
arrives with its own.

![Close-up: the arriving ripple against the television's own, under a band of color](media/stills/ntsc_color_act3/05_where_the_crest_falls.png)

The lower panel is a close-up of that comparison. The gray curve is the
television's own ripple. The amber curve is the ripple arriving at this
moment. The band of color runs from one crest of the television's ripple to
the next, and the little pointer marks where the crest of the arriving ripple
falls. Where it falls is the color. A crest that arrives just after the
television's own means yellow. A little later is red, later still magenta,
then blue, cyan and green, and a whole cycle late is back where it started.

On this line the ripple arrives steadily later from left to right, so the row
runs through every color in turn while the ripple stays the same size.

![The color bars again, with the pointer on red](media/stills/ntsc_color_act3/06_the_bars_again.png)

The color bars use both at once. Each bar's ripple has its own size and its
own timing.

## Getting it back out

Putting the two together was the easy half. The television is handed one
signal, brightness and ripple added together, and has to work out which part
was which.

![The picture sent, and its signal](media/stills/ntsc_color_act4/01_the_picture_sent.png)

This picture is chosen to make that hard. On the left are fine black-and-white
stripes with no color in them. On the right a green patch sits against a
magenta one.

The simplest way to split the signal is by speed. Whatever changes slowly is
taken as brightness. The fast ripple is taken as color.

![The signal, what is taken as brightness, and what is taken as color](media/stills/ntsc_color_act4/03_the_simple_way.png)

On the green and magenta patches this works: the ripple comes out in the
bottom plot and a flat brightness in the middle one. But look at the stripes.
Fine stripes change fast too, nearly as fast as the ripple. The simple method
cannot tell them from ripple, so most of each stripe ends up in the bottom
plot, as color.

![The picture painted: the stripes have turned into bands of false color](media/stills/ntsc_color_act4/04_false_color.png)

The television then paints color that was never sent, and the stripes
themselves are smeared. This is the shimmer of colors you may have seen on a
striped shirt or a tweed jacket on an old television.

The second failure is at the line where green meets magenta. The ripple
changes suddenly there, and for a moment a piece of it is left behind in the
brightness. The screen shows it as a dot, brighter or darker than it should
be.

![At speed: the large copy of the painted picture](media/stills/ntsc_color_act4/06_at_speed.png)

Run faster, the false color shimmers and the dots flicker, because the ripple
turns upside down from one line to the next and from one picture to the next.
That flip was designed in. It makes whatever ripple a black-and-white set
does show cancel out to the eye. It is also the opening that better
televisions use to separate the two.

There are three ways of dealing with the problem.

![The three ways out](media/stills/ntsc_color_act4/09_two_wires.png)

- **Smooth away everything fast.** A simple filter keeps the ripple out of the
  brightness, and the fine detail of the picture goes with it. Early sets did
  this, and their pictures were soft.
- **Compare each line with the next.** The picture hardly changes from one
  line to the next, but the ripple has turned over. Add two lines and the
  ripple cancels; subtract them and the picture cancels. This is a comb
  filter, the subject of appendix C.
- **Never mix them.** Keep brightness on one wire and color on another all
  the way from the player to the television. This is S-Video, the subject of
  [appendix D](../s_video/article.md).

## Timing is color

One consequence ties this appendix back to the main story.

![The ripple arriving a tenth of a cycle late: the row has turned pink](media/stills/ntsc_color_act5/02_late.png)

Which color a television paints depends on when the ripple's crests arrive.
So an error in timing is an error in color. Here the picture is one flat
orange. Its ripple is made to arrive a tenth of a cycle late, and then a
tenth of a cycle early. Nothing else about the signal changes, and you would
be hard put to see the difference in the plot. But the row goes from orange
to pink, and then to yellow.

![The ripple arriving a tenth of a cycle early: the row has turned yellow](media/stills/ntsc_color_act5/04_early.png)

In the real signal one ripple lasts 279 billionths of a second. A color is
visibly wrong when the timing is off by about a thirty-sixth of that: roughly
eight billionths of a second.

[Part 2](../helical_scan_timing/article.md) showed a tape machine whose
timing wanders. No spinning drum can be held anywhere near that steady: the
steadiness color needs is, in the words of the engineers who built the
machines, "orders of magnitude greater than an electromechanical servo can
deliver". So color on tape needed tricks of its own, on top of the time base
corrector of part 3.

## What the engineers call it

The video uses plain words. If you read further you will meet these:

| In the video | The engineers' word |
|---|---|
| brightness | luminance, or luma; written Y |
| the ripple | the color subcarrier |
| the color part of the signal | chrominance, or chroma; written C |
| how big the ripple is | its amplitude; it carries the color's saturation |
| when its crests come | its phase; it carries the color's hue |
| the burst of bare ripple | the colorburst, or burst |
| the whole signal on one wire | composite video, or CVBS |
| pulling the two apart | Y/C separation |
| color that was never sent | cross-color |
| ripple left in the brightness | cross-luminance; when it moves, dot crawl |
| the simple way | a notch filter or low-pass filter |

Inside the ripple the color travels as two numbers at once, one a quarter of
a cycle behind the other. Engineers call that quadrature modulation and draw
it on a dial called a vectorscope. Size and timing, as used here, are the
same information read off that dial.

## What we simplified

- **The ripple is fat.** The toy has 36½ ripples to a line, where the real
  signal has 227½. Everything that follows from the ripple's size is fat too:
  real false color and real dots are much finer.
- **The burst is short.** The toy's burst is 2 ripples long. The real one is
  9. It is the same height.
- **The black-and-white television is too good.** A real one does show the
  ripple, as a faint pattern of fine dots, where colors are strong. The
  ripple was designed so that those dots cancel from line to line and are
  hard to see. Drawn at the toy's scale they would be bold stripes, so the
  toy's black-and-white row paints the brightness alone.
- **The color television in the first three acts is perfect.** It is handed
  the answer. Only "Getting it back out" makes a television work it out from
  the signal.
- **The simple method is the simplest that works.** It takes the average over
  exactly one ripple as the brightness, and whatever is left as the color.
  Real simple receivers used filters with other shapes, and they also kept
  less of the color's detail than of the brightness's. The two failures are
  the same.
- **The close-up stands still.** Both ripples are racing by. The panel draws
  them as the television sees them, against its own ripple.
- **The timing error is tidy.** In "Timing is color" the picture's ripple
  slides slowly late and early while the burst stays put. A real tape's error
  is neither slow nor tidy. And the slip in the brightness that would go with
  it is too small to draw.
- **Every line of the picture is the same.** Real pictures change from line
  to line, which matters a great deal to the comb filter of appendix C.
- **The opening's screen runs at about a picture a second,** so that the dot
  can be seen painting it. A real set paints about thirty.
- **The colors are the ones a camera sends.** How a camera and a screen deal
  with brightness in between (gamma) is left out.

## The real numbers, and where they come from

| Quantity | Value | Source |
|---|---|---|
| Color added so that black-and-white sets ignore it | "is added in such a way that it is ignored by a black-and-white receiver" | Pritchard, "U.S. color television fundamentals: a review", *RCA Engineer* (1977), p. 73 |
| Approval and start of service | approved 17 December 1953; service from 23 January 1954 | same, p. 67 |
| The ripple's rate | 3.579545 million cycles a second | SMPTE 170M-2004, p. 7 |
| Ripples to a line | 227½ | SMPTE 170M-2004, p. 8 |
| Why the odd half | the ripple "reverses every line", which makes it less visible on black-and-white sets | Grass Valley Group, *NTSC Studio Timing* (1988), p. 24 |
| Brightness from red, green and blue | 0.299 red + 0.587 green + 0.114 blue | SMPTE 170M-2004, p. 4 |
| How the ripple is made from a color | the formula on p. 7, with the factors on p. 16 | SMPTE 170M-2004 |
| The color bars: brightness, ripple size and timing of each | Table 3; for example red is 28.2 units of brightness with a ripple of 87.7 units from trough to crest | SMPTE 170M-2004, p. 18 |
| Size is strength, timing is which color | "the chroma amplitude which is proportional to the saturation, and the angle is the phase" | Watkinson, *The Engineer's Guide to Decoding & Encoding* (1994), p. 9 |
| The colorburst | 9 ripples, 40 units from trough to crest, after every sync pulse | SMPTE 170M-2004, pp. 8-9 |
| What the burst is for | "it is necessary to send a reference subcarrier separately. This is the purpose of the burst"; the receiver "synchronises to the burst" | Watkinson, p. 10 |
| Perfect separation is impossible | "Ideal separation is impossible and there is always some crosstalk." | Watkinson, p. 34 |
| The simple way, and its soft picture | a filter that "removed chroma from the composite signal as well as removing high frequency luminance. The resulting picture was quite soft" | Watkinson, p. 35 |
| Fine detail read as color | "Herringbone suits and zebras at the right distance from the camera" | Watkinson, p. 35 |
| The two faults' names | "cross-color" and "cross-luma" | Schiller, *The Use of Ultimate Quality Composite Decoding* (Snell & Wilcox), p. 4 |
| Dots where colors meet | "The dots are quite apparent at color-bar transitions" | Ennes, *Television Broadcasting: Systems Maintenance* (1978), p. 167 |
| Comparing lines | "The delays needed are of one line period" | Watkinson, p. 38 |
| Brightness and color on two wires | "2-wire (Y/C)" systems; "an S-VHS connector or equivalent Y/C feed" | Tektronix, *NTSC Video Measurements* (2003), p. 40; Schiller, p. 2 |
| One ripple lasts | 279.37 billionths of a second; one degree of it is 0.776 | Grass Valley Group, p. 30 |
| How much timing error shows | "Hue error becomes noticeable at ±10°"; "a signal time-base accuracy of a few nanoseconds" | Ennes, p. 150 |
| Tape cannot hold it | "The stability required of the color subcarrier is orders of magnitude greater than an electromechanical servo can deliver." | Ampex, *Videotape Recording* (1986), p. 78 |

Page numbers are pages of the PDF files in the project's reference library.

"Roughly eight billionths of a second" is arithmetic on two of those rows: ten
degrees at 0.776 billionths of a second a degree is 7.76. Ten degrees is a
thirty-sixth of a cycle. The toy's slip of a tenth of a cycle is 36 degrees,
made large so that the change of color cannot be missed.

The model in the animation is tested against the standard's own table of
color bars, to four decimal places (`tests/test_color.py`).

The project's reference index (see `docs/reference_index.md`) has the page
text behind each of these. S-Video itself is sourced in
[appendix D](../s_video/article.md) (`web_s_video` in the index).

## Make it yourself

```bash
./venv/bin/python viz/ntsc_color.py --help
./venv/bin/python viz/ntsc_color.py --quality draft          # a quick look at the whole video
./venv/bin/python viz/ntsc_color.py --act 4 --stills-only --quality medium   # one act's stills, in seconds
./venv/bin/python viz/ntsc_color.py --act 5 --slip 0.2       # a bigger timing error
./venv/bin/python viz/ntsc_color.py --ripples 60.5 --act 1   # a finer ripple
./venv/bin/python viz/ntsc_color.py --jobs 2                 # the full 1080p60 video
./venv/bin/python blogs/ntsc_color/build_script.py           # rebuild script.md after a render
```

The narration script, timed to the video, is [`script.md`](script.md). The
design, the storyboard and the build plan are in
`viz/ntsc_color_project_plan.md`.
