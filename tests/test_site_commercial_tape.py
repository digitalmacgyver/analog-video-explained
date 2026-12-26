"""The comparison on a commercial tape: how its file names are read, and its matrix.

One scene of a retail VHS tape was played on four decks into the capture
card, and on one deck through a set of processors. The files are named by
another scheme than the home tape's, with marks joined by underscores:

    twister_<deck and its settings>_svideo_<the path to the capture card>_trimmed_VIEW_ACTION_SAFE_IVTC.mov

The rules are the owner's (`site/prompt_2026-12-24_commercial_tape.txt`).
One matrix holds both sets of recordings, since one recording is in both.
"""

from __future__ import annotations

import copy
from pathlib import Path

import pytest

import source_names
from sitegen import tape

ROOT = Path(__file__).resolve().parents[1]
DATA = Path("site") / "data" / "tape_twister"
# The words of the new names (tools/source_names.py) for the matrices' decks and devices, where they differ.
NEW_WORD = {"jvc": "s9600", "mitsu": "hd2000", "card": "decklink", "fs1": "aja", "fa9100": "fora", "leitch": "x75pqm",
            "sw": "machmsc", "lg": "rc199h", "sonyframestore": "mpuf100"}
SCENE = {"names": "marked", "prefix": "twister_", "suffix": "_VIEW_ACTION_SAFE_IVTC.mov"}


def read(name: str) -> tape.Parsed:
    return tape.parse_marked(name, SCENE)


# ---- the names -------------------------------------------------------------------------------

def test_a_deck_into_the_capture_card():
    got = read("twister_ag1980tbc0_svideo_direct_trimmed_VIEW_ACTION_SAFE_IVTC.mov")
    assert (got.deck, got.deck_tbc, got.deck_nr) == ("ag1980", "off", "")
    assert got.path == ["card"] and got.deck_more == {} and got.marks == []
    assert got.id == "ag1980tbc0-direct"


def test_a_decks_other_settings_are_kept_under_their_marks():
    got = read("twister_ag1980tbc1_sharpMAX_svideo_direct_b2_trimmed")
    assert (got.deck, got.deck_tbc) == ("ag1980", "on") and got.deck_more == {"sharp": "max"}
    jvc = read("twister_jvctbc1_pcAuto_r3On_svideo_direct_b2_trimmed")
    assert (jvc.deck, jvc.deck_tbc) == ("jvc", "on") and jvc.deck_more == {"pc": "auto", "r3": "on"}
    assert read("twister_jvctbc0_pcEdit_r3Off_svideo_direct_b2_trimmed").deck_more == {"pc": "edit", "r3": "off"}
    assert read("twister_mitsutbc1_svideo_direct_trimmed").deck == "mitsu"


def test_a_decks_noise_reduction_is_read_where_the_name_gives_it():
    assert read("twister_ds555tbc1_dnrOn_svideo_direct_trimmed").deck_nr == "on"
    assert read("twister_ds555tbc0_dnrOff_svideo_direct_trimmed").deck_nr == "off"
    assert read("twister_ds555tbc0_svideo_direct_trimmed").deck_nr == ""          # this name does not say


def test_a_batch_number_is_kept_as_a_mark_and_is_no_setting(matrix):
    """`b2` is in five names: the owner's own number for a batch of recordings (2026-12-25)."""
    got = read("twister_ag1980tbc1_sharpMIN_svideo_direct_b2_trimmed")
    assert got.marks == ["b2"] and got.path == ["card"]
    assert got.id == "ag1980tbc1-sharpmin-direct-b2"
    assert "batch" in matrix.mark_says("b2") and "owner" in matrix.mark_says("b2")
    assert matrix.mark_says("b7") == ""                       # a word nobody has explained


def test_the_figures_after_trimmed_are_no_take(matrix):
    """`trimmed01` is `trimmed`, by the owner's account: what an earlier run of a script left in the name."""
    got = read("twister_ds555tbc0_svideo_Leitch-X50_tbcOn_sdi_trimmed01")
    assert got.take == "" and got.marks == []
    assert got.id == "ds555tbc0-leitch-x50-tbcon-sdi-01"      # the id, and so the clip's address, is as it was


def test_a_processor_and_how_its_output_reached_the_card():
    assert read("twister_ds555tbc0_svideo_aja_sdi_trimmed").path == ["fs1", "sdi", "card"]
    assert read("twister_ds555tbc0_svideo_fora_sdi_trimmed").path == ["fa9100", "sdi", "card"]
    assert read("twister_ds555tbc0_svideo_dps_sdi_trimmed").path == ["dps470", "sdi", "card"]
    assert read("twister_ds555tbc0_svideo_dv_sdi_trimmed").path == ["se900", "sdi", "card"]
    assert read("twister_ds555tbc0_svideo_snellmsc_sdi_trimmed").path == ["sw", "sdi", "card"]
    assert read("twister_ds555tbc0_svideo_Leitch-X75-PQM_sdi_trimmed").path == ["leitch", "sdi", "card"]
    assert read("twister_ds555tbc0_svideo_es35v_component_trimmed").path == ["es35v", "component", "card"]
    # the owner, 2026-12-24: `dvsc` is the DataVideo STC-100
    assert read("twister_ds555tbc0_svideo_dvsc_component_trimmed").path == ["stc100", "component", "card"]


