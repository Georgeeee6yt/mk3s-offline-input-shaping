"""Exact 2nd-order damped spring-damper vibration simulator and low-speed quantization analyzer."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, List, Tuple

import numpy as np

from .config import MachineConfig, ShaperConfig
from .format_ist import DecodedIst
from .gcode_parser import parse_gcode_text
from .planner import plan_trajectory
from .pressure_advance import quantize_axis_to_steps, shape_and_sample


def exact_zoh_matrices(freq_hz: float, zeta: float, dt_s: float) -> Tuple[np.ndarray, np.ndarray]:
    """Exact ZOH discretization of base-excited damped oscillator.

    Equation: x'' + 2*zeta*wn*(x' - u') + wn^2*(x - u) = 0
    Derivative-free state y = [x, x' - 2*zeta*wn*u]^T:
      y' = A y + B u,  A = [[0, 1], [-wn^2, -2*zeta*wn]],  B = [2*zeta*wn, wn^2*(1 - 4*zeta^2)]
    """
    wn = 2.0 * math.pi * freq_hz
    sigma = zeta * wn
    wd = wn * math.sqrt(1.0 - zeta * zeta)
    e = math.exp(-sigma * dt_s)
    c = math.cos(wd * dt_s)
    s = math.sin(wd * dt_s)
    phi = np.array(
        [
            [e * (c + (sigma / wd) * s), e * (s / wd)],
            [-wn * wn * e * (s / wd), e * (c - (sigma / wd) * s)],
        ],
        dtype=np.float64,
    )
    a_inv = np.array([[-2.0 * sigma, -1.0], [wn * wn, 0.0]], dtype=np.float64) / (wn * wn)
    b = np.array([2.0 * sigma, wn * wn * (1.0 - 4.0 * zeta * zeta)], dtype=np.float64)
    gamma = a_inv @ (phi - np.eye(2)) @ b
    return phi, gamma


def simulate_base_excited(u: np.ndarray, freq_hz: float, zeta: float, dt_s: float) -> np.ndarray:
    """Simulate carriage position x(t) driven by base command position u(t) starting at rest."""
    phi, gamma = exact_zoh_matrices(freq_hz, zeta, dt_s)
    u0 = float(u[0])
    sigma = zeta * 2.0 * math.pi * freq_hz
    # Start in equilibrium at u0: x = u0, x' = 0 => y2 = -2*sigma*u0
    y0 = u0
    y1 = -2.0 * sigma * u0
    p00, p01 = float(phi[0, 0]), float(phi[0, 1])
    p10, p11 = float(phi[1, 0]), float(phi[1, 1])
    g0, g1 = float(gamma[0]), float(gamma[1])

    x = np.empty_like(u, dtype=np.float64)
    x[0] = y0
    for i in range(len(u) - 1):
        ui = float(u[i])
        ny0 = p00 * y0 + p01 * y1 + g0 * ui
        ny1 = p10 * y0 + p11 * y1 + g1 * ui
        y0, y1 = ny0, ny1
        x[i + 1] = y0
    return x


def simulate_base_excited_batch(u_batch: np.ndarray, freq_hz: float, zeta: float, dt_s: float) -> np.ndarray:
    """Vectorized base-excited oscillator simulation for shape (n_series, n_samples)."""
    phi, gamma = exact_zoh_matrices(freq_hz, zeta, dt_s)
    sigma = zeta * 2.0 * math.pi * freq_hz
    y0 = u_batch[:, 0].astype(np.float64, copy=True)
    y1 = -2.0 * sigma * y0
    p00, p01 = float(phi[0, 0]), float(phi[0, 1])
    p10, p11 = float(phi[1, 0]), float(phi[1, 1])
    g0, g1 = float(gamma[0]), float(gamma[1])

    x = np.empty_like(u_batch, dtype=np.float64)
    x[:, 0] = y0
    for i in range(u_batch.shape[1] - 1):
        ui = u_batch[:, i]
        ny0 = p00 * y0 + p01 * y1 + g0 * ui
        ny1 = p10 * y0 + p11 * y1 + g1 * ui
        y0, y1 = ny0, ny1
        x[:, i + 1] = y0
    return x


def reconstruct_mcu_step_waveform(
    deltas_axis: np.ndarray,
    start_steps: int,
    steps_per_mm: float,
    slot_us: int,
    dt_sim_s: float = 50e-6,
    post_hold_s: float = 0.25,
) -> Tuple[np.ndarray, np.ndarray]:
    """Reconstruct uniformly spaced MCU step pulse staircase from decoded .ist axis deltas.

    In each slot k of length dt_slot, |d| steps of sign(d) are placed evenly at
    t = k*dt_slot + (j + 0.5)*dt_slot/|d| (zero DC timing shift).
    """
    dt_slot = slot_us * 1e-6
    sub = max(1, int(round(dt_slot / dt_sim_s)))
    dt_actual = dt_slot / sub
    n_slots = len(deltas_axis)
    n_hold = int(round(post_hold_s / dt_actual))
    n_total = n_slots * sub + n_hold + 1

    step_events = np.zeros(n_total, dtype=np.int64)
    step_events[0] = int(start_steps)

    nz_slots = np.flatnonzero(deltas_axis != 0)
    for k in nz_slots:
        d = int(deltas_axis[k])
        sgn = 1 if d > 0 else -1
        count = abs(d)
        base = k * sub
        for j in range(count):
            offset = int(round((j + 0.5) * sub / count))
            idx = base + offset
            if idx >= n_total:
                idx = n_total - 1
            step_events[idx] += sgn

    u_mm = np.cumsum(step_events, dtype=np.int64) / float(steps_per_mm)
    t_sim = np.arange(n_total, dtype=np.float64) * dt_actual
    return t_sim, u_mm


@dataclass
class CornerSimResult:
    freq_sys_hz: float
    unshaped_peak_vib_mm: float
    shaped_peak_vib_mm: float
    reduction_pct: float
    unshaped_cont_peak_vib_mm: float
    shaped_cont_peak_vib_mm: float
    cont_reduction_pct: float
    t_sim: np.ndarray
    u_unshaped: np.ndarray
    x_unshaped: np.ndarray
    u_shaped: np.ndarray
    x_shaped: np.ndarray


def build_corner_test_gcode(
    leg_mm: float = 40.0,
    speed_mm_s: float = 100.0,
    accel_mm_s2: float = 2500.0,
    jerk_mm_s: float = 8.0,
) -> str:
    """Build a crisp 90-degree X->Y corner test G-code (starts/ends at rest)."""
    f = speed_mm_s * 60.0
    return (
        "G21\n"
        "G90\n"
        "M83\n"
        f"M201 X{accel_mm_s2} Y{accel_mm_s2} Z200 E5000\n"
        f"M203 X200 Y200 Z12 E120\n"
        f"M204 S{accel_mm_s2} T{accel_mm_s2}\n"
        f"M205 X{jerk_mm_s} Y{jerk_mm_s} Z0.4 E4.5\n"
        "M900 K0.04\n"
        f"G1 X{leg_mm:.3f} Y0.000 E{leg_mm * 0.04:.5f} F{f:.1f}\n"
        f"G1 X{leg_mm:.3f} Y{leg_mm:.3f} E{leg_mm * 0.04:.5f} F{f:.1f}\n"
    )


def run_corner_vibration_suite(
    shaper_freq_hz: float = 40.0,
    zeta: float = 0.1,
    sys_freqs_hz: Tuple[float, ...] = (36.0, 40.0, 44.0),
    slot_us: int = 1000,
    accel_mm_s2: float = 2500.0,
    speed_mm_s: float = 100.0,
    jerk_mm_s: float = 8.0,
    dt_sim_s: float = 50e-6,
) -> Tuple[List[CornerSimResult], dict]:
    """Run 90-degree corner simulation comparing unshaped vs ZV shaped (1 ms quantized .ist)."""
    gcode = build_corner_test_gcode(
        leg_mm=40.0, speed_mm_s=speed_mm_s, accel_mm_s2=accel_mm_s2, jerk_mm_s=jerk_mm_s
    )
    machine = MachineConfig()
    parsed = parse_gcode_text(gcode, machine, split_start_end=False)
    traj = plan_trajectory(parsed)

    cfg_none = ShaperConfig(
        type_x="none", type_y="none", freq_x=shaper_freq_hz, freq_y=shaper_freq_hz,
        zeta_x=zeta, zeta_y=zeta, pa_smooth_time=0.02, slot_us=slot_us
    )
    cfg_zv = ShaperConfig(
        type_x="zv", type_y="zv", freq_x=shaper_freq_hz, freq_y=shaper_freq_hz,
        zeta_x=zeta, zeta_y=zeta, pa_smooth_time=0.02, slot_us=slot_us
    )

    s_none = shape_and_sample(traj, machine.steps_per_mm, cfg_none)
    s_zv = shape_and_sample(traj, machine.steps_per_mm, cfg_zv)

    # Reconstruct MCU quantized X-axis command waveforms (X stops cleanly at corner!)
    t_un, u_un_x = reconstruct_mcu_step_waveform(
        s_none.deltas_xyez[:, 0], int(s_none.cum_steps[0, 0]), machine.steps_per_mm[0], slot_us, dt_sim_s, 0.25
    )
    t_zv, u_zv_x = reconstruct_mcu_step_waveform(
        s_zv.deltas_xyez[:, 0], int(s_zv.cum_steps[0, 0]), machine.steps_per_mm[0], slot_us, dt_sim_s, 0.25
    )

    # Align lengths (ZV is slightly longer by Td/2)
    n_len = max(len(t_un), len(t_zv))
    dt_act = slot_us * 1e-6 / max(1, int(round(slot_us * 1e-6 / dt_sim_s)))
    t_sim = np.arange(n_len, dtype=np.float64) * dt_act
    if len(u_un_x) < n_len:
        u_un_x = np.pad(u_un_x, (0, n_len - len(u_un_x)), mode="edge")
    if len(u_zv_x) < n_len:
        u_zv_x = np.pad(u_zv_x, (0, n_len - len(u_zv_x)), mode="edge")

    # Continuous reference waveforms on the same grid
    t_rel_un = t_sim - s_none.t_pad_pre_s
    t_rel_zv = t_sim - s_zv.t_pad_pre_s
    u_cont_un = traj.eval_axis_pos(t_rel_un, 0)
    u_cont_zv = np.zeros_like(t_sim)
    for amp, delay in zip(s_zv.aligned_shapers.kernels[0].amps, s_zv.aligned_shapers.kernels[0].times):
        u_cont_zv += amp * traj.eval_axis_pos(t_rel_zv - delay, 0)

    # Residual vibration window: strictly AFTER X finishes commanding its final move
    t_corner_un = s_none.t_pad_pre_s + float(traj.seg_t1[0]) + 0.001
    t_corner_zv = (
        s_zv.t_pad_pre_s
        + float(traj.seg_t1[0])
        + s_zv.aligned_shapers.kernels[0].duration_s
        + 0.001
    )
    mask_un = t_sim >= t_corner_un
    mask_zv = t_sim >= t_corner_zv

    results: List[CornerSimResult] = []
    for f_sys in sys_freqs_hz:
        x_un = simulate_base_excited(u_un_x, f_sys, zeta, dt_act)
        x_zv = simulate_base_excited(u_zv_x, f_sys, zeta, dt_act)
        pk_un = float(np.max(np.abs(x_un[mask_un] - u_un_x[mask_un])))
        pk_zv = float(np.max(np.abs(x_zv[mask_zv] - u_zv_x[mask_zv])))
        red = (1.0 - pk_zv / pk_un) * 100.0 if pk_un > 0 else 100.0

        xc_un = simulate_base_excited(u_cont_un, f_sys, zeta, dt_act)
        xc_zv = simulate_base_excited(u_cont_zv, f_sys, zeta, dt_act)
        pkc_un = float(np.max(np.abs(xc_un[mask_un] - u_cont_un[mask_un])))
        pkc_zv = float(np.max(np.abs(xc_zv[mask_zv] - u_cont_zv[mask_zv])))
        redc = (1.0 - pkc_zv / pkc_un) * 100.0 if pkc_un > 0 else 100.0

        results.append(
            CornerSimResult(
                freq_sys_hz=f_sys,
                unshaped_peak_vib_mm=pk_un,
                shaped_peak_vib_mm=pk_zv,
                reduction_pct=red,
                unshaped_cont_peak_vib_mm=pkc_un,
                shaped_cont_peak_vib_mm=pkc_zv,
                cont_reduction_pct=redc,
                t_sim=t_sim,
                u_unshaped=u_un_x,
                x_unshaped=x_un,
                u_shaped=u_zv_x,
                x_shaped=x_zv,
            )
        )

    meta = {
        "traj": traj,
        "s_none": s_none,
        "s_zv": s_zv,
        "t_corner_un": t_corner_un,
        "t_corner_zv": t_corner_zv,
        "dt_act": dt_act,
        "leg_mm": 40.0,
        "speed_mm_s": speed_mm_s,
        "accel_mm_s2": accel_mm_s2,
        "jerk_mm_s": jerk_mm_s,
    }
    return results, meta


@dataclass
class LowSpeedSweepPoint:
    speed_mm_s: float
    slot_us: int
    max_pos_err_um: float
    rms_pos_err_um: float
    cont_max_pos_err_um: float
    cont_rms_pos_err_um: float
    res_vib_peak_um: float
    step_interval_jitter_ratio: float
    res_vib_rms_um: float = 0.0
    reversal_count: int = 0
    endpoint_err_steps: int = 0


def run_low_speed_quantization_sweep(
    speeds_mm_s: np.ndarray | None = None,
    slot_us_list: Tuple[int, ...] = (1000, 500),
    steps_per_mm: float = 100.0,
    res_freq_hz: float = 40.0,
    zeta: float = 0.1,
    duration_s: float = 0.5,
    dt_sim_s: float = 25e-6,
) -> Dict[int, List[LowSpeedSweepPoint]]:
    """Quantify quantization position error and 40 Hz beat vibration across 5–25 mm/s."""
    if speeds_mm_s is None:
        speeds_mm_s = np.round(np.arange(5.0, 25.001, 0.2), 3)

    out: Dict[int, List[LowSpeedSweepPoint]] = {}
    for slot_us in slot_us_list:
        dt_slot = slot_us * 1e-6
        n_slots = int(round(duration_s / dt_slot))
        t_edges = np.arange(n_slots + 1, dtype=np.float64) * dt_slot
        pts: List[LowSpeedSweepPoint] = []
        for v in speeds_mm_s:
            v_f = float(v)
            ideal_edges = v_f * t_edges
            cum_steps = np.rint(ideal_edges * steps_per_mm).astype(np.int64)
            deltas = np.diff(cum_steps)

            # Error at slot boundaries
            err_edges_um = (cum_steps / steps_per_mm - ideal_edges) * 1e3
            max_err = float(np.max(np.abs(err_edges_um)))
            rms_err = float(np.sqrt(np.mean(err_edges_um ** 2)))

            # Reconstruct continuous evenly-spread MCU step waveform
            t_sim, u_sim = reconstruct_mcu_step_waveform(
                deltas, 0, steps_per_mm, slot_us, dt_sim_s=dt_sim_s, post_hold_s=0.0
            )
            ideal_sim = v_f * t_sim
            err_cont_um = (u_sim - ideal_sim) * 1e3
            c_max = float(np.max(np.abs(err_cont_um)))
            c_rms = float(np.sqrt(np.mean(err_cont_um ** 2)))

            # Steady-state vibration excitation at 40 Hz, zeta=0.1 (measure second half of run)
            x_sim = simulate_base_excited(u_sim, res_freq_hz, zeta, float(t_sim[1] - t_sim[0]))
            half_idx = len(t_sim) // 2
            vib_um = (x_sim[half_idx:] - ideal_sim[half_idx:]) * 1e3
            vib_peak_um = float(np.max(np.abs(vib_um)))
            vib_rms_um = float(np.sqrt(np.mean(vib_um ** 2)))

            # Inter-step interval jitter ratio (max / min gap between consecutive pulses)
            step_times = []
            for k in np.flatnonzero(deltas > 0):
                cnt = int(deltas[k])
                for j in range(cnt):
                    step_times.append(k * dt_slot + (j + 0.5) * dt_slot / cnt)
            if len(step_times) >= 3:
                isi = np.diff(step_times)
                jitter_ratio = float(np.max(isi) / np.min(isi))
            else:
                jitter_ratio = 1.0

            pts.append(
                LowSpeedSweepPoint(
                    speed_mm_s=v_f,
                    slot_us=slot_us,
                    max_pos_err_um=max_err,
                    rms_pos_err_um=rms_err,
                    cont_max_pos_err_um=c_max,
                    cont_rms_pos_err_um=c_rms,
                    res_vib_peak_um=vib_peak_um,
                    step_interval_jitter_ratio=jitter_ratio,
                    res_vib_rms_um=vib_rms_um,
                    reversal_count=int(np.sum(deltas < 0)),
                    endpoint_err_steps=abs(int(cum_steps[-1] - round(ideal_edges[-1] * steps_per_mm))),
                )
            )
        out[slot_us] = pts
    return out


def run_speed_quantization_comparison(
    speeds_mm_s: np.ndarray | None = None,
    dither_modes: Tuple[str, ...] = ("none", "hp_tpdf", "hp_errfb"),
    slot_us: int = 1000,
    steps_per_mm: float = 100.0,
    res_freq_hz: float = 40.0,
    zeta: float = 0.1,
    duration_s: float = 0.5,
    dt_sim_s: float = 50e-6,
    seed: int = 12345,
) -> Dict[str, List[LowSpeedSweepPoint]]:
    """Vectorized 5–200 mm/s beat-frequency comparison across rounding/dither modes."""
    if speeds_mm_s is None:
        speeds_mm_s = np.round(np.arange(5.0, 200.001, 0.2), 3)

    dt_slot = slot_us * 1e-6
    sub = max(1, int(round(dt_slot / dt_sim_s)))
    dt_act = dt_slot / sub
    n_slots = int(round(duration_s / dt_slot))
    t_edges = np.arange(n_slots + 1, dtype=np.float64) * dt_slot
    n_tot = n_slots * sub + 1
    t_sim = np.arange(n_tot, dtype=np.float64) * dt_act
    half_idx = n_tot // 2
    n_sp = len(speeds_mm_s)

    out: Dict[str, List[LowSpeedSweepPoint]] = {}
    batch_size = 128

    for mode in dither_modes:
        pts: List[LowSpeedSweepPoint] = []
        for b0 in range(0, n_sp, batch_size):
            b1 = min(n_sp, b0 + batch_size)
            sp_chunk = speeds_mm_s[b0:b1]
            nb = len(sp_chunk)
            u_batch = np.zeros((nb, n_tot), dtype=np.float64)
            meta = []
            for j, v in enumerate(sp_chunk):
                v_f = float(v)
                ideal_edges = v_f * t_edges
                ideal_steps = ideal_edges * steps_per_mm
                cum_steps = quantize_axis_to_steps(ideal_steps, dither_mode=mode, seed=seed)
                deltas = np.diff(cum_steps)

                err_edges_um = (cum_steps / steps_per_mm - ideal_edges) * 1e3
                max_err = float(np.max(np.abs(err_edges_um)))
                rms_err = float(np.sqrt(np.mean(err_edges_um ** 2)))
                end_err = abs(int(cum_steps[-1] - round(float(ideal_steps[-1]))))
                rev_cnt = int(np.sum(deltas < 0))

                # Fast zero-bias waveform reconstruction
                ev = np.zeros(n_tot, dtype=np.int64)
                for k in np.flatnonzero(deltas != 0):
                    d = int(deltas[k])
                    sgn = 1 if d > 0 else -1
                    cnt = abs(d)
                    base = k * sub
                    for jj in range(cnt):
                        idx = base + int(round((jj + 0.5) * sub / cnt))
                        if idx >= n_tot:
                            idx = n_tot - 1
                        ev[idx] += sgn
                u_batch[j] = np.cumsum(ev, dtype=np.int64) / float(steps_per_mm)
                meta.append((v_f, max_err, rms_err, end_err, rev_cnt))

            x_batch = simulate_base_excited_batch(u_batch, res_freq_hz, zeta, dt_act)
            for j, (v_f, max_err, rms_err, end_err, rev_cnt) in enumerate(meta):
                ideal_sim = v_f * t_sim
                err_c = (u_batch[j] - ideal_sim) * 1e3
                c_max = float(np.max(np.abs(err_c)))
                c_rms = float(np.sqrt(np.mean(err_c ** 2)))
                vib_um = (x_batch[j, half_idx:] - ideal_sim[half_idx:]) * 1e3
                v_pk = float(np.max(np.abs(vib_um)))
                v_rms = float(np.sqrt(np.mean(vib_um ** 2)))
                pts.append(
                    LowSpeedSweepPoint(
                        speed_mm_s=v_f,
                        slot_us=slot_us,
                        max_pos_err_um=max_err,
                        rms_pos_err_um=rms_err,
                        cont_max_pos_err_um=c_max,
                        cont_rms_pos_err_um=c_rms,
                        res_vib_peak_um=v_pk,
                        step_interval_jitter_ratio=1.0,
                        res_vib_rms_um=v_rms,
                        reversal_count=rev_cnt,
                        endpoint_err_steps=end_err,
                    )
                )
        out[mode] = pts
    return out
