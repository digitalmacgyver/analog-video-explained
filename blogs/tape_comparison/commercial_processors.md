# A commercial tape, processor by processor

*Analog video from the ground up. Measuring VCRs, TBCs and video processors, part 2.*

{{page tape-commercial-vcrs "A commercial tape, deck by deck"}} plays one
scene of a commercially made VHS tape on several decks. This page keeps the
deck the same and changes what comes after it. The scene was played each
time on a Panasonic AG-DS555 with the deck's own time base corrector off,
and recorded through one processor after another. One more recording has no
processor, for comparison.

The owner's purpose is to separate what a processor does from what the deck
does: with one deck for every recording, what differs should be the
processor. The owner adds a caution that belongs at the top. No two
playbacks of an analog tape are truly identical.

{{tape-count used}} recordings are here, as clips of the whole picture.
Nothing on this page was measured, and no figure is given. The clips and
the freeze frames are for you to compare by eye. How these processors did
on a perfect signal is in Part 1, in {{page eval-results "All results"}}.
What was counted in these recordings, how much of each is cut off at black
and at white and how bright each one's picture is, is on
{{page tape-commercial-clipping "Black and white clipping on a commercial tape"}}.

The clips show the middle of the picture only. The test of a time base
corrector that
{{page tape-edge "The left edge of a home tape, path by path"}} makes, at
the picture's left edge, cannot be made here. What can be seen is what each
processor does to the picture itself.

## Comparison of two recordings side by side

Choose a recording for each side. The two clips show the same pictures of
the scene and are kept in step, so whatever differs between the sides
differs between the recordings.

{{tape-compare}}

- **Left** and **Right** list every recording by its processor. **Before**
  and **Next** go through the list one recording at a time, which is a
  quick way to hold one side and try the others against it.
- **Swap** changes the two sides over. If a difference follows the
  recording and not the side of the screen, it is in the recording.
- **Play** runs both clips. **Picture** steps both by one picture, and the
  slider goes to any picture of the scene. **Speed** slows both.
- **Go to** jumps to one of the {{tape-count moments words}} pictures that
  are also kept as freeze frames below. The comparison opens on the first
  of them.
- **View** changes how the two recordings are shown. *Side by side* puts
  one beside the other. *One picture, split* shows a single picture: the
  left recording to the left of a line and the right recording to the right
  of it. Drag the line across the picture, or move it with **Split**. *One
  at a time* shows one recording in the other's place: press the picture,
  or **Show the other**, to change over. A small difference in color or
  brightness is easiest to see this way, because the two pictures follow
  one another in the same place.
- **Full screen** gives the pictures the whole screen.
- The page's address keeps the pair you chose, so a comparison can be sent
  to someone as a link.

## Freeze frames of chosen moments

A clip on this page is compressed, and compression changes fine detail and
grain before anything else. So {{tape-count moments words}} pictures of the
scene were kept from every recording as they were before compression, and
stored without loss. Each appears below twice. First comes the whole
picture, from the recording with no processor, with a box drawn on it. Then
comes the part inside the box from every recording,
{{tape-fact crop-size}} picture elements, each drawn as one dot of the
screen.

**Twice the size** draws every picture element as four dots, with nothing
smoothed. **Left** and **Right** under a freeze frame put that recording
into the comparison above and take both sides to that moment. The freeze
frame itself opens the whole picture it was cut from.

### A tray of small glass spheres

{{tape-moment spheres}}

Bright points lie beside dark gaps here. Compare how each highlight is
drawn, whether it has an outline in one recording that it lacks in another,
and how much grain lies in the dark parts.

{{tape-stills spheres}}

### A face against a field

{{tape-moment face}}

Skin and dark hair in daylight, with grass out of focus behind. Compare the
color of the skin, how much of the hair is more than a dark shape, and the
grain on the even green at the left.

{{tape-stills face}}

### Lettering on a metal case

{{tape-moment sign}}

Red letters on gray metal, and white letters on black. Compare whether the
red stays inside its letters, and how the edges of the white letters are
drawn.

{{tape-stills sign}}

## The recordings: the tape, the deck and the paths

