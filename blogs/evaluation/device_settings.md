# Device settings in each capture

*Analog video from the ground up. Measuring video processors, part 1.*

Each recording in Part 1 is named for the device it passed through, and its
file name records how some of that device's controls were set. This page
lists those settings for every recording. For each control it then says
what the control does, in the words of the device's own manual where a
manual could be found.

It is a reference page. The findings are on the other pages of Part 1, and
{{page eval-results "All results"}} has every figure.

## Where the settings and the descriptions come from

Two kinds of statement are on this page, and they come from different
places.

- **How a control was set** comes from the recording's file name, written
  by the owner of the devices when the recording was made. A file name
  holds short marks such as `ctiOff`. The tables give each mark as written,
  and spelled out.
- **What a control does** comes from the device's manual, or from its
  maker's own list of its settings, quoted and cited to the page. Where the
  maker's name for a control is not the word in the file name, the entry
  gives both. Where no manual was found on a site these pages link to, the
  entry says so and describes nothing.

Nothing on this page was measured. A manual says what a control is meant to
do. What a setting did to the test chart is on the other pages, and
{{page eval-tbc-on "What \"TBC on\" does to a clean signal"}} compares the
devices that were recorded at more than one group of settings.

A file name records a few controls out of the many each device has. How the
rest were set is not recorded.

## Settings recorded in the file names

{{settings}}

