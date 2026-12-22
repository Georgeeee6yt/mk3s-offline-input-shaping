"""End-to-end tests verifying all 6 M1 acceptance criteria."""

import os
from pathlib import Path

import numpy as np
import pytest

from mk3s_is.config import MachineConfig, ShaperConfig
from mk3s_is.format_ist import read_ist_file
from mk3s_is.gcode_parser import parse_gcode_file, parse_gcode_text
from mk3s_is.planner import plan_trajectory
from mk3s_is.report import compute_file_metrics
from mk3s_is.sampler import build_ist_and_wrapper
from mk3s_is.simulator import run_corner_vibration_suite, run_low_speed_quantization_sweep

# Optional real-file end-to-end test: point MK3S_REAL_GCODE at a sliced
# Single_V4_020_OverhangFix.gcode, or drop it next to this test file.
REAL_GCODE = Path(
    os.environ.get(
        "MK3S_REAL_GCODE",
        Path(__file__).resolve().parent / "Single_V4_020_OverhangFix.gcode",
    )
)


def test_m1_criteria_3_and_4_corner_vibration_reduction():
    """M1 #3 (>= 90% residual vibration reduction at 40 Hz with 1 ms .ist playback) & #4 (±10%)."""
    results, _ = run_corner_vibration_suite(
        shaper_freq_hz=40.0, zeta=0.1, sys_freqs_hz=(36.0, 40.0, 44.0), slot_us=1000
    )
    by_f = {int(round(r.freq_sys_hz)): r for r in results}
    assert by_f[40].reduction_pct >= 90.0, f"40 Hz reduction was {by_f[40].reduction_pct:.2f}%"
    # ±10% deviations should still show substantial attenuation (~86%)
    assert by_f[36].reduction_pct >= 80.0
    assert by_f[44].reduction_pct >= 80.0


def test_m1_criterion_6_low_speed_quantization_bounded():
    """M1 #6: Quantify 5–25 mm/s error and verify ±0.5 step bound at slot boundaries."""
    sweep = run_low_speed_quantization_sweep(
        speeds_mm_s=np.array([5.0, 5.4, 10.4, 15.0, 20.4, 25.0]),
        slot_us_list=(1000, 500),
        steps_per_mm=100.0,
        res_freq_hz=40.0,
        zeta=0.1,
    )
    for slot_us in (1000, 500):
        pts = sweep[slot_us]
        assert max(p.max_pos_err_um for p in pts) <= 5.001  # ±0.5 step = ±5 µm
        assert all(p.res_vib_peak_um > 0.0 for p in pts)
    # 0.5 ms slots must have smaller or equal worst-case beat excitation than 1 ms slots
    vib_1ms = max(p.res_vib_peak_um for p in sweep[1000])
    vib_05ms = max(p.res_vib_peak_um for p in sweep[500])
    assert vib_05ms <= vib_1ms + 1e-3


def test_m1_criteria_1_2_5_synthetic_suite(tmp_path: Path):
    """M1 #1, #2, #5 on synthetic multi-move G-code (square + diagonal + retract + Z hop + temp/fan)."""
    gcode = (
        ";LAYER_CHANGE\n"
        "G21\nG90\nM83\n"
        "M201 X2500 Y2500 Z200 E5000\n"
        "M203 X200 Y200 Z12 E120\n"
        "M204 S2500 T2500\n"
        "M205 X10 Y10 Z0.4 E4.5\n"
        "M900 K0.04\n"
        "G1 Z0.2 F720\n"
        "G1 X10 Y10 F12000\n"
        "M106 S128\n"
        "G1 X60 Y10 E2.5 F6000\n"
        "G1 X60 Y60 E2.5 F6000\n"
        "G1 X10 Y60 E2.5 F6000\n"
        "G1 X10 Y10 E2.5 F6000\n"
        "G1 E-0.8 F2100\n"
        "G1 Z0.6 F720\n"
        "G1 X80 Y80 F12000\n"
        "G1 Z0.4 F720\n"
        "G1 E0.8 F1500\n"
        "M104 S205\n"
        "G1 X100 Y100 E1.2 F4800\n"
        "M107\n"
        ";TYPE:Custom\n"
        "M84\n"
    )
    in_file = tmp_path / "synth.gcode"
    in_file.write_text(gcode, encoding="utf-8")
    out_ist = tmp_path / "synth.ist"
    out_wrap = tmp_path / "synth_is.gcode"

    machine = MachineConfig()
    cfg = ShaperConfig(type_x="zv", type_y="zv", freq_x=40.0, freq_y=40.0, pa_smooth_time=0.02)
    parsed = parse_gcode_file(in_file, machine, split_start_end=True)
    traj = plan_trajectory(parsed)
    sampled, _ = build_ist_and_wrapper(parsed, traj, machine, cfg, out_ist, out_wrap)
    decoded = read_ist_file(out_ist, expected_model="MK3S", expected_steps_per_mm=machine.steps_per_mm)
    m = compute_file_metrics(parsed, traj, sampled, decoded, out_ist, machine)

    assert all(abs(v) <= 1 for v in m.endpoint_error_steps.values())
    assert m.extrusion_error_pct < 0.1
    assert m.overflow_count == 0
    assert m.block_start_mismatch_count == 0
    for ax in ("X", "Y", "Z", "E"):
        assert m.cont_peak_vel_mm_s[ax] <= m.max_vel_limits_mm_s[ax] + 1e-2
        assert m.cont_peak_accel_mm_s2[ax] <= m.max_accel_limits_mm_s2[ax] + 1.0
    assert out_wrap.exists()
    assert "M980 synth.ist" in out_wrap.read_text(encoding="utf-8")


@pytest.mark.skipif(not REAL_GCODE.exists(), reason="Real MK3S G-code not staged")
def test_m1_real_gcode_end_to_end(tmp_path: Path):
    """M1 #1, #2, #5 on the user's real PrusaSlicer MK3S G-code."""
    machine = MachineConfig()
    cfg = ShaperConfig(type_x="zv", type_y="zv", freq_x=40.0, freq_y=40.0, pa_smooth_time=0.02)
    parsed = parse_gcode_file(REAL_GCODE, machine, split_start_end=True)
    assert parsed.initial_pa_k == pytest.approx(0.04)
    traj = plan_trajectory(parsed)
    out_ist = tmp_path / "real.ist"
    sampled, _ = build_ist_and_wrapper(parsed, traj, machine, cfg, out_ist)
    decoded = read_ist_file(out_ist, expected_model="MK3S", expected_steps_per_mm=machine.steps_per_mm)
    m = compute_file_metrics(parsed, traj, sampled, decoded, out_ist, machine)

    assert all(abs(v) <= 1 for v in m.endpoint_error_steps.values())
    assert m.extrusion_error_pct < 0.1
    assert m.overflow_count == 0
    assert m.block_start_mismatch_count == 0
    for ax in ("X", "Y", "Z", "E"):
        assert m.cont_peak_vel_mm_s[ax] <= m.max_vel_limits_mm_s[ax] + 1e-2
        assert m.cont_peak_accel_mm_s2[ax] <= m.max_accel_limits_mm_s2[ax] + 1.0
