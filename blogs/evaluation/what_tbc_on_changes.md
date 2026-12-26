# What "TBC on" does to a clean signal

*Analog video from the ground up. Measuring VCRs, TBCs and video processors, part 1.*

Many video processors have a switch or a menu entry named "TBC". From
[part 3 of the explainers](../time_base_correction/article.md) you would
expect it to do one thing: hold each line of an unsteady signal in a store
and send it on at a steady beat. On a signal that is already steady there is
nothing to put right, so the picture should come out the same with the
setting on or off.

Four devices in this evaluation were recorded both ways, on the same chart
from the same generator. On one of them the setting changes nothing that can
be measured except where the picture sits. The other three come out
differently with it on: on composite each has a hole or a dip in its fine
detail, and two have lost about half of that detail. For two of the three
the setting was not the only thing that differed between the recordings.
The sections below say what else did, and what later recordings with one
setting changed at a time show.

None of this says how well any of them steadies a tape. No tape was played.
It says what else comes with the setting.

## Composite input: the four devices

{{chart response leitch-x50-1/composite leitch-x50-2/composite | leitch-x75-a3d-2/composite leitch-x75-a3d-1/composite | leitch-x75-1/composite leitch-x75-2/composite names="TBC off,TBC on" titles="Harris X50,Harris X75-A3D,Leitch X75-PQM" caption="How much of the fine upright detail comes through on composite input, with each device's TBC setting off and on. 0 dB is all of it. On the Harris X50 the two lines lie on top of one another."}}

{{chart response dps-470-1/composite dps-470-2/composite names="Sync Mode Synchronizer (TBC Mode Normal),Sync Mode TBC (TBC Mode Extreme)" caption="The DPS 470 on composite input, in the two groups of settings it was recorded with. Its settings have other names, so it has a chart of its own."}}

{{results rows=leitch-x50-1/composite,leitch-x50-2/composite,leitch-x75-a3d-2/composite,leitch-x75-a3d-1/composite,leitch-x75-1/composite,leitch-x75-2/composite,dps-470-1/composite,dps-470-2/composite cols=luma_m6db,luma_4p2,cc_still,c_m3db,yc_delay,ring}}

The number after a device's name tells its captures apart. Hold the pointer
over a name, or tap it, for the settings of that capture. The key at the
foot of this page lists them all, and
{{page eval-settings "Device settings in each capture"}} says what each
control does.

### Harris X50: no change but the picture's place

With the setting off and on, the Harris X50's two composite captures agree in every
measured figure above (the one difference, in false color, is in the last
digit), and
their response curves are the same line. What changes is where the picture
sits. The report's note on the first capture reads
"{{m leitch-x50-1/composite position}}", and on the second
"{{m leitch-x50-2/composite position}}". The same holds on S-Video input.

This is what the theory leads you to expect: a store that hands on what it
was given. Why the picture moves sideways, the measurements do not say.

### Harris X75-A3D: the combs go, and half the detail with them

This unit's two composite captures sit at opposite ends of the table. With
its TBC off and its comb filters on it is {{m leitch-x75-a3d-2/composite place}}
of {{how-many captures}}. With its TBC on it is {{m leitch-x75-a3d-1/composite place}}.

With the setting on, fine detail falls to half strength by
{{m leitch-x75-a3d-1/composite luma_m6db}} (about
{{m leitch-x75-a3d-1/composite luma_m6db tv-lines}}), against a response that
is still whole at 5.4 MHz with it off. False color on still slanted detail
goes from {{m leitch-x75-a3d-2/composite cc_still}} to
{{m leitch-x75-a3d-1/composite cc_still}}. The color itself gets softer and
moves: the finest color detail that still comes through (the report's chroma
−3 dB point) drops from {{m leitch-x75-a3d-2/composite c_m3db}} to
{{m leitch-x75-a3d-1/composite c_m3db}}, and the color sits
{{m leitch-x75-a3d-1/composite yc_delay}} from the brightness, where it was
{{m leitch-x75-a3d-2/composite yc_delay}}. One sample of these recordings is
74 ns.

