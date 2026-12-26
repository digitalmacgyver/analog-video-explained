"""Builds the whole website into a folder, and checks what was built.

    build(root, out)         every published page, its pictures and its videos
    check_output(out, ...)   every link, anchor, picture and video resolves; nothing private is in a page

The site is plain files with relative links, so the folder opens in a browser
straight from disk exactly as it will from GitHub Pages.
"""

from __future__ import annotations

import json
import posixpath
import re
import shutil
import subprocess
from dataclasses import dataclass, field
from html import escape
from pathlib import Path

from bs4 import BeautifulSoup
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from PIL import Image

from . import config, evaldata, evalsettings, favicon, render, tape, tapepages
from .sources import ACCESS, HOST_KINDS, Source, load_sources, refused

ACT_NAMES = {"hook": "Opening", "capstone": "All together"}
NAV = [("Explainers", "index.html#explainers"), ("Measurements", "index.html#measuring-vcrs-tbcs-and-video-processors"),
       ("Reference", "index.html#reference")]
NAV_SHELF = {"Explainers": ("explainers",), "Measurements": ("evaluation", "real-tapes"),
             "Reference": ("reference",)}


@dataclass
class Report:
    pages: list[str] = field(default_factory=list)
    todos: list[str] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)
    drafts: list[str] = field(default_factory=list)     # where each draft page will be written
    copied: int = 0


def clock(seconds: float) -> str:
    return f"{int(seconds) // 60}:{int(seconds) % 60:02d}"


def length_in_words(seconds: float) -> str:
    whole = round(seconds)
    return f"{whole // 60} min {whole % 60:02d} s"


def _copy(src: Path, dst: Path) -> bool:
    """Copy a file if the copy is missing or stale. True if it was copied."""
    if dst.exists() and dst.stat().st_size == src.stat().st_size and dst.stat().st_mtime >= src.stat().st_mtime:
        return False
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    return True


def _stale(src: Path, dst: Path) -> bool:
    return not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime


def quick_start(src: Path, dst: Path) -> bool:
    """Rewrap a video with its index at the front, so a browser can start it without fetching it all.

    Nothing is re-encoded: the pictures are the same bytes."""
    if not _stale(src, dst):
        return False
    dst.parent.mkdir(parents=True, exist_ok=True)
    part = dst.with_suffix(".part.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-c", "copy", "-movflags", "+faststart", str(part)],
                   check=True)
    part.replace(dst)
    return True


def poster(src: Path, dst: Path, width: int = 1280) -> bool:
    if not _stale(src, dst):
        return False
    dst.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(src) as picture:
        height = round(picture.height * width / picture.width)
        picture.convert("RGB").resize((width, height), Image.LANCZOS).save(dst, "JPEG", quality=86, optimize=True)
    return True


def loop(src: Path, start: float, seconds: float, clip: Path, still: Path) -> bool:
    """Cut a short silent loop out of a video (this one is re-encoded, at 720p), and its first frame as a still."""
    if not (_stale(src, clip) or _stale(src, still)):
        return False
    clip.parent.mkdir(parents=True, exist_ok=True)
    part = clip.with_suffix(".part.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{start}", "-t", f"{seconds}", "-i", str(src), "-an",
                    "-vf", "scale=1280:720:flags=lanczos,fps=30", "-c:v", "libx264", "-preset", "slow", "-crf", "24",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(part)], check=True)
    part.replace(clip)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(clip), "-frames:v", "1", "-q:v", "3", "-update", "1",
                    str(still)], check=True)
    return True


WORDS_HEADING = "Glossary"


def words_table(markdown: str) -> list[tuple[str, str]]:
    """The rows of an explainer's table of engineers' words: (what the video calls it, the engineers' word)."""
    section = re.search(rf"^## {re.escape(WORDS_HEADING)}[ \t]*\n(.*?)(?=^## |\Z)", markdown, re.S | re.M)
    if not section:
        return []
    rows = []
    for line in section.group(1).splitlines():
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
        if not line.lstrip().startswith("|") or len(cells) < 2 or set(cells[0]) <= set("-: "):
            continue
        rows.append((cells[0], cells[1]))
    return rows[1:]        # the first row is the table's heading


