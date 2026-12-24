"""The two tools that go with the built site: the check of its outside links, and the publisher
that turns the built folder into one commit on a branch of its own."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from sitegen import links, publish


# ---- outside links -------------------------------------------------------------------

def write(folder: Path, rel: str, text: str) -> None:
    (folder / rel).parent.mkdir(parents=True, exist_ok=True)
    (folder / rel).write_text(text, encoding="utf-8")


@pytest.fixture
def built(tmp_path):
    site = tmp_path / "site"
    write(site, "index.html", '<a href="https://example.org/a.pdf#page=3">a</a> <a href="explainers/x.html">x</a>'
                              '<a href="mailto:someone@example.org">m</a>')
    write(site, "explainers/x.html", '<a href="https://example.org/a.pdf#page=9">a again</a>'
                                     '<a href="https://example.com/gone">gone</a>'
                                     '<a href="http://example.net/shut">shut</a>')
    return site


def test_every_outside_address_is_listed_once_with_the_pages_it_is_on(built):
    found = links.outside_links(built)
    assert list(found) == ["http://example.net/shut", "https://example.com/gone", "https://example.org/a.pdf"]
    assert found["https://example.org/a.pdf"] == ["explainers/x.html", "index.html"]


def test_an_address_is_fetched_once_and_what_came_back_is_recorded(built):
    asked = []

    def fetch(url: str) -> tuple[int, str]:
        asked.append(url)
        return {"https://example.org/a.pdf": (200, "https://example.org/a.pdf"),
                "https://example.com/gone": (404, "https://example.com/gone"),
                "http://example.net/shut": (403, "http://example.net/shut")}[url]

    record = links.check(links.outside_links(built), fetch)
    assert sorted(asked) == sorted(set(asked)) and len(asked) == 3
    by_url = {r["url"]: r for r in record}
    assert by_url["https://example.org/a.pdf"]["result"] == "ok"
    assert by_url["https://example.com/gone"]["result"] == "broken"
    assert by_url["http://example.net/shut"]["result"] == "refused"
    assert by_url["https://example.com/gone"]["pages"] == ["explainers/x.html"]
    assert by_url["https://example.com/gone"]["status"] == 404


def test_a_refusal_is_not_a_broken_link_and_an_error_is_kept_in_words(built):
    def fetch(url: str) -> tuple[int, str]:
        if "gone" in url:
            raise OSError("timed out")
        return (429 if "shut" in url else 301, "https://example.org/moved")

    record = {r["url"]: r for r in links.check(links.outside_links(built), fetch)}
    assert record["http://example.net/shut"]["result"] == "refused"
    assert record["https://example.com/gone"]["result"] == "no answer"
    assert "timed out" in record["https://example.com/gone"]["note"]
    assert record["https://example.org/a.pdf"]["result"] == "broken"      # a redirect that was never followed to a page
    assert links.failures(list(record.values())) == ["https://example.com/gone", "https://example.org/a.pdf"]


def test_a_link_that_moved_says_where_to(built):
    record = links.check({"https://example.org/a.pdf": ["index.html"]},
                         lambda url: (200, "https://example.org/b.pdf"))
    assert record[0]["result"] == "ok" and record[0]["moved_to"] == "https://example.org/b.pdf"


def test_the_record_is_a_flat_file_that_names_the_day(built, tmp_path):
    record = links.check(links.outside_links(built), lambda url: (200, url))
    out = links.write_record(record, tmp_path / "links.json", day="2026-12-24")
    saved = json.loads(out.read_text())
    assert saved["checked"] == "2026-12-24" and len(saved["links"]) == 3
    assert saved["summary"] == {"ok": 3}


# ---- publishing ------------------------------------------------------------------------

def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True).stdout.strip()


@pytest.fixture
def repo(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    git(repo, "config", "user.name", "A Tester")
    git(repo, "config", "user.email", "tester@example.org")
    (repo / "code.py").write_text("print('hello')\n")
    git(repo, "add", "code.py")
    git(repo, "commit", "-q", "-m", "code")
    return repo


@pytest.fixture
def site(tmp_path):
    site = tmp_path / "built"
    write(site, "index.html", "<h1>home</h1>")
    write(site, ".nojekyll", "")
    write(site, "explainers/x.html", "<h1>x</h1>")
    write(site, "media/a.mp4", "not really a video")
    return site


def test_the_built_folder_becomes_one_commit_on_its_own_branch(repo, site):
    commit = publish.publish(repo, site, branch="gh-pages", message="Site, built 2026-12-24")
    assert git(repo, "rev-parse", "gh-pages") == commit
    assert git(repo, "rev-list", "--count", "gh-pages") == "1"
    assert git(repo, "log", "-1", "--format=%P", "gh-pages") == ""          # no parent: nothing of main's history
    files = git(repo, "ls-tree", "-r", "--name-only", "gh-pages").splitlines()
    assert files == [".nojekyll", "explainers/x.html", "index.html", "media/a.mp4"]
    assert git(repo, "show", "gh-pages:index.html") == "<h1>home</h1>"


def test_publishing_leaves_the_branch_being_worked_on_alone(repo, site):
    before = (git(repo, "rev-parse", "HEAD"), git(repo, "status", "--porcelain"), git(repo, "branch", "--show-current"))
    publish.publish(repo, site, branch="gh-pages", message="Site")
    assert (git(repo, "rev-parse", "HEAD"), git(repo, "status", "--porcelain"),
            git(repo, "branch", "--show-current")) == before
    assert sorted(p.name for p in repo.iterdir() if p.name != ".git") == ["code.py"]


def test_publishing_again_replaces_the_commit_and_keeps_no_history(repo, site):
    first = publish.publish(repo, site, branch="gh-pages", message="Site")
    write(site, "index.html", "<h1>home, again</h1>")
    (site / "explainers" / "x.html").unlink()
    second = publish.publish(repo, site, branch="gh-pages", message="Site")
    assert second != first and git(repo, "rev-list", "--count", "gh-pages") == "1"
    assert git(repo, "ls-tree", "-r", "--name-only", "gh-pages").splitlines() == [".nojekyll", "index.html",
                                                                                 "media/a.mp4"]


def test_a_folder_that_is_not_a_built_site_is_refused(repo, site):
    (site / ".nojekyll").unlink()
    with pytest.raises(publish.PublishError, match="nojekyll"):
        publish.publish(repo, site, branch="gh-pages", message="Site")
    assert git(repo, "branch", "--list", "gh-pages") == ""


def test_a_file_too_large_for_github_is_refused_by_name(repo, site):
    with pytest.raises(publish.PublishError, match="media/a.mp4"):
        publish.publish(repo, site, branch="gh-pages", message="Site", largest_file=10)
    with pytest.raises(publish.PublishError, match="whole site"):
        publish.publish(repo, site, branch="gh-pages", message="Site", largest_site=20)


def test_the_branch_that_holds_the_code_cannot_be_published_over(repo, site):
    with pytest.raises(publish.PublishError, match="main"):
        publish.publish(repo, site, branch="main", message="Site")


def test_publishing_never_pushes(repo, site, monkeypatch):
    """Nothing leaves the machine: pushing is a separate step that a person takes."""
    calls = []
    real = subprocess.run

    def watch(cmd, *args, **kwargs):
        calls.append(list(cmd))
        return real(cmd, *args, **kwargs)

    monkeypatch.setattr(subprocess, "run", watch)
    publish.publish(repo, site, branch="gh-pages", message="Site")
    assert calls and not any("push" in cmd or "fetch" in cmd or "remote" in cmd for cmd in calls)


# ---- the commands ------------------------------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]


def command(name: str):
    """One of the scripts in tools/, loaded as a module."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_asking_what_is_still_open_builds_nothing(tmp_path, capsys):
    out = tmp_path / "out"
    assert command("build_site").main(["--todo", "--out", str(out)]) == 0
    assert "still open" in capsys.readouterr().out
    assert not out.exists() or not any(out.iterdir())


