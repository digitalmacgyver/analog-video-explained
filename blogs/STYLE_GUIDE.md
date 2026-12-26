# Style guide for the blog posts

**Who must follow it.** This guide is mandatory for the written posts: every
page under `blogs/` that the website publishes (the explainers, the
evaluation pages and the reference pages).

**The videos may differ.** A video may keep the more narrative style of its
act titles and captions. A rule here is taken into a video's layout only
where the gain in consistency with the written text is judged to outweigh
the conversational, narrative style of the video.

Each entry is numbered and dated. Add new entries at the end.

## 1. Headings describe their content (2026-12-24)

Chapter and section headings describe what is in the section. They are not
headlines or beats in a narrative.

Read on their own, the headings of an article should serve as its outline,
so they are a little more formal and academic than the text under them.

**The question to ask of every heading:**

> Does this phrase describe this section's content, either specifically
> (for example "Video field structure: interlacing") or in an abstract way
> (for example "Introduction", "Glossary", "Summary")? Or is it a headline,
> a major beat in a narrative?

If it is a headline or a beat in a narrative, and does not also describe
the contents in the way the section might appear in an outline, replace it
with an outline-type heading. The narrative beat is then either dropped or
worked into the opening sentence under the heading.

**The example that prompted the rule.** "How a television draws a picture"
had these section headings. They make sense in the narrative of the video
and its script, but to someone trying to navigate the page they convey very
little.

| Heading as it was | What a reader cannot tell | Heading now |
|---|---|---|
| Two passes | Two passes of what? | Video field structure: interlacing |
| The whole machine | What machine? | Summary: signal, sweeps and dot together |
| Going deeper | Going deeper about what? | The NTSC signal in detail |
| What the engineers call it | What is "it"? | Glossary |

The beat of the first one was kept by moving it into the section's opening
sentence: "A full picture in the NTSC system is drawn in two passes down
the screen."

### Conventions adopted when the posts were reviewed (2026-12-24)

These follow from the rule and keep the posts alike. They were chosen in
the review, not given with the rule, so they may be changed.

