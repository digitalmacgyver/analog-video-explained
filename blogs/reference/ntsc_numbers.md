# NTSC in numbers

*Analog video from the ground up. Reference.*

Unless a row says otherwise, these are the values in the studio standard
for the 525-line color signal, SMPTE 170M-2004. The explainers give the
reasons behind them, and each section links to the one that does.

## Rates

Every rate in the signal is tied to the others by whole-number ratios, so
one frequency fixes them all.

| Quantity | Value | Source |
|---|---|---|
| Color subcarrier | 3.579545 MHz, which is 63/88 of 5 MHz, held within 10 Hz | [@smpte170m p.7] |
| Subcarrier cycles in one line | 227½ | [@smpte170m p.8] |
| Line rate | 15,734.26 lines a second, which is 2/455 of the subcarrier | [@smpte170m p.8; @pritchard p.77] |
| Time for one line | 63.556 µs | [@smpte170m p.9] |
| Lines in a frame | 525, in two interlaced fields of 262½ | [@smpte170m p.8; @gvg p.8] |
| Field rate | 59.94 fields a second, which is 2/525 of the line rate | [@smpte170m p.8] |
| Time for one field, and for one frame | 16.6833 ms and 33.3667 ms | [@smpte170m p.13] |
| The rates before color | 15,750 lines and 60 fields a second | [@att1963 p.12] |
| Why they changed | the line rate was set at 4.5 MHz divided by 286, and the new rates "fell within the previous tolerance ranges" | [@pritchard p.77] |

**The last digits of the line rate.** Documents print it three ways. The
studio standard prints "15,734.265 ...Hz", the broadcasting rules print
15,734.264, and a review of 1977 prints 15,734.26.[@smpte170m p.8; @cfr-73-682; @pritchard p.77]
They do not disagree about the signal. The first is what a subcarrier of
exactly 63/88 of 5 MHz gives, and the second is what that figure rounded to
3.579545 MHz gives. These pages write 15,734.26.

