"""The comparison on a real tape: reading a recording's file name, and the matrix that switches recordings in and out.

A file name is `hstab <deck and its settings> <the processors, in signal order> <take>_VIEW_NOIVTC.mov`
("htsab" is the same word, mistyped). The rules are the owner's, of 2026-12-24
(`site/prompt_2026-12-24_tbc_comparison.txt`).
"""

from __future__ import annotations

import copy
import json
import re
from pathlib import Path

import pytest

from sitegen import tape

ROOT = Path(__file__).resolve().parents[1]


def read(name: str) -> tape.Parsed:
    return tape.parse_name(name)


# ---- the deck ------------------------------------------------------------------------------

def test_the_deck_and_its_own_corrector_are_read_from_the_first_word():
    got = read("htsab ag1980tbc0 aja 04_VIEW_NOIVTC.mov")
    assert (got.deck, got.deck_tbc, got.deck_nr) == ("ag1980", "off", "")
    got = read("htsab ds555tbc1 direct 04_VIEW_NOIVTC.mov")
    assert (got.deck, got.deck_tbc, got.deck_nr) == ("ds555", "on", "")
    assert read("htsab srmv50tbc0 fora 04_VIEW_NOIVTC.mov").deck == "srmv50"


def test_noise_reduction_is_read_with_or_without_a_word_on_the_corrector():
    got = read("htsab ds555tbc1nr1 dpsnormal 04_VIEW_NOIVTC.mov")
    assert (got.deck_tbc, got.deck_nr) == ("on", "on")
    # with nothing said of the corrector, it was on (the owner's rule)
    assert (read("hstab ds555nr0 direct 04_VIEW_NOIVTC.mov").deck_tbc, read("hstab ds555nr0 direct 04_VIEW_NOIVTC.mov").deck_nr) == ("on", "off")
    assert (read("hstab ds555dnr1 direct 04_VIEW_NOIVTC.mov").deck_tbc, read("hstab ds555dnr1 direct 04_VIEW_NOIVTC.mov").deck_nr) == ("on", "on")
    assert read("hstab ds555tbc0dnr0 direct 04_VIEW_NOIVTC.mov").deck_nr == "off"


def test_corrector_off_with_noise_reduction_on_is_refused():
    with pytest.raises(tape.NameError_, match="tbc0"):
        read("hstab ds555tbc0dnr1 direct 04_VIEW_NOIVTC.mov")


def test_a_name_with_no_deck_it_knows_is_refused():
    with pytest.raises(tape.NameError_, match="betacam"):
        read("hstab betacamtbc1 direct 04_VIEW_NOIVTC.mov")


# ---- the path ------------------------------------------------------------------------------

def test_direct_is_the_capture_card_on_its_s_video_input():
    got = read("htsab ag1980tbc1 direct 04.01_VIEW_NOIVTC.mov")
    assert got.path == ["card"] and got.take == "04.01"


def test_no_processor_named_is_kept_as_nothing_named():
    assert read("htsab srmv50tbc1 04_VIEW_NOIVTC.mov").path == []


def test_one_processor_and_its_setting():
    assert read("htsab ag1980tbc0 dpstbc1 04.04_VIEW_NOIVTC.mov").path == ["dps470 tbc=on"]
    # the owner, 2026-12-24: "dpsnormal" and "dpsextreme" are the unit's sync mode at TBC, with that TBC mode
    assert read("htsab ds555tbc0 dpsextreme 04_VIEW_NOIVTC.mov").path == ["dps470 syncmode=tbc tbcmode=extreme"]
    assert read("htsab ds555tbc1nr1 dpsnormal 04_VIEW_NOIVTC.mov").path == ["dps470 syncmode=tbc tbcmode=normal"]
    assert read("htsab ag1980tbc1 dvstc100setup0 04_VIEW_NOIVTC.mov").path == ["stc100 setup=0"]
    assert read("htsab ag1980tbc1 dvtbc1 04_VIEW_NOIVTC.mov").path == ["se900 tbc=on"]
    assert read("htsab ag1980tbc0 machhd 04_VIEW_NOIVTC.mov").path == ["machhd"]
    # the owner: TUNED and FINETUNE_A are labels for groups of settings, shown as one flag, "enhanced"
    assert read("htsab ds555tbc1 leitchtbc0TUNED 04_VIEW_NOIVTC.mov").path == ["leitch tbc=off enhanced"]
    assert read("htsab ds555tbc0 swFINETUNE_A 04_VIEW_NOIVTC.mov").path == ["sw enhanced"]


