# Composite in: three ways to split color from brightness, measured

*Analog video from the ground up. Measuring video processors, part 1.*

A composite signal carries brightness and color on one wire, and whatever
receives it has to take the two apart again.
[The comb filter explainer](../comb_filters/article.md) showed three ways of
doing that on a toy television, and what each one costs. This page shows the
same three costs in recordings of real equipment: eighteen captures of one
test chart, sent as composite into fourteen devices.

No device was opened for this page. Which kind of decoder a device has is
**inferred** from the picture it made, and each section below says what was
measured before it says what that suggests. The units are explained in
{{page eval-measures "Reading the measures"}}, and the whole table is in
{{page eval-results "All results"}}.

## The chart patterns that test a decoder

The picture is Snell & Wilcox Test Chart #2. Its makers list among its uses
the "evaluation of cross-colour effects with conventional and comb type
decoders".[@chart2 p.2] Four parts of it do that work here.

- **The frequency wedge.** Upright stripes that get finer down the picture,
  from 1.5 MHz to 5.5 MHz.[@chart2 p.2] It shows how much fine brightness
  detail comes through. Its stripes are the same on every line.
- **Bursts of upright stripes** near the color ripple's frequency, one of
  them at 3.58 MHz, the frequency of the ripple itself.[@chart2 p.2] To a
  decoder that sorts by frequency alone, these are color. The report
  measures five such bursts and gives the false color on the worst of them.
- **Slanted bursts** at 300 and 400 TV lines.[@chart2 p.2] Detail this fine
  sits close to the ripple's frequency, and because it slants, it changes
  from one line to the next the way color does.
- **The moving zone plate**, a set of rings that travels across the picture.
  The chart's description calls it "especially useful for checking line or
  frame based comb decoders".[@chart2 p.3]

Two faults are measured on them. Brightness detail painted as color is
**cross-color**: the report gives its strength as a share of a fully
saturated color, so 100% means the false color is as strong as color gets.
Brightness detail that goes missing is given as a loss in dB.

## One slanted burst through four devices

{{crops burst_300TVL snell-iq/svideo snell-machhd/composite aja-fs1/composite leitch-x75-2/composite label=cc_still scale=1.25 caption="The slanted burst at 300 TV lines, cut from four recordings. The figure under each is the false color the report measured on the chart's still slanted detail: the worse of its two slanted bursts, so it can be more than this one burst shows."}}

The first picture is the chart sent as S-Video. Color has a wire of its own
there, nothing has to be separated, and the stripes come out black and white
as they were drawn. The other three are the same chart sent as composite.
One is as clean as the S-Video picture. Two are painted in color that was
never in the chart.

Those three are the three ways.

## The frame comb: clean while nothing moves

Four captures show almost no false color on any still pattern: the Snell &
Wilcox MACH HD, the Harris X50 with its corrector off and on, and the Harris
X75-A3D with its comb filters on. On the still slanted detail they measure
{{span cc_still snell-machhd/composite leitch-x50-1/composite leitch-x50-2/composite leitch-x75-a3d-2/composite}}
false color, and the slanted detail itself is kept whole
({{span diag_luma snell-machhd/composite leitch-x50-1/composite leitch-x50-2/composite leitch-x75-a3d-2/composite}}
against the chart as drawn). Two more follow the same pattern, the Panasonic
ES35V and the For.A FA-9100
({{span cc_still panasonic-es35v/composite fora-fa-9100/composite}}).

A decoder that compares each picture with the one before can do this. The
ripple is upside down from one picture to the next, so on a picture that is
standing still, adding and subtracting two pictures separates brightness
from color exactly.[@sw-decoder p.5] Engineers call it a **frame comb** or a
**3D comb**, and that is what the report infers for all six.

The chart is a still picture, which is the frame comb's best case. One part
of it moves:

{{crops zone snell-iq/svideo snell-machhd/composite leitch-x50-1/composite leitch-x75-a3d-2/composite label=cc_moving scale=1.25 caption="The moving zone plate in one frame of four recordings: S-Video first, then three composite captures that are clean on every still pattern. The four colored patches are where the rings come close to the ripple's frequency."}}