[Part 1](../simple_cvbs_signals/article.md) explains lines, fields and
frames. [Appendix C](../rf_broadcast/article.md#the-origin-of-the-line-rate-15734-lines-a-second)
explains why the rates moved when color arrived.

## Signal levels

Levels are counted in IRE units, on a scale that puts the resting level of
the signal at 0 and white at 100.

| Level | Value | Source |
|---|---|---|
| White | 100 IRE | [@smpte170m p.8] |
| Black (the "setup") | 7.5 IRE | [@smpte170m p.8] |
| Blanking, the resting level | 0 IRE | [@smpte170m p.8] |
| Sync tip | −40 IRE | [@smpte170m p.8] |
| Colorburst, from trough to crest | 40 IRE | [@smpte170m p.8] |
| Sync tip to white | 140 IRE, which is 1 V on a studio cable | [@smpte170m p.15] |
| One IRE unit | 1/140 of that, about 7.14 mV | [@tek-ntsc p.10] |
| White and sync tip in volts | 0.714 V above the resting level and 0.286 V below it | [@smpte170m p.19] |
| The same unit in an older book | "IEEE units in each direction from blanking level" | [@ennes p.53] |

## Line timing

Times are counted from the middle of the falling edge that begins the sync
pulse.

| Part of the line | Value | Source |
|---|---|---|
| Front porch | 1.5 µs | [@smpte170m p.9] |
| Sync pulse | 4.7 µs | [@smpte170m p.9] |
| Colorburst begins | 19 cycles of the subcarrier after the sync pulse begins, which is 5.3 µs | [@smpte170m pp.9-10; @tek-tv p.73] |
| Colorburst lasts | 9 cycles, give or take one | [@smpte170m p.9] |
| Picture begins | 9.2 µs after the sync pulse begins | [@smpte170m p.9] |
| The whole gap between lines (horizontal blanking) | 10.7 µs, which is 16.8% of a line | [@smpte170m p.9; @tpg20 p.47] |
| An edge takes | 140 ns to rise or fall | [@smpte170m p.9] |

Older documents give slightly different widths. The whole gap is 10.9 µs
in drawings of the earlier studio standard and about 11.1 µs in texts that
follow the broadcasting rules.[@tek-tv p.13; @att1963 p.12] The differences
are a fraction of a percent of a line.

## Vertical blanking interval

| Quantity | Value | Source |
|---|---|---|
| Lines with no picture | 20 in each field | [@smpte170m p.13] |
| Vertical sync | nine lines: six equalizing pulses, a long pulse cut by six serrations, six more equalizing pulses | [@smpte170m p.13] |
| An equalizing pulse | 2.3 µs wide | [@smpte170m p.13] |
| A serration | 4.7 µs wide | [@smpte170m p.13] |
| Colorburst during those nine lines | none | [@smpte170m pp.8-9] |
| Where each field starts on the screen | the first at the top left, the second at the top center | [@att1963 p.10; @gvg p.8] |

## Color encoding

| Quantity | Value | Source |
|---|---|---|
| Brightness (luma) from red, green and blue | 0.299 red + 0.587 green + 0.114 blue | [@smpte170m p.4] |
| The two color signals | B−Y and R−Y, the "color-difference signals" | [@smpte170m p.4] |
| Their scaling before they go on the subcarrier | B−Y to 0.492 of its size, R−Y to 0.877 | [@smpte170m p.16] |
| How far the signal swings on full-strength color bars | up to 130.8 IRE and down to −23.3 IRE | [@smpte170m p.17] |
| One cycle of the subcarrier lasts | 279.37 ns, so one degree of it is 0.776 ns | [@gvg p.30] |
| A hue error that shows | "Hue error becomes noticeable at ±10°" | [@ennes p.150] |

[Appendix B1](../ntsc_color/article.md) explains how one ripple carries two
color signals, and what the burst is for.

## Bandwidth

| Quantity | Value | Source |
|---|---|---|
| Brightness detail, as broadcast | up to 4.2 MHz | [@smpte170m p.5; @watkinson p.11] |
| Color detail in the studio standard | both color signals "less than 2 db down at 1.3 MHz" | [@smpte170m p.5] |
| Color detail in the broadcast standard of 1953 | one of the pair (Q) held to "0.5 MHz less than 6 dB down" | [@eg27 p.4] |
| TV lines for each megahertz | about 80, so 320 at 4 MHz | [@att1963 p.36; @ennes p.64] |

## Broadcast channel

| Quantity | Value | Source |
|---|---|---|
| Width of a channel | 6 MHz | [@cfr-73-682; @eg27 p.9] |
| Picture carrier | 1.25 MHz above the bottom of the channel | [@cfr-73-682; @eg27 p.9] |
| Sound carrier | 4.5 MHz above the picture carrier | [@cfr-73-682; @eg27 p.10] |
| Color subcarrier | 3.579545 MHz above the picture carrier | [@pritchard p.77; @eg27 p.10; @cfr-73-682] |
| Carrier strength at sync tip, at blanking and at white | 100%, 75% and 12½% | [@cfr-73-681; @cfr-73-682; @eg27 p.11; @ennes p.428] |

[Appendix C](../rf_broadcast/article.md) explains the channel.

## Digital sampling

The digital standard for studio video samples this signal at a fixed rate
and gives black and white fixed codes.

| Quantity | Value | Source |
|---|---|---|
| Sampling rate for brightness | 13.5 MHz | [@bt601 p.9] |
| Samples in one whole line | 858 | [@bt601 p.9] |
| Samples in the picture part of a line | 720 | [@bt601 p.9] |
| Black and white on the eight-bit scale | 16 and 235 | [@bt601 p.10] |

On a ten-bit scale those two codes are four times as large, 64 and 940.
{{page eval-measures "Reading the measures"}} uses them: the processor
measurements count 0 IRE at code 64 and 100 IRE at code 940.

## Related pages

- {{page glossary "Glossary"}}: the plain words of the videos beside the
  engineers' words.
- {{page sources "Sources"}}: every document cited on this site, and where
  to read it.
