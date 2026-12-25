"""The broadcast appendix's panels: waves against time, the dial, the tuner's window, the map of one channel, and its stages."""

import itertools
import math

import numpy as np
import pytest

from avlib import layout, ntsc, qa, rf, style
from avlib import rf_layout as rl
from avlib import rf_panels as rp
from avlib.raster import AE, POST, RAMP, LineLoop

LINES = 9


def town(recorder_since=None):
    stations = rf.town(LINES, cycles=30.0)
    if recorder_since is not None:
        stations.append(rf.recorder(LINES, cycles=30.0, since=recorder_since))
    return stations


def refresh(panels, tau):
    for panel in panels.values():
        panel.refresh(tau)
    return [item for panel in panels.values() if panel.presence > 0 for item in panel.lint_items()]


def points(curve):
    """The corners a polyline was drawn through, as (x, y)."""
    return np.asarray(curve.get_anchors())[:, :2]


# ------------------------------------------------------------------ layout

@pytest.mark.parametrize("stage", [
    {"glass": rl.GLASS, "strength": rl.STRENGTH, "signal": rl.SIGNAL, "carrier": rl.CARRIER},
    {"strip0": rl.STRIPS[0], "strip1": rl.STRIPS[1], "strip2": rl.STRIPS[2], "lower": rl.LOWER},
    {"dial": rl.DIAL, "middle": rl.MIDDLE, "lower": rl.LOWER, "glass": rl.GLASS, "sound": rl.SOUND},
    {"dial": rl.DIAL, "map": rl.MAP, "glass": rl.GLASS},
    {"crt": layout.CRT, "plot": rl.HOOK_PLOT},
])
def test_each_stage_s_boxes_are_in_the_frame_and_clear_of_each_other(stage):
    for name, box in stage.items():
        assert -layout.SAFE_X - 1e-9 <= box.left < box.right <= layout.SAFE_X + 1e-9, name
        assert layout.CAPTION_BAND.top < box.bottom < box.top <= rl.TOP + 1e-9, name
    for a, b in itertools.combinations(stage, 2):
        assert not stage[a].overlaps(stage[b]), (a, b)


def test_the_small_screen_is_four_by_three_and_the_rows_line_up():
    assert rl.GLASS.contains(rl.PICTURE)
    assert rl.PICTURE.width / rl.PICTURE.height == pytest.approx(4 / 3, abs=0.01)
    assert (rl.SIGNAL.left, rl.SIGNAL.right) == (rl.CARRIER.left, rl.CARRIER.right) == (rl.DIAL.left, rl.DIAL.right)
    assert (rl.MIDDLE.left, rl.MIDDLE.right) == (rl.LOWER.left, rl.LOWER.right) == (rl.MAP.left, rl.MAP.right)
    assert rl.SOUND.top == rl.LOWER.top                                      # the sound comes out level with the picture signal
    assert rl.STRIPS[0].top == rl.TOP and rl.STRIPS[2].bottom == pytest.approx(rl.MIDDLE.bottom)
    assert len({round(box.height, 9) for box in rl.STRIPS}) == 1


def test_the_dial_and_the_map_are_to_scale():
    for channel in range(2, 7):                                              # every slot of the dial is the same width
        low, high = rf.channel_edges(channel)
        assert rl.DIAL_AXIS(high) - rl.DIAL_AXIS(low) == pytest.approx(6.0 * rl.DIAL_AXIS.scale)
        assert rl.DIAL.left < rl.DIAL_AXIS(low) < rl.DIAL_AXIS(high) < rl.DIAL.right
    assert rl.DIAL_AXIS(76.0) - rl.DIAL_AXIS(72.0) == pytest.approx(4.0 * rl.DIAL_AXIS.scale)     # the real gap, kept
    assert rl.MAP.left < rl.MAP_AXIS(0.0) < rl.MAP_AXIS(rf.CHANNEL_MHZ) < rl.MAP.right
    assert rl.MAP_AXIS.scale > 4 * rl.DIAL_AXIS.scale                        # the map is the slot, much enlarged