A unit that was recorded with more than one group of settings has a number
after its name, one for each group. A device that is not in this table has
no setting in its file names, and
[Devices with no setting recorded](#devices-with-no-setting-recorded) lists
them.

## Blackmagic Design DeckLink Studio 4K

This is the capture card. It recorded every capture in Part 1. In the two
captures named "alone" it was also the only device, and the generator fed
its analog inputs directly. Those two file names record one setting.

{{settings BlackMagicDecklinkStudio4k}}

- **Pedestal: On.** "Pedestal" is the owner's word, and the card's manual
  has no control of that name. It has one for setup, the small step between
  blanking and black that
  [Black level and setup](levels_and_clipping.md#black-level-and-setup)
  describes. The manual calls it "NTSC IRE" and shows two choices, "0.0
  (Japan)" and "7.5 (USA)". Its text reads: "Select the 7.5 IRE setup for
  the NTSC composite video used in the USA and other countries. Select the
  0 IRE setup if you're working in Japan or countries that don't use the
  7.5 IRE setup. PAL and high definition formats do not use this
  setting."[@bmd-desktop-video p.20] The file name's "pedestal on" is read
  here as the 7.5 choice. That reading is this page's. The manual never
  calls the setting on or off.

The manual leaves two things unsaid that matter for these recordings. It
lists the setting among the card's analog output levels, and says nothing
about what it does to a signal coming in, which is how the card was used
here.[@bmd-desktop-video p.20] And it describes the setting for "an NTSC
composite video format" only, with no mention of S-Video or of the
component inputs that two other devices were recorded
through.[@bmd-desktop-video p.20]

The manual covers the maker's whole range of cards, and no edition that was
found names this one.

## DPS 470

{{settings DPS-470}}

No operator's manual for the DPS 470 was found on a site these pages link
to. The maker's list of its user guides, as the Internet Archive holds it,
names one, and the file itself was never captured. The entries below draw
on the maker's two-page brochure, which names the unit's two modes and
explains no menu.

- **Sync mode: Synchronizer.** The file name has "Syn", read here as the
  mode the brochure calls "Synchronizer Mode". The brochure's photograph of
  the unit shows its display reading "SYNC MODE" over
  "SYNCHRONIZER".[@dps-470-brochure p.1] The brochure does not say what the
  unit does in this mode. Its specifications give the frequency response in
  "Synchronizer Mode" in two parts,
  "+/- 0.5 dB (0 - 4.5MHz)"[@dps-470-brochure p.2] and
  "-1 dB (4.5 - 5.5 MHz)".[@dps-470-brochure p.2]
- **Sync mode: TBC.** The brochure says what this mode is for: "A built in
  auto-sense TBC circuit provides seamless mode switching between direct
  color and heterodyne sources, such as camcorders and
  VCRs."[@dps-470-brochure p.1] Its specifications give the frequency
  response in "TBC Mode" as
  "-3 dB (0 - 4.2 MHz NTSC notch at 3.58 MHz)".[@dps-470-brochure p.2]
- **TBC: Normal.** A manual for this unit was not found, and the brochure
  names no setting with this value. What this control does is not described
  here.
- **TBC: Extreme.** A manual for this unit was not found, and the brochure
  names no setting with this value. What this control does is not described
  here.

The brochure speaks of the unit switching between its modes by itself. The
file names record a mode for each recording, so for these recordings the
mode is taken to have been set by hand. Whether the unit also has a setting
that leaves the choice to it, the brochure does not say.

The two responses above are the maker's specifications, not measurements.
[DPS 470: softer, and it rings](what_tbc_on_changes.md#dps-470-softer-and-it-rings)
has what was measured in each mode.

One later document describes a setting with this name. Leitch's manual for
the DPS-575 calls the DPS 470 "the predecessor to the
DPS-575",[@leitch-dps-575-manual p.102] and its own "Sync Mode" has three
settings, "Sync, TBC, AutoSwitch".[@leitch-dps-575-manual p.85] Of the
first two it says: "In Sync mode, the internal TBC is not active, and the
TBC LED on the front of the unit is off. The Composite Input must be a
stable, RS-170A signal (such as a satellite or live camera
feed)."[@leitch-dps-575-manual p.85] And: "In TBC mode, generally used for
heterodyned signals from sources such as a VTR, the unit time base corrects
the Composite Input signal."[@leitch-dps-575-manual p.85] That is a
different unit. Nothing that was found says the DPS 470's setting works the
same way, and the later manual has no TBC setting with the values Normal
and Extreme.

## Harris X50

{{settings Leitch-X50}}

The Harris X50's manual explains no menu setting. It says where the
settings are listed: "Complete lists of basic and advanced control
parameters are available in the Harris Infrastructure and Networking
Documentation and Product Resources DVD."[@harris-x50-manual p.38] The
entries below quote the list of advanced controls on that disc. For each
setting the list has one line on what it does, its choices, and the choice
the unit is delivered with.

- **3D Comb Decoding: On.** The file names have "comb on", read here as
  this setting. The list says of it: "Enables 3D comb filtering for
  composite video inputs".[@harris-x50-param-list p.25] Its choices are
  "Off" and "On", and "On" is the one the unit is delivered with. The
  manual counts the decoder among the unit's features, as a "12-bit
  adaptive 3D comb filter color decoder".[@harris-x50-manual p.15] Neither
  document says how the unit decodes a composite signal with the setting
  off.
- **Analog TBC: Off.** The list says of this setting: "Enables time base
  correction for analog video inputs".[@harris-x50-param-list p.26] Its
  choices are "Off" and "On", and "Off" is the one the unit is delivered
  with.
- **Analog TBC: On.** The same setting, turned
  on.[@harris-x50-param-list p.26] That one line of the list is all that
  was found about it. The text of the manual never mentions a time base
  corrector.

The list's words are "composite video inputs" for the comb and "analog
video inputs" for the corrector. Each of the two groups of settings was
recorded on both inputs, composite and S-Video.
[Harris X50: no change but the picture's place](what_tbc_on_changes.md#harris-x50-no-change-but-the-pictures-place)
has what was measured with the corrector off and on.

## Harris X75-A3D

{{settings Leitch-X75-A3d}}

This unit is an X75 fitted with the analog input module its maker calls the
X75OPT-A3D. The manual describes the module in a few lines: "The composite
input is processed through a high-performance industry-leading 3D adaptive
comb filter. The TBC mode is always used when the S-video input is
selected."[@leitch-x75-manual p.82] For the menu, the manual sends the
reader to a separate list of every setting.[@leitch-x75-manual p.167] The
entries below quote that list, as it is on the maker's disc of documents.
For each setting the list has one line on what it does, its choices, and
the choice the unit is delivered with.

- **Frame Comb: On.** "Controls the activation of frame
  combing."[@harris-x75-param-list p.116] The choices are "On" and "Off",
  and "On" is the one the unit is delivered with.
- **Frame Comb: Off.** The same setting, turned
  off.[@harris-x75-param-list p.116] The list does not say what the unit
  does in its place.
- **Field Comb: On.** "Controls the activation of field
  combing."[@harris-x75-param-list p.117] The choices are "On" and "Off",
  and "On" is the one the unit is delivered with.
- **Field Comb: Off.** The same setting, turned
  off.[@harris-x75-param-list p.117] The list does not say what the unit
  does in its place.
- **Line Comb: On.** "Controls the activation of line
  combing."[@harris-x75-param-list p.117] The choices are "On" and "Off",
  and "On" is the one the unit is delivered with.
- **Line Comb: Off.** The same setting, turned
  off.[@harris-x75-param-list p.117] The list does not say what the unit
  does in its place.
- **TBC Mode: On.** "Specifies whether or not the analog input signal is to
  be time base corrected by the unit's TBC
  circuitry."[@harris-x75-param-list p.119] The choices are "Auto", "On"
  and "Off", and "Auto" is the one the unit is delivered with. The file
  names have "TBC on" and "TBC off", read here as the second and third of
  those. The manual says what the corrector is for where it describes the
  unit's TBC light. When the light is on: "The internal time base corrector
  is operating and correcting the input signal, usually for heterodyned
  signals from sources such as a VTR."[@leitch-x75-manual p.147]
- **TBC Mode: Off.** The same setting, turned
  off.[@harris-x75-param-list p.119] Of the TBC light when it is off, the
  manual says: "The internal time base corrector is not active (the unit
  may be in Sync mode)."[@leitch-x75-manual p.147]

The file names give the three comb settings for the two captures on
composite: all off in one, all on in the other. The same menu has a fourth
setting beside them, "Notch Filter", which the list describes as "Controls
the activation of notch combing" and gives as delivered
"Off".[@harris-x75-param-list p.117] How it was set is not in a file name.

The manual's specifications treat the two modes differently. For the
composite input, under "Quantization", they give "12 bits (NTSC, PAL-B,
PAL-M)" in "Normal mode, non-TBC" and "8 bits (all standards)" in "TBC
mode".[@leitch-x75-manual p.363] Quantization is how finely the unit
measures the signal when it turns it into numbers, and more bits is a finer
measure.
[Harris X75-A3D: the combs go, and half the detail with them](what_tbc_on_changes.md#harris-x75-a3d-the-combs-go-and-half-the-detail-with-them)
has what was measured on composite.

On S-Video the manual says two things that do not agree. The module's
description, quoted above, says TBC mode is always used on that input. The
specifications give the same input a "Normal mode, non-TBC mode S-Video" as
well as a "TBC mode".[@leitch-x75-manual p.364] Two of this unit's captures
were made on S-Video, one with TBC Mode off and one with it on, and they
differ in their levels and in the detail of their color.
[S-Video input: the same devices](what_tbc_on_changes.md#s-video-input-the-same-devices)
has the figures.

The manual quoted is of July 2006 and the list of December 2009. Which
version of its software this unit runs was not recorded.

## Hotronic AT61

{{settings Hotronic-AT61}}

No manual for the Hotronic AT61 was found on a site these pages link to.
The maker's own site is gone, and the copies of it that the Internet
Archive holds have a brochure, a catalog and two web pages for this unit,
none of which explains a control. So the three entries below give the
setting and no description.

- **Normal: On.** A manual for this unit was not found, so what this
  control does is not described here.
- **Field: On.** A manual for this unit was not found, so what this control
  does is not described here.
- **Frame: On.** A manual for this unit was not found, so what this control
  does is not described here.

The brochure does say what the unit is. Its list of features includes
"Composite Input", "10 bit Digital adaptive comb filter", "Frame
synchronization with full frame memory" and "Freeze field/Freeze Frame",
and its list of connections has one video input and one video output, both
"NTSC 75Ω BNC".[@hotronic-at61-brochure p.1] That agrees with what the
unit's owner says of it: composite in and composite out. The brochure lists
four models. The first has no letter after its number, and is described as
"Analog input and output / No freeze field or frame".[@hotronic-at61-brochure p.1]
Which of the four this unit is was not recorded.

The Hotronic AT61's output is composite, so another device had to decode
it. Here that was the Snell & Wilcox MACH HD, and the settings of that unit
during this capture are not in the file name.

## Leitch X75-PQM

{{settings Leitch-X75}}

This unit is an X75 fitted with its maker's other analog input module, the
X75OPT-PQM. The same manual and the same list of settings cover it. The
manual describes the module so: "This module is an economical alternative
to the X75OPT-A3D option. Composite input is processed through a
3D-adaptive comb filter. The TBC mode is always used when the S-video input
is selected."[@leitch-x75-manual p.84]

- **TBC Mode: Off.** "Specifies whether or not the analog input signal is
  to be time base corrected by the unit's TBC
  circuitry."[@harris-x75-param-list p.140] The choices are "Auto", "On"
  and "Off", and "Auto" is the one the unit is delivered with. The file
  names have "TBC off" and "TBC on", read here as the third and second of
  those.
- **TBC Mode: On.** The same setting, turned
  on.[@harris-x75-param-list p.140] The manual's description of the TBC
  light and its table of specifications cover both modules, and
  [Harris X75-A3D](#harris-x75-a3d) quotes them.

The list gives this module's decoder settings of its own. Among them are
"3D Comb Decoder" and "Chroma Decoder", and the choices of the second are
"2D Adaptive" and "Notch".[@harris-x75-param-list p.139] None of them is in
a file name, so how they were set is not known.

Each of the two groups of settings was recorded on both inputs.
[Leitch X75-PQM: a hole at the color ripple's frequency](what_tbc_on_changes.md#leitch-x75-pqm-a-hole-at-the-color-ripples-frequency)
has what was measured on composite, and
[S-Video input: the same devices](what_tbc_on_changes.md#s-video-input-the-same-devices)
what was measured on S-Video.

## Snell & Wilcox MACH HD

{{settings Snell-MachHD}}

The five marks in the file name are five controls of the unit's analog
input. The names used here are the manual's. The manual quoted is the one
for Version 4 of the unit, and the manual for Version 3 describes the same
five controls in the same words. Which version this unit is was not
recorded.

- **Analog pedestal in: On.** "Selecting this option allows the composite
  source (NTSC only) to be treated as if a pedestal is
  present."[@snell-mach-hd p.33] Pedestal is another word for setup, the
  raised black that
  [Black level and setup](levels_and_clipping.md#black-level-and-setup)
  describes.
- **Comb filter: On.** "The comb filter employs a 5-line adaptive 2Dcomb
  filter that separates chrominance and luminance when decoding a composite
  video signal. It adapts to the video standard and signal quality
  automatically. This control improves the decoder performance and should
  only be switched off if the operator needs to see the source through only
  a low pass filter."[@snell-mach-hd p.33]
- **Analog ACC: On.** "The automatic color gain control (ACC) function
  examines the input burst amplitude and adjusts chrominance gain to
  compensate for chroma level attenuation. Check this control when chroma
  levels are low compared to luminance. This may occur when using YC
  installations or composite from RF links."[@snell-mach-hd p.33]
- **Analog CTI: Off.** "The chroma transient improvement (CTI) control
  examines the input video data. It detects transitions of chroma and
  enhances chroma edges in order to artificially restore lost color
  bandwidth. Use this function when the input video has chroma bandwidth
  limitations."[@snell-mach-hd p.34]
- **Analog NR: Off.** "The noise reduction is based on the assumption that
  high frequency signals with low amplitude are probably noise and their
  removal improves picture quality. Improvements can be seen on most
  material so this function is on by default."[@snell-mach-hd p.34] So for
  these recordings this control was moved from the setting the unit is
  delivered with.

The manual describes its comb filter in two ways. The entry above calls it
a "5-line adaptive 2Dcomb filter". The list of specifications in the same
manual gives the analog video input a "3D adaptive comb
filter".[@snell-mach-hd p.12] The manual does not say how the two fit
together. [The frame comb: clean while nothing moves](composite_decoding.md#the-frame-comb-clean-while-nothing-moves)
has what was measured.

The same unit also decoded the output of the Hotronic AT61 for that
device's capture. How its controls were set then is not in that file name.

## Devices with no setting recorded

The file names of these devices' recordings hold no mark of a setting, so
how their controls were set is not known.

{{devices none}}

## Limitations

This page cannot tell you:

- **How any control that is not in a file name was set.** Each device has
  many more controls than its file name mentions.
- **What a setting did to the picture.** A manual describes what a control
  is for. The measurements are on the other pages of Part 1.
- **Whether a manual describes this very unit.** The manuals were chosen by
  model. A unit's software version, and any options fitted to it, were not
  recorded, and a manual's edition may be older or newer than the unit.
- **Anything a manual does not say.** Where a manual is silent, this page
  is silent too, and says so.