def test_the_link_check_command_writes_its_record_and_fails_on_a_broken_link(built, tmp_path, capsys):
    record = tmp_path / "links.json"
    tool = command("check_links")
    assert tool.main(["--site", str(built), "--record", str(record)], fetch=lambda url: (200, url)) == 0
    assert json.loads(record.read_text())["summary"] == {"ok": 3}
    assert tool.main(["--site", str(built), "--record", str(record)],
                     fetch=lambda url: (404 if "gone" in url else 403 if "shut" in url else 200, url)) == 1
    said = capsys.readouterr().out
    assert "BROKEN" in said and "https://example.com/gone" in said
    assert "REFUSED" in said and "http://example.net/shut" in said


PAGE = ('<html><head><title>T</title><meta name="description" content="A page."></head>'
        '<body><h1>A page</h1>{}</body></html>')


@pytest.fixture
def sound(site):
    """A built folder that passes the site's own check."""
    write(site, "index.html", PAGE.format('<a href="explainers/x.html">x</a>'))
    write(site, "explainers/x.html", PAGE.format('<a href="../index.html">home</a>'))
    return site


def test_the_publish_command_refuses_a_site_that_fails_its_check(repo, sound, capsys):
    site = sound
    write(site, "index.html", PAGE.format('<a href="nowhere.html">a broken link</a>'))
    assert command("publish_site").main(["--repo", str(repo), "--site", str(site)]) == 1
    assert "nowhere.html" in capsys.readouterr().out
    assert git(repo, "branch", "--list", "gh-pages") == ""