# ---------------------------------------------------------- colors and type

def test_the_new_colors_stand_out_and_stay_apart_for_color_blind_viewers():
    new = {"carrier": rp.CARRIER, "color": rp.COLOR, "sound": rp.SOUND}
    for name, color in new.items():
        assert style.contrast_ratio(color, style.SURFACE) >= 4.5, name
        assert style.contrast_ratio(color, style.BG) >= 4.5, name
        for other in (style.SIGNAL, style.TEXT, style.MUTED):                # what it is drawn beside in these stages
            assert style.cvd_distance(color, other) >= 15.0, (name, other)   # the palette's own standard for traces
    for a, b in itertools.combinations(new, 2):
        assert style.cvd_distance(new[a], new[b]) >= 15.0, (a, b)


# ------------------------------------------------------------- wave traces

def wave_stage():
    signal = LineLoop(burst=False)
    carrier = rf.Carrier(signal, cycles=30.0)
    return signal, carrier, rp.wave_panels(signal, carrier)


def test_the_signal_and_the_carrier_under_it_share_one_time_axis():
    _, _, panels = wave_stage()
    assert panels["signal"].time_axis is rl.AXIS and panels["carrier"].time_axis is rl.AXIS
    assert panels["signal"].window == panels["carrier"].window == rl.LINES
    for tau in (0.3, 1.7, 2.0, 5.25):
        assert panels["carrier"].window_start(tau) == panels["signal"].window_start(tau)
        assert panels["carrier"].x_of(tau, tau) == pytest.approx(panels["signal"].x_of(tau, tau))


def test_the_carrier_is_widest_exactly_under_each_sync_pulse():
    signal, carrier, panels = wave_stage()
    trace, plot = panels["carrier"], panels["signal"]
    trace.show_outline(1.0)
    refresh(panels, 3.9)                                                     # near the end of a sweep that began at 2
    outline = points(trace.outline)
    full = float(trace.y_axis(rf.AT_SYNC))
    at_full = outline[np.abs(outline[:, 1] - full) < 1e-6][:, 0]
    for line in (2.0, 3.0):                                                  # each sync pulse of the sweep
        x0, x1 = plot.x_of(line, 3.9), plot.x_of(line + ntsc.SYNC_END, 3.9)
        inside = at_full[(at_full >= x0 - 1e-6) & (at_full <= x1 + 1e-6)]
        assert inside.min() == pytest.approx(x0, abs=1e-4) and inside.max() == pytest.approx(x1, abs=1e-4)
    # And it is thinnest under the white end of each line.
    thin = float(trace.y_axis(rf.AT_WHITE))
    x_white = plot.x_of(2.0 + AE, 3.9)
    assert np.any((np.abs(outline[:, 1] - thin) < 1e-3) & (np.abs(outline[:, 0] - x_white) < 1e-3))


def test_the_outline_runs_along_the_tops_of_the_waves():
    signal, carrier, panels = wave_stage()
    trace = panels["carrier"]
    trace.show_outline(1.0)
    refresh(panels, 3.9)
    wave, outline = points(trace.wave), points(trace.outline)
    assert trace.y_axis(0.0) == pytest.approx(rl.CARRIER.cy)                 # the wave swings about the middle of its box
    top = np.interp(wave[:, 0], outline[:, 0], outline[:, 1])
    assert np.all(wave[:, 1] <= top + 1e-3)                                  # never above the outline
    crests = (np.arange(60, 110) + 0.25) / 30.0                              # a crest a cycle, from time 2 on
    xs = np.array([trace.x_of(t, 3.9) for t in crests])
    assert np.allclose(np.interp(xs, wave[:, 0], wave[:, 1]), np.interp(xs, outline[:, 0], outline[:, 1]), atol=2e-3)
    assert wave[:, 0].min() == pytest.approx(rl.AXIS(0.0)) and wave[:, 0].max() == pytest.approx(rl.AXIS(1.9))
    assert rl.CARRIER.bottom < wave[:, 1].min() and wave[:, 1].max() < rl.CARRIER.top


