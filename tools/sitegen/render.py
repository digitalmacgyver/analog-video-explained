"""Turns one article's Markdown into the body of a web page.

What an article may write beyond ordinary Markdown:

    [@key p.8]                 a citation; `key` is an entry in site/sources/
    [@a p.3; @b pp.5-6]        several at once
    {{page some-id}}           a link to another page by its id in site/site.yml,
                               or its name marked "planned" until it is written
    {{page some-id "words"}}   the same, with words of its own
    {{youtube}}                a link to this page's video on YouTube, once there is one
    > [!NOTE]                  a note set apart (the form GitHub also understands)

Links to another article's Markdown file become links to its page, so an
article reads correctly on GitHub and on the site alike.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from html import escape
from pathlib import Path
from typing import Callable

from bs4 import BeautifulSoup, NavigableString, Tag
from markdown_it import MarkdownIt
from PIL import Image

from . import config
from .sources import ACCESS, HOST_KINDS, Source, refused


class RenderError(ValueError):
    """An article asks for something that does not exist, or breaks a rule."""


# The notice that opens every page of a series. Part 1 of the evaluation is a
# test on ideal inputs, and no page of it may be read without knowing that.
# Part 2's first pages are one scene of one tape, which no page of them may
# be read as more than.
NOTICES = {
    "eval-part-1": (
        "<strong>This is a test on a perfect signal.</strong> Every figure in Part 1 was measured on a "
        "clean, stable test chart from a signal generator. It shows the ceiling of each device: how "
        "faithfully it passes brightness, color and fine detail when nothing is wrong with what it is given. "
        "<strong>It does not test time base correction.</strong> No tape was played, so there was no "
        "jitter, no dropout and no weak sync to put right. A device can lead these tables and cope badly "
        "with a poor tape, and the reverse. What some of the same devices do with a real tape is Part 2."
    ),
    "tape-part-2": (
        "<strong>This is one scene of one home tape.</strong> Each recording here is the same few seconds of the "
        "same VHS tape, played on one deck and passed through one chain of devices at the settings its name "
        "gives. A difference between two recordings belongs to those two recordings, on this tape. "
        "<strong>It is not a verdict on a device.</strong> Another tape, another deck or another setting may "
        "turn the order round. Nothing here was measured against a known-correct picture, because a home "
        "recording has none."
    ),
    "tape-commercial": (
        "<strong>This is one scene of one commercial tape.</strong> Each recording here is the same few seconds "
        "of the same VHS tape, played on one deck at the settings its name gives and, on one of the two pages, "
        "passed through one processor. A difference between two recordings belongs to those two recordings, on "
        "this tape. <strong>It is not a verdict on a device.</strong> Another tape, another deck or another "
        "setting may turn the order round. Nothing here was measured, and there is no known-correct picture of "
        "the scene to compare with."
    ),
}

SERIES_LINE = re.compile(r"^Analog video from the ground up\b")
CITE = re.compile(r"\[@([^\]\n]+)\]")
WORD_JOINER = "\u2060"      # no line may break on either side of it
# {{name plain "two words" key=value key="two words"}}
# Inside quotation marks, \" is a quotation mark that is part of the words.
QUOTED = r"\"((?:[^\"\\]|\\.)*)\""
SHORTCODE = re.compile(r"\{\{\s*([a-z][a-z0-9-]*)((?:\s+(?:[a-z_]+=" + QUOTED.replace("(", "(?:", 1) + "|"
                       + QUOTED.replace("(", "(?:", 1) + r"|[^\s}\"]+))*)\s*\}\}")
ARG = re.compile(r"([a-z_]+=)" + QUOTED + "|" + QUOTED + r"|([^\s\"]+)")
CODE = re.compile(r"(^```.*?^```[^\n]*$|^~~~.*?^~~~[^\n]*$|`[^`\n]+`)", re.S | re.M)
ALERT = re.compile(r"^\s*\[!(NOTE|IMPORTANT|WARNING|TIP)\]\s*")
LOCAL_PATH = re.compile(r"(?<![\w./:~-])/(?:wintmp|home|tmp|mnt|root|Users)/")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")


@dataclass
class Rendered:
    title: str
    body: str                                   # the article, as HTML
    toc: list[tuple[str, str]]                  # (anchor, words) of each section
    cited: list[tuple[Source, list[str]]]       # each source cited, in order, with the places cited
    sources_html: str
    notice_html: str
    assets: list[tuple[Path, str]]              # (file to copy, where it goes in the site)
    todos: list[str] = field(default_factory=list)
    files: list[tuple[str, str]] = field(default_factory=list)   # (text to write, where it goes in the site)


@dataclass
class Context:
    """What a placeholder is told about the page it is on."""
    page: config.Page
    site: config.Site
    todos: list[str]
    assets: list[tuple[Path, str]]
    tips: dict[str, str] = field(default_factory=dict)   # small boxes of words a name on the page opens: key -> HTML
    files: list[tuple[str, str]] = field(default_factory=list)   # text to write into the site: (text, where)

    def link_to(self, url: str) -> str:
        return config.relative(self.page.url, url)


Shortcode = Callable[[list[str], Context], str]


def _markdown() -> MarkdownIt:
    return MarkdownIt("commonmark", {"html": True}).enable("table").enable("strikethrough")


def inline(text: str) -> str:
    """One line of Markdown as HTML, without the paragraph round it."""
    return _markdown().renderInline(text)


def github_anchor(words: str, taken: dict[str, int]) -> str:
    """The anchor GitHub gives a heading, so one link works in both places."""
    anchor = re.sub(r"[^\w\- ]", "", words.strip().lower()).replace(" ", "-")
    n = taken.get(anchor, 0)
    taken[anchor] = n + 1
    return anchor if n == 0 else f"{anchor}-{n}"


def private_text(html: str, names: list[str]) -> list[str]:
    """Anything in a page that must not be published: local paths, email addresses, names."""
    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text(" ")
    for tag in soup.find_all(True):
        text += " " + " ".join(str(v) for v in tag.attrs.values() if isinstance(v, str))
    for tag in soup.find_all("script", type="application/json"):     # data a page hands its script is public too
        text += " " + (tag.string or "")
    found = sorted({m.group(0) for m in LOCAL_PATH.finditer(text)})
    found += sorted({m.group(0) for m in EMAIL.finditer(text)})
    found += [n for n in names if n and n.lower() in text.lower()]
    return found


# ---- placeholders ---------------------------------------------------------------------

def _page_link(args: list[str], ctx: Context) -> str:
    if not args:
        raise RenderError(f"{ctx.page.id}: {{{{page}}}} needs the id of a page")
    target = ctx.site.pages.get(args[0])
    if target is None:
        raise RenderError(f"{ctx.page.id}: {{{{page {args[0]}}}}} names a page that is not in site.yml")
    words = escape(args[1]) if len(args) > 1 else escape(target.title)
    if target.status == "published":
        return f'<a href="{escape(ctx.link_to(target.url))}">{words}</a>'
    ctx.todos.append(f"{target.status} page {target.id!r} is named on {ctx.page.id!r}")
    return f'<span class="planned">{words} (planned)</span>'


def _youtube(args: list[str], ctx: Context) -> str:
    video = ctx.page.video or {}
    if video.get("youtube"):
        return f'<a href="https://www.youtube.com/watch?v={escape(video["youtube"])}" rel="noopener">Watch on YouTube</a>'
    ctx.todos.append(f"no YouTube id yet for the video of {ctx.page.id!r}")
    return ""


BUILT_IN: dict[str, Shortcode] = {"page": _page_link, "youtube": _youtube}


def _unescape(words: str) -> str:
    return re.sub(r"\\(.)", r"\1", words)


def _outside_code(text: str, change: Callable[[str], str]) -> str:
    """Apply a change to everything except code spans and fenced blocks."""
    parts = CODE.split(text)
    return "".join(part if i % 2 else change(part) for i, part in enumerate(parts))


# ---- citations ------------------------------------------------------------------------

def _locator(text: str) -> tuple[str, int | None]:
    """'p.24' -> ('p. 24', 24); 'pp.36-40' -> ('pp. 36–40', 36); anything else passes through."""
    text = text.strip()
    m = re.fullmatch(r"(pp?)\.?\s*(\d+)(?:\s*[-–]\s*(\d+))?", text)
    if not m:
        return text, None
    if m.group(3):
        return f"pp. {m.group(2)}–{m.group(3)}", int(m.group(2))
    return f"p. {m.group(2)}", int(m.group(2))


def _in_page_order(places: list[str]) -> str:
    """'p. 66', 'p. 14', 'pp. 14–15' -> 'pp. 14, 14–15, 66'. A place that is not a page keeps its words
    and comes last."""
    numbered, worded = [], []
    for place in places:
        m = re.fullmatch(r"pp?\. (\d+)(?:–(\d+))?", place)
        if m:
            numbered.append((int(m.group(1)), int(m.group(2) or m.group(1)), place.split(" ", 1)[1]))
        else:
            worded.append(place)
    numbered.sort()
    if len(numbered) == 1:
        first, last, shown = numbered[0]
        pages = [("p. " if first == last else "pp. ") + shown]
    else:
        pages = ["pp. " + ", ".join(shown for _, _, shown in numbered)] if numbered else []
    return ", ".join(pages + worded)


class _Citations:
    def __init__(self, sources: dict[str, Source], page: config.Page):
        self.sources, self.page = sources, page
        self.order: list[str] = []
        self.places: dict[str, list[str]] = {}

    def number(self, key: str) -> int:
        if key not in self.sources:
            raise RenderError(f"{self.page.id}: [@{key}] cites a source that is not in site/sources/")
        if key not in self.order:
            self.order.append(key)
            self.places[key] = []
        return self.order.index(key) + 1

    def html(self, inside: str, spelled_out: bool) -> str:
        parts = []
        for one in inside.split(";"):
            one = one.strip().lstrip("@").strip()
            if not one:
                continue
            key, _, rest = one.partition(" ")
            n = self.number(key)
            src = self.sources[key]
            where, page_no = _locator(rest) if rest.strip() else ("", None)
            if where and where not in self.places[key]:
                self.places[key].append(where)
            name = inline(src.short) if spelled_out else str(n)
            piece = f'<a href="#src-{n}">{name}</a>'
            if where:
                link = src.page_link(page_no) if page_no is not None else None
                shown = escape(where)
                piece += ", " + (f'<a href="{escape(link)}" rel="noopener">{shown}</a>' if link else shown)
            parts.append(piece)
        joined = "; ".join(parts)
        return f'<span class="cite-named">{joined}</span>' if spelled_out else f'<sup class="cite">[{joined}]</sup>'

    def cited(self) -> list[tuple[Source, list[str]]]:
        return [(self.sources[k], self.places[k]) for k in self.order]

    def list_html(self) -> str:
        if not self.order:
            return ""
        items = []
        for n, key in enumerate(self.order, start=1):
            src = self.sources[key]
            line = f'<span class="source-cite">{inline(src.cite)}</span>'
            if src.url:
                place = HOST_KINDS[src.host]
                access = f" ({ACCESS[src.access]})" if ACCESS[src.access] else ""
                line += (f' <a class="source-link" href="{escape(src.url)}" rel="noopener">'
                         f'Read it at {escape(place)}</a>{escape(access)}.')
            else:
                line += f' <span class="source-nolink">Not linked: {escape(src.why_no_link)}</span>'
            pages = f"Cited here: {_in_page_order(self.places[key])}." if self.places[key] else ""
            if pages or src.pages_note:
                line += f' <span class="source-pages">{escape(" ".join(x for x in (pages, src.pages_note) if x))}</span>'
            items.append(f'<li id="src-{n}">{line}</li>')
        return '<ol class="sources">\n' + "\n".join(items) + "\n</ol>"


# ---- the page ---------------------------------------------------------------------------

def _asset_path(source_dir: Path, rel: Path) -> str:
    parts = list(rel.parts)
    if parts and parts[0] == "media":
        parts = parts[1:]
    return "/".join(["assets", "img", source_dir.name, *parts])


def render_page(page: config.Page, site: config.Site, sources: dict[str, Source],
                shortcodes: dict[str, Shortcode] | None = None,
                finish: Callable[[BeautifulSoup, "Context"], None] | None = None) -> Rendered:
    """One article as HTML. `finish`, if given, is handed the page's own text once it is otherwise
    done (and before the placeholders' HTML is put back), to change it as only its subject knows how."""
    if page.source is None:
        raise RenderError(f"{page.id}: no source to render")
    codes = dict(BUILT_IN)
    codes.update(shortcodes or {})
    source_dir = page.source.parent
    text = (site.root / page.source).read_text(encoding="utf-8")
    ctx = Context(page=page, site=site, todos=[], assets=[])

    # Placeholders are taken out before Markdown sees them, and put back as HTML afterward.
    held: list[str] = []

    def hold(match: re.Match) -> str:
        name = match.group(1)
        if name not in codes:
            raise RenderError(f"{page.id}: {{{{{name}}}}} is not a placeholder this site knows")
        args = [key + _unescape(value) if key else _unescape(quoted) or bare
                for key, value, quoted, bare in ARG.findall(match.group(2))]
        held.append(codes[name](args, ctx))
        return f"SITEGENHELD{len(held) - 1:04d}X"

    def held_or_refused(part: str) -> str:
        part = SHORTCODE.sub(hold, part)
        left = re.search(r"\{\{[^\n]{0,60}", part)
        if left:
            raise RenderError(f"{page.id}: a placeholder cannot be read: {left.group(0)}")
        return part

    text = _outside_code(text, held_or_refused)
    soup = BeautifulSoup(_markdown().render(text), "html.parser")

    # The title is the site map's; the article's own must agree with it.
    h1 = soup.find("h1")
    if h1 is None or h1.get_text().strip() != page.title:
        got = h1.get_text().strip() if h1 else "none"
        raise RenderError(f"{page.id}: the article's title ({got!r}) is not the site map's title ({page.title!r})")
    following = h1.find_next_sibling()
    h1.decompose()
    if (following is not None and following.name == "p" and len(following.find_all(True)) == 1
            and following.find("em") is not None and SERIES_LINE.match(following.get_text().strip())):
        following.decompose()

    # Headings.
    taken: dict[str, int] = {}
    toc = []
    for h in soup.find_all(["h2", "h3", "h4"]):
        h["id"] = github_anchor(h.get_text(), taken)
        if h.name == "h2":
            toc.append((h["id"], h.get_text()))

    # Notes set apart.
    for quote in soup.find_all("blockquote"):
        first = quote.find("p")
        if first is None or not first.contents or not isinstance(first.contents[0], NavigableString):
            continue
        m = ALERT.match(str(first.contents[0]))
        if not m:
            continue
        first.contents[0].replace_with(NavigableString(str(first.contents[0])[m.end():]))
        quote.name = "aside"
        quote["class"] = ["callout", m.group(1).lower()]

    # Pictures.
    for img in soup.find_all("img"):
        src = img.get("src", "")
        if re.match(r"https?://", src):
            raise RenderError(f"{page.id}: a picture is loaded from another site ({src}); copy it into the project")
        if not (img.get("alt") or "").strip():
            raise RenderError(f"{page.id}: the picture {src} has no words describing it (alt text)")
        path = site.root / source_dir / src
        if not path.exists():
            raise RenderError(f"{page.id}: the picture {src} does not exist")
        out_rel = _asset_path(source_dir, Path(src))
        ctx.assets.append((path, out_rel))
        with Image.open(path) as picture:
            img["width"], img["height"] = str(picture.width), str(picture.height)
        img["src"] = ctx.link_to(out_rel)
        img["loading"] = "lazy"
        img["decoding"] = "async"
        figure = soup.new_tag("figure")
        caption = soup.new_tag("figcaption")
        caption["aria-hidden"] = "true"
        caption.string = img["alt"]
        holder = img.parent if img.parent.name == "p" and len(img.parent.find_all(True)) == 1 \
            and not img.parent.get_text().strip() else None
        (holder or img).replace_with(figure)
        figure.append(img)
        figure.append(caption)

    # Links.
    for a in soup.find_all("a"):
        href = a.get("href", "")
        if href.startswith("#") or href.startswith("mailto:"):
            continue
        if re.match(r"https?://", href):
            if refused(href):
                raise RenderError(f"{page.id}: a link goes to {refused(href)}, which is never linked")
            a["rel"] = "noopener"
            continue
        target, _, fragment = href.partition("#")
        rel = Path(target)
        video = page.video or {}
        if rel.parts[:1] == ("media",) and rel.suffix == ".mp4":
            if video.get("file") != rel.name:
                raise RenderError(f"{page.id}: a link to {target}, which is not this page's video")
            a["href"] = "#video"
            continue
        repo_path = Path(*_normal_parts(source_dir / rel))
        other = site.by_source(repo_path)
        if other is not None:
            a["href"] = ctx.link_to(other.url) + (f"#{fragment}" if fragment else "")
            if other.status != "published":
                ctx.todos.append(f"{other.status} page {other.id!r} is linked from {page.id!r}")
            continue
        if not (site.root / repo_path).exists():
            raise RenderError(f"{page.id}: a link to {target}, which does not exist")
        if site.repo_url:
            a["href"] = f"{site.repo_url}/blob/main/{repo_path.as_posix()}" + (f"#{fragment}" if fragment else "")
            a["rel"] = "noopener"
        else:
            ctx.todos.append(f"repo_url is not set, so the link to {repo_path.as_posix()} on {page.id!r} is plain text")
            a.unwrap()

    # Tables.
    for table in soup.find_all("table"):
        wrap = soup.new_tag("div")
        wrap["class"] = ["table-wrap"]
        table.replace_with(wrap)
        wrap.append(table)

    # Citations, wherever they are not code.
    cites = _Citations(sources, page)
    for node in list(soup.find_all(string=CITE)):
        if node.find_parent(["code", "pre", "a"]) is not None:
            continue
        spelled_out = node.find_parent(["td", "th"]) is not None
        html = ""
        last = 0
        for m in CITE.finditer(str(node)):
            before = str(node)[last:m.start()]
            # the note sits against the word before it, not after a space
            html += escape(before.rstrip(" ") if not spelled_out else before, quote=False)
            if not spelled_out:
                html += WORD_JOINER      # so the note never starts a line by itself, parted from its sentence
            html += cites.html(m.group(1), spelled_out)
            last = m.end()
        html += escape(str(node)[last:], quote=False)
        node.replace_with(BeautifulSoup(html, "html.parser"))

    if finish is not None:
        finish(soup, ctx)

    body = str(soup)
    for i, html in enumerate(held):
        token = f"SITEGENHELD{i:04d}X"
        block = f"<p>{token}</p>"
        body = body.replace(block, html) if block in body else body.replace(token, html)
    if ctx.tips:        # kept out of sight; the page's script shows one beside the name that asks for it
        body += ('\n<div class="tips" hidden>'
                 + "".join(f'<div id="tip-{escape(key)}">{html}</div>' for key, html in ctx.tips.items()) + "</div>")

    notice = NOTICES.get(page.series, "")
    return Rendered(title=page.title, body=body, toc=toc, cited=cites.cited(), sources_html=cites.list_html(),
                    notice_html=notice, assets=ctx.assets, todos=ctx.todos, files=ctx.files)


def _normal_parts(path: Path) -> list[str]:
    """Path parts with '..' folded away, without touching the disk (so symlinks are not followed)."""
    out: list[str] = []
    for part in path.parts:
        if part == "..":
            if not out:
                raise RenderError(f"a link climbs out of the project: {path}")
            out.pop()
        elif part != ".":
            out.append(part)
    return out
