"""The site map: which pages there are, where each comes from and where it goes."""

from __future__ import annotations

import posixpath
from dataclasses import dataclass, field
from pathlib import Path

import yaml

STATUSES = ("published", "planned", "draft")


class ConfigError(ValueError):
    """Something in site/site.yml is missing or contradicts itself."""


@dataclass
class Page:
    id: str
    shelf: str
    title: str
    slug: str                       # where it goes, without ".html"
    source: Path | None = None      # the Markdown it comes from, relative to the repo root
    label: str = ""                 # "Part 1", "Appendix B2"
    summary: str = ""
    status: str = "published"       # published; planned (named, not written); draft (not built yet)
    series: str = ""                # pages of one series share a notice
    video: dict | None = None
    related: list[str] = field(default_factory=list)

    @property
    def url(self) -> str:
        return self.slug + ".html"


@dataclass
class Shelf:
    id: str
    title: str
    intro: str
    pages: list[Page]


@dataclass
class Site:
    root: Path
    title: str
    tagline: str
    base_url: str
    repo_url: str
    player: str
    shelves: list[Shelf]
    pages: dict[str, Page]

    def by_source(self, path: Path) -> Page | None:
        """The page made from this file (a path relative to the repo root), if any."""
        for page in self.pages.values():
            if page.source is not None and page.source == path:
                return page
        return None

    def built(self) -> list[Page]:
        return [p for p in self.pages.values() if p.status == "published"]


def relative(from_url: str, to_url: str) -> str:
    """The link that takes a reader from one page of the site to another."""
    return posixpath.relpath(to_url, posixpath.dirname(from_url) or ".")


def load_site(root: Path) -> Site:
    root = Path(root)
    raw = yaml.safe_load((root / "site" / "site.yml").read_text(encoding="utf-8"))
    shelves, pages = [], {}
    for s in raw.get("shelves", []):
        shelf = Shelf(s["id"], s["title"], s.get("intro", ""), [])
        for p in s.get("pages", []):
            if p["id"] in pages:
                raise ConfigError(f"two pages are called {p['id']!r}")
            status = p.get("status", "published")
            if status not in STATUSES:
                raise ConfigError(f"page {p['id']!r}: status must be one of {STATUSES}, not {status!r}")
            source = Path(p["source"]) if p.get("source") else None
            if status == "published" and source is None and not p.get("generated"):
                raise ConfigError(f"page {p['id']!r} is published but names no source")
            page = Page(id=p["id"], shelf=shelf.id, title=p["title"], slug=p["slug"], source=source,
                        label=p.get("label", ""), summary=p.get("summary", ""), status=status,
                        series=p.get("series", ""), video=p.get("video"), related=list(p.get("related", [])))
            pages[page.id] = page
            shelf.pages.append(page)
        shelves.append(shelf)
    slugs = [p.slug for p in pages.values()]
    for slug in set(slugs):
        if slugs.count(slug) > 1:
            raise ConfigError(f"two pages would be written to {slug}.html")
    for page in pages.values():
        for other in page.related:
            if other not in pages:
                raise ConfigError(f"page {page.id!r} names a related page {other!r} that does not exist")
    return Site(root=root, title=raw["title"], tagline=raw.get("tagline", ""), base_url=raw.get("base_url", "") or "",
                repo_url=(raw.get("repo_url", "") or "").rstrip("/"), player=raw.get("player", "mp4"),
                shelves=shelves, pages=pages)