def test_the_outline_is_hidden_until_it_is_shown_and_the_old_sweep_stays_ahead_of_the_head():
    _, _, panels = wave_stage()
    trace = panels["carrier"]
    refresh(panels, 2.6)
    assert trace.outline.get_stroke_opacity() == 0.0
    trace.show_outline(0.5)
    refresh(panels, 2.6)
    assert trace.outline.get_stroke_opacity() == pytest.approx(0.5)
    assert str(trace.outline.get_stroke_color()).upper() == style.SIGNAL.upper()     # the picture signal's own color
    assert str(trace.wave.get_stroke_color()).upper() == rp.CARRIER.upper()
    old, new = points(trace.old_wave), points(trace.wave)
    head = rl.AXIS(0.6)
    assert new[:, 0].max() == pytest.approx(head) and old[:, 0].min() > head         # a gap ahead of the head
    assert old[:, 0].max() == pytest.approx(rl.AXIS(2.0))
    assert trace.old_wave.get_stroke_opacity() < trace.wave.get_stroke_opacity()


def test_callouts_sit_under_the_features_they_name():
    _, _, panels = wave_stage()
    strongest, weakest = panels["strongest"], panels["weakest"]
    assert (strongest.x0, strongest.x1) == pytest.approx((rl.AXIS(0.0), rl.AXIS(ntsc.SYNC_END)))
    assert weakest.x1 == pytest.approx(rl.AXIS(1.0 + AE))
    assert strongest.text.get_left()[0] == pytest.approx(strongest.x0)
    assert weakest.text.get_right()[0] == pytest.approx(weakest.x1)
    for note in (strongest, weakest):
        assert style.baseline_y(note.text) == pytest.approx(rl.NOTES_Y)
        assert note.text.get_top()[1] < note.rail_y < rl.CARRIER.bottom


def test_the_strength_gauge_follows_the_carrier():
    signal, carrier, panels = wave_stage()
    gauge = panels["gauge"]
    for tau in (0.02, 0.1, 0.5, AE - 0.001):
        gauge.refresh(tau)
        assert gauge.marker.get_center()[0] == pytest.approx(gauge.axis(float(carrier.strength(tau))))
    gauge.refresh(0.02)
    strong = gauge.marker.get_center()[0]
    gauge.refresh(AE - 0.001)
    assert gauge.marker.get_center()[0] < strong                              # weakest at white, strongest in the sync pulse
    assert set(gauge.words) == {"white", "sync pulse"}


def test_the_wave_stage_is_lint_clean_while_it_runs():
    _, _, panels = wave_stage()
    panels["carrier"].show_outline(1.0)
    for tau in (-0.9, 0.0, 0.37, 1.99, 2.0, 7.4):
        assert qa.lint(refresh(panels, tau)) == [], tau


# ------------------------------------------------------------ the air stage

def air_stage(channel=2):
    stations = town()
    tuner = rf.Tuner(stations, channel=channel)
    return stations, tuner, rp.air_panels(stations, rf.Air(stations), tuner)


def test_every_plot_of_the_air_stage_holds_the_one_time_axis():
    stations, tuner, panels = air_stage()
    plots = [panels[f"strip{st.channel}"] for st in stations] + [panels["air"], panels["tuned"]]
    assert all(plot.time_axis is rl.AXIS and plot.window == rl.LINES for plot in plots)
    assert [panels[f"strip{st.channel}"].box for st in stations] == list(rl.STRIPS)       # slowest carrier at the top
    assert panels["air"].box == rl.LOWER and panels["tuned"].box == rl.MIDDLE


