# Device settings in each capture

*Analog video from the ground up. Measuring VCRs, TBCs and video processors, part 1.*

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

- **Pedestal: On.** "Pedestal" is the owner's word, and it is another word
  for setup, the small step between blanking and black that
  [Black level and setup](levels_and_clipping.md#black-level-and-setup)
  describes. The owner describes the setting. With it on, the card expects
  an analog signal that has setup, and takes black to be at the raised
  level. With it off, the card takes black to be at blanking level. The
  setting acts on an analog input only, and changes nothing when the card
  records SDI. The card's manual has no control called "Pedestal". It has
  one called "NTSC IRE", with two choices, "0.0 (Japan)" and "7.5 (USA)".
  Its text reads: "Select the 7.5 IRE setup for the NTSC composite video
  used in the USA and other countries. Select the 0 IRE setup if you're
  working in Japan or countries that don't use the 7.5 IRE setup. PAL and
  high definition formats do not use this
  setting."[@bmd-desktop-video p.20] "Pedestal on" is the 7.5 choice.

The manual lists the setting among the card's analog output levels, and
says nothing about what it does to a signal coming in.[@bmd-desktop-video p.20]
That it acts on the card's analog inputs is the owner's statement. The
manual also describes the setting for "an NTSC composite video format"
only, with no mention of S-Video or of component.[@bmd-desktop-video p.20]

Only the two captures named "alone" record this setting. The owner adds
that where a file name says nothing of it, the setting was on, which is the
card's default for an NTSC source. Two other devices were recorded through
the card's analog component inputs, the Panasonic ES35V and the DataVideo
STC-100, and their file names do not record it.

The manual covers the maker's whole range of cards, and no edition that was
found names this one.

## DPS 470

{{settings DPS-470}}

The names used here are the manual's. Its Video Configuration menu has an
item called "Sync Mode" and one called "TBC Mode", and the marks in the
file names are read as those two.[@dps-470-manual pp.27-28; @dps-470-manual p.32]

- **Sync Mode: Synchronizer.** The file name has "Syn". The manual gives
  the menu three choices, and this is the first: "Synchronizer: for this
  mode the input must be a stable, RS-170A signal (used for most satellite
  and camera feeds)."[@dps-470-manual pp.27-28] RS-170A is an older name
  for the NTSC signal as a studio makes it. The maker's brochure gives the
  frequency response in "Synchronizer Mode" in two parts,
  "+/- 0.5 dB (0 - 4.5MHz)"[@dps-470-brochure p.2] and
  "-1 dB (4.5 - 5.5 MHz)".[@dps-470-brochure p.2]
- **Sync Mode: TBC.** "TBC: used for heterodyned signals (i.e., from a
  VTR)."[@dps-470-manual p.28] A VTR is a videotape recorder, and
  heterodyning is what a recorder such as VHS does to the color to fit it
  onto tape, which
  [Fitting a color picture onto tape](../color_under/article.md) explains.
  The brochure gives the frequency response in "TBC Mode" as
  "-3 dB (0 - 4.2 MHz NTSC notch at 3.58 MHz)".[@dps-470-brochure p.2]
- **TBC Mode: Normal.** Of the menu item the manual says: "Enables
  adjustment to the VCR circuit time constant."[@dps-470-manual p.32] It
  has two choices, and this is the first: "Normal (Default): used for
  high-end broadcast VCRs."[@dps-470-manual p.32]
- **TBC Mode: Extreme.** The manual's second choice is not called Extreme.
  It reads: "Head Switch used for home type or extreme head switch
  VCRs."[@dps-470-manual p.32] By the owner's account the menu on the
  unit's front panel has the word "Extreme", and the owner takes it to be
  the choice the manual calls Head Switch.

The manual's list of specifications repeats the brochure's three figures
for frequency response.[@dps-470-manual p.42]

The manual leaves several things unsaid. It does not say what the time
constant is, or what either TBC Mode does to the picture. It does not say
whether TBC Mode has any effect while Sync Mode is at Synchronizer, which
is how the first group of these captures was made. And the Sync Mode menu
has a third choice, which leaves the decision to the unit: "Auto-Switch:
will sense the incoming composite video signal and select Synchronizer or
TBC setting automatically."[@dps-470-manual p.28] The file names record a
mode for each capture, so for these captures the mode is taken to have been
set by hand.

