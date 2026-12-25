# Reading the measures

*Analog video from the ground up. Measuring VCRs, TBCs and video processors, part 1.*

The tables in Part 1 give fifteen figures for every recording, in half a
dozen units. This page takes the units one at a time and shows what each
looks like in a picture.

The pictures on this page are drawn, not recorded. The measuring software
took the perfect chart and put a known amount of one fault on it, so that a
figure in a table can be matched to something seen.[@video-compare] No
device made any of them.

## Decibels: how much of the detail is left

A decibel figure (dB) compares the size of something with the size it should
be. At 0 dB the two are equal. A negative figure means smaller, and each
step down of 6 dB halves it. The rule is
`dB = 20 × log10(size ÷ reference)`.

| Decibels | What is left |
|---|---|
| 0 dB | all of it |
| −1 dB | 89% |
| −3 dB | 71% |
| −6 dB | 50%, half |
| −12 dB | 25%, a quarter |
| −20 dB | 10%, a tenth |

{{examples db caption="Fine stripes from the chart, at full contrast and with their contrast cut by the number of decibels under each. At −6 dB the stripes are half as strong. They are all still there; the picture looks soft, not blank."}}

In these tables the reference is each recording's own span from black to
white, measured on large flat areas. A recording that is a little dim still
reads 0 dB wherever it has kept all of its detail.[@video-compare]

Four of the fifteen figures are in decibels or are found with them:

- **Luma −6 dB point.** The frequency at which upright detail has fallen to
  half strength. Higher is better.
- **Luma at 4.2 MHz.** How much is left at the finest detail an NTSC
  broadcast carries.[@watkinson p.11]
- **Diagonal luma.** How much slanted detail is left near the frequency of
  the color ripple, which is where a comb filter does its work.
- **Chroma −3 dB point.** The frequency at which color detail has fallen to
  71% of its strength. Higher is better.

A figure above 0 dB means the device has made fine detail stronger than it
was. That is sharpening, and it is a change to the picture like any other.

## Megahertz and TV lines: how fine the detail is

Fine detail along a line of the picture is a signal that goes up and down
quickly. How quickly is given in megahertz (MHz): millions of cycles a
second, where one cycle is one light stripe and one dark stripe.

TV lines count the same stripes another way: how many stripes, light and
dark counted separately, fit across a width equal to the picture's height.
For these recordings one megahertz is 79 TV lines.[@video-compare] A
broadcast engineering textbook's table gives 320 TV lines for a 4 MHz
system, which is the same rule to within rounding.[@ennes p.64]

{{examples mhz caption="Slices of the chart's frequency wedge. The stripes get finer as the frequency rises."}}

Three landmarks come up on every page of Part 1.

- **3.58 MHz (284 TV lines)** is the color ripple, which engineers call the
  **color subcarrier**.[@smpte170m p.7] Brightness detail near it is the
  hardest to tell from color.
- **4.2 MHz (333 TV lines)** is the limit of an NTSC
  broadcast.[@watkinson p.11]
- **5.4 MHz (426 TV lines)** is as far up the chart's wedge as the software
  measures. A figure printed as "beyond 5.4 MHz" means the detail was still
  above the mark at the top of the pattern.

Detail from top to bottom of the picture cannot be given in megahertz, since
it is not along a line. It is given in TV lines directly. The figure
"vertical 300 TVL" is how much of the contrast of the chart's 300 TV line
stripes is left, with 100% meaning all of it.

## IRE: how bright

An IRE unit is a hundred-and-fortieth of the height of an analog video
signal, from the bottom of its sync pulses to white.[@tek-ntsc p.10] On that
scale the level between lines is 0 IRE, white is 100 IRE, the sync pulses
reach −40 IRE, and black sits a little above zero at 7.5 IRE.[@smpte170m p.8]
That raised black is called **setup**. The whole 140 IRE is one
volt.[@smpte170m p.19]
[Part 1 of the explainers](../simple_cvbs_signals/article.md) draws these
levels.

