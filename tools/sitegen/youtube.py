"""What goes to YouTube with each video: its title, its description with a chapter list, and what its end card says.

    videos(site)                    the series' videos in order, each with its article's address and its files
    chapters(timing)                a video's acts as YouTube chapters, by YouTube's rules
    title(site, v)                  the title to type in
    description(site, all, v, timing)   the description to paste
    write(site, all, v, out)        title.txt, description.txt and end_screen.txt into out/<id>/

Everything is read from `site/site.yml` and each video's timing file, so a
description cannot name an address or a chapter that the site does not have.
A video's YouTube id goes in `site.yml` once it is uploaded; until then the
series list links each video's article instead.

YouTube's rules held to here were read on its help pages on 2026-12-24 (the
reference index: `youtube_help`): a chapter list starts at 0:00, has at least
three times in rising order, and no chapter shorter than ten seconds; a
description has at most 5,000 characters. The most a title may have (100)
is not on those pages; it is what YouTube Studio enforces.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

from . import config

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "viz"))
from avlib import endcard_layout as card      # noqa: E402  (no Manim in it: only where things sit)

# an act with no title of its own, as the site's buttons name it; and the card joined to the end of a video
ACT_NAMES = {"hook": "Opening", "capstone": "All together", "end card": "The article, and the next video"}
NUMBERS = ("no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve")
CHAPTER_LEAST = 10.0            # seconds: YouTube's shortest chapter
CHAPTERS_LEAST = 3              # YouTube reads a list of at least this many
DESCRIPTION_MOST = 5000         # characters
TITLE_MOST = 100
WATCH = "https://www.youtube.com/watch?v="


@dataclass(frozen=True)
class Video:
    id: str                     # the page's id in site.yml
    label: str                  # "Part 1", "Appendix B2"
    title: str
    summary: str
    url: str                    # the article's address
    file: Path                  # the finished video
    timing: Path                # its timing file
    poster: Path | None         # the still the site shows before it plays, if one is named
    youtube: str                # its YouTube id, "" until it is uploaded
    next: str                   # the id of the video after it; the last goes back to the first


def short_address(site: config.Site) -> str:
    """The site's address as a person would type it."""
    return site.base_url.split("://", 1)[-1].rstrip("/")


def videos(site: config.Site) -> list[Video]:
    """The series' videos in the order of site.yml."""
    pages = [page for page in site.pages.values() if page.video and page.status == "published"]
    out = []
    for i, page in enumerate(pages):
        v = page.video
        media = site.root / "blogs" / v["topic"] / "media"
        out.append(Video(id=page.id, label=page.label, title=page.title, summary=page.summary,
                         url=f"{site.base_url}{page.slug}.html", file=media / v["file"],
                         timing=media / "beats" / v["beats"], poster=media / v["poster"] if v.get("poster") else None,
                         youtube=v.get("youtube", "") or "", next=pages[(i + 1) % len(pages)].id))
    return out


def video(site: config.Site, name: str) -> Video:
    found = {v.id: v for v in videos(site)}
    if name not in found:
        raise KeyError(f"no video is called {name!r}; the videos are {', '.join(found)}")
    return found[name]


def next_words(all_videos: list[Video], v: Video) -> tuple[str, str]:
    """What the end card says of the video after this one: a line that places it, and its title."""
    after = next(other for other in all_videos if other.id == v.next)
    lead = "From the start" if after is all_videos[0] else "Next"
    return f"{lead}: {after.label}", after.title


# ---- chapters ------------------------------------------------------------------------------------

def timestamp(seconds: float) -> str:
    """A time as a chapter list has it: 00:31, 12:34, 1:00:05. Rounded down, so a chapter never starts late.

    Minutes are written with two figures because YouTube's help page says the list must start with "00:00"."""
    whole = int(seconds)
    hours, minutes, secs = whole // 3600, whole % 3600 // 60, whole % 60
    return f"{hours}:{minutes:02d}:{secs:02d}" if hours else f"{minutes:02d}:{secs:02d}"


def chapters(timing: dict) -> list[tuple[float, str]]:
    """A video's acts as chapters: (start in seconds, title). Empty if YouTube would not read the list.

    An act shorter than ten seconds joins the chapter before it, so that no
    chapter is named for an act it hardly holds. The list must start at
    00:00, so an opening that short joins the act after it instead, and the
    first chapter takes that act's name."""
    out: list[tuple[float, str]] = []
    for act in timing["acts"]:
        name = act["title"].split("\u00b7", 1)[-1].strip() or ACT_NAMES.get(act["act"], f"Act {act['act']}")
        start = float(act["start"]) if out else 0.0
        while len(out) > 1 and start - out[-1][0] < CHAPTER_LEAST:
            out.pop()                                   # the act before this one was too short to stand
        if len(out) == 1 and start - out[0][0] < CHAPTER_LEAST:
            out[0] = (0.0, name)
            continue
        out.append((start, name))
    if len(out) > 1 and timing["seconds"] - out[-1][0] < CHAPTER_LEAST:
        out.pop()
    return out if len(out) >= CHAPTERS_LEAST else []