def test_the_pile_in_the_air_is_drawn_to_the_same_scale_as_one_carrier_through_the_tuner():
    stations, tuner, panels = air_stage(4)
    refresh(panels, 3.9)
    air, tuned = panels["air"], panels["tuned"]
    assert air.y_axis.scale == pytest.approx(tuned.y_axis.scale * rl.LOWER.height / rl.MIDDLE.height / len(stations),
                                             rel=0.25)                       # the pile needs room for all of them at once
    wave = points(air.wave)
    assert rl.LOWER.bottom < wave[:, 1].min() and wave[:, 1].max() < rl.LOWER.top
    through = points(tuned.wave)
    times = rl.AXIS.inverse(through[:, 0]) + 2.0
    assert np.allclose(through[:, 1], tuned.y_axis(stations[1].wave(times)), atol=1e-6)   # channel 4's carrier, alone


def test_the_dial_shows_each_station_in_its_slot_to_scale():
    stations, tuner, panels = air_stage()
    dial = panels["dial"]
    assert dial.axis is rl.DIAL_AXIS and dial.box == rl.DIAL
    for channel in range(2, 7):
        low, high = rf.channel_edges(channel)
        slot = dial.slots[channel]
        assert (slot.left, slot.right) == pytest.approx((rl.DIAL_AXIS(low), rl.DIAL_AXIS(high)))
        number = dial.numbers[channel]
        assert number.get_center()[0] == pytest.approx(slot.cx) and style.baseline_y(number) == pytest.approx(rl.DIAL_NUMBERS_Y)
    refresh(panels, 0.5)
    for st in stations:
        x, top = dial.carrier_tip(f"carrier{st.channel}", 0.5)
        assert x == pytest.approx(rl.DIAL_AXIS(st.picture))                  # its carrier, 1.25 MHz above the slot's edge
        assert dial.slots[st.channel].left < x < dial.slots[st.channel].cx
        xs = [p[0] for p in dial.outline(f"band{st.channel}", 0.5)]
        assert min(xs) == pytest.approx(rl.DIAL_AXIS(st.low)) and max(xs) == pytest.approx(rl.DIAL_AXIS(st.low + 5.75))
    assert "carrier3" not in dial.carriers and 3 in dial.slots               # channel 3 is an empty slot in this town


def test_a_carrier_s_mark_on_the_dial_rises_and_falls_with_its_strength():
    stations, tuner, panels = air_stage()
    dial = panels["dial"]
    ramp = stations[0]
    sync, white = 1.02, 1.0 + AE - 0.001                                     # in line 1's sync pulse; at its white end
    in_sync, at_white = dial.carrier_tip("carrier2", sync)[1], dial.carrier_tip("carrier2", white)[1]
    assert in_sync - dial.floor_y == pytest.approx(dial.full * float(ramp.strength(sync)))
    assert at_white - dial.floor_y == pytest.approx(dial.full * float(ramp.strength(white)))
    assert dial.floor_y < at_white < in_sync <= rl.DIAL.top - 0.05


def test_the_tuner_s_window_covers_exactly_one_slot_and_slides_with_the_tuner():
    stations, tuner, panels = air_stage(2)
    end = tuner.tune(10.0, 5, over=4.0)
    window, dial = panels["window"], panels["dial"]
    box = window.box_at(9.0)
    assert (box.left, box.right) == pytest.approx((dial.slots[2].left, dial.slots[2].right))
    assert box.top > rl.DIAL.top and box.bottom < rl.DIAL_NUMBERS_Y           # round the slot and its number
    widths = [window.box_at(t).width for t in np.linspace(9.0, 15.0, 25)]
    assert np.allclose(widths, 6.0 * rl.DIAL_AXIS.scale)
    after = window.box_at(end)
    assert (after.left, after.right) == pytest.approx((dial.slots[5].left, dial.slots[5].right))
    window.refresh(12.0)
    corners = points(window.frame)
    assert corners[:, 0].min() == pytest.approx(rl.DIAL_AXIS(float(tuner.centre(12.0)) - 3.0))
    assert -layout.SAFE_X < corners[:, 0].min() and corners[:, 0].max() < layout.SAFE_X


