#!/usr/bin/env python3
"""Generate M3 safe air-print test suite (v4.1) for MK3S Offline Input Shaping.

All 5 test pairs guarantee:
- Z >= 25.0 mm throughout .ist playback
- NO heating (M104 S0, M140 S0)
- NO extrusion (E = 0 everywhere, PA_K = 0)
- Stock MK3S acceleration limits (M201 X1800 Y1200, M204 S1800 T1800)
- Paper-mark skipped-step check built into every .gcode wrapper:
  G28 W -> G80 -> (50, 50, Z5) -> M0 Mark paper -> Z25 -> M980 -> Z25 -> (50, 50) -> Z5 -> M0 Compare mark

Source: v4.1 generation script delivered via Gemini「MK3S 離線 IS 專案交付」
(2026-12-23); output verified against the v4.1 manual (durations
66.57/20.98/90.96/183.41/268.62 s) and tools/check_airprint.py.

Regenerate (from repo root):
  python3 mk3s_offline_is/tools/generate_m3_airprint.py [output_dir]
Default output_dir is samples/m3_airprint/.
"""

from pathlib import Path
import sys

# This script lives in mk3s_offline_is/tools/; the mk3s_is package is one
# level up in mk3s_offline_is/.
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from mk3s_is.config import MachineConfig, ShaperConfig
from mk3s_is.gcode_parser import parse_gcode_text
from mk3s_is.planner import plan_trajectory
from mk3s_is.sampler import build_ist_and_wrapper
from mk3s_is.format_ist import read_ist_file


def make_wrapper_and_ist(name: str, desc: str, body_lines: list[str], out_dir: Path) -> None:
    start_lines = [
        f"; M3 Safe Air-Print Test (v4.1): {name} - {desc}\n",
        "; Safety: Z >= 25 mm, NO HEATING (M104 S0 / M140 S0), NO EXTRUSION (E = 0), Stock Accel (1800/1200)\n",
        "; IMPORTANT: Place paper under nozzle ONLY AFTER G80 finishes!\n",
        "G21\n",
        "G90\n",
        "M83\n",
        "M104 S0 ; safety: hotend OFF\n",
        "M140 S0 ; safety: bed OFF\n",
        "M107 ; safety: fan OFF\n",
        "G28 W ; home all without mesh bed level\n",
        "G80 ; mesh bed leveling (do NOT place paper before G80 finishes)\n",
        "G1 Z5 F720\n",
        "G1 X50 Y50 F3000\n",
        "M0 Mark paper ; place paper under nozzle, mark cross, press knob\n",
        "G1 Z25 F720\n",
    ]
    end_lines = [
        ";TYPE:Custom\n",
        "M107 ; fan off\n",
        "M104 S0 ; hotend off\n",
        "M140 S0 ; bed off\n",
        "G1 Z25 F720\n",
        "G1 X50 Y50 F3000 ; do NOT G28 before comparing mark\n",
        "G1 Z5 F720\n",
        "M0 Compare mark ; nozzle should return directly over the cross mark\n",
        "G1 Z45 F720 ; lift Z safely after comparison\n",
        "G1 X10 Y200 F3000 ; present bed\n",
        "M84 ; disable motors\n",
    ]
    body_preamble = [
        ";LAYER_CHANGE\n",
        "M201 X1800 Y1200 Z200 E5000\n",
        "M203 X200 Y200 Z12 E120\n",
        "M204 S1800 T1800\n",
        "M205 X8 Y8 Z0.4 E4.5\n",
    ]

    full_gcode = "".join(start_lines + body_preamble + [l + "\n" for l in body_lines] + end_lines)

    machine = MachineConfig()
    shaper_cfg = ShaperConfig(
        type_x="zv",
        type_y="zv",
        freq_x=40.0,
        freq_y=40.0,
        zeta_x=0.1,
        zeta_y=0.1,
        pa_smooth_time=0.02,
        dither_mode="hp_errfb",
    )

    parsed = parse_gcode_text(full_gcode, machine=machine, split_start_end=True)
    traj = plan_trajectory(parsed)

    out_ist = out_dir / f"{name}.ist"
    out_gcode = out_dir / f"{name}.gcode"
    build_ist_and_wrapper(parsed, traj, machine, shaper_cfg, out_ist, wrapper_gcode_path=out_gcode)

    dec = read_ist_file(out_ist, expected_model="MK3S", expected_steps_per_mm=machine.steps_per_mm, verify_crc=True)
    dur_s = dec.header.total_time_slots * dec.header.slot_us * 1e-6
    print(f"[OK] {name}: dur={dur_s:.2f}s blocks={dec.header.total_data_blocks} "
          f"start={dec.header.start_steps} end={dec.header.end_steps} events={len(dec.events)}")


