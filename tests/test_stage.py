"""The assembled stage: every panel is a view of the one model clock, and they must agree."""

import numpy as np
import pytest
from manim import Square, Text

from avlib import layout, ntsc, overlay, qa, style
from avlib.raster import LineLoop, MiniRaster
from avlib.stage import ALL_PANELS, Stage

SIZES = (5, 9, 13)


@pytest.fixture(params=SIZES)
def stage(request):
    return Stage(MiniRaster(request.param))


def xy(mobject):
    return mobject.get_center()[:2]


def anchors(curve):
    """The corner points of a drawn curve, as an (n, 3) array (empty if nothing is drawn)."""
    return np.array(curve.get_anchors(), dtype=float).reshape(-1, 3)


# ------------------------------------------------------------------ layout

def test_layout_lint_is_clean(stage):
    assert qa.lint(stage.lint_items()) == []


def test_layout_lint_is_clean_with_many_rows():
    big = Stage(MiniRaster(21))
    assert qa.lint(big.lint_items()) == []
    assert 0 < len(big.table.row_labels) < big.model.rows          # numbers are thinned out, not shrunk
    assert all(t.font_size >= style.MIN_FONT - 1e-6 for t in big.table.row_labels.values())


def test_every_panel_can_be_left_out():
    for keep in (("crt",), ("crt", "signal"), ("crt", "h_gauge", "h_history", "signal")):
        partial = Stage(LineLoop(rows=8, row=3), panels=keep)
        assert qa.lint(partial.lint_items()) == []
        for name in ALL_PANELS:
            assert (getattr(partial, name) is not None) == (name in keep)
        partial.seek(0.6)                                           # and it still runs


def test_unknown_panel_is_rejected():
    with pytest.raises(ValueError):
        Stage(MiniRaster(9), panels=("crt", "oscilloscope"))


# ------------------------------------------------------------- lint itself

def lint_one(mobject, kind="text", panel=None, extra=()):
    return qa.lint([qa.LintItem("thing", mobject, kind, panel), *extra])


def test_lint_reports_small_text():
    tiny = Text("tiny", font=style.FONT, font_size=14)
    assert any("small" in problem for problem in lint_one(tiny))
    shrunk = style.label("shrunk").scale(0.5)                      # made at a legal size, then scaled down
    assert any("small" in problem for problem in lint_one(shrunk))
    assert lint_one(style.label("fine")) == []


def test_lint_reports_text_outside_the_safe_frame():
    assert any("safe" in problem for problem in lint_one(style.label("edge").move_to([6.9, 0, 0])))


def test_lint_reports_overlapping_text():
    a, b = style.label("first label"), style.label("second label").shift([0.3, 0.05, 0])
    problems = qa.lint([qa.LintItem("a", a, "text", None), qa.LintItem("b", b, "text", None)])
    assert any("overlap" in problem and "a" in problem and "b" in problem for problem in problems)


def test_lint_reports_text_straying_across_a_panel_edge():
    panel = qa.LintItem("box", Square(side_length=2.0), "panel", None)
    inside = qa.LintItem("inside", style.label("ok"), "text", "box")
    astride = qa.LintItem("astride", style.label("astride").move_to([1.0, 0, 0]), "text", "box")
    intruder = qa.LintItem("intruder", style.label("intruder").move_to([-1.0, 0.5, 0]), "text", None)
    assert qa.lint([panel, inside]) == []
    assert any("astride" in problem for problem in qa.lint([panel, astride]))
    assert any("intruder" in problem for problem in qa.lint([panel, intruder]))


# --------------------------------------------------- things arrive together

def test_spot_gauges_and_history_heads_agree(stage):
    model = stage.model
    for tau in np.linspace(0.0, 2 * model.period, 53):
        stage.seek(tau)
        x = stage.x_map(model.beam_x(tau))
        y = stage.y_map(model.beam_y(tau))
        assert xy(stage.crt.spot) == pytest.approx((x, y), abs=1e-9)
        assert stage.h_gauge.marker.get_center()[0] == pytest.approx(x, abs=1e-9)
        assert stage.h_history.head.get_center()[0] == pytest.approx(x, abs=1e-9)
        assert stage.v_gauge.marker.get_center()[1] == pytest.approx(y, abs=1e-9)
        assert stage.v_history.head.get_center()[1] == pytest.approx(y, abs=1e-9)


def test_history_heads_sit_on_the_edge_next_to_their_gauge(stage):
    stage.seek(3.3)
    assert stage.h_history.head.get_center()[1] == pytest.approx(layout.H_HISTORY.bottom)
    assert stage.v_history.head.get_center()[0] == pytest.approx(layout.V_HISTORY.right)


