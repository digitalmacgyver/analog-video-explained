# The articles master plan

The website that goes with the nine videos: what is on it, where each page
comes from, what is still to write, and how the videos will point to it. The
request this answers is `site/prompt_2026-12-24.txt`.

## The site

**Analog video from the ground up.** One public GitHub repo: code, plans and
article sources on `main`, the built site on `gh-pages`, served by GitHub
Pages. The site is plain files with relative links, built by
`tools/build_site.py`, so it opens from a folder exactly as it will online.

Three shelves, all reached from one home page. Status: **live** (built),
**draft** (being written; not built), **planned** (named on the site, not
written). `site/site.yml` is the record; this table is the summary.

| Shelf | Page | Source | Status |
|---|---|---|---|
| Home | The map of everything | `blogs/home.md` | live |
| Explainers | Part 1, How a television draws a picture | `blogs/simple_cvbs_signals/article.md` | live |
| | Part 2, Why videotape wobbles | `blogs/helical_scan_timing/article.md` | live |
| | Part 3, The time base corrector | `blogs/time_base_correction/article.md` | live |
| | Appendix A, Kinds of time base corrector | `blogs/tbc_kinds/article.md` | live |
| | Appendix B, Color on one wire | `blogs/ntsc_color/article.md` | live |
| | Appendix C, Comb filters | `blogs/comb_filters/article.md` | live (the pattern page) |
| | Appendix D, S-Video | `blogs/s_video/article.md` | live |
| | Appendix E, Sending the picture through the air | `blogs/rf_broadcast/article.md` | live |
| | Appendix F, Fitting a color picture onto tape | `blogs/color_under/article.md` | live |
| Measuring video processors, Part 1 | The evaluation's own front page | `blogs/evaluation/index.md` | live |
| | The test: one chart, one generator, 34 captures | `blogs/evaluation/the_test.md` | live |
| | Reading the measures | `blogs/evaluation/reading_the_measures.md` | live |
| | Composite in: three ways to split color from brightness, measured | `blogs/evaluation/composite_decoding.md` | live (the pattern page) |
| | What "TBC on" does to a clean signal | `blogs/evaluation/what_tbc_on_changes.md` | live |
| | Levels: setup, gain and clipping | `blogs/evaluation/levels_and_clipping.md` | live |
| | S-Video in, and the capture card alone | `blogs/evaluation/s_video_and_the_capture_card.md` | live |
| | All results | `blogs/evaluation/all_results.md` | live |
| | Device settings in each capture | `blogs/evaluation/device_settings.md` | written 2026-12-24, not yet pushed |
| Part 2: real tapes | The left edge of a home tape, path by path | `blogs/tape_comparison/left_edge.md` | written 2026-12-24, not yet pushed |
| | Black and white clipping on a home tape | `blogs/tape_comparison/clipping.md` | written 2026-12-24, not yet pushed |
| | A commercial tape, deck by deck | `blogs/tape_comparison/commercial_decks.md` | written 2026-12-24, not yet pushed |
| | A commercial tape, processor by processor | `blogs/tape_comparison/commercial_processors.md` | written 2026-12-24, not yet pushed |
| | Two ways to measure: a chart, and real footage with no reference | | planned |
| Reference | Glossary | `blogs/reference/glossary.md` | live |
| | NTSC in numbers | `blogs/reference/ntsc_numbers.md` | live |
| | Sources | `blogs/reference/sources.md` | live |

**Where it stands (2026-12-24).** The site is published. The 21 pages of
the first push are written and built; the three Part 2 pages are named as planned. The author
made the GitHub repo `digitalmacgyver/analog-video-explained` and asked for
the first push: the sources are on `main` and the built site is the branch
`gh-pages`, served at
<https://digitalmacgyver.github.io/analog-video-explained/>. The build's own
check finds no problem, all 104 outside links answer
(`site/link_check.json`), every page as served is the same file as the one
built, and a video fetched in part answers as a browser needs for jumping
to an act. The whole test suite passed on the tree that was pushed. The
eight evaluation pages were checked sentence by sentence against the
measurement file by a fresh reviewer, and its findings are corrected. The
written pages follow `blogs/STYLE_GUIDE.md`. What is still open is listed
by `tools/build_site.py --todo`: the nine YouTube ids and the Part 2 pages.