The responses quoted above are the maker's specifications, not
measurements.
[DPS 470: softer, and it rings](what_tbc_on_changes.md#dps-470-softer-and-it-rings)
has what was measured with each group of settings.

A later unit's manual says more about a setting of the same name. Leitch's
manual for the DPS-575 calls the DPS 470 "the predecessor to the
DPS-575",[@leitch-dps-575-manual p.102] and of its own Sync Mode it says:
"In Sync mode, the internal TBC is not active, and the TBC LED on the front
of the unit is off. The Composite Input must be a stable, RS-170A signal
(such as a satellite or live camera
feed)."[@leitch-dps-575-manual p.85] And: "In TBC mode, generally used for
heterodyned signals from sources such as a VTR, the unit time base corrects
the Composite Input signal."[@leitch-dps-575-manual p.85] That is a
different unit. The DPS 470's own manual does not say this of its Sync
Mode.

## Harris X50

{{settings Leitch-X50}}

The Harris X50's manual explains no menu setting. It says where the
settings are listed: "Complete lists of basic and advanced control
parameters are available in the Harris Infrastructure and Networking
Documentation and Product Resources DVD."[@harris-x50-manual p.38] The
entries below quote the list of advanced controls on that disc. For each
setting the list has one line on what it does, its choices, and the choice
the unit is delivered with.

- **3D Comb Decoding: On.** The file names have "comb on", which the owner
  confirms is this setting. The list says of it: "Enables 3D comb filtering for
  composite video inputs".[@harris-x50-param-list p.25] Its choices are
  "Off" and "On", and "On" is the one the unit is delivered with. The
  manual counts the decoder among the unit's features, as a "12-bit
  adaptive 3D comb filter color decoder".[@harris-x50-manual p.15] Neither
  document says how the unit decodes a composite signal with the setting
  off.
- **3D Comb Decoding: Off.** The same setting, turned
  off.[@harris-x50-param-list p.25]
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
  names have "TBC on" and "TBC off", which the owner confirms are the second
  and third of those. The manual says what the corrector is for where it
  describes the unit's TBC light. When the light is on: "The internal time base corrector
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
  names have "TBC off" and "TBC on", which the owner confirms are the third
  and second of those.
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

The marks in the file names are controls of the unit. The names used here are
the manual's. All but the last act on its analog input. The manual quoted is
the one for Version 4 of the unit, and the manual for Version 3 describes
those five controls in the same words. Which version this unit is was not
recorded, and by the owner's account nothing on its outside tells the two
apart.

- **Analog pedestal in: On.** "Selecting this option allows the composite
  source (NTSC only) to be treated as if a pedestal is
  present."[@snell-mach-hd p.33] Pedestal is another word for setup, the
  raised black that
  [Black level and setup](levels_and_clipping.md#black-level-and-setup)
  describes.
- **Analog pedestal in: Off.** The same setting, turned
  off.[@snell-mach-hd p.33]
- **Comb filter: On.** "The comb filter employs a 5-line adaptive 2Dcomb
  filter that separates chrominance and luminance when decoding a composite
  video signal. It adapts to the video standard and signal quality
  automatically. This control improves the decoder performance and should
  only be switched off if the operator needs to see the source through only
  a low pass filter."[@snell-mach-hd p.33]
- **Comb filter: Off.** The same setting, turned
  off.[@snell-mach-hd p.33]
- **Analog ACC: On.** "The automatic color gain control (ACC) function
  examines the input burst amplitude and adjusts chrominance gain to
  compensate for chroma level attenuation. Check this control when chroma
  levels are low compared to luminance. This may occur when using YC
  installations or composite from RF links."[@snell-mach-hd p.33]
- **Analog ACC: Off.** The same setting, turned
  off.[@snell-mach-hd p.33]
- **Analog CTI: On.** "The chroma transient improvement (CTI) control
  examines the input video data. It detects transitions of chroma and
  enhances chroma edges in order to artificially restore lost color
  bandwidth. Use this function when the input video has chroma bandwidth
  limitations."[@snell-mach-hd p.34]
- **Analog CTI: Off.** The same setting, turned
  off.[@snell-mach-hd p.34]
- **Analog NR: On.** "The noise reduction is based on the assumption that
  high frequency signals with low amplitude are probably noise and their
  removal improves picture quality. Improvements can be seen on most
  material so this function is on by default."[@snell-mach-hd p.34]
- **Analog NR: Off.** The same setting, turned off.[@snell-mach-hd p.34] So
  for these recordings this control was moved from the setting the unit is
  delivered with.
- **Sync Mode: On.** "When Sync Mode is On, the scaling filters are disabled
  giving transparent operation while using the unit as a synchronizer. This
  control is only effective if the input and output formats are
  identical."[@snell-mach-hd p.37]

The manual describes its comb filter in two ways. The entry above calls it
a "5-line adaptive 2Dcomb filter". The list of specifications in the same
manual gives the analog video input a "3D adaptive comb
filter".[@snell-mach-hd p.12] The manual does not say how the two fit
together. [The frame comb: clean while nothing moves](composite_decoding.md#the-frame-comb-clean-while-nothing-moves)
has what was measured.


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
