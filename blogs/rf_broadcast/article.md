# Sending the picture through the air

*Analog video from the ground up, appendix C.*

[Part 1](../simple_cvbs_signals/article.md) built a picture signal: one wire
whose voltage says, moment by moment, how bright the dot on the screen should
be, with a pulse at the start of every line to keep the television in step.
It left one thing open. That signal lives on a wire. For most of television's
history, though, the picture did not arrive on a wire. It came through the
air from a transmitter miles away, and every station in town was in the same
air at the same time.

The video at the top of this page shows how that was done in the American
system. No electronics background is needed. By the end you will know what a
*carrier* is, what a *channel* is, what a tuner does, where the picture, the
color and the sound sit inside one channel, and why a video recorder asked
you to turn the television to channel 3.

The page then goes a step further than the video.
[Broadcast television in detail](#broadcast-television-in-detail) gives the real carriers of a real channel, says
how deep the picture swings its carrier, and follows the sound and the tuner
inside a real set. It ends with the reason a line lasts one 15,734th of a
second.

The toy is the television of part 1: a 9-line picture, painted at half a line
a second. The radio wave is slowed down far more than that, so that you can
see its individual waves. How much more is in the table further down.

## Overview: from picture signal to radio wave

![Part 1's television and the signal that steers it, down a wire](media/stills/rf_broadcast_hook/01_down_a_wire.png)

Here is part 1's television again, and beside it the signal that steers its
dot: low for dark, high for bright, with a dip at the start of each line.

![The same line of picture as a wave through the air](media/stills/rf_broadcast_hook/02_through_the_air.png)

A broadcast has no wire. What crosses the air is a radio wave, and the
picture signal has to ride on it. The blue wave in this still is carrying the
same lines of picture as the yellow signal it replaced. The rest of the
video is about how.

## The carrier wave: amplitude modulation

![One line of the picture signal, over and over](media/stills/rf_broadcast_act1/01_the_signal.png)

To keep things simple, the first act uses just one line of the picture,
drawn over and over: a dip (the sync pulse), then a ramp from dark to
bright.

![A plain, steady, fast wave under the signal](media/stills/rf_broadcast_act1/02_a_plain_wave.png)

Underneath it is a radio wave. It is perfectly steady and it is fast: many
waves go by in the time of one line. By itself it says nothing at all. Its
only job is to carry something, so it is called the **carrier**.

![The carrier's strength now follows the signal](media/stills/rf_broadcast_act1/03_strength_follows_the_signal.png)

Now let the picture signal take hold of the carrier's *strength*: how tall
its waves are. From moment to moment the signal says how strong the carrier
should be, and the carrier obeys. The waves themselves go on at the same
speed as before. Only their height changes.

![The outline of the carrier's waves is the picture signal](media/stills/rf_broadcast_act1/04_the_outline.png)

Run a line along the tops of the waves and you get the shape of the picture
signal back. That is the whole trick. The carrier crosses the air, and its
outline is the message.

Engineers call the outline the *envelope*, and call this way of sending a
signal *amplitude modulation*. The rule book for American television defines
it in almost the same words as the caption: a system of modulation "in which
the envelope of the transmitted wave contains a component similar to the wave
form of the signal to be transmitted."[@cfr-73-681]

![Strongest in the sync pulse, weakest at white](media/stills/rf_broadcast_act1/05_upside_down.png)

Look at the outline again, though: it is upside down. Where the picture
signal dips, for the sync pulse, the carrier is at its strongest. Where the
picture is brightest, the carrier is at its weakest. In the American system
the carrier is at full strength during the sync pulse, at three quarters of
that on the flat steps beside the pulse (part 1's porches, a shade darker
than black), and at one eighth for full white.[@cfr-73-681; @eg27 p.11] It
never quite goes away.[@ennes p.427] Engineers call this *negative
modulation*.[@eg27 p.11]

![The toy against a real channel 2](media/stills/rf_broadcast_act1/06_the_real_numbers.png)

The strengths in the toy are the real ones. The speed is not. The toy
carrier makes 30 waves in the time of one line of picture, so that you can
see the waves and their outline at once. A real carrier on channel 2 makes
about 3,500 waves in one line, and 55 million in a
second.[@cfr-73-603; @cfr-73-682]

### Negative modulation: why more carrier means darker

One reason given at the time is about what interference looks like. A burst
of radio noise from somewhere else arrives as extra carrier. If more carrier
meant *brighter*, each burst would paint a white speck on the picture. With
more carrier meaning *darker*, it paints a black one. A patent filed in 1938
puts it in one line: under negative modulation noise appears "as black
spots", and "The white spots are usually the more annoying to an
observer".[@pat-2254435]

You will often read a second reason: that this arrangement protects the sync
pulses. The same patent argues the opposite,[@pat-2254435] and none of this
project's sources back the claim, so this post does not make it.

## Channels: a carrier frequency for each station

![Three stations, three carriers](media/stills/rf_broadcast_act2/01_three_stations.png)

A town has several stations. Each has its own carrier, and each station's
carrier runs at its own speed. Here are three of them, each carrying a
different picture. Look closely and the waves are packed a little tighter in
each strip down: channel 4's carrier is faster than channel 2's, and channel
5's is faster again.

![In the air, their waves pile up](media/stills/rf_broadcast_act2/02_the_jumble.png)

They all send at once, and the air does not keep them apart. At a
television's antenna the waves have simply added up, into the jumble at the
bottom of this still. All three pictures are in there.

![The carriers sorted by speed along a dial](media/stills/rf_broadcast_act2/04_slots.png)

To sort them out, stop watching the waves go by and line the carriers up by
*speed* instead: slower to the left, faster to the right. That line is the
**dial**. Each station now stands in a place of its own, and each has a
**slot** of the dial reserved for it. A slot is what a **channel** is: the
number on the television's knob is the name of a slot.

The speed of a wave, counted in waves each second, is its *frequency*, and a
million waves a second is one *megahertz* (MHz). Channel 2's slot runs from 54
to 60 megahertz, channel 3's from 60 to 66, channel 4's from 66 to 72,
channel 5's from 76 to 82 and channel 6's from 82 to 88.[@cfr-73-603] The
dial in the video is drawn to that scale, which is why there is a gap between
4 and 5.

![A tuner is a window one slot wide](media/stills/rf_broadcast_act2/05_the_tuner.png)

A **tuner** is a window one slot wide. Whatever is inside the window gets
through to the rest of the television. Everything else is ignored. With the
window on slot 2, what comes through is channel 2's carrier alone, clean,
even though the air is still full of all three.

![Slide the window and another station comes through](media/stills/rf_broadcast_act2/06_another_station.png)

Slide the window to slot 4 and channel 4's carrier comes through instead.
That is all that changing channels is.

## The layout of one channel: picture, color and sound

![One slot enlarged: six megahertz wide](media/stills/rf_broadcast_act3/01_six_megahertz.png)

Now enlarge one slot. Every slot is 6 megahertz wide,[@cfr-73-682] and a
station has to fit everything it sends inside it: picture, color and sound.

![A band on each side of the picture carrier](media/stills/rf_broadcast_act3/03_both_sides.png)

The picture's carrier sits near the slow end of the slot, 1.25 megahertz in
from the edge.[@cfr-73-682] You might expect the picture to need no room at
all: a carrier is one speed, one thin mark on the dial. But a carrier whose
strength keeps changing is no longer a single pure wave, and the changes take
up room on the dial on *both* sides of the carrier. The finer the detail in
the picture, the further out it reaches. Engineers call the two sides
*sidebands*.[@ennes p.58]

For a television picture, each side would need about 4 megahertz. Two
sides, the sound and a little spare room would take 9, and the slot is only
6.[@ennes p.58] In this still the left side runs right out of the slot.

![Most of one side is cut off](media/stills/rf_broadcast_act3/04_one_side_cut.png)

The way out is that the two sides are mirror images: each holds the whole
picture.[@ennes p.58] So the transmitter keeps one side and cuts off most of
the other. The upper side is sent in full, out to 4.2 megahertz above the
carrier. Of the lower side only a stub is left: it is whole for the first
0.75 megahertz and gone by 1.25.[@ennes pp.60-61] A stub has to stay because
a filter sharp enough to remove one side completely would damage the part of
the signal right next to the carrier.[@ennes p.60] The engineering name is
*vestigial sideband*: one side, plus a vestige of the
other.[@cfr-73-681]

The saving was worth having. One broadcasting textbook reckons that it
allowed "almost 50 percent" more channels than sending both sides would
have.[@ennes p.60]

![Color near the fast end of the picture's band](media/stills/rf_broadcast_act3/05_color.png)

Color was added to this system later, and it had to fit in the room already
taken by the picture.[@pritchard p.77] It rides near the fast end of the
picture's band, on a small carrier of its own that is always the same
distance from the picture's carrier: 3.58
megahertz.[@pritchard p.77; @eg27 p.10] (That is the same 3.58 megahertz as
the short burst of color reference in part 1's signal.)

![Sound has a carrier of its own](media/stills/rf_broadcast_act3/07_sound_nudges.png)

Sound gets a carrier of its own, 4.5 megahertz faster than the picture's,
which puts it just inside the top of the slot.[@cfr-73-682] And sound is sent
a different way. It does not change its carrier's strength. It nudges the
carrier a little faster and a little slower, and the size of the nudge is the
sound. In the video the sound carrier's mark sways from side to side while
the picture carrier's mark bobs up and down. This second method is *frequency
modulation*, the FM of FM radio.[@cfr-73-681] The loudest sound allowed moves
the carrier by 25 kilohertz either way, which is one 240th of the
slot.[@cfr-73-681; @eg27 p.10] The video draws the sway four times bigger
than that, or you would not see it.

## Reception: from one channel back to a picture

![The tuner picks one slot](media/stills/rf_broadcast_act4/01_pick_a_slot.png)

A television runs the whole thing backward. First its tuner picks one slot
and ignores the rest.

![The outline, turned the right way up](media/stills/rf_broadcast_act4/02_the_outline.png)

Then it follows the outline of the carrier that came through, and turns it
the right way up. The plot at the bottom is the result.

![Part 1's picture signal again, steering the dot](media/stills/rf_broadcast_act4/03_the_signal_again.png)

And that is part 1's picture signal again: sync pulse, dark to bright,
ready to steer the dot. Everything from here on is part 1. The television
neither knows nor cares that the signal spent a few miles as the outline of
a radio wave.

![The sound comes off its own carrier](media/stills/rf_broadcast_act4/04_the_sound.png)

The sound takes a separate path. The set picks out the sound's carrier,
measures how far it is being nudged, and sends that to the loudspeaker.

![Another slot, another picture](media/stills/rf_broadcast_act4/05_another_picture.png)

Slide the tuner to another slot and all of it changes together: a different
carrier, a different outline, a different picture.

A real tuner does not actually slide a window along the dial. It does
something equivalent: it shifts the whole dial so that the channel you chose
lands on one fixed window.[@ennes p.61] Engineers call the place where that
window sits the *intermediate frequency*.

### The antenna output of a video recorder

![A video recorder appears on channel 3](media/stills/rf_broadcast_act4/06_on_channel_3.png)

Many televisions had only one way in: the antenna connection. So a video
recorder pretended to be a broadcast. Inside it was a tiny transmitter that
put the picture on a carrier in the slot of channel 3 and sent it down a
cable to the antenna connection.[@cfr-15-3; @sylvania-ssv6001a] Turn the
television to channel 3 and there was the tape. (The regulations had a name
for such a thing, a "TV interface device", and gave "video cassette
recorders" as their first example.[@cfr-15-3])

One recorder's manual, where it tells the owner how to set a switch on the
back of the machine, puts it like this: "your TV will receive signals from
the VCR on either channel 3 or 4." The owner sets the switch to CH3 or CH4,
"whichever is not used for normal broadcasts in your area", and is then told:
"set your TV to the same channel."[@sylvania-ssv6001a] The switch was
there so you could pick whichever of the two slots was empty in your town. In
the toy town the stations are on 2, 4 and 5, so the recorder takes 3.

## Related topic: color on videotape

Tape cannot hold a signal arranged like this, any more than it could hold
part 1's signal with its timing intact ([part 2](../helical_scan_timing/article.md)).
A home video recorder rearranged the signal before recording it, and moved
the color down to the slow end of the dial to do so.[@sencore-189] That is
[the next appendix](../color_under/article.md).

## Broadcast television in detail

The video stops at where things sit inside a channel. This part gives the
real numbers, and a look inside a real set.

### Channel and carrier frequencies

The video's dial stops at channel 6. The real table went on. Channels 7 to
13 run from 174 to 216 MHz. In the 2008 edition of the rules, channels 14 to
69 run from 470 to 806 MHz. Channel 37 carries no television: it "is
reserved exclusively for the radio astronomy service."[@cfr-73-603]

Inside every slot the layout is the same. Take channel 3, the one a video
recorder borrows. Its slot is 60 to 66 MHz.[@cfr-73-603] The picture's
carrier is 1.25 MHz up, at 61.25 MHz, and the sound's is 4.5 MHz above that,
at 65.75 MHz.[@cfr-73-682] The color's carrier (engineers call it the
**color subcarrier**) is 3.579545 MHz above the picture's, at about
64.83 MHz.[@eg27 p.10] The picture's band is whole from 60.5 to
65.45 MHz.[@pritchard p.77]

### Modulation depth: carrier strength at each picture level

The rules tie the carrier's strength to the picture signal's own scale,
counted in **IRE units**. It reads 0 on the flat steps beside the sync
pulse, the **blanking level**, and 100 at white.[@cfr-73-681]

| Level | IRE units | Carrier strength |
|---|---|---|
| No carrier at all | 120 | 0% |
| White | 100 | 12.5% |
| Blanking | 0 | 75% |
| Bottom of the sync pulse | −40 | 100% |

The four rows lie on one straight line:

```
carrier strength in percent  =  (120 - IRE units) / 160 x 100
```

The toy uses exactly this. Sync is the strongest part because it is the
lowest part of the picture signal, and the picture goes out upside down. The
rules define a transmitter's peak power as the power "corresponding in
amplitude to synchronizing peaks."[@cfr-73-681]

The carrier is never allowed to reach zero. One handbook is firm: "The
carrier must never be modulated to zero value".[@ennes p.427] Its first
reason is the sound, described below.

### The vestigial sideband and its effect on the picture

The limits are set in decibels (dB), a measure of how much weaker one signal
is than another: 20 dB down is a tenth of the strength.[@tek-tv p.66] The
lower side must be within 2 dB out to 0.75 MHz below the carrier and at
least 20 dB down by 1.25 MHz.[@ennes p.60] The upper side must be within
2 dB out to 4.2 MHz and at least 20 dB down at 4.5 MHz, where the sound's
carrier sits.[@ennes p.61]

So a picture's broad areas, its slow changes, are sent on both sides, and
its fine detail on one. Followed as it arrives, the outline would show fine
detail at half strength.[@ennes p.60]

A real television's window puts this right. At the picture's carrier it has
no sharp edge. It slopes from least at 0.75 MHz below the carrier to full at
0.75 MHz above, and is half-way up at the carrier. Broad areas and fine
detail then come out equally strong.[@ennes p.60]

### The sound carrier

The sound that nudges its carrier covers 50 to 15,000 waves a second
(Hz).[@ennes p.475] The sound transmitter is the weaker of the two, and the
rule for it changed. The 1953 specification asked for 50 to 70 percent of
the picture transmitter's peak power.[@eg27 p.10] By the 2008 edition of
the rules the limit was 22 percent.[@cfr-73-682]

One method of getting the sound back uses the picture's carrier. The two
carriers are always 4.5 MHz apart. Mix them in the set and a new wave
appears at that gap, 4.5 MHz, still carrying the sound's nudges. Engineers
call this **intercarrier sound**.[@tek-tv p.67] It is the
handbook's first reason for never letting the picture's carrier vanish:
"Carrier cutoff causes severe buzz in intercarrier-type
receivers".[@ennes p.427]

### The intermediate frequency of a real tuner

A real tuner makes a steady wave of its own, 45.75 MHz faster than the
picture carrier of the channel wanted. That moves the channel to one fixed
place, back to front: its picture carrier lands at 45.75 MHz, its color at
42.17 MHz and its sound at 41.25 MHz.[@ennes p.61] This is the intermediate
frequency, which handbooks write as IF. At the sound's place the picture's
window is cut by at least 50 dB, to keep the sound out of the
picture.[@ennes p.61]

A recorder's other outputs skip all of this. Its composite output (part 1's
one wire) and, on some machines, an S-Video output
([appendix B3](../s_video/article.md)'s two) hand over the picture signal
itself, on no channel.[@pat-4922331; @pat-5032900] Engineers call a picture
signal that is on no carrier **baseband**.[@tek-tv p.66]
The test described in {{page eval "Overview of the measurements"}} feeds its devices that way.

### The origin of the line rate, 15,734 lines a second

Part 1 said that a line lasts one 15,734th of a second and that pictures
come at 59.94 fields a second. The odd numbers come from this appendix's
subject.

Before color, the line rate was a round 15,750 a second and the field rate a
round 60.[@att1963 pp.8-12] When color was added, its small carrier and the
sound carrier were close enough together to make a faint pattern on the
picture. The pattern is least visible when the distance between the sound
and picture carriers is a whole number of line rates.[@pritchard p.77] The
designers could have moved the sound carrier. But the sets already in
people's homes expected it 4.5 megahertz from the picture, so they left it
where it was and moved the line rate instead: 4.5 megahertz divided by 286
is 15,734.26.[@pritchard p.77] The field rate went with it, to 59.94. Both
were close enough to the old values to be within what existing sets
accepted.[@pritchard p.77]

## Glossary

The video uses plain words. If you read further you will meet these:

| In the video | The engineers' word | Source |
|---|---|---|
| the wave the picture rides on | the carrier; the picture's is the visual carrier | [@cfr-73-681] |
| how tall the waves are | amplitude | [@tek-tv p.66] |
| the speed of a wave | frequency | [@cfr-73-681] |
| the outline of the waves | the envelope | [@cfr-73-681] |
| the signal sets the carrier's strength | amplitude modulation, or AM | [@cfr-73-681; @tek-tv p.66] |
| stronger for darker | negative modulation, or negative transmission | [@eg27 p.11; @cfr-73-682] |
| a slot of the dial | a channel | [@cfr-73-603] |
| the band on each side of the carrier | a sideband: the upper and the lower | [@ennes p.58] |
| one side and a stub of the other | vestigial sideband transmission, or VSB | [@cfr-73-681; @ennes p.60] |
| the color's small carrier | the color subcarrier, or chrominance subcarrier | [@pritchard p.77; @cfr-73-682] |
| the sound's carrier | the aural carrier | [@ennes p.61] |
| nudging the carrier faster and slower | frequency modulation, or FM | [@cfr-73-681] |
| the size of the nudge | frequency deviation | [@cfr-73-681] |
| following the outline | envelope detection | [@tek-tv p.66] |
| the tuner's fixed window | the intermediate frequency, written IF | [@ennes p.61] |
| finding the sound from the gap between the two carriers | intercarrier sound | [@tek-tv p.67] |
| a picture signal on no carrier | baseband | [@tek-tv p.66] |
| a recorder's tiny transmitter | an RF modulator; in the regulations, a TV interface device | [@cfr-15-3] |

## Simplifications in the video

The animation is a faithful miniature, but a miniature all the same.

- **The carrier is enormously slowed down.** 30 waves to a line against about
  3,500. The toy's other stations are faster than its channel 2 in the same
  proportion as the real ones.
- **The stations keep step with each other.** In the toy, every station
  starts its lines at the same moment, so a picture is steady the instant you
  tune to it. Real stations do not, and a set takes a moment to fall into
  step with each.
- **The tuner's window is ideal.** It is exactly one slot wide and lets
  nothing else through. Sliding from 2 to 5 it passes over 4, and you see a
  glimpse of channel 4 go by.
- **The toy stations send no color.** Their signals leave out part 1's
  color burst: the toy carrier makes too few waves to carry anything that
  fast. The map of the channel shows where color goes in the real thing.
- **The marks on the dial bob.** Each carrier's mark on the dial rises and
  falls with the carrier's strength, to tie the dial to the first act. No
  real instrument would show it quite like that.
- **The shapes in the map are schematic.** The picture's band is drawn with
  straight sloping ends, the color's band is drawn larger than life, and the
  sound's sway is four times life size. The positions along the dial are to
  scale.
- **Only the top outline is drawn.** A carrier's waves swing down as far as
  they swing up, so there is a mirror-image outline underneath.
- **American television only.** Other countries' systems differ in their
  details.

## Reference values

| Quantity | Value | Source |
|---|---|---|
| The outline of the wave is the signal | "the envelope of the transmitted wave contains a component similar to the wave form of the signal to be transmitted" | [@cfr-73-681] |
| Darker means stronger | "An increase in initial light intensity shall correspond to a decrease in the amplitude of the carrier envelope (negative modulation)." | [@eg27 p.11; @cfr-73-682] |
| Carrier strength in the sync pulse, on the porches (blanking level) and at white | 100%, 75% and 12½% of full strength | [@cfr-73-681; @cfr-73-682; @eg27 p.11; @ennes p.428] |
| The whole scale | no carrier at 120 IRE units, white at 100, blanking at 0, sync peaks at −40 | [@cfr-73-681; @tek-tv p.65] |
| Sync is the strongest part | peak power is "The power over a radio frequency cycle corresponding in amplitude to synchronizing peaks."; the signal "reaches its maximum peak-to-peak amplitude at sync tip (100%)" | [@cfr-73-681; @tek-tv p.65] |
| The carrier never falls to nothing | "The carrier must never be modulated to zero value"; white may be from 10 to 15 percent of full carrier | [@ennes pp.427-428] |
| Interference shows as black spots; white ones are "the more annoying" | | [@pat-2254435] |
| Channel slots | 2: 54-60 MHz, 3: 60-66, 4: 66-72, 5: 76-82, 6: 82-88 | [@cfr-73-603] |
| The rest of the dial | 7 to 13: 174-216 MHz; 14 to 69: 470-806 MHz in 2008; channel 37 "is reserved exclusively for the radio astronomy service" | [@cfr-73-603] |
| Width of a channel | 6 MHz | [@cfr-73-682; @eg27 p.9] |
| Picture carrier | 1.25 MHz above the lower edge of the channel | [@cfr-73-682; @eg27 p.9] |
| Both sides carry the same picture; both sides and sound would need 9 MHz | | [@ennes p.58] |
| What is kept of each side | lower: within 2 dB to 0.75 MHz, at least 20 dB down at 1.25; upper: within 2 dB to 4.2 MHz, at least 20 dB down at 4.5 | [@ennes pp.60-61] |
| Why a stub is kept | removing one side completely "produces excessive distortion adjacent to the carrier frequency" | [@ennes p.60] |
| Where the picture's band is whole, counted from the bottom of the slot | 0.5 to 5.45 MHz | [@pritchard p.77] |
| A decibel | for voltages, dB = 20 log10 (V1 / V2), so 20 dB is ten to one | [@tek-tv p.66] |
| Fine detail, sent on one side only | "reduced 6 dB, or 50 percent" | [@ennes p.60] |
| The slope of a television's window | from least at 0.75 MHz below the picture carrier to full at 0.75 MHz above, and half at the carrier | [@ennes p.60] |
| Channels gained by cutting one side | "almost 50 percent" | [@ennes p.60] |
| Color's carrier, fitted into the same channel as before | 3.579545 MHz from the picture carrier | [@pritchard p.77; @eg27 p.10; @cfr-73-682] |
| Sound carrier | 4.5 MHz above the picture carrier | [@cfr-73-682; @eg27 p.10] |
| Sound is sent by nudging its carrier's speed | at most 25 kHz either way | [@eg27 p.10; @cfr-73-681; @ennes p.475] |
| The sound that is sent | 50 to 15,000 Hz | [@ennes p.475] |
| The sound transmitter's power | 50 to 70 percent of the picture transmitter's peak power in 1953; at most 22 percent in 2008 | [@eg27 p.10; @cfr-73-682] |
| Finding the sound from the gap between the carriers | "beating the sound carrier against the video carrier, producing a 4.5 MHz IF" | [@tek-tv p.67] |
| Why the picture's carrier must not vanish | "Carrier cutoff causes severe buzz in intercarrier-type receivers" | [@ennes p.427] |
| A real tuner shifts the chosen channel to a fixed place | its oscillator runs 45.75 MHz above the picture carrier; the picture's carrier lands at 45.75 MHz, the color's at 42.17, the sound's at 41.25 | [@ennes p.61] |
| The sound is kept out of the picture | "attenuated at least 50 dB" at the sound carrier | [@ennes p.61] |
| A recorder's output is a television channel, fed to the antenna connection | "on either channel 3 or 4 ... whichever is not used for normal broadcasts in your area" | [@sylvania-ssv6001a; @cfr-15-3; @cfr-15-115] |
| A recorder's outputs that use no channel | "a composite color video signal"; a connector that "provides separated luminance and chrominance output signals" | [@pat-4922331; @pat-5032900] |
| A signal on no carrier | baseband is "the composite video signal as it exists before modulating the picture carrier" | [@tek-tv p.66] |
| A recorder moves the color down | "The color under format is made up of the FM modulated luminance signal and down-converted chroma." | [@sencore-189] |
| Line rate and field rate | the rules print 15,734.264 and 59.94 a second, "nominally" 15,750 and 60 | [@cfr-73-682] |
| Before color | 15,750 lines and 60 fields a second | [@att1963 pp.8-12] |
| Why those rates | the sound carrier "for reasons of compatibility, remained at 4.5 MHz"; line rate = 4.5 MHz / 286 = 15,734.26; the new rates "fell within the previous tolerance ranges" | [@pritchard p.77] |
| The faint pattern | an "approximate average beat of 920 kHz between the color subcarrier and the sound carrier" | [@pritchard p.77] |

Some figures are arithmetic on the rows above. Channel 2's picture carrier
is 54 + 1.25 = 55.25 megahertz, and 55,250,000 waves a second divided by
15,734.26 lines a second is about 3,511 waves in one line. The sound's
carrier is 1.25 + 4.5 = 5.75 megahertz up a 6 megahertz slot. And 25
kilohertz is one 240th of 6 megahertz. Channel 3's carriers are the same
sums on its slot: 60 + 1.25 = 61.25 MHz for the picture, 61.25 + 3.579545 =
64.83 MHz for the color and 61.25 + 4.5 = 65.75 MHz for the sound. Its
picture band is whole from 60 + 0.5 to 60 + 5.45 MHz. The straight line
through the scale can be checked by putting each row in: 120 gives 0, 100
gives 12.5, 0 gives 75 and −40 gives 100.

Page numbers are pages of the PDF. The project's reference index (see
`docs/reference_index.md`) has the page text behind each row. The
regulations are quoted from the edition revised as of October 1, 2008. They,
the recorder's manual and the patents were read on 22 December 2026, and are
in the index with the exact words quoted here. The 1941 patent could only
be read through a web page whose text was machine-read from the printed
original, so its wording is the least certain in this post.

## Rendering the video

```bash
./venv/bin/python viz/rf_broadcast.py --help
./venv/bin/python viz/rf_broadcast.py --quality draft        # a quick look at the whole video
./venv/bin/python viz/rf_broadcast.py --jobs 2               # the full 1080p video
./venv/bin/python viz/rf_broadcast.py --act 1 --cycles 16 --quality medium   # a slower carrier: fewer, fatter waves
./venv/bin/python viz/rf_broadcast.py --act 3 --swing 0.3 --quality medium   # a bigger sway on the sound carrier
./venv/bin/python viz/rf_broadcast.py --pace 1 --quality medium    # a brisker cut, to compare
./venv/bin/python viz/rf_broadcast.py --act capstone --frames 4    # a television tuning round the dial, for looping
```

`--cycles` sets how many waves the toy carrier makes in a line and `--swing`
how far the sound nudges its carrier. `--hz` sets how fast the toy runs and
`--pace` how long each sentence stays up. The design and storyboard are in
[`viz/rf_broadcast_project_plan.md`](../../viz/rf_broadcast_project_plan.md),
and the narration is in [`script.md`](script.md).
