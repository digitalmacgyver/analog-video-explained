# Black and white clipping on a home tape

*Analog video from the ground up. Measuring VCRs, TBCs and video processors, part 2.*

A device that takes in analog video has to fit it into a fixed range of
numbers. Whatever is darker than the bottom of that range, or brighter than
its top, is cut off and cannot be put back.
[Clipping: the fault that cannot be mended](../evaluation/levels_and_clipping.md#clipping-the-fault-that-cannot-be-mended)
shows it on a test chart, where every level is known in advance.

A home tape's levels are whatever the camera and the tape made them. The
same tape can therefore lose more of its picture through one path than
through another. This page has what was measured of that, on the same scene
as {{page tape-edge "The left edge of a home tape, path by path"}}.

It covers {{tape-count clipping words}} recordings and no more. All of them
are of the Panasonic AG-DS555 with its own time base corrector off, sent by
S-Video through one processor. The reason there are so few is under
[Source of the figures: the recordings before preparation](#source-of-the-figures-the-recordings-before-preparation).

## Method: samples stuck at the end of the range

The figures come from the program that the recordings' owner uses to check
captures.[@capture-eval] For each recording it counts how often each level
of brightness occurs, over the picture area of every frame. Then it looks
at the lowest level present and the highest. If either holds far more
samples than the levels next to it, that pile is picture that would have
been darker or brighter and was stopped there. The program calls it a wall.
The figure is the number of samples in the wall for each frame.

In all {{tape-count clipping words}} recordings the lowest brightness level
present is code {{tape-fact black-code}} and the highest is code
{{tape-fact white-code}}, and both hold a wall. The area measured is
{{tape-fact samples}} samples of each frame. The leftmost columns are kept
out of it, because the picture starts at a different column in each
recording. The recordings were matched picture for picture first, so each
table compares the same pictures. The same count was made for color.

## Results by stretch of the scene

Each cell is the number of samples in a frame that are stuck at the end of
the range, with that number as a share of the area measured.

{{tape-clipping 10-25}}

One more recording, the Harris X50 with its Analog TBC on, is in the
owner's report for one stretch only. The next table is that stretch, with
all {{tape-count clipping words}} recordings.

{{tape-clipping 10-20}}

{{tape-clipping 20-25}}

In every table the recording through the Snell & Wilcox MACH HD has the
fewest samples stuck at black and at white, and the one through the Harris
X75-A3D has the most. The two recordings through the Harris X50, with its
Analog TBC off and on, lie between those and close to each other: the one
with the TBC on has slightly fewer at black and slightly more at white. No
recording has any color stuck at its limit.

The later part of the scene clips more than the earlier part through each
path that has a figure for both. So a figure belongs to a stretch of tape
as well as to a path.

## Interpretation of the figures

- **They show that the signal reached the end of the range and was cut off
  there.** They do not say how visible the loss is. Noise, and the
  overshoot at a sharp edge, reach the limits as well as real detail in the
  picture.
- **They belong to each path at the settings it had.** The report records
  the Snell & Wilcox MACH HD's settings: "Analog pedestal in" enabled, and
  black level and contrast at zero. The level settings of the two Harris
  units were not recorded. So these tables do not show that one device
  clips more than another by design. They show that it did on this tape, as
  it was set.
- **What is lost here cannot be repaired afterward.** A difference of level
  or gain that stays inside the range can be.
  [Which faults can be corrected afterward](../evaluation/levels_and_clipping.md#which-faults-can-be-corrected-afterward)
  sets the two apart.

## Source of the figures: the recordings before preparation

The clips on the left-edge page were prepared for viewing before anything
else was done to them, and part of that preparation confines brightness to
the legal range. That cuts off everything a recording held beyond the
range, including picture that was still whole in the recording. The owner
ran the same program on prepared copies of recordings in the first table,
and it found no clipping in them at all.

So clipping has to be measured on a recording as it was captured. The
owner's reports do that for these {{tape-count clipping words}} recordings
only. The other recordings on the left-edge page have clips and no clipping
figures, and whether captures of them in that state still exist is not
confirmed.

## Limitations

This page cannot tell you:

- **How much any other path clips.** {{tape-count used}} recordings have
  edge clips. {{tape-count clipping words}} have clipping figures. Every
  recording of the commercial tape has them, on
  {{page tape-commercial-clipping "Black and white clipping on a commercial tape"}}.
- **Whether the loss can be seen.** The count is of samples, not of
  visible damage.
- **How a device behaves at other settings**, or on a tape recorded at
  other levels.
- **Where in the picture the clipped samples are.** No picture of them has
  been made.