def generate_all(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. M3_1X: Single-axis slow back-and-forth (> 1 min for Stage 0 Stop & Stage 1 slow single-axis)
    b1 = []
    for _ in range(12):
        b1.append("G1 X150 Y50 F2400")
        b1.append("G4 P250")
        b1.append("G1 X50 Y50 F2400")
        b1.append("G4 P250")
    make_wrapper_and_ist("M3_1X", "Single-axis X slow air-print (>60s, Stage 0 & 1)", b1, out_dir)

    # 2. M3_2SQ: 60x60 mm square corners at 80 mm/s (~21s, Stage 2)
    b2 = []
    for _ in range(6):
        b2.append("G1 X110 Y50 F4800")
        b2.append("G1 X110 Y110 F4800")
        b2.append("G1 X50 Y110 F4800")
        b2.append("G1 X50 Y50 F4800")
        b2.append("G4 P300")
    make_wrapper_and_ist("M3_2SQ", "60x60 mm square air-print (Stage 2)", b2, out_dir)

    # 3. M3_3SH: Multi-layer >1 min trajectory for Stage 3a (Pause/Resume), 3b (Stop in Park), 3d (SD Pull)
    b3 = []
    for layer in range(10):
        z = 25.0 + layer * 0.2
        if layer > 0:
            b3.append(f"G1 Z{z:.2f} F720")
        b3.append("G1 X130 Y50 F4800")
        b3.append("G1 X130 Y130 F4800")
        b3.append("G1 X50 Y130 F4800")
        b3.append("G1 X50 Y50 F4800")
        b3.append("G1 X130 Y130 F6000")
        b3.append("G1 X50 Y130 F4800")
        b3.append("G1 X130 Y50 F6000")
        b3.append("G1 X50 Y50 F4800")
        b3.append("G4 P400")
    make_wrapper_and_ist("M3_3SH", "Multi-layer functional test (>90s, Stage 3a/3b/3d)", b3, out_dir)

    # 4. M3_5FN: ~3 min slow motion with M106 S200 every ~20s, ending with M107 (Stage 3c)
    b5 = ["M106 S200"]
    for _ in range(8):
        for _ in range(2):
            b5.append("G1 X150 Y50 F2400")
            b5.append("G1 X150 Y150 F2400")
            b5.append("G1 X50 Y150 F2400")
            b5.append("G1 X50 Y50 F2400")
        b5.append("G4 P200")
        b5.append("M106 S200")
    b5.append("G1 X150 Y50 F2400")
    b5.append("G1 X150 Y150 F2400")
    b5.append("G1 X50 Y150 F2400")
    b5.append("G1 X50 Y50 F2400")
    b5.append("G4 P200")
    b5.append("M107")
    b5.append("G1 X150 Y50 F2400")
    b5.append("G1 X150 Y150 F2400")
    b5.append("G1 X50 Y150 F2400")
    b5.append("G1 X50 Y50 F2400")
    b5.append("G4 P200")
    make_wrapper_and_ist("M3_5FN", "3-min fan scaling test (M106 S200 every ~20s, end M107, Stage 3c)", b5, out_dir)

    # 5. M3_4FL: 12-layer full air-print (~4.5m, Stage 4)
    b4 = ["M106 S200"]
    for layer in range(12):
        z = 25.0 + layer * 0.2
        if layer > 0:
            b4.append(f"G1 Z{z:.2f} F720")
        b4.append("G1 X130 Y50 F5400")
        b4.append("G1 X130 Y130 F5400")
        b4.append("G1 X50 Y130 F5400")
        b4.append("G1 X50 Y50 F5400")
        b4.append("G1 X54 Y54 F7200")
        b4.append("G1 X126 Y54 F5400")
        b4.append("G1 X126 Y126 F5400")
        b4.append("G1 X54 Y126 F5400")
        b4.append("G1 X54 Y54 F5400")
        if layer % 2 == 0:
            for idx, yv in enumerate(range(58, 126, 4)):
                if idx % 2 == 0:
                    b4.append(f"G1 X54 Y{yv} F7200")
                    b4.append(f"G1 X126 Y{yv} F6600")
                else:
                    b4.append(f"G1 X126 Y{yv} F7200")
                    b4.append(f"G1 X54 Y{yv} F6600")
        else:
            for idx, xv in enumerate(range(58, 126, 4)):
                if idx % 2 == 0:
                    b4.append(f"G1 X{xv} Y54 F7200")
                    b4.append(f"G1 X{xv} Y126 F6600")
                else:
                    b4.append(f"G1 X{xv} Y126 F7200")
                    b4.append(f"G1 X{xv} Y54 F6600")
        b4.append("G1 X50 Y50 F7200")
        b4.append("G4 P250")
    b4.append("M107")
    make_wrapper_and_ist("M3_4FL", "12-layer full dense air-print (~4.5m, Stage 4)", b4, out_dir)


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "samples" / "m3_airprint"
    generate_all(out)