def test_a_processors_settings_follow_its_name():
    assert read("twister_ds555tbc0_svideo_Leitch-X50_tbcOff_sdi_trimmed01").path == ["x50 tbc=off", "sdi", "card"]
    assert read("twister_ds555tbc0_svideo_Leitch-X75-A3D_tbcOn_sdi_trimmed01").path == ["x75a3d tbc=on", "sdi", "card"]
    got = read("twister_ds555tbc0_svideo_machhd_syncOn_combOn_accOn_sdi_trimmed01")
    assert got.path == ["machhd sync=on comb=on acc=on", "sdi", "card"]
    assert got.take == "" and got.id == "ds555tbc0-machhd-syncon-combon-accon-sdi-01"       # `01` is no take


def test_a_name_the_rules_cannot_read_is_refused():
    for bad in ("twister_betacamtbc0_svideo_direct_trimmed",          # not a deck these rules know
                "twister_ag1980tbc0_direct_trimmed",                  # the deck's output is not named
                "twister_ds555tbc0_svideo_mystery_sdi_trimmed",       # not a processor these rules know
                "twister_ds555tbc0_svideo_aja_trimmed",               # how the processor reached the card is not named
                "storm_ag1980tbc0_svideo_direct_trimmed",             # not this tape
                "twister_ag1980tbc0_svideo_direct"):                  # not one of the trimmed files
        with pytest.raises(tape.NameError_):
            read(bad)


# ---- the matrix ------------------------------------------------------------------------------

@pytest.fixture(scope="module")
def matrix() -> tape.Matrix:
    return tape.Matrix.load(ROOT, DATA)


def test_the_matrix_reads_every_file_that_was_in_the_two_folders(matrix):
    """The files are under sources/ now; the record of the move says what was in each folder."""
    if not matrix.moves:
        pytest.skip("the record of where the recordings were moved is not on this machine")
    for name, folder in matrix.scene["folders"].items():
        there = {Path(old).name[:-len(SCENE["suffix"])] for old in matrix.moves
                 if Path(old).parent == Path(folder) and old.endswith(SCENE["suffix"])}
        rows = {row.file for row in matrix.rows if row.folder == name}
        assert rows == there, name


def test_the_home_tapes_matrix_is_still_the_one_loaded_when_none_is_named():
    assert tape.Matrix.load(ROOT).row("srmv50tbc1-04").deck == "srmv50"


def test_one_recording_is_in_both_sets_and_its_copy_under_another_name_is_left_out(matrix):
    shared = matrix.row("ds555tbc0-dnroff-direct")
    assert shared.sets == ["vcrs", "processors"] and shared.use
    copy = matrix.row("ds555tbc0-direct")
    assert not copy.use and "same recording" in copy.why
    assert copy.id not in {row.id for row in matrix.view("processors").used}


def test_a_view_of_the_matrix_holds_one_set_of_recordings(matrix):
    vcrs, processors = matrix.view("vcrs"), matrix.view("processors")
    assert {row.deck for row in vcrs.used} == {"ag1980", "ds555", "jvc", "mitsu"}
    assert {row.deck for row in processors.used} == {"ds555"}
    assert all(row.path == ["card"] for row in vcrs.used)
    assert len(vcrs.used) == 12 and len(processors.used) == 13
    assert vcrs.scene["pages"] != processors.scene["pages"]
    for view in (vcrs, processors):
        assert {view.scene["left"], view.scene["right"]} <= {row.id for row in view.used}
    with pytest.raises(tape.MatrixError):
        matrix.view("nonsense")


def test_a_deck_is_named_by_maker_and_model_and_its_settings_are_spelled_out(matrix):
    assert matrix.deck_name("jvc") == "JVC HR-S9600U" and matrix.deck_name("mitsu") == "Mitsubishi HS-HD2000U"
    row = matrix.row("jvctbc1-pcauto-r3on-direct-b2")
    label = matrix.deck_label(row)
    assert label.startswith("JVC HR-S9600U, TBC on, ")
    for name, value in row.deck_more.items():
        assert matrix.deck_setting(row.deck, name, value) in label
    assert "b2" not in label                                   # a mark that is not understood is not shown as a setting


