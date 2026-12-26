# Levels: setup, gain and clipping

*Analog video from the ground up. Measuring VCRs, TBCs and video processors, part 1.*

Most of Part 1 is about fine detail and false color. This page is about
something plainer: how dark black is, how bright white is, and how strong the
colors are. Faults of level are common in the table. Most of them can
be put right after the recording is made. One kind cannot, and this page is
mostly about telling the two apart.

{{page eval-measures "Reading the measures"}} explains the units used here.

## Black level and setup

The test chart leaves its generator as an NTSC signal, and in NTSC black does
not sit at the bottom of the picture's range. It is raised a little, to
7.5 IRE. The raised step is called **setup**, and the generator's manual
gives it as a figure of its output.[@tpg20 p.47; @smpte170m p.8]

A digital recording has no setup. The digital standard gives black one fixed
level and white another.[@bt601 p.10] So every device in this test has a
small job to do on the way from analog to digital: take the setup out, so
that the signal's black lands on digital black.

## Black level errors: setup left in by three devices

On both inputs, the For.A FA-9100, the Panasonic ES35V and the DataVideo
STC-100 put black
{{span black fora-fa-9100/svideo fora-fa-9100/composite panasonic-es35v/svideo panasonic-es35v/composite datavideo-standardsconverter/svideo datavideo-standardsconverter/composite}}
above where it belongs. That is the size of the setup, and the report says
so in a note on each of the six recordings. The first reads:
"{{m fora-fa-9100/svideo note "black sits"}}".

{{crops levels snell-iq/svideo fora-fa-9100/svideo panasonic-es35v/composite datavideo-standardsconverter/svideo label=black scale=1 caption="The chart's white, gray and black cells through four devices. In the first, black is black. In the other three it is dark gray: the setup has been left in. Look also at the white cell, which has a brighter square in its middle. In the last two the square has gone, because white has been clipped."}}

On a screen this looks like a picture with a veil over it. Shadows are gray
and the whole picture seems washed out. Nothing has been lost, though. Every
level is still there, a fixed step higher than it should be, and lowering
black by that step afterward puts it back.

Whether this is how these three devices always behave, or a setting left in
the wrong position, the recordings do not say. Their file names record no
settings. Two of the three, the Panasonic ES35V and the DataVideo STC-100,
reached the capture card through its analog component inputs, so their
recordings also include whatever those inputs do to levels.

On one other device it is known to be a setting: the Snell & Wilcox MACH
HD's recordings were made with its "pedestal" setting on, and its black
measures
{{span black snell-machhd/svideo snell-machhd/composite}}, which is as good
as correct. With the setting off, the same device leaves black
{{setting-span black cvbs_machhd-pedOff-combOff-accOff-ctiOff-nrOff svideo_machhd-pedOff-combOff-accOff-ctiOff-nrOff}}
too high.

## Gain: the span from black to white

Luma gain is the error in the distance from black to white. Two of the same
three devices are short here too.

{{results rows=fora-fa-9100/svideo,fora-fa-9100/composite,panasonic-es35v/svideo,panasonic-es35v/composite,datavideo-standardsconverter/svideo,datavideo-standardsconverter/composite,leitch-x75-a3d-3/svideo,snell-iq/svideo cols=luma_gain,black,clipping,c_gain,hue}}

The Snell & Wilcox IQDEC05 on S-Video is in the table for comparison. It is the recording
with the best rank of the {{how-many captures}}.

A gain error on its own is like a black error: every level is still there,
scaled. It can be scaled back. The Harris X75-A3D (3) shows the other
direction, a little too much gain, and the report's note on it is a warning
about what was not tested: "{{m leitch-x75-a3d-3/svideo note "white is not clipped"}}".
The chart never goes above white. A videotape often does.

## Clipping: the fault that cannot be mended

A recording has a top and a bottom. If a device pushes white up against the
top, every level above a certain point comes out as the same number. That is
**clipping**. Once two different levels have become one number, nothing done
afterward can tell them apart again.

The report's notes say where it happened.

- **Panasonic ES35V, composite input:**
  "{{m panasonic-es35v/composite note "white is clipped"}}".
- **DataVideo STC-100, composite input:**
  "{{m datavideo-standardsconverter/composite note "white is clipped"}}".
  On S-Video its note differs only in the figures:
  "{{m datavideo-standardsconverter/svideo note "white is clipped"}}".

