"""Turn the built site into one commit on a branch of its own (gh-pages), ready to be pushed.

The commit has no parent, so the branch carries none of the code's history, and publishing again
replaces it. Nothing is checked out and nothing is pushed: the working tree and the branch being
worked on are left alone, and sending the branch anywhere is a separate step that a person takes.
"""

from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path

LARGEST_FILE = 100 * 2 ** 20       # GitHub refuses any file over 100 MiB
LARGEST_SITE = 10 ** 9             # a GitHub Pages site may be at most 1 GB
CODE_BRANCHES = {"main", "master"}


class PublishError(RuntimeError):
    """The folder is not something to publish, or the branch is not one to publish on."""


def _git(repo: Path, *args: str, env: dict | None = None, cwd: Path | None = None) -> str:
    done = subprocess.run(["git", "--git-dir", str(Path(repo) / ".git"), *args], capture_output=True, text=True,
                          env=env, cwd=cwd)
    if done.returncode:
        raise PublishError(f"git {' '.join(args[:2])} failed: {done.stderr.strip()}")
    return done.stdout.strip()


def sizes(site: Path) -> dict[str, int]:
    return {p.relative_to(site).as_posix(): p.stat().st_size for p in sorted(Path(site).rglob("*")) if p.is_file()}


def publish(repo: Path, site: Path, branch: str = "gh-pages", message: str = "The built site",
            largest_file: int = LARGEST_FILE, largest_site: int = LARGEST_SITE) -> str:
    """Make `branch` one commit holding exactly the files of `site`. Returns the commit."""
    repo, site = Path(repo).resolve(), Path(site).resolve()
    for needed in ("index.html", ".nojekyll"):
        if not (site / needed).is_file():
            raise PublishError(f"{site} is not a built site: it has no {needed} "
                               f"(.nojekyll tells GitHub to serve the files as they are)")
    current = _git(repo, "branch", "--show-current")
    if branch in CODE_BRANCHES or branch == current:
        raise PublishError(f"{branch!r} holds the code; the site goes on a branch of its own")
    if _git(repo, "branch", "--list", branch) and _git(repo, "log", "-1", "--format=%P", branch):
        raise PublishError(f"{branch!r} has a history, so it is not a branch this made; nothing was changed")
    found = sizes(site)
    too_big = [f"{name} ({size:,} bytes)" for name, size in found.items() if size > largest_file]
    if too_big:
        raise PublishError(f"over the {largest_file:,} bytes that GitHub takes in one file: {', '.join(too_big)}")
    if sum(found.values()) > largest_site:
        raise PublishError(f"the whole site is {sum(found.values()):,} bytes, over the {largest_site:,} "
                           f"that GitHub Pages allows")
    with tempfile.TemporaryDirectory() as scratch:
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(scratch) / "index"), GIT_WORK_TREE=str(site))
        # core.fileMode off: the share marks every file executable, and a web page is not a program
        _git(repo, "-c", "core.fileMode=false", "add", "--all", "--force", ".", env=env, cwd=site)
        tree = _git(repo, "write-tree", env=env, cwd=site)
    commit = _git(repo, "commit-tree", tree, "-m", message)
    _git(repo, "update-ref", f"refs/heads/{branch}", commit)
    return commit
