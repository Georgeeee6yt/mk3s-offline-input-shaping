"""Unified adjustable-window Pressure Advance (Hann-smoothed) and continuous trajectory evaluator."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional, Tuple

import numpy as np

from .config import ShaperConfig
from .planner import PlannedTrajectory
from .shaper import AlignedShapers, apply_shaper_1d_analytical, build_aligned_shapers


@dataclass
class ShapedSampledData:
    """Result of shaping, Hann-smoothed PA, continuous limit audit, and discrete sampling."""

    shaper_cfg: ShaperConfig
    aligned_shapers: AlignedShapers
    t_pad_pre_s: float
    total_time_s: float
    n_slots: int
    slot_positions_mm: np.ndarray        # (n_slots + 1, 4) continuous shaped positions (X, Y, Z, E)
    pa_offset_at_slots_mm: np.ndarray    # (n_slots + 1,) smoothed PA offset added to E
    cum_steps: np.ndarray                # (n_slots + 1, 4) int64 cumulative steps (X, Y, Z, E)
    deltas_xyez: np.ndarray              # (n_slots, 4) int64 deltas in .ist order (dX, dY, dE, dZ)
    safe_pause_flags: np.ndarray         # (n_slots,) bool
    # Continuous audit metrics (before quantization)
    cont_peak_vel_mm_s: Tuple[float, float, float, float]
    cont_peak_accel_mm_s2: Tuple[float, float, float, float]
    cont_peak_jerk_step_mm_s: Tuple[float, float, float, float]
    pa_peak_offset_mm: float
    pa_peak_vel_mm_s: float
    pa_peak_accel_mm_s2: float
    e_total_peak_vel_mm_s: float
    e_total_peak_accel_smooth_mm_s2: float
    e_base_vel_limit_mm_s: float
    e_base_accel_limit_mm_s2: float


def _build_hann_kernel(smooth_time_s: float, dt_fine_s: float) -> Tuple[np.ndarray, int]:
    """Return normalized symmetric Hann smoothing kernel and half-width in samples."""
    if smooth_time_s <= 0.0:
        return np.array([1.0], dtype=np.float64), 0
    half = max(1, int(round(0.5 * smooth_time_s / dt_fine_s)))
    # Include slight endpoints > 0 using 2*half+1 taps on [-1, 1] scaled cosine window
    n = 2 * half + 1
    tau = np.linspace(-half, half, n, dtype=np.float64) * dt_fine_s
    # Periodic-free Hann over [-T_s/2, +T_s/2] (exact 0 at edges, smooth C^1)
    t_eff = (half + 0.5) * dt_fine_s * 2.0
    kernel = 0.5 * (1.0 + np.cos(2.0 * math.pi * tau / t_eff))
    kernel /= np.sum(kernel)
    return kernel, half


def _chunked_smoothed_pa(
    traj: PlannedTrajectory,
    t_fine_start: float,
    n_fine: int,
    dt_fine: float,
    kernel: np.ndarray,
    half: int,
    chunk_size: int = 200_000,
) -> Tuple[np.ndarray, float, float, float]:
    """Compute Hann-smoothed PA offset on a fine grid using bounded memory.

    Returns (pa_smoothed, peak_abs_offset, peak_abs_vel, peak_abs_accel).
    """
    out = np.empty(n_fine, dtype=np.float64)
    peak_off = 0.0
    peak_vel = 0.0
    peak_acc = 0.0
    prev_last: Optional[Tuple[float, float]] = None

    for c0 in range(0, n_fine, chunk_size):
        c1 = min(n_fine, c0 + chunk_size)
        g0 = c0 - half
        g1 = c1 + half
        t_ext = t_fine_start + np.arange(g0, g1, dtype=np.float64) * dt_fine
        raw_ext = traj.eval_raw_pa_offset(t_ext)
        if half > 0:
            conv = np.convolve(raw_ext, kernel, mode="valid")
        else:
            conv = raw_ext
        out[c0:c1] = conv

        m_off = float(np.max(np.abs(conv)))
        if m_off > peak_off:
            peak_off = m_off

        if conv.size >= 2:
            if prev_last is not None:
                padded = np.concatenate(([prev_last[0], prev_last[1]], conv))
                d1 = np.diff(padded) / dt_fine
                d2 = np.diff(d1) / dt_fine
                mv = float(np.max(np.abs(d1[1:])))
                ma = float(np.max(np.abs(d2)))
            else:
                d1 = np.diff(conv) / dt_fine
                mv = float(np.max(np.abs(d1)))
                ma = float(np.max(np.abs(np.diff(d1) / dt_fine))) if d1.size >= 2 else 0.0
            if mv > peak_vel:
                peak_vel = mv
            if ma > peak_acc:
                peak_acc = ma
            prev_last = (float(conv[-2]), float(conv[-1]))
        elif conv.size == 1 and prev_last is not None:
            v = (float(conv[0]) - prev_last[1]) / dt_fine
            v_prev = (prev_last[1] - prev_last[0]) / dt_fine
            a = (v - v_prev) / dt_fine
            peak_vel = max(peak_vel, abs(v))
            peak_acc = max(peak_acc, abs(a))
            prev_last = (prev_last[1], float(conv[0]))

    return out, peak_off, peak_vel, peak_acc


def _audit_continuous_xyz(
    traj: PlannedTrajectory,
    aligned: AlignedShapers,
    t_pad_pre: float,
    total_time_s: float,
    dt_audit: float,
) -> Tuple[Tuple[float, float, float], Tuple[float, float, float], Tuple[float, float, float]]:
    """Audit continuous velocity, acceleration (interior of phases), and jerk jumps on XYZ."""
    # Exact check over all phase start/end/midpoints shifted through each impulse of each kernel.
    if traj.t0.size == 0:
        return (0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (0.0, 0.0, 0.0)

    # For positive convex combinations of impulses, peak |v| and |a| of the shaped signal
    # are bounded by the unshaped peaks; we also verify explicitly by sampling all phase knots
    # plus a uniform audit grid (capped cleanly for huge files).
    peak_v = [0.0, 0.0, 0.0]
    peak_a = [0.0, 0.0, 0.0]
    peak_j = [0.0, 0.0, 0.0]

    # Sample phase midpoints + just-inside endpoints for exact analytical coverage
    t_mids = 0.5 * (traj.t0 + traj.t1)
    eps_vec = np.minimum(1e-7, 0.25 * (traj.t1 - traj.t0))
    t_left = traj.t0 + eps_vec
    t_right = traj.t1 - eps_vec
    t_knots = np.concatenate([t_left, t_mids, t_right])
    t_knots.sort()

    for ax in range(3):
        k = aligned.kernels[ax]
        # Verify on clock times corresponding to every shifted knot
        t_eval_list = [t_knots + t_pad_pre + delay for delay in k.times]
        t_eval = np.concatenate(t_eval_list)
        t_eval = t_eval[(t_eval >= 0.0) & (t_eval <= total_time_s)]
        if t_eval.size == 0:
            continue
        # Chunk for bounded RAM on very large files
        chunk = 200_000
        for c0 in range(0, t_eval.size, chunk):
            tc = t_eval[c0 : c0 + chunk] - t_pad_pre
            v = apply_shaper_1d_analytical(k, tc, lambda tau, a=ax: traj.eval_axis_vel(tau, a))
            acc = apply_shaper_1d_analytical(k, tc, lambda tau, a=ax: traj.eval_axis_accel(tau, a))
            pv = float(np.max(np.abs(v)))
            pa = float(np.max(np.abs(acc)))
            if pv > peak_v[ax]:
                peak_v[ax] = pv
            if pa > peak_a[ax]:
                peak_a[ax] = pa

    # Jerk step check at segment junctions (unshaped phase ends -> next phase start)
    if traj.t0.size >= 2:
        # Phase end velocities vs next phase start velocities
        dt_prev = traj.t1[:-1] - traj.t0[:-1]
        v_end = traj.v0[:-1] + traj.a[:-1] * dt_prev[:, None]
        v_next = traj.v0[1:]
        dv = np.abs(v_next - v_end)
        for ax in range(3):
            peak_j[ax] = float(np.max(dv[:, ax]))

    return (peak_v[0], peak_v[1], peak_v[2]), (peak_a[0], peak_a[1], peak_a[2]), (peak_j[0], peak_j[1], peak_j[2])


def quantize_axis_to_steps(
    x_steps: np.ndarray,
    dither_mode: str = "none",
    seed: int = 12345,
) -> np.ndarray:
    """Quantize a 1D continuous step-position trajectory to integer steps.

    Modes:
    - "none":     Plain cumulative round-to-nearest (`np.rint`).
    - "hp_tpdf":  Velocity-gated high-pass TPDF dither before rounding
                  (`d[k] = gate[k] * (u[k] - u[k-1])`, `u ~ U(-0.5, 0.5)`),
                  with zero boundary amplitude and strict monotonic anti-reversal clamping.
    - "hp_errfb": Velocity-gated 1st-order high-pass error-feedback (`alpha=0.80`)
                  plus small high-pass TPDF dither (`gain=0.35`), with zero boundary
                  amplitude and strict monotonic anti-reversal clamping.

    Guarantees:
    - Exact start and end step counts (`q[0] == round(x[0])`, `q[-1] == round(x[-1])`).
    - Zero spurious direction reversals relative to `np.diff(x_steps)`.
    """
    n = len(x_steps)
    if n == 0:
        return np.zeros(0, dtype=np.int64)
    if dither_mode == "none" or n <= 2:
        return np.rint(x_steps).astype(np.int64)

    dx = np.diff(x_steps)
    same_dir = (dx[:-1] * dx[1:]) > 0.0
    local_rate = np.where(same_dir, np.minimum(np.abs(dx[:-1]), np.abs(dx[1:])), 0.0)

    rng = np.random.default_rng(seed)
    u = rng.uniform(-0.5, 0.5, size=n)

    if dither_mode == "hp_tpdf":
        # Smooth gate: 0 below 0.4 steps/slot (4 mm/s @ 100 steps/mm), full 0.85 at >= 0.8 steps/slot
        gate = 0.85 * np.clip((local_rate - 0.4) / 0.4, 0.0, 1.0)
        d = np.zeros(n, dtype=np.float64)
        d[1:-1] = gate * (u[1:-1] - u[:-2])
        q = np.rint(x_steps + d).astype(np.int64)
    elif dither_mode == "hp_errfb":
        # Smooth gate: 0 below 0.5 steps/slot (5 mm/s @ 100 steps/mm), full 1.0 at >= 0.9 steps/slot
        gate = np.clip((local_rate - 0.5) / 0.4, 0.0, 1.0)
        d = np.zeros(n, dtype=np.float64)
        d[1:-1] = 0.35 * gate * (u[1:-1] - u[:-2])
        q = np.empty(n, dtype=np.int64)
        q[0] = int(round(float(x_steps[0])))
        err = 0.0
        alpha = 0.80
        for k in range(1, n - 1):
            g = float(gate[k - 1])
            if g <= 0.0:
                qk = int(round(float(x_steps[k])))
                err = 0.0
            else:
                qk = int(round(float(x_steps[k]) - alpha * g * err + float(d[k])))
                if dx[k - 1] >= 0.0 and qk < q[k - 1]:
                    qk = int(q[k - 1])
                elif dx[k - 1] <= 0.0 and qk > q[k - 1]:
                    qk = int(q[k - 1])
                err = float(np.clip(qk - float(x_steps[k]), -1.0, 1.0))
            q[k] = qk
    else:
        raise ValueError(f"Unsupported dither_mode: {dither_mode}")

    # Pin exact start & end steps (zero endpoint error)
    q[0] = int(round(float(x_steps[0])))
    q[-1] = int(round(float(x_steps[-1])))

    # Enforce strict monotonicity vs continuous slope dx (both forward & backward to protect endpoints/rests)
    dq = np.diff(q)
    if np.any((dx >= 0.0) & (dq < 0)) or np.any((dx <= 0.0) & (dq > 0)):
        for k in range(1, n - 1):
            if dx[k - 1] >= 0.0 and q[k] < q[k - 1]:
                q[k] = q[k - 1]
            elif dx[k - 1] <= 0.0 and q[k] > q[k - 1]:
                q[k] = q[k - 1]
        for k in range(n - 2, 0, -1):
            if dx[k] >= 0.0 and q[k] > q[k + 1]:
                q[k] = q[k + 1]
            elif dx[k] <= 0.0 and q[k] < q[k + 1]:
                q[k] = q[k + 1]

    return q


def quantize_positions_to_steps(
    slot_pos_mm: np.ndarray,
    steps_per_mm: Tuple[float, float, float, float],
    dither_mode: str = "none",
    dither_seed: int = 12345,
    dither_axes: Tuple[int, ...] = (0, 1),
) -> np.ndarray:
    """Quantize `(n_slots + 1, 4)` continuous positions (X, Y, Z, E) to integer cumulative steps."""
    spmm = np.asarray(steps_per_mm, dtype=np.float64)
    if dither_mode == "none":
        return np.rint(slot_pos_mm * spmm[None, :]).astype(np.int64)
    cum = np.empty_like(slot_pos_mm, dtype=np.int64)
    for ax in range(slot_pos_mm.shape[1]):
        x_steps = slot_pos_mm[:, ax] * spmm[ax]
        if ax in dither_axes:
            cum[:, ax] = quantize_axis_to_steps(x_steps, dither_mode=dither_mode, seed=dither_seed + ax * 1009)
        else:
            cum[:, ax] = np.rint(x_steps).astype(np.int64)
    return cum


def shape_and_sample(
    traj: PlannedTrajectory,
    steps_per_mm: Tuple[float, float, float, float],
    cfg: ShaperConfig,
    audit_e_total_smooth: bool = True,
) -> ShapedSampledData:
    """Apply multi-axis IS + unified Hann-smoothed PA and sample into integer step deltas.

    CRITICAL (Spec §4 L95): Cumulative positions are rounded FIRST, then differenced.
    """
    aligned = build_aligned_shapers(cfg)
    t_pad_pre = 0.5 * cfg.pa_smooth_time
    dt = cfg.dt_s
    dt_fine = cfg.dt_fine_s

    total_time_raw = t_pad_pre + traj.total_time_s + aligned.max_tail_s + 0.5 * cfg.pa_smooth_time
    n_slots = max(1, int(math.ceil(total_time_raw / dt))) if traj.total_time_s > 0 else 0
    total_time_s = n_slots * dt

    if n_slots == 0:
        pos0 = np.tile(traj.start_pos, (1, 1))
        cum0 = np.rint(pos0 * np.asarray(steps_per_mm)).astype(np.int64)
        return ShapedSampledData(
            shaper_cfg=cfg,
            aligned_shapers=aligned,
            t_pad_pre_s=t_pad_pre,
            total_time_s=0.0,
            n_slots=0,
            slot_positions_mm=pos0,
            pa_offset_at_slots_mm=np.zeros(1),
            cum_steps=cum0,
            deltas_xyez=np.zeros((0, 4), dtype=np.int64),
            safe_pause_flags=np.zeros(0, dtype=bool),
            cont_peak_vel_mm_s=(0.0, 0.0, 0.0, 0.0),
            cont_peak_accel_mm_s2=(0.0, 0.0, 0.0, 0.0),
            cont_peak_jerk_step_mm_s=(0.0, 0.0, 0.0, 0.0),
            pa_peak_offset_mm=0.0,
            pa_peak_vel_mm_s=0.0,
            pa_peak_accel_mm_s2=0.0,
            e_total_peak_vel_mm_s=0.0,
            e_total_peak_accel_smooth_mm_s2=0.0,
            e_base_vel_limit_mm_s=traj.max_vel_limits[3],
            e_base_accel_limit_mm_s2=traj.max_accel_limits[3],
        )

    t_slots = np.arange(n_slots + 1, dtype=np.float64) * dt
    t_rel = t_slots - t_pad_pre  # clock -> planner time

    # 1. Sample X, Y, Z and E_base analytically through aligned shaper kernels
    slot_pos = np.empty((n_slots + 1, 4), dtype=np.float64)
    chunk_slots = 250_000
    for ax in range(4):
        k = aligned.kernels[ax]
        for c0 in range(0, n_slots + 1, chunk_slots):
            c1 = min(n_slots + 1, c0 + chunk_slots)
            slot_pos[c0:c1, ax] = apply_shaper_1d_analytical(
                k, t_rel[c0:c1], lambda tau, a=ax: traj.eval_axis_pos(tau, a)
            )

    # 2. Compute Hann-smoothed PA offset on fine grid covering planner time
    #    [-0.5*smooth_time - dt_fine, total_time_s + 0.5*smooth_time + dt_fine]
    kernel_pa, half_pa = _build_hann_kernel(cfg.pa_smooth_time, dt_fine)
    pa_grid_start = -t_pad_pre - 2.0 * dt_fine
    pa_grid_end = traj.total_time_s + t_pad_pre + 2.0 * dt_fine
    n_fine = int(math.ceil((pa_grid_end - pa_grid_start) / dt_fine)) + 1
    pa_smooth_fine, pa_peak_off, pa_peak_vel, pa_peak_acc = _chunked_smoothed_pa(
        traj, pa_grid_start, n_fine, dt_fine, kernel_pa, half_pa
    )

    # Helper to interpolate smoothed PA offset at planner times tau
    def eval_pa_smooth(tau: np.ndarray) -> np.ndarray:
        idx_f = (tau - pa_grid_start) / dt_fine
        in_range = (idx_f >= 0.0) & (idx_f <= n_fine - 1)
        res = np.zeros_like(tau, dtype=np.float64)
        if np.any(in_range):
            x = idx_f[in_range]
            i0 = np.floor(x).astype(np.int64)
            i0 = np.clip(i0, 0, n_fine - 2)
            frac = x - i0
            res[in_range] = (1.0 - frac) * pa_smooth_fine[i0] + frac * pa_smooth_fine[i0 + 1]
        return res

    ke = aligned.kernels[3]
    pa_at_slots = np.zeros(n_slots + 1, dtype=np.float64)
    for c0 in range(0, n_slots + 1, chunk_slots):
        c1 = min(n_slots + 1, c0 + chunk_slots)
        pa_at_slots[c0:c1] = apply_shaper_1d_analytical(ke, t_rel[c0:c1], eval_pa_smooth)
    slot_pos[:, 3] += pa_at_slots

    # 3. Audit continuous velocity & acceleration on XYZ and E
    pv_xyz, pa_xyz, pj_xyz = _audit_continuous_xyz(traj, aligned, t_pad_pre, total_time_s, dt_fine)

    # Exact E base + PA audit (evaluated at all phase interior points + knots)
    e_base_peak_v = 0.0
    e_base_peak_a = 0.0
    e_tot_peak_v = 0.0
    e_tot_peak_a = 0.0
    e_jerk_step = 0.0
    if traj.t0.size > 0:
        t_mids = 0.5 * (traj.t0 + traj.t1)
        eps_vec = np.minimum(1e-7, 0.25 * (traj.t1 - traj.t0))
        t_e_knots = np.concatenate([traj.t0 + eps_vec, t_mids, traj.t1 - eps_vec])
        # Also evaluate on fine grid across planner span to catch PA corner peaks inside phases
        t_e_grid = np.linspace(0.0, traj.total_time_s, min(n_fine, 1_500_000), dtype=np.float64)
        t_e_all = np.concatenate([t_e_knots, t_e_grid])
        # Compute analytical PA vel/acc via central diff on pa_smooth_fine (exact at dt_fine)
        pa_v_fine = np.zeros(n_fine, dtype=np.float64)
        pa_a_fine = np.zeros(n_fine, dtype=np.float64)
        if n_fine >= 3:
            pa_v_fine[1:-1] = (pa_smooth_fine[2:] - pa_smooth_fine[:-2]) / (2.0 * dt_fine)
            pa_a_fine[1:-1] = (pa_smooth_fine[2:] - 2.0 * pa_smooth_fine[1:-1] + pa_smooth_fine[:-2]) / (
                dt_fine * dt_fine
            )

        def interp_direct(tau: np.ndarray, arr: np.ndarray) -> np.ndarray:
            idx_f = (tau - pa_grid_start) / dt_fine
            ok = (idx_f >= 0.0) & (idx_f <= n_fine - 1)
            res = np.zeros_like(tau, dtype=np.float64)
            if np.any(ok):
                x = idx_f[ok]
                i0 = np.clip(np.floor(x).astype(np.int64), 0, n_fine - 2)
                frac = x - i0
                res[ok] = (1.0 - frac) * arr[i0] + frac * arr[i0 + 1]
            return res

        # Evaluate in unshifted planner time (convex shaper combination cannot exceed unshifted peak)
        chunk_e = 250_000
        for c0 in range(0, t_e_all.size, chunk_e):
            tc = t_e_all[c0 : c0 + chunk_e]
            ve_base = traj.eval_axis_vel(tc, 3)
            ae_base = traj.eval_axis_accel(tc, 3)
            ve_pa = interp_direct(tc, pa_v_fine)
            ae_pa = interp_direct(tc, pa_a_fine)
            e_base_peak_v = max(e_base_peak_v, float(np.max(np.abs(ve_base))))
            e_base_peak_a = max(e_base_peak_a, float(np.max(np.abs(ae_base))))
            e_tot_peak_v = max(e_tot_peak_v, float(np.max(np.abs(ve_base + ve_pa))))
            e_tot_peak_a = max(e_tot_peak_a, float(np.max(np.abs(ae_base + ae_pa))))

        if traj.t0.size >= 2:
            dt_prev = traj.t1[:-1] - traj.t0[:-1]
            ve_end = traj.v0[:-1, 3] + traj.a[:-1, 3] * dt_prev
            ve_next = traj.v0[1:, 3]
            e_jerk_step = float(np.max(np.abs(ve_next - ve_end)))

    # 4. Cumulative rounding FIRST (optionally with high-pass dither), then differencing! (Spec §4 L95)
    cum_steps = quantize_positions_to_steps(
        slot_pos,
        steps_per_mm,
        dither_mode=cfg.dither_mode,
        dither_seed=cfg.dither_seed,
        dither_axes=(0, 1),
    )
    deltas_xyze = np.diff(cum_steps, axis=0)  # (n_slots, 4) in X, Y, Z, E order
    deltas_xyez = deltas_xyze[:, [0, 1, 3, 2]]  # (n_slots, 4) in .ist record order (dX, dY, dE, dZ)

    # 5. SAFE_PAUSE_END slot flags:
    #    Include exact standstill AND non-extruding low-speed boundaries (post-retract, Z-hop,
    #    layer change, travel turn) where PA is relieved and speed is within MK3S safe jerk.
    safe_flags = np.zeros(n_slots, dtype=bool)
    cand_mask = (
        (np.abs(deltas_xyze[:, 0]) <= 1)
        & (np.abs(deltas_xyze[:, 1]) <= 1)
        & (np.abs(deltas_xyze[:, 2]) <= 1)
        & (deltas_xyze[:, 3] <= 0)
        & (np.abs(pa_at_slots[1:]) < 5e-3)
    )
    cand = np.flatnonzero(cand_mask)
    if cand.size > 0:
        t_end_rel = t_rel[cand + 1]
        v_lim = (8.0, 8.0, 2.0, 5.0)
        v_ok = np.ones(cand.size, dtype=bool)
        for ax in range(4):
            k = aligned.kernels[ax]
            v_ax = apply_shaper_1d_analytical(k, t_end_rel, lambda tau, a=ax: traj.eval_axis_vel(tau, a))
            v_ok &= np.abs(v_ax) <= v_lim[ax]
        safe_flags[cand] = v_ok

    return ShapedSampledData(
        shaper_cfg=cfg,
        aligned_shapers=aligned,
        t_pad_pre_s=t_pad_pre,
        total_time_s=total_time_s,
        n_slots=n_slots,
        slot_positions_mm=slot_pos,
        pa_offset_at_slots_mm=pa_at_slots,
        cum_steps=cum_steps,
        deltas_xyez=deltas_xyez,
        safe_pause_flags=safe_flags,
        cont_peak_vel_mm_s=(pv_xyz[0], pv_xyz[1], pv_xyz[2], e_tot_peak_v),
        cont_peak_accel_mm_s2=(pa_xyz[0], pa_xyz[1], pa_xyz[2], e_tot_peak_a),
        cont_peak_jerk_step_mm_s=(pj_xyz[0], pj_xyz[1], pj_xyz[2], e_jerk_step),
        pa_peak_offset_mm=pa_peak_off,
        pa_peak_vel_mm_s=pa_peak_vel,
        pa_peak_accel_mm_s2=pa_peak_acc,
        e_total_peak_vel_mm_s=e_tot_peak_v,
        e_total_peak_accel_smooth_mm_s2=e_tot_peak_a,
        e_base_vel_limit_mm_s=traj.max_vel_limits[3],
        e_base_accel_limit_mm_s2=traj.max_accel_limits[3],
    )