def test_histories_stay_inside_their_boxes(stage):
    for tau in (0.0, 0.4, 3.7, stage.model.period + 2.2):
        stage.seek(tau)
        for chart, box in ((stage.h_history, layout.H_HISTORY), (stage.v_history, layout.V_HISTORY)):
            for curve in (chart.trace, chart.lit):
                pts = anchors(curve)
                if len(pts):
                    assert box.left - 1e-6 <= pts[:, 0].min() and pts[:, 0].max() <= box.right + 1e-6
                    assert box.bottom - 1e-6 <= pts[:, 1].min() and pts[:, 1].max() <= box.top + 1e-6


def test_history_trace_is_the_beam_position_in_the_past(stage):
    tau, model = 2.75, stage.model
    stage.seek(tau)
    pts = anchors(stage.h_history.trace)
    age = (pts[:, 1] - layout.H_HISTORY.bottom) / layout.H_HISTORY.height * stage.h_history.span
    assert np.allclose(pts[:, 0], stage.x_map(model.beam_x(tau - age)), atol=1e-6)
    pts = anchors(stage.v_history.trace)
    age = (layout.V_HISTORY.right - pts[:, 0]) / layout.V_HISTORY.width * stage.v_history.span
    assert np.allclose(pts[:, 1], stage.y_map(model.beam_y(tau - age)), atol=1e-6)


def test_signal_head_marks_the_present_level(stage):
    model = stage.model
    for tau in (0.3, 1.5, 2.999, 3.0, 4.2, model.period + 0.76):
        stage.seek(tau)
        into_window = tau - 2 * np.floor(tau / 2)
        expect = (layout.TIME_AXIS(into_window), layout.IRE_AXIS(model.level(tau)))
        assert xy(stage.signal.dot) == pytest.approx(expect, abs=1e-9)
        new = anchors(stage.signal.trace)
        assert new[:, 0].max() == pytest.approx(expect[0], abs=1e-9)            # the trace ends at the head
        old = anchors(stage.signal.old_trace)
        if len(old):
            assert old[:, 0].min() > expect[0]                                  # last sweep survives only ahead of it


def test_signal_trace_plots_the_model_level(stage):
    stage.seek(3.9)                                                 # window [2, 4): line 2 then most of line 3
    pts = anchors(stage.signal.trace)
    assert len(pts) >= 12
    t = 2 + layout.TIME_AXIS.inverse(pts[:, 0])
    before = layout.IRE_AXIS(stage.model.level(t - 1e-7))           # a corner on a step matches one side or the other
    after = layout.IRE_AXIS(stage.model.level(t + 1e-7))
    assert np.all(np.isclose(pts[:, 1], before, atol=1e-4) | np.isclose(pts[:, 1], after, atol=1e-4))
    assert pts[:, 1].min() == pytest.approx(layout.IRE_AXIS(ntsc.IRE_SYNC))
    if stage.model.lines >= 9:                                      # with 5 lines this window holds only half lines
        assert pts[:, 1].max() == pytest.approx(layout.IRE_AXIS(ntsc.IRE_WHITE), abs=1e-6)


def test_table_rows_are_level_with_screen_rows(stage):
    for row in range(stage.model.rows):
        assert stage.table.row_y(row) == pytest.approx(stage.y_map(row))
    for row, text in stage.table.row_labels.items():
        digit_middle = style.baseline_y(text) + text.height / 2
        assert digit_middle == pytest.approx(stage.y_map(row), abs=0.02)


def test_sync_tip_in_the_table_sits_under_the_one_in_the_signal(stage):
    line = next(s for s in stage.model.row_spans() if (s.x0, s.x1) == (0.0, 1.0) and s.slot0 % 2 == 0)
    stage.seek(line.slot0 + 0.9)                                    # a full line, in the left slot, nearly complete
    row = line.row
    spark = anchors(stage.table.sparks[row])
    trace = anchors(stage.signal.trace)

    def tip(points):                                                # x extent of the lowest part of a waveform
        low = points[np.isclose(points[:, 1], points[:, 1].min())]
        return low[:, 0].min(), low[:, 0].max()

    assert tip(spark) == pytest.approx(tip(trace), abs=1e-9)
    assert tip(spark) == pytest.approx((layout.TIME_AXIS(0.0), layout.TIME_AXIS(ntsc.SYNC_END)), abs=1e-9)