**Devices by maker and model, and what their settings mean** (2026-12-24,
at the author's request; not yet pushed). The site now has 22 pages. On the
evaluation pages every device is named by the maker and model its owner
gave, and a unit recorded with more than one group of settings has a number
after its name. Each name carries a box with that capture's settings, shown
on hover, tap or keyboard focus. A new page, "Device settings in each
capture" (`blogs/evaluation/device_settings.md`), spells out every mark in
a file name and quotes what the maker's own documents say the control does,
cited to the page (`site/sources/manuals.yml`). What was found:

- Snell & Wilcox MACH HD: the operator's manual, with a paragraph on each
  of the five controls.
- Harris X75-A3D, Leitch X75-PQM and Harris X50: the manuals explain no
  menu setting and send the reader to parameter lists. Those are on the
  maker's documentation disc, an item in the Internet Archive, and give
  each setting one line, its choices and its default.
- Blackmagic Design DeckLink Studio 4K: the manual, which has the setting
  under another name.
- DPS 470: the operator's manual the author added to the references on
  2026-12-24 (`dps_470_manual`; no copy on a host the site links to, so it
  is cited in full without a link). Its Video Configuration menu has "Sync
  Mode" (Synchronizer, TBC, Auto-Switch) and "TBC Mode" (Normal, Head
  Switch). The file names' "Extreme" is read as Head Switch, and that
  reading waits on the owner (`settings_open` in `devices.yml`, so
  `--todo` lists it).

The research is in the reference index: `hotronic_blackmagic_manuals`,
`snell_dps_manuals`, `leitch_harris_manuals`, and the three DPS manuals.

