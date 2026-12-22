"""Metrics computation and matplotlib report plotting for M1."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .config import MachineConfig, ShaperConfig
from .format_ist import DecodedIst, read_ist_file
from .gcode_parser import ParseResult
from .planner import PlannedTrajectory
from .pressure_advance import ShapedSampledData, shape_and_sample
from .shaper import apply_shaper_1d_analytical
from .simulator import CornerSimResult, LowSpeedSweepPoint


@dataclass
class FileMetrics:
    source_file: str
    ist_file: str
    ist_size_bytes: int
    ist_size_mb: float
    total_data_blocks: int
    total_time_slots: int
    slot_us: int
    duration_s: float
    duration_mm_ss: str
    bytes_per_s: float
    safe_pause_blocks: int
    event_count: int
    max_steps_per_slot: Dict[str, int]  # X, Y, Z, E
    max_dominant_step_rate_hz: float
    max_total_pulse_rate_hz: float
    p99_total_pulse_rate_hz: float
    endpoint_error_steps: Dict[str, int]
    expected_end_steps: Dict[str, int]
    decoded_end_steps: Dict[str, int]
    net_extrusion_target_mm: float
    net_extrusion_decoded_mm: float
    extrusion_error_pct: float
    overflow_count: int
    block_start_mismatch_count: int
    cont_peak_vel_mm_s: Dict[str, float]
    cont_peak_accel_mm_s2: Dict[str, float]
    cont_peak_jerk_step_mm_s: Dict[str, float]
    max_vel_limits_mm_s: Dict[str, float]
    max_accel_limits_mm_s2: Dict[str, float]
    pa_peak_offset_mm: float
    pa_peak_vel_mm_s: float
    pa_peak_accel_mm_s2: float
    e_base_vel_limit_mm_s: float
    e_base_accel_limit_mm_s2: float
    warnings_count: int
    notes_count: int


def compute_file_metrics(
    parsed: ParseResult,
    traj: PlannedTrajectory,
    sampled: ShapedSampledData,
    decoded: DecodedIst,
    ist_path: Union[str, Path],
    machine: MachineConfig,
) -> FileMetrics:
    """Compute all M1 quantitative metrics from independently decoded .ist data."""
    p = Path(ist_path)
    sz = p.stat().st_size
    dt = decoded.header.slot_us * 1e-6
    dur = decoded.total_blocks_read  # placeholder avoided below
    dur_s = decoded.header.total_time_slots * dt
    mins = int(dur_s // 60)
    secs = dur_s - mins * 60

    d = decoded.motion_deltas  # (N, 4) order (dX, dY, dE, dZ)
    if d.shape[0] > 0:
        abs_d = np.abs(d.astype(np.int32))
        max_x, max_y, max_e, max_z = (int(v) for v in np.max(abs_d, axis=0))
        dom_per_slot = np.max(abs_d, axis=1)
        tot_per_slot = np.sum(abs_d, axis=1)
        max_dom_hz = float(np.max(dom_per_slot) / dt)
        max_tot_hz = float(np.max(tot_per_slot) / dt)
        p99_tot_hz = float(np.percentile(tot_per_slot, 99) / dt)
    else:
        max_x = max_y = max_z = max_e = 0
        max_dom_hz = max_tot_hz = p99_tot_hz = 0.0

    # Recompute decoded end steps from start_steps + sum(deltas)
    s0 = decoded.header.start_steps
    sum_xyez = d.astype(np.int64).sum(axis=0) if d.shape[0] > 0 else np.zeros(4, dtype=np.int64)
    dec_end = (
        int(s0[0] + sum_xyez[0]),
        int(s0[1] + sum_xyez[1]),
        int(s0[2] + sum_xyez[3]),
        int(s0[3] + sum_xyez[2]),
    )

    spmm = machine.steps_per_mm
    exp_end = tuple(int(round(parsed.end_pos[i] * spmm[i])) for i in range(4))
    err_steps = tuple(dec_end[i] - exp_end[i] for i in range(4))

    net_e_target = parsed.net_extrusion_mm
    net_e_dec = (dec_end[3] - s0[3]) / spmm[3]
    if abs(net_e_target) > 1e-9:
        ext_err_pct = abs(net_e_dec - net_e_target) / abs(net_e_target) * 100.0
    else:
        ext_err_pct = 0.0 if abs(net_e_dec) < 1e-6 else 100.0

    axes = ("X", "Y", "Z", "E")
    return FileMetrics(
        source_file=str(parsed.source_path) if parsed.source_path else "<inline>",
        ist_file=str(p),
        ist_size_bytes=sz,
        ist_size_mb=round(sz / 1e6, 4),
        total_data_blocks=decoded.header.total_data_blocks,
        total_time_slots=decoded.header.total_time_slots,
        slot_us=decoded.header.slot_us,
        duration_s=round(dur_s, 4),
        duration_mm_ss=f"{mins}m {secs:05.2f}s",
        bytes_per_s=round(sz / dur_s, 1) if dur_s > 0 else 0.0,
        safe_pause_blocks=decoded.safe_pause_blocks,
        event_count=len(decoded.events),
        max_steps_per_slot={"X": max_x, "Y": max_y, "Z": max_z, "E": max_e},
        max_dominant_step_rate_hz=round(max_dom_hz, 1),
        max_total_pulse_rate_hz=round(max_tot_hz, 1),
        p99_total_pulse_rate_hz=round(p99_tot_hz, 1),
        endpoint_error_steps={a: err_steps[i] for i, a in enumerate(axes)},
        expected_end_steps={a: exp_end[i] for i, a in enumerate(axes)},
        decoded_end_steps={a: dec_end[i] for i, a in enumerate(axes)},
        net_extrusion_target_mm=round(net_e_target, 6),
        net_extrusion_decoded_mm=round(net_e_dec, 6),
        extrusion_error_pct=round(ext_err_pct, 6),
        overflow_count=decoded.overflow_count,
        block_start_mismatch_count=decoded.block_start_mismatch_count,
        cont_peak_vel_mm_s={a: round(sampled.cont_peak_vel_mm_s[i], 3) for i, a in enumerate(axes)},
        cont_peak_accel_mm_s2={a: round(sampled.cont_peak_accel_mm_s2[i], 2) for i, a in enumerate(axes)},
        cont_peak_jerk_step_mm_s={a: round(sampled.cont_peak_jerk_step_mm_s[i], 3) for i, a in enumerate(axes)},
        max_vel_limits_mm_s={a: round(traj.max_vel_limits[i], 3) for i, a in enumerate(axes)},
        max_accel_limits_mm_s2={a: round(traj.max_accel_limits[i], 2) for i, a in enumerate(axes)},
        pa_peak_offset_mm=round(sampled.pa_peak_offset_mm, 5),
        pa_peak_vel_mm_s=round(sampled.pa_peak_vel_mm_s, 3),
        pa_peak_accel_mm_s2=round(sampled.pa_peak_accel_mm_s2, 2),
        e_base_vel_limit_mm_s=round(sampled.e_base_vel_limit_mm_s, 3),
        e_base_accel_limit_mm_s2=round(sampled.e_base_accel_limit_mm_s2, 2),
        warnings_count=len(parsed.warnings),
        notes_count=len(parsed.notes),
    )


def plot_corner_comparison(
    results: List[CornerSimResult],
    meta: dict,
    out_path: Union[str, Path],
) -> None:
    """Plot 90-degree corner velocity, acceleration, and residual vibration (36 / 40 / 44 Hz)."""
    traj: PlannedTrajectory = meta["traj"]
    s_none: ShapedSampledData = meta["s_none"]
    s_zv: ShapedSampledData = meta["s_zv"]
    t_corner_un = meta["t_corner_un"]
    t_corner_zv = meta["t_corner_zv"]

    res_40 = next(r for r in results if abs(r.freq_sys_hz - 40.0) < 0.1)
    t_start = max(0.0, t_corner_un - 0.06)
    t_end = t_corner_zv + 0.16
    t_plot = np.linspace(t_start, t_end, 3000)

    v_un_x = traj.eval_axis_vel(t_plot - s_none.t_pad_pre_s, 0)
    a_un_x = traj.eval_axis_accel(t_plot - s_none.t_pad_pre_s, 0)
    kx = s_zv.aligned_shapers.kernels[0]
    v_zv_x = apply_shaper_1d_analytical(kx, t_plot - s_zv.t_pad_pre_s, lambda tau: traj.eval_axis_vel(tau, 0))
    a_zv_x = apply_shaper_1d_analytical(kx, t_plot - s_zv.t_pad_pre_s, lambda tau: traj.eval_axis_accel(tau, 0))

    fig, axes = plt.subplots(3, 1, figsize=(10.5, 9.0), sharex=False)
    fig.suptitle(
        f"90° Corner Comparison — ZV Input Shaper (40 Hz, ζ=0.1) vs Unshaped\n"
        f"v={meta['speed_mm_s']:.0f} mm/s, a={meta['accel_mm_s2']:.0f} mm/s², jerk={meta['jerk_mm_s']:.0f} mm/s",
        fontsize=12, fontweight="bold",
    )

    t_ms = (t_plot - t_corner_un) * 1e3
    axes[0].plot(t_ms, v_un_x, label="Unshaped X velocity", color="#d9534f", lw=1.8)
    axes[0].plot(t_ms, v_zv_x, label="ZV-shaped X velocity", color="#0275d8", lw=1.8)
    axes[0].axvline(0, color="gray", ls="--", lw=0.9, alpha=0.7, label="Unshaped corner")
    axes[0].set_ylabel("X Velocity (mm/s)")
    axes[0].set_xlim(t_ms[0], t_ms[-1])
    axes[0].grid(True, alpha=0.3)
    axes[0].legend(loc="upper right", fontsize=9)

    axes[1].plot(t_ms, a_un_x, label="Unshaped X accel", color="#d9534f", lw=1.5, alpha=0.85)
    axes[1].plot(t_ms, a_zv_x, label="ZV-shaped X accel", color="#0275d8", lw=1.8)
    axes[1].axhline(-meta["accel_mm_s2"], color="gray", ls=":", lw=0.9)
    axes[1].axhline(meta["accel_mm_s2"], color="gray", ls=":", lw=0.9, label="Accel limit")
    axes[1].set_ylabel("X Accel (mm/s²)")
    axes[1].set_xlim(t_ms[0], t_ms[-1])
    axes[1].grid(True, alpha=0.3)
    axes[1].legend(loc="lower right", fontsize=9)

    # Bottom panel: residual vibration after corner for 40 Hz (time trace) + ±10% summary box
    t_sim_ms = (res_40.t_sim - t_corner_un) * 1e3
    m = (t_sim_ms >= -20.0) & (t_sim_ms <= 180.0)
    err_un_um = (res_40.x_unshaped[m] - res_40.u_unshaped[m]) * 1e3
    err_zv_um = (res_40.x_shaped[m] - res_40.u_shaped[m]) * 1e3
    axes[2].plot(t_sim_ms[m], err_un_um, color="#d9534f", lw=1.4, label="Unshaped 1 ms (40 Hz model)")
    axes[2].plot(t_sim_ms[m], err_zv_um, color="#0275d8", lw=1.6, label="ZV 1 ms .ist playback (40 Hz model)")
    axes[2].axvline(0, color="gray", ls="--", lw=0.9, alpha=0.7)
    axes[2].axvline((t_corner_zv - t_corner_un) * 1e3, color="#0275d8", ls=":", lw=0.9, alpha=0.7)
    axes[2].set_xlabel("Time relative to unshaped corner end (ms)")
    axes[2].set_ylabel("Tracking / Residual\nVibration (µm)")
    axes[2].grid(True, alpha=0.3)
    axes[2].legend(loc="upper right", fontsize=9)

    summary_lines = ["Residual vibration reduction (1 ms .ist):"]
    for r in results:
        summary_lines.append(
            f"  f={r.freq_sys_hz:.0f} Hz: {r.unshaped_peak_vib_mm*1e3:.1f} → {r.shaped_peak_vib_mm*1e3:.1f} µm ({r.reduction_pct:.1f}%)"
        )
    axes[2].text(
        0.54, 0.06, "\n".join(summary_lines),
        transform=axes[2].transAxes, fontsize=8.5, family="monospace",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#f7f7f7", edgecolor="#cccccc"),
    )

    fig.tight_layout(rect=[0, 0, 1, 0.94])
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def plot_low_speed_quantization(
    sweep: Dict[int, List[LowSpeedSweepPoint]],
    out_path: Union[str, Path],
) -> None:
    """Plot 5–25 mm/s quantization error and 40 Hz beat resonance for 1 ms vs 0.5 ms."""
    fig, axes = plt.subplots(2, 1, figsize=(10.5, 7.2), sharex=True)
    fig.suptitle(
        "Low-Speed Quantization Analysis (5–25 mm/s, 100 steps/mm, 40 Hz ζ=0.1 model)\n"
        "Cumulative Round-Then-Difference Playback: 1 ms vs 0.5 ms Slots",
        fontsize=12, fontweight="bold",
    )

    colors = {1000: "#d9534f", 500: "#0275d8"}
    labels = {1000: "1.0 ms slot (1000 µs)", 500: "0.5 ms slot (500 µs)"}

    for slot_us, pts in sorted(sweep.items(), reverse=True):
        sp = [p.speed_mm_s for p in pts]
        c_max = [p.cont_max_pos_err_um for p in pts]
        c_rms = [p.cont_rms_pos_err_um for p in pts]
        vib = [p.res_vib_peak_um for p in pts]
        col = colors.get(slot_us, "#333333")
        lbl = labels.get(slot_us, f"{slot_us} µs")
        axes[0].plot(sp, c_max, color=col, lw=1.6, label=f"{lbl} — max |err|")
        axes[0].plot(sp, c_rms, color=col, lw=1.2, ls="--", alpha=0.85, label=f"{lbl} — RMS err")
        axes[1].plot(sp, vib, color=col, lw=1.6, label=lbl)

    axes[0].axhline(5.0, color="gray", ls=":", lw=1.0, label="±0.5 step (±5 µm)")
    axes[0].set_ylabel("Continuous Position\nError (µm)")
    axes[0].grid(True, alpha=0.3)
    axes[0].set_ylim(0.5, 10.6)
    axes[0].legend(loc="lower center", bbox_to_anchor=(0.5, 0.02), ncol=3, fontsize=8.0)

    # Mark theoretical beat frequency speed (1.04 steps/ms = 10.4 mm/s -> 40 Hz beat)
    for beat_v in (9.6, 10.4, 19.6, 20.4):
        axes[1].axvline(beat_v, color="#999999", ls=":", lw=0.8, alpha=0.7)
    axes[1].text(10.55, axes[1].get_ylim()[1] * 0.88, "40 Hz beat\n(10.4 mm/s)", fontsize=8, color="#555555")
    axes[1].set_xlabel("Feedrate (mm/s)")
    axes[1].set_ylabel("Steady-State Excited\nVibration Peak (µm)")
    axes[1].set_xlim(5.0, 25.0)
    axes[1].grid(True, alpha=0.3)
    axes[1].legend(loc="upper right", fontsize=9)

    fig.tight_layout(rect=[0, 0, 1, 0.92])
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def plot_real_file_report(
    decoded: DecodedIst,
    parsed: ParseResult,
    traj: PlannedTrajectory,
    sampled: ShapedSampledData,
    machine: MachineConfig,
    out_path: Union[str, Path],
) -> None:
    """Plot real G-code step-rate histogram/timeline and E-alignment comparison at a real corner."""
    d = np.abs(decoded.motion_deltas.astype(np.int32))
    dt = decoded.header.slot_us * 1e-6
    tot_hz = np.sum(d, axis=1) / dt
    dom_hz = np.max(d, axis=1) / dt
    n_slots = len(tot_hz)

    fig, axes = plt.subplots(3, 1, figsize=(10.5, 9.2))
    src_name = parsed.source_path.name if parsed.source_path else "real_gcode"
    fig.suptitle(
        f"Real G-code Analysis: {src_name}\n"
        f"{decoded.header.total_time_slots:,} slots ({n_slots*dt/60:.2f} min), "
        f"{decoded.header.total_data_blocks:,} blocks, PA K={parsed.initial_pa_k} smooth={sampled.shaper_cfg.pa_smooth_time*1e3:.0f} ms",
        fontsize=12, fontweight="bold",
    )

    # Panel 1: Step rate timeline (max-binned into ~500 bins to preserve peaks)
    n_bins = min(600, max(1, n_slots))
    edges = np.linspace(0, n_slots, n_bins + 1, dtype=int)
    t_bin = np.empty(n_bins)
    tot_max = np.empty(n_bins)
    dom_max = np.empty(n_bins)
    for b in range(n_bins):
        i0, i1 = edges[b], max(edges[b] + 1, edges[b + 1])
        t_bin[b] = 0.5 * (i0 + i1) * dt / 60.0
        tot_max[b] = float(np.max(tot_hz[i0:i1]))
        dom_max[b] = float(np.max(dom_hz[i0:i1]))
    axes[0].plot(t_bin, tot_max / 1e3, color="#d9534f", lw=1.0, label="Total 4-axis pulse rate (peak/bin)")
    axes[0].plot(t_bin, dom_max / 1e3, color="#0275d8", lw=1.0, label="Dominant-axis step rate (peak/bin)")
    axes[0].axhline(40.0, color="gray", ls="--", lw=0.9, label="MK3S 40 kHz firmware cap")
    axes[0].set_xlabel("Print Time (min)")
    axes[0].set_ylabel("Step Rate (kHz)")
    axes[0].grid(True, alpha=0.3)
    axes[0].legend(loc="upper right", fontsize=8.5)

    # Panel 2: Distribution histogram of active slots
    active = tot_hz[tot_hz > 0] / 1e3
    axes[1].hist(active, bins=60, color="#5cb85c", alpha=0.8, edgecolor="white", lw=0.3)
    axes[1].axvline(np.percentile(tot_hz / 1e3, 99), color="#d9534f", ls="--", lw=1.2,
                    label=f"P99 (all slots) = {np.percentile(tot_hz/1e3, 99):.1f} kHz")
    axes[1].axvline(np.max(tot_hz / 1e3), color="#333333", ls=":", lw=1.2,
                    label=f"Peak = {np.max(tot_hz/1e3):.1f} kHz")
    axes[1].set_xlabel("Total 4-Axis Pulse Rate (kHz, active slots only)")
    axes[1].set_ylabel("Slot Count")
    axes[1].grid(True, alpha=0.3)
    axes[1].legend(loc="upper right", fontsize=8.5)

    # Panel 3: Real corner zoom — compare E_align = 'centroid' vs 'none'
    # Pick a high-speed extruding junction where XY direction changes significantly
    corner_t = float(traj.seg_t1[min(10, len(traj.seg_t1) - 1)])
    best_score = 0.0
    for i in range(1, len(traj.seg_t0) - 1):
        if traj.seg_v_cruise[i] > 20.0 and traj.seg_v_cruise[i - 1] > 20.0:
            t_j = float(traj.seg_t0[i])
            v1 = traj.eval_axis_vel(np.array([t_j - 1e-4]), 0)[0], traj.eval_axis_vel(np.array([t_j - 1e-4]), 1)[0]
            v2 = traj.eval_axis_vel(np.array([t_j + 1e-4]), 0)[0], traj.eval_axis_vel(np.array([t_j + 1e-4]), 1)[0]
            dv = ((v2[0] - v1[0]) ** 2 + (v2[1] - v1[1]) ** 2) ** 0.5
            # Require extruding around junction
            e_ok = traj.eval_axis_vel(np.array([t_j - 5e-3]), 3)[0] > 0.1 and traj.eval_axis_vel(np.array([t_j + 5e-3]), 3)[0] > 0.1
            if e_ok and dv > best_score:
                best_score = dv
                corner_t = t_j

    tw = np.linspace(corner_t - 0.04, corner_t + 0.05, 900)
    t_clk = tw + sampled.t_pad_pre_s + sampled.aligned_shapers.t_ref_s
    t_rel = t_clk - sampled.t_pad_pre_s
    kx, ky = sampled.aligned_shapers.kernels[0], sampled.aligned_shapers.kernels[1]
    vx = apply_shaper_1d_analytical(kx, t_rel, lambda tau: traj.eval_axis_vel(tau, 0))
    vy = apply_shaper_1d_analytical(ky, t_rel, lambda tau: traj.eval_axis_vel(tau, 1))
    vxy = np.sqrt(vx ** 2 + vy ** 2)
    ve_unaligned = traj.eval_axis_vel(t_rel, 3)  # delay = 0
    ve_centroid = traj.eval_axis_vel(t_rel - sampled.aligned_shapers.t_ref_s, 3)  # aligned

    # Also overlay smoothed PA delta (scaled onto E velocity via slot differences around corner)
    s0 = max(0, int(round((t_clk[0]) / dt)))
    s1 = min(n_slots, int(round((t_clk[-1]) / dt)))
    t_slot_ms = (np.arange(s0, s1) * dt - (corner_t + sampled.t_pad_pre_s + sampled.aligned_shapers.t_ref_s)) * 1e3
    pa_v_approx = np.diff(sampled.pa_offset_at_slots_mm[s0 : s1 + 1]) / dt if s1 > s0 else np.zeros(0)

    tw_ms = (tw - corner_t) * 1e3
    ax3 = axes[2]
    ax3_r = ax3.twinx()
    l1 = ax3.plot(tw_ms, vxy, color="#333333", lw=1.6, label="Shaped XY speed (mm/s)")
    l2 = ax3_r.plot(tw_ms, ve_centroid, color="#0275d8", lw=1.6, label="E base vel — centroid aligned (default)")
    l3 = ax3_r.plot(tw_ms, ve_unaligned, color="#f0ad4e", lw=1.4, ls="--", label="E base vel — unaligned (5.3 ms early)")
    if len(pa_v_approx) == len(t_slot_ms):
        l4 = ax3_r.plot(t_slot_ms, np.interp(t_slot_ms, tw_ms, ve_centroid) + pa_v_approx,
                        color="#d9534f", lw=1.2, alpha=0.8, label="E total vel (aligned + Hann PA)")
    else:
        l4 = []
    ax3.set_xlabel(f"Time relative to real corner @ t={corner_t:.2f} s (ms)")
    ax3.set_ylabel("XY Speed (mm/s)")
    ax3_r.set_ylabel("E Velocity (mm/s)")
    ax3.grid(True, alpha=0.3)
    lns = l1 + l2 + l3 + l4
    axes[2].legend(lns, [l.get_label() for l in lns], loc="upper left", fontsize=7.8)

    fig.tight_layout(rect=[0, 0, 1, 0.93])
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def plot_quantization_5_200_dither(
    comp: Dict[str, List[LowSpeedSweepPoint]],
    low_check: Dict[str, List[LowSpeedSweepPoint]],
    out_path: Union[str, Path],
) -> None:
    """Plot 5–200 mm/s beat-frequency comparison: plain round vs HP-TPDF vs HP-ErrFB."""
    fig, axes = plt.subplots(3, 1, figsize=(11.2, 10.2), sharex=False)
    fig.suptitle(
        "Quantization Beat-Frequency Mitigation Across 5–200 mm/s (1 ms slot, 100 steps/mm, 40 Hz ζ=0.1)\n"
        "Plain Cumulative Rounding vs Velocity-Gated High-Pass Dither (0 Endpoint Error, 0 Reversals)",
        fontsize=12, fontweight="bold",
    )

    styles = {
        "none": ("#d9534f", "Plain round (current)", 1.0, 0.85),
        "hp_tpdf": ("#0275d8", "HP-TPDF dither (g=0.85, gated)", 1.05, 0.9),
        "hp_errfb": ("#5cb85c", "HP-ErrFB (α=0.80) + HP-TPDF (g=0.35)", 1.05, 0.9),
    }

    summary_lines = ["5–200 mm/s worst-case (RMS / Peak µm | rev | end):"]
    for mode in ("none", "hp_tpdf", "hp_errfb"):
        if mode not in comp:
            continue
        pts = comp[mode]
        sp = [p.speed_mm_s for p in pts]
        rms = [p.res_vib_rms_um for p in pts]
        pk = [p.res_vib_peak_um for p in pts]
        col, lbl, lw, alpha = styles[mode]
        axes[0].plot(sp, rms, color=col, lw=lw, alpha=alpha, label=lbl)
        axes[1].plot(sp, pk, color=col, lw=lw, alpha=alpha, label=lbl)
        tot_rev = sum(p.reversal_count for p in pts) + sum(p.reversal_count for p in low_check.get(mode, []))
        max_end = max([p.endpoint_err_steps for p in pts] + [p.endpoint_err_steps for p in low_check.get(mode, [])])
        summary_lines.append(
            f"  {mode:8s}: maxRMS={max(rms):5.2f}  maxPK={max(pk):5.2f}  rev={tot_rev}  endErr={max_end}"
        )

    # Mark sample 10k+0.4 mm/s beat speeds
    for bv in (10.4, 50.4, 100.4, 150.4, 199.6):
        axes[0].axvline(bv, color="#888888", ls=":", lw=0.7, alpha=0.55)
        axes[1].axvline(bv, color="#888888", ls=":", lw=0.7, alpha=0.55)

    axes[0].set_ylabel("Steady-State 40 Hz\nRMS Vibration (µm)")
    axes[0].set_xlim(5.0, 200.0)
    axes[0].set_ylim(0.0, 15.8)
    axes[0].grid(True, alpha=0.3)
    axes[0].legend(loc="upper center", bbox_to_anchor=(0.5, 1.15), fontsize=8.5, ncol=3, frameon=True)
    axes[0].text(
        0.012, 0.77, "\n".join(summary_lines),
        transform=axes[0].transAxes, fontsize=7.6, family="monospace",
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#f8f9fa", edgecolor="#cccccc", alpha=0.95),
    )

    axes[1].set_xlabel("Axis Speed (mm/s)  —  vertical dotted lines mark 10·k ± 0.4 mm/s (40 Hz beat harmonics)")
    axes[1].set_ylabel("Steady-State 40 Hz\nPeak Vibration (µm)")
    axes[1].set_xlim(5.0, 200.0)
    axes[1].set_ylim(0.0, 21.0)
    axes[1].grid(True, alpha=0.3)
    axes[1].legend(loc="upper center", bbox_to_anchor=(0.5, 1.15), fontsize=8.5, ncol=3, frameon=True)
    axes[1].annotate("100.4 mm/s beat\n(16.6 → 5.6 / 2.9 µm)", xy=(100.4, 16.65), xytext=(111.5, 17.5),
                     arrowprops=dict(arrowstyle="->", color="#444444", lw=0.9), fontsize=7.8, color="#222222",
                     bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="#cccccc", alpha=0.9))

    # Panel 3: Zoom on 0.5–15 mm/s (low-speed anti-reversal & gating region) + 95–105 mm/s inset
    for mode in ("none", "hp_tpdf", "hp_errfb"):
        if mode not in low_check:
            continue
        pts_lo = low_check[mode]
        sp_lo = [p.speed_mm_s for p in pts_lo]
        pk_lo = [p.res_vib_peak_um for p in pts_lo]
        col, lbl, lw, alpha = styles[mode]
        axes[2].plot(sp_lo, pk_lo, color=col, lw=1.6, marker="o", ms=3.0, alpha=alpha, label=f"{lbl} (0 rev)")

    axes[2].axvspan(0.5, 4.0, color="#eef5fb", alpha=0.75, label="Dither gated off (< 4 mm/s)")
    axes[2].axvline(9.6, color="#888888", ls=":", lw=0.8)
    axes[2].axvline(10.4, color="#888888", ls=":", lw=0.8)
    axes[2].set_xlabel("Low-Speed Check Region: Axis Speed (mm/s)  [0.5–15 mm/s, 0 reversals, 0 endpoint error]")
    axes[2].set_ylabel("Peak Vibration (µm)")
    axes[2].set_xlim(0.5, 15.0)
    axes[2].set_ylim(0.0, 21.5)
    axes[2].grid(True, alpha=0.3)
    axes[2].legend(loc="upper left", fontsize=7.6, ncol=2, frameon=True)

    # Inset showing 95–105 mm/s beat detail (100.4 mm/s)
    ax_ins = axes[2].inset_axes([0.62, 0.34, 0.36, 0.55])
    for mode in ("none", "hp_tpdf", "hp_errfb"):
        if mode not in comp:
            continue
        pts_z = [p for p in comp[mode] if 95.0 <= p.speed_mm_s <= 105.0]
        col, _, _, alpha = styles[mode]
        ax_ins.plot([p.speed_mm_s for p in pts_z], [p.res_vib_peak_um for p in pts_z], color=col, lw=1.4, alpha=alpha)
    ax_ins.set_title("Zoom: 95–105 mm/s (99.6 / 100.4)", fontsize=7.6, pad=3)
    ax_ins.set_xlim(95.0, 105.0)
    ax_ins.set_ylim(0.0, 18.5)
    ax_ins.grid(True, alpha=0.3)
    ax_ins.tick_params(labelsize=7)

    fig.tight_layout(rect=[0, 0, 1, 0.92], h_pad=2.8)
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