- **Sentence case**, as the page titles have. A heading with two parts
  takes a colon: the subject, then what is said of it ("Clipping: the fault
  that cannot be mended").
- **No questions as headings.** "How long is each part of a line?" becomes
  "Line timing: the parts of one line". A section that used to answer its
  own heading ("Because...") opens with a whole sentence.
- **The engineers' term may stand in a heading**, beside the plain words
  where the text has not introduced it yet ("The gap between fields
  (vertical blanking interval)").
- **Sections every explainer has carry the same names:** "*Subject* in
  detail", "Glossary", "Simplifications in the video", "Reference values",
  "Rendering the video". The build adds "Sources" and "See also".
- **What a page's results cannot show** goes under "Limitations", opened by
  a sentence that says whose limits they are ("This page cannot tell
  you:").
- **Text that points to a section** uses its heading as a link, not a
  quoted name. An act of a video is still called by the video's own title
  for it.
- **A page's own title** is not changed by this rule where it is also the
  title of a video.

`tests/test_site_pages.py` holds the posts to the parts of this that a
program can check: the shared section names, no question as a heading, no
heading twice on a page, and none of the phrases the rule was written
against.

## 2. A statement says what it is true of (2026-12-25)

A reader tests every sentence against what they already know. If they can
think of a case where it is false, they stop trusting the page, or decide
the page is not about the thing they have.

- **Name the kind of thing.** "An analog television picture is one dot of
  light", not "A television picture is one dot of light". The second is
  false of the digital set the reader owns.
- **"Every", "all" and "always" only where there is no exception.** "Lines
  of video come off the tape a little early or late", not "every line comes
  off the tape a little early or late". The page explains how a line comes
  to be early or late. It does not show that none is on time.
- **A title's subject is the thing that does what the title says.** "Why
  videotape playback wobbles", not "Why videotape wobbles": the tape does
  not wobble, the picture played back from it does.
- **The one who acts in a sentence is the one who really does.** "A comb
  filter tells color from fine detail by comparing each line with its
  neighbors", not "A television tells color from fine detail by comparing
  each line with its neighbors". Many televisions have no comb filter,
  and many things that have one are not televisions. Where naming the
  actor would claim too much, name the technique.
- **Each summary is read alone, so each says "analog" or names an analog
  thing.** "How color rides on the analog black-and-white signal", "How an
  analog television picture rides on a radio wave". A reader who lands on
  one page has not read the home page's first line.

**The question to ask:** can a newcomer name a case, from their own home,
in which this sentence is false as written?

## 3. A summary uses only words its reader already has (2026-12-25)

A page's summary is read before the page: in the list on the home page,
under the page's title, in a search result. It cannot lean on anything the
page teaches.

- **No term the page itself introduces.** "Why the heads spin" opened the
  summary of Part 2, and a reader who has not seen Part 2 does not know a
  recorder has heads. It became "How tape is recorded: along its length for
  sound, in slanted stripes across it for pictures".
- **Name a thing by what it is.** "A device that makes every line wait",
  not "A box that makes every line wait". A corrector may be a circuit
  inside a deck, and the reader is being told what it does, not what it
  looks like.
- **No "the" for a thing the reader has not met.** "What the plug is"
  closed the summary of the page on S-Video, and no plug had been
  mentioned. It became "what the four pins of an S-Video plug are for":
  which plug, and what the page says about it. The page shows the one
  connector its source names and does not say it is the only one; other
  ways of wiring the same two signals in a studio are detail for an
  engineer, which the audience rule leaves out.
- **A name for a thing is introduced, not assumed:** 'in a scheme named
  "color-under"', with the name in quotation marks the first time.
- **Say what the reader gets, in the fewest words.** "Each has an article
  with more detail", not "Each has an article that goes a step further than
  its video and says where every figure comes from". How the article was
  made belongs in the article.
- **The engineers' term may be used where it explains itself** and the
  reader will meet it everywhere: "two interlaced passes". Where it does
  not explain itself ("helical scan", "chroma"), the plain words come
  first, as in each page's glossary.

## 4. One word for one thing, and the videos' word is kept (2026-12-25)

The series gives each idea one plain word and uses it in every caption,
every article and the glossary: the **beat** a television sweeps to, the
**ripple** that carries color, a **pass** down the screen, the **store** a
corrector keeps lines in.

- A post uses the series' word and no synonym for it. A reader who meets
  "beat" in the video and "cadence" in the article has to wonder whether
  they are two things.
- So a suggested rewording that swaps the series' word for a near synonym
  is declined, even where the synonym is a good word. "At a steady cadence"
  was suggested for the summary of Part 3 and "at a steady beat" was kept:
  the video says "beat" throughout, and the article does too.
- The word is changed only if it is wrong, and then in the videos, the
  articles and the glossary together.

## 5. Pages that are one subject are numbered and named as one (2026-12-25)

- **A shared letter with a number.** Three appendices take color in three
  steps: how it shares a wire with brightness, how a television tells the
  two apart, and what happens if they are never mixed. They are B1, B2 and
  B3, not B, C and D, so that the list itself says they belong together and
  in what order.
- **Shared opening words in their titles:** "Color and brightness on one
  wire", "Color and brightness: comb filters", "Color and brightness:
  S-Video". The shared words name the subject, not one step of it.
  "Encoding color and brightness" was considered for them and not used: a
  comb filter undoes the encoding and S-Video avoids it, so the word would
  be true of the first page only (entry 2).
- **The introduction to a list says what order it has.** Which pages build
  on each other and must be taken in order, and which can be read alone.
- **A page's address does not change with its title.** A link or a printed
  code that someone already has must keep working.

## 6. A title carries the word people search for (2026-12-25)

- **The abbreviation goes in the title, once, in parentheses after the
  words it stands for:** "The time base corrector (TBC)", "Kinds of time
  base corrector (TBC)". Someone looking for these pages types "TBC". The
  text of a page may then use the abbreviation freely.
- This is for a term whose abbreviation is the commoner form. A name that
  is already what people type ("S-Video", "comb filters") needs nothing
  added.

## 7. A section and a page in it do not share a name (2026-12-25)

- **A section is named for what its readers come looking for.** The pages
  of measurements are "Measuring VCRs, TBCs and video processors": some
  readers arrive asking which deck is best, others which corrector, and
  the name should tell both they are in the right place. "Digitizers" was
  suggested for the last of the three and not used, because these pages
  call that device a capture card everywhere (entry 4).
- **The page that introduces a section is its overview** and is named so:
  "Overview of the measurements". It comes first in the section's list. Two
  headings with the same words, one over the other, tell a reader nothing
  about how they differ.
- **A short form for a menu** may differ from the full name
  ("Measurements"), as long as it could not be taken for another section.
- **Numbers belong to one series.** The video explainers are Parts 1 to 3.
  The measurements were called Part 1 and Part 2 as well, and a reader sent
  to "Part 2" could not tell which was meant. They now go by what they use:
  "Measurements on a test chart" and "Comparisons on real tapes".
- **Things of one kind are listed in one way.** The overview showed the
  first group of its pages as bullets and the second as the site's list of
  pages, so they looked like different kinds of thing. Both are the site's
  list now.

## 8. A count that can change is looked up or left out (2026-12-25)

- In a page's text a count of devices or recordings is written with a
  shortcode (`{{how-many devices}}`, `{{tape-count used}}`) and is worked
  out from the data when the site is built.
- A count in a page's title or in `site/site.yml` cannot use a shortcode.
  It is allowed only where a test ties it to the data, so that the build's
  tests fail the day it goes stale ("34 captures", "thirteen devices").
  Otherwise the sentence is written without a number.
- **A statement about what is planned is checked whenever a page is
  added.** "Part 2, planned, plays real tapes" outlived the day those
  pages were written.

## 9. Say what is known (2026-12-25)

A page is there to tell a reader what was found. A sentence whose only news
is that something is not known, was not recorded or was not measured gives
nothing to use, and a page full of them reads as if nothing were certain.

- **Leave out a gap that changes nothing.** "How the rest were set is not
  recorded", "How many times the tape had been played before is not known"
  and "The manual does not say what Edit does to the picture" are gone.
- **Say what is known instead.** "On the AG-1980 no effect can be told"
  became "On the AG-1980 the change is no larger than between two takes".
- **Keep a limit that stops a wrong conclusion**, and word it as a fact: the
  chart does not test time base correction; the capture card's share is in
  two devices' figures; an explanation nobody measured is called a possible
  cause.

**The question to ask:** would a reader decide or conclude something
different without this sentence? If not, it goes.

`tests/test_site_pages.py` holds the pages to the phrases entries 2 and 3
were written against, to the letters and shared words of entry 5, to the
names of entries 6 and 7, to the phrases entry 9 took out, and each video to the title and label of its
page.
