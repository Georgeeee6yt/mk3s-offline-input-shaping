"""Command-line interface for MK3S offline IS translation, verification, and simulation (M1)."""

from __future__ import annotations

import argparse
import json
import sys
import time
from dataclasses import asdict
from pathlib import Path

from .config import MachineConfig, ShaperConfig
from .format_ist import read_ist_file
from .gcode_parser import parse_gcode_file
from .planner import plan_trajectory
from .report import (
    compute_file_metrics,
    plot_corner_comparison,
    plot_low_speed_quantization,
    plot_quantization_5_200_dither,
    plot_real_file_report,
)
from .sampler import build_ist_and_wrapper
from .simulator import (
    run_corner_vibration_suite,
    run_low_speed_quantization_sweep,
    run_speed_quantization_comparison,
)


def cmd_translate(args: argparse.Namespace) -> int:
    t_start = time.perf_counter()
    machine = MachineConfig(
        accel_xy_override=args.accel_xy,
        vel_xy_override=args.vel_xy,
        jerk_xy_override=args.jerk_xy,
    )
    shaper_cfg = ShaperConfig(
        type_x=args.shaper_x,
        type_y=args.shaper_y,
        freq_x=args.freq_x,
        freq_y=args.freq_y,
        zeta_x=args.zeta_x,
        zeta_y=args.zeta_y,
        pa_smooth_time=args.pa_smooth,
        pa_k_override=args.pa_k,
        e_align_mode=args.e_align,
        slot_us=args.slot_us,
        dither_mode=args.dither,
    )

    parsed = parse_gcode_file(
        args.input, machine=machine, split_start_end=not args.no_split, pa_k_override=args.pa_k
    )
    traj = plan_trajectory(parsed)

    out_ist = Path(args.output_ist)
    out_wrapper = Path(args.output_wrapper) if args.output_wrapper else None
    sampled, hdr = build_ist_and_wrapper(
        parsed, traj, machine, shaper_cfg, out_ist, wrapper_gcode_path=out_wrapper
    )

    decoded = read_ist_file(
        out_ist,
        expected_model=machine.model,
        expected_steps_per_mm=machine.steps_per_mm,
        verify_crc=True,
    )
    metrics = compute_file_metrics(parsed, traj, sampled, decoded, out_ist, machine)
    elapsed = time.perf_counter() - t_start

    if args.plot:
        plot_real_file_report(decoded, parsed, traj, sampled, machine, args.plot)
    if args.report_json:
        rp = Path(args.report_json)
        rp.parent.mkdir(parents=True, exist_ok=True)
        payload = asdict(metrics)
        payload["elapsed_s"] = round(elapsed, 3)
        payload["warnings"] = parsed.warnings
        payload["notes"] = parsed.notes
        rp.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Translated {args.input} -> {out_ist} in {elapsed:.2f}s")
    print(f"  Duration: {metrics.duration_mm_ss} ({metrics.duration_s:.2f}s), {metrics.total_data_blocks:,} blocks, {metrics.ist_size_mb:.3f} MB ({metrics.bytes_per_s:.0f} B/s)")
    print(f"  Max steps/slot: {metrics.max_steps_per_slot}")
    print(f"  Max step rates: dominant={metrics.max_dominant_step_rate_hz:.0f} Hz, total={metrics.max_total_pulse_rate_hz:.0f} Hz (P99={metrics.p99_total_pulse_rate_hz:.0f} Hz)")
    print(f"  Endpoint error (steps): {metrics.endpoint_error_steps}")
    print(f"  Net extrusion: target={metrics.net_extrusion_target_mm:.4f} mm, decoded={metrics.net_extrusion_decoded_mm:.4f} mm (err={metrics.extrusion_error_pct:.6f}%)")
    print(f"  Cont peak vel (mm/s):   {metrics.cont_peak_vel_mm_s} (limits={metrics.max_vel_limits_mm_s})")
    print(f"  Cont peak accel (mm/s2): {metrics.cont_peak_accel_mm_s2} (limits={metrics.max_accel_limits_mm_s2})")
    print(f"  PA peaks: offset={metrics.pa_peak_offset_mm:.4f} mm, vel={metrics.pa_peak_vel_mm_s:.2f} mm/s, accel={metrics.pa_peak_accel_mm_s2:.1f} mm/s2")
    print(f"  Overflows: {metrics.overflow_count}, Block mismatches: {metrics.block_start_mismatch_count}, Events: {metrics.event_count}")
    if parsed.warnings:
        for w in parsed.warnings:
            print(f"  WARNING: {w}")
    if parsed.notes:
        for n in parsed.notes:
            print(f"  NOTE: {n}")
    return 0