def test_a_path_ends_at_the_capture_card_by_the_connection_named(matrix):
    assert matrix.path_label(matrix.row("ds555tbc0-aja-sdi")) == \
        "AJA FS1 \u2192 SDI \u2192 Blackmagic Design DeckLink Studio 4K"
    assert matrix.path_label(matrix.row("ds555tbc0-es35v-component")) == \
        "Panasonic ES35V \u2192 component \u2192 Blackmagic Design DeckLink Studio 4K"
    assert matrix.path_label(matrix.row("ds555tbc0-dnroff-direct")) == \
        "Blackmagic Design DeckLink Studio 4K, S-Video input"
    assert matrix.path_label(matrix.row("ds555tbc0-leitch-x50-tbcon-sdi-01")).startswith("Harris X50, Analog TBC: On")


def test_what_is_not_confirmed_is_listed(matrix):
    assert matrix.open_items() == []                       # the owner's answers of 2026-12-24 and 2026-12-25


def test_the_owners_answers_about_the_commercial_tapes_processors(matrix):
    arrow = "\u2192"
    assert matrix.path_label(matrix.row("ds555tbc0-dvsc-component")) == \
        f"DataVideo STC-100 {arrow} component {arrow} Blackmagic Design DeckLink Studio 4K"
    assert "no SDI output" in matrix.device_note("stc100") and "owner" in matrix.device_note("stc100")
    assert matrix.unsaid(matrix.row("ds555tbc0-dps-sdi").steps[0]) == ["Sync Mode: TBC", "TBC Mode: Normal"]
    assert matrix.unsaid(matrix.row("ds555tbc0-leitch-x75-pqm-sdi").steps[0]) == ["TBC Mode: Off"]
    assert matrix.unsaid(matrix.row("ds555tbc0-aja-sdi").steps[0]) == []
    assert all(row.reach == [] for row in matrix.rows)       # these names say how the card was reached


def test_where_a_recordings_file_is(matrix):
    """With no record of a move, it is where its row says."""
    raw = copy.deepcopy(matrix.raw)
    del raw["scene"]["moved"]
    still = tape.Matrix(raw, matrix.models)
    row = still.row("ds555tbc0-aja-sdi")
    assert still.file_of(row) == Path(still.scene["folders"]["processors"]) / (row.file + SCENE["suffix"])
    if matrix.moves:
        assert matrix.file_of(matrix.row(row.id)).name == "twister_ds555-tbcOff_svideo_aja_view-24p-safe.mov"


def test_every_recording_is_found_under_its_new_name_and_the_two_names_say_the_same(matrix):
    """The new name was made from the old one, so the deck, the devices and the cables read from each must agree."""
    cable = {"component": "ypbpr", "composite": "cvbs", "svideo": "svideo"}
    home = tape.Matrix.load(ROOT)
    if not (matrix.moves and home.moves):
        pytest.skip("the record of where the recordings were moved is not on this machine")
    for content, one in (("twister", matrix), ("clip04", home)):
        for row in one.rows:
            place = one.file_of(row) if row.file else one.found(row)[0]
            name = source_names.parse(place.name)
            assert place.is_file() and place.parent.name == "view" and name.content == content, row.id
            if not row.file:
                continue
            assert name.source == NEW_WORD.get(row.deck, row.deck), row.id
            assert f"tbc{row.deck_tbc.title()}" in name.settings, row.id
            legs, link = [], "svideo"            # every deck's output here is S-Video, and so is a cable nobody named
            for step in row.whole:
                if step.kind == "link":
                    link = step.key
                else:
                    legs.append((link, NEW_WORD.get(step.key, step.key)))
                    link = "svideo" if step.key == "ds555" else "not said"
            if legs[-1] == ("sdi", "decklink"):
                legs.pop()                       # reached by digital video, so the new name ends before it
            said = [(cable.get(link, link), device) for link, device in legs]
            assert [(leg.link, leg.device) for leg in name.legs] == said or not row.use and "unk" in str(name), (row.id, said)


# ---- the clips: the whole picture at its own speed ---------------------------------------------

import json
import subprocess

import numpy as np
from PIL import Image

from sitegen import tape_media


def test_the_kind_of_clip_and_the_rate_are_the_matrixs(matrix):
    home = tape.Matrix.load(ROOT)
    assert tape_media.kind_of(home) == "edge" and tape_media.kind_of(matrix) == "whole"
    assert float(tape_media.rate_of(home)) == pytest.approx(59.94, abs=0.01)
    assert float(tape_media.rate_of(matrix)) == pytest.approx(23.976, abs=0.001)
    assert tape_media.media_of(home).name == "edge" and tape_media.media_of(matrix).name == "whole"


