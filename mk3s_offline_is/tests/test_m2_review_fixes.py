"""Tests for M2 review fixes: G4 dwell preservation, abundant SAFE_PAUSE_END blocks, and M204 accel override."""

from __future__ import annotations

from pathlib import Path
import numpy as np
import pytest

from mk3s_is.config import MachineConfig, ShaperConfig
from mk3s_is.format_ist import FLAG_SAFE_PAUSE_END, read_ist_file
from mk3s_is.gcode_parser import parse_gcode_text
from mk3s_is.planner import plan_trajectory
from mk3s_is.report import compute_file_metrics
from mk3s_is.sampler import build_ist_and_wrapper


def _build_realistic_multilayer_gcode(n_layers: int = 8) -> str:
    """Realistic MK3S 0.6mm PLA multi-layer part with M201 X1800 Y1200, M204 S1800,
    perimeters, dense zig-zag infill, retractions, Z-hops, and a G4 dwell."""
    lines = [
        ";LAYER_CHANGE",
        "G21",
        "G90",
        "M83",
        "M201 X1800 Y1200 Z200 E5000",
        "M203 X200 Y200 Z12 E120",
        "M204 S1800 T1250",
        "M205 X8.00 Y8.00 Z0.40 E4.50",
        "M900 K0.04",
        "G1 X20 Y20 Z0.2 F12000",
    ]
    z = 0.2
    for layer in range(n_layers):
        z = round(0.2 + layer * 0.2, 3)
        lines.append(f";LAYER:{layer}")
        lines.append(f"G1 Z{z:.3f} F720")
        lines.append("G1 X20 Y20 F12000")
        lines.append("G1 E0.8 F1500")
        lines.append("G1 X60 Y20 E2.0 F4800")
        lines.append("G1 X60 Y60 E2.0 F4800")
        lines.append("G1 X20 Y60 E2.0 F4800")
        lines.append("G1 X20 Y20 E2.0 F4800")
        y = 22.0
        direction = 1
        while y <= 58.0:
            x_end = 58.0 if direction > 0 else 22.0
            lines.append(f"G1 X{x_end:.1f} Y{y:.1f} E1.4 F7200")
            y += 2.0
            if y <= 58.0:
                lines.append(f"G1 X{x_end:.1f} Y{y:.1f} E0.1 F7200")
            direction *= -1
        lines.append("G1 E-0.8 F2100")
        lines.append(f"G1 Z{z + 0.4:.3f} F720")
        lines.append("G1 X20 Y20 F12000")
        if layer == 2:
            lines.append("G4 P250")
    lines.extend([";TYPE:Custom", "M84"])
    return "\n".join(lines) + "\n"


def test_g4_dwell_preserved_in_trajectory_and_ist(tmp_path: Path):
    base_gcode = (
        "G21\nG90\nM83\n"
        "M201 X2500 Y2500 Z200 E5000\n"
        "M204 S2500 T2500\n"
        "M205 X8 Y8 Z0.4 E4.5\n"
        "G1 X20 Y20 Z0.2 F6000\n"
        "G1 X50 Y20 E1.5 F6000\n"
        "{DWELL}"
        "G1 X50 Y50 E1.5 F6000\n"
    )
    machine = MachineConfig()
    cfg = ShaperConfig(type_x="zv", type_y="zv", freq_x=40.0, freq_y=40.0, dither_mode="hp_errfb")

    p0 = parse_gcode_text(base_gcode.format(DWELL=""), machine, split_start_end=False)
    t0 = plan_trajectory(p0)
    s0, h0 = build_ist_and_wrapper(p0, t0, machine, cfg, tmp_path / "no_dwell.ist")

    p1 = parse_gcode_text(base_gcode.format(DWELL="G4 P300\n"), machine, split_start_end=False)
    t1 = plan_trajectory(p1)
    s1, h1 = build_ist_and_wrapper(p1, t1, machine, cfg, tmp_path / "with_dwell.ist")

    assert (t1.total_time_s - t0.total_time_s) >= 0.300
    assert (h1.total_time_slots - h0.total_time_slots) >= 300
    assert h1.end_steps == h0.end_steps

    dec = read_ist_file(tmp_path / "with_dwell.ist", expected_model="MK3S", expected_steps_per_mm=machine.steps_per_mm)
    zero_rows = np.all(dec.motion_deltas == 0, axis=1)
    max_run = cur = 0
    for z in zero_rows:
        cur = cur + 1 if z else 0
        if cur > max_run:
            max_run = cur
    assert max_run >= 250, f"Expected >=250 ms stationary dwell run, got {max_run} ms"


def test_safe_pause_blocks_abundant_on_multilayer_print(tmp_path: Path):
    gcode = _build_realistic_multilayer_gcode(n_layers=8)
    machine = MachineConfig()
    cfg = ShaperConfig(type_x="zv", type_y="zv", freq_x=40.0, freq_y=40.0, dither_mode="hp_errfb")
    parsed = parse_gcode_text(gcode, machine, split_start_end=True)
    traj = plan_trajectory(parsed)
    out_ist = tmp_path / "multi.ist"
    sampled, hdr = build_ist_and_wrapper(parsed, traj, machine, cfg, out_ist)
    dec = read_ist_file(out_ist, expected_model="MK3S", expected_steps_per_mm=machine.steps_per_mm)
    m = compute_file_metrics(parsed, traj, sampled, dec, out_ist, machine)

    assert dec.safe_pause_blocks >= 8, f"Expected >= 8 safe pause blocks, got {dec.safe_pause_blocks}"
    assert all(abs(v) <= 1 for v in m.endpoint_error_steps.values())
    assert m.overflow_count == 0
    assert m.block_start_mismatch_count == 0


def test_accel_xy_override_overrides_m204_and_yields_is_speedup(tmp_path: Path):
    gcode = _build_realistic_multilayer_gcode(n_layers=8)
    cfg = ShaperConfig(type_x="zv", type_y="zv", freq_x=40.0, freq_y=40.0, dither_mode="hp_errfb")

    m_stock = MachineConfig()
    p_stock = parse_gcode_text(gcode, m_stock, split_start_end=True)
    t_stock = plan_trajectory(p_stock)

    m_fast = MachineConfig(accel_xy_override=3500.0)
    p_fast = parse_gcode_text(gcode, m_fast, split_start_end=True)
    t_fast = plan_trajectory(p_fast)
    out_fast = tmp_path / "fast_3500.ist"
    s_fast, _ = build_ist_and_wrapper(p_fast, t_fast, m_fast, cfg, out_fast)
    dec_fast = read_ist_file(out_fast, expected_model="MK3S", expected_steps_per_mm=m_fast.steps_per_mm)
    met_fast = compute_file_metrics(p_fast, t_fast, s_fast, dec_fast, out_fast, m_fast)

    assert met_fast.cont_peak_accel_mm_s2["X"] > 3000.0
    assert met_fast.cont_peak_accel_mm_s2["Y"] > 3000.0
    pct_saved = (1.0 - t_fast.total_time_s / t_stock.total_time_s) * 100.0
    assert pct_saved >= 10.0, f"Expected >= 10% speedup at 3500 mm/s^2, got {pct_saved:.2f}%"
    assert all(abs(v) <= 1 for v in met_fast.endpoint_error_steps.values())
    assert met_fast.overflow_count == 0