The two captures differ in more than the TBC, and that is not an accident of
how the test was run. According to the unit's owner, its comb filters cannot
be switched on while its TBC is on. "Combs off, TBC on" is the only way this
unit offers to correct a composite signal.

A later recording separates the two. With the combs off and the TBC off as
well, the unit keeps
{{setting cvbs_x75a3d-frameCombOff-fieldCombOff-lineCombOff-tbcOff luma_4p2}}
at 4.2 MHz. Switching the TBC on from there brings it to
{{setting cvbs_x75a3d-frameCombOff-fieldCombOff-lineCombOff-tbcOn luma_4p2}}.
So most of the lost detail goes with the corrector. The false color comes with
the combs being off: it is strong then whether the corrector is on or not.
{{page eval-one-setting "The effect of each setting, one at a time"}} has the
figures.

### Leitch X75-PQM: a hole at the color ripple's frequency

The Leitch X75-PQM is a different machine from the Harris X75-A3D, with a
different input card, by its owner's account. Its two captures are named
only for their TBC setting, so
that is the one known difference between them. With the setting off its
response is flat
({{m leitch-x75-1/composite luma_4p2}} at 4.2 MHz). With it on there is a
hole around the frequency of the color ripple, reaching
{{m leitch-x75-2/composite curve.low}} at
{{m leitch-x75-2/composite curve.low_mhz}}, and detail is at half strength by
{{m leitch-x75-2/composite luma_m6db}}.
{{page eval-composite "Composite in"}} shows what that hole looks like on the
chart. The report flags this one capture as placed a little less surely
than the others, and that page quotes its note.

### DPS 470: softer, and it rings

The DPS 470's two captures differ in two settings at once. Their file names
give a Sync Mode ("Syn" or "TBC") and a TBC Mode ("normal" or "extreme").
The unit's manual says which kind of signal each setting is meant for, and
{{page eval-settings "Device settings in each capture"}} quotes it. In the
second group the response at 4.2 MHz goes from
{{m dps-470-1/composite luma_4p2}} to {{m dps-470-2/composite luma_4p2}},
with a dip near the ripple's frequency that reaches
{{m dps-470-2/composite curve.low}}. Ringing beside a sharp edge goes from
{{m dps-470-1/composite ring}} to {{m dps-470-2/composite ring}}, the only
figure in that column of the whole table that is outside both of the
report's bands.

A third group of settings, recorded later, shows which of the two is
responsible. It is the Sync Mode. With that at TBC, the unit measures
{{setting cvbs_dps470-syncmodeTbc-tbcNormal luma_4p2}} at 4.2 MHz whether its
TBC Mode is at Normal or at Extreme.
{{page eval-one-setting "The effect of each setting, one at a time"}} compares
them. The dip is where the maker's own specification for the TBC mode
puts one: "-3 dB (0 - 4.2 MHz NTSC notch at 3.58 MHz)".[@dps-470-brochure p.2]

## S-Video input: the same devices

On S-Video the brightness and the color arrive on separate wires and nothing
has to be separated, so there is less for a setting to change.

{{results rows=leitch-x50-1/svideo,leitch-x50-2/svideo,leitch-x75-a3d-3/svideo,leitch-x75-a3d-4/svideo,leitch-x75-1/svideo,leitch-x75-2/svideo,dps-470-1/svideo,dps-470-2/svideo cols=luma_4p2,c_gain,c_m3db,yc_delay,clipping,cc_moving}}

- **Harris X50 and DPS 470.** The setting changes nothing here beyond the
  last digit. On the Harris X50 the picture moves, as it does on composite.