def _filed_under(word: str) -> str:
    """Where a word goes in the alphabet: "a burst" under b, "the color subcarrier" under c."""
    plain = re.sub(r"[*_`\"“”]", "", word).strip().lower()
    return re.sub(r"^(?:a|an|the)\s+", "", plain)


class Builder:
    def __init__(self, root: Path, out: Path, media: bool):
        self.root, self.out, self.media = Path(root), Path(out), media
        self.site = config.load_site(self.root)
        self.sources = load_sources(self.root / "site" / "sources")
        self.report = Report()
        self.cited_by: dict[str, list[config.Page]] = {}
        self.clips: list[tuple[Path, str]] = []        # videos to rewrap: (file, where it goes)
        self.pictures: set[Path] = set()               # every picture a page shows, where the build puts it
        self.posters: list[tuple[Path, str]] = []      # stills to turn into poster frames
        self.loops: list[tuple[Path, float, float, str, str]] = []   # short loops to cut: (video, start, seconds, clip, still)
        self.env = Environment(loader=FileSystemLoader(self.root / "site" / "templates"), undefined=StrictUndefined,
                               autoescape=True, trim_blocks=True, lstrip_blocks=True)
        self.codes: dict[str, render.Shortcode] = {"shelf": self._shelf, "hero": self._hero,
                                                   "all-sources": self._all_sources, "glossary": self._glossary}
        self.evaluation = None
        if (self.root / "site" / "data" / evaldata.REPORT / "captures.json").exists():
            self.evaluation = evaldata.Evaluation.load(self.root)
            self.codes.update(self.evaluation.shortcodes())
            if (self.root / evalsettings.FOLDER / "settings.json").exists():
                self.codes.update(evalsettings.Settings.load(self.root, self.evaluation).shortcodes())
        self.tape = None                               # the comparisons of recordings of real tapes
        if (self.root / tape.DATA / "recordings.yml").exists():
            self.tape = tapepages.Tapes.load(self.root)
            self.codes.update(self.tape.shortcodes())

    # ---- videos ---------------------------------------------------------------------

    def video(self, page: config.Page, first_still: Path | None = None) -> dict | None:
        v = page.video
        if not v:
            return None
        folder = self.root / "blogs" / v["topic"] / "media"
        stem = Path(v["file"]).stem
        info = {"src": f"media/{v['file']}", "poster": f"media/{stem}.jpg", "youtube": v.get("youtube", ""),
                "acts": [], "length": "", "seconds": 0.0}
        beats = folder / "beats" / v.get("beats", "")
        if v.get("beats") and beats.exists():
            timing = json.loads(beats.read_text())
            info["seconds"] = timing["seconds"]
            info["length"] = length_in_words(timing["seconds"])
            for act in timing["acts"]:
                title = act["title"].split("·", 1)[-1].strip() or ACT_NAMES.get(act["act"], f"Act {act['act']}")
                info["acts"].append({"start": round(act["start"], 2), "clock": clock(act["start"]), "title": title})
        still = folder / v["poster"] if v.get("poster") else first_still
        if (folder / v["file"]).exists():
            self.clips.append((folder / v["file"], info["src"]))
        if still is not None and still.exists():
            self.posters.append((still, info["poster"]))
        if not info["youtube"]:
            self.report.todos.append(f"no YouTube id yet for the video of {page.id!r}")
        return info

    # ---- placeholders that need the whole site ------------------------------------------

    def _shelf(self, args: list[str], ctx: render.Context) -> str:
        shelf = next((s for s in self.site.shelves if s.id == (args[0] if args else "")), None)
        if shelf is None:
            raise render.RenderError(f"{ctx.page.id}: {{{{shelf}}}} names a shelf that is not in site.yml")
        # "first" is the page that introduces a shelf, on its own; "rest" is the shelf without it.
        parts = {(): shelf.pages, ("first",): shelf.pages[:1], ("rest",): shelf.pages[1:]}
        if tuple(args[1:]) not in parts:
            raise render.RenderError(f"{ctx.page.id}: {{{{shelf {shelf.id}}}}} takes first, rest or nothing more")
        pictures = any(p.video for p in shelf.pages)
        items = []
        for p in parts[tuple(args[1:])]:
            if p.status == "draft" or p.id == ctx.page.id:
                continue
            label = f'<span class="shelf-label">{escape(p.label)}</span>' if p.label else ""
            what = f'<span class="shelf-what">{escape(p.summary)}</span>'
            if p.status == "planned":
                ctx.todos.append(f"planned page {p.id!r} is named on {ctx.page.id!r}")
                items.append(f'<li><div class="shelf-text">{label}<span class="shelf-title"><span class="planned">'
                             f'{escape(p.title)} (planned)</span></span>{what}</div></li>')
                continue
            url = escape(ctx.link_to(p.url))
            thumb = length = ""
            if p.video:
                info = self.video_info[p.id]
                thumb = (f'<a class="shelf-thumb" href="{url}" tabindex="-1" aria-hidden="true">'
                         f'<img src="{escape(ctx.link_to(info["poster"]))}" alt="" width="1280" height="720" '
                         f'loading="lazy"></a>')
                if info["length"]:
                    length = f'<span class="shelf-length">Video, {info["length"]}</span>'
            items.append(f'<li>{thumb}<div class="shelf-text">{label}<span class="shelf-title"><a href="{url}">'
                         f'{escape(p.title)}</a></span>{what}{length}</div></li>')
        cls = "shelf-list with-pictures" if pictures else "shelf-list"
        return f'<ol class="{cls}">\n' + "\n".join(items) + "\n</ol>"

    def _hero(self, args: list[str], ctx: render.Context) -> str:
        """{{hero topic video.mp4 start seconds "words" ...}}: a short silent loop cut from a video, beside some words."""
        try:
            topic, clip, start, seconds = args[0], args[1], float(args[2]), float(args[3])
        except (IndexError, ValueError):
            raise render.RenderError(f"{ctx.page.id}: {{{{hero}}}} needs a topic, a video, where the loop starts "
                                     f"and how many seconds it lasts") from None
        source = self.root / "blogs" / topic / "media" / clip
        if source.exists():
            self.loops.append((source, start, seconds, "media/home_loop.mp4", "media/home_loop.jpg"))
        text = "".join(f"<p>{render.inline(w)}</p>" for w in args[4:])
        return (f'<div class="hero"><video data-quiet-loop controls muted loop playsinline preload="metadata" '
                f'width="1280" height="720" poster="{escape(ctx.link_to("media/home_loop.jpg"))}" '
                f'aria-label="A toy television drawing a picture, slowed until the moving dot can be seen">'
                f'<source src="{escape(ctx.link_to("media/home_loop.mp4"))}" type="video/mp4"></video>'
                f'<div class="hero-words">{text}</div></div>')

    def _glossary(self, args: list[str], ctx: render.Context) -> str:
        """{{glossary}}: every explainer's table of engineers' words as one table, in order of the engineers'
        word. A word that several explainers give is one row, and so is a word they add to differently after
        a semicolon ("cross-luminance; when it moves, dot crawl"). The sources stay with the explainers."""
        name = args[0] if args else "explainers"
        shelf = next((s for s in self.site.shelves if s.id == name), None)
        if shelf is None:
            raise render.RenderError(f"{ctx.page.id}: {{{{glossary}}}} names a shelf that is not in site.yml")
        rows: dict[str, dict] = {}
        for p in shelf.pages:
            if p.status != "published" or not p.source:
                continue
            found = words_table((self.root / p.source).read_text(encoding="utf-8"))
            if not found:
                ctx.todos.append(f"{p.id!r} has no table under \"{WORDS_HEADING}\", so the glossary has none of "
                                 f"its engineers' words")
            for plain, word in found:
                head, *more = (part.strip() for part in word.split(";"))
                row = rows.setdefault(_filed_under(head), {"word": head, "more": [], "plain": [], "pages": []})
                for said, sayings in [(x, row["more"]) for x in more] + [(plain, row["plain"])]:
                    if said.lower() not in (x.lower() for x in sayings):
                        sayings.append(said)
                if p not in row["pages"]:
                    row["pages"].append(p)
        anchor = render.github_anchor(WORDS_HEADING, {})
        body = []
        for key in sorted(rows):
            row = rows[key]
            links = ", ".join(f'<a href="{escape(ctx.link_to(p.url))}#{anchor}">{escape(p.label or p.title)}</a>'
                              for p in row["pages"])
            word = "; ".join([row["word"]] + row["more"])
            body.append(f'<tr><th scope="row" data-v="{escape(key, quote=True)}">{render.inline(word)}</th>'
                        f'<td>{render.inline("; ".join(row["plain"]))}</td><td>{links}</td></tr>')
        return ('<div class="table-wrap"><table class="sortable glossary">\n<thead><tr>'
                '<th scope="col" data-sort="text">The engineers\' word</th>'
                '<th scope="col" data-sort="text">In the videos</th><th scope="col">Explained in</th></tr></thead>\n'
                '<tbody>\n' + "\n".join(body) + "\n</tbody></table></div>")

    def _all_sources(self, args: list[str], ctx: render.Context) -> str:
        items = []
        for src in sorted(self.sources.values(), key=lambda s: render.inline(s.short).replace("<em>", "").lower()):
            line = f"<dt id=\"{escape(src.key)}\">{render.inline(src.cite)}</dt><dd>"
            if src.url:
                access = f" ({ACCESS[src.access]})" if ACCESS[src.access] else ""
                line += (f'<a class="source-link" href="{escape(src.url)}" rel="noopener">Read it at '
                         f'{escape(HOST_KINDS[src.host])}</a>{escape(access)}.')
            else:
                line += f'<span class="source-nolink">Not linked: {escape(src.why_no_link)}</span>'
            if src.note:
                line += f' <span class="source-note">{render.inline(src.note)}</span>'
            if src.url and src.checked:
                line += f' <span class="source-note">How the link was checked: {render.inline(src.checked)}</span>'
            if src.pages_note:
                line += f' <span class="source-note">{render.inline(src.pages_note)}</span>'
            pages = self.cited_by.get(src.key, [])
            if pages:
                links = ", ".join(f'<a href="{escape(ctx.link_to(p.url))}">{escape(p.title)}</a>' for p in pages)
                line += f' <span class="source-note">Cited in: {links}.</span>'
            items.append(line + "</dd>")
        return '<dl class="all-sources">\n' + "\n".join(items) + "\n</dl>"

    # ---- one page -------------------------------------------------------------------------

    def _onward(self, page: config.Page) -> list[dict]:
        if page.id == "home":
            return []
        shelf = next(s for s in self.site.shelves if s.id == page.shelf)
        row = [p for p in shelf.pages if p.status == "published"]
        at = row.index(page)
        items = []
        if at + 1 < len(row):
            items.append({"why": "Next", "page": row[at + 1]})
        if at > 0:
            items.append({"why": "Before this", "page": row[at - 1]})
        for other in page.related:
            items.append({"why": "Related", "page": self.site.pages[other]})
        out = []
        for item in items:
            p = item["page"]
            if p.status == "draft":
                continue
            out.append({"why": item["why"], "title": p.title, "summary": p.summary,
                        "url": p.url if p.status == "published" else ""})
        out.append({"why": "All pages", "title": self.site.title, "summary": "", "url": "index.html"})
        return out

    def _step(self, page: config.Page) -> dict:
        """The published page before this one on its shelf and the one after, for the links beside the article.

        An explainer is a video, so its neighbors are called videos; any other page's are pages."""
        shelf = next(s for s in self.site.shelves if s.id == page.shelf)
        row = [p for p in shelf.pages if p.status == "published"]
        at = row.index(page) if page in row else -1

        def to(other: config.Page) -> dict:
            return {"url": other.url, "words": f"{other.label}: {other.title}" if other.label else other.title}

        return {"kind": "video" if shelf.id == "explainers" else "page",
                "prior": to(row[at - 1]) if at > 0 else None,
                "next": to(row[at + 1]) if 0 <= at < len(row) - 1 else None}

    def _kicker(self, page: config.Page) -> str:
        shelf = next(s for s in self.site.shelves if s.id == page.shelf)
        if page.id == "home":
            return ""
        if shelf.id == "explainers":
            return page.label
        if page.title == shelf.title:
            return ""
        # The pages about the chart stand on one shelf with the overview of all the measurements.
        return "Measurements on a test chart" if page.series == "test-chart" else shelf.title

    def _write(self, page: config.Page) -> None:
        # An evaluation page's own text names devices too: each gets the box of settings its tables give it.
        about_devices = self.evaluation is not None and page.source.parent.name == "evaluation"
        done = render.render_page(page, self.site, self.sources, self.codes,
                                  finish=self.evaluation.finish if about_devices else None)
        for src, _ in done.cited:
            self.cited_by.setdefault(src.key, []).append(page)
        self.report.todos += done.todos

        def rel(url: str) -> str:
            target, _, fragment = url.partition("#")
            return config.relative(page.url, target) + (f"#{fragment}" if fragment else "")

        nav = [{"title": title, "url": url, "current": page.shelf in NAV_SHELF[title]} for title, url in NAV]
        shelf_links = {name: (self.site.pages[name].url if name in self.site.pages
                              and self.site.pages[name].status == "published" else "")
                       for name in ("sources", "glossary")}
        html = self.env.get_template("page.html").render(
            site=self.site, page=page, rel=rel, nav=nav, toc=done.toc, body=done.body, kicker=self._kicker(page),
            notice_html=done.notice_html, sources_html=done.sources_html, video=self.video_info.get(page.id),
            onward=self._onward(page), step=self._step(page), license=getattr(self, "license", ""),
            shelf_links=shelf_links,
            canonical=(self.site.base_url.rstrip("/") + "/" + page.url) if self.site.base_url else "",
            icon_sizes=favicon.ICO_SIZES)
        target = self.out / page.url
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, encoding="utf-8")
        self.report.pages.append(page.url)
        for src, where in done.assets:
            self.report.copied += _copy(src, self.out / where)
            self.pictures.add((self.out / where).resolve())
        for text, where in done.files:
            (self.out / where).parent.mkdir(parents=True, exist_ok=True)
            (self.out / where).write_text(text, encoding="utf-8")

    # ---- everything ---------------------------------------------------------------------------

    def run(self) -> Report:
        site, report = self.site, self.report
        raw = __import__("yaml").safe_load((self.root / "site" / "site.yml").read_text(encoding="utf-8"))
        self.license = raw.get("license", "") or ""
        for name, why in (("base_url", "the site's address is not set, so pages carry no canonical link"),
                          ("repo_url", "the GitHub repo is not set, so links to code are plain text"),
                          ("license", "no license is stated for the articles and videos")):
            if not raw.get(name):
                report.todos.append(f"{name}: {why}")
        for page in site.pages.values():
            if page.status == "draft":
                report.todos.append(f"draft page {page.id!r} ({page.slug}) is not built")
                report.drafts.append(page.url)
        if self.evaluation is not None:                 # whatever the pages show of it: see Evaluation.open_items
            report.todos += self.evaluation.open_items()
        if self.tape is not None:                       # what the recordings' owner has not confirmed
            report.todos += self.tape.open_items()
        self.out.mkdir(parents=True, exist_ok=True)
        (self.out / ".nojekyll").write_text("")

        # Each video's facts first: the shelves on the home page show every video's length and poster.
        self.video_info: dict[str, dict] = {}
        for page in site.built():
            if page.video:
                first = None
                if not page.video.get("poster"):
                    text = (self.root / page.source).read_text(encoding="utf-8")
                    found = render.re.search(r"!\[[^\]]*\]\((media/stills/[^)]+)\)", text)
                    first = (self.root / page.source.parent / found.group(1)) if found else None
                self.video_info[page.id] = self.video(page, first)

        # The page that lists every source needs to know who cites what, so it goes last.
        def lists_sources(page: config.Page) -> bool:
            return "{{all-sources" in (self.root / page.source).read_text(encoding="utf-8")

        ordered = sorted(site.built(), key=lists_sources)
        for page in ordered:
            self._write(page)

        # The page GitHub shows for an address that does not exist.
        home = site.pages.get("home")
        base = site.base_url.rstrip("/") + "/" if site.base_url else ""
        (self.out / "404.html").write_text(
            "<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
            f"<title>Page not found | {escape(site.title)}</title>"
            "<meta name=\"description\" content=\"There is no page at this address.\">"
            f"<link rel=\"icon\" href=\"{base}favicon.ico\" sizes=\"{favicon.ICO_SIZES}\">"
            f"<link rel=\"stylesheet\" href=\"{base}assets/site.css\"></head><body><div class=\"frame\"><main><article>"
            "<header class=\"title\"><h1>There is no page at this address</h1></header><div class=\"prose\">"
            f"<p>It may have moved. Every page is listed on <a href=\"{base}index.html\">"
            f"{escape(home.title if home else site.title)}</a>.</p></div></article></main></div></body></html>\n",
            encoding="utf-8")

        static = self.root / "site" / "static"
        for path in sorted(static.rglob("*")):
            if path.is_file():
                report.copied += _copy(path, self.out / "assets" / path.relative_to(static))
        report.copied += favicon.write(self.out)        # the icon is drawn, not copied: favicon.ico and assets/icon.svg
        if self.media:
            for still, where in dict.fromkeys(self.posters):
                report.copied += poster(still, self.out / where)
            for clip, where in dict.fromkeys(self.clips):
                report.copied += quick_start(clip, self.out / where)
            for video, start, seconds, clip, still in dict.fromkeys(self.loops):
                report.copied += loop(video, start, seconds, self.out / clip, self.out / still)
            if self.tape is not None:                   # the clips and stills of the comparison, as they are
                for src, where in dict.fromkeys(self.tape.media):
                    report.copied += _copy(src, self.out / where)
        # The folder is published whole. A clip left from an earlier build, of a recording since switched
        # off in the matrix or of a page since withdrawn, must not go out with it.
        shown = {(self.out / where).resolve() for _, where in (self.tape.media if self.tape is not None else [])}
        for folder in (tapepages.WHERE, tapepages.WHOLE):
            sweep(self.out / folder, shown)
        # Nor may a picture that no page shows any more: of a recording left out since, or under an old name.
        pictures = self.pictures | {(self.out / where).resolve() for _, where in self.posters} \
            | {(self.out / where).resolve() for *_, clip, still in self.loops for where in (clip, still)}
        for folder in sorted((self.out / "assets" / "img").rglob("*")):
            sweep(folder, pictures)
        report.todos = list(dict.fromkeys(report.todos))
        return report


