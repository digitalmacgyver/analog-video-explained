# Color and brightness on one wire

*Analog video from the ground up, appendix B1.*

[Part 1](../simple_cvbs_signals/article.md) built a television signal out of
one number: at each moment, how bright the dot on the screen should be. Part
2 put that signal on a tape, and [part 3](../time_base_correction/article.md) is about straightening out its timing
on the way back. None of them says a word about color, although a short
"colorburst" has sat at the start of every line since part 1 without being
explained.

The video at the top of this page explains it. No electronics
background is needed. By the end you will know how a color picture rides on
the old black-and-white signal, what the colorburst is for, and why getting
the color back out again is harder than putting it in. That last problem is
taken further in [appendix B2](../comb_filters/article.md) (comb filters) and [appendix B3](../s_video/article.md) (S-Video).

The page then goes a step further than the video.
[The NTSC color signal in detail](#the-ntsc-color-signal-in-detail) gives the ripple's real frequency and says how
it was chosen, measures the colorburst, shows how one ripple carries two
color signals at once, and says why televisions had a hue control.
{{page numbers "NTSC in numbers"}} keeps the figures on one page.

The toy is the one from part 1: a single line of picture drawn slowly, half a
line each second. The color signal is drawn much coarser than the real one so
that it can be seen. What was changed is listed under
[Simplifications in the video](#simplifications-in-the-video).

## The constraint: color in a black-and-white channel

![Color bars on the toy screen, in black and white](media/stills/ntsc_color_hook/01_how_bright.png)

A black-and-white television signal carries one number at a time. A color
picture needs three: how much red, how much green and how much
blue.[@pritchard p.72] Color
television in the United States was approved in December 1953.[@pritchard p.67]
Black-and-white sets were already in use, so the new signal had to travel
down the same single wire, fit in the same broadcast channel, and still make
a proper picture on a set that knew nothing about
color.[@watkinson p.5; @pritchard p.72]

![The same bars in color](media/stills/ntsc_color_hook/02_color_on_the_same_wire.png)

## The color subcarrier: a ripple added to the brightness

![One line of color bars as a brightness signal: a staircase](media/stills/ntsc_color_act1/01_brightness.png)

Here is one line of a picture of colored bars, as part 1 would have sent it.
The signal steps down from bar to bar because each bar is a little darker
than the one before. The row under the plot is what a television paints from
it. With brightness alone, both televisions paint gray bars.

The engineers left that signal exactly as it was. They added the color as a
small, fast ripple riding on top of it.[@pritchard p.73; @smpte170m p.5]

![The same line with a ripple on each bar; the color row is now in color](media/stills/ntsc_color_act1/02_a_ripple_on_top.png)

The thin white line inside the ripple is the brightness signal, still there
and still the same staircase. A color television reads the ripple and paints
the bars in color. A black-and-white set was never built to look for a ripple,
so it paints the brightness and carries on as before. That is how the old sets
went on working.[@tek-ntsc p.44]

The real ripple is far finer than the one drawn here. There are 227½ ripples
to every line of the picture, about three and a half million a
second.[@smpte170m pp.7-8] The
toy has 36½ to a line.

## Ripple size: the strength of the color (saturation)

![A line that goes from gray to strong red: the ripple grows across it](media/stills/ntsc_color_act2/02_pale_to_strong.png)

Two things about a ripple can be changed without touching the brightness
under it. The first is its size.

This line starts gray and ends a strong red. The brightness is the same all
the way across, so the black-and-white row is one flat gray. Only the ripple
changes: none at all at the left, small in the middle, big at the right. No
ripple means no color. The bigger the ripple, the stronger the
color.[@smpte170m p.5; @watkinson p.9]

## Ripple timing: which color (hue), and the colorburst

The second thing is the ripple's timing: when its crests come.

Timing has to be measured against something. That is what the colorburst is
for. Every line begins, just after the sync pulse, with a short burst of bare
ripple, the same every time.[@smpte170m p.8]

![The burst at the start of the line, framed](media/stills/ntsc_color_act3/02_the_burst.png)

The television keeps a steady ripple of its own going, and uses each burst to
keep it exactly in step. For the rest of the line it compares the ripple that
arrives with its own.[@watkinson p.10]

![Close-up: the arriving ripple against the television's own, under a band of color](media/stills/ntsc_color_act3/05_where_the_crest_falls.png)

The lower panel is a close-up of that comparison. The gray curve is the
television's own ripple. The amber curve is the ripple arriving at this
moment. The band of color runs from one crest of the television's ripple to
the next, and the little pointer marks where the crest of the arriving ripple
falls. Where it falls is the color. A crest that arrives just after the
television's own means yellow. A little later is red, later still magenta,
then blue, cyan and green, and a whole cycle late is back where it
started.[@ennes p.151; @smpte170m p.18]

On this line the ripple arrives steadily later from left to right, so the row
runs through every color in turn while the ripple stays the same size.

![The color bars again, with the pointer on red](media/stills/ntsc_color_act3/06_the_bars_again.png)

The color bars use both at once. Each bar's ripple has its own size and its
own timing.

## Decoding: separating color from brightness

Putting the two together was the easy half. The television is handed one
signal, brightness and ripple added together, and has to work out which part
was which.

![The picture sent, and its signal](media/stills/ntsc_color_act4/01_the_picture_sent.png)

This picture is chosen to make that hard. On the left are fine black-and-white
stripes with no color in them. On the right a green patch sits against a
magenta one.

The simplest way to split the signal is by speed. Whatever changes slowly is
taken as brightness. The fast ripple is taken as color.[@sw-decoder p.4]

![The signal, what is taken as brightness, and what is taken as color](media/stills/ntsc_color_act4/03_the_simple_way.png)

On the green and magenta patches this works: the ripple comes out in the
bottom plot and a flat brightness in the middle one. But look at the stripes.
Fine stripes change fast too, nearly as fast as the ripple. The simple method
cannot tell them from ripple, so most of each stripe ends up in the bottom
plot, as color.

![The picture painted: the stripes have turned into bands of false color](media/stills/ntsc_color_act4/04_false_color.png)

The television then paints color that was never sent, and the stripes
themselves are smeared. This is the shimmer of colors you may have seen on a
striped shirt or a tweed jacket on an old television.[@watkinson p.35]

The second failure is at the line where green meets magenta. The ripple
changes suddenly there, and for a moment a piece of it is left behind in the
brightness. The screen shows it as a dot, brighter or darker than it should
be.[@watkinson p.34; @ennes p.167]

![At speed: the large copy of the painted picture](media/stills/ntsc_color_act4/06_at_speed.png)

Run faster, the false color shimmers and the dots flicker, because the ripple
turns upside down from one line to the next and from one picture to the
next.[@gvg p.24]
That flip was designed in. It makes whatever ripple a black-and-white set
does show cancel out to the eye.[@watkinson p.26] It is also the opening that better
televisions use to separate the two.

There are three ways of dealing with the problem.

![The three ways out](media/stills/ntsc_color_act4/09_two_wires.png)

- **Smooth away everything fast.** A simple filter keeps the ripple out of the
  brightness, and the fine detail of the picture goes with it. Early sets did
  this, and their pictures were soft.[@watkinson p.35]
- **Compare each line with the next.** The picture hardly changes from one
  line to the next, but the ripple has turned over. Add two lines and the
  ripple cancels; subtract them and the picture cancels. This is a comb
  filter, the subject of appendix B2.[@watkinson pp.37-38]
- **Never mix them.** Keep brightness on one wire and color on another all
  the way from the player to the television. This is S-Video, the subject of
  [appendix B3](../s_video/article.md).[@sw-decoder p.2]

## Timing errors become color errors

One consequence ties this appendix back to the main story.

![The ripple arriving a tenth of a cycle late: the row has turned pink](media/stills/ntsc_color_act5/02_late.png)

Which color a television paints depends on when the ripple's crests arrive.
So an error in timing is an error in color. Here the picture is one flat
orange. Its ripple is made to arrive a tenth of a cycle late, and then a
tenth of a cycle early. Nothing else about the signal changes, and you would
be hard put to see the difference in the plot. But the row goes from orange
to pink, and then to yellow.

![The ripple arriving a tenth of a cycle early: the row has turned yellow](media/stills/ntsc_color_act5/04_early.png)

In the real signal one ripple lasts 279 billionths of a
second.[@gvg p.30] A color is
visibly wrong when the timing is off by about a thirty-sixth of that: roughly
eight billionths of a second.[@ennes p.150]

[Part 2](../helical_scan_timing/article.md) showed a tape machine whose
timing wanders. No spinning drum can be held anywhere near that steady: the
steadiness color needs is, in the words of the engineers who built the
machines, "orders of magnitude greater than an electromechanical servo can
deliver".[@ampex1986 p.78] So color on tape needed tricks of its own, on top of the time base
corrector of part 3.

## The NTSC color signal in detail

The video shows how the color rides on the brightness. This part gives the
real sizes and the engineers' names.

### Subcarrier frequency

The ripple (engineers call it the **color subcarrier**) runs at
3.579545 MHz: about 3.58 million cycles a second. The standard gives it as
an exact fraction, 63/88 of 5 MHz, held within 10 Hz.[@smpte170m p.7]

The line rate is then defined from it, as 2/455 of the ripple's frequency.
That puts exactly 227½ ripples in every line.[@smpte170m p.8] The half was
the point: the ripple was to be "an odd multiple of one-half horizontal line
frequency".[@pritchard p.76] [Appendix B2](../comb_filters/article.md) shows
what the half makes possible.

Why so high, near 3.6 MHz? A fast ripple makes "a fine interference pattern
having low visibility". And the color still had room to spread about 0.5 MHz
to either side of it, clear of the sound, which a broadcast channel carries
at 4.5 MHz.[@pritchard p.77] Fitting the ripple in moved the line rate a
little, from black-and-white television's 15,750 lines a
second.[@att1963 pp.11-12; @pritchard p.77]
[Part 1](../simple_cvbs_signals/article.md) and
[appendix C](../rf_broadcast/article.md) tell that story.

### The colorburst

The burst is 9 cycles of the ripple, give or take one.[@smpte170m p.9] From
trough to crest it is as tall as the sync pulse is deep: 40 IRE, on the
scale where white is 100.[@smpte170m p.8; @att1963 p.11] It starts 19 cycles
after the leading edge of the sync pulse, which is 5.3 µs (millionths of a
second), and lasts 2.5 µs.[@smpte170m pp.9-10; @tek-tv p.73; @gvg p.30]
Every line has one except the nine lines of vertical
sync.[@smpte170m p.9]

Why send it at all? The ripple in the picture cannot be its own reference.
Wherever the picture is gray, the ripple shrinks to
nothing.[@smpte170m p.5] In one textbook's words, "it is necessary to send a
reference subcarrier separately."[@watkinson p.10] A television's oscillator
locks to each burst and "continues to run for the rest of the
line".[@watkinson p.10]

### Two color signals on one subcarrier

A color takes three numbers, and brightness is one. For the other two the
engineers chose blue minus brightness and red minus brightness, written B−Y
and R−Y and called **color-difference
signals**.[@smpte170m p.4; @watkinson p.8] Green is
not sent: a television works it out from the other three.[@pritchard p.76]

To put both on one ripple, take two ripples of the same frequency, a quarter
of a cycle apart. Make one as big as B−Y and the other as big as R−Y, and
add them. Engineers call this **quadrature modulation**.[@watkinson p.10]
The sum is a single ripple whose size and timing depend on both. A map gives
the idea: a place can be given as so far east and so far north, or as a
distance and a heading. B−Y and R−Y are the first way, size and timing the
second.[@watkinson p.9] A television gets the two back because, when one of
the two ripples "reaches its peak, the other is passing through
zero."[@watkinson p.10]

The eye sees less detail in color than in brightness, so the color is sent
with less.[@tek-ntsc pp.44-45] The standard smooths both color signals to
about 1.3 MHz, where broadcast brightness runs to 4.2 MHz.[@smpte170m p.5]
The 1953 standard turned the pair by 33 degrees to make two signals called
**I** and **Q**, and held Q, which runs from green to purple, to about
0.5 MHz.[@smpte170m p.17; @eg27 p.4; @pritchard p.73] Many sets ignored the
difference, and the rule was later dropped.[@watkinson p.12]

### Brightness as a weighted sum of red, green and blue

```
Y = 0.299 R + 0.587 G + 0.114 B
```

Y is the brightness, and R, G and B are the red, green and blue signals. The
weights are exact.[@smpte170m p.4] They are unequal because the eye is:
green gives about 59% of the brightness of white, red about 30% and blue
about 11%. That is why color bars make a staircase of unequal
steps.[@tek-ntsc p.44] Yellow is red and green together, so it has 0.886 of
white's brightness. Blue alone has 0.114.

### Signal limits with color added

With color added, the signal swings past white and past black. On a strong
yellow the crests rise above white,
and on a strong red or blue the troughs fall below
black.[@smpte170m p.17] At full size the ripple would have swung the signal
from about −66 IRE to +173 IRE, more than the transmitters and sets of the
day could take. So both color signals are scaled down before they go onto
the ripple: B−Y to 0.492 of its size and R−Y to
0.877.[@smpte170m p.16] The strongest color bars then reach 130.8 IRE at the
top and −23.3 IRE at the bottom.[@smpte170m p.17]

### Hue errors and the hue control

Televisions had a hue control because which color is painted (engineers
call it the **hue**) depends on very fine timing. Engineers measure the ripple's timing in degrees, 360 to a
cycle, and one degree is 0.776 ns (billionths of a second).[@gvg p.30] An
error of 10 degrees is enough to notice.[@ennes p.150] In a studio a foot of
cable is about 2 degrees, so cables carrying color were cut to the same
length.[@ennes p.221]

Over the air it was harder. A reflected copy of the signal adds to the
direct one and shifts the hue, differently for each
station.[@watkinson p.12; @ennes p.151] The hue control let the viewer put
it right: it shifts the television's own ripple against the burst, which
turns every color in the picture by the same
amount.[@watkinson p.46; @pritchard p.76; @ennes p.153]

But where the ripple's timing changes with the brightness it rides on
(**differential phase**), "there is no correct setting for the hue
control".[@watkinson p.12] The later European system, PAL, was designed to
need no hue control.[@watkinson p.7; @watkinson p.12]

## Glossary

The video uses plain words. If you read further you will meet these:

| In the video | The engineers' word |
|---|---|
| brightness | luminance, or luma; written Y |
| the ripple | the color subcarrier |
| the color part of the signal | chrominance, or chroma; written C |
| how big the ripple is | amplitude; the ripple's amplitude carries the color's saturation |
| when its crests come | phase; the ripple's phase carries the color's hue |
| the burst of bare ripple | the colorburst, or burst |
| the whole signal on one wire | composite video, or CVBS |
| pulling the two apart | Y/C separation |
| color that was never sent | cross-color |
| ripple left in the brightness | cross-luminance; when it moves, dot crawl |
| the simple way | a notch filter or low-pass filter |

Inside the ripple the color travels as two numbers at once, one a quarter of
a cycle behind the other. Engineers call that quadrature modulation and draw
it on a dial called a vectorscope.[@watkinson pp.8-10; @tek-ntsc p.17] Size
and timing, as used here, are the same information read off that dial.
[Two color signals on one subcarrier](#two-color-signals-on-one-subcarrier)
has more.

## Simplifications in the video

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
  the answer. Only the act "Getting it back out" makes a television work it out from
  the signal.
- **The simple method is the simplest that works.** It takes the average over
  exactly one ripple as the brightness, and whatever is left as the color.
  Real simple receivers used filters with other shapes, and they also kept
  less of the color's detail than of the brightness's. The two failures are
  the same.
- **The close-up stands still.** Both ripples are racing by. The panel draws
  them as the television sees them, against its own ripple.
- **The timing error is tidy.** In the act "Timing is color" the picture's ripple
  slides slowly late and early while the burst stays put. A real tape's error
  is neither slow nor tidy. And the slip in the brightness that would go with
  it is too small to draw.
- **Every line of the picture is the same.** Real pictures change from line
  to line, which matters a great deal to the comb filter of appendix B2.
- **The opening's screen runs at about a picture a second,** so that the dot
  can be seen painting it. A real set paints about thirty.
- **The colors are the ones a camera sends.** How a camera and a screen deal
  with brightness in between (gamma) is left out.

## Reference values

| Quantity | Value | Source |
|---|---|---|
| Color added so that black-and-white sets ignore it | "is added in such a way that it is ignored by a black-and-white receiver" | [@pritchard p.73] |
| Approval and start of service | approved 17 December 1953; service from 23 January 1954 | [@pritchard p.67] |
| The ripple's frequency | 3.579545 MHz, which is 63/88 of 5 MHz, held within 10 Hz | [@smpte170m p.7] |
| Lines a second | 15,734.26, which is 2/455 of the ripple's frequency | [@smpte170m p.8; @pritchard p.77] |
| Lines a second before color | "the nominal value of 15,750 cycles per second" | [@att1963 p.12] |
| Ripples to a line | 227½ | [@smpte170m p.8] |
| Why the odd half | the ripple "reverses every line", which makes it less visible on black-and-white sets | [@gvg p.24] |
| The half was chosen | "an odd multiple of one-half horizontal line frequency" | [@pritchard p.76] |
| Why near 3.6 MHz | "a fine interference pattern having low visibility"; "about 0.5 MHz" of room for the color on each side, short of the sound at 4.5 MHz | [@pritchard p.77] |
| Brightness from red, green and blue | 0.299 red + 0.587 green + 0.114 blue; the three weights "are precise values" | [@smpte170m p.4] |
| What the eye makes of each | green "about 59%" of the brightness of white, red "about 30%", blue "only about 11%" | [@tek-ntsc p.44] |
| The two color signals | B−Y and R−Y, the "color-difference signals" | [@smpte170m p.4] |
| Two signals on one ripple | two modulators "supplied with the same carriers except that one has been phase shifted by 90 degrees" | [@watkinson p.10] |
| How the ripple is made from a color | the formula on p. 7; before it, B−Y is scaled to 0.492 of its size and R−Y to 0.877 | [@smpte170m p.7; @smpte170m p.16] |
| The ripple at full size | a signal swinging from about −66 IRE to +173 IRE, which "would not have been compatible with transmitters and receivers existing at the time" | [@smpte170m p.16] |
| How far the ripple swings | on full-strength color bars, up to 130.8 IRE and down to −23.3 IRE | [@smpte170m p.17] |
| The color bars: brightness, ripple size and timing of each | Table 3; for example red is 28.2 IRE of brightness with a ripple of 87.7 IRE from trough to crest | [@smpte170m p.18] |
| Size is strength, timing is which color | "the chroma amplitude which is proportional to the saturation, and the angle is the phase" | [@watkinson p.9] |
| Which color comes when | after the burst: yellow 12.9°, red 76.6°, magenta 119.2°, blue 192.9°, cyan 256.6°, green 299.2° | [@ennes p.151] |
| The colorburst | 9 ripples, give or take one, and 40 IRE from trough to crest, on every line but the nine of vertical sync | [@smpte170m pp.8-9] |
| The burst in older books | "eight or nine cycles" in a review of 1977, and the same in a handbook of 1963 | [@pritchard p.73; @att1963 p.11] |
| Where the burst starts | 19 ripples after the leading edge of the sync pulse, which is 5.3 µs | [@smpte170m pp.9-10; @tek-tv p.73] |
| How long the burst lasts | 2.5 µs | [@gvg p.30] |
| The burst is as tall as sync is deep | "The peak-to-peak amplitude of the color burst should be the same as the amplitude of the horizontal sync pulse" | [@att1963 p.11] |
| What the burst is for | "it is necessary to send a reference subcarrier separately. This is the purpose of the burst"; the receiver "synchronises to the burst" | [@watkinson p.10] |
| No ripple on gray | the two color signals on the ripple "reduce to zero when the G B R input signals are of equal amplitude" | [@smpte170m p.5] |
| Detail kept in the color | both color signals "less than 2 db down at 1.3 MHz"; brightness for broadcast "typically 4.2 MHz" | [@smpte170m p.5] |
| I and Q | the pair turned by 33°; in 1953 Q was held to "0.5 MHz less than 6 dB down". One review gives "about 0.6 MHz" for Q, and "about 1.5 MHz" for I where the standard has 1.3 MHz | [@smpte170m p.17; @eg27 p.4; @pritchard p.73] |
| Sets that ignored the difference | "many set manufacturers ignored the extra bandwidth" | [@watkinson p.12] |
| Perfect separation is impossible | "Ideal separation is impossible and there is always some crosstalk." | [@watkinson p.34] |
| The simple way, and its soft picture | a filter that "removed chroma from the composite signal as well as removing high frequency luminance. The resulting picture was quite soft" | [@watkinson p.35] |
| Fine detail read as color | "Herringbone suits and zebras at the right distance from the camera" | [@watkinson p.35] |
| The two faults' names | "cross-color" and "cross-luma" | [@sw-decoder p.4] |
| Dots where colors meet | "The dots are quite apparent at color-bar transitions" | [@ennes p.167] |
| Comparing lines | "The delays needed are of one line period" | [@watkinson p.38] |
| Brightness and color on two wires | "2-wire (Y/C)" systems; "an S-VHS connector or equivalent Y/C feed" | [@tek-ntsc p.40; @sw-decoder p.2] |
| One ripple lasts | 279.37 billionths of a second; one degree of it is 0.776 | [@gvg p.30] |
| How much timing error shows | "Hue error becomes noticeable at ±10°"; "a signal time-base accuracy of a few nanoseconds" | [@ennes p.150] |
| A foot of cable | "about 2° of phase shift per foot of cable at 3.58 MHz" | [@ennes p.221] |
| Why sets had a hue control | "receivers needed a hue control to compensate"; reflections "can require the viewer to readjust his receiver with every station change" | [@watkinson p.7; @ennes p.151] |
| What the hue control does | "The hue control changes the phase of the local oscillator with respect to burst." | [@watkinson p.46] |
| How far it turns | "a range of at least ±70°" | [@ennes p.153] |
| What it cannot cure | "there is no correct setting for the hue control; it depends on the brightness" | [@watkinson p.12] |
| Tape cannot hold it | "The stability required of the color subcarrier is orders of magnitude greater than an electromechanical servo can deliver." | [@ampex1986 p.78] |

"Roughly eight billionths of a second" is arithmetic on two of those rows: ten
degrees at 0.776 billionths of a second a degree is 7.76. Ten degrees is a
thirty-sixth of a cycle. The toy's slip of a tenth of a cycle is 36 degrees,
made large so that the change of color cannot be missed.

Two more figures can be checked by arithmetic. Yellow's 0.886 of white's
brightness is 0.299 + 0.587. And 19 ripples of 279.37 billionths of a second
each come to 5.3 µs, the figure printed on the timing drawing in Tektronix's
booklet.[@tek-tv p.73]

The model in the animation is tested against the standard's own table of
color bars, to four decimal places (`tests/test_color.py`).

S-Video itself is sourced in [appendix B3](../s_video/article.md).

## Rendering the video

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