**The tape and the scene** are those of
{{page tape-commercial-vcrs "A commercial tape, deck by deck"}}: a VHS copy
of the film "Twister", made for sale, and {{tape-fact shown-seconds}}
seconds of it. The film belongs to its owners, not to this site. The scene
is here, silent, so that the processors can be compared on a picture that
was professionally made.

**The deck.** A Panasonic AG-DS555 played the tape for every recording,
with its own time base corrector off. That is what the recordings' names
say. Only the name of the recording with no processor says how the deck's
noise reduction was set: off. By the owner's account each recording is a
separate playback of the tape. How many times the tape had been played
before is not known.

**The paths.** The deck's S-Video output went to the processor. From most
of the processors the picture went on to the capture card, a Blackmagic
Design DeckLink Studio 4K, by SDI. SDI is a digital connection. By the
owner's account it carries the picture to the card without loss, so nothing
after the processor changes it. Some recordings are different:

- **The recording with no processor** went from the deck to the capture
  card's S-Video input. The card's own conversion of an S-Video signal is
  part of it. Part 1 measured that conversion on a test chart, in
  {{page eval-svideo "S-Video in, and the capture card alone"}}.
- **Two units have no SDI output.** The Panasonic ES35V and the DataVideo
  STC-100 sent their analog component outputs to the capture card's
  component inputs. The card's conversion of an analog signal is part of
  those two recordings as well. The Panasonic ES35V is a combined DVD and
  VCR unit, used here as a processor: S-Video in, component out. The
  DataVideo STC-100 is the standards converter of Part 1, where it was
  recorded the same way.

{{tape-recordings}}

### Settings named in the recordings

Hold the pointer over a recording's name, or tap it, and a box lists the
deck, each device and each setting of that recording. The same box opens
from the names under the comparison and under the freeze frames. Most of
its lines are what the file name gives. A few come from the owner's rule
for what a name leaves out, and the box says which lines those are. How a
device was set beyond that is not recorded.

