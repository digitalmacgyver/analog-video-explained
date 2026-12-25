# S-Video in, and the capture card alone

*Analog video from the ground up. Measuring VCRs, TBCs and video processors, part 1.*

[Appendix B3 of the explainers](../s_video/article.md) made a claim: keep
brightness and color on separate wires, and a television no longer has to
guess which is which. This page puts numbers on that claim, from the
{{how-many svideo}} recordings made through S-Video inputs.

It also asks a practical question. The capture card that recorded everything
has analog inputs of its own. On a clean signal, what does a processor in
front of it add?

## False color and fine detail on S-Video input

On composite, the devices in this test are split by how each tells color
from brightness, and the differences are large.
{{page eval-composite "Composite in"}} shows false color on still slanted
detail anywhere from {{span cc_still rows=composite}}.

On S-Video the same figure is {{span cc_still rows=svideo}}, for every one
of the {{how-many svideo}}. Nothing had to be told apart, so nothing was mistaken.

{{results rows=svideo cols=luma_m6db,luma_4p2,cc_still,cc_moving,diag_luma,c_m3db,yc_delay}}

The same goes for fine detail. In
{{count luma_m6db ">5.4 MHz" rows=svideo}} of the {{how-many svideo}}, upright detail
is still above half strength at the top of the chart's wedge, which the
table prints as ">5.4 MHz". The report's grades say it in one line:
four S-Video recordings have all fifteen figures in the "good" band, and
five more have nothing worse than a warning. No composite recording manages
either.

## Remaining differences between S-Video recordings

### Color detail

The largest difference left is in the color. The chart has three bursts of
colored stripes, at 0.5, 1.0 and 1.5 MHz, and the finest of them comes
through some devices whole and through others hardly at all. The figure is
the chroma −3 dB point, and on S-Video it runs from
{{m aja-fs1/svideo c_m3db}} to beyond 1.5 MHz.

{{crops chroma_bursts snell-iq/svideo snell-machmsc/svideo aja-fs1/svideo datavideo-se-900/svideo label=c_m3db scale=1.5 caption="The chart's three bursts of color stripes on S-Video input. The finest burst, at 1.5 MHz, is the one on the right of each picture."}}