def test_each_moment_is_a_picture_of_the_stretch_that_is_shown(matrix):
    since, until = tape_media.shown(matrix)
    ids = [moment["id"] for moment in matrix.scene["moments"]]
    assert ids == sorted(set(ids), key=ids.index) and len(ids) >= 2
    for moment in matrix.scene["moments"]:
        at = round(float(moment["at"]) * float(tape_media.rate_of(matrix)))
        assert since <= at < until, moment["id"]
        left, top, width, height = moment["crop"]
        assert left >= 0 and top >= 0 and left + width <= 576 and top + height <= 436      # inside the recordings' picture
    assert matrix.scene["still_at"] == matrix.scene["moments"][0]["at"]


@pytest.fixture(scope="module")
def whole(tmp_path_factory):
    """A made-up clip of the size and rate of the recordings, turned into a whole-picture clip and stills."""
    folder = tmp_path_factory.mktemp("whole")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=576x436:rate=24000/1001",
                    "-frames:v", "60", "-c:v", "libx264", "-preset", "ultrafast", "-qp", "0", str(folder / "in.mov")],
                   check=True)
    stills = [(10, folder / "a.png", folder / "a.crop.png", [272, 60, 192, 144]),
              (40, folder / "b.png", folder / "b.crop.png", [0, 0, 64, 48])]
    tape_media.render_whole(folder / "in.mov", first=4, count=50, rate=tape_media.Fraction(24000, 1001),
                            video=folder / "out.mp4", stills=stills, crf=30)
    return folder


def test_a_whole_picture_clip_keeps_the_pictures_size_and_speed(whole):
    probe = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-count_frames", "-show_entries",
         "stream=codec_type,width,height,nb_read_frames,r_frame_rate,codec_name,pix_fmt", "-of", "json", str(whole / "out.mp4")],
        capture_output=True, text=True, check=True).stdout)["streams"]
    assert [s["codec_type"] for s in probe] == ["video"]                     # no sound track
    video = probe[0]
    assert (video["width"], video["height"]) == (576, 436)
    assert int(video["nb_read_frames"]) == 50 and video["r_frame_rate"] == "24000/1001"
    assert (video["codec_name"], video["pix_fmt"]) == ("h264", "yuv420p")


def test_a_still_is_one_picture_of_the_clip_before_compression_and_its_crop_is_part_of_it(whole):
    a, crop = Image.open(whole / "a.png"), Image.open(whole / "a.crop.png")
    assert a.size == (576, 436) and a.mode == "RGB" and crop.size == (192, 144)
    assert np.array_equal(np.asarray(a)[60:204, 272:464], np.asarray(crop))
    assert Image.open(whole / "b.crop.png").size == (64, 48)
    # the still is the picture asked for: the same one taken straight from the source
    straight = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(whole / "in.mov"), "-vf",
         "select=eq(n\\,14),scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24",
         "-frames:v", "1", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    want = np.frombuffer(straight, dtype=np.uint8).reshape(436, 576, 3).astype(np.int16)
    assert np.abs(np.asarray(a).astype(np.int16) - want).max() <= 1


def test_whole_clips_are_made_once_and_again_only_when_what_they_are_made_with_changes(tmp_path, monkeypatch):
    import shutil

    for part in ("tape_twister/recordings.yml", "sw2_2026-12-20/devices.yml"):
        (tmp_path / "site/data" / part).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / "site/data" / part, tmp_path / "site/data" / part)
    matrix = tape.Matrix.load(tmp_path, DATA)
    used = [row.id for row in matrix.used]
    moments = [{"id": "spheres", "picture": 100, "crop": [0, 0, 8, 8]}]
    rendered: list[str] = []

    def plan(matrix, work, say=print):
        return {"reference": used[0], "first": 1, "frames": 300, "still": 100, "rate": "24000/1001", "seconds": 12.5,
                "moments": [dict(m) for m in moments], "clips": {key: {"start": 1, "like": 1.0, "aside": 0} for key in used}}

    def render_whole(clip, first, count, rate, video, stills, crf):
        rendered.append(video.stem)
        video.parent.mkdir(parents=True, exist_ok=True)
        video.write_bytes(b"a clip")
        for _, png, crop_png, _ in stills:
            png.write_bytes(b"a still")
            crop_png.write_bytes(b"a crop")

    monkeypatch.setattr(tape_media, "plan", plan)
    monkeypatch.setattr(tape_media, "render_whole", render_whole)
    monkeypatch.setattr(tape_media, "size_of", lambda path: (576, 436))
    quiet = lambda line: None
    tape_media.make(tmp_path, data=DATA, say=quiet)
    assert sorted(rendered) == sorted(used) and len(used) == 24          # the recording in both sets is made once
    record = json.loads((tmp_path / DATA / "media.json").read_text(encoding="utf-8"))
    assert record["kind"] == "whole" and (record["width"], record["height"]) == (576, 436)
    assert set(record["clips"][used[0]]["stills"]) == {"spheres"}
    assert (tmp_path / tape_media.MEDIA / "whole" / f"{used[0]}.spheres.crop.png").exists()
    rendered.clear()
    tape_media.make(tmp_path, data=DATA, say=quiet)
    assert rendered == []
    moments[0]["picture"] = 120                                          # a moment is moved: every clip's stills are behind
    tape_media.make(tmp_path, data=DATA, only=[used[2]], say=quiet)
    assert rendered == [used[2]]
    record = json.loads((tmp_path / DATA / "media.json").read_text(encoding="utf-8"))
    assert sorted(tape_media.stale(record, used)) == sorted(set(used) - {used[2]})