A digital recording has no sync pulses and no setup. The digital standard
gives black one fixed number and white another.[@bt601 p.10] The tables here
call that span 100 IRE, with black at 0 IRE.[@video-compare] So a device that
turns analog into digital has to take the setup out. If it leaves it in,
black comes out lighter than it should, and the table shows a black level
close to +7.5 IRE.

{{examples levels caption="The chart's white, gray and black cells. From left: as they should be; too little gain, so white is slightly gray; too much gain, with white clipped, so the lighter square inside the white cell has gone; setup left in, so black is dark gray."}}

- **Luma gain** is the error in the span from black to white, in percent.
- **Black level** is where black sits, in IRE away from where it belongs.
- **Clipping** says whether anything was pushed past the ends of the scale.
  Whatever is pushed past a clip is gone.

{{page eval-levels "Levels: setup, gain and clipping"}} is about these three.

## Percent of a full color: how much false color

The chart's fine stripes are black and white. Any color found on them was
made by the device, out of brightness detail it took for color. Engineers
call that **cross-color**, and these pages call it false color.

False color swings either side of gray, so it has no single height. The
software reports its typical size (the root mean square, or RMS) as a share
of the strongest color the signal can carry, which is
100%.[@video-compare]

{{examples rms caption="Slanted black and white stripes from the chart, clean and with false color of three sizes added. The two figures for false color in the tables are this share, on still slanted stripes and on the moving zone plate."}}

## Nanoseconds: where the color sits

A place along a line of the picture is a moment in time. One sample of these
recordings lasts 74 ns, and there are 720 pixels to a line.[@bt601 p.9]

**Y/C delay** is how far the color sits from the brightness it belongs to. A
positive figure means the color is late, which on the screen is to the
right. At +74 ns the color is one sample to the right of its outline.

{{examples ns caption="A burst of red and cyan stripes from the chart, with the color in place and moved to the right by three amounts. The labels are the report's own, and they round the length of one sample up by a nanosecond."}}

## Percent and degrees: how strong a color, and which

A color in a video signal is two numbers, and together they make an arrow
that points away from gray. The arrow's length is how strong the color is.
Its direction is which color it is.
[Timing errors become color errors](../ntsc_color/article.md#timing-errors-become-color-errors) shows where
the direction comes from.

- **Chroma gain** is the error in length, in percent. Every color is paler,
  or stronger, by that much.
- **Hue** is the error in direction, in degrees. Every color is turned the
  same way round the circle of colors.
- **Color error** is what is still wrong once those two are put right: how
  far a color landed from where it belongs, as a share of a full color.
- **Chroma −3 dB point** is the finest color detail that still comes through
  at 71% strength, read from the chart's three bursts of color stripes.

{{examples color caption="The chart's color patches: as they should be, with two errors of hue, and with two losses of color strength."}}

A wrong gain or a wrong hue can be put right afterward, as long as nothing
was clipped on the way.

## Ringing: ripples beside an edge

A filter with steep sides, or a sharpening circuit, leaves ripples beside a
sudden change. Beside a thin white line the level dips below the background,
comes back, and settles. That is ringing. It is given as a percentage of the
height of the line that caused it.[@video-compare]

{{examples ringing caption="One of the chart's thin lines, clean and with ringing of three sizes either side. The thin line is the chart's 2T pulse, which is 250 ns wide at half its height."}}

The chart's makers give that width for the NTSC chart.[@chart2 p.1] A line
that is only wider than it should be is not ringing. Its skirts stay on the
line's own side of the background.

## The fifteen figures and their bands

Each figure in the tables is marked "good", "warning" or outside both.

{{bands}}

**These bands are the report's working thresholds. They are not industry
standards.** The band for black level follows the setup tolerance in the
broadcast standards, and the band for ringing follows marks on a Tektronix
measuring screen. Most of the others are the measuring project's own
proposals, chosen to be sensible, and the band for Y/C delay is marked by its
authors as unverified.[@video-compare] A figure just inside a band and a
figure just outside it are nearly the same picture.

{{page eval-results "All results"}} explains the ranking that is built from
these figures, and why small differences in it mean nothing.