def test_the_lamps_name_the_station_the_tuner_is_on():
    stations, tuner, panels = air_stage(2)
    tuner.tune(10.0, 5, over=4.0)
    chips = panels["chips"]
    lit = {}
    for tau in (5.0, 10.9, 14.5):
        chips.refresh(tau)
        lit[tau] = [key for key, chip in chips.chips.items() if chip.lit]
    assert lit[5.0] == ["2"] and lit[14.5] == ["5"]
    between = [tau for tau in np.linspace(10.0, 14.0, 81) if tuner.station(float(tau)) is None]
    chips.refresh(float(between[0]))
    assert not [key for key, chip in chips.chips.items() if chip.lit]         # between slots: none


@pytest.mark.parametrize("showing", ["strips", "dial"])
def test_the_air_stage_is_lint_clean_in_both_its_arrangements(showing):
    stations, tuner, panels = air_stage(2)
    tuner.tune(10.0, 4, over=3.0)
    hidden = rp.AIR_DIAL if showing == "strips" else rp.AIR_STRIPS
    for name in hidden:
        panels[name].set_presence(0.0)
    for tau in (0.0, 3.3, 9.99, 11.5, 13.0, 20.2):
        assert qa.lint(refresh(panels, tau)) == [], tau


# ------------------------------------------------------------ the band map

def test_a_band_is_drawn_where_the_model_says_and_cut_off_at_the_map_s_edges():
    inside = rf.channel_bands()
    morph = rf.Morph(inside["both sides"])
    morph.change(10.0, inside["picture"], over=4.0)
    chart = rp.BandMap("map", rl.MAP, rl.MAP_AXIS)
    chart.add_band("picture", morph, style.SIGNAL)
    before = chart.outline("picture", 5.0)
    xs = [p[0] for p in before]
    assert min(xs) == pytest.approx(rl.MAP.left)                             # it runs off the map: cut at the edge, not drawn outside
    assert max(xs) == pytest.approx(rl.MAP_AXIS(5.75))
    assert max(p[1] for p in before) == pytest.approx(chart.floor_y + chart.full)
    after = chart.outline("picture", 14.0)
    assert [p[0] for p in after] == pytest.approx([rl.MAP_AXIS(v) for v in (0.0, 0.0, 0.5, 5.45, 5.75, 5.75)])
    assert [p[1] for p in after] == pytest.approx([chart.floor_y] * 2 + [chart.floor_y + chart.full] * 2 + [chart.floor_y] * 2)
    chart.refresh(14.0)
    drawn = points(chart.bands["picture"].shape)
    assert drawn[:, 0].min() == pytest.approx(rl.MAP_AXIS(0.0)) and drawn[:, 0].max() == pytest.approx(rl.MAP_AXIS(5.75))
    half = chart.outline("picture", 12.0)
    assert rl.MAP.left < half[1][0] < rl.MAP_AXIS(0.0) or half[0][0] == pytest.approx(rl.MAP.left)


def test_one_band_can_be_moved_along_the_axis_and_the_others_stay_put():
    # What the color-under appendix will do with this panel: slide the color band down, leave the rest.
    inside = rf.channel_bands()
    color = rf.Morph(inside["color"])
    end = color.move(20.0, by=-3.0, over=5.0)
    chart = rp.BandMap("map", rl.MAP, rl.MAP_AXIS)
    chart.add_band("picture", inside["picture"], style.SIGNAL)
    chart.add_band("color", color, rp.COLOR, height=0.55)
    start_xs = np.array([p[0] for p in chart.outline("color", 19.0)])
    end_xs = np.array([p[0] for p in chart.outline("color", end)])
    assert np.allclose(end_xs - start_xs, -3.0 * rl.MAP_AXIS.scale)
    mid_xs = np.array([p[0] for p in chart.outline("color", 22.5)])
    assert np.allclose(mid_xs - start_xs, -1.5 * rl.MAP_AXIS.scale)
    assert chart.outline("picture", 19.0) == chart.outline("picture", end)
    tops = {max(p[1] for p in chart.outline(key, 19.0)) for key in ("picture", "color")}
    assert len(tops) == 2                                                    # the color band is drawn lower than the picture's