# ---- the pages -----------------------------------------------------------------------------------

from bs4 import BeautifulSoup

from sitegen import config, render, tapepages

VCRS, PROCESSORS = "tape-commercial-vcrs", "tape-commercial-processors"


@pytest.fixture(scope="module")
def tapes() -> tapepages.Tapes:
    return tapepages.Tapes.load(ROOT)


@pytest.fixture(scope="module")
def site():
    return config.load_site(ROOT)


def on(site, page: str) -> render.Context:
    return render.Context(page=site.pages[page], site=site, todos=[], assets=[])


def soup_of(html: str) -> BeautifulSoup:
    return BeautifulSoup(html, "html.parser")


def options(soup, side: str = "left") -> list[str]:
    return [o.get_text() for o in soup.select(f'select[data-side="{side}"] option')]


def test_each_page_is_given_its_own_comparison(tapes):
    assert tapes.of(VCRS).matrix.scene["set"] == "vcrs" and tapes.of(PROCESSORS).matrix.scene["set"] == "processors"
    for page in ("tape-edge", "tape-clipping"):
        assert tapes.of(page).kind == "edge" and tapes.of(page).matrix.row("srmv50tbc1-04")
    assert tapes.of(VCRS).kind == "whole"


def test_the_viewer_of_each_page_offers_that_pages_recordings_and_no_other(tapes, site):
    for page, count in ((VCRS, 12), (PROCESSORS, 13)):
        soup = soup_of(tapes.shortcodes()["tape-compare"]([], on(site, page)))
        used = [row.id for row in tapes.of(page).ordered()]
        assert len(used) == count
        scene = tapes.of(page).matrix.scene
        for side in ("left", "right"):
            assert [o["value"] for o in soup.select(f'select[data-side="{side}"] option')] == used
            video = soup.select_one(f'.compare-panel[data-side="{side}"] video')
            assert video.find("source")["src"].endswith(f"media/tape-whole/{scene[side]}.mp4")
            assert video["poster"].endswith(f"media/tape-whole/{scene[side]}.spheres.png")
            assert (video["width"], video["height"]) == ("576", "436") and video.has_attr("controls")
            assert video["aria-label"].startswith("The whole picture: ")


def test_the_home_tapes_viewer_is_as_it_was(tapes, site):
    soup = soup_of(tapes.shortcodes()["tape-compare"]([], on(site, "tape-edge")))
    assert len(options(soup)) == len(tapes.of("tape-edge").matrix.used) == 58
    assert soup.select_one("button[data-still]") and not soup.select("button[data-moment]")
    assert soup.select_one(".compare-panel video")["aria-label"].startswith("The left edge of the picture")
    assert soup.select_one(".compare-panel video source")["src"].split("/")[-2:][0] == "tape"


def test_the_decks_are_the_groups_and_each_decks_settings_are_its_options(tapes, site):
    soup = soup_of(tapes.shortcodes()["tape-compare"]([], on(site, VCRS)))
    groups = soup.select('select[data-side="left"] optgroup')
    assert [g["label"] for g in groups] == ["Panasonic AG-1980", "Panasonic AG-DS555", "JVC HR-S9600U",
                                            "Mitsubishi HS-HD2000U"]
    assert [o.get_text() for o in groups[0].find_all("option")] == [
        "TBC off", "TBC on", "TBC on, Picture control (sharpness): Min", "TBC on, Picture control (sharpness): Max"]
    assert "TBC on, noise reduction on" in options(soup)


def test_the_processors_are_named_without_the_capture_card_they_all_end_at(tapes, site):
    soup = soup_of(tapes.shortcodes()["tape-compare"]([], on(site, PROCESSORS)))
    assert [g["label"] for g in soup.select('select[data-side="left"] optgroup')] == ["Panasonic AG-DS555, TBC off"]
    names = options(soup)
    assert names[0] == "No processor"
    assert "AJA FS1 \u2192 SDI" in names and "Panasonic ES35V \u2192 component" in names
    assert "Harris X50, Analog TBC: On \u2192 SDI" in names
    assert not any("Blackmagic" in name for name in names) and len(set(names)) == len(names)


