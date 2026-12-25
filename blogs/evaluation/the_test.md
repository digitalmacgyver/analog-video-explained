# The test: one chart, one generator, 35 captures

*Analog video from the ground up. Measuring video processors, part 1.*

To learn what a device does to a picture, give it a picture you know
exactly, and compare what comes out. This page describes the picture, the
wiring and the measuring behind every figure in Part 1.

## The signal chain

One test pattern generator made one chart. The chart went into each device
as composite and again as S-Video, except for one device that has no
S-Video input. Each device's output was recorded, and software measured the
recordings.

1. **The generator** is a Snell & Wilcox TPG21. It makes its composite
   signal with numbers, to a resolution of ten bits, and puts out the
   standard one volt.[@chart2 p.1; @tpg20 p.15] Nothing in the chain before
   the device under test is a tape or a camera.
2. **The device under test** takes the signal in on its composite input or
   its S-Video input.
3. **A capture card** records what the device puts out. Most devices have a
   digital output (SDI), which the card records as it is. Two, the Panasonic
   ES35V and the DataVideo STC-100, were recorded from analog component
   outputs. The card is a Blackmagic Design DeckLink Studio 4K, and the
   recordings are ten-bit, 720 pixels by 486 lines.
4. **Software** finds the chart in each recording, lays a perfect chart over
   it, and measures the differences.[@video-compare]

The recordings are sampled 13.5 million times a second, the rate the digital
video standard gives for brightness, with 720 samples to a
line.[@bt601 p.9] One sample therefore lasts 74 ns. That is the ruler for
everything measured in time.

Two of the thirty-five recordings have no device in them at all. The
generator was plugged straight into the capture card's own analog inputs.
They show what the card does unaided, and they are the baseline in
{{page eval-svideo "S-Video in, and the capture card alone"}}.

## The test chart

{{overview caption="Snell & Wilcox Test Chart #2 in its NTSC version: one frame as recorded through one of the devices on S-Video input, shown small. The numbers are the parts of the chart that Part 1 measures."}}

The chart is Snell & Wilcox Test Chart #2, a standard pattern of the
company's TPG20 and TPG21 generators. Its makers describe it as "a general
purpose TV test chart" for "testing signal processors, mixers, decoders,
encoders, standard converters and display devices".[@chart2 p.1] It packs
many small tests into one picture. These are the ones Part 1 uses. What each
part is comes from its makers' description.[@chart2 pp.1-3] What is read
from it is the measuring software's choice, and is not always the use its
makers had in mind.[@video-compare]

| No. | Part of the chart | What it is | What Part 1 reads from it |
|---|---|---|---|
| 1 | Frequency wedge | Upright stripes, finer down the picture, from 1.5 MHz to 5.5 MHz | How much fine brightness detail comes through |
| 2 | Slanted and upright bursts | Stripes at 300 and 400 TV lines, upright and on the slant | Fine detail on the slant, and false color made from it |
| 3 | Upright burst at 3.58 MHz | Stripes at the color ripple's own frequency | False color from detail a decoder cannot tell from color. The report measures this and four other upright bursts and gives the worst |
| 4 | Moving zone plate | Rings that travel across the picture | The same, on something that moves |
| 5 | Color patches and gray steps | Blocks of color at 75% strength over steps of gray. Boxes of full-strength red and magenta are elsewhere on the chart | Color strength, hue, brightness scale and black level |
| 6 | Color bursts | Stripes of two colors at 1.0, 0.5 and 1.5 MHz | How fine a color detail comes through, and whether color lines up with brightness |
| 7 | Pulses | Thin lines: white on black, black on white, and white on dark gray | Ringing, but only where too few of the grid's lines are in the picture |
| 8 | Nearly level stripes | Bursts at 100, 200 and 300 TV lines | Detail from top to bottom of the picture |
| | Grid and circle | Thin black lines on gray, all over the chart | Where the picture sits, whether any of it is missing, and ringing beside a sharp edge |

The chart's description was written for more than one television system,
and a few of its figures do not agree with each other or with the chart as
recorded. None of those figures is used here. Every measurement compares a
recording with a perfect chart drawn by the measuring software, not with a
number in the description.

## The measurement procedure

The order matters, because one fault must not be counted five times.

1. **Find the chart.** The grid lines give its position to a fraction of a
   pixel across and to the line up and down. If a device has blanked or lost
   lines at an edge, that is written down as a fact, and everything after is
   measured on the picture that is there. A device that drops three lines is
   not marked down for it anywhere else.
2. **Levels first.** Black level, brightness scale, color strength and hue
   are read from the gray steps and the color patches, along with whether
   white, black or color has been clipped.
3. **Everything else, relative to the capture's own levels.** The
   recording's own scale and offset are taken out before detail and color
   errors are measured. A device that is a little dark is marked for being
   dark, once, and its figures for sharpness are not dragged down with it.
4. **Compare with the perfect chart.** Each figure is a departure from the
   chart as it should be. One frame of each recording is measured, and the
   moving zone plate is followed over several frames.
5. **Grade.** Each figure falls in a "good" band, a "warning" band or
   outside both. {{page eval-results "All results"}} gives every band and
   where it comes from. Most are the report's own working thresholds.

## The devices under test

Fourteen devices appear in the tables. Each is named by its maker and
model, as the owner of the devices states them. Nothing about firmware, age
or calibration is recorded.

{{devices}}

The recordings' file names carry a shorter label for each device, and so do
the report behind these pages and the data file published with them. The
table gives each label. Two labels say "Leitch" for units their owner lists
under Harris.

Where one unit was recorded with more than one group of settings, each
group has a number after the unit's name. These are all the settings that
the file names record:

{{settings}}

Hold the pointer over a device's name anywhere on these pages, or tap it,
and a small box lists the settings of that capture.
{{page eval-settings "Device settings in each capture"}} says what each
control does, in the words of the device's manual where one was found.

Three things about the hardware come from its owner and are in no file.

- **The Leitch X75-PQM and the Harris X75-A3D are different machines.** The
  first has the PQM analog input card. The second has the A3D card.
- **On the Harris X75-A3D, the comb filters cannot be on while the TBC is
  on.** They also cannot be switched on for S-Video input.
- **The Hotronic AT61 has composite in and composite out only.** Something
  after it has to decode its output, and here that was the Snell & Wilcox
  MACH HD. Its row in the tables describes the two together.

## Limitations

The test leaves these out:

- **Time base correction.** The source is steady. Jitter, dropouts, the
  disturbance where the heads change over, and weak sync are what a
  corrector is bought for, and none of them is here.
- **Ordinary pictures.** A chart shows what a device does to stripes and
  patches. It does not show noise, movement in a scene, or the choices a
  device makes when the picture is hard.
- **Other units and other settings.** One unit of each device was measured,
  at the settings named.
- **The capture card's share.** SDI is digital, so the card adds nothing to
  those recordings. The two devices recorded through the card's analog
  component inputs, and the two direct captures, include whatever those
  inputs do.