- **Analog TBC, on the Harris X50, and TBC Mode, on the Harris X75-A3D.**
  Each is the unit's own time base corrector, on or off. Part 1's page of
  settings quotes the maker's documents on them:
  [Harris X50](../evaluation/device_settings.md#harris-x50),
  [Harris X75-A3D](../evaluation/device_settings.md#harris-x75-a3d).
- **Sync Mode, Comb filter and Analog ACC, on the Snell & Wilcox MACH HD.**
  Of the first the unit's manual says: "When Sync Mode is On, the scaling
  filters are disabled giving transparent operation while using the unit as
  a synchronizer. This control is only effective if the input and output
  formats are identical."[@snell-mach-hd p.37] The owner says of these
  tests that the two formats are always the same.
  [Snell & Wilcox MACH HD](../evaluation/device_settings.md#snell--wilcox-mach-hd)
  on Part 1's page has the other two.
- **Sync Mode and TBC Mode, on the DPS 470, and TBC Mode, on the Leitch
  X75-PQM.** Neither recording's name gives a setting. The owner's rule
  for a name that does not say: the DPS 470 was at Sync Mode TBC and TBC
  Mode Normal, and the Leitch X75-PQM had its TBC Mode off. The box of each
  recording shows these settings and says they are the owner's rule and not
  in the name. What either setting did to this picture was not measured.
  Part 1's page of settings quotes the manuals on them:
  [DPS 470](../evaluation/device_settings.md#dps-470),
  [Leitch X75-PQM](../evaluation/device_settings.md#leitch-x75-pqm).
- **Processors whose recording names no setting.** The AJA FS1, the
  DataVideo SE-900, the For.A FA-9100, the Snell & Wilcox MACH I M.Sc, the
  Panasonic ES35V and the DataVideo STC-100. How each was set is not
  recorded.
- **TBC off, on the deck.** Every recording on this page was played on the
  Panasonic AG-DS555 with its own time base corrector off. Of that
  position the deck's manual says: "OFF: The TBC is not activated. (Bypass
  mode)"[@panasonic-ag-ds555-service-manual p.18] The deck also has a noise
  reducer, and one name here says it was off. The other names do not say.
  By the manual it was not at work in any of them, because its switch
  "functions only when the TBC switch is ON"[@panasonic-ag-ds555-service-manual p.18].
  {{page tape-commercial-vcrs "A commercial tape, deck by deck"}} has the
  deck with those two switches on.
- **The capture card.** No name on this page records a setting of the
  Blackmagic Design DeckLink Studio 4K. By the owner's account its Pedestal
  setting was on wherever a name does not say, and it does nothing to a
  picture that arrives by SDI.
  [Blackmagic Design DeckLink Studio 4K](../evaluation/device_settings.md#blackmagic-design-decklink-studio-4k)
  on Part 1's page says what that setting is.

### Recordings left out

What is left out of this page, and why:

{{tape-left-out}}

## Preparation of the clips

The clips went through two rounds of processing on the way here, and
neither is a processor under test.

**Before this site, by the recordings' owner.** By the owner's account each
recording went through a script that did four things:

- **An inverse telecine.** A film has fewer pictures a second than
  television shows, so a tape of a film repeats parts of pictures to fill
  the time. This step takes the repeats out and leaves the film's own
  pictures, {{tape-fact rate}} of them a second in these files.
- **A resize to square picture elements,** the kind a computer screen has.
- **A conversion of the colors** to Rec. 709, the standard of high
  definition video.
- **A crop** to roughly what the owner calls the action safe region: the
  middle of the picture, without its margins. What is left is
  {{tape-fact size}} picture elements.

**For this page.** The recordings do not all start on the same picture, so
each was matched to one reference recording by the content of its pictures
and all were cut to the same {{tape-fact frames}} pictures. Each was then
compressed, with nothing resized, to between {{tape-fact smallest}} and
{{tape-fact largest}}. The clips on this page come to
{{tape-fact megabytes}} together. They have no sound. The freeze frames
were taken before that compression and are stored without loss, the largest
of them {{tape-fact still-kilobytes}}.

## Limits of a compressed clip

Compressing video carries a risk: some of what you see in a clip may come
from the compression and not from the recording. Fine grain and faint
texture are what it changes first, and they are among the things a
comparison of processors is about. What the compression did to these clips
was not measured.

So the two kinds of picture are for different things. A clip shows what
moves: whether the picture holds still, and how its grain and its colors
change from one picture to the next. A freeze frame shows what a single
picture holds. Where a clip and a freeze frame of the same moment disagree,
believe the freeze frame. **Go to** shows a moment from the compressed
clip, and the links under each side of the comparison open the same
pictures uncompressed.

## Limitations

This page cannot tell you:

- **How any processor does on another tape.** This is one scene of one
  tape, chosen by its owner as a high quality source. A worn tape, or a
  recording from a home camera, may ask more of a time base corrector than
  this scene does.
- **What the tape itself holds.** Part 1 had a perfect copy of its test
  chart to compare with. There is none of this scene. A picture that looks
  sharper or cleaner is easier to watch, and nothing here shows that it is
  closer to what is on the tape.
- **Why two recordings differ.** Each recording is a playback of its own,
  and no two playbacks of an analog tape are truly identical, so some of a
  difference may be the playback's. Settings that are not in a name were
  not recorded. For most of these processors no setting is in the name.
- **What a processor did by itself.** Every recording also passed through
  the owner's preparation. Some passed through an analog input of the
  capture card as well: the one with no processor, and those recorded from
  a component output.
- **Anything at the edges of the picture.** The crop took the margins off.
  The left edge, where
  {{page tape-edge "The left edge of a home tape, path by path"}} watches
  what a time base corrector does, is not in these clips.
- **Which brightness is right.** The recordings are not all at one
  level. The picture of the deck with no processor is the darkest, and
  through every processor it is brighter.
  {{page tape-commercial-clipping "Black and white clipping on a commercial tape"}}
  has the level of each recording. Nothing shows which level is the
  tape's own, and a brighter picture is not for that reason a better one.
- **Which recording is best.** How much weight to give sharpness, grain
  and color is a judgment, and it is left to you.