On the moving plate the same six captures measure
{{span cc_moving snell-machhd/composite leitch-x50-1/composite leitch-x50-2/composite leitch-x75-a3d-2/composite panasonic-es35v/composite fora-fa-9100/composite}}
false color. Where something moves, this picture and the one before are no
longer alike, and the sum goes wrong. One textbook is blunt about it: "even
the slightest image motion will result in cross effects and
blur."[@watkinson p.36] A practical frame comb watches for movement and
falls back on another method where it finds some.[@sw-decoder p.5] Whether
these six do so was not measured. The figures are what was left in the
picture, whatever each device did about the movement.

## The line comb: clean on upright detail, wrong on slanted

Five captures share a different signature: the Blackmagic Design DeckLink
Studio 4K alone, the AJA FS1, the DPS 470 in its "Syn" mode, the Leitch
X75-PQM with its corrector off, and the Hotronic AT61 chain. On the still slanted detail they measure
{{span cc_still blackmagicdecklinkstudio4k/composite aja-fs1/composite dps-470-1/composite leitch-x75-1/composite hotronic-at61/composite}}
false color, and the slanted detail itself comes through at
{{span diag_luma blackmagicdecklinkstudio4k/composite aja-fs1/composite dps-470-1/composite leitch-x75-1/composite hotronic-at61/composite}}
against the chart as drawn. Four more show the same false color with a deeper loss
({{span diag_luma snell-iq/composite snell-machmsc/composite datavideo-se-900/composite datavideo-standardsconverter/composite}}):
the Snell & Wilcox IQDEC05, the Snell & Wilcox MACH I M.Sc, the DataVideo
SE-900 and the DataVideo STC-100.

The same nine captures are nearly untouched on upright detail. At 4.2 MHz,
the finest detail a broadcast carries, the wedge comes through at
{{span luma_4p2 blackmagicdecklinkstudio4k/composite aja-fs1/composite dps-470-1/composite leitch-x75-1/composite hotronic-at61/composite snell-iq/composite snell-machmsc/composite datavideo-se-900/composite datavideo-standardsconverter/composite}},
and the worst of the upright bursts shows
{{span yc.cc_vertical_pct blackmagicdecklinkstudio4k/composite aja-fs1/composite dps-470-1/composite leitch-x75-1/composite hotronic-at61/composite snell-iq/composite snell-machmsc/composite datavideo-se-900/composite datavideo-standardsconverter/composite}}
false color.

That is what comparing each line with the line above it would do, and the
report infers a **line comb** (a **2D comb**) for all nine. Upright stripes
are the same on both lines, so the comb sorts them correctly. A slanted
stripe near the ripple's frequency differs from one line to the next, as
color does, and is taken for color. The textbook says the same of real
pictures: "man-made subjects such as buildings give good results, but more
natural scenes containing diagonal edges are less
successful."[@watkinson p.39]

Two cautions about this group.

The Snell & Wilcox IQDEC05 gives the best S-Video capture in the whole table
({{m snell-iq/svideo place}}) and is {{m snell-iq/composite place}} on
composite. The difference is this one signature and nothing else: its
levels, its color and its upright detail are as good on composite as on
S-Video.

The Hotronic AT61 has composite in and composite out, so another device had
to decode its output, and here that was the Snell & Wilcox MACH HD. The row
describes
the two together. The data cannot say which of them produced the line-comb
signature.

## The notch: a hole in the detail

{{chart response snell-machhd/composite aja-fs1/composite leitch-x75-2/composite caption="How much of the wedge's detail comes through, against how fine the detail is. 0 dB is all of it. The Snell & Wilcox MACH HD and the AJA FS1 lie on top of one another near the top: upright stripes do not tell these two apart."}}

One capture is unlike all the others: the Leitch X75-PQM with its corrector on.
Its response has a hole centered on the ripple's frequency, reaching
{{m leitch-x75-2/composite curve.low}} at
{{m leitch-x75-2/composite curve.low_mhz}}. Detail has fallen to half
strength by {{m leitch-x75-2/composite luma_m6db}} (about
{{m leitch-x75-2/composite luma_m6db tv-lines}}), and at 4.2 MHz it stands at
{{m leitch-x75-2/composite luma_4p2}}.

