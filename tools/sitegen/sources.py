"""The register of sources: what an article may cite, and where a reader can find it.

A source is linked only to a host of an accepted kind, and only after the link
has been checked to be the same document (the `verified` date). A source with
no acceptable copy online is cited in full without a link and says why.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse

import yaml

# Sites that copy other people's documents behind advertising. Never linked.
REFUSED_HOSTS = ("manualslib.com", "scribd.com", "xdevs.com", "pdfcoffee.com", "studylib.net",
                 "dokumen.pub", "vdocuments.mx", "manualzz.com", "manualowl.com", "manua.ls",
                 "docplayer.net", "yumpu.com", "slideshare.net", "academia.edu")

# What kind of place a link goes to, and how the list of sources names it.
HOST_KINDS = {
    "publisher": "the publisher",
    "maker": "the maker",
    "standards": "the standards body",
    "government": "a government site",
    "patent": "the patent office",
    "patentsearch": "Google Patents",
    "archive": "the Internet Archive",
    "tekwiki": "TekWiki",
    "bitsavers": "Bitsavers",
    "worldradiohistory": "World Radio History",
    "project": "the project's own pages",
    "society": "the society that published it",
    "catalog": "a library catalog",
    "none": "",
}

ACCESS = {"free": "", "paywalled": "paid access", "catalog": "catalog record only"}


class SourceError(ValueError):
    """An entry in site/sources/ breaks the rules for sources."""


def refused(url: str) -> str | None:
    """The refused site this address belongs to, if it belongs to one."""
    host = (urlparse(url).hostname or "").lower()
    for bad in REFUSED_HOSTS:
        if host == bad or host.endswith("." + bad):
            return bad
    return None


@dataclass
class Source:
    key: str
    short: str                  # the name used where a citation is spelled out
    cite: str                   # the full entry for the list of sources (Markdown emphasis allowed)
    url: str | None = None
    host: str = "none"
    access: str = "free"
    page_url: str | None = None   # a pattern with {n} that opens one page of the online copy
    page_offset: int = 0          # the online copy's page number minus ours
    verified: str | None = None
    index: str | None = None      # the entry of the reference index this comes from
    note: str = ""                # what it is good for
    why_no_link: str = ""
    pages_note: str = ""
    checked: str = ""             # how the link was shown to be the same document

    def page_link(self, page: int) -> str | None:
        if not self.page_url:
            return None
        return self.page_url.format(n=page + self.page_offset)


def _check(key: str, raw: dict) -> Source:
    for wanted in ("short", "cite"):
        if not raw.get(wanted):
            raise SourceError(f"source {key!r} has no {wanted!r}")
    src = Source(key=key, short=raw["short"], cite=raw["cite"], url=raw.get("url") or None,
                 host=raw.get("host", "none"), access=raw.get("access", "free"),
                 page_url=raw.get("page_url") or None, page_offset=int(raw.get("page_offset") or 0),
                 verified=str(raw["verified"]) if raw.get("verified") else None,
                 index=raw.get("index"), note=raw.get("note", ""), why_no_link=raw.get("why_no_link", ""),
                 pages_note=raw.get("pages_note", ""), checked=raw.get("checked", ""))
    unknown = set(raw) - {"short", "cite", "url", "host", "access", "page_url", "page_offset", "verified", "index",
                          "note", "why_no_link", "pages_note", "checked"}
    if unknown:
        raise SourceError(f"source {key!r} has entries the register does not know: {sorted(unknown)}")
    if src.host not in HOST_KINDS:
        raise SourceError(f"source {key!r}: host must be one of {sorted(HOST_KINDS)}, not {src.host!r}")
    if src.access not in ACCESS:
        raise SourceError(f"source {key!r}: access must be one of {sorted(ACCESS)}, not {src.access!r}")
    for address in (src.url, src.page_url):
        if address and refused(address):
            raise SourceError(f"source {key!r} links to {refused(address)}, which is never linked")
    if src.url is None:
        if not src.why_no_link:
            raise SourceError(f"source {key!r} has no link, so it must say why (why_no_link)")
        if src.page_url:
            raise SourceError(f"source {key!r} has a page_url but no url")
    else:
        if src.host == "none":
            raise SourceError(f"source {key!r} has a link, so it must say what kind of host it is")
        if not src.verified:
            raise SourceError(f"source {key!r} has a link that has not been verified (give the date it was checked)")
        if not re.match(r"https://", src.url):
            raise SourceError(f"source {key!r}: the link must begin https://")
    return src


def load_sources(folder: Path) -> dict[str, Source]:
    """Every source in every .yml file of the folder, by key."""
    out: dict[str, Source] = {}
    for path in sorted(Path(folder).glob("*.yml")):
        for key, raw in (yaml.safe_load(path.read_text(encoding="utf-8")) or {}).items():
            if key in out:
                raise SourceError(f"source {key!r} is defined twice (again in {path.name})")
            out[key] = _check(key, raw)
    return out