def test_processors_in_a_row_are_a_chain_in_signal_order_with_the_connection_between_them():
    assert read("htsab ag1980tbc0 fora aja 04_VIEW_NOIVTC.mov").path == ["fa9100", "fs1"]
    assert read("htsab ag1980tbc0 fora component leitch tbc1 04_VIEW_NOIVTC.mov").path == \
        ["fa9100", "component", "leitch tbc=on"]
    assert read("htsab ag1980tbc0 sw composite leitchtbc0 04_VIEW_NOIVTC.mov").path == \
        ["sw", "composite", "leitch tbc=off"]


def test_the_lg_unit_hands_the_next_processor_component_as_the_es35v_does():
    """The owner, 2026-12-24: S-Video into it, and its component output on, unless a name says otherwise."""
    assert read("htsab ds555tbc0 lg leitchtbc0 04_VIEW_NOIVTC.mov").path == ["lg", "component", "leitch tbc=off"]
    assert read("htsab ds555tbc0 lg composite leitchtbc0 04_VIEW_NOIVTC.mov").path == ["lg", "composite", "leitch tbc=off"]


def test_the_es35v_before_another_processor_hands_it_component():
    """The owner's rule: S-Video into the ES35V, and its component output on to the next processor."""
    assert read("htsab ds555tbc0 ES35 leitchtbc1TUNED 04_VIEW_NOIVTC.mov").path == \
        ["es35v", "component", "leitch tbc=on enhanced"]
    assert read("htsab ds555tbc1nr1 ES35V sw FINETUNE_A 04.01_VIEW_NOIVTC.mov").path == \
        ["es35v", "component", "sw enhanced"]
    assert read("htsab ds555tbc0 ES35V  swFINETUNE_A 04.02_VIEW_NOIVTC.mov").path == \
        ["es35v", "component", "sw enhanced"]
    assert read("htsab ag1980tbc1 es35v 04_VIEW_NOIVTC.mov").path == ["es35v"]
    assert read("htsab ds555tbc0 ES35V component 04_VIEW_NOIVTC.mov").path == ["es35v", "component"]
    assert read("htsab ds555tbc1nr1 es35v component direct 04_VIEW_NOIVTC.mov").path == ["es35v", "component", "card"]


def test_a_second_deck_in_the_path_is_a_deck_used_as_a_processor():
    assert read("htsab ag1980tbc1 ds555tbc1 direct 04_VIEW_NOIVTC.mov").path == ["ds555 tbc=on", "card"]


def test_the_later_names_carry_the_label_and_marks_of_the_chart_recordings():
    got = read("hstab ds555tbc0 Leitch-X75-A3d_tbcOn 04_VIEW_NOIVTC.mov")
    assert (got.deck, got.deck_tbc, got.path) == ("ds555", "off", ["x75a3d tbc=on"])
    assert read("hstab ds555tbc0 Leitch-X50_tbcOff 04_VIEW_NOIVTC.mov").path == ["x50 tbc=off"]
    assert read("hstab ds555tbc0 machhd_syncOn_combOn_accOn 04_VIEW_NOIVTC.mov").path == ["machhd sync=on comb=on acc=on"]