The report grades the lower of these figures as warnings. Narrow color is
not a fault of the kind false color is: nothing is put into the picture
that was not there. Whether a device's figure is its makers' choice, these
measurements cannot say.
[Color bandwidth: why color stays less sharp than brightness](../s_video/article.md#color-bandwidth-why-color-stays-less-sharp-than-brightness)
explains why color has less detail than brightness to begin with.

### Two devices that behave as if the signal were composite

Two results on S-Video look like the work of a comb filter, where no comb
filter should have anything to do.

- **DPS 470.** Slanted detail near the color ripple's frequency comes
  through at {{m dps-470-1/svideo diag_luma}} on S-Video, at both of its
  settings. In every
  other S-Video recording that figure is
  {{span diag_luma rows=svideo not=dps-470-1/svideo,dps-470-2/svideo}}. Its
  color is also late, by {{m dps-470-1/svideo yc_delay}}.
- **Leitch X75-PQM.** On the moving zone plate its two S-Video recordings show
  {{m leitch-x75-1/svideo cc_moving}} false color. Every other S-Video
  recording shows
  {{span cc_moving rows=svideo not=leitch-x75-1/svideo,leitch-x75-2/svideo}}.

The report's own summary of each recording says as much. Its note on the
Leitch X75-PQM reads "{{m leitch-x75-1/svideo note "S-Video input"}}". Why either
device does this, the measurements do not say.

### Levels

Several S-Video recordings are marked down for black level, gain or
clipping. For some devices the fault is the same on both inputs: the For.A
FA-9100 and the DataVideo STC-100 leave black high either way. For others
the inputs differ. The Leitch X75-PQM clips strong color on S-Video and not
on composite, and the Blackmagic Design DeckLink Studio 4K alone compresses
white on S-Video only. {{page eval-levels "Levels: setup, gain and clipping"}} covers all of
them.

## The capture card with no processor

Two of the {{how-many captures}} recordings have no processor in them. The generator
was plugged straight into the analog inputs of the capture card, a
Blackmagic Design DeckLink Studio 4K, once as S-Video and once as composite.

| | S-Video into the card | Composite into the card |
|---|---|---|
| Place among the {{how-many captures}} | {{m blackmagicdecklinkstudio4k/svideo place}} | {{m blackmagicdecklinkstudio4k/composite place}} |
| Fine detail at 4.2 MHz | {{m blackmagicdecklinkstudio4k/svideo luma_4p2}} | {{m blackmagicdecklinkstudio4k/composite luma_4p2}} |
| False color, still slanted detail | {{m blackmagicdecklinkstudio4k/svideo cc_still}} | {{m blackmagicdecklinkstudio4k/composite cc_still}} |
| False color, moving zone plate | {{m blackmagicdecklinkstudio4k/svideo cc_moving}} | {{m blackmagicdecklinkstudio4k/composite cc_moving}} |
| Slanted detail near the ripple | {{m blackmagicdecklinkstudio4k/svideo diag_luma}} | {{m blackmagicdecklinkstudio4k/composite diag_luma}} |
| Finest color detail | {{m blackmagicdecklinkstudio4k/svideo c_m3db}} | {{m blackmagicdecklinkstudio4k/composite c_m3db}} |
| Decoder, as the report infers it | {{m blackmagicdecklinkstudio4k/svideo decoder_guess}} | {{m blackmagicdecklinkstudio4k/composite decoder_guess}} |

**On S-Video the card needs no help that this test can see.** Fourteen of
its fifteen figures are in the "good" band. The fifteenth is a warning, and
the report's note on it reads
"{{m blackmagicdecklinkstudio4k/svideo note "white is compressed"}}".

**On composite it is held back by how it separates color.** Its figures are
those of a line comb: clean on upright detail, wrong on slanted detail.

{{crops burst_300TVL blackmagicdecklinkstudio4k/svideo blackmagicdecklinkstudio4k/composite snell-machhd/composite label=cc_still scale=1.5 caption="The chart's slanted stripes at 300 TV lines. From left: S-Video straight into the card; composite straight into the card; composite through the Snell & Wilcox MACH HD and into the card digitally. The figure under each is the report's for still slanted detail, the worse of the chart's two slanted bursts, so it can be more than this one burst shows."}}

So for a clean composite source, a processor can improve on the card.
Through the Snell & Wilcox MACH HD, which the report takes to have a frame
comb, the false color on the chart's still slanted detail falls from
{{m blackmagicdecklinkstudio4k/composite cc_still}} to
{{m snell-machhd/composite cc_still}}. For a clean S-Video source, a
processor adds little that these measurements can show.

That is a statement about clean signals and nothing more. The reason to put
a processor in front of a capture card is usually a tape whose timing
wobbles, and no tape was played here. Whether the card alone can hold such a
picture steady is a question for Part 2.

## Small differences and the ranking

The table's ranking puts the Snell & Wilcox IQDEC05 first on S-Video by a
clear margin.
The margin is made of many small wins: slightly flatter detail, slightly
finer color, slightly less ringing.

Take fine detail at 4.2 MHz. The Snell & Wilcox IQDEC05 measures
{{m snell-iq/svideo luma_4p2}} and the Snell & Wilcox MACH HD
{{m snell-machhd/svideo luma_4p2}}. That is a difference of about one part
in twenty in the contrast of the very finest stripes. The report's authors
give a rule of thumb that the eye needs a change of roughly 1 to 2 dB before
it notices. By that rule these two are the same picture, and so are a color
figure of {{m snell-machhd/svideo c_m3db}} and one beyond 1.5 MHz. The
ranking counts them as different places all the same.

The safer reading is by group. On S-Video the Snell & Wilcox IQDEC05, the
Snell & Wilcox MACH HD, the Harris X50, the Harris X75-A3D with its TBC off,
and the Blackmagic Design DeckLink Studio 4K alone are all in one class, and this test cannot order them in a way a
viewer would see.

## Limitations

This page cannot tell you:

- **What a tape's S-Video looks like.** The S-Video here came straight from
  a generator. A videocassette recorder's S-Video output has been
  through the tape first, where the color was stored in a narrower form.
  [Appendix D](../color_under/article.md) explains that.
- **Anything about unsteady signals.** As on every page of Part 1.
- **Other units or other settings.** One unit of each device was measured,
  at the settings in {{page eval-results "All results"}}.