{{crops wedge snell-machhd/composite leitch-x75-2/composite scale=0.5 caption="The frequency wedge through the Snell & Wilcox MACH HD and through the Leitch X75-PQM with its corrector on. The marks at the right are the report's frequency scale."}}

The hole does not buy clean color. The upright bursts, which every other
composite capture leaves almost untouched
({{span yc.cc_vertical_pct rows=composite not=leitch-x75-2/composite}} on
the worst of them), come out here with as much as
{{m leitch-x75-2/composite yc.cc_vertical_pct}} false color, and the slanted
detail with {{m leitch-x75-2/composite cc_still}}.

This is the signature of the simple way: brightness through a **notch
filter**, which cuts out a band around the ripple, and color through a
filter that keeps only that band.[@watkinson p.35] Both costs are the ones
the books give. Sets built this way made a picture that "was quite
soft",[@watkinson p.35] and with simple filters "all luminance information
1 MHz either side of the sub-carrier is decoded as
cross-color".[@sw-decoder p.4] The report infers a notch filter for this
capture.

### A dip in the response with a line comb's false color

Two more captures have a hole in the same place: the Harris X75-A3D with its
corrector on and its combs off
({{m leitch-x75-a3d-1/composite curve.low}} at
{{m leitch-x75-a3d-1/composite curve.low_mhz}}, half strength by
{{m leitch-x75-a3d-1/composite luma_m6db}}), and the DPS 470 in its "TBC"
mode ({{m dps-470-2/composite curve.low}} at
{{m dps-470-2/composite curve.low_mhz}}, and
{{m dps-470-2/composite luma_4p2}} at 4.2 MHz).

Their false color is not the notch's, though. The upright bursts are clean
({{span yc.cc_vertical_pct leitch-x75-a3d-1/composite dps-470-2/composite}} on the worst of them)
and the slanted detail is not
({{span cc_still leitch-x75-a3d-1/composite dps-470-2/composite}}), which is
the line comb's pattern. The report's automatic label for both is "2D (line)
comb". What was measured is a dip in the brightness response together with a
line comb's false color. Whether that is a comb followed by a filter, or
something else, these measurements cannot say.

All three of the captures with a hole were made with a setting named "TBC"
selected, and the same devices measure very differently at their other
setting.
That is the subject of
{{page eval-tbc-on "What \"TBC on\" does to a clean signal"}}.

## All eighteen composite recordings compared

{{chart false-color rows=composite caption="False color on the still slanted detail and on the moving zone plate, for every composite capture."}}

Compare down a column of marks, not across a row. The still and the moving
figures are measured on different patterns, so a device whose moving figure
is lower than its still one has not done better on movement. The chart's
point is the gap at the left: six captures with almost no false color on a
still picture, twelve with nearly all of it, and nothing in between.

{{results rows=composite cols=luma_m6db,luma_4p2,cc_still,cc_moving,diag_luma}}

Click a heading to sort by it. A figure marked with a triangle is in the
report's warning band, and one marked with a cross is outside both bands.
The bands are the report's own working thresholds, not an industry standard;
{{page eval-results "All results"}} gives each band and where it comes from,
and explains what Rank averages and why small differences in it mean
nothing.

## Limitations

This page cannot tell you:

- **What is inside any device.** "Frame comb", "line comb" and "notch" are
  readings of a signature. A device might reach the same picture another
  way.
- **How these decoders treat ordinary pictures.** Apart from the zone plate
  everything on the chart is still, which shows a frame comb at its best. A
  decoder that changes its method from spot to spot is hardest to judge:
  "there will always be signals which will not be handled well by any
  mode."[@watkinson p.40] Noise, movement in real scenes and the choices an
  adaptive decoder makes are not assessed here.
- **What another setting would have done.** Each device was measured as one
  unit, at the settings its capture is named for. The Leitch X75-PQM's
  captures record only whether its corrector was on, so whether that unit has a
  better comb that was not switched on is unknown.
- **How surely one capture was placed.** The notch is read from the Leitch
  X75-PQM's capture with its corrector on, and the report flags that capture:
  "{{m leitch-x75-2/composite note "chart position degraded"}}". Its figures
  were read from a chart found a little less surely than the others'.
- **Anything about tape.** The signal came from a generator and was steady.
  A decoder's behavior on a signal that wobbles is a different question, and
  it is the one Part 2 will ask.
