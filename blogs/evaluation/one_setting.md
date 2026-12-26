# The effect of each setting, one at a time

*Analog video from the ground up. Measurements on a test chart.*

Two recordings of the test chart can differ in several settings at once, and
then the difference belongs to all of them together. This page has only
recordings that differ in one. It also has some that differ in none, which
show how large a difference has to be before it means anything.

{{page eval-measures "Reading the measures"}} explains the units used here,
and {{page eval-settings "Device settings in each capture"}} says what each
control is for in the words of its device's manual.

## The recordings compared

The chart was recorded {{setting-count captures}} times. The other pages
about the chart show {{setting-count shown words}} of these recordings, and the
{{setting-count more words}} that this page adds were made with the same
generator and measured in the same way. They are of four devices, recorded
again and again with their settings changed. In
{{setting-count pairs}} pairs of recordings the file names give the same
device, the same input and the same settings, except for one. Those pairs
are the subject of this page.

The file names give the settings. On the Snell & Wilcox MACH HD, where a
recording was not labeled with its pedestal setting or its Sync Mode, those
two are read from the picture: a pedestal left in raises black, and the
unit's scaling filters soften detail from line to line.

## The size of a difference that means something

Three kinds of comparison were made in which no setting that matters was
changed. The table gives the most by which each figure differed in each.

{{alike}}

- **Frames of one recording.** {{setting-count frame-captures words capital}}
  recordings were each measured at {{setting-count frames words}} moments.
  The picture on the chart is the same each time, so this is how finely the
  measuring itself can tell two pictures apart. The moving pattern is the
  exception: its figure depends on where the pattern happens to be.
- **Idle comb off and on.** On S-Video,
  brightness and color come in on separate wires, and a comb filter has
  nothing to separate. Switching the Harris X50's on and off there gave two
  recordings as alike as two frames of one.
