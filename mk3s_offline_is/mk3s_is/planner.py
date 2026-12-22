"""Full-file look-ahead trapezoidal velocity planner with classic per-axis jerk."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, List, Tuple

import numpy as np

from .format_ist import EventCode
from .gcode_parser import MoveCommand, ParseResult, TimedEvent


@dataclass
class PlannedTrajectory:
    """Piecewise-quadratic trajectory stored in flat NumPy arrays for fast evaluation."""

    t0: np.ndarray          # (M,) phase start times (s)
    t1: np.ndarray          # (M,) phase end times (s)
    p0: np.ndarray          # (M, 4) position at t0 (mm)
    v0: np.ndarray          # (M, 4) velocity at t0 (mm/s)
    a: np.ndarray           # (M, 4) constant acceleration during phase (mm/s^2)
    is_extruding: np.ndarray  # (M,) bool, True when dist_xyz > 0 and dE > 0
    pa_k: np.ndarray        # (M,) float64, active LA 1.5 K factor (s)
    start_pos: np.ndarray   # (4,)
    end_pos: np.ndarray     # (4,)
    total_time_s: float
    event_times: List[Tuple[float, TimedEvent]]
    max_vel_limits: Tuple[float, float, float, float]
    max_accel_limits: Tuple[float, float, float, float]
    max_jerk_limits: Tuple[float, float, float, float]
    # Segment-level metadata for diagnostics / corner inspection
    seg_t0: np.ndarray
    seg_t1: np.ndarray
    seg_line_no: np.ndarray
    seg_v_entry: np.ndarray
    seg_v_cruise: np.ndarray
    seg_v_exit: np.ndarray
    seg_a_max: np.ndarray
    seg_v_nom: np.ndarray

    def eval_axis_pos(self, t: np.ndarray, axis: int) -> np.ndarray:
        """Evaluate position on one axis at times t (clamped to rest outside [0, total_time_s])."""
        t_arr = np.asarray(t, dtype=np.float64)
        out = np.empty_like(t_arr)
        before = t_arr <= 0.0
        after = t_arr >= self.total_time_s
        mid = ~(before | after)
        out[before] = self.start_pos[axis]
        out[after] = self.end_pos[axis]
        if np.any(mid):
            tm = t_arr[mid]
            idx = np.searchsorted(self.t0, tm, side="right") - 1
            idx = np.clip(idx, 0, len(self.t0) - 1)
            dt = tm - self.t0[idx]
            out[mid] = self.p0[idx, axis] + (self.v0[idx, axis] + 0.5 * self.a[idx, axis] * dt) * dt
        return out

    def eval_axis_vel(self, t: np.ndarray, axis: int) -> np.ndarray:
        """Evaluate velocity on one axis at times t (0 outside (0, total_time_s))."""
        t_arr = np.asarray(t, dtype=np.float64)
        out = np.zeros_like(t_arr)
        mid = (t_arr > 0.0) & (t_arr < self.total_time_s)
        if np.any(mid):
            tm = t_arr[mid]
            idx = np.searchsorted(self.t0, tm, side="right") - 1
            idx = np.clip(idx, 0, len(self.t0) - 1)
            dt = tm - self.t0[idx]
            out[mid] = self.v0[idx, axis] + self.a[idx, axis] * dt
        return out

    def eval_axis_accel(self, t: np.ndarray, axis: int) -> np.ndarray:
        """Evaluate acceleration on one axis at times t (0 outside (0, total_time_s))."""
        t_arr = np.asarray(t, dtype=np.float64)
        out = np.zeros_like(t_arr)
        mid = (t_arr > 0.0) & (t_arr < self.total_time_s)
        if np.any(mid):
            tm = t_arr[mid]
            idx = np.searchsorted(self.t0, tm, side="right") - 1
            idx = np.clip(idx, 0, len(self.t0) - 1)
            out[mid] = self.a[idx, axis]
        return out

    def eval_raw_pa_offset(self, t: np.ndarray) -> np.ndarray:
        """Evaluate unsmoothed E pressure-advance offset K * v_E(t) only during extruding moves."""
        t_arr = np.asarray(t, dtype=np.float64)
        out = np.zeros_like(t_arr)
        mid = (t_arr > 0.0) & (t_arr < self.total_time_s)
        if np.any(mid):
            tm = t_arr[mid]
            idx = np.searchsorted(self.t0, tm, side="right") - 1
            idx = np.clip(idx, 0, len(self.t0) - 1)
            ext = self.is_extruding[idx]
            if np.any(ext):
                sub_idx = idx[ext]
                dt = tm[ext] - self.t0[sub_idx]
                ve = np.maximum(0.0, self.v0[sub_idx, 3] + self.a[sub_idx, 3] * dt)
                out_mid = np.zeros_like(tm)
                out_mid[ext] = self.pa_k[sub_idx] * ve
                out[mid] = out_mid
        return out


def plan_trajectory(parsed: ParseResult) -> PlannedTrajectory:
    """Run two-pass look-ahead velocity planning over all parsed body moves."""
    moves = parsed.moves
    start_pos = np.array(parsed.start_pos, dtype=np.float64)
    end_pos = np.array(parsed.end_pos, dtype=np.float64)

    # Index sync flags & events by move index
    sync_before: set[int] = set()
    events_by_move: Dict[int, List[TimedEvent]] = {}
    for ev in parsed.events:
        events_by_move.setdefault(ev.move_index, []).append(ev)
        if ev.is_sync:
            sync_before.add(ev.move_index)

    n = len(moves)
    if n == 0:
        ev_times: List[Tuple[float, TimedEvent]] = []
        d_t0: List[float] = []
        d_t1: List[float] = []
        d_p0: List[Tuple[float, float, float, float]] = []
        d_v0: List[Tuple[float, float, float, float]] = []
        d_a: List[Tuple[float, float, float, float]] = []
        d_ext: List[bool] = []
        d_k: List[float] = []
        t_cur0 = 0.0
        sp_tuple = (float(start_pos[0]), float(start_pos[1]), float(start_pos[2]), float(start_pos[3]))
        for ev in parsed.events:
            ev_times.append((t_cur0, ev))
            if ev.record.code == EventCode.DWELL_MS and ev.record.param16 > 0:
                dt_dw = ev.record.param16 * 1e-3
                d_t0.append(t_cur0)
                d_t1.append(t_cur0 + dt_dw)
                d_p0.append(sp_tuple)
                d_v0.append((0.0, 0.0, 0.0, 0.0))
                d_a.append((0.0, 0.0, 0.0, 0.0))
                d_ext.append(False)
                d_k.append(parsed.initial_pa_k)
                t_cur0 += dt_dw
        return PlannedTrajectory(
            t0=np.asarray(d_t0, dtype=np.float64),
            t1=np.asarray(d_t1, dtype=np.float64),
            p0=np.asarray(d_p0, dtype=np.float64).reshape(-1, 4),
            v0=np.asarray(d_v0, dtype=np.float64).reshape(-1, 4),
            a=np.asarray(d_a, dtype=np.float64).reshape(-1, 4),
            is_extruding=np.asarray(d_ext, dtype=bool),
            pa_k=np.asarray(d_k, dtype=np.float64),
            start_pos=start_pos,
            end_pos=end_pos,
            total_time_s=t_cur0,
            event_times=ev_times,
            max_vel_limits=parsed.final_max_vel,
            max_accel_limits=parsed.final_max_accel,
            max_jerk_limits=(10.0, 10.0, 0.4, 4.5),
            seg_t0=np.zeros(0),
            seg_t1=np.zeros(0),
            seg_line_no=np.zeros(0, dtype=np.int32),
            seg_v_entry=np.zeros(0),
            seg_v_cruise=np.zeros(0),
            seg_v_exit=np.zeros(0),
            seg_a_max=np.zeros(0),
            seg_v_nom=np.zeros(0),
        )

    # Track global max limits seen across body
    global_max_vel = [0.0, 0.0, 0.0, 0.0]
    global_max_acc = [0.0, 0.0, 0.0, 0.0]
    global_max_jerk = [0.0, 0.0, 0.0, 0.0]

    # Step 1: per-segment path length, direction unit vector, clamped v_nom and a_max
    seg_len = [0.0] * n
    seg_u = [None] * n
    seg_v_nom = [0.0] * n
    seg_a_max = [0.0] * n

    for i, m in enumerate(moves):
        dx = m.end_pos[0] - m.start_pos[0]
        dy = m.end_pos[1] - m.start_pos[1]
        dz = m.end_pos[2] - m.start_pos[2]
        de = m.end_pos[3] - m.start_pos[3]
        dist_xyz = math.sqrt(dx * dx + dy * dy + dz * dz)
        length = dist_xyz if dist_xyz > 1e-12 else abs(de)
        if length <= 1e-12:
            length = 1e-12
        inv_l = 1.0 / length
        ux, uy, uz, ue = dx * inv_l, dy * inv_l, dz * inv_l, de * inv_l
        seg_len[i] = length
        seg_u[i] = (ux, uy, uz, ue)

        v_nom = m.feedrate_mm_s
        a_max = m.seg_accel_mm_s2
        for ax, ua in enumerate((ux, uy, uz, ue)):
            if m.max_vel[ax] > global_max_vel[ax]:
                global_max_vel[ax] = m.max_vel[ax]
            if m.max_accel[ax] > global_max_acc[ax]:
                global_max_acc[ax] = m.max_accel[ax]
            if m.max_jerk[ax] > global_max_jerk[ax]:
                global_max_jerk[ax] = m.max_jerk[ax]
            aua = abs(ua)
            if aua > 1e-12:
                v_lim = m.max_vel[ax] / aua
                if v_lim < v_nom:
                    v_nom = v_lim
                a_lim = m.max_accel[ax] / aua
                if a_lim < a_max:
                    a_max = a_lim
        seg_v_nom[i] = max(v_nom, 1e-6)
        seg_a_max[i] = max(a_max, 1e-6)

    # Step 2: junction max entry speeds using classic per-axis jerk constraint
    max_entry = [0.0] * n
    for i in range(1, n):
        if i in sync_before:
            max_entry[i] = 0.0
            continue
        prev = moves[i - 1]
        curr = moves[i]
        # Force stop across pure-E <-> XYZ transitions, or extrude/retract sign reversals
        if prev.is_retract_only or curr.is_retract_only:
            max_entry[i] = 0.0
            continue
        if (prev.is_extruding and curr.is_wipe_or_retract_move) or (
            prev.is_wipe_or_retract_move and curr.is_extruding
        ):
            max_entry[i] = 0.0
            continue

        u_prev = seg_u[i - 1]
        u_curr = seg_u[i]
        v_j = min(seg_v_nom[i - 1], seg_v_nom[i])
        # Use tighter jerk at boundary
        for ax in range(4):
            du = abs(u_curr[ax] - u_prev[ax])
            if du > 1e-12:
                j_lim = min(prev.max_jerk[ax], curr.max_jerk[ax])
                vj_ax = j_lim / du
                if vj_ax < v_j:
                    v_j = vj_ax
        max_entry[i] = max(0.0, v_j)

    # Step 3: two-pass look-ahead (backward then forward)
    v_entry = [0.0] * n
    v_exit = [0.0] * n

    # Backward pass: ensure each segment can decelerate to v_exit[i]
    v_next = 0.0
    for i in range(n - 1, -1, -1):
        v_exit[i] = v_next
        v_max_from_exit = math.sqrt(v_next * v_next + 2.0 * seg_a_max[i] * seg_len[i])
        ve = min(max_entry[i], v_max_from_exit)
        v_entry[i] = ve
        v_next = ve

    # Forward pass: ensure each segment can accelerate from v_entry[i]
    v_prev = 0.0
    for i in range(n):
        ve = min(v_entry[i], v_prev)
        v_entry[i] = ve
        v_max_from_entry = math.sqrt(ve * ve + 2.0 * seg_a_max[i] * seg_len[i])
        vx = min(v_exit[i], v_max_from_entry)
        v_exit[i] = vx
        v_prev = vx

    # Step 4: emit piecewise-quadratic phases with exact endpoint snapping
    ph_t0: List[float] = []
    ph_t1: List[float] = []
    ph_p0: List[Tuple[float, float, float, float]] = []
    ph_v0: List[Tuple[float, float, float, float]] = []
    ph_a: List[Tuple[float, float, float, float]] = []
    ph_ext: List[bool] = []
    ph_k: List[float] = []

    seg_t0_list = [0.0] * n
    seg_t1_list = [0.0] * n
    seg_v_cruise = [0.0] * n
    event_times: List[Tuple[float, TimedEvent]] = []

    t_cur = 0.0
    for i, m in enumerate(moves):
        if i in events_by_move:
            for ev in events_by_move[i]:
                event_times.append((t_cur, ev))
                if ev.record.code == EventCode.DWELL_MS and ev.record.param16 > 0:
                    dt_dw = ev.record.param16 * 1e-3
                    ph_t0.append(t_cur)
                    ph_t1.append(t_cur + dt_dw)
                    ph_p0.append(m.start_pos)
                    ph_v0.append((0.0, 0.0, 0.0, 0.0))
                    ph_a.append((0.0, 0.0, 0.0, 0.0))
                    ph_ext.append(False)
                    ph_k.append(m.pa_k)
                    t_cur += dt_dw
        seg_t0_list[i] = t_cur

        length = seg_len[i]
        v0 = v_entry[i]
        v1 = v_exit[i]
        vn = seg_v_nom[i]
        am = seg_a_max[i]
        ux, uy, uz, ue = seg_u[i]
        px, py, pz, pe = m.start_pos

        v_peak_sq = am * length + 0.5 * (v0 * v0 + v1 * v1)
        v_peak = math.sqrt(max(0.0, v_peak_sq))
        if v_peak <= vn:
            vc = max(v0, v1, v_peak)
            t_acc = max(0.0, (vc - v0) / am)
            t_dec = max(0.0, (vc - v1) / am)
            t_cru = 0.0
            # Re-normalize durations if rounding pushed distance slightly off
            d_tot = 0.5 * (v0 + vc) * t_acc + 0.5 * (vc + v1) * t_dec
            if d_tot > 0.0 and abs(d_tot - length) > 1e-12:
                scale = length / d_tot
                t_acc *= scale
                t_dec *= scale
        else:
            vc = vn
            t_acc = max(0.0, (vc - v0) / am)
            t_dec = max(0.0, (vc - v1) / am)
            l_acc = 0.5 * (v0 + vc) * t_acc
            l_dec = 0.5 * (vc + v1) * t_dec
            l_cru = max(0.0, length - l_acc - l_dec)
            t_cru = l_cru / vc

        seg_v_cruise[i] = vc
        s_cur = 0.0

        # Helper to emit one phase
        def emit(dt_p: float, v_start: float, a_scalar: float) -> None:
            nonlocal t_cur, s_cur
            if dt_p <= 1e-12:
                return
            t_next = t_cur + dt_p
            ph_t0.append(t_cur)
            ph_t1.append(t_next)
            ph_p0.append((px + s_cur * ux, py + s_cur * uy, pz + s_cur * uz, pe + s_cur * ue))
            ph_v0.append((v_start * ux, v_start * uy, v_start * uz, v_start * ue))
            ph_a.append((a_scalar * ux, a_scalar * uy, a_scalar * uz, a_scalar * ue))
            ph_ext.append(m.is_extruding)
            ph_k.append(m.pa_k)
            s_cur += v_start * dt_p + 0.5 * a_scalar * dt_p * dt_p
            t_cur = t_next

        a_acc = (vc - v0) / t_acc if t_acc > 1e-12 else 0.0
        a_dec = (v1 - vc) / t_dec if t_dec > 1e-12 else 0.0
        # Guard against tiny numerical scale pushing a_acc / a_dec slightly over am
        if abs(a_acc) > am:
            a_acc = math.copysign(am, a_acc)
        if abs(a_dec) > am:
            a_dec = math.copysign(am, a_dec)

        emit(t_acc, v0, a_acc)
        emit(t_cru, vc, 0.0)
        emit(t_dec, vc, a_dec)

        # Ensure non-zero phase even for ultra-short move
        if seg_t0_list[i] == t_cur:
            dt_tiny = length / max(vc, 1e-6)
            emit(dt_tiny, vc, 0.0)

        seg_t1_list[i] = t_cur

    if n in events_by_move:
        end_tuple = (float(end_pos[0]), float(end_pos[1]), float(end_pos[2]), float(end_pos[3]))
        last_k = moves[-1].pa_k if moves else parsed.initial_pa_k
        for ev in events_by_move[n]:
            event_times.append((t_cur, ev))
            if ev.record.code == EventCode.DWELL_MS and ev.record.param16 > 0:
                dt_dw = ev.record.param16 * 1e-3
                ph_t0.append(t_cur)
                ph_t1.append(t_cur + dt_dw)
                ph_p0.append(end_tuple)
                ph_v0.append((0.0, 0.0, 0.0, 0.0))
                ph_a.append((0.0, 0.0, 0.0, 0.0))
                ph_ext.append(False)
                ph_k.append(last_k)
                t_cur += dt_dw

    return PlannedTrajectory(
        t0=np.asarray(ph_t0, dtype=np.float64),
        t1=np.asarray(ph_t1, dtype=np.float64),
        p0=np.asarray(ph_p0, dtype=np.float64),
        v0=np.asarray(ph_v0, dtype=np.float64),
        a=np.asarray(ph_a, dtype=np.float64),
        is_extruding=np.asarray(ph_ext, dtype=bool),
        pa_k=np.asarray(ph_k, dtype=np.float64),
        start_pos=start_pos,
        end_pos=end_pos,
        total_time_s=t_cur,
        event_times=event_times,
        max_vel_limits=tuple(global_max_vel),   # type: ignore[arg-type]
        max_accel_limits=tuple(global_max_acc), # type: ignore[arg-type]
        max_jerk_limits=tuple(global_max_jerk), # type: ignore[arg-type]
        seg_t0=np.asarray(seg_t0_list, dtype=np.float64),
        seg_t1=np.asarray(seg_t1_list, dtype=np.float64),
        seg_line_no=np.asarray([m.line_no for m in moves], dtype=np.int32),
        seg_v_entry=np.asarray(v_entry, dtype=np.float64),
        seg_v_cruise=np.asarray(seg_v_cruise, dtype=np.float64),
        seg_v_exit=np.asarray(v_exit, dtype=np.float64),
        seg_a_max=np.asarray(seg_a_max, dtype=np.float64),
        seg_v_nom=np.asarray(seg_v_nom, dtype=np.float64),
    )
