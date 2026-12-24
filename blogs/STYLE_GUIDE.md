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