def sweep(folder: Path, shown: set[Path]) -> None:
    """Take out of one folder of the built site every file that no page shows. Nothing outside it is touched."""
    for left in (sorted(folder.iterdir()) if folder.is_dir() else []):
        if left.is_file() and left.resolve() not in shown:
            left.unlink()


def private_names(root: Path) -> list[str]:
    """Words that must not appear in any page besides the author's name: those of a recording's file name
    that the tape comparison finds by a pattern. None where there is no comparison, or its folder is away."""
    if not (Path(root) / tape.DATA / "recordings.yml").is_file():
        return []
    return tapepages.Tapes.load(Path(root)).private_words()


def private_unread(root: Path) -> list[str]:
    """The recordings whose names `private_names` should give and cannot, because neither their folder nor the
    record of where they were moved is here."""
    if not (Path(root) / tape.DATA / "recordings.yml").is_file():
        return []
    return [row for one in tapepages.Tapes.load(Path(root)).comparisons for row in one.matrix.unreadable()]


def build(root: Path, out: Path, media: bool = True) -> Report:
    return Builder(root, out, media).run()


# ---- checking what was built ---------------------------------------------------------------------

def check_output(out: Path, names: list[str], media: bool = True, drafts: list[str] | None = None) -> list[str]:
    """Everything wrong with a built site. An empty list means it can be published."""
    out = Path(out)
    drafts = set(drafts or [])
    problems: list[str] = []
    pages = {p: BeautifulSoup(p.read_text(encoding="utf-8"), "html.parser") for p in sorted(out.rglob("*.html"))}
    ids = {p: {tag["id"] for tag in soup.find_all(id=True)} for p, soup in pages.items()}

    def where(path: Path) -> str:
        return path.relative_to(out).as_posix()

    for path, soup in pages.items():
        name = where(path)
        if len(soup.find_all("h1")) != 1:
            problems.append(f"{name}: a page needs exactly one main heading, this has {len(soup.find_all('h1'))}")
        if not (soup.title and soup.title.get_text().strip()):
            problems.append(f"{name}: no title")
        desc = soup.find("meta", attrs={"name": "description"})
        if not (desc and desc.get("content", "").strip()):
            problems.append(f"{name}: no description")
        for img in soup.find_all("img"):
            if img.get("aria-hidden") != "true" and img.find_parent(attrs={"aria-hidden": "true"}) is None \
                    and not (img.get("alt") or "").strip():
                problems.append(f"{name}: a picture without words describing it ({img.get('src')})")
        for found in render.private_text(str(soup), names):
            problems.append(f"{name}: must not be published: {found}")
        if name == "404.html":
            continue        # it is shown at any address, so its links are checked by eye
        refs = [(a, "href") for a in soup.find_all("a", href=True)] + [(t, "src") for t in soup.find_all(src=True)] \
            + [(t, "href") for t in soup.find_all("link", href=True)] + [(t, "poster") for t in soup.find_all(poster=True)]
        for tag, attr in refs:
            ref = tag[attr]
            if ref.startswith(("https://", "http://")):
                if refused(ref):
                    problems.append(f"{name}: a link to {refused(ref)}, which is never linked")
                named_only = tag.name == "link" and set(tag.get("rel") or []) == {"canonical"}   # the page's own address
                if tag.name != "a" and not named_only:
                    problems.append(f"{name}: loads {ref} from another site")
                continue
            if ref.startswith("mailto:"):
                continue
            if ref.startswith("/"):
                problems.append(f"{name}: {ref} starts at the root of the server; links must be relative")
                continue
            target, _, fragment = ref.partition("#")
            dest = path if not target else (path.parent / target)
            dest = Path(posixpath.normpath(dest.as_posix()))
            rel = dest.relative_to(out).as_posix() if dest.is_relative_to(out) else None
            if rel is None:
                problems.append(f"{name}: {ref} points outside the site")
                continue
            if not dest.exists():
                if rel in drafts:
                    problems.append(f"{name}: links to a draft page that is not built ({rel})")
                elif not media and rel.startswith("media/"):
                    pass
                else:
                    problems.append(f"{name}: {ref} does not exist")
                continue
            if fragment and dest in ids and fragment not in ids[dest]:
                problems.append(f"{name}: {ref} names an anchor that is not on that page")
    return problems