def test_the_map_of_one_channel_puts_everything_where_the_sources_say():
    stations = town()
    sway = rf.Sway(rf.Sound(3.0), 0.1)
    chart = rp.channel_map(stations[1], sway)
    assert chart.axis is rl.MAP_AXIS and chart.box == rl.MAP
    assert (chart.slots["slot"].left, chart.slots["slot"].right) == pytest.approx((rl.MAP_AXIS(0.0), rl.MAP_AXIS(6.0)))
    for tau in (0.3, 4.4, 9.1):
        x, _ = chart.carrier_tip("picture carrier", tau)
        assert x == pytest.approx(rl.MAP_AXIS(1.25))                         # 1.25 MHz above the slot's lower edge
        xs, _ = chart.carrier_tip("sound carrier", tau)
        assert xs == pytest.approx(rl.MAP_AXIS(5.75 + float(sway(tau))))     # 4.5 MHz above that, nudged by the sound
        assert abs(xs - rl.MAP_AXIS(5.75)) <= 0.1 * rl.MAP_AXIS.scale + 1e-9
    _, tall = chart.carrier_tip("sound carrier", 0.3)
    assert tall == chart.carrier_tip("sound carrier", 4.4)[1]                # the sound never changes its carrier's strength
    _, a = chart.carrier_tip("picture carrier", 1.02)                         # in a sync pulse
    _, b = chart.carrier_tip("picture carrier", 1.3)                          # in the picture
    assert a > b                                                             # the picture does
    color = [p[0] for p in chart.outline("color", 0.0)]
    assert min(color) > rl.MAP_AXIS(1.25) and max(color) <= rl.MAP_AXIS(5.45) + 1e-9
    gap, width = chart.brackets["sound gap"], chart.brackets["width"]
    assert (gap.x0, gap.x1) == pytest.approx((rl.MAP_AXIS(1.25), rl.MAP_AXIS(5.75)))
    assert (width.x0, width.x1) == pytest.approx((rl.MAP_AXIS(0.0), rl.MAP_AXIS(6.0)))
    assert gap.text.original_text == "4.5 MHz" and width.text.original_text == "6 MHz"
    assert gap.text.get_center()[0] == pytest.approx((gap.x0 + gap.x1) / 2)


def test_no_label_of_the_map_is_crossed_by_an_edge_of_the_slot():
    chart = rp.channel_map(town()[1], rf.Sway(rf.Sound(3.0), 0.1))
    edges = [chart.slots["slot"].left, chart.slots["slot"].right]
    for key, label in chart.labels.items():
        left, right = label.get_left()[0], label.get_right()[0]
        assert all(not (left - 0.05 < edge < right + 0.05) for edge in edges), key


def test_labels_stay_put_while_their_marks_move():
    stations = town()
    chart = rp.channel_map(stations[1], rf.Sway(rf.Sound(3.0), 0.1))
    chart.refresh(0.3)
    where = {key: tuple(label.get_center()) for key, label in chart.labels.items()}
    chart.refresh(4.4)
    assert where == {key: tuple(label.get_center()) for key, label in chart.labels.items()}
    assert set(where) >= {"picture", "picture carrier", "color", "sound carrier"}


def test_a_hidden_part_of_a_map_is_not_drawn_and_leaves_the_lint():
    stations = town()
    chart = rp.channel_map(stations[1], rf.Sway(rf.Sound(3.0), 0.1))
    chart.show("color", 0.0)
    chart.show("sound gap", 0.0)
    chart.refresh(1.0)
    names = {item.name for item in chart.lint_items()}
    assert "map:color" not in names and "map:sound gap" not in names and "map:picture carrier" in names
    assert chart.bands["color"].shape.get_fill_opacity() == 0.0
    assert chart.labels["color"].get_fill_opacity() == 0.0
    chart.show("color", 1.0)
    chart.refresh(1.0)
    assert "map:color" in {item.name for item in chart.lint_items()}
    assert chart.bands["color"].shape.get_fill_opacity() > 0.0 and chart.labels["color"].get_fill_opacity() == 1.0
    with pytest.raises(KeyError):
        chart.show("no such thing", 1.0)


