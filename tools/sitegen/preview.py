"""A preview server for the built site, on this machine only.

It differs from `python -m http.server` in one way that matters: it serves the part of a file a
browser asks for (an HTTP Range request), as GitHub Pages does. Without that a browser can play a
video from the start but cannot jump about in it, so the act buttons cannot be tried.
"""

from __future__ import annotations

import functools
import re
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HOST = "127.0.0.1"
RANGE = re.compile(r"bytes=(\d*)-(\d*)$")


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args) -> None:       # quiet: this is a preview, not a service
        pass

    def end_headers(self) -> None:
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Cache-Control", "no-store")     # a rebuilt page is seen at once
        super().end_headers()

    def send_head(self):
        asked = RANGE.match(self.headers.get("Range", "").strip())
        path = Path(self.translate_path(self.path))
        if not asked or not path.is_file() or asked.groups() == ("", ""):
            return super().send_head()
        size = path.stat().st_size
        first, last = asked.groups()
        if first == "":                                    # the last so many bytes
            start, end = max(0, size - int(last)), size - 1
        else:
            start, end = int(first), min(int(last), size - 1) if last else size - 1
        if start >= size or start > end:
            self.send_response(416)
            self.send_header("Content-Range", f"bytes */{size}")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return None
        handle = path.open("rb")
        handle.seek(start)
        self._left = end - start + 1
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(str(path)))
        self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header("Content-Length", str(self._left))
        self.end_headers()
        return handle

    def copyfile(self, source, outputfile) -> None:
        left = getattr(self, "_left", None)
        if left is None:
            return super().copyfile(source, outputfile)
        self._left = None
        while left > 0:
            block = source.read(min(64 * 1024, left))
            if not block:
                break
            outputfile.write(block)
            left -= len(block)


def server(folder: Path, port: int = 8765) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((HOST, port), functools.partial(Handler, directory=str(folder)))