Two more recordings are marked "white compressed", which is a gentler
version of the same thing: the Panasonic ES35V on S-Video, and the
Blackmagic Design DeckLink Studio 4K alone on S-Video. The note on the card
reads
"{{m blackmagicdecklinkstudio4k/svideo note "white is compressed"}}".

The chart has a check for this built in. Its white cell holds a small
square at a slightly different level of white from its
surround.[@chart2 p.3] While white is whole, the square can be seen. When
white is clipped, the square and its surround come out the same, and it
vanishes. The pictures above show both.

A device that leaves the setup in has moved the whole picture up by that
step, so the top of the picture has that much less room. Of the three
devices with black left high, two clip or compress white and the third, the
For.A FA-9100, does not.

The two that do are also the two recorded through the capture card's analog
component inputs. The card's own S-Video input compresses white a little
with no device in front of it, as the note above shows, and its component
inputs were not measured on their own. So these recordings cannot say how
much of that clipping belongs to each device and how much to the card.

## Color: gain, clipping and hue

Color has its own gain, and in one device's recordings it is far too high.
The DataVideo STC-100's colors are
{{span c_gain datavideo-standardsconverter/svideo datavideo-standardsconverter/composite}}
too strong, and the strongest of them are clipped:
"{{m datavideo-standardsconverter/svideo note "chroma is clipped"}}".
Its color also sits well to the left of the brightness it belongs to. The
report gives {{m datavideo-standardsconverter/svideo yc_delay}} on S-Video
and {{m datavideo-standardsconverter/composite yc_delay}} on composite,
where a minus sign means the color comes early. One sample of these
recordings is 74 ns.

{{crops chroma_bursts snell-iq/svideo datavideo-standardsconverter/svideo label=c_gain scale=1.5 caption="The chart's three bursts of color stripes through the Snell & Wilcox IQDEC05 and through the DataVideo STC-100, both on S-Video input."}}

Three other recordings have clipped color with no error of gain to explain
it: the Harris X75-A3D (4) on S-Video, and both S-Video recordings of the
Leitch X75-PQM.
{{page eval-tbc-on "What \"TBC on\" does to a clean signal"}} looks at those.

The For.A FA-9100 is the only device whose hue is outside the report's good
band, at {{m fora-fa-9100/svideo hue}} on S-Video and
{{m fora-fa-9100/composite hue}} on composite. On composite its colors are
also {{m fora-fa-9100/composite c_gain}} weak. Neither is clipped, so both
can be put right.

## Which faults can be corrected afterward

| Fault | Where it was measured | Can it be corrected later? |
|---|---|---|
| Black too high (setup left in) | For.A FA-9100, Panasonic ES35V, DataVideo STC-100 | Yes. Lower black by the same step. |
| Gain a little low or high | For.A FA-9100, Panasonic ES35V, Harris X75-A3D (3) | Yes. Scale it back. |
| Color too strong or too weak, hue turned | DataVideo STC-100, For.A FA-9100 | Yes, where the color was not also clipped. |
| White clipped or compressed | Panasonic ES35V, DataVideo STC-100, Blackmagic Design DeckLink Studio 4K alone on S-Video | No, where it was clipped: what was above the clip is gone. Where white was only compressed, the detail near white has been reduced, not removed. |
| Color clipped | DataVideo STC-100, Harris X75-A3D (4), Leitch X75-PQM (1) and (2) on S-Video | No. |

The measuring project puts the rule in one line: gain and hue "can be
corrected afterward, as long as nothing was clipped".[@video-compare]

So a level fault is a different kind of fault from a hole in the detail or
false color in the picture. Those are made by how a device decodes, and they
are in the recording for good. A wrong level that has not clipped is a wrong
setting of a knob, and a later knob can undo it.

## Limitations

This page cannot tell you:

- **Whether a setting would cure it.** One unit of each device was recorded,
  at the settings named in its file name, and for several devices no setting
  is named.
- **Whether a device would give the same level again.** The Snell & Wilcox
  MACH HD was recorded more than once with the same named settings, and black
  was not at the same level each time.
  {{page eval-one-setting "The effect of each setting, one at a time"}} has
  the figures. A level on this page belongs to a recording.
- **What happens above white.** The chart stays between black and white. Real
  tapes often go past white, and how much room a device leaves up there is a
  question for Part 2.
- **Whether two devices' faults are all their own.** The Panasonic ES35V
  and the DataVideo STC-100 were recorded through the capture
  card's analog component inputs, not as a digital signal. Their levels,
  their clipping and the strength and place of their color include whatever
  those inputs do, and no recording here separates the two.