def test_table_row_lights_while_its_line_arrives_then_fades(stage):
    model = stage.model
    span = model.row_spans()[1]                                     # the second picture line of field 1
    stage.seek(span.slot0 + 0.5)
    assert stage.table.active_row == span.row
    half_drawn = anchors(stage.table.sparks[span.row])
    assert half_drawn[:, 0].max() == pytest.approx(layout.TIME_AXIS(0.5), abs=1e-9)
    assert stage.table.spark_opacity(span.row) == 1.0
    stage.seek(span.slot0 + 1.0 + 0.6 * model.period)
    later = stage.table.spark_opacity(span.row)
    assert 0.1 < later < 0.6                                        # faded, but still there as a ghost
    stage.seek(span.slot0 - 0.5)
    assert len(anchors(stage.table.sparks[span.row])) == 0     # not yet received: nothing to show


def test_status_follows_the_model(stage):
    model = stage.model
    for tau, expect in ((0.5, {"field1", "vsync"}), (1.5, {"field1"}),
                        (model.field_len + 0.5, {"field2", "vsync"}), (model.period - 0.5, {"field2"})):
        stage.seek(tau)
        assert {name for name, chip in stage.status.chips.items() if chip.lit} == expect


# ------------------------------------------------------------------ screen

def test_screen_image_is_the_phosphor_model(stage):
    model = stage.model
    tau = 1.5 * model.period + 0.3
    stage.seek(tau)
    image = stage.crt.image.pixel_array
    height, width = image.shape[:2]
    glow = model.phosphor(tau, width, t_start=0.0)
    span = next(s for s in model.row_spans() if s.x0 == 0.0 and s.x1 == 1.0 and not s.t0 <= tau % model.period < s.t1)
    row_px = int(round((span.row + 0.5) / model.rows * height - 0.5))           # centre of that row's band
    shown = image[row_px, :, :3].astype(float).max(axis=1) / 255.0
    assert np.allclose(shown, glow[span.row], atol=0.02)
    gap_px = int(round((span.row + 1.0) / model.rows * height))                 # between two rows: dark
    assert image[min(gap_px, height - 1), :, :3].max() <= 0.25 * 255
    assert image[:, :, 3].min() == 255                                          # opaque: the screen is glass, not a hole


def test_screen_starts_dark_and_nothing_precedes_the_start():
    late = Stage(MiniRaster(9), t_start=4.0)
    late.seek(4.0)
    assert late.crt.image.pixel_array[:, :, :3].max() <= 40         # only the unlit beam marker's faint halo, if any
    assert len(anchors(late.signal.trace)) == 0 and len(anchors(late.signal.old_trace)) == 0
    assert len(anchors(late.h_history.trace)) == 0
    assert all(len(anchors(s)) == 0 for s in late.table.sparks.values())
    late.seek(5.0)
    pts = anchors(late.h_history.trace)
    assert pts[:, 1].max() == pytest.approx(layout.H_HISTORY.bottom + layout.H_HISTORY.height / late.h_history.span)


def test_spot_shows_whether_the_beam_is_on(stage):
    span = stage.model.row_spans()[0]
    stage.seek((span.t0 + span.t1) / 2)
    assert stage.crt.beam_lit is True
    stage.seek(0.5)                                                 # vertical sync
    assert stage.crt.beam_lit is False
    stage.seek(span.slot0 + 0.05)                                   # horizontal flyback
    assert stage.crt.beam_lit is False


# ------------------------------------------------------------- stage plumbing

def test_static_parts_never_move_and_dynamic_parts_are_redrawn(stage):
    before = [m.points.copy() for m in stage.static.family_members_with_points()]
    stage.seek(3.21)
    stage.seek(7.9)
    after = [m.points for m in stage.static.family_members_with_points()]
    assert len(before) == len(after) and all(np.array_equal(a, b) for a, b in zip(before, after))
    assert stage.mobjects() == [stage.static, stage.dynamic]
    assert len(stage.dynamic.updaters) == 1                         # so Manim redraws it every frame
    stage.clock.set_value(2.5)
    stage.dynamic.update(1 / 60)                                    # what Manim does each frame
    assert xy(stage.crt.spot) == pytest.approx(
        (stage.x_map(stage.model.beam_x(2.5)), stage.y_map(stage.model.beam_y(2.5))))


def test_seek_is_repeatable(stage):
    stage.seek(3.3)
    first = [m.points.copy() for m in stage.dynamic.family_members_with_points()]
    image = stage.crt.image.pixel_array.copy()
    stage.seek(8.1)
    stage.seek(3.3)
    again = [m.points for m in stage.dynamic.family_members_with_points()]
    assert len(first) == len(again)
    assert all(a.shape == b.shape and np.allclose(a, b, atol=1e-9) for a, b in zip(first, again))
    assert np.array_equal(image, stage.crt.image.pixel_array)