- **Harris X75-A3D.** The fine detail in the brightness hardly changes
  ({{m leitch-x75-a3d-3/svideo luma_4p2}} and
  {{m leitch-x75-a3d-4/svideo luma_4p2}} at 4.2 MHz). The levels do: the
  brightness gain goes from {{m leitch-x75-a3d-3/svideo luma_gain}} to
  {{m leitch-x75-a3d-4/svideo luma_gain}} and the color gain from
  {{m leitch-x75-a3d-3/svideo c_gain}} to
  {{m leitch-x75-a3d-4/svideo c_gain}}. So does the color's detail: its
  finest detail drops from {{m leitch-x75-a3d-3/svideo c_m3db}} to
  {{m leitch-x75-a3d-4/svideo c_m3db}}, it moves
  {{m leitch-x75-a3d-4/svideo yc_delay}} against the brightness, and the
  strongest colors on the chart are clipped.
- **Leitch X75-PQM.** Off and on agree to the last digit, and both look
  like the Harris X75-A3D with its TBC on: color detail to {{m leitch-x75-1/svideo c_m3db}}, color
  {{m leitch-x75-1/svideo yc_delay}} from the brightness, strong colors
  clipped.

{{crops chroma_bursts leitch-x75-a3d-3/svideo leitch-x75-a3d-4/svideo label=c_m3db scale=1 caption="The chart's three bursts of color stripes, at 0.5, 1.0 and 1.5 MHz, through the Harris X75-A3D on S-Video with its TBC off and then on. With it on, the two finer bursts fade toward gray."}}

The Leitch X75-PQM's S-Video captures hold a result the report leaves
unexplained. On the moving zone plate they show {{m leitch-x75-1/svideo cc_moving}} false color,
with the setting off or on. Every other S-Video capture measures
{{span cc_moving rows=svideo not=leitch-x75-1/svideo,leitch-x75-2/svideo}}.
Something in that unit's S-Video path
mixes brightness into color when the picture moves. What it is, the
measurements do not show.

## A possible reason for a corrector to change the decoding

Why a corrector should change the decoding at all, nothing measured here
says. One textbook offers a reason a designer might do it on purpose. Comb filters separate color from brightness by
comparing one line, or one picture, with the next, and that only works if
the lines arrive exactly when they should. Such separation "cannot be used
on PAL or NTSC signals unless they are perfectly stable", the book says, and
goes on: "Unstable signals such as from colour-under VCRs can only be
separated with a notch filter."[@watkinson p.36]

A videotape recorder is the usual source of an unsteady signal
([part 2](../helical_scan_timing/article.md) shows why). So a machine that
is told to expect one, by switching its TBC on, could reasonably put its
combs aside and fall back on the simple way of separating color. That would
produce a hole like the one measured in the Leitch X75-PQM and the Harris
X75-A3D.

This is a possible explanation and no more. It was not confirmed from either
unit's documents. It does not account for the softer color on S-Video,
where no separating is needed. And it fits only the hole: the Harris
X75-A3D's false color with the setting on is a line comb's, not a notch filter's, as
{{page eval-composite "Composite in"}} shows.

## Summary

- **"TBC" on a front panel names a setting, not one function.** On one of
  four devices nothing that was measured changed with it but the picture's
  place. On the other three the fine detail, the false color or the
  sharpness of the color changed as well.
- **On a clean signal, check what the setting costs before leaving it on.**
  On the Harris X75-A3D, on composite, off and on are the difference between the
  top of the table and the bottom.
- **This page cannot say whether the cost is worth paying.** On a tape whose
  timing wobbles, a corrector may be what makes the picture watchable at
  all, and a soft, steady picture beats a sharp one that tears. That trade
  can only be judged on real tapes, which is what Part 2 is for.

## Settings of each recording

{{settings}}

The Leitch X75-PQM's captures are named only for their TBC setting, so
whether that unit has a comb filter that was not switched on is unknown.
More settings of the Harris X50, the Harris X75-A3D and the DPS 470 are on
{{page eval-one-setting "The effect of each setting, one at a time"}}.
