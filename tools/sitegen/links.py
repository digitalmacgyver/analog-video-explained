"""The built site's outside links: each address is fetched once, and what came back is written down.

A refusal (the host will not serve an automated client) is recorded as a refusal and is not a
broken link: a person should open those. Nothing is done to get round one.
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path
from typing import Callable
from urllib.parse import urldefrag, urlsplit

from bs4 import BeautifulSoup

Fetch = Callable[[str], tuple[int, str]]       # an address -> (the status that came back, the address it ended at)
REFUSALS = {401, 403, 429}
CLIENT = "site-link-check"                     # a generic name: nothing about the project or its author


def outside_links(site: Path) -> dict[str, list[str]]:
    """Every http(s) address the built pages link to, without its #fragment, and the pages it is on."""
    found: dict[str, set[str]] = {}
    for page in sorted(Path(site).rglob("*.html")):
        soup = BeautifulSoup(page.read_text(encoding="utf-8"), "html.parser")
        for a in soup.find_all("a", href=True):
            url = urldefrag(a["href"]).url
            if urlsplit(url).scheme in ("http", "https"):
                found.setdefault(url, set()).add(page.relative_to(site).as_posix())
    return {url: sorted(pages) for url, pages in sorted(found.items())}


def classify(status: int) -> str:
    if 200 <= status < 300:
        return "ok"
    return "refused" if status in REFUSALS else "broken"


def check(found: dict[str, list[str]], fetch: Fetch, again: Fetch | None = None) -> list[dict]:
    """Ask for each address once. One that gives no answer is asked once more with `again`, a more
    patient fetch, if there is one: a large file on a slow host can take a minute to start."""
    record = []
    for url, pages in found.items():
        entry: dict = {"url": url, "pages": pages}
        try:
            status, ended_at = fetch(url)
        except OSError as error:
            entry.update(result="no answer", note=str(error))
        else:
            entry.update(status=status, result=classify(status))
            if entry["result"] == "ok" and ended_at != url:
                entry["moved_to"] = ended_at
        record.append(entry)
    for entry in record:
        if again is None or entry["result"] != "no answer":
            continue
        try:
            status, ended_at = again(entry["url"])
        except OSError as error:
            entry["note"] = str(error)
            continue
        entry.update(status=status, result=classify(status), note="answered on a second, slower try")
        if entry["result"] == "ok" and ended_at != entry["url"]:
            entry["moved_to"] = ended_at
    return record


def failures(record: list[dict]) -> list[str]:
    """The addresses that are broken or gave no answer. A refusal is not one of them."""
    return sorted(r["url"] for r in record if r["result"] in ("broken", "no answer"))


def write_record(record: list[dict], path: Path, day: str) -> Path:
    summary = dict(sorted(Counter(r["result"] for r in record).items()))
    path.write_text(json.dumps({"checked": day, "summary": summary, "links": record}, indent=1, ensure_ascii=False)
                    + "\n", encoding="utf-8")
    return path


def polite_fetch(pause: float = 1.0, timeout: float = 30.0) -> Fetch:
    """A fetch that asks for each address once, reads only its first bytes, and waits between two
    requests to the same host."""
    last: dict[str, float] = {}

    def fetch(url: str) -> tuple[int, str]:
        host = urlsplit(url).netloc
        wait = last.get(host, 0) + pause - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        request = urllib.request.Request(url, headers={"User-Agent": CLIENT, "Accept": "*/*"})
        try:
            with urllib.request.urlopen(request, timeout=timeout) as answer:
                answer.read(1024)
                return answer.status, answer.geturl()
        except urllib.error.HTTPError as error:
            return error.code, url
        finally:
            last[host] = time.monotonic()

    return fetch