def test_duration_follows_the_line_rate():
    assert Stage(MiniRaster(9), hz=1.0).seconds(9.0) == pytest.approx(9.0)
    assert Stage(MiniRaster(9), hz=0.5).seconds(9.0) == pytest.approx(18.0)
    assert Stage(MiniRaster(13), hz=4.0).seconds(2 * 13) == pytest.approx(6.5)
    with pytest.raises(ValueError):
        Stage(MiniRaster(9), hz=0.0)


# ---------------------------------------------------------------- captions

def test_caption_sits_in_its_band():
    text = overlay.caption("Higher voltage, brighter dot. Lower voltage, darker dot.")
    band = layout.CAPTION_BAND
    assert band.left <= text.get_left()[0] and text.get_right()[0] <= band.right
    assert band.bottom <= text.get_bottom()[1] and text.get_top()[1] <= band.top
    assert text.get_center()[0] == pytest.approx(0.0, abs=1e-6)
    assert text.font_size == pytest.approx(style.SIZE_CAPTION)


def test_caption_refuses_text_that_will_not_fit():
    with pytest.raises(ValueError, match="too long"):
        overlay.caption("This caption goes on and on, far past what one line across the bottom of the frame "
                        "could ever hold at a readable size, so it must be refused outright.")


# ---------------------------------------------------------------- stills

def test_render_still_and_contact_sheet(tmp_path):
    small = Stage(MiniRaster(5))
    small.seek(2.6)
    one = qa.render_still(small.mobjects(), tmp_path / "a.png", pixel_height=270)
    small.seek(4.1)
    two = qa.render_still(small.mobjects(), tmp_path / "b.png", pixel_height=270)
    from PIL import Image
    with Image.open(one) as im:
        assert im.size == (480, 270)
        assert np.asarray(im.convert("L")).max() > 150              # something bright was drawn
    with Image.open(one) as a, Image.open(two) as b:
        assert np.asarray(a).tobytes() != np.asarray(b).tobytes()   # the two moments differ
    sheet = qa.contact_sheet([one, two], tmp_path / "sheet.png", columns=2, labels=["2.6", "4.1"])
    with Image.open(sheet) as im:
        assert im.width >= 2 * 480 and im.height >= 270


# ------------------------------------------------- staged reveals and extras

def opacities(group):
    return [(m.get_fill_opacity(), m.get_stroke_opacity()) for m in group.family_members_with_points()]


def test_hidden_panel_shows_nothing_until_revealed():
    reference = Stage(MiniRaster(9))
    reference.seek(3.4)
    st = Stage(MiniRaster(9), hidden=("table", "status"))
    st.seek(3.4)
    assert all(fill == 0 and edge == 0 for fill, edge in opacities(st.table.static))
    assert st.table.sparks[1].get_stroke_opacity() == 0 and st.status.chips["field1"].plate.get_fill_opacity() == 0
    assert not any(item.name.startswith(("table", "status")) for item in st.lint_items())   # not linted while hidden
    assert qa.lint(st.lint_items()) == []
    st.table.set_presence(0.5)
    st.refresh()
    assert np.allclose(opacities(st.table.static), np.array(opacities(reference.table.static)) / 2)
    st.table.set_presence(1.0)
    st.refresh()
    assert np.allclose(opacities(st.table.static), opacities(reference.table.static))
    assert st.table.sparks[1].get_stroke_opacity() == pytest.approx(reference.table.sparks[1].get_stroke_opacity())
    assert any(item.name.startswith("table") for item in st.lint_items())
    with pytest.raises(ValueError):
        Stage(MiniRaster(9), panels=("crt",), hidden=("table",))    # cannot hide what is not there


def test_row_numbers_take_field_colours_on_request():
    st = Stage(MiniRaster(9), color_by_field=False)

    def colours():
        return {row: text.get_fill_color().to_hex().upper() for row, text in st.table.row_labels.items()}

    assert set(colours().values()) == {style.MUTED}
    st.table.color_rows(True)
    assert colours()[0] == style.FIELD2 and colours()[1] == style.FIELD1    # top row is field 2's; next is field 1's
    st.table.color_rows(False)
    assert set(colours().values()) == {style.MUTED}