def test_the_whole_picture_viewer_has_three_views_the_moments_and_real_speed(tapes, site):
    pages = tapes.of(VCRS)
    soup = soup_of(tapes.shortcodes()["tape-compare"]([], on(site, VCRS)))
    assert [o["value"] for o in soup.select("select[data-view] option")] == ["side", "wipe", "flip"]
    wanted = {m["id"]: m["picture"] for m in pages.made["moments"]}
    assert [int(b["data-moment"]) for b in soup.select("button[data-moment]")] == list(wanted.values())
    assert not soup.select("button[data-still]")
    chosen = soup.select_one("select[data-speed] option[selected]")
    assert chosen["value"] == "1" and chosen.get_text() == "real speed"
    data = json.loads(soup.select_one("script.compare-data").string)
    assert data["kind"] == "whole" and data["frames"] == pages.made["frames"] and data["still"] == wanted["spheres"]
    assert data["fps"] == pytest.approx(23.976, abs=0.001)
    for clip in data["clips"]:
        assert clip["video"].endswith(f'{clip["id"]}.mp4') and len(clip["stills"]) == len(wanted) and clip["mb"] > 0


def test_one_moments_freeze_frames_are_the_same_part_of_every_recordings_picture(tapes, site):
    pages = tapes.of(PROCESSORS)
    soup = soup_of(tapes.shortcodes()["tape-stills"](["sign"], on(site, PROCESSORS)))
    figures = soup.select("figure.still")
    assert [f["data-id"] for f in figures] == [row.id for row in pages.ordered()]
    picture = next(m["picture"] for m in pages.made["moments"] if m["id"] == "sign")
    for figure in figures:
        img = figure.find("img")
        assert img["src"].endswith(f'media/tape-whole/{figure["data-id"]}.sign.crop.png')
        assert (img["width"], img["height"]) == ("192", "144") and "Lettering on a metal case" in img["alt"]
        assert figure.select_one("a.still-picture")["href"].endswith(f'{figure["data-id"]}.sign.png')
        assert [b["data-to"] for b in figure.select("button[data-to]")] == ["left", "right"]
        assert {b["data-at"] for b in figure.select("button[data-to]")} == {str(picture)}
    with pytest.raises(render.RenderError):
        tapes.shortcodes()["tape-stills"](["no-such-moment"], on(site, PROCESSORS))


def test_where_a_moments_freeze_frames_are_cut_from_is_shown_on_the_whole_picture(tapes, site):
    soup = soup_of(tapes.shortcodes()["tape-moment"](["face"], on(site, VCRS)))
    img = soup.select_one("figure.moment img")
    reference = tapes.of(VCRS).matrix.scene["reference"]
    assert img["src"].endswith(f"media/tape-whole/{reference}.face.png") and img["alt"]
    assert soup.select_one("figure.moment .moment-crop")["style"].count("%") == 4       # the part the freeze frames show
    assert "A face against a field" in soup.select_one("figcaption").get_text()


def test_every_file_a_commercial_page_shows_is_handed_to_the_build_and_exists(tapes, site):
    ctx = on(site, VCRS)
    tapes.shortcodes()["tape-compare"]([], ctx)
    tapes.shortcodes()["tape-stills"](["spheres"], ctx)
    handed = {where: src for src, where in tapes.media}
    for row in tapes.of(VCRS).matrix.used:
        for name in (f"{row.id}.mp4", f"{row.id}.spheres.png", f"{row.id}.spheres.crop.png"):
            assert f"media/tape-whole/{name}" in handed
    missing = [str(src) for src in handed.values() if not Path(src).exists()]
    if missing and not (ROOT / tape_media.MEDIA / "whole").exists():
        pytest.skip("the clips are not on this machine")
    assert missing == []
    assert set(tapes.folders()) == {"media/tape", "media/tape-whole"}


def test_the_table_of_recordings_gives_each_decks_settings_as_its_name_has_them(tapes, site):
    soup = soup_of(tapes.shortcodes()["tape-recordings"]([], on(site, VCRS)))
    rows = soup.select("tbody tr")
    assert len(rows) == 12
    heads = [th.get_text() for th in soup.select("thead th")]
    assert heads[:3] == ["Deck", "Deck's TBC", "Deck's noise reduction"] and "Recorded" not in heads
    text = [row.get_text(" ", strip=True) for row in rows]
    assert any("JVC HR-S9600U" in line and "Picture Control: Edit" in line and "Digital R3: Off" in line for line in text)
    assert any("Panasonic AG-1980" in line for line in text) and not any("not recorded" in line for line in text)
    assert all(row.select_one("span.dev[data-tip]") for row in rows)