def test_where_a_name_is_silent_the_owners_rule_says_how_the_capture_card_was_reached():
    """The owner, 2026-12-24: by SDI from any processor unless the name says component; the Panasonic ES35V
    and the DataVideo STC-100 have no SDI output, so by component from them. What the name itself says
    (`path`) is kept apart from what the rule adds (`reach`)."""
    got = read("htsab ag1980tbc0 fora aja 04_VIEW_NOIVTC.mov")
    assert got.path == ["fa9100", "fs1"] and got.reach == ["sdi", "card"]
    assert read("htsab ag1980tbc0 dpstbc1 04.04_VIEW_NOIVTC.mov").reach == ["sdi", "card"]
    # the owner, 2026-12-25: the Sony has analog outputs only, so it was component video into the card
    assert read("htsab ag1980tbc0 sonyframestore 04_VIEW_NOIVTC.mov").reach == ["component", "card"]
    assert read("hstab ds555tbc0 Leitch-X50_tbcOff 04_VIEW_NOIVTC.mov").reach == ["sdi", "card"]
    assert read("htsab ag1980tbc1 es35v 04_VIEW_NOIVTC.mov").reach == ["component", "card"]
    assert read("htsab ag1980tbc1 dvstc100setup0 04_VIEW_NOIVTC.mov").reach == ["component", "card"]
    assert read("htsab ds555tbc0 ES35V component 04_VIEW_NOIVTC.mov").reach == ["card"]      # the name gives the connection
    assert read("htsab ds555tbc1nr1 es35v component direct 04_VIEW_NOIVTC.mov").reach == []  # the name gives it all
    assert read("htsab ag1980tbc1 direct 04.01_VIEW_NOIVTC.mov").reach == []
    assert read("htsab ag1980tbc1 ds555tbc1 direct 04_VIEW_NOIVTC.mov").reach == []
    assert read("htsab srmv50tbc1 04_VIEW_NOIVTC.mov").reach == []       # no processor is named: nothing is assumed
    # the owner's rule is about processors: nothing is assumed of a deck that is the last thing a name gives
    assert read("htsab ag1980tbc1 ds555tbc1 04_VIEW_NOIVTC.mov").reach == []


def test_a_word_it_does_not_know_is_refused_by_name():
    with pytest.raises(tape.NameError_, match="frobnicator"):
        read("htsab ag1980tbc0 frobnicator 04_VIEW_NOIVTC.mov")


def test_an_id_is_made_from_the_name_and_holds_nothing_but_plain_letters():
    assert read("htsab ds555tbc0 ES35V  swFINETUNE_A 04.02_VIEW_NOIVTC.mov").id == "ds555tbc0-es35v-swfinetune-a-04-02"
    assert read("hstab ds555tbc0 Leitch-X75-A3d_tbcOn 04_VIEW_NOIVTC.mov").id == "ds555tbc0-leitch-x75-a3d-tbcon-04"


# ---- the matrix ----------------------------------------------------------------------------

@pytest.fixture(scope="module")
def matrix() -> tape.Matrix:
    return tape.Matrix.load(ROOT)


def test_every_recording_has_one_row_and_a_row_says_whether_it_is_used(matrix):
    assert len(matrix.rows) == 75
    assert len({row.id for row in matrix.rows}) == 75
    assert all(row.use in (True, False) for row in matrix.rows)
    assert all(row.why for row in matrix.rows if not row.use)             # a row switched off says why


def test_the_words_of_a_name_found_by_a_pattern_are_read_from_the_folder(tmp_path, matrix):
    """So that a check can look for them without any file of the repo holding them."""
    raw = copy.deepcopy(matrix.raw)
    raw["scene"]["folder"] = str(tmp_path)
    assert tape.Matrix(raw, matrix.models).private_words() == []             # nothing there: nothing to look for
    (tmp_path / ("htsab QRS2031_5550001 Somebodys 60th At Lakeside 1991 June 1996 04" + tape.SUFFIX)).write_bytes(b"")
    (tmp_path / ("htsab ag1980tbc1 direct 04.01" + tape.SUFFIX)).write_bytes(b"")
    words = tape.Matrix(raw, matrix.models).private_words()
    assert words == ["QRS2031", "5550001", "Somebodys", "60th", "Lakeside"]   # no month, no year, no short word
    raw["scene"]["folder"] = str(tmp_path / "not-there")
    assert tape.Matrix(raw, matrix.models).private_words() == []


