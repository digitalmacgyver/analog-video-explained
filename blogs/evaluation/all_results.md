# All results

*Analog video from the ground up. Measuring video processors, part 1.*

This is the reference page for Part 1. It holds every figure for all
thirty-five recordings, the settings behind each name, where each picture
sat in the frame, how the grades were set, and the limits of the test in
full. The other pages of Part 1 each take one finding from these figures and
explain it.

## Results tables

Each row is one recording: one device, on one input, at one group of
settings. The fifteen figures are split between two tables, because
nineteen columns do not fit across a page. Both tables start in the same
order, best Rank first.

Select a column heading to sort by it. Hold the pointer over a heading to
see what the column measures.

A figure with no mark is in the report's "good" band. A triangle marks the
"warning" band, and a cross marks a figure outside both.

### Brightness: fine detail, levels and edges

{{results cols=luma_m6db,luma_4p2,luma_gain,black,clipping,ring,v300}}

### Color: false color, accuracy, detail and timing

{{results cols=cc_still,cc_moving,diag_luma,c_gain,hue,c_err,c_m3db,yc_delay}}

{{page eval-measures "Reading the measures"}} explains each unit, with
pictures of what a small and a large error look like.

## Columns and bands

{{bands}}

The bands are the report's working thresholds. They are not industry
standards. The band for black level follows the setup tolerance in the NTSC
standard, and the band for ringing follows marks on a Tektronix measuring
graticule. Most of the others are the report's own proposals, and the last
column of this table says so in its authors' words. The band for Y/C
delay is marked by its authors as unverified.

## Rank: how it is made, and why it is not a buying guide

Rank is an average of places. In each of the fifteen columns the recordings
are put in order, with 1 for the best figure. Recordings that tie share a
place, and the next one counts everyone ahead of it. A recording's Rank is
the average of its fifteen places, so lower is better. The first column of
each table is the order by Rank.

Three things follow from how it is made.

- **Every column weighs the same.** A loss of half the fine detail counts
  for no more than a small error of hue that one control would put right.
  Rank has no idea which faults matter to a viewer.
- **Rank is relative to the recordings measured.** Add or remove a
  recording and every Rank moves a little. A Rank from this page cannot be
  compared with a Rank from any other.
- **Small differences in Rank are ties.** Many places are decided by
  differences no eye could see.
  {{page eval-svideo "S-Video in, and the capture card alone"}} gives an
  example.

So the tables are not advice on what to buy. Read the columns that matter for
the signal you have. For a composite source, start with the false color and
slanted-detail columns. For any source, look at the clipping column, since
clipping is the one fault of level that cannot be put right afterward. And for a
tape, the thing that matters most is not in these tables at all, because
nothing here tests how a device steadies a wobbling picture.

## Devices and settings behind each name

Each device is named by its maker and model, as their owner states them.
Nothing about firmware, age or calibration is recorded. The recordings'
file names, and the data file below, carry the shorter label in the second
column.

{{devices}}

A unit that was recorded with more than one group of settings has a number
after its name, one for each group.

{{settings}}

The settings come from the recordings' file names and from nowhere else.
Hold the pointer over a device's name, or tap it, to see them beside the
name. {{page eval-settings "Device settings in each capture"}} says what
each control does, and {{page eval-test "The test"}} adds three facts about
the hardware that its owner supplied.

## Picture position in each recording

Before anything is measured, the software finds the chart in the frame. It
records how far the picture is from where it should be, and which lines or
columns of the chart are not there. These are recorded as facts and are not
graded. Every other figure is measured on the picture that is there, so a
device that drops three lines is not marked down for it anywhere
else.[@video-compare]

For nine of the thirty-five recordings the report's finding is "in place,
whole". The table lists the rest.

{{positions}}

Most of these are a shift of a pixel or two, which no one would notice. A
few are larger.

- **The Harris X50's TBC setting moves the picture sideways.** With the TBC
  off the report finds "{{m leitch-x50-1/composite position}}", and with it
  on, "{{m leitch-x50-2/composite position}}".
- **Five of the names lose lines or columns of the chart.** A line that is
  "off-raster" fell outside the recorded picture. A line that is "blanked"
  was replaced with black on the way.
- **Two devices put lines in the wrong field.** "Field parity reversed" goes
  with a picture that sits an odd number of lines high. Lines that were sent
  in one of the two interleaved fields are then recorded in the other.

## Limitations of Part 1

- **It does not test time base correction.** The source is a steady
  generator. People buy a time base corrector to rescue an unsteady signal
  from tape: jitter, a picture that bends at the top, the disturbance where
  the heads change over, dropouts, weak sync. None of that is exercised
  here. A device can come first here and cope badly with a poor tape, and the
  reverse.
- **It is one frame of one chart.** Apart from one moving pattern,
  everything is a still picture, which shows a frame comb at its best.
  Noise, noise reduction, movement in a scene and anything a device adapts
  to the picture are not assessed.
- **It is one unit of each device, at the settings named.** Firmware,
  calibration and age are not recorded. For the Leitch X75-PQM the file
  names record only the TBC setting, so it is not known whether it had a
  better comb setting that was not switched on.
- **The Hotronic AT61's row is two devices.** Its output was decoded by the
  Snell & Wilcox MACH HD. The false-color figures in that row look like a
  line comb's, and the data cannot say which of the two devices did that.
  Its levels (black at {{m hotronic-at61/composite black}}, and white
  clipped) are taken to be the Hotronic AT61's own.
- **One result is unexplained.** The Leitch X75-PQM shows
  {{m leitch-x75-1/svideo cc_moving}} false color on the moving pattern on
  S-Video input, where every other S-Video recording shows
  {{span cc_moving rows=svideo not=leitch-x75-1/svideo,leitch-x75-2/svideo}}.
  Something on its S-Video input mixes brightness into color when the
  picture moves. What it is, the measurements do not say.
- **Everything passed through one capture card.** Most devices were recorded
  through their digital outputs, and there the card adds nothing. The
  Panasonic ES35V and the DataVideo STC-100 were recorded through the
  card's analog component inputs, and the two direct recordings
  through its composite and S-Video inputs. Those six recordings include
  whatever the card's analog inputs do.
- **The bands and the equal weighting are judgment calls**, as described
  above.

## The data file

Every measured figure on these pages is looked up from one file when the
site is built, not typed. The file is published with the site:
{{data "the figures for all thirty-five recordings"}}. For each recording it
holds the fifteen figures and their grades, the report's notes, the measured
response at each frequency of the chart, and the picture's position.

The report these figures come from is a single large page with every
picture in it, and it is not hosted here. The software that made it is
public.[@video-compare]

## Other measurements, not published here

The same method has been run on three other sets of recordings: one of the
Harris X50, the Harris X75-A3D and the Hotronic AT61 in many more settings,
one of the Snell & Wilcox MACH HD's settings, and an earlier, wider round.
Their Ranks
are not comparable with the Ranks here, for the reason given above.

A second, different method also exists. It plays the same scene from a
videotape through each device and scores the recordings with no perfect
copy to compare against. It can use a real tape, which this method cannot.
It cannot tell whether "sharper" means more faithful or more processed,
which this method can. Neither replaces the other, and comparing the two is
planned for Part 2.

{{shelf evaluation-part-2}}