def test_aligned_trace_marks_the_signal_above_the_dot():
    from avlib.charts import AlignedTrace
    model = LineLoop(sync=False, burst=False)
    aligned = AlignedTrace(model, layout.row_axis(model.rows))
    st = Stage(model, panels=("crt", "signal"), extras=[aligned])
    assert qa.lint(st.lint_items()) == []
    curve = anchors(aligned.curve)                                  # the whole line, laid over the picture's width
    assert curve[:, 0].min() == pytest.approx(layout.PICTURE.left) and curve[:, 0].max() == pytest.approx(layout.PICTURE.right)
    for tau in (0.3, 0.6, 0.95, 4.5):
        st.seek(tau)
        marker, spot = aligned.marker.get_center(), st.crt.spot.get_center()
        assert marker[0] == pytest.approx(spot[0], abs=1e-9)        # directly above the dot
        assert marker[1] == pytest.approx(aligned.ire_axis(model.level(tau)))
        done = anchors(aligned.done)
        assert done[:, 0].min() == pytest.approx(layout.PICTURE.left) and done[:, 0].max() == pytest.approx(marker[0])
        drop = anchors(aligned.drop)
        assert np.allclose(drop[:, 0], spot[0]) and drop[:, 1].min() > spot[1]
    st.seek(4.05)                                                   # flyback: no signal is being painted
    assert aligned.marker.get_fill_opacity() == 0 and len(anchors(aligned.done)) == 0


def test_extras_and_stage_panels_may_not_share_a_box_while_both_show():
    from avlib.charts import AlignedTrace
    model = LineLoop()
    aligned = AlignedTrace(model, layout.row_axis(model.rows))
    st = Stage(model, panels=("crt", "signal", "h_gauge", "h_history"), extras=[aligned], hidden=("h_history", "h_gauge"))
    assert qa.lint(st.lint_items()) == []
    st.h_history.set_presence(1.0)                                  # both in the same place at once: the lint objects
    assert any("overlap" in problem for problem in qa.lint(st.lint_items()))
    aligned.set_presence(0.0)
    assert qa.lint(st.lint_items()) == []


def test_beam_marker_fades_out_as_the_picture_speeds_up():
    st = Stage(MiniRaster(9), t_start=-1e9)
    span = st.model.row_spans()[2]
    tau = (span.t0 + span.t1) / 2
    seen = []
    for exposure in (0.0, 0.25, 0.375, 0.5, 9.0):
        st.exposure.set_value(exposure)
        st.seek(tau)
        seen.append(st.crt.spot[-1].get_stroke_opacity())           # the ring
    assert seen[0] == seen[1] > 0.5 and seen[1] > seen[2] > 0 and seen[3] == seen[4] == 0
    image = st.crt.image.pixel_array[:, :, :3].max(axis=2) / 255.0  # a whole frame per exposure: a steady picture
    height, width = image.shape
    for row in range(1, st.model.rows - 1):
        centre = int((row + 0.5) / st.model.rows * height)
        assert image[centre, int(0.95 * width)] > 0.85 and image[centre, int(0.5 * width)] == pytest.approx(0.5, abs=0.08)


def test_exposure_turns_on_smoothly_with_speed():
    from avlib.crt import exposure_for
    assert exposure_for(1 / 60) == 0.0 and exposure_for(0.05) == 0.0          # a dot you can follow: no blur at all
    assert exposure_for(0.25) == 0.25 and exposure_for(7.0) == 7.0            # fast: the whole video frame's worth
    steps = [exposure_for(v) for v in np.linspace(0, 1, 201)]
    assert np.all(np.diff(steps) >= 0) and max(np.diff(steps)) < 0.02          # no jump anywhere in between


def test_aligned_trace_heading_fits_over_its_box():
    from avlib.charts import AlignedTrace
    model = LineLoop()
    aligned = AlignedTrace(model, layout.row_axis(model.rows))
    heading = next(item.mobject for item in aligned.lint_items() if item.name == "aligned:heading0")
    assert heading.get_right()[0] <= layout.H_HISTORY.right and heading.get_left()[0] == pytest.approx(layout.H_HISTORY.left)


def test_signal_window_can_cover_a_whole_demonstration():
    from avlib.raster import ParkedDot
    model = ParkedDot(rows=8, row=3)
    st = Stage(model, panels=("crt", "signal"), signal_window=model.period)
    assert qa.lint(st.lint_items()) == []
    st.seek(model.period - 1e-6)                                    # one sweep of the plot shows the whole rise and fall
    trace = anchors(st.signal.trace)
    assert trace[:, 0].min() == pytest.approx(layout.SLOT_A.left) and trace[:, 0].max() == pytest.approx(layout.SLOT_B.right, abs=1e-4)
    assert trace[:, 1].max() == pytest.approx(layout.IRE_AXIS(100)) and trace[:, 1].min() == pytest.approx(layout.IRE_AXIS(7.5))
    st.seek(2.5)                                                    # white: the dot is at its brightest
    image = st.crt.image.pixel_array[:, :, :3].max(axis=2)
    assert image.max() > 240