def test_a_box_gives_a_decks_settings_and_a_word_of_the_name_that_is_not_explained(tapes, site):
    pages = tapes.of(VCRS)
    key, html = pages.tip(pages.matrix.row("jvctbc1-pcauto-r3on-direct-b2"), on(site, VCRS))
    text = soup_of(html).get_text(" ", strip=True)
    assert key == "rec-jvctbc1-pcauto-r3on-direct-b2"
    for words in ("JVC HR-S9600U", "TBC : On", "Picture Control : Auto", "Digital R3 : On", "S-Video to",
                  "Blackmagic Design DeckLink Studio 4K", '"b2"', "batch"):
        assert words.replace(" : ", ": ") in text.replace(" : ", ": "), words
    assert "not explained" not in text
    plain = soup_of(pages.tip(pages.matrix.row("mitsutbc0-direct"), on(site, VCRS))[1]).get_text(" ", strip=True)
    assert "b2" not in plain


def test_a_box_follows_the_signal_through_a_processor_to_the_card(tapes, site):
    pages = tapes.of(PROCESSORS)
    _, html = pages.tip(pages.matrix.row("ds555tbc0-leitch-x50-tbcon-sdi-01"), on(site, PROCESSORS))
    text = soup_of(html).get_text(" ", strip=True)
    order = [text.index(words) for words in ("Panasonic AG-DS555", "S-Video to", "Harris X50", "Analog TBC", "SDI to",
                                             "Blackmagic Design DeckLink Studio 4K")]
    assert order == sorted(order)
    link = soup_of(html).select_one(".tip-more a")
    assert link["href"] == "#settings-named-in-the-recordings"           # the page's own section, not the home tape's


def test_what_is_open_is_each_pages_own(tapes, site):
    # nothing is open about the commercial tape, so its pages have no list: an empty one stops the build
    for page in (VCRS, PROCESSORS):
        with pytest.raises(render.RenderError, match="nothing is open"):
            tapes.shortcodes()["tape-open"]([], on(site, page))
        assert "{{tape-open}}" not in (ROOT / site.pages[page].source).read_text(encoding="utf-8")
    assert tapes.open_items() == []                # every tape's together, for `build_site.py --todo`


def test_counts_and_facts_of_the_commercial_tape_are_looked_up(tapes, site):
    codes = tapes.shortcodes()
    assert codes["tape-count"](["used"], on(site, VCRS)) == "12"
    assert codes["tape-count"](["used", "words"], on(site, PROCESSORS)) == "thirteen"
    assert codes["tape-count"](["decks", "words"], on(site, VCRS)) == "four"
    assert codes["tape-count"](["moments", "words"], on(site, VCRS)) == "three"
    assert codes["tape-fact"](["size"], on(site, VCRS)) == "576 by 436"
    assert codes["tape-fact"](["crop-size"], on(site, VCRS)) == "192 by 144"
    assert codes["tape-fact"](["megabytes"], on(site, VCRS)).endswith(" MB")
    assert float(codes["tape-fact"](["shown-seconds"], on(site, VCRS))) == pytest.approx(tapes.of(VCRS).made["seconds"], abs=0.06)
    with pytest.raises(render.RenderError):
        codes["tape-fact"](["columns"], on(site, VCRS))               # a fact of the edge clips only
    assert codes["tape-count"](["used"], on(site, "tape-edge")) == "58"


def test_the_copy_of_a_recording_is_said_to_be_left_out_on_the_page_of_its_folder(tapes, site):
    table = soup_of(tapes.shortcodes()["tape-left-out"]([], on(site, PROCESSORS)))
    assert len(table.select("tbody tr")) == 1 and "identical" in table.get_text()
    assert codes_count(tapes, site, VCRS, "left-out") == "0"


def codes_count(tapes, site, page: str, what: str) -> str:
    return tapes.shortcodes()["tape-count"]([what], on(site, page))


def test_a_clip_behind_the_matrix_stops_the_page(tapes, site):
    pages = tapes.of(VCRS)
    kept = json.loads(json.dumps(pages.made))
    try:
        pages.made["clips"]["mitsutbc0-direct"]["made"]["frames"] += 1
        with pytest.raises(render.RenderError, match="tape_media.py --tape twister"):
            tapes.shortcodes()["tape-compare"]([], on(site, VCRS))
    finally:
        pages.made.clear()
        pages.made.update(kept)


# ---- the viewer's script and the pages' words ------------------------------------------------------

def test_the_viewers_script_takes_its_words_from_the_page_and_knows_the_three_views():
    script = (ROOT / "site/static/compare.js").read_text(encoding="utf-8")
    assert "The left edge of the picture" not in script          # what a clip is called is the page's to say
    for needed in ("data.what", "data-moment", "data-view", "data-wipe", "data-flip", "data-at", '"wipe"', '"flip"'):
        assert needed in script, needed