def map_stage(channel=4):
    stations = town()
    tuner = rf.Tuner(stations, channel=channel)
    inside = rf.channel_bands()
    picture = rf.Morph(inside["both sides"])
    picture.change(10.0, inside["picture"], over=4.0)
    sway = rf.Sway(rf.Sound(3.0), 0.1)
    tv = rf.Television(tuner, rp.raster(LINES))
    return stations, tuner, rp.map_panels(stations, tuner, stations[1], picture, sway, tv)


def test_the_fan_lines_join_the_tuner_s_window_to_the_edges_of_the_map_s_slot():
    stations, tuner, panels = map_stage()
    refresh(panels, 2.0)
    window, zoom, chart = panels["window"], panels["zoom"], panels["map"]
    box = window.box_at(2.0)
    assert (box.left, box.right) == pytest.approx((rl.DIAL_AXIS(66.0), rl.DIAL_AXIS(72.0)))
    lines = zoom.lines(2.0)
    assert lines[0][0] == pytest.approx((box.left, box.bottom)) and lines[1][0] == pytest.approx((box.right, box.bottom))
    assert lines[0][1] == pytest.approx((rl.MAP_AXIS(0.0), rl.MAP.top)) and lines[1][1] == pytest.approx((rl.MAP_AXIS(6.0), rl.MAP.top))
    heading = chart.heading
    for (x0, y0), (x1, y1) in lines:                                         # neither line runs through the map's heading
        y = style.baseline_y(heading) + heading.height / 2
        x = x0 + (x1 - x0) * (y - y0) / (y1 - y0)
        assert not heading.get_left()[0] - 0.1 < x < heading.get_right()[0] + 0.1


def test_the_map_stage_is_lint_clean_with_everything_showing_and_with_the_later_parts_hidden():
    stations, tuner, panels = map_stage()
    chart = panels["map"]
    for tau in (0.0, 3.3, 11.0, 14.0, 20.2):
        assert qa.lint(refresh(panels, tau)) == [], tau
    for key in ("color", "sound carrier", "sound gap", "width"):
        chart.show(key, 0.0)
    panels["gloss"].set_presence(0.0)
    for tau in (0.0, 12.5):
        assert qa.lint(refresh(panels, tau)) == [], tau


# -------------------------------------------------------------- the receiver

def receiver_stage(since=None):
    stations = town(recorder_since=since)
    tuner = rf.Tuner(stations, channel=2)
    tv = rf.Television(tuner, rp.raster(LINES))
    sound = rf.Heard(rf.Sound(3.0), tuner)
    return stations, tuner, tv, rp.receiver_panels(stations, tuner, tv, sound)


def test_the_receiver_s_plots_share_the_time_axis_and_the_outline_sits_over_the_signal_it_becomes():
    stations, tuner, tv, panels = receiver_stage()
    tuned, signal = panels["tuned"], panels["signal"]
    assert tuned.time_axis is rl.AXIS and signal.time_axis is rl.AXIS and signal.model is tv
    assert panels["sound"].window == rl.LINES and panels["sound"].box == rl.SOUND
    tuned.show_outline(1.0)
    refresh(panels, 21.9)
    outline, trace = points(tuned.outline), points(signal.trace)
    for t in (20.3, 20.7, 21.2, 21.6):                                       # the same moment is at the same x in both...
        x = tuned.x_of(t, 21.9)
        assert x == pytest.approx(signal.x_of(t, 21.9))
        strength = tuned.y_axis.inverse(float(np.interp(x, outline[:, 0], outline[:, 1])))
        level = signal.ire_axis.inverse(float(np.interp(x, trace[:, 0], trace[:, 1])))
        assert float(rf.level_of(strength)) == pytest.approx(level, abs=0.5)     # ...and one is the other, upside down
    assert level == pytest.approx(float(stations[0].signal.level(21.6)), abs=0.5)


