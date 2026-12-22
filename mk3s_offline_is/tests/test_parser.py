"""Tests for strict G-code parser, modal tracking, G92 E resets, and Prusa LA10/LA15 M900."""

import pytest

from mk3s_is.config import MachineConfig
from mk3s_is.format_ist import EventCode
from mk3s_is.gcode_parser import UnsupportedGcodeError, parse_gcode_text


def test_modal_state_and_g92_cumulative_e():
    gcode = (
        "G21\n"
        "G90\n"
        "M83\n"
        "M221 S95\n"
        "M204 S1500 T1250\n"
        "M205 X8.0 Z0.4 E4.5\n"
        "G1 X10 Y20 Z0.2 F1200\n"
        "G1 X20 E1.0\n"
        "G92 E0\n"
        "G1 X30 E2.0\n"
        "M82\n"
        "G1 X40 E3.0\n"
        "G92 E0\n"
        "G1 X50 E1.0\n"
    )
    res = parse_gcode_text(gcode, MachineConfig(), split_start_end=False)
    assert res.end_pos[0] == pytest.approx(50.0)
    assert res.end_pos[1] == pytest.approx(20.0)
    assert res.end_pos[2] == pytest.approx(0.2)
    # G1 X20 E1 (M83: dE=1, logE=1); G92 E0 (logE=0); G1 X30 E2 (M83: dE=2, logE=2);
    # M82; G1 X40 E3 (abs: dE=3-2=1, logE=3); G92 E0 (logE=0); G1 X50 E1 (abs: dE=1, logE=1).
    # Total raw E = 1 + 2 + 1 + 1 = 5.0, scaled by M221 S95 => 4.75
    assert res.net_extrusion_mm == pytest.approx(4.75)
    # M205 X8.0 without Y sets both X and Y jerk to 8.0 (Prusa Marlin_main.cpp:L6215)
    assert res.moves[-1].max_jerk == (8.0, 8.0, 0.4, 4.5)


def test_prusa_la10compat_ignores_fallback_after_la15():
    gcode = (
        "M900 K0.04 ; LA 1.5\n"
        "M900 K18 ; LA 1.0 fallback\n"
        ";LAYER_CHANGE\n"
        "G1 X10 E0.5 F1800\n"
    )
    res = parse_gcode_text(gcode, MachineConfig(), split_start_end=True)
    assert res.initial_pa_k == pytest.approx(0.04)
    assert res.moves[0].pa_k == pytest.approx(0.04)
    assert any("Ignored LA 1.0 fallback" in n for n in res.notes)


def test_body_events_and_comment_stripping():
    gcode = (
        ";LAYER_CHANGE\n"
        "G1 F9600;_WIPE\n"
        "G1 X.5 Y-.2 E.04016\n"
        "M104 S200.5\n"
        "M140 S60\n"
        "M106 S127.5\n"
        "M73 P12 R25 Q12 S27\n"
        "M107\n"
        "G4 P50\n"
        ";TYPE:Custom\n"
        "M84\n"
    )
    res = parse_gcode_text(gcode, MachineConfig(), split_start_end=True)
    assert res.moves[0].end_pos[:2] == pytest.approx((0.5, -0.2))
    assert res.moves[0].feedrate_mm_s == pytest.approx(160.0)
    codes = [(e.record.code, e.record.param16) for e in res.events]
    assert codes == [
        (EventCode.SET_HOTEND_TEMP, 2005),
        (EventCode.SET_BED_TEMP, 600),
        (EventCode.SET_FAN_SPEED, 128),
        (EventCode.PROGRESS_PCT, 12),
        (EventCode.PROGRESS_REM_MIN, 25),
        (EventCode.SET_FAN_SPEED, 0),
        (EventCode.DWELL_MS, 50),
    ]
    assert len(res.end_lines) == 2


@pytest.mark.parametrize("bad_line,line_no", [
    ("G1 X10 F1000\nM600\n", 2),
    ("G1 X10 F1000\nG2 X20 Y10 I5 J0\n", 2),
    ("G1 X10 F1000\nG3 X20 Y10 I5 J0\n", 2),
    ("G1 X10 F1000\nM999\n", 2),
    ("G1 X10 F1000\nG20\n", 2),
])
def test_strict_error_with_line_number_on_unsupported_body_cmd(bad_line: str, line_no: int):
    with pytest.raises(UnsupportedGcodeError) as exc_info:
        parse_gcode_text(bad_line, MachineConfig(), split_start_end=False)
    assert exc_info.value.line_no == line_no
