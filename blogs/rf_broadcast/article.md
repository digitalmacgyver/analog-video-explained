# Sending the picture through the air

*Analog video from the ground up, appendix E.*

[Part 1](../simple_cvbs_signals/article.md) built a picture signal: one wire
whose voltage says, moment by moment, how bright the dot on the screen should
be, with a pulse at the start of every line to keep the television in step.

That signal lives on a wire. For most of television's history, though, the
picture did not arrive on a wire. It came through the air from a transmitter
miles away, and every station in town was in the same air at the same time.

This post walks through the animation
[`rf_broadcast.mp4`](media/rf_broadcast.mp4), which shows how that was done in
the American system. No electronics background is needed. By the end you will
know what a *carrier* is, what a *channel* is, what a tuner does, where the
picture, the color and the sound sit inside one channel, and why a video
recorder asked you to turn the television to channel 3.

The toy is the television of part 1: a 9-line picture, painted at half a line
a second. The radio wave is slowed down far more than that, so that you can
see its individual waves. How much more is in the table further down.

## A signal with nowhere to go

![Part 1's television and the signal that steers it, down a wire](media/stills/rf_broadcast_hook/01_down_a_wire.png)

Here is part 1's television again, and beside it the signal that steers its
dot: low for dark, high for bright, with a dip at the start of each line.

![The same line of picture as a wave through the air](media/stills/rf_broadcast_hook/02_through_the_air.png)

A broadcast has no wire. What crosses the air is a radio wave, and the
picture signal has to ride on it. The blue wave in this still is carrying the
same lines of picture as the yellow signal it replaced. The rest of the
video is about how.

## A wave to ride on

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
it in almost the same words as the caption: "A system of modulation in which
the envelope of the transmitted wave contains a component similar to the wave
form of the signal to be transmitted."

![Strongest in the sync pulse, weakest at white](media/stills/rf_broadcast_act1/05_upside_down.png)

Look at the outline again, though: it is upside down. Where the picture
signal dips, for the sync pulse, the carrier is at its strongest. Where the
picture is brightest, the carrier is at its weakest. In the American system
the carrier is at full strength during the sync pulse, at three quarters of
that on the flat steps beside the pulse (part 1's porches, a shade darker
than black), and at one eighth for full white. It never quite goes away.
Engineers call this *negative modulation*.

![The toy against a real channel 2](media/stills/rf_broadcast_act1/06_the_real_numbers.png)

The strengths in the toy are the real ones. The speed is not. The toy
carrier makes 30 waves in the time of one line of picture, so that you can
see the waves and their outline at once. A real carrier on channel 2 makes
about 3,500 waves in one line, and 55 million in a second.

### Why upside down?

One reason given at the time is about what interference looks like. A burst
of radio noise from somewhere else arrives as extra carrier. If more carrier
meant *brighter*, each burst would paint a white speck on the picture. With
more carrier meaning *darker*, it paints a black one. A patent filed in 1938
puts it in one line: under negative modulation noise appears "as black
spots", and "The white spots are usually the more annoying to an observer".

You will often read a second reason: that this arrangement protects the sync
pulses. The same patent argues the opposite, and none of this project's
sources back the claim, so this post does not make it.

## Sharing the air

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
channel 5's from 76 to 82 and channel 6's from 82 to 88. The dial in the video
is drawn to that scale, which is why there is a gap between 4 and 5.

![A tuner is a window one slot wide](media/stills/rf_broadcast_act2/05_the_tuner.png)

A **tuner** is a window one slot wide. Whatever is inside the window gets
through to the rest of the television. Everything else is ignored. With the
window on slot 2, what comes through is channel 2's carrier alone, clean,
even though the air is still full of all three.

![Slide the window and another station comes through](media/stills/rf_broadcast_act2/06_another_station.png)

Slide the window to slot 4 and channel 4's carrier comes through instead.
That is all that changing channels is.

## Inside one channel

![One slot enlarged: six megahertz wide](media/stills/rf_broadcast_act3/01_six_megahertz.png)

Now enlarge one slot. Every slot is 6 megahertz wide, and a station has to
fit everything it sends inside it: picture, color and sound.

![A band on each side of the picture carrier](media/stills/rf_broadcast_act3/03_both_sides.png)

The picture's carrier sits near the slow end of the slot, 1.25 megahertz in
from the edge. You might expect the picture to need no room at all: a carrier
is one speed, one thin mark on the dial. But a carrier whose strength keeps
changing is no longer a single pure wave, and the changes take up room on the
dial on *both* sides of the carrier. The finer the detail in the picture, the
further out it reaches. Engineers call the two sides *sidebands*.

For a television picture, each side would need about 4 megahertz. Two
sides, the sound and a little spare room would take 9, and the slot is only
6. In this still the left side runs right out of the slot.

![Most of one side is cut off](media/stills/rf_broadcast_act3/04_one_side_cut.png)

The way out is that the two sides are mirror images: each holds the whole
picture. So the transmitter keeps one side and cuts off most of the other.
The upper side is sent in full, out to 4.2 megahertz above the carrier. Of
the lower side only a stub is left: it is whole for the first 0.75 megahertz
and gone by 1.25. A stub has to stay because a filter sharp enough to remove
one side completely would damage the part of the signal right next to the
carrier. The engineering name is *vestigial sideband*: one side, plus a
vestige of the other.

The saving was worth having. One broadcasting textbook reckons that it
allowed "almost 50 percent" more channels than sending both sides would
have.

![Color near the fast end of the picture's band](media/stills/rf_broadcast_act3/05_color.png)

Color was added to this system later, and it had to fit in the room already
taken by the picture. It rides near the fast end of the picture's band, on a
small carrier of its own that is always the same distance from the picture's
carrier: 3.58 megahertz. (That is the same 3.58 megahertz as the short burst
of color reference in part 1's signal.)

![Sound has a carrier of its own](media/stills/rf_broadcast_act3/07_sound_nudges.png)

Sound gets a carrier of its own, 4.5 megahertz faster than the picture's,
which puts it just inside the top of the slot. And sound is sent a different
way. It does not change its carrier's strength. It nudges the carrier a
little faster and a little slower, and the size of the nudge is the sound. In
the video the sound carrier's mark sways from side to side while the picture
carrier's mark bobs up and down. This second method is *frequency
modulation*, the FM of FM radio. The loudest sound allowed moves the carrier
by 25 kilohertz either way, which is one 240th of the slot. The video draws
the sway four times bigger than that, or you would not see it.

## Back to a picture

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
something equivalent that is easier to build: it shifts the whole dial so
that the channel you chose lands on one fixed window. Engineers call the
place where that window sits the *intermediate frequency*.

### A video recorder is a tiny station

![A video recorder appears on channel 3](media/stills/rf_broadcast_act4/06_on_channel_3.png)

Many televisions had only one way in: the antenna connection. So a video
recorder pretended to be a broadcast. Inside it was a tiny transmitter that
put the picture on a carrier in the slot of channel 3 and sent it down a
cable to the antenna connection. Turn the television to channel 3 and there
was the tape. (The regulations had a name for such a thing, a "TV interface
device", and gave "video cassette recorders" as their first example.)

One recorder's manual, under the heading "If your TV does not have A/V
terminals", puts it like this: "your TV will receive signals from
the VCR on either channel 3 or 4. To use the VCR with your TV, set the
selector switch to CH3 or CH4 (which is located in the back of your VCR),
whichever is not used for normal broadcasts in your area. Then set your TV to
the same channel." The switch was there so you could pick whichever of the
two slots was empty in your town. In the toy town the stations are on 2, 4
and 5, so the recorder takes 3.

## One door out

Tape cannot hold a signal arranged like this, any more than it could hold
part 1's signal with its timing intact ([part 2](../helical_scan_timing/article.md)).
A home video recorder rearranged the signal before recording it, and moved
the color down to the slow end of the dial to do so. That is
[the next appendix](../color_under/article.md).

## A footnote: why 15,734 lines a second

Part 1 said that a line lasts one 15,734th of a second and that pictures
come at 59.94 fields a second. The odd numbers come from this appendix's
subject.

Before color, the line rate was a round 15,750 a second and the field rate a
round 60. When color was added, its small carrier and the sound carrier were
close enough together to make a faint pattern on the picture. The pattern is
least visible when the distance between the sound and picture carriers is a
whole number of line rates. The designers could have moved the sound carrier.
But the sets already in people's homes expected it 4.5 megahertz from the
picture, so they left it where it was and moved the line rate instead: 4.5
megahertz divided by 286 is 15,734.26. The field rate went with it, to 59.94.
Both were close enough to the old values to be within what existing sets
accepted.

## What we simplified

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

## The real numbers, and where they come from

| Quantity | Value | Source |
|---|---|---|
| The outline of the wave is the signal | "the envelope of the transmitted wave contains a component similar to the wave form of the signal to be transmitted" | 47 CFR 73.681, "Amplitude modulation" (2008 edition) |
| Darker means stronger | "An increase in initial light intensity shall correspond to a decrease in the amplitude of the carrier envelope (negative modulation)." | SMPTE EG 27-2004, p. 11; 47 CFR 73.682(a)(10) |
| Carrier strength in the sync pulse, on the porches (blanking level) and at white | 100%, 75% and 12½% of full strength | 47 CFR 73.681, note to "IRE standard scale"; 73.682(a)(12), (13); SMPTE EG 27-2004, p. 11; Ennes, *Television Broadcasting: Systems Maintenance*, p. 428 |
| Interference shows as black spots; white ones are "the more annoying" | | U.S. patent 2,254,435 (filed 1938, granted 1941) |
| Channel slots | 2: 54-60 MHz, 3: 60-66, 4: 66-72, 5: 76-82, 6: 82-88 | 47 CFR 73.603(a) |
| Width of a channel | 6 MHz | 47 CFR 73.682(a)(1); SMPTE EG 27-2004, p. 9 |
| Picture carrier | 1.25 MHz above the lower edge of the channel | 47 CFR 73.682(a)(2); SMPTE EG 27-2004, p. 9 |
| Both sides carry the same picture; both sides and sound would need 9 MHz | | Ennes, p. 58 |
| What is kept of each side | lower: whole to 0.75 MHz, gone by 1.25; upper: whole to 4.2 MHz, gone by 4.5 | Ennes, pp. 60-61 |
| Channels gained by cutting one side | "almost 50 percent" | Ennes, p. 60 |
| Color's carrier, fitted into the same channel as before | 3.579545 MHz from the picture carrier | "U.S. color television fundamentals: a review", *RCA Engineer* 23-1 (1977), p. 77 of the indexed issue; 47 CFR 73.682(a)(5) |
| Sound carrier | 4.5 MHz above the picture carrier | 47 CFR 73.682(a)(3); SMPTE EG 27-2004, p. 10 |
| Sound is sent by nudging its carrier's speed | at most 25 kHz either way | SMPTE EG 27-2004, p. 10; 47 CFR 73.681, "Percentage modulation"; Ennes, p. 475 |
| A real tuner shifts the chosen channel to a fixed place | | Ennes, p. 61, Fig. 2-3 |
| A recorder's output is a television channel, fed to the antenna connection | "on either channel 3 or 4 ... whichever is not used for normal broadcasts in your area" | owner's manual of a Sylvania SSV6001A video cassette recorder; 47 CFR 15.3(y), "TV interface device"; 15.115(c) |
| Line rate and field rate | 15,734.264 and 59.94 a second; before color, 15,750 and 60 | 47 CFR 73.682(a)(6) |
| Why those rates | the sound carrier "for reasons of compatibility, remained at 4.5 MHz"; line rate = 4.5 MHz / 286; the new rates "fell within the previous tolerance ranges" | "U.S. color television fundamentals: a review", p. 77 |

Three figures are arithmetic on the rows above. Channel 2's picture carrier
is 54 + 1.25 = 55.25 megahertz, and 55,250,000 waves a second divided by
15,734.264 lines a second is about 3,511 waves in one line. The sound's
carrier is 1.25 + 4.5 = 5.75 megahertz up a 6 megahertz slot. And 25
kilohertz is one 240th of 6 megahertz.

Page numbers are pages of the PDF. The project's reference index (see
`docs/reference_index.md`) has the page text behind each row. The
regulations, the manual and the patent are in the index as
`web_rf_broadcast`, with the exact words quoted here. The patent could only
be read through a web page whose text was machine-read from the printed
original, so its wording is the least certain in this post.

## Make it yourself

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