def test_the_small_television_paints_the_tuned_station_inside_its_own_box():
    stations, tuner, tv, panels = receiver_stage()
    screen = panels["screen"]
    screen.refresh(40.3)
    image = screen.image
    assert image.get_left()[0] == pytest.approx(rl.PICTURE.left) and image.get_right()[0] == pytest.approx(rl.PICTURE.right)
    assert image.get_top()[1] == pytest.approx(rl.PICTURE.top) and image.get_bottom()[1] == pytest.approx(rl.PICTURE.bottom)
    x, y = screen.spot.get_center()[:2]
    assert x == pytest.approx(float(rl.X_AXIS(float(tv.beam_x(40.3)))))
    assert y == pytest.approx(float(rl.row_axis(tv.rows)(float(tv.beam_y(40.3)))))
    assert screen.model is tv and screen.t_start == -math.inf


def test_a_recorder_appears_in_the_empty_slot_when_it_comes_on():
    stations, tuner, tv, panels = receiver_stage(since=30.0)
    dial = panels["dial"]
    assert {"carrier2", "carrier3", "carrier4", "carrier5"} <= set(dial.carriers)
    assert dial.carrier_tip("carrier3", 29.0)[1] == pytest.approx(dial.floor_y)          # nothing there yet
    assert dial.carrier_tip("carrier3", 40.02)[1] > dial.floor_y + 0.5 * dial.full
    dial.refresh(29.0)
    assert dial.bands["band3"].shape.get_fill_opacity() == 0.0
    dial.refresh(40.0)
    assert dial.bands["band3"].shape.get_fill_opacity() > 0.0
    note = panels["recorder"]
    assert note.texts[0].get_center()[0] == pytest.approx(dial.slots[3].cx)
    assert stations[3].signal.picture == POST and stations[0].signal.picture == RAMP


@pytest.mark.parametrize("since", [None, 12.0])
def test_the_receiver_stage_is_lint_clean_while_it_runs_and_while_it_tunes(since):
    stations, tuner, tv, panels = receiver_stage(since)
    tuner.tune(10.0, 4, over=3.0)
    tuner.tune(20.0, 3, over=3.0)
    panels["tuned"].show_outline(1.0)
    if since is None:
        panels["recorder"].set_presence(0.0)
    for tau in (0.0, 3.3, 9.99, 11.5, 13.0, 20.2, 21.7, 30.0):
        assert qa.lint(refresh(panels, tau)) == [], tau


# ------------------------------------------------------------------ the hook

def test_the_opening_shows_the_signal_and_then_the_same_line_as_a_wave_in_the_same_place():
    tv = rp.raster(LINES)
    panels = rp.hook_panels(tv, rf.Carrier(tv, cycles=30.0), "Sending the picture through the air",
                            "Analog video from the ground up \u00b7 Appendix C")
    assert panels["crt"].model is tv and panels["wire"].model is tv
    wire, air = panels["wire"], panels["air"]
    assert wire.box == air.box == rl.HOOK_PLOT and wire.time_axis is air.time_axis is rl.HOOK_AXIS
    assert style.baseline_y(wire.heading) == pytest.approx(style.baseline_y(air.heading)) == pytest.approx(rl.HOOK_HEADING_Y)
    air.set_presence(0.0)
    for tau in (0.0, 1.3, 7.7):
        assert qa.lint(refresh(panels, tau)) == [], tau
    wire.set_presence(0.0)
    air.set_presence(1.0)
    assert qa.lint(refresh(panels, 3.2)) == []
    title = panels["video_title"]
    assert max(t.get_right()[0] for t in title.static) <= layout.SAFE_X
