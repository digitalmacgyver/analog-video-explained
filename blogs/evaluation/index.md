# Overview of the measurements

*Analog video from the ground up. What the theory looks like in real equipment.*

The [explainers](../home.md#explainers) end with a device that takes in a
wobbling picture from a videotape and hands on a steady one: the time base
corrector. Real devices that do this also decode color, filter the picture
and set its levels, and each of those can help or harm. These pages measure
what a set of them does, in two parts.

> [!IMPORTANT]
> **Part 1 tests these devices on an ideal input.** The signal is a clean,
> stable test chart from a generator. It
> shows the ceiling of each device: how faithfully it passes brightness,
> color and fine detail when nothing is wrong with what it is given. It does
> not test time base correction at all, because no tape was played. A device
> can do well here and cope badly with a poor tape, and the reverse.

## The two parts of the evaluation

**Part 1: on a perfect signal.** Does a device pass brightness and color
faithfully? Does it keep fine detail? Does it add faults of its own, such as
false color? One test chart was sent through {{how-many devices}} devices,
as composite and again as S-Video. {{how-many captures capital}} recordings
were measured against a perfect copy of the chart.

**Part 2: on real tapes.** How do devices like these cope with what a
videotape recorder gives them, from a well mastered commercial tape to a
home recording? That is the question a time base corrector exists to
answer, and it needs different methods. Part 2 has one scene of a home
tape and one of a commercial tape:

- {{page tape-edge "The left edge of a home tape, path by path"}}. The
  same scene through three decks and a set of processors, as clips of the
  picture's left edge that can be put side by side and judged by eye.
- {{page tape-clipping "Black and white clipping on a home tape"}}. How
  much of that scene each path cut off at black and at white, which cannot
  be put back later, and what one deck's own corrector does to it.
- {{page tape-commercial-vcrs "A commercial tape, deck by deck"}}. One
  scene of a VHS copy of a feature film, played on four decks with their
  settings changed, as clips and freeze frames of the whole picture.
- {{page tape-commercial-processors "A commercial tape, processor by processor"}}.
  The same scene from one deck through each of a set of processors.
- {{page tape-commercial-clipping "Black and white clipping on a commercial tape"}}.
  How much of that scene is cut off at black and at white in each of those
  recordings, and how bright each one's picture is.

The home tape is the low quality, "wild" source of the two, and the
commercial tape the high quality one.

## Contents of Part 1

Start with the first two if the units are new to you. The other pages can be
read in any order.

- {{page eval-test "The test: one chart, one generator, 34 captures"}}.
  What was connected to what, how the chart is measured, and which devices
  were in the room.
- {{page eval-measures "Reading the measures"}}. What a decibel, an IRE, a
  TV line and a nanosecond of color delay mean on a screen.
- {{page eval-composite "Composite in: three ways to split color from brightness, measured"}}.
  Where the devices differ most. A notch filter, a line comb and a frame
  comb each leave a signature on the chart.
- {{page eval-tbc-on "What \"TBC on\" does to a clean signal"}}. On one
  device the setting changes nothing but the picture's place. On another it
  costs half the fine detail.
- {{page eval-levels "Levels: setup, gain and clipping"}}. Black that comes
  out gray, and the faults that can be put right afterward against the ones
  that cannot.
- {{page eval-svideo "S-Video in, and the capture card alone"}}. Why
  S-Video is easy, and what a processor adds to a capture card that the
  card could not do alone.
- {{page eval-one-setting "The effect of each setting, one at a time"}}.
  Recordings that differ in one setting, and how small a difference is too
  small to mean anything.
- {{page eval-results "All results"}}. The whole table, the tolerance bands
  and where they come from, and the limits of the test in full.
- {{page eval-settings "Device settings in each capture"}}. The settings
  behind every name, and what each control does in the words of its
  device's manual.

## Summary of findings

1. **On S-Video most devices are faithful.** Four of the {{how-many svideo}} S-Video
   captures have every one of the report's fifteen figures in its "good"
   band, and five more have nothing worse than a warning.
2. **On composite the devices separate, and the cause is how each splits
   color from brightness.** Six captures show
   {{span cc_still snell-machhd/composite leitch-x50-1/composite leitch-x50-2/composite leitch-x75-a3d-2/composite panasonic-es35v/composite fora-fa-9100/composite}}
   false color on still slanted detail. The other twelve show
   {{span cc_still rows=composite not=snell-machhd/composite,leitch-x50-1/composite,leitch-x50-2/composite,leitch-x75-a3d-2/composite,panasonic-es35v/composite,fora-fa-9100/composite}}.
3. **"TBC on" is not one thing.** On the Harris X50 it changes nothing that
   was measured except the picture's position. On the Harris X75-A3D, on
   composite, it moves the point where fine detail is at half strength from
   {{m leitch-x75-a3d-2/composite luma_m6db}} to
   {{m leitch-x75-a3d-1/composite luma_m6db}}.
4. **The capture card alone is a fair baseline.** With no processor at all
   it is {{m blackmagicdecklinkstudio4k/svideo place}} of {{how-many captures}} on
   S-Video and {{m blackmagicdecklinkstudio4k/composite place}} on
   composite.
5. **Level faults are common and are a different kind of fault.** Three
   devices leave black {{span black fora-fa-9100/svideo fora-fa-9100/composite panasonic-es35v/svideo panasonic-es35v/composite datavideo-standardsconverter/svideo datavideo-standardsconverter/composite}}
   too high. A wrong level can be corrected afterward. Clipped white or
   clipped color cannot.
6. **On composite, a comb filter setting can decide the false color.**
   Switching it on takes the Harris X50's false color on still slanted detail
   from {{setting cvbs_x50-combOff-tbcOff cc_still}} to
   {{setting cvbs_x50-combOn-tbcOff cc_still}}.
7. **A difference between two recordings may mean nothing.** One
   device recorded twice at the same named settings differed by up to
   {{changed svideo_machhd-ctiOn-nrOn-syncOn svideo_machhd-ctiOn-nrOn-syncOn_take2 luma_gain size}}
   in brightness gain.

## Limitations

Part 1 is one frame of one chart, through one unit of each device at the
settings named, and the chart is a still picture apart from one moving
pattern. It says nothing about jitter, dropouts, weak sync, noise or
movement in real scenes. The ranking in the table averages each recording's
place on fifteen figures, with equal weight, and is not advice on what to
buy.
{{page eval-results "All results"}} sets these limits out in full.

## Method and data

The measuring was done by software that finds the chart in each recording
and compares it with a perfect chart. The code is public, with its table of
tolerance bands and an explanation of every unit.[@video-compare] Each
measured figure on these pages is looked up from the measurement files when
the site is built, not typed.

Each device is named by its maker and model, as their owner states them. A
unit recorded with more than one group of settings has a number after its
name, one for each group. Hold the pointer over a device's name, or tap it,
and a small box lists the settings of that capture.
{{page eval-settings "Device settings in each capture"}} says what each
setting does.

## Pages of Part 2

{{shelf evaluation-part-2}}

A page marked as planned is not written yet, and its name may change.
