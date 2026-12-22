"""Strict G-code parser with start/body/end splitting and Prusa LA10/LA15 M900 compatibility.

Modal semantics verified against prusa3d/Prusa-Firmware commit f3e0dfd (GPL v3):
- M204 legacy S/T vs P/R/T: Firmware/Marlin_main.cpp:L6172-L6190
- M205 X sets both X and Y when Y omitted: Firmware/Marlin_main.cpp:L6215-L6216
- M900 la10compat state machine: Firmware/la10compat.h & Firmware/la10compat.cpp:L48-L65
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

from .config import MachineConfig
from .format_ist import EventCode, EventRecord

_TOKEN_RE = re.compile(r"([A-Za-z])\s*([-+]?(?:\d+\.?\d*|\.\d+))?")
_LA_LA10_MIN = 10.0  # Threshold from Prusa-Firmware Firmware/la10compat.h comments


class UnsupportedGcodeError(ValueError):
    """Raised immediately when an unsupported or invalid command is encountered in body."""

    def __init__(self, line_no: int, raw_line: str, message: str) -> None:
        self.line_no = line_no
        self.raw_line = raw_line.rstrip("\r\n")
        super().__init__(f"Line {line_no}: {message} | raw={self.raw_line!r}")


@dataclass
class MoveCommand:
    """Physical linear move command extracted from G0/G1."""

    line_no: int
    start_pos: Tuple[float, float, float, float]  # cumulative physical (X, Y, Z, E) in mm
    end_pos: Tuple[float, float, float, float]    # cumulative physical (X, Y, Z, E) in mm
    feedrate_mm_s: float                          # requested feedrate after M220 scaling
    seg_accel_mm_s2: float                        # M204 accel matching move type
    max_vel: Tuple[float, float, float, float]
    max_accel: Tuple[float, float, float, float]
    max_jerk: Tuple[float, float, float, float]
    pa_k: float
    is_extruding: bool                            # True if dist_xyz > 0 and dE > 0
    is_retract_only: bool                         # True if dist_xyz == 0 and dE != 0
    is_wipe_or_retract_move: bool                 # True if dist_xyz > 0 and dE < 0


@dataclass
class TimedEvent:
    """Zero-time event (or dwell sync) anchored before a specific move index."""

    move_index: int  # Index into ParseResult.moves before which this occurs (len(moves) = end)
    line_no: int
    record: EventRecord
    is_sync: bool = False  # If True, planner brings velocity to 0 at this point


@dataclass
class ParseResult:
    source_path: Optional[Path]
    source_sha256: bytes
    start_lines: List[str]
    end_lines: List[str]
    body_start_line: int
    body_end_line: int
    moves: List[MoveCommand]
    events: List[TimedEvent]
    start_pos: Tuple[float, float, float, float]
    end_pos: Tuple[float, float, float, float]
    initial_pa_k: float
    warnings: List[str] = field(default_factory=list)
    notes: List[str] = field(default_factory=list)
    final_max_vel: Tuple[float, float, float, float] = (200.0, 200.0, 12.0, 120.0)
    final_max_accel: Tuple[float, float, float, float] = (1000.0, 1000.0, 200.0, 5000.0)
    net_extrusion_mm: float = 0.0
    total_positive_e_mm: float = 0.0
    total_negative_e_mm: float = 0.0


def _strip_comment(line: str) -> str:
    idx = line.find(";")
    return line[:idx].strip() if idx >= 0 else line.strip()


def _parse_params(code: str) -> Tuple[str, Dict[str, Optional[float]]]:
    """Parse command word (e.g. 'G1', 'M862.3') and letter-value parameters."""
    parts = code.split(None, 1)
    cmd = parts[0].upper()
    rest = parts[1] if len(parts) > 1 else ""
    params: Dict[str, Optional[float]] = {}
    # Handle quoted strings (e.g. M862.3 P "MK3S") gracefully only when callers ignore them
    for m in _TOKEN_RE.finditer(rest):
        key = m.group(1).upper()
        val_str = m.group(2)
        params[key] = float(val_str) if val_str is not None else None
    return cmd, params


def _find_split_indices(lines: List[str]) -> Tuple[int, int]:
    """Find (body_start_idx, body_end_idx) as 0-based slices [start, end).

    For PrusaSlicer G-code:
    - Start section ends right before the first ';LAYER_CHANGE' comment if present,
      otherwise right after the last homing/mesh/temp-wait/intro-line command.
    - End section starts at the first ';TYPE:Custom' / '; Filament-specific end gcode' /
      '; end_gcode' after the final extrusion move, or at the first M84/M104 S0/M140 S0
      after the final extrusion move.
    """
    n = len(lines)
    # 1. Body start
    body_start = None
    for i, raw in enumerate(lines):
        if raw.strip().startswith(";LAYER_CHANGE"):
            body_start = i
            break
    if body_start is None:
        last_setup = -1
        for i, raw in enumerate(lines):
            code = _strip_comment(raw)
            if not code:
                continue
            cmd = code.split()[0].upper()
            if cmd in {"G28", "G80", "M109", "M190", "M862.1", "M862.3", "M115"}:
                last_setup = i
        body_start = last_setup + 1

    # 2. Find last line that looks like a printing extrusion move (G1 with positive E)
    # Stop scanning before prusaslicer config footer if present.
    cfg_start = n
    for i, raw in enumerate(lines):
        if raw.strip().startswith("; prusaslicer_config = begin"):
            cfg_start = i
            break

    last_custom_marker = None
    for i in range(body_start, cfg_start):
        s = raw = lines[i].strip()
        if s in {";TYPE:Custom", "; Filament-specific end gcode", "; end_gcode"}:
            last_custom_marker = i
            break
        if s.startswith("; end gcode") or s.startswith("; End G-code"):
            last_custom_marker = i
            break

    if last_custom_marker is not None:
        body_end = last_custom_marker
    else:
        body_end = cfg_start
        for i in range(body_start, cfg_start):
            code = _strip_comment(lines[i])
            if not code:
                continue
            cmd, params = _parse_params(code)
            if cmd == "M84" or (cmd in {"M104", "M140"} and params.get("S") == 0):
                body_end = i
                break

    if body_end < body_start:
        body_end = body_start
    return body_start, body_end


def _update_modal_la10compat(
    k_val: float,
    la_mode: str,
    pa_k: float,
    line_no: int,
    raw_line: str,
    warnings: List[str],
    notes: List[str],
) -> Tuple[str, float]:
    """Prusa-Firmware Firmware/la10compat.cpp:L48-L65 (GPL v3) compatible M900 handler."""
    if k_val < 0.0:
        raise UnsupportedGcodeError(line_no, raw_line, f"Negative M900 K={k_val} not supported")
    if k_val == 0.0:
        return "UNKNOWN", 0.0
    if la_mode == "UNKNOWN":
        if k_val < _LA_LA10_MIN:
            la_mode = "LA15"
            pa_k = k_val
        else:
            la_mode = "LA10"
            pa_k = max(0.0, k_val * 0.002 - 0.01)
            warnings.append(
                f"Line {line_no}: M900 K={k_val} interpreted as legacy LA 1.0 -> converted to LA 1.5 K={pa_k:.5f} s"
            )
    elif la_mode == "LA15":
        if k_val < _LA_LA10_MIN:
            pa_k = k_val
        else:
            notes.append(
                f"Line {line_no}: Ignored LA 1.0 fallback M900 K={k_val} (already locked to LA 1.5 K={pa_k})"
            )
    else:  # LA10
        pa_k = max(0.0, k_val * 0.002 - 0.01)
        warnings.append(
            f"Line {line_no}: M900 K={k_val} converted from LA 1.0 -> LA 1.5 K={pa_k:.5f} s"
        )
    return la_mode, pa_k


def parse_gcode_text(
    text: str,
    machine: MachineConfig,
    split_start_end: bool = True,
    pa_k_override: Optional[float] = None,
    source_path: Optional[Path] = None,
) -> ParseResult:
    """Parse G-code string into start/end wrapper lines, body MoveCommands, and TimedEvents."""
    raw_bytes = text.encode("utf-8")
    source_sha256 = hashlib.sha256(raw_bytes).digest()
    lines = text.splitlines(keepends=True)
    if split_start_end:
        body_start_idx, body_end_idx = _find_split_indices(lines)
    else:
        body_start_idx, body_end_idx = 0, len(lines)

    start_lines = lines[:body_start_idx]
    end_lines = lines[body_end_idx:]

    # Modal state
    xyz_rel = False
    e_rel = False
    logical_pos = [0.0, 0.0, 0.0, 0.0]
    phys_pos = [0.0, 0.0, 0.0, 0.0]
    feedrate_mm_min = 1500.0
    feed_multiply = 1.0
    extrude_multiply = 1.0
    max_vel = list(machine.max_vel)
    max_accel = list(machine.max_accel)
    max_jerk = list(machine.max_jerk)
    print_accel = machine.print_accel
    retract_accel = machine.retract_accel
    travel_accel = machine.travel_accel
    la_mode = "UNKNOWN"
    pa_k = 0.0
    body_start_pos: Optional[Tuple[float, float, float, float]] = None
    body_initial_pa_k: Optional[float] = None

    moves: List[MoveCommand] = []
    events: List[TimedEvent] = []
    warnings: List[str] = []
    notes: List[str] = []
    total_pos_e = 0.0
    total_neg_e = 0.0

    def process_modal_and_move(idx: int, raw: str, in_body: bool) -> None:
        nonlocal xyz_rel, e_rel, feedrate_mm_min, feed_multiply, extrude_multiply
        nonlocal print_accel, retract_accel, travel_accel, la_mode, pa_k
        nonlocal body_start_pos, body_initial_pa_k, total_pos_e, total_neg_e

        line_no = idx + 1
        code = _strip_comment(raw)
        if not code:
            return
        cmd, params = _parse_params(code)

        # Strip optional N<line> prefix if present
        if cmd.startswith("N") and cmd[1:].isdigit():
            rest = code.split(None, 1)
            if len(rest) < 2:
                return
            cmd, params = _parse_params(rest[1])

        if cmd in {"G0", "G1"}:
            if "F" in params and params["F"] is not None:
                if params["F"] <= 0:
                    raise UnsupportedGcodeError(line_no, raw, f"Non-positive feedrate F={params['F']}")
                feedrate_mm_min = params["F"]

            new_logical = logical_pos.copy()
            d_phys = [0.0, 0.0, 0.0, 0.0]
            has_move = False
            for axis_idx, letter in enumerate(("X", "Y", "Z", "E")):
                if letter in params and params[letter] is not None:
                    val = params[letter]
                    if axis_idx < 3:
                        if xyz_rel:
                            d = val
                            new_logical[axis_idx] = logical_pos[axis_idx] + val
                        else:
                            d = val - logical_pos[axis_idx]
                            new_logical[axis_idx] = val
                    else:
                        if e_rel:
                            d = val * extrude_multiply
                            new_logical[3] = logical_pos[3] + val
                        else:
                            d = (val - logical_pos[3]) * extrude_multiply
                            new_logical[3] = val
                    d_phys[axis_idx] = d
                    if abs(d) > 0.0:
                        has_move = True

            if not has_move:
                logical_pos[:] = new_logical
                return

            prev_phys = tuple(phys_pos)
            next_phys = tuple(phys_pos[a] + d_phys[a] for a in range(4))
            logical_pos[:] = new_logical
            phys_pos[:] = next_phys

            if in_body:
                dist_xyz = (d_phys[0] ** 2 + d_phys[1] ** 2 + d_phys[2] ** 2) ** 0.5
                de = d_phys[3]
                if de > 0:
                    total_pos_e += de
                elif de < 0:
                    total_neg_e += de
                is_retract_only = dist_xyz <= 1e-12 and abs(de) > 1e-12
                is_extruding = dist_xyz > 1e-12 and de > 1e-12
                is_wipe_or_retract = dist_xyz > 1e-12 and de < -1e-12
                if is_retract_only:
                    seg_accel = retract_accel
                elif machine.accel_xy_override is not None:
                    seg_accel = machine.accel_xy_override
                elif is_extruding:
                    seg_accel = print_accel
                else:
                    seg_accel = travel_accel

                eff_vel = machine.effective_max_vel(tuple(max_vel))  # type: ignore[arg-type]
                eff_acc = machine.effective_max_accel(tuple(max_accel))  # type: ignore[arg-type]
                eff_jerk = machine.effective_max_jerk(tuple(max_jerk))  # type: ignore[arg-type]
                eff_k = pa_k_override if pa_k_override is not None else pa_k

                moves.append(
                    MoveCommand(
                        line_no=line_no,
                        start_pos=prev_phys,  # type: ignore[arg-type]
                        end_pos=next_phys,    # type: ignore[arg-type]
                        feedrate_mm_s=(feedrate_mm_min / 60.0) * feed_multiply,
                        seg_accel_mm_s2=seg_accel,
                        max_vel=eff_vel,
                        max_accel=eff_acc,
                        max_jerk=eff_jerk,
                        pa_k=eff_k,
                        is_extruding=is_extruding,
                        is_retract_only=is_retract_only,
                        is_wipe_or_retract_move=is_wipe_or_retract,
                    )
                )
        elif cmd == "G21":
            return  # millimeters
        elif cmd == "G90":
            xyz_rel = False
            e_rel = False
        elif cmd == "G91":
            xyz_rel = True
            e_rel = True
        elif cmd == "M82":
            e_rel = False
        elif cmd == "M83":
            e_rel = True
        elif cmd == "G92":
            # Reset logical coordinate without physical motion
            if not params:
                logical_pos[:] = [0.0, 0.0, 0.0, 0.0]
            else:
                for axis_idx, letter in enumerate(("X", "Y", "Z", "E")):
                    if letter in params and params[letter] is not None:
                        logical_pos[axis_idx] = params[letter]
        elif cmd == "M201":
            for axis_idx, letter in enumerate(("X", "Y", "Z", "E")):
                if letter in params and params[letter] is not None:
                    val = params[letter]
                    if val <= 0:
                        raise UnsupportedGcodeError(line_no, raw, f"Invalid M201 {letter}={val}")
                    max_accel[axis_idx] = val
        elif cmd == "M203":
            for axis_idx, letter in enumerate(("X", "Y", "Z", "E")):
                if letter in params and params[letter] is not None:
                    val = params[letter]
                    if val <= 0:
                        raise UnsupportedGcodeError(line_no, raw, f"Invalid M203 {letter}={val}")
                    max_vel[axis_idx] = val
        elif cmd == "M204":
            if "S" in params and params["S"] is not None:
                print_accel = params["S"]
                travel_accel = params["S"]
                if "T" in params and params["T"] is not None:
                    retract_accel = params["T"]
            else:
                if "P" in params and params["P"] is not None:
                    print_accel = params["P"]
                if "R" in params and params["R"] is not None:
                    retract_accel = params["R"]
                if "T" in params and params["T"] is not None:
                    travel_accel = params["T"]
        elif cmd == "M205":
            if "X" in params and params["X"] is not None:
                max_jerk[0] = params["X"]
                if "Y" not in params:
                    max_jerk[1] = params["X"]
            if "Y" in params and params["Y"] is not None:
                max_jerk[1] = params["Y"]
            if "Z" in params and params["Z"] is not None:
                max_jerk[2] = params["Z"]
            if "E" in params and params["E"] is not None:
                max_jerk[3] = params["E"]
            # S, T, B accepted (minimum feedrates / min segment time)
        elif cmd == "M220":
            if "S" in params and params["S"] is not None:
                if params["S"] <= 0:
                    raise UnsupportedGcodeError(line_no, raw, f"Invalid M220 S={params['S']}")
                feed_multiply = params["S"] / 100.0
        elif cmd == "M221":
            if "S" in params and params["S"] is not None:
                if params["S"] < 0:
                    raise UnsupportedGcodeError(line_no, raw, f"Invalid M221 S={params['S']}")
                extrude_multiply = params["S"] / 100.0
        elif cmd == "M900":
            if "K" in params and params["K"] is not None:
                la_mode, pa_k = _update_modal_la10compat(
                    params["K"], la_mode, pa_k, line_no, raw, warnings, notes
                )
        elif cmd == "G4":
            if in_body:
                dwell_ms = 0
                if "P" in params and params["P"] is not None:
                    dwell_ms = max(0, min(65535, int(round(params["P"]))))
                elif "S" in params and params["S"] is not None:
                    dwell_ms = max(0, min(65535, int(round(params["S"] * 1000.0))))
                events.append(
                    TimedEvent(
                        move_index=len(moves),
                        line_no=line_no,
                        record=EventRecord(EventCode.DWELL_MS, dwell_ms),
                        is_sync=True,
                    )
                )
        elif cmd == "M104":
            if in_body and "S" in params and params["S"] is not None:
                tenths = max(0, min(65535, int(round(params["S"] * 10.0))))
                events.append(
                    TimedEvent(
                        move_index=len(moves),
                        line_no=line_no,
                        record=EventRecord(EventCode.SET_HOTEND_TEMP, tenths),
                    )
                )
        elif cmd == "M140":
            if in_body and "S" in params and params["S"] is not None:
                tenths = max(0, min(65535, int(round(params["S"] * 10.0))))
                events.append(
                    TimedEvent(
                        move_index=len(moves),
                        line_no=line_no,
                        record=EventRecord(EventCode.SET_BED_TEMP, tenths),
                    )
                )
        elif cmd == "M106":
            if in_body:
                s = params.get("S")
                fan = 255 if s is None else max(0, min(255, int(round(s))))
                events.append(
                    TimedEvent(
                        move_index=len(moves),
                        line_no=line_no,
                        record=EventRecord(EventCode.SET_FAN_SPEED, fan),
                    )
                )
        elif cmd == "M107":
            if in_body:
                events.append(
                    TimedEvent(
                        move_index=len(moves),
                        line_no=line_no,
                        record=EventRecord(EventCode.SET_FAN_SPEED, 0),
                    )
                )
        elif cmd == "M73":
            if in_body:
                if "P" in params and params["P"] is not None:
                    pct = max(0, min(100, int(round(params["P"]))))
                    events.append(
                        TimedEvent(
                            move_index=len(moves),
                            line_no=line_no,
                            record=EventRecord(EventCode.PROGRESS_PCT, pct),
                        )
                    )
                if "R" in params and params["R"] is not None:
                    rem = max(0, min(65535, int(round(params["R"]))))
                    events.append(
                        TimedEvent(
                            move_index=len(moves),
                            line_no=line_no,
                            record=EventRecord(EventCode.PROGRESS_REM_MIN, rem),
                        )
                    )
                # Q/S (silent mode estimates) accepted without emitting extra events
        else:
            if in_body:
                raise UnsupportedGcodeError(line_no, raw, f"Unsupported command {cmd!r} in print body")
            # In start section, commands like G28, G80, M109, M190, M862.*, M115 are left verbatim.

    # Process start section (updates modal state; preserves lines verbatim).
    for idx in range(body_start_idx):
        process_modal_and_move(idx, lines[idx], in_body=False)

    # Zero cumulative physical E tracking at start of body (so start intro line isn't mixed into body)
    body_start_pos = (phys_pos[0], phys_pos[1], phys_pos[2], 0.0)
    phys_pos[3] = 0.0
    body_initial_pa_k = pa_k_override if pa_k_override is not None else pa_k

    # Process body section strictly.
    for idx in range(body_start_idx, body_end_idx):
        process_modal_and_move(idx, lines[idx], in_body=True)

    body_end_pos = tuple(phys_pos)
    eff_final_vel = machine.effective_max_vel(tuple(max_vel))  # type: ignore[arg-type]
    eff_final_acc = machine.effective_max_accel(tuple(max_accel))  # type: ignore[arg-type]

    return ParseResult(
        source_path=source_path,
        source_sha256=source_sha256,
        start_lines=start_lines,
        end_lines=end_lines,
        body_start_line=body_start_idx + 1,
        body_end_line=body_end_idx,
        moves=moves,
        events=events,
        start_pos=body_start_pos,  # type: ignore[arg-type]
        end_pos=body_end_pos,      # type: ignore[arg-type]
        initial_pa_k=body_initial_pa_k,
        warnings=warnings,
        notes=notes,
        final_max_vel=eff_final_vel,
        final_max_accel=eff_final_acc,
        net_extrusion_mm=body_end_pos[3] - body_start_pos[3],
        total_positive_e_mm=total_pos_e,
        total_negative_e_mm=total_neg_e,
    )


def parse_gcode_file(
    path: Union[str, Path],
    machine: MachineConfig,
    split_start_end: bool = True,
    pa_k_override: Optional[float] = None,
) -> ParseResult:
    p = Path(path)
    text = p.read_text(encoding="utf-8", errors="replace")
    return parse_gcode_text(
        text,
        machine=machine,
        split_start_end=split_start_end,
        pa_k_override=pa_k_override,
        source_path=p,
    )