def test_the_publish_command_makes_the_branch_and_says_how_to_send_it(repo, sound, capsys):
    site = sound
    assert command("publish_site").main(["--repo", str(repo), "--site", str(site)]) == 0
    said = capsys.readouterr().out
    assert git(repo, "rev-list", "--count", "gh-pages") == "1"
    assert "git push" in said and "Nothing was pushed" in said


def test_an_address_that_gave_no_answer_is_asked_once_more_and_more_patiently(built):
    quick, slow = [], []

    def fetch(url: str) -> tuple[int, str]:
        quick.append(url)
        if "gone" in url or "shut" in url:
            raise OSError("timed out")
        return 200, url

    def patient(url: str) -> tuple[int, str]:
        slow.append(url)
        if "shut" in url:
            raise OSError("timed out again")
        return 200, url

    record = {r["url"]: r for r in links.check(links.outside_links(built), fetch, again=patient)}
    assert len(quick) == 3 and sorted(slow) == ["http://example.net/shut", "https://example.com/gone"]
    assert record["https://example.com/gone"]["result"] == "ok"
    assert "second" in record["https://example.com/gone"]["note"]
    assert record["http://example.net/shut"]["result"] == "no answer"
    assert "timed out again" in record["http://example.net/shut"]["note"]


# ---- the preview server ------------------------------------------------------------------

@pytest.fixture
def served(tmp_path):
    """A folder served on this machine only, on a port the system picks."""
    import threading
    from sitegen import preview
    folder = tmp_path / "served"
    write(folder, "index.html", "<h1>home</h1>")
    (folder / "clip.mp4").write_bytes(bytes(range(256)) * 40)          # 10,240 bytes
    server = preview.server(folder, port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_address[1]}", folder
    server.shutdown()
    server.server_close()


def ask(url: str, **headers) -> tuple[int, dict, bytes]:
    import urllib.error
    import urllib.request
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=10) as answer:
            return answer.status, dict(answer.headers), answer.read()
    except urllib.error.HTTPError as error:
        return error.code, dict(error.headers), error.read()


def test_the_preview_serves_a_whole_file_and_says_it_takes_ranges(served):
    base, folder = served
    status, headers, body = ask(base + "/clip.mp4")
    assert status == 200 and body == (folder / "clip.mp4").read_bytes()
    assert headers["Accept-Ranges"] == "bytes"
    assert ask(base + "/")[2] == b"<h1>home</h1>"


def test_the_preview_serves_the_part_of_a_file_a_player_asks_for(served):
    """Without this a browser cannot jump about in a video: it can only play from the start."""
    base, folder = served
    whole = (folder / "clip.mp4").read_bytes()
    status, headers, body = ask(base + "/clip.mp4", Range="bytes=1000-1999")
    assert status == 206 and body == whole[1000:2000]
    assert headers["Content-Range"] == "bytes 1000-1999/10240" and headers["Content-Length"] == "1000"
    assert ask(base + "/clip.mp4", Range="bytes=10000-")[2] == whole[10000:]
    assert ask(base + "/clip.mp4", Range="bytes=-240")[2] == whole[-240:]


def test_the_preview_refuses_a_part_that_is_not_in_the_file(served):
    base, _ = served
    status, headers, _ = ask(base + "/clip.mp4", Range="bytes=20000-")
    assert status == 416 and headers["Content-Range"] == "bytes */10240"


def test_the_preview_listens_on_this_machine_only(served):
    from sitegen import preview
    assert preview.HOST == "127.0.0.1"


def test_no_published_file_is_marked_as_a_program(repo, site):
    """The share the site is built on marks every file executable; a web page is not a program."""
    for path in site.rglob("*"):
        if path.is_file():
            path.chmod(0o755)
    publish.publish(repo, site, branch="gh-pages", message="Site")
    modes = {line.split()[0] for line in git(repo, "ls-tree", "-r", "gh-pages").splitlines()}
    assert modes == {"100644"}
