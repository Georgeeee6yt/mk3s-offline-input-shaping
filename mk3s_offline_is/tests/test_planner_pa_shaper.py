"""Unit tests for look-ahead planner, ZV/MZV/EI shapers, multi-axis alignment, and Hann PA."""

import math

import numpy as np
import pytest

from mk3s_is.config import MachineConfig, ShaperConfig
from mk3s_is.gcode_parser import parse_gcode_text
from mk3s_is.planner import plan_trajectory
from mk3s_is.pressure_advance import shape_and_sample
from mk3s_is.shaper import (
    build_aligned_shapers,
    get_shaper,
    theoretical_residual_vibration,
)


def test_zv_shaper_matches_analytical_spec():
    k = get_zv = get_shaper("zv", 40.0, 0.1)
    df = math.sqrt(1.0 - 0.1 ** 2)
    K_exp = math.exp(-0.1 * math.pi / df)
    td = 1.0 / (40.0 * df)
    assert sum(k.amps) == pytest.approx(1.0)
    assert k.amps[0] == pytest.approx(1.0 / (1.0 + K_exp))
    assert k.amps[1] == pytest.approx(K_exp / (1.0 + K_exp))
    assert k.times[1] == pytest.approx(0.5 * td)
    assert theoretical_residual_vibration(k, 40.0, 0.1) < 1e-12
    assert theoretical_residual_vibration(k, 36.0, 0.1) == pytest.approx(0.1347, abs=2e-3)
    assert theoretical_residual_vibration(k, 44.0, 0.1) == pytest.approx(0.1305, abs=2e-3)


def test_mzv_and_ei_shapers_normalize_and_attenuate():
    for name in ("mzv", "ei"):
        k = get_shaper(name, 40.0, 0.1)
        assert sum(k.amps) == pytest.approx(1.0)
        assert all(a > 0 for a in k.amps)
        assert theoretical_residual_vibration(k, 40.0, 0.1) < 0.06
        assert theoretical_residual_vibration(k, 36.0, 0.1) < 0.09
        assert theoretical_residual_vibration(k, 44.0, 0.1) < 0.08


def test_different_xy_frequencies_align_centroids():
    cfg = ShaperConfig(type_x="zv", type_y="zv", freq_x=40.0, freq_y=60.0, e_align_mode="centroid")
    al = build_aligned_shapers(cfg)
    assert al.kernels[0].centroid_s == pytest.approx(al.t_ref_s)
    assert al.kernels[1].centroid_s == pytest.approx(al.t_ref_s)
    assert al.kernels[2].centroid_s == pytest.approx(al.t_ref_s)
    assert al.kernels[3].centroid_s == pytest.approx(al.t_ref_s)
    assert al.kernels[1].times[0] > 0.0  # Faster Y axis delayed to match slower X centroid


def test_hann_smoothed_pa_conserves_extrusion_and_respects_e_limits():
    gcode = (
        "G21\nG90\nM83\n"
        "M201 X2500 Y2500 Z200 E5000\n"
        "M204 S2500 T2500\n"
        "M205 X10 Y10 Z0.4 E4.5\n"
        "M900 K0.06\n"
        "G1 X50 Y0 E2.0 F6000\n"
        "G1 X50 Y50 E2.0 F6000\n"
        "G1 E-0.8 F2100\n"
        "G1 X0 Y50 F12000\n"
        "G1 E0.8 F1500\n"
        "G1 X0 Y0 E2.0 F6000\n"
    )
    machine = MachineConfig()
    parsed = parse_gcode_text(gcode, machine, split_start_end=False)
    traj = plan_trajectory(parsed)
    cfg = ShaperConfig(type_x="zv", type_y="zv", freq_x=40.0, freq_y=40.0, pa_smooth_time=0.02)
    sampled = shape_and_sample(traj, machine.steps_per_mm, cfg)

    # PA starts and ends strictly at 0
    assert abs(sampled.pa_offset_at_slots_mm[0]) < 1e-12
    assert abs(sampled.pa_offset_at_slots_mm[-1]) < 1e-12
    # Total net extrusion conserved within <= 1 step
    dec_e = int(sampled.deltas_xyez[:, 2].sum())
    exp_e = int(round(parsed.net_extrusion_mm * machine.steps_per_mm[3]))
    assert abs(dec_e - exp_e) <= 1
    # Smoothed E acceleration well below 5000 mm/s^2 and velocity below 120 mm/s
    assert sampled.e_total_peak_vel_mm_s <= 120.0
    assert sampled.e_total_peak_accel_smooth_mm_s2 <= 5000.0
    # X/Y velocities and interior accelerations strictly within limits
    assert sampled.cont_peak_vel_mm_s[0] <= 200.0 + 1e-6
    assert sampled.cont_peak_vel_mm_s[1] <= 200.0 + 1e-6
    assert sampled.cont_peak_accel_mm_s2[0] <= 2500.0 + 1e-3
    assert sampled.cont_peak_accel_mm_s2[1] <= 2500.0 + 1e-3


def test_retraction_only_does_not_receive_pa_spike():
    gcode = (
        "G21\nG90\nM83\n"
        "M900 K0.08\n"
        "G1 E-1.0 F2100\n"
        "G1 E1.0 F1500\n"
    )
    machine = MachineConfig()
    parsed = parse_gcode_text(gcode, machine, split_start_end=False)
    traj = plan_trajectory(parsed)
    cfg = ShaperConfig(pa_smooth_time=0.02)
    sampled = shape_and_sample(traj, machine.steps_per_mm, cfg)
    assert sampled.pa_peak_offset_mm == 0.0