- **Same settings twice.** The Snell & Wilcox MACH HD was recorded twice on
  composite with the same settings in the name. Only the brightness gain is
  far apart, by {{changed cvbs_machhd-pedOn cvbs_machhd-pedOn_take2 luma_gain size}}.
  A small turn of
  [its Contrast control](#levels-color-noise-and-scaling-the-snell--wilcox-mach-hd)
  would make that difference.

{{setting-crops levels cvbs_machhd-pedOn cvbs_machhd-pedOn_take2 label=luma_gain scale=0.9 caption="The chart's white, gray and black cells in two recordings of one device with the same named settings. White is duller in the first."}}

This is how to read a difference between any two recordings of the chart:

1. **No larger than the first two columns:** it means nothing.
2. **Larger than those, and no larger than the third:** the two recordings
   differ, by no more than two recordings of one device at the same settings
   did. It is no evidence that one device, or one setting, is better.
3. **Larger than all three:** the devices were working differently.

The third column rests on one pair through one device, so it is a guide and
not a limit.

In the tables below, a change is given as the figure before and the figure
after. "Same" means that the figure moved no more than it does between the
frames of one recording, or that both are printed alike.

## Comb filters on composite input

A comb filter tells color from fine detail by comparing nearby lines, or one
picture with the next.
[Color and brightness: comb filters](../comb_filters/article.md) shows how.

### Harris X50 and Snell & Wilcox MACH HD: one comb setting

{{one-setting x50:comb machhd:comb in=composite cols=cc_still,cc_moving,diag_luma,c_m3db,yc_delay}}

{{setting-crops burst_300TVL scale=1.15 cvbs_x50-combOff-tbcOff cvbs_x50-combOn-tbcOff cvbs_machhd-pedOn-combOff-accOff-ctiOff-nrOff cvbs_machhd-pedOn-combOn-accOff-ctiOff-nrOff say=comb label=cc_still caption="The slanted burst at 300 TV lines through two devices, each with its comb setting off and then on. The chart has only black and white here. The figure is measured on the worse of the chart's two slanted bursts."}}

**On composite, false color on a still picture depends on this setting.** With
it off, both devices turn still slanted detail into strong false color, as
most of the devices on {{page eval-composite "Composite in"}} do.
With it on, almost none is left, and the slanted detail itself comes back.
The finest color detail comes through better as well.

### Harris X75-A3D: frame, field and line combs

This unit has three comb settings, and each can be on or off by itself.

{{setting-crops burst_300TVL scale=1.15 cvbs_x75a3d-frameCombOff-fieldCombOff-lineCombOff-tbcOff cvbs_x75a3d-frameCombOff-fieldCombOff-lineCombOn-tbcOff cvbs_x75a3d-frameCombOff-fieldCombOn-lineCombOff-tbcOff cvbs_x75a3d-frameCombOn-fieldCombOff-lineCombOff-tbcOff say=frameComb,fieldComb,lineComb label=cc_still caption="The same burst through the Harris X75-A3D with all three combs off, and with each of them on alone."}}

{{one-setting x75a3d:frameComb x75a3d:fieldComb x75a3d:lineComb in=composite cols=cc_still,cc_moving,diag_luma,luma_4p2}}

- **The frame comb does the work on a still picture.** With it on, the other
  two settings change nothing in the still figures. With it off, no
  combination of the other two brings false color on still slanted detail
  below
  {{setting-span cc_still cvbs_x75a3d-frameCombOff-fieldCombOn-lineCombOff-tbcOff}}.
- **Any one of the three restores the finest upright detail.** With all three
  off the unit passes 4.2 MHz at
  {{setting cvbs_x75a3d-frameCombOff-fieldCombOff-lineCombOff-tbcOff luma_4p2}},
  and with any of them on it loses nothing there.

### The moving pattern

No setting cleans the moving pattern. Over all the composite recordings, its
false color runs from {{setting-span cc_moving in=composite}}. A frame comb
compares one picture with the next, and where the picture has moved in
between, the two do not match.

## TBC settings

{{page eval-tbc-on "What \"TBC on\" does to a clean signal"}} compares
devices with their time base corrector off and on. For two of them more than
one setting differed between the recordings on that page. These pairs differ
in one.

{{one-setting x50:tbc x75a3d:tbc x75pqm:tbc in=composite cols=luma_4p2,cc_still,diag_luma,c_m3db}}

{{setting-crops wedge cvbs_x75a3d-frameCombOff-fieldCombOff-lineCombOff-tbcOff cvbs_x75a3d-frameCombOff-fieldCombOff-lineCombOff-tbcOn cvbs_dps470-syncmodeSyn-tbcNormal cvbs_dps470-syncmodeTbc-tbcNormal say=tbc,syncmode label=luma_4p2 scale=0.55 caption="The frequency wedge, in which the stripes get finer from top to bottom. The Harris X75-A3D with all its combs off, its TBC Mode off and then on; the DPS 470 with its Sync Mode at Synchronizer and then at TBC."}}

- **Harris X50.** Nothing changes that was measured, with its comb on or off,
  except where the picture sits.
- **Harris X75-A3D.** The corrector costs fine detail by itself, not only
  because the combs have to be off while it is on. With the combs off in both
  recordings, switching it on takes another
  {{changed cvbs_x75a3d-frameCombOff-fieldCombOff-lineCombOff-tbcOff cvbs_x75a3d-frameCombOff-fieldCombOff-lineCombOff-tbcOn luma_4p2 size}}
  at 4.2 MHz and softens the color. It also moves the color sideways, by
  {{changed cvbs_x75a3d-frameCombOff-fieldCombOff-lineCombOff-tbcOff cvbs_x75a3d-frameCombOff-fieldCombOff-lineCombOff-tbcOn yc_delay size}}.
- **Leitch X75-PQM.** This is the largest loss of detail on the page:
  {{changed cvbs_x75pqm-tbcOff cvbs_x75pqm-tbcOn luma_4p2 size}} at 4.2 MHz.

### DPS 470: Sync Mode and TBC Mode

{{one-setting dps470:syncmode dps470:tbc cols=luma_4p2,diag_luma,c_m3db,ring}}

**On composite the Sync Mode makes the difference and the TBC Mode does
not.** Set to TBC, the Sync Mode costs
{{changed cvbs_dps470-syncmodeSyn-tbcNormal cvbs_dps470-syncmodeTbc-tbcNormal luma_4p2 size}}
at 4.2 MHz and adds ringing beside sharp edges. The TBC Mode, Normal or
Extreme, changes almost nothing on this chart. The unit's manual gives it for
kinds of deck: Normal is "used for high-end broadcast
VCRs"[@dps-470-manual p.32] and the other choice is for "home type or extreme
head switch VCRs".[@dps-470-manual p.32] There is no deck here. On S-Video
neither setting moves a figure in the table by more than one in its last
digit.

## Levels, color, noise and scaling: the Snell & Wilcox MACH HD

This unit was recorded with its pedestal, color gain (ACC), color edges (CTI)
and noise reduction (NR) switched one at a time.

{{one-setting machhd:ped machhd:acc machhd:cti machhd:nr in=composite cols=black,luma_gain,c_gain,c_m3db}}

{{setting-crops levels cvbs_machhd-pedOff-combOff-accOff-ctiOff-nrOff cvbs_machhd-pedOn-combOff-accOff-ctiOff-nrOff say=ped label=black scale=0.9 caption="The chart's white, gray and black cells through the Snell & Wilcox MACH HD with its pedestal setting off and then on."}}

- **Analog pedestal in.** An NTSC signal has its black raised a little, by a
  step called setup or pedestal. With the setting on, the unit takes the step
  out and black is where it belongs. With it off, black measures
  {{setting cvbs_machhd-pedOff-combOff-accOff-ctiOff-nrOff black}}, which is
  the size of the step.
  {{page eval-levels "Levels: setup, gain and clipping"}} has more on it.
- **Analog ACC.** It raises the color gain by
  {{changed cvbs_machhd-pedOn-combOn-accOff-ctiOff-nrOff cvbs_machhd-pedOn-combOn-accOn-ctiOff-nrOff c_gain size}}
  and changes nothing else.
- **Analog CTI.** It lets slightly finer color detail through.
- **Analog NR.** The noise reduction changes nothing here. The chart comes
  clean from its generator, so there is hardly any noise to reduce.

Two more controls show in the recordings:

- **Contrast.** This control scales the brightness up or down, "in 0.2dB
  steps".[@snell-mach-hd p.32] The setting that would give the measured brightness can be worked
  out, taking the control as one gain for the whole signal. With the pedestal off and Sync Mode on, the picture has
  {{gain cvbs_machhd-pedOff-ctiOn-nrOn-syncOn cvbs_machhd-pedOff-combOff-accOff-ctiOff-nrOff}} of the brightness it has in the recording above with the
  pedestal off. That is a gain of {{gain cvbs_machhd-pedOff-ctiOn-nrOn-syncOn cvbs_machhd-pedOff-combOff-accOff-ctiOff-nrOff db}}, and the nearest step
  of the control is {{gain cvbs_machhd-pedOff-ctiOn-nrOn-syncOn cvbs_machhd-pedOff-combOff-accOff-ctiOff-nrOff step}}. The same gain should bring black from
  {{setting cvbs_machhd-pedOff-combOff-accOff-ctiOff-nrOff black}} to {{gain cvbs_machhd-pedOff-ctiOn-nrOn-syncOn cvbs_machhd-pedOff-combOff-accOff-ctiOff-nrOff black}}, and black measures
  {{setting cvbs_machhd-pedOff-ctiOn-nrOn-syncOn black}}. The two recordings with the same settings come
  out at
  {{gain cvbs_machhd-pedOn cvbs_machhd-pedOn-combOff-accOff-ctiOff-nrOff db}} and {{gain cvbs_machhd-pedOn_take2 cvbs_machhd-pedOn-combOff-accOff-ctiOff-nrOff db}}
  in the same way.
- **Sync Mode.** "When Sync Mode is On, the scaling filters are disabled
  giving transparent operation".[@snell-mach-hd p.37] With it off, the
  filters soften detail from line to line. On composite, stripes at 300 TV
  lines down the picture keep {{setting cvbs_machhd-pedOff-syncOff v300}} of
  their strength, against {{setting cvbs_machhd-pedOff-ctiOn-nrOn-syncOn v300}} with it on, and
  slanted detail falls from {{setting cvbs_machhd-pedOff-ctiOn-nrOn-syncOn diag_luma}} to
  {{setting cvbs_machhd-pedOff-syncOff diag_luma}}. S-Video shows the same.

## The signal played back from a recording

One recording of the chart did not come from the generator directly. The
generator's signal had been recorded, and a Red Pitaya Stemlab 125-14 played
it back into the Snell & Wilcox MACH HD. If that gave the same picture, a signal could be
kept and used again without its generator.

{{playback}}

Against both direct recordings, the playback loses fine detail, turns the hue
a little, puts the color a little earlier and clips white. Part of the gap
in brightness gain between the two direct recordings is the pedestal's, as the
table above shows, and the rest is what a small turn of Contrast would make.

## Limitations

This page cannot tell you:

- **What any of these settings does to a tape.** The signal is steady and
  clean. A corrector, a color gain control and a noise reducer are made for
  signals that are neither.
- **How surely a small change belongs to its setting.** Each pair was made
  once. A change just above the spread of one recording's frames is not proof
  that the setting made it.
- **What a setting does on another device.** Two controls with one name can
  do different things, as the TBC settings above show.

{{setting-data "The figures for every recording on this page"}} are published
with the site as one file.