def test_each_commercial_page_says_what_its_clips_can_and_cannot_show(site):
    for page in (VCRS, PROCESSORS):
        text = (ROOT / site.pages[page].source).read_text(encoding="utf-8")
        low = text.lower()
        assert "compress" in low and "inverse telecine" in low and "crop" in low      # what was done to the pictures
        assert "## Limitations" in text and "## Details not yet confirmed" not in text      # nothing is open
        assert "no two playbacks" in low                         # the owner's caution
        assert "TO-COME" not in text                             # nothing left to be filled in
        for moment in ("spheres", "face", "sign"):
            assert f"{{{{tape-moment {moment}}}}}" in text and f"{{{{tape-stills {moment}}}}}" in text


def test_every_setting_a_decks_name_gives_is_explained_from_its_manual_or_said_to_be_unexplained(site, matrix):
    text = (ROOT / site.pages[VCRS].source).read_text(encoding="utf-8")
    section = text[text.index("### Settings named in the recordings"):text.index("## Preparation of the clips")]
    for deck, stated in matrix.decks.items():
        for name in (stated.get("settings") or {}).values():
            assert f"**{name}" in section or f"{name}," in section or f"{name} " in section, f"{deck}: {name}"
    for key in ("jvc-hr-s9600u-manual", "mitsubishi-hs-hd2000u-manual"):
        assert f"[@{key} p." in section
    for deck in ("AG-1980", "AG-DS555", "HR-S9600U", "HS-HD2000U"):
        assert deck in section, deck


def test_the_panasonic_decks_settings_are_quoted_from_their_own_instructions(site, matrix):
    text = (ROOT / site.pages[VCRS].source).read_text(encoding="utf-8")
    section = text[text.index("### Settings named in the recordings"):text.index("## Preparation of the clips")]
    for key in ("panasonic-ag-1980-manual", "panasonic-ag-ds555-service-manual"):
        assert f"[@{key} p." in section, key
    # the AG-DS555's noise reducer works only with its corrector on, by its manual: both pages say so
    assert "functions only when the TBC switch is ON" in " ".join(section.split())      # however the lines fall
    other = " ".join((ROOT / site.pages[PROCESSORS].source).read_text(encoding="utf-8").split())
    assert "functions only when the TBC switch is ON" in other and "[@panasonic-ag-ds555-service-manual p." in other
    # the control's name is the manual's, with the word of the file name beside it
    assert matrix.decks["ag1980"]["settings"] == {"sharp": "Picture control (sharpness)"}


def test_a_box_says_what_the_decks_manual_adds_to_a_setting(tapes, site, matrix):
    """On the JVC and the Mitsubishi one control works the corrector and the noise reduction: the words
    "TBC: On" alone would hide that, so the box of each of their recordings says it."""
    pages = tapes.of(VCRS)
    ctx = on(site, VCRS)
    for deck, word in (("jvc", "Digital TBC/NR"), ("mitsu", "DNR + TBC")):
        rows = [row for row in pages.matrix.used if row.deck == deck]
        assert rows
        for row in rows:
            text = soup_of(pages.tip(row, ctx)[1]).get_text(" ", strip=True)
            assert word in text and "noise reduction" in text, row.id
            assert "The owner confirms" in text and 'If "TBC"' not in text, row.id        # 2026-12-25
    panasonic = next(row for row in pages.matrix.used if row.id == "ag1980tbc1-direct")
    assert "noise reduction" not in soup_of(pages.tip(panasonic, ctx)[1]).get_text(" ", strip=True)
    assert matrix.deck_note("ag1980") == ""


def test_the_processors_page_gives_the_owners_settings_and_no_effect_of_them():
    """The owner gave two settings. What they did to the picture was not measured."""
    page = " ".join((ROOT / "blogs/tape_comparison/commercial_processors.md").read_text().split())
    assert "was correcting the tape's timing" not in page and "was not using its corrector" not in page
    assert "Sync Mode TBC and TBC Mode Normal" in page
    assert "Nothing else about how a device was set is recorded" not in page
    assert "the owner's rule" in page


def test_the_pages_name_the_tape_as_its_owner_describes_it(site):
    """The owner, 2026-12-25: the film may be named, with what the tape's box says."""
    decks = " ".join((ROOT / site.pages[VCRS].source).read_text(encoding="utf-8").split())
    for words in ('"Twister"', "Warner Bros.", "20100", "THX Digitally Mastered"):
        assert words in decks, words
    assert "has not been recorded" not in decks and "If the mark" not in decks
    assert "The owner confirms" in decks
    for page in (VCRS, PROCESSORS):
        text = " ".join((ROOT / site.pages[page].source).read_text(encoding="utf-8").split())
        assert "belongs to its owners" in text, page            # whose pictures these are, and why they are here
    import yaml
    assert "Twister" in yaml.safe_load((ROOT / "site/site.yml").read_text(encoding="utf-8"))["license"]