**A device left out (the author, 2026-12-24).** The Hotronic AT61 "wasn't
working properly", so it is in no table, chart or count: `left_out` in
`devices.yml` names it with the reason, the pages say so once
(`{{left-out}}` on "The test", and a note on "All results" that the
report's Ranks were worked out with it included), and the data file the
site publishes leaves its capture out. Counts of captures and devices on
the pages are looked up (`{{how-many captures|devices|composite|svideo}}`);
the few typed ones (a title, the shelf's line in `site.yml`) are held to
the data by a test. The index of recordings by file name still lists it.

**The author's answers of 2026-12-24** (verbatim in
`site/prompt_2026-12-24_answers.txt`), and where each went:
`sw` is the Snell & Wilcox MACH I M.Sc, `lg` the LG RC199H (S-Video in,
component out to the next processor unless a name says otherwise) and
`leitch` the Leitch X75-PQM (`devices` in the tape matrix); TUNED and
FINETUNE_A are shown as "Enhancements Enabled", with the owner's account of
it in each recording's box (`settings_say`); `dpsnormal` and `dpsextreme`
are the DPS 470's Sync Mode at TBC with TBC Mode Normal or Extreme;
`syncOn` is the MACH HD's "Sync Mode: On", quoted from its manual; the
DeckLink's Pedestal is described in the owner's words, and was on wherever
a name does not say.

**A comparison of time base correctors on a real tape** (the author's
request of 2026-12-24, verbatim in
`site/prompt_2026-12-24_tbc_comparison.txt`; written the same day, not yet
pushed). The material is another agent's: 75 prepared recordings of one
scene of a home tape, and its briefing beside them. Two pages came of it.

- *The left edge of a home tape, path by path.* Any two of the recordings
  that are switched on, side by side and kept on the same picture, in the
  manner of jvccompare.com: a list for each side grouped by deck and its
  settings, swap, play, step by one picture, speed, a freeze frame, full
  screen, and an address that keeps the pair. Below it a freeze frame of
  the same picture from every recording, a table of the recordings, the
  ones left out with the reason, how the clips were made, the risk that
  compression adds something of its own, why no figure of stability is
  given, and what the owner has not yet confirmed.
- *Black and white clipping on a home tape.* The figures of the owner's
  reports on the four recordings whose raw captures exist, in three
  stretches of the scene. One of them was recounted here from the raw
  capture and agrees.

How it is put together:

- **The matrix** is `site/data/tape_clip04/recordings.yml`: a row for each
  file with `use: yes` or `use: no`. Sixty are on. Off by default, each
  with its reason: repeat takes the owner's review says to ignore, four
  clips much shorter than the rest, a device that was returned, and one
  file whose content is not known.
- **File names are read by rule** (`tools/sitegen/tape.py`), the rules
  being the author's: deck and its corrector, noise reduction, `direct` as
  the capture card on S-Video, the ES35V as a pass-through that hands on
  component. Devices of Part 1 take their maker and model from Part 1's
  list. Two words in the names are not identified (`sonyframestore`,
  `bmasdi`) and are shown as the names have them until the owner says; the
  owner named the others on 2026-12-24 (above).
- **The clips** (`tools/tape_media.py`): recordings are matched to one
  reference by picture content, since they start a picture or two apart,
  and the four of December 2026 are taken from ten seconds in and no
  further than the others run. Left 64 columns, six times as wide, a
  quarter speed, a band of words and a scale of columns above, H.264 at
  about 2 MB a clip (115 MB for sixty), and a freeze frame taken before
  compression. The freeze frame is at 7.8 s, where the left of the picture
  is plain floor from top to bottom and nobody is in it.
- **No detector's marks and no score** are on any clip, by the owner's
  decision. The older annotated clips are not used.
- **A fresh reviewer read the whole change** before it was committed and
  its findings are corrected: one recording, whose picture sits to one
  side, had been matched a picture off; a clip left alone by `--only` could
  pass for one made with a newer cut; withdrawn pages left their clips in
  the built folder; the viewer went back to the start when its left side
  was changed during play; and several sentences said more than the data
  shows (among them that compression does not move an edge, and that the
  owner's preparation leaves the edge alone, where the owner's briefing
  measured that it does not).
- **Privacy.** One file's name holds the tape's title: the matrix finds it
  by a pattern and the name is nowhere in the repo. The widened strip shows
  faces through most of the scene, so the clips are cut to the stretch in
  which none is in the left columns (`shown` under `scene` in the matrix,
  5.95 to 7.6 seconds: floor, chairs and a walker's feet), and the page
  says that the rest is left out and why. Every clip was looked at after
  the cut. The clips still wait for the author's word before any push.
  Whole frames are not on the site at all.

Rulings made while building it, for the author to overturn: which
recordings are on; the two the viewer opens on (the JVC deck through the
For.A FA-9100, its own corrector off and on, because the difference is
plain); the moment of the freeze frame; a clip of 384 by 576 at quality
26; the comparison on the Part 2 shelf beside the three planned pages
and not in place of one of them.

**The comparison on a commercial tape** (the author's request of
2026-12-24, verbatim in `site/prompt_2026-12-24_commercial_tape.txt`;
written the same day, not yet pushed). The material is the owner's: 25
files in two folders, one scene of a retail VHS copy of the film "Twister",
each already prepared (inverse telecine, square picture elements, Rec. 709,
a crop to the action safe region: 576 by 436 at 23.976 pictures a second,
about 24.7 seconds). It takes the place of the planned page "A well
mastered commercial tape". The site now has 26 pages, and the built folder
is about 372 MB, of which the commercial tape's clips and freeze frames
are 117 MB (GitHub Pages allows a published site of 1 GB).

- **Two pages, not one.** The request left the choice open. *A commercial
  tape, deck by deck* has the twelve recordings made straight from four
  decks. *A commercial tape, processor by processor* has the thirteen made
  on one deck: twelve through a processor and the one with none. Each page
  asks one question, has one list for its viewer and its own settings to
  explain, and a single page would have carried two viewers and some
  seventy-five freeze frames. The pages link to each other and share one
  recording.
- **One matrix for both** (`site/data/tape_twister/recordings.yml`), since
  the recording of the Panasonic AG-DS555 with no processor is in both
  sets. The processor folder's copy of it under another name is the same
  file, byte for byte, and is switched off with that reason.
- **Whole pictures.** A clip is the recording's own picture at its own
  speed, with no band of words and no sound, compressed to about 4 MB.
  Three moments of the scene are kept from every recording as lossless
  freeze frames, and a part of each (192 by 144 picture elements) is shown
  from every recording in the picture's own pixels, because compression
  changes grain and fine detail first and those are what the comparison is
  about.
- **The viewer** is the home tape's, with what whole pictures need: three
  views (side by side; one picture split at a line that can be dragged; one
  recording in the other's place), buttons that go to the three moments,
  and real speed with slower choices.
- **What the pages say.** Nothing is measured. The owner's account is
  given as the owner's: the path, the preparation, that SDI carries the
  picture to the capture card without loss, and that no two playbacks of a
  tape are identical. The crop means no edge of the picture is in view, so
  the pages say they cannot show what the home tape's page shows.
- **The decks' settings** are quoted from the makers' operating
  instructions (`site/sources/decks.yml`; the reference index entries
  `vcr_manuals_jvc_mitsubishi` and `vcr_manuals_panasonic`). On the JVC
  and the Mitsubishi the corrector and the noise reduction are one control,
  so "TBC on" there is both, if the mark in the name stands for that
  control.
- **Names.** `dvsc` is shown as the name has it until the owner confirms
  that it is the DataVideo STC-100. `b2` in five names and `01` after
  `trimmed` in four are kept and listed as open.

Rulings made while building it, for the author to overturn: two pages; the
pair each viewer opens on; the three moments and the part of each that is
shown; quality 21 with a stand-alone picture every second (about 96 MB of
clips and 21 MB of freeze frames in all); the whole 24.7 seconds shown; the
film named on the pages. **Whether pictures of a commercial film may be
published at all is the author's to decide**, and nothing of them has been
pushed.

**The icon** (2026-12-24, at the author's request) is the picture the videos
show a tape's fault with: a white post on gray, each line landing early or
late, so the post goes wavy. The build draws it (`tools/sitegen/favicon.py`)
as `favicon.ico` at the site's root and as an SVG, and every page names
both: a browser looks for `/favicon.ico` unasked only at the root of a
domain, and this site sits in a folder of one. The small waveform beside the
site's name in the header is unchanged.

**Before the first push the history was cleaned** (2026-12-24), because a
push shows every old commit as well as the newest:

- every commit's author address is the public one the author chose;
- one line of `tools/docs_index/AGENT_BRIEF.md` that named a local folder
  reads in every commit as it does now;
- the photo of the layout sketch (`animation_sketch.jpeg`) carries no
  camera data in any commit. The picture itself is unchanged, pixel for
  pixel.

Every commit id changed and nothing else did: the old and new histories
were compared commit by commit (messages, dates, parents, and no file
different but those two). The history as it was is kept off the repo, in
`backups/repo_before_first_push_2026-12-24.bundle` beside the rendered
videos on the share.

**To publish again** (only on the author's word):

1. Build with `tools/build_site.py --check`, then `tools/check_links.py`.
2. Look at what the push makes public: no local path, login name or private
   address in a file or a commit message, no camera data in a picture.
3. `git push origin main`.
4. `tools/publish_site.py` makes the branch `gh-pages` as one commit holding
   exactly the built folder; `git push --force origin gh-pages` sends it
   (the branch is replaced each time). GitHub Pages serves it within a
   minute or two.

## The practical discussion of time base correctors

The explainers teach the theory. The evaluation then asks what real machines
do, in parts that must not be confused with each other.

**Part 1 (written now): how a processor performs in ideal circumstances.**
Thirteen devices were handed a clean, stable test chart from a signal
generator. This finds each one's ceiling: does it pass brightness and color
faithfully, does it keep fine detail, does it add false color, dot crawl or
color noise? It says nothing about time base correction, because a perfect
signal has no timing errors. Every Part 1 page opens with a notice saying so;
the build puts it there (`NOTICES` in `tools/sitegen/render.py`), so it
cannot be left off.

**Part 2 (begun 2026-12-24): how a processor performs on real tapes.** Its
first pages are one scene of a home tape through three decks and a set of
processors, compared by eye at the left edge of the picture, with clipping
figures for the four recordings that could be measured. Their notice says
that this is one scene of one tape and no verdict on a device. The high
quality source followed the same day: one scene of a commercially made VHS
tape, on four decks and from one deck through a set of processors (below,
"The comparison on a commercial tape"). The low quality "wild" source of
the first plan is the home tape: its owner said so on 2026-12-24, so no
third tape is planned. Still planned:
- A page on method: what a chart can measure and real footage cannot, and
  the reverse (measures that need no reference).

Part 2 pages carry their own notice (`tape-part-2` in `NOTICES`; a new
tape may need its own), and each planned page will link back to the Part 1
page that shows the same device's ceiling.
Nothing in Part 1 may be worded as a forecast of Part 2.

## What every explainer page has

1. The video, with a button for each act (times from the video's timing file).
2. The walk-through of the video, as before, with its stills. Its headings
   describe each section as an outline would (`blogs/STYLE_GUIDE.md`); the
   act buttons keep the video's own titles.
3. A layer of detail ("*Subject* in detail") for readers who want more than
   the video gives: the
   engineers' terms, the real numbers with units, a formula or a diagram
   where it explains something. More technical than the video, never more
   than the reader needs to follow the next page.
4. Every factual claim cited, `[@key p.N]`, to the reference index by
   document and page. The build numbers the notes, links each to an
   authoritative copy where one is verified, and lists the sources.
5. "See also" (made by the build): the next page, the one before, the
   matching evaluation page, the home page.

The rules for writing are in `site/writing_guide.md`.

## Sources and links

Every source is an entry in `site/sources/*.yml`. A source is linked only to
the publisher or maker, a standards body, a government site, a patent
office, the Internet Archive, TekWiki, Bitsavers, World Radio History, or an
open-source project's own pages. Never to a site that copies manuals behind
advertising (the list is `REFUSED_HOSTS` in `tools/sitegen/sources.py`; the
build fails on one). A link counts only after it has been fetched and shown
to be the same document; the entry records the date. A source with no
acceptable copy is cited in full and says "not linked", with the reason.

## Placeholders

Anything not known yet is an empty entry in `site/site.yml`, never loose
text in an article: the site's address, the repo's address, the license,
each video's YouTube id, and every planned page. A page refers to a planned
page by its id (`{{page eval-good-tape}}`), which shows as plain text marked
"planned" until the page exists and as a link from then on.
`./venv/bin/python tools/build_site.py --todo` lists everything open.

## The evaluation's figures

No measured figure is typed into an article. `tools/sitegen/eval_extract.py`
reads the co-agent's report into `site/data/sw2_2026-12-20/captures.json`;
tables are generated from it and a figure in a sentence is looked up by name
(`{{m snell-iq/svideo luma_m6db}}`). A test checks all 35 rows against the
briefing's table.

A device is named by its maker and model, as the owner gave them
(`models` in `devices.yml`), with a number after the name where one unit
was recorded with more than one group of settings. This replaced the short
labels from the file names on 2026-12-24, at the author's request. Every
name on an evaluation page carries a small box with the settings of that
capture (hover, tap or keyboard), and "Device settings in each capture"
(`blogs/evaluation/device_settings.md`) says what each control does, quoted
from the device's manual and cited to the page. Where no manual was found
on an acceptable host, the page says so and `build_site.py --todo` lists it.
Nothing is added from general knowledge.

## Videos

Each page plays its video from the site (the same MP4, rewrapped so it
starts at once; nothing is re-encoded). GitHub Pages serves these free: a
site may be 1 GB, and the traffic limit is a soft 100 GB a month, about
4,000 complete plays of all nine. `player: youtube` in `site/site.yml`
switches every page to a YouTube link if that is ever outgrown. YouTube
appears as a plain link, never an embedded frame, so the pages load nothing
from other sites.

## End cards and YouTube

Built on 2026-12-24, on the author's word that day ("you can start on the
end cards"). The site was live, and each of the nine articles' addresses
answered when the cards were made.

- **End card.** `viz/end_card.py` renders one 15-second card for each
  video: the series' mark and name, the article's title, a QR code of the
  article's address, the site's address, and the next video over an empty
  frame. It is joined to the finished video as a new file
  (`/wintmp/analog_video/blog/youtube/<video>/<name>_with_end_card.mp4`),
  so no act was rendered again and no finished video was changed.
- **YouTube files.** `tools/youtube_meta.py` writes `title.txt`,
  `description.txt` (the article's address, a chapter list from the joined
  video's timing file with the card as its last chapter, the next video,
  the series, the site and the repo) and `end_screen.txt` (what to put
  where on YouTube's end screen) beside each.
- **Reviewed** by a fresh reader before the commit, with the answers'
  change. Its findings were put right test first: a chapter named for an
  act it hardly held, notes that gave 15 seconds whatever the card's
  length, a join that checked too little, and tests of the card that could
  not fail.
- **Ids.** Each video's id goes in `site/site.yml` when it is uploaded; the
  page then shows "Watch on YouTube" under its player, and
  `youtube_meta.py`, run again, links the uploaded videos in every
  description.

As built, against the plan:

- The plan kept "the right-hand third" clear. The card keeps a little more
  (from 56% across), and marks the place for YouTube's picture of the next
  video with an empty frame, because YouTube's help pages give no size or
  place for its elements.
- The card is a running stage, not a still: the mark wobbles. A still card
  of 15 seconds would have been the one stretch of the series in which
  nothing moves.
- **The site's own copies carry no end card.** A reader of the site is
  already on the article the card points to, and the page has its own link
  to the next one. This is a choice the author can reverse: pointing a
  page's `video.file` at the joined copy would do it.
- After the last video the card says "From the start: Part 1".

Known loose ends:

- The cards were read back by a decoder, not scanned with a phone from a
  screen.
- The frame for the next video is empty until the uploader lays YouTube's
  element over it. If no element is placed, the frame stays empty.
- Nothing was uploaded. The descriptions link each video's article until
  its id is in `site.yml`.
- A title of at most 100 characters is assumed; YouTube's help pages that
  were read do not state the limit.

## Needed from the author

- The nine YouTube ids, when the uploads exist. A page then shows "Watch on
  YouTube" under its player.
- **Whether the film's pictures may be published** (the commercial tape's
  clips and freeze frames), and if so how much of the scene (`shown` in the
  matrix shortens it). Until then the built site is not pushed.
- **Whether the home tape's clips may be published**, now that they are cut
  to the 1.65 seconds of the scene with no face in view.
- For the home tape (each is also listed by `build_site.py --todo` and
  shown on the page until answered): what `bmasdi` is; where the signal
  went in the one recording that names a deck and neither a processor nor
  `direct` (the JVC SRMV50 with its corrector on); whether the recordings
  came from one playback or a playback each; which version of the
  preprocessing made the clips; whether the original capture files of the
  first round still exist.
- For the commercial tape: what `b2` and the `01` after `trimmed` mean;
  whether `tbc` on the JVC and the Mitsubishi is the one control each has
  for its corrector and its noise reduction together; which release of the
  tape it is.
- Which recordings to show. The switches in `recordings.yml` are a first
  guess from the owner's review of January 2026.

Answered on 2026-12-24, second round (verbatim in
`site/prompt_2026-12-24_answers_2.txt`):

- **Push:** the four commits then on `main` were pushed on the author's
  word. The built site (`gh-pages`) was not, because the two questions about
  publishing pictures above were not answered.
- **`dvsc`** is the DataVideo STC-100.
- **`pc`, `r3` and `sharp`** are the controls the pages took them for.
- **A name that gives no setting:** the DPS 470 was at Sync Mode TBC and TBC
  Mode Normal, and the Leitch X75-PQM had its TBC off (`unsaid` on a device
  in a matrix; a recording's box shows the rule as the owner's).
- **The commercial tape:** each recording was a separate playback; how many
  times the tape had been played is not known.
- **`sonyframestore`** is a Sony Frame Memory Unit MPU-F100A.
- **"Extreme" on the DPS 470** is the word on the unit's own menu, and the
  owner takes it to be the manual's Head Switch.
- **The last connection:** where a name does not say, SDI from any
  processor; component from the Panasonic ES35V and the DataVideo STC-100,
  which have no SDI output (`reach_of` in `tools/sitegen/tape.py`).
- **The file with the tape's title in its name** is a capture made by a
  video company, pipeline unknown. It stays switched off.
- **The home tape is the "wild" tape** of the first plan. The planned third
  tape is taken out.
- **`tbcOn`/`tbcOff` on the X75s and `combOn` on the X50** are the settings
  the pages took them for. The owner doubts that the MACH HD's version
  matters and asked whether a difference is known. The two manuals' text
  was compared: the controls these pages quote read the same in both, and
  the one addition found in version 4 is an optional Dolby E audio decoder.
- **End cards:** begin (step 8 of the first plan). Done the same day: see
  "End cards and YouTube".

Answered on 2026-12-24:

- **License:** the most permissive well-known kind. The MIT License that
  covers the code now covers the articles and videos too (`license` in
  `site/site.yml`; the footer states it). Quotations and the test chart are
  not the author's to license, and the footer says so.
- **Author address:** a public one, set for this repo; the old commits were
  changed before the first push.
- **Repo:** `digitalmacgyver/analog-video-explained`, made by the author,
  who asked for the check for stray files, the merge of `site` into `main`
  and the first push.
- **Devices:** the maker and model of all fourteen, in
  `site/data/sw2_2026-12-20/devices.yml` (`models`) and shown by
  `{{devices}}` on "The test" and "All results". The recordings by file
  name are in `device_index.md` beside it, with the owner's reading of two
  labels that later recordings may carry (`dv`, `_rp_`). Firmware and wiring
  were not given.
