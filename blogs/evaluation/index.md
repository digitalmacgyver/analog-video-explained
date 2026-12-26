# Overview of the measurements

*Analog video from the ground up. What the theory looks like in real equipment.*

The [explainers](../home.md#explainers) end with a device that takes in a
wobbling picture from a videotape and hands on a steady one: the time base
corrector. Real devices that do this also decode color, filter the picture
and set its levels, and each of those can help or harm. These pages measure
what a set of them does, in two ways: with a test chart, where every figure
can be measured against a perfect copy, and with real tapes, where the
recordings are put side by side to be compared by eye.

## Measurements on a test chart

One test chart from a generator was sent through {{how-many devices}} devices, as
composite and again as S-Video, and {{how-many captures}} recordings were measured
against a perfect copy of the chart. Does a device pass brightness and color
faithfully? Does it keep fine detail? Does it add faults of its own, such as
false color?

> [!IMPORTANT]
> **The chart is an ideal input.** The signal is clean and stable, so it
> shows the ceiling of each device: how faithfully it passes brightness,
> color and fine detail when nothing is wrong with what it is given. It does
> not test time base correction at all, because no tape was played. A device
> can do well here and cope badly with a poor tape, and the reverse.

Start with the first two pages if the units are new to you. The others can be
read in any order.

{{shelf evaluation}}

## Comparisons on real tapes

How do devices like these cope with what a videotape recorder gives them?
That is the question a time base corrector exists to answer. Two scenes were
recorded over and over, through decks and processors: one from a home tape,
the low quality, "wild" source, and one from a commercial tape, the high
quality one. Clips of the recordings can be put side by side and judged by
eye. The pages on clipping count how much of the picture each path cut off.

{{shelf real-tapes}}

## Summary of findings from the test chart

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
7. **A level belongs to a recording, not to a device.** One device recorded
   twice at the same named settings differed by
   {{changed cvbs_machhd-pedOn cvbs_machhd-pedOn_take2 luma_gain size}}
   in brightness gain, about what a small turn of its Contrast control
   would make. {{page eval-one-setting "The effect of each setting, one at a time"}}
   has the figures.

## Limitations of the test chart

This is one frame of one chart, through one unit of each device at the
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