# ---- the title and the description -----------------------------------------------------------------

def title(site: config.Site, v: Video) -> str:
    text = f"{v.title} | {site.title}, {v.label}"
    if len(text) > TITLE_MOST:
        raise ValueError(f"{v.id}: the title has {len(text)} characters; YouTube takes {TITLE_MOST}")
    return text


def link(v: Video, ids: dict[str, str] | None = None) -> str:
    """Where a description sends a reader for a video: YouTube once it has an id there, else its article."""
    known = (ids or {}).get(v.id) or v.youtube
    return WATCH + known if known else v.url


def description(site: config.Site, all_videos: list[Video], v: Video, timing: dict,
                ids: dict[str, str] | None = None) -> str:
    """The text for YouTube's description box. An address is on a line of its own, where YouTube makes it a link."""
    after = next(other for other in all_videos if other.id == v.next)
    lead, _ = next_words(all_videos, v)
    count = NUMBERS[len(all_videos)] if len(all_videos) < len(NUMBERS) else str(len(all_videos))
    parts = [
        v.summary,
        f"{v.label} of \"{site.title}\", {count} short animated explainers. {site.tagline}",
        "The article that goes with this video, with its sources and the engineers' words for everything in it:\n"
        + v.url,
    ]
    listed = chapters(timing)
    if listed:
        parts.append("Chapters\n" + "\n".join(f"{timestamp(start)} {name}" for start, name in listed))
    parts.append(f"{lead}, {after.title}\n{link(after, ids)}")
    parts.append("The whole series\n" + "\n".join(f"{other.label}: {other.title}\n{link(other, ids)}"
                                                    for other in all_videos))
    parts.append("Everything in one place, with measurements of real video processors and comparisons of real tapes:\n"
                 + site.base_url)
    parts.append("How the animations are made (the code is free to reuse):\n" + site.repo_url)
    text = "\n\n".join(parts) + "\n"
    if len(text) > DESCRIPTION_MOST:
        raise ValueError(f"{v.id}: the description has {len(text)} characters; YouTube takes {DESCRIPTION_MOST}")
    return text


def end_screen(all_videos: list[Video], v: Video, seconds: float = card.SECONDS) -> str:
    """Notes for whoever sets up the video's end screen in YouTube Studio: what to put where.

    `seconds` is how long the video's card is up."""
    lead, name = next_words(all_videos, v)
    left, top, width, height = card.pixels(card.NEXT)
    pl, pt, pw, ph = card.percent(card.NEXT)
    return "\n".join([
        f"The end screen of \"{v.title}\"",
        "",
        f"The card at the end of the video is up for {seconds:g} seconds. Set the end screen to cover those",
        f"{seconds:g} seconds (YouTube allows the last 5 to 20).",
        "",
        f"Video element: {name} ({lead.split(': ', 1)[1]}).",
        "Put it over the empty frame on the right of the card. In a 1920 by 1080 frame the frame is",
        f"{width} pixels wide and {height} high, with its top left corner {left} pixels from the left and {top} from",
        f"the top ({pw}% of the width, starting {pl}% across and {pt}% down).",
        "",
        "Subscribe element: in the clear space under that frame.",
        "",
        "Nothing else on the card needs covering. The left half (the article's title, the address and the code)",
        "should stay in view.",
        "",
    ])


def write(site: config.Site, all_videos: list[Video], v: Video, out: Path, ids: dict[str, str] | None = None) -> list[Path]:
    """Write one video's title, description and end screen notes into out/<id>/. Returns the files.

    If the video with its card joined on is in that folder (viz/end_card.py), the files are about that
    file: the card is the last chapter, and the notes give the card's own length."""
    import json
    folder = Path(out) / v.id
    folder.mkdir(parents=True, exist_ok=True)
    joined = folder / "beats" / f"{v.file.stem}{card.JOINED}.json"
    timing = json.loads((joined if joined.exists() else v.timing).read_text(encoding="utf-8"))
    last = timing["acts"][-1]
    seconds = float(last["seconds"]) if last["act"] == "end card" else card.SECONDS
    made = []
    for name, text in (("title.txt", title(site, v) + "\n"),
                       ("description.txt", description(site, all_videos, v, timing, ids)),
                       ("end_screen.txt", end_screen(all_videos, v, seconds))):
        (folder / name).write_text(text, encoding="utf-8")
        made.append(folder / name)
    return made