def cmd_simulate(args: argparse.Namespace) -> int:
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    results, meta = run_corner_vibration_suite(
        shaper_freq_hz=args.freq,
        zeta=args.zeta,
        sys_freqs_hz=(args.freq * 0.9, args.freq, args.freq * 1.1),
        slot_us=args.slot_us,
        accel_mm_s2=args.accel,
        speed_mm_s=args.speed,
    )
    plot_corner_comparison(results, meta, out_dir / "corner_comparison.png")

    sweep = run_low_speed_quantization_sweep(res_freq_hz=args.freq, zeta=args.zeta)
    plot_low_speed_quantization(sweep, out_dir / "low_speed_quantization.png")

    summary = {
        "corner_suite": [
            {
                "freq_sys_hz": r.freq_sys_hz,
                "unshaped_peak_vib_um": round(r.unshaped_peak_vib_mm * 1e3, 3),
                "shaped_peak_vib_um": round(r.shaped_peak_vib_mm * 1e3, 3),
                "reduction_pct": round(r.reduction_pct, 2),
                "unshaped_cont_peak_vib_um": round(r.unshaped_cont_peak_vib_mm * 1e3, 3),
                "shaped_cont_peak_vib_um": round(r.shaped_cont_peak_vib_mm * 1e3, 3),
                "cont_reduction_pct": round(r.cont_reduction_pct, 2),
            }
            for r in results
        ],
        "low_speed_summary": {},
    }
    for slot_us, pts in sweep.items():
        worst_pos = max(pts, key=lambda p: p.cont_max_pos_err_um)
        worst_vib = max(pts, key=lambda p: p.res_vib_peak_um)
        worst_jit = max(pts, key=lambda p: p.step_interval_jitter_ratio)
        summary["low_speed_summary"][str(slot_us)] = {
            "max_edge_err_um": round(max(p.max_pos_err_um for p in pts), 3),
            "max_cont_pos_err_um": round(worst_pos.cont_max_pos_err_um, 3),
            "max_cont_pos_err_speed": worst_pos.speed_mm_s,
            "max_cont_rms_err_um": round(max(p.cont_rms_pos_err_um for p in pts), 3),
            "worst_vib_peak_um": round(worst_vib.res_vib_peak_um, 3),
            "worst_vib_speed": worst_vib.speed_mm_s,
            "max_jitter_ratio": round(worst_jit.step_interval_jitter_ratio, 3),
            "max_jitter_speed": worst_jit.speed_mm_s,
        }
    (out_dir / "sim_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))

    # Expanded 5–200 mm/s beat-frequency comparison + 0.5–15 mm/s low-speed safety check
    import numpy as np

    speeds_5_200 = np.round(np.arange(5.0, 200.001, 0.2), 3)
    speeds_low = np.round(np.concatenate([np.arange(0.5, 5.0, 0.5), np.arange(5.0, 15.01, 0.2)]), 3)
    dither_modes = ("none", "hp_tpdf", "hp_errfb")
    comp_5_200 = run_speed_quantization_comparison(
        speeds_mm_s=speeds_5_200,
        dither_modes=dither_modes,
        slot_us=args.slot_us,
        res_freq_hz=args.freq,
        zeta=args.zeta,
    )
    low_check = run_speed_quantization_comparison(
        speeds_mm_s=speeds_low,
        dither_modes=dither_modes,
        slot_us=args.slot_us,
        res_freq_hz=args.freq,
        zeta=args.zeta,
    )
    plot_quantization_5_200_dither(comp_5_200, low_check, out_dir / "quantization_5_200_dither.png")

    beat_speeds = (9.6, 10.0, 10.4, 20.4, 50.4, 100.4, 150.4, 199.6)
    q_summary = {"slot_us": args.slot_us, "res_freq_hz": args.freq, "zeta": args.zeta, "modes": {}}
    for mode in dither_modes:
        pts = comp_5_200[mode]
        pts_lo = low_check[mode]
        by_v = {round(p.speed_mm_s, 1): p for p in pts}
        worst_rms_pt = max(pts, key=lambda p: p.res_vib_rms_um)
        worst_pk_pt = max(pts, key=lambda p: p.res_vib_peak_um)
        pts_sub5 = [p for p in pts_lo if p.speed_mm_s < 5.0]
        q_summary["modes"][mode] = {
            "count_5_200": len(pts),
            "max_rms_um": round(worst_rms_pt.res_vib_rms_um, 3),
            "max_rms_speed": worst_rms_pt.speed_mm_s,
            "median_rms_um": round(float(np.median([p.res_vib_rms_um for p in pts])), 3),
            "max_peak_um": round(worst_pk_pt.res_vib_peak_um, 3),
            "max_peak_speed": worst_pk_pt.speed_mm_s,
            "median_peak_um": round(float(np.median([p.res_vib_peak_um for p in pts])), 3),
            "max_edge_err_um": round(max(p.max_pos_err_um for p in pts), 3),
            "max_cont_pos_err_um": round(max(p.cont_max_pos_err_um for p in pts), 3),
            "total_reversals_5_200": int(sum(p.reversal_count for p in pts)),
            "total_reversals_0p5_15": int(sum(p.reversal_count for p in pts_lo)),
            "max_endpoint_err_steps": int(max([p.endpoint_err_steps for p in pts] + [p.endpoint_err_steps for p in pts_lo])),
            "low_speed_0p5_4p5_max_peak_um": round(max(p.res_vib_peak_um for p in pts_sub5), 3),
            "low_speed_0p5_4p5_max_rms_um": round(max(p.res_vib_rms_um for p in pts_sub5), 3),
            "beats": {
                str(bv): {
                    "rms_um": round(by_v[bv].res_vib_rms_um, 3),
                    "peak_um": round(by_v[bv].res_vib_peak_um, 3),
                    "edge_err_um": round(by_v[bv].max_pos_err_um, 3),
                    "reversals": by_v[bv].reversal_count,
                    "endpoint_err": by_v[bv].endpoint_err_steps,
                }
                for bv in beat_speeds
                if bv in by_v
            },
        }
    (out_dir / "quantization_5_200_summary.json").write_text(
        json.dumps(q_summary, indent=2), encoding="utf-8"
    )
    print(json.dumps(q_summary, indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="MK3S Offline IS Translator & Simulator (M1)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    pt = sub.add_parser("translate", help="Translate G-code to .ist v0.1 and verify")
    pt.add_argument("input", help="Input G-code file")
    pt.add_argument("output_ist", help="Output .ist file")
    pt.add_argument("--output-wrapper", help="Optional wrapper _is.gcode output path")
    pt.add_argument("--no-split", action="store_true", help="Treat entire file as body")
    pt.add_argument("--shaper-x", default="zv")
    pt.add_argument("--shaper-y", default="zv")
    pt.add_argument("--freq-x", type=float, default=40.0)
    pt.add_argument("--freq-y", type=float, default=40.0)
    pt.add_argument("--zeta-x", type=float, default=0.1)
    pt.add_argument("--zeta-y", type=float, default=0.1)
    pt.add_argument("--pa-k", type=float, default=None)
    pt.add_argument("--pa-smooth", type=float, default=0.02)
    pt.add_argument("--e-align", default="centroid", choices=["centroid", "none", "same_shaper"])
    pt.add_argument("--slot-us", type=int, default=1000)
    pt.add_argument("--dither", default="hp_errfb", choices=["none", "hp_tpdf", "hp_errfb"], help="Quantization dither mode for X/Y (default: hp_errfb)")
    pt.add_argument("--accel-xy", type=float, default=None, help="Override XY max accel (mm/s^2)")
    pt.add_argument("--vel-xy", type=float, default=None, help="Override XY max vel (mm/s)")
    pt.add_argument("--jerk-xy", type=float, default=None, help="Override XY max jerk (mm/s)")
    pt.add_argument("--plot", help="Optional real-file report PNG output path")
    pt.add_argument("--report-json", help="Optional metrics JSON output path")
    pt.set_defaults(func=cmd_translate)

    ps = sub.add_parser("simulate", help="Run corner vibration and low-speed quantization suites")
    ps.add_argument("--out-dir", default=str(Path(__file__).resolve().parents[1] / "output"), help="Output directory (default: mk3s_offline_is/output)")
    ps.add_argument("--freq", type=float, default=40.0)
    ps.add_argument("--zeta", type=float, default=0.1)
    ps.add_argument("--slot-us", type=int, default=1000)
    ps.add_argument("--accel", type=float, default=2500.0)
    ps.add_argument("--speed", type=float, default=100.0)
    ps.set_defaults(func=cmd_simulate)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