def _moved(tmp_path, matrix, rows):
    """The matrix with an empty folder of recordings, and a record that says where they went."""
    raw = copy.deepcopy(matrix.raw)
    raw["scene"]["folder"], raw["scene"]["moved"] = str(tmp_path / "old"), str(tmp_path / "history.csv")
    lines = ["action,original_path,new_path"] + [f"{act},{tmp_path}/old/{old}{tape.SUFFIX},{tmp_path}/new/{new}" for act, old, new in rows]
    (tmp_path / "history.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return tape.Matrix(raw, matrix.models)


def test_a_recording_that_was_moved_is_found_by_the_record_of_the_moves(tmp_path, matrix):
    """The owner's recordings were renamed on 2026-12-25. The rules still read the names they were made under."""
    row = matrix.row("ag1980tbc1-direct-04-01")
    after = _moved(tmp_path, matrix, [("moved", row.file, "one.mov"), ("deleted duplicate", "htsab ag1980tbc0 aja 04", "two.mov")])
    assert after.file_of(after.row(row.id)) == tmp_path / "new" / "one.mov"
    assert after.file_of(after.row("ag1980tbc0-aja-04")) == tmp_path / "new" / "two.mov"      # the copy that was kept
    assert after.file_of(after.row("ag1980tbc1-fora-04")) == tmp_path / "old" / ("htsab ag1980tbc1 fora 04" + tape.SUFFIX)


def test_the_words_of_the_private_name_are_still_known_once_the_file_is_renamed(tmp_path, matrix):
    after = _moved(tmp_path, matrix, [("moved", "htsab QRS2031_5550001 Somebodys 60th At Lakeside 1991 June 1996 04", "plain.mov")])
    assert after.private_words() == ["QRS2031", "5550001", "Somebodys", "60th", "Lakeside"]
    private = next(row for row in after.rows if row.pattern)
    assert after.found(private) == [tmp_path / "new" / "plain.mov"]


def test_a_publish_stops_when_the_private_name_cannot_be_read(tmp_path, matrix):
    """With no name to read, the check for its words would find nothing and pass."""
    raw = copy.deepcopy(matrix.raw)
    raw["scene"]["folder"], raw["scene"]["moved"] = str(tmp_path / "gone"), str(tmp_path / "gone.csv")
    assert tape.Matrix(raw, matrix.models).unreadable() == ["one-more-file"]
    after = _moved(tmp_path, matrix, [("moved", "htsab QRS2031_5550001 Somebodys 60th At Lakeside 1991 June 1996 04", "plain.mov")])
    assert after.unreadable() == []
    assert tape.Matrix.load(ROOT, Path("site/data/tape_twister")).unreadable() == []        # no private name there


WRITTEN = ["tools/source_names.py", "tests/test_source_names.py", "site/data/tape_clip04/recordings.yml", "site/data/tape_clip04/media.json",
           "site/data/tape_clip04/clipping.json", "blogs/tape_comparison/left_edge.md",
           "blogs/tape_comparison/clipping.md", "tests/test_site_tape.py", "tests/test_site_tape_media.py",
           "tests/test_site_tape_pages.py", "tools/sitegen/tape.py", "tools/sitegen/tape_media.py",
           "tools/sitegen/tapepages.py", "tools/tape_media.py", "site/master_plan.md", "CLAUDE.md", "README.md",
           "tests/test_site_home_clipping.py", "site/prompt_2026-12-25_home_clipping.txt",
           "site/prompt_2026-12-25_answers_4.txt", "site/prompt_2026-12-25_answers_5.txt",
           "site/prompt_2026-12-25_answers_6.txt", "site/prompt_2026-12-25_answers_7.txt",
           "site/prompt_2026-12-25_file_names.txt"]


def test_nothing_written_here_holds_a_word_of_the_tapes_title(matrix):
    """One file's name holds the tape's title, a family's name. The matrix finds that file by the shape of
    its name, and no file of the repo that has to do with the tape holds any word of it."""
    private = [row for row in matrix.rows if row.pattern]
    assert len(private) == 1 and not private[0].use
    words = matrix.private_words()
    if not words:
        pytest.skip("the recordings' folder is not here, so the name cannot be read")
    assert len(words) >= 3
    for name in WRITTEN:
        text = (ROOT / name).read_text(encoding="utf-8").lower()
        held = [i for i, word in enumerate(words) if re.search(rf"(?<![a-z0-9]){re.escape(word.lower())}(?![a-z0-9])", text)]
        assert held == [], f"{name} holds word {held} of the name"        # by position: the word is not printed


def test_a_file_found_by_a_pattern_cannot_be_switched_on(matrix):
    """Nothing is read from such a file's name, so there is nothing to show of it."""
    raw = copy.deepcopy(matrix.raw)
    for entry in raw["recordings"]:
        if entry.get("pattern"):
            entry["use"] = True
    with pytest.raises(tape.MatrixError, match="found by a pattern"):
        tape.Matrix(raw, matrix.models)


def test_a_take_left_out_as_a_repeat_has_a_take_that_is_shown(matrix):
    shown = {(row.deck, row.deck_tbc, row.deck_nr, tuple(row.path)) for row in matrix.used}
    repeats = [row for row in matrix.rows if not row.use and "repeat take" in row.why]
    assert len(repeats) >= 5
    for row in repeats:
        assert (row.deck, row.deck_tbc, row.deck_nr, tuple(row.path)) in shown, row.id
        assert "above" not in row.why                # the page lists them without the rows between


def test_a_row_agrees_with_its_file_name_unless_it_says_it_was_corrected(matrix):
    for row in matrix.rows:
        if row.pattern or row.corrected:
            continue
        got = tape.parse_name(row.file)
        assert (row.deck, row.deck_tbc, row.deck_nr, row.path, row.take) == \
            (got.deck, got.deck_tbc, got.deck_nr, got.path, got.take), row.file


def test_the_decks_noise_reduction_is_filled_in_where_the_original_captures_name_has_it(matrix):
    """The names of the original captures have `nr0`, `dnr0` or `nd0` where the prepared copies' names leave the
    deck's noise reduction out. By the owner's word of 2026-12-25 all three mean it was off."""
    captures = json.loads((ROOT / tape.DATA / "clipping.json").read_text(encoding="utf-8"))["captures"]["clips"]
    said = {clip["recording"]: clip["nr"] for clip in captures if clip["nr"]}
    assert {matrix.row(name).deck_nr for name in said} == {"on", "off"}
    for name, nr in said.items():
        assert matrix.row(name).deck_nr == nr, name
    filled = [row for row in matrix.used if row.corrected and row.deck_nr == "off"]
    assert len(filled) == 15
    for row in filled:
        got = tape.parse_name(row.file)
        assert got.deck_nr == "" and (row.deck, row.deck_tbc) == (got.deck, got.deck_tbc)
        assert row.path == got.path or "svideo" in row.path          # the original's name gives the cable too
        assert "original capture" in row.note


def test_every_device_and_setting_in_a_path_is_spelled_out(matrix):
    for row in matrix.rows:
        for step in row.steps:
            if step.kind == "device":
                assert step.key in matrix.devices, (row.file, step.key)
                for name in step.settings:
                    own = matrix.devices[step.key].get("settings") or {}
                    assert name in matrix.settings or name in own, (row.file, name)
        assert row.deck in matrix.decks or row.pattern


def test_a_label_names_the_deck_its_settings_and_each_processor_by_maker_and_model(matrix):
    row = matrix.row("ds555tbc1nr1-dpsnormal-04")
    assert matrix.deck_label(row) == "Panasonic AG-DS555, TBC on, noise reduction on"
    assert matrix.path_label(row) == "DPS 470, Sync Mode: TBC, TBC Mode: Normal"      # the manual's names
    assert matrix.path_label(matrix.row("ag1980tbc0-dpstbc1-04-04")) == "DPS 470, TBC: On"
    row = matrix.row("ag1980tbc1-direct-04-01")
    assert matrix.deck_label(row) == "Panasonic AG-1980, TBC on"
    assert matrix.path_label(row) == "Blackmagic Design DeckLink Studio 4K, S-Video input"
    row = matrix.row("ds555tbc0-leitch-x75-a3d-tbcon-04")
    assert matrix.path_label(row) == "Harris X75-A3D, TBC Mode: On"
    row = matrix.row("ag1980tbc0-fora-component-leitch-tbc1-04")
    assert matrix.path_label(row).startswith("For.A FA-9100 \u2192 component \u2192 ")


def test_a_recordings_words_can_end_with_how_the_card_was_reached(matrix):
    arrow = "\u2192"
    row = matrix.row("ag1980tbc1-fora-04")
    assert matrix.path_label(row) == "For.A FA-9100"                                       # as the name has it
    assert matrix.shown_label(row) == f"For.A FA-9100 {arrow} SDI"                         # for a list, a band
    assert matrix.whole_label(row) == f"For.A FA-9100 {arrow} SDI {arrow} Blackmagic Design DeckLink Studio 4K"
    assert row.path == ["fa9100"] and row.reach == ["sdi", "card"]
    assert [step.key for step in row.whole] == ["fa9100", "sdi", "card"]
    assert matrix.shown_label(matrix.row("ag1980tbc1-es35v-04")) == f"Panasonic ES35V {arrow} S-Video"
    assert matrix.whole_label(matrix.row("ds555tbc0-es35v-component-04")) == \
        f"Panasonic ES35V {arrow} component {arrow} Blackmagic Design DeckLink Studio 4K"
    direct = matrix.row("ag1980tbc1-direct-04-01")
    assert matrix.shown_label(direct) == matrix.whole_label(direct) == "Blackmagic Design DeckLink Studio 4K, S-Video input"
    # the one name with a deck and nothing after it: the owner says it went straight to the card (2026-12-25)
    bare = matrix.row("srmv50tbc1-04")
    assert bare.corrected and bare.path == ["card"] and "owner" in bare.note
    assert matrix.shown_label(bare) == matrix.shown_label(direct)
    assert matrix.label(matrix.row("ag1980tbc1-aja-04-01")) == \
        f"Panasonic AG-1980, TBC on {arrow} AJA FS1 {arrow} SDI {arrow} Blackmagic Design DeckLink Studio 4K"


def test_a_connection_that_an_originals_name_gives_is_taken_as_it_stands(matrix):
    """The owner, 2026-12-25: for a unit with a component output, trust the connection a name gives, and take
    component where it gives none. The names of four original captures have S-Video out of the ES35V."""
    es35v = [row for row in matrix.used if row.path[0] == "es35v"]
    by_svideo = {row.id for row in es35v if row.path[1:2] == ["svideo"]}
    assert by_svideo == {"ag1980tbc0-es35v-04", "ag1980tbc1-es35v-04", "ds555tbc0-es35v-swfinetune-a-04-02",
                         "ds555tbc1nr1-es35v-sw-finetune-a-04-01"}
    assert all("original capture" in matrix.row(name).note and "S-Video" in matrix.row(name).note for name in by_svideo)
    assert all(row.whole[1].key == "component" for row in es35v if row.id not in by_svideo)
    assert matrix.whole_label(matrix.row("ds555tbc1nr1-es35v-sw-finetune-a-04-01")).startswith(
        "Panasonic ES35V \u2192 S-Video \u2192 Snell & Wilcox MACH I M.Sc, Enhancements Enabled \u2192 SDI")


def test_recordings_with_a_cable_nobody_knows_are_set_aside(matrix):
    """The owner, 2026-12-25, of the cable from the For.A to the AJA: "Unknown, temporarily exclude these"."""
    aside = [matrix.row(name) for name in ("ag1980tbc0-fora-aja-04", "ag1980tbc1-fora-aja-04")]
    assert all(not row.use and "not known" in row.why and "for now" in row.why for row in aside)


def test_what_a_name_does_not_say_of_a_setting_is_the_owners_rule_where_there_is_one(matrix):
    """The owner, 2026-12-24: a DPS 470 with no mode named was at Sync Mode TBC and TBC Mode Normal."""
    assert matrix.unsaid(matrix.row("ag1980tbc0-dpstbc1-04-04").steps[0]) == ["Sync Mode: TBC", "TBC Mode: Normal"]
    assert matrix.unsaid(matrix.row("ds555tbc0-dpsextreme-04").steps[0]) == []
    assert matrix.unsaid(matrix.row("ag1980tbc1-leitchtbc1-04-01").steps[0]) == []       # the name says
    assert matrix.unsaid(matrix.row("ag1980tbc1-aja-04-01").steps[0]) == []
    # a name that says the unit's corrector was off is not given the modes of a unit that is correcting
    assert matrix.unsaid(tape.Step("device", "dps470", {"tbc": "off"})) == []
    assert matrix.unsaid(tape.Step("device", "dps470", {})) == ["Sync Mode: TBC", "TBC Mode: Normal"]


def test_the_sony_unit_and_the_file_from_a_video_company_are_as_the_owner_described_them(matrix):
    assert matrix.path_label(matrix.row("ag1980tbc0-sonyframestore-04")) == "Sony Frame Memory Unit MPU-F100A"
    other = matrix.row("one-more-file")
    assert not other.use and "video company" in other.why and "not known" in other.why


def test_the_devices_their_owner_has_now_named_are_shown_by_maker_and_model(matrix):
    """The owner's answers of 2026-12-24."""
    assert matrix.path_label(matrix.row("ag1980tbc0-sw-04")) == "Snell & Wilcox MACH I M.Sc"
    assert matrix.path_label(matrix.row("ds555tbc0-lg-leitchtbc0-04")) == \
        "LG RC199H \u2192 component \u2192 Leitch X75-PQM, TBC Mode: Off"
    assert matrix.path_label(matrix.row("ag1980tbc1-leitchtbc1-04-01")) == "Leitch X75-PQM, TBC Mode: On"
    assert not any("to be confirmed" in matrix.label(row) for row in matrix.rows if not row.pattern)


def test_tuned_and_finetune_are_shown_as_enhancements_enabled_with_the_owners_account_of_them(matrix):
    assert matrix.path_label(matrix.row("ds555tbc1-leitchtbc0tuned-04")) == \
        "Leitch X75-PQM, TBC Mode: Off, Enhancements Enabled"
    assert matrix.path_label(matrix.row("ds555tbc0-swfinetune-a-04")) == "Snell & Wilcox MACH I M.Sc, Enhancements Enabled"
    said = matrix.says("enhanced")
    assert "catch-all" in said and "sharpen" in said and "owner" in said
    assert matrix.says("tbc") == ""


def test_the_mach_hds_sync_is_the_manuals_sync_mode(matrix):
    assert matrix.path_label(matrix.row("ds555tbc0-machhd-syncon-combon-accon-04")) == \
        "Snell & Wilcox MACH HD, Sync Mode: On, Comb filter: On, Analog ACC: On"


def test_the_recordings_made_later_start_ten_seconds_in(matrix):
    assert matrix.row("ds555tbc0-leitch-x50-tbcoff-04").start_s == 10
    assert matrix.row("ag1980tbc1-direct-04-01").start_s == 0


def test_nothing_is_left_open_about_the_home_tape(matrix):
    """The owner's answers of 2026-12-24 and 2026-12-25, and the last eleven original captures, found that day."""
    assert matrix.open_items() == []


def test_the_unit_marked_bmasdi_is_the_blackmagic_mini_converter(matrix):
    """The owner, 2026-12-25: from the AG-1980 with its corrector on, to a Blackmagic Mini Converter Analog to
    SDI, and from there by SDI to the capture card. The recording is shown."""
    row = matrix.row("ag1980tbc1-bmasdi-04")
    assert row.use and row.deck == "ag1980" and row.deck_tbc == "on"
    assert matrix.device_name("bmasdi") == "Blackmagic Design Mini Converter Analog to SDI"
    assert [step.key for step in row.whole] == ["bmasdi", "sdi", "card"]


def test_the_owners_answers_of_the_third_round_about_the_home_tape(matrix):
    """2026-12-25: the two readings this site had made are the owner's own."""
    for key in ("es35v", "stc100"):
        assert "component output" in matrix.device_note(key) and "owner" in matrix.device_note(key)
