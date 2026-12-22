"""Tests for high-pass dither quantization (0 endpoint error, 0 reversals, beat suppression)."""

from __future__ import annotations

import numpy as np
import pytest

from mk3s_is.config import MachineConfig, ShaperConfig
from mk3s_is.gcode_parser import parse_gcode_text
from mk3s_is.planner import plan_trajectory
from mk3s_is.pressure_advance import quantize_axis_to_steps, shape_and_sample
from mk3s_is.simulator import (
    build_corner_test_gcode,
    reconstruct_mcu_step_waveform,
    run_speed_quantization_comparison,
    simulate_base_excited,
)


@pytest.mark.parametrize("dither_mode", ["hp_tpdf", "hp_errfb"])
def test_zero_endpoint_and_zero_reversals_unidirectional(dither_mode: str) -> None:
    speeds = [0.2, 0.5, 1.0, 1.4, 2.0, 5.0, 9.6, 10.0, 10.4, 20.4, 50.4, 100.4, 199.6]
    t_edges = np.arange(501, dtype=np.float64) * 1e-3
    for v in speeds:
        x_pos = v * t_edges * 100.0
        q_pos = quantize_axis_to_steps(x_pos, dither_mode=dither_mode, seed=12345)
        assert int(q_pos[0]) == int(round(float(x_pos[0])))
        assert int(q_pos[-1]) == int(round(float(x_pos[-1])))
        assert int(np.sum(np.diff(q_pos) < 0)) == 0, f"Forward reversal at v={v}, mode={dither_mode}"

        x_neg = -x_pos
        q_neg = quantize_axis_to_steps(x_neg, dither_mode=dither_mode, seed=12345)
        assert int(q_neg[0]) == int(round(float(x_neg[0])))
        assert int(q_neg[-1]) == int(round(float(x_neg[-1])))
        assert int(np.sum(np.diff(q_neg) > 0)) == 0, f"Reverse reversal at v={v}, mode={dither_mode}"


@pytest.mark.parametrize("dither_mode", ["hp_tpdf", "hp_errfb"])
def test_multisegment_forward_pause_reverse_exact_endpoints(dither_mode: str) -> None:
    # Build forward ramp + cruise + rest + reverse cruise + rest
    v_fwd = np.concatenate([
        np.linspace(0.0, 100.4, 40),
        np.full(120, 100.4),
        np.linspace(100.4, 0.0, 40),
        np.zeros(30),
        np.linspace(0.0, -50.4, 30),
        np.full(120, -50.4),
        np.linspace(-50.4, 0.0, 30),
        np.zeros(20),
    ])
    x_steps = np.concatenate([[0.0], np.cumsum(v_fwd * 0.1)])  # 100 steps/mm * 1 ms = 0.1
    q = quantize_axis_to_steps(x_steps, dither_mode=dither_mode, seed=777)
    dx = np.diff(x_steps)
    dq = np.diff(q)
    assert int(q[0]) == int(round(float(x_steps[0])))
    assert int(q[-1]) == int(round(float(x_steps[-1])))
    assert not np.any((dx >= 0.0) & (dq < 0))
    assert not np.any((dx <= 0.0) & (dq > 0))
    # Rest segment slots remain exact
    rest_mask = np.abs(dx) == 0.0
    assert np.all(dq[rest_mask] == 0)


def test_beat_frequency_suppression_across_5_to_200() -> None:
    beats = np.array([10.4, 50.4, 100.4, 199.6])
    comp = run_speed_quantization_comparison(
        speeds_mm_s=beats,
        dither_modes=("none", "hp_tpdf", "hp_errfb"),
        slot_us=1000,
        steps_per_mm=100.0,
        res_freq_hz=40.0,
        zeta=0.1,
        duration_s=0.5,
        dt_sim_s=50e-6,
    )
    for mode in ("none", "hp_tpdf", "hp_errfb"):
        assert all(p.endpoint_err_steps == 0 for p in comp[mode])
        assert all(p.reversal_count == 0 for p in comp[mode])

    for p in comp["none"]:
        assert p.res_vib_rms_um > 10.0
        assert p.res_vib_peak_um > 15.0
    for p in comp["hp_tpdf"]:
        assert p.res_vib_rms_um < 3.5
        assert p.res_vib_peak_um < 9.5
    for p in comp["hp_errfb"]:
        assert p.res_vib_rms_um < 2.2
        assert p.res_vib_peak_um < 6.0


@pytest.mark.parametrize("dither_mode", ["hp_tpdf", "hp_errfb"])
def test_corner_zv_reduction_preserved_with_dither(dither_mode: str) -> None:
    machine = MachineConfig()
    parsed = parse_gcode_text(build_corner_test_gcode(), machine, split_start_end=False)
    traj = plan_trajectory(parsed)

    s_none = shape_and_sample(traj, machine.steps_per_mm, ShaperConfig(type_x="none", type_y="none"))
    s_zv = shape_and_sample(
        traj, machine.steps_per_mm, ShaperConfig(type_x="zv", type_y="zv", dither_mode=dither_mode)
    )
    assert int(s_zv.cum_steps[-1, 0]) == int(s_none.cum_steps[-1, 0])
    assert int(s_zv.cum_steps[-1, 1]) == int(s_none.cum_steps[-1, 1])
    assert int(s_zv.cum_steps[-1, 3]) == int(s_none.cum_steps[-1, 3])

    t_un, u_un = reconstruct_mcu_step_waveform(s_none.deltas_xyez[:, 0], int(s_none.cum_steps[0, 0]), 100.0, 1000)
    t_zv, u_zv = reconstruct_mcu_step_waveform(s_zv.deltas_xyez[:, 0], int(s_zv.cum_steps[0, 0]), 100.0, 1000)
    n_len = max(len(t_un), len(t_zv))
    u_un = np.pad(u_un, (0, n_len - len(u_un)), mode="edge")
    u_zv = np.pad(u_zv, (0, n_len - len(u_zv)), mode="edge")
    dt_act = float(t_un[1] - t_un[0])
    t_sim = np.arange(n_len) * dt_act

    t_c_un = s_none.t_pad_pre_s + float(traj.seg_t1[0]) + 0.001
    t_c_zv = s_zv.t_pad_pre_s + float(traj.seg_t1[0]) + s_zv.aligned_shapers.kernels[0].duration_s + 0.001
    xu = simulate_base_excited(u_un, 40.0, 0.1, dt_act)
    xz = simulate_base_excited(u_zv, 40.0, 0.1, dt_act)
    pk_un = float(np.max(np.abs(xu[t_sim >= t_c_un] - u_un[t_sim >= t_c_un])))
    pk_zv = float(np.max(np.abs(xz[t_sim >= t_c_zv] - u_zv[t_sim >= t_c_zv])))
    reduction_pct = (1.0 - pk_zv / pk_un) * 100.0
    assert reduction_pct >= 90.0, f"40 Hz reduction dropped to {reduction_pct:.2f}% for {dither_mode}"
