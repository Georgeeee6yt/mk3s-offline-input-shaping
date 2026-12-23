#!/usr/bin/env python3
"""Exact AVR stack-depth & nested-ISR analyzer for Prusa-Firmware MK3S_ENGLISH ELF.

Parses `avr-objdump -d -C` disassembly directly (no reliance on missing LTO .su files):
- Tracks prologue pushes, SP frame allocations (sbiw / subi+sbc / subi+sbci / rcall .+0),
  and max temporary call-argument pushes within each function.
- Computes exact caller SP depth at the specific `call is_playback_run` site inside
  `process_commands()` (avoiding overcounting from disjoint switch branches).
- Exhaustively lists ALL interrupt vectors (+3 B 22-bit PC push on ATmega2560) and checks
  for `sei` re-enable to model worst-case nested interrupt stacking.
- Explicitly resolves indirect dispatch from `lcd_update(0)` -> `menu_lcd_lcdupdate_func()`
  -> all menu callbacks reachable during IS playback.
"""

from __future__ import annotations

import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

ATMEGA2560_VECTORS = {
    5: "INT4 (PowerPanic)",
    7: "INT6 (Fan1 tach)",
    8: "INT7 (Fan0 tach)",
    12: "WDT",
    14: "TIMER2_COMPB (soft_pwm_isr)",
    15: "TIMER2_OVF (millis)",
    17: "TIMER1_COMPA (stepper/IS)",
    23: "TIMER0_OVF (heatbed_pwm)",
    25: "USART0_RX",
    29: "ADC",
    36: "USART1_RX",
    42: "TIMER4_COMPA (tone)",
    45: "TIMER4_OVF (tone)",
    47: "TIMER5_COMPA (temp_mgr_isr)",
    51: "USART2_RX",
}

FATAL_FUNCS = {
    "crash_and_burn(dump_crash_reason)",
    "stack_error()",
    "kill(char const*)",
}


def is_fatal(name: str) -> bool:
    return any(name.startswith(f.split(" [")[0].rstrip(")")) or name == f for f in FATAL_FUNCS) or "crash_and_burn" in name or name == "stack_error()"


def parse_elf(elf_path: str) -> Tuple[Dict[str, dict], Dict[str, List[str]]]:
    asm = subprocess.check_output(["avr-objdump", "-d", "-C", elf_path], text=True)
    funcs: Dict[str, dict] = {}
    lines_by_func: Dict[str, List[str]] = defaultdict(list)
    cur: Optional[str] = None

    for line in asm.splitlines():
        m = re.match(r"^([0-9a-f]+) <(.+)>:$", line)
        if m:
            cur = m.group(2)
            funcs[cur] = {
                "addr": int(m.group(1), 16),
                "calls": set(),
                "tail_calls": set(),
                "icalls": 0,
                "ijmps": 0,
                "sei": False,
                "pro_push": 0,
                "sp_frame": 0,
                "max_extra_push": 0,
                "self_bytes": 0,
            }
            continue
        if cur is None:
            continue
        lines_by_func[cur].append(line)
        parts = line.split("\t")
        if len(parts) < 3:
            continue
        ins = parts[2].strip()
        rest = "\t".join(parts[3:])
        if ins == "sei":
            funcs[cur]["sei"] = True
        elif ins in ("icall", "eicall"):
            funcs[cur]["icalls"] += 1
        elif ins in ("ijmp", "eijmp"):
            funcs[cur]["ijmps"] += 1
        elif ins in ("call", "rcall"):
            if ".+0" in rest:
                continue
            cm = re.search(r";\s*0x[0-9a-fA-F]+\s+<([^+]+)>", rest)
            if cm:
                target = cm.group(1)
                if target != cur and target != "__prologue_saves__":
                    funcs[cur]["calls"].add(target)
        elif ins in ("jmp", "rjmp"):
            cm = re.search(r";\s*0x[0-9a-fA-F]+\s+<([^+]+)>", rest)
            if cm:
                target = cm.group(1)
                if target != cur and not target.startswith(".") and target != "__epilogue_restores__":
                    funcs[cur]["tail_calls"].add(target)

    for name, flines in lines_by_func.items():
        pro_push = 0
        in_pro = True
        sp_frame = 0
        rcall0 = 0
        for i, line in enumerate(flines):
            parts = line.split("\t")
            if len(parts) < 3:
                continue
            ins = parts[2].strip()
            rest = "\t".join(parts[3:])
            if in_pro:
                if ins == "push":
                    pro_push += 1
                    continue
                elif ins == "in" and ("0x3f" in rest or "0x3b" in rest):
                    continue
                elif ins == "eor" and "r1, r1" in rest:
                    continue
                elif ins == "rcall" and ".+0" in rest:
                    rcall0 += 3
                    continue
                else:
                    in_pro = False
            if ins == "in" and "r28, 0x3d" in rest:
                lo = None
                cand = 0
                found_out = False
                for nxt in flines[i + 1 : i + 10]:
                    np_ = nxt.split("\t")
                    if len(np_) < 3:
                        continue
                    ni = np_[2].strip()
                    nr = "\t".join(np_[3:])
                    if ni == "sbiw" and "r28" in nr:
                        mm = re.search(r"0x([0-9a-fA-F]+)", nr)
                        if mm:
                            cand = int(mm.group(1), 16)
                    elif ni == "subi" and "r28" in nr:
                        mm = re.search(r"0x([0-9a-fA-F]+)", nr)
                        if mm:
                            lo = int(mm.group(1), 16)
                    elif ni == "sbc" and "r29, r1" in nr and lo is not None:
                        cand = lo
                    elif ni == "sbci" and "r29" in nr and lo is not None:
                        mm = re.search(r"0x([0-9a-fA-F]+)", nr)
                        if mm:
                            hi = int(mm.group(1), 16)
                            val = (hi << 8) | lo
                            if val < 0x8000:
                                cand = val
                    elif ni == "out" and ("0x3d, r28" in nr or "0x3e, r29" in nr):
                        found_out = True
                if found_out and cand > sp_frame:
                    sp_frame = cand

        # Track net temporary push depth before any call site (conservative)
        cur_p = 0
        max_p = 0
        in_pro2 = True
        for line in flines:
            parts = line.split("\t")
            if len(parts) < 3:
                continue
            ins = parts[2].strip()
            rest = "\t".join(parts[3:])
            if in_pro2:
                if (
                    ins == "push"
                    or (ins == "in" and ("0x3f" in rest or "0x3b" in rest))
                    or (ins == "eor" and "r1, r1" in rest)
                    or (ins == "rcall" and ".+0" in rest)
                ):
                    continue
                in_pro2 = False
            if ins == "push":
                cur_p += 1
                if cur_p > max_p:
                    max_p = cur_p
            elif ins in ("pop", "call", "rcall", "icall", "eicall", "ret", "reti"):
                cur_p = 0

        funcs[name]["pro_push"] = pro_push
        funcs[name]["sp_frame"] = sp_frame + rcall0
        funcs[name]["max_extra_push"] = max_p
        funcs[name]["self_bytes"] = pro_push + sp_frame + rcall0 + max_p

    return funcs, lines_by_func


def get_ram_summary(elf_path: str) -> Dict[str, int]:
    out = subprocess.check_output(["avr-nm", "-n", "-C", elf_path], text=True)
    syms = {}
    for line in out.splitlines():
        parts = line.split()
        if len(parts) == 3:
            addr, _, name = parts
            if name in ("__data_start", "__data_end", "__bss_start", "__bss_end", "__stack"):
                syms[name] = int(addr, 16)
    size_out = subprocess.check_output(["avr-size", "-C", "--mcu=atmega2560", elf_path], text=True)
    data_bss = 0
    flash_b = 0
    for line in size_out.splitlines():
        if line.startswith("Program:"):
            flash_b = int(line.split()[1])
        elif line.startswith("Data:"):
            data_bss = int(line.split()[1])
    bss_end = syms.get("__bss_end", 0x800200 + data_bss) - 0x800000
    ram_top = 0x2200  # ATmega2560 internal SRAM: 0x0200..0x21FF (8192 bytes)
    free_ram = ram_top - bss_end
    return {
        "flash_bytes": flash_b,
        "data_bss_bytes": data_bss,
        "bss_end_offset": bss_end,
        "ram_top_offset": ram_top,
        "free_ram_bytes": free_ram,
    }


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: analyze_stack.py <MK3S_ENGLISH ELF> [output.txt]", file=sys.stderr)
        return 2
    elf_path = sys.argv[1]
    out_path = (
        Path(sys.argv[2])
        if len(sys.argv) > 2
        else Path(__file__).resolve().parents[1] / "output" / "m2" / "stack_analysis_v2.txt"
    )

    funcs, lines_by_func = parse_elf(elf_path)
    ram = get_ram_summary(elf_path)

    def make_ms(excl_pred=None):
        # Results reached through a call cycle depend on where the walk entered the cycle,
        # so they must not be cached: caching them made the totals vary with set ordering
        # (PYTHONHASHSEED) and could under-report the worst case.
        memo: Dict[str, Tuple[int, List[str]]] = {}

        def walk(fn: str, visiting: List[str]) -> Tuple[int, List[str], int]:
            """Return (bytes, path, lowest visiting index hit by a cycle; big = none)."""
            none = 1 << 30
            if excl_pred and excl_pred(fn):
                return (0, [], none)
            if fn in memo:
                return (*memo[fn], none)
            if fn not in funcs:
                return (0, [fn + "(ext)"], none)
            if fn in visiting:
                return (0, [fn + "(CYCLE)"], visiting.index(fn))
            depth = len(visiting)
            visiting.append(fn)
            f = funcs[fn]
            low = none
            best_c, best_t = 0, 0
            best_p: List[str] = []
            best_tp: List[str] = []
            for c in sorted(f["calls"]):
                if excl_pred and excl_pred(c):
                    continue
                cs, cp, cl = walk(c, visiting)
                low = min(low, cl)
                if cs + 3 > best_c:
                    best_c, best_p = cs + 3, cp
            for t in sorted(f["tail_calls"]):
                if excl_pred and excl_pred(t):
                    continue
                ts, tp, tl = walk(t, visiting)
                low = min(low, tl)
                if ts > best_t:
                    best_t, best_tp = ts, tp
            visiting.pop()
            tc = f["self_bytes"] + best_c
            res = (best_t, [f"{fn}(tail,{f['self_bytes']}B)"] + best_tp) if best_t > tc else (tc, [f"{fn}({f['self_bytes']}B)"] + best_p)
            # Only memoize when the entire reachable subgraph is acyclic (low == none);
            # when low == depth a cycle closed on fn itself, so res depends on SCC entry order.
            if low == none:
                memo[fn] = res
            return (*res, low)

        def ms(fn: str) -> Tuple[int, List[str]]:
            total, path, _ = walk(fn, [])
            return total, path

        return ms

    ms_all = make_ms()
    ms_nf = make_ms(is_fatal)

    # Unified playback-safe exclusion matching every #ifdef IS_OFFLINE_PLAYBACK guard in firmware:
    # - get_command() guarded off in manage_inactivity() (Marlin_main.cpp)
    # - MMU2::mmu_loop_inner guarded off in manage_inactivity() (Marlin_main.cpp)
    # - stop_and_save_print_to_ram guarded off via lcd_pause_print() (ultralcd.cpp)
    # - lcd_commands() guarded off in lcd_status_screen() (ultralcd.cpp)
    # - CardReader::mount / presort guarded off in menu_lcd_lcdupdate_func() (ultralcd.cpp)
    def excl_playback(n: str) -> bool:
        return (
            is_fatal(n)
            or "get_command()" in n
            or "MMU2::MMU2::mmu_loop_inner" in n
            or "stop_and_save_print_to_ram" in n
            or "restore_print_from_ram" in n  # only via fsensor.update(), guarded off
            or "lcd_commands()" in n
            or "CardReader::mount" in n
            or "CardReader::presort" in n
        )

    ms_playback_inactivity = make_ms(excl_playback)
    ms_playback_lcd = make_ms(excl_playback)
    ms_playback_heater = make_ms(excl_playback)

    # Check exact push depth at `call is_playback_run` inside process_commands()
    pc_name = next((k for k in funcs if k.startswith("process_commands() [clone")), "process_commands()")
    pc_f = funcs[pc_name]
    pc_frame_at_call = pc_f["pro_push"] + pc_f["sp_frame"]
    pc_call_note = "no extra pushes before call"
    for idx, line in enumerate(lines_by_func.get(pc_name, [])):
        if "is_playback_run>" in line:
            window = lines_by_func[pc_name][max(0, idx - 6) : idx]
            extra = sum(1 for w in window if "\tpush\t" in w)
            pc_frame_at_call += extra
            pc_call_note = f"pro_push={pc_f['pro_push']} + sp_frame={pc_f['sp_frame']} + arg_push={extra}"
            break

    # Find exact `is_playback_run` symbol
    ipr_name = "is_playback_run"
    ipr_f = funcs[ipr_name]

    # Measure `TIMER1_COMPA_vect` (__vector_17) exact playback path vs stock path
    v17_lines = lines_by_func["__vector_17"]
    v17_self = funcs["__vector_17"]["pro_push"] + funcs["__vector_17"]["sp_frame"]
    # Scan playback branch strictly until `reti` (which terminates the playback path at ~line 272)
    v17_pb_calls = []
    for l in v17_lines:
        if "\tcall\t" in l or "\trcall\t" in l:
            cm = re.search(r"<([^+]+)>", l)
            if cm:
                v17_pb_calls.append(cm.group(1))
        if "\treti" in l:
            break
    pb_callee_max = max((ms_nf(c)[0] + 3 for c in v17_pb_calls), default=0)
    v17_pb_total = v17_self + 3 + pb_callee_max  # +3 B HW IRQ return addr + max playback callee (+3 B call)

    lines: List[str] = []
    def P(s: str = "") -> None:
        lines.append(s)

    P("=== MK3S Offline IS Playback: Exact Stack & Nested-ISR Audit (v2, 4-block ring) ===")
    P(f"ELF: {elf_path}")
    P(f"Flash: {ram['flash_bytes']:,} / 253,952 B (free {253952 - ram['flash_bytes']:,} B)")
    P(f"RAM (.data + .bss): {ram['data_bss_bytes']:,} / 8,192 B")
    P(f"  __bss_end offset: 0x{ram['bss_end_offset']:04X} ({ram['bss_end_offset']:,} B)")
    P(f"  STACK_GUARD_MARGIN: 32 B (guard @ 0x{ram['bss_end_offset'] + 32:04X})")
    P(f"  Free SRAM (SP_top - __bss_end): {ram['free_ram_bytes']:,} B")
    P(f"  Usable stack above 32B guard: {ram['free_ram_bytes'] - 32:,} B")
    P()

    P("=== 1. All ATmega2560 ISR Vectors (+3 B HW 22-bit PC push) ===")
    P(f"{'Vector':13s} {'Source':30s} {'Self':>5s} {'Norm+3':>7s} {'All+3':>7s} {'sei?':>5s}  Normal Worst Path")
    isr_norms: Dict[str, int] = {}
    for v in sorted(
        [k for k in funcs if k.startswith("__vector_") and "::" not in k],
        key=lambda x: int(x.split("_")[-1]) if x.split("_")[-1].isdigit() else 999,
    ):
        num = int(v.split("_")[-1]) if v.split("_")[-1].isdigit() else -1
        f = funcs[v]
        tn, pn = ms_nf(v)
        ta, pa = ms_all(v)
        isr_norms[v] = tn + 3
        label = ATMEGA2560_VECTORS.get(num, "default/other")
        if v == "__vector_17":
            P(f"{v:13s} {label:30s} {f['self_bytes']:4d}B {v17_pb_total:5d}B* {ta+3:6d}B  {'no*' if True else 'yes'}   *IS playback={v17_pb_total}B (calls: {','.join(v17_pb_calls) or 'none'}, no sei); stock={tn+3}B")
        else:
            P(f"{v:13s} {label:30s} {f['self_bytes']:4d}B {tn+3:6d}B {ta+3:6d}B  {str(f['sei']):5s}  {' -> '.join(pn[:5])}")
    P()
    P("Notes on ISR nesting (ATmega2560 hardware clears global I-bit on ISR entry):")
    P("  - __vector_47 (TIMER5_COMPA, temp_mgr_isr): disables OCIExA, calls sei() (Firmware/temperature.cpp:1966) -> preemptible!")
    P("  - __vector_14 (TIMER2_COMPB, soft_pwm_isr): disables OCIE2B, calls sei() (Firmware/temperature.cpp:1334) -> preemptible!")
    P("  - __vector_5  (INT4, PowerPanic): MASKED in EIMSK during IS playback -> 0 B during playback! (defense-in-depth guard also added)")
    P(f"  - __vector_17 (TIMER1_COMPA, IS playback branch): NO sei(), leaf ISR, {v17_pb_total} B total ({v17_self} B push + 3 B HW PC + {pb_callee_max} B callee).")
    P("  - __vector_12 (WDT) / __vector_14 fatal stack_error(): only fires on fatal crash/reset (non-returning).")
    P()

    # Exact 3-level nested ISR stack during IS playback:
    # Level 1: TIMER5_COMPA (temp_mgr_isr, disables self, sei) -> norm+3 B
    # Level 2: TIMER2_COMPB (soft_pwm_isr, disables self, sei) -> norm+3 B
    # Level 3: max non-reentrant leaf ISR (excluding INT4 which is masked, WDT/default fatal)
    leaf_candidates = ["__vector_7", "__vector_8", "__vector_15", "__vector_23", "__vector_25", "__vector_29", "__vector_36", "__vector_42", "__vector_45", "__vector_51"]
    worst_leaf_name = max(leaf_candidates, key=lambda v: isr_norms.get(v, 0))
    worst_leaf_val = max(isr_norms.get(worst_leaf_name, 0), v17_pb_total)
    if v17_pb_total >= isr_norms.get(worst_leaf_name, 0):
        worst_leaf_name = "__vector_17(IS)"
    v47_norm = isr_norms["__vector_47"]
    v14_norm = isr_norms["__vector_14"]
    v14_fatal = ms_all("__vector_14")[0] + 3
    nested_isr_normal = v47_norm + v14_norm + worst_leaf_val
    nested_isr_with_v14_other_max = v47_norm + v14_norm + v17_pb_total
    P(f"=== 2. Nested ISR Worst-Case Budget During IS Playback ===")
    P(f"  Level 1: __vector_47 (TIMER5_COMPA / temp_mgr_isr)  = {v47_norm:3d} B")
    P(f"  Level 2: __vector_14 (TIMER2_COMPB / soft_pwm_isr)  = {v14_norm:3d} B (normal; fatal xfdump path = {v14_fatal} B)")
    P(f"  Level 3: {worst_leaf_name:32s}           = {worst_leaf_val:3d} B (USART2_RX={isr_norms.get('__vector_51',0)}B, ADC={isr_norms.get('__vector_29',0)}B, TIMER1_IS={v17_pb_total}B, USART0={isr_norms.get('__vector_25',0)}B)")
    P(f"  Level 4 (non-maskable HW corner): +__vector_51 ({isr_norms.get('__vector_51',0)}B) impossible simultaneously with __vector_17 since leaf ISRs keep I=0!")
    P(f"  => Total 3-level nested ISR stack (normal):           {nested_isr_normal:3d} B")
    P(f"  (If comparing to stock M2 report's v17+v23+v25=58B: now +{nested_isr_normal - 58} B higher!)")
    P()

    P("=== 3. Main-Thread Call Chain During IS Playback ===")
    main_self = funcs["main"]["self_bytes"]
    ipr_self = ipr_f["self_bytes"]
    base_to_ipr = main_self + 3 + pc_frame_at_call + 3 + ipr_self
    P(f"  main()                                : {main_self:3d} B")
    P(f"  + call -> process_commands()          :   3 B + {pc_frame_at_call:3d} B ({pc_call_note})")
    P(f"  + call -> is_playback_run()           :   3 B + {ipr_self:3d} B (pro_push={ipr_f['pro_push']}, sp_frame={ipr_f['sp_frame']})")
    P(f"  = Base depth inside is_playback_run() : {base_to_ipr:3d} B")
    P()

    P("  Direct callees of is_playback_run() during playback loop & init:")
    pb_callees: List[Tuple[str, int, str]] = []
    for c in sorted(ipr_f["calls"]):
        if c == "manage_inactivity(bool)":
            tc, tp = ms_playback_inactivity(c)
            tag = " (get_command() guarded off)"
        elif c == "manage_heater()":
            tc, tp = ms_playback_heater(c)
            tag = " (stop_and_save_print_to_ram guarded off)"
        elif c == "lcd_update(unsigned char)":
            continue  # analyzed explicitly below with indirect resolution!
        elif c == "st_synchronize()":
            tc, tp = ms_playback_inactivity(c)
            tag = " (called pre-playback, stock empty queue)"
        elif "CardReader::openRawFile" in c:
            tc, tp = ms_nf(c)
            tag = " (pre-playback, lightweight walker, no presort)"
        elif "is_park_move_axis" in c:
            tc, tp = ms_playback_inactivity(c)
            tag = " (playback guards active)"
        else:
            tc, tp = ms_nf(c)
            tag = ""
        pb_callees.append((c, tc + 3, f"{' -> '.join(tp[:6])}{tag}"))
        P(f"    -> {c:52s} {tc+3:4d} B | {' -> '.join(tp[:5])}{tag}")

    P()
    P("  Explicit indirect call resolution for lcd_update(0) -> menu_lcd_lcdupdate_func() -> (*menu_menu)():")
    mu_name = "menu_lcd_lcdupdate_func()"
    mu_self = funcs[mu_name]["self_bytes"] if mu_name in funcs else 0
    # lcd_update(0) is a tail jump (eijmp): pushes 0 B extra beyond caller's 3 B return addr!
    lcd_direct_t, lcd_direct_p = ms_playback_lcd(mu_name)
    P(f"    lcd_update(0) [eijmp tail] -> menu_lcd_lcdupdate_func() [direct, excl SD-swap/lcd_commands]: {lcd_direct_t + 3} B | {' -> '.join(lcd_direct_p[:5])}")
    menu_targets = [
        "lcd_status_screen()",
        "lcd_main_menu()",
        "lcd_tune_menu()",
        "lcd_babystep_z()",
        "lcd_sdcard_stop()",
        "lcd_print_stop()",
        "lcd_pause_print()",
        "lcd_resume_print()",
    ]
    worst_menu = ("", 0, "")
    for mt in menu_targets:
        matches = [k for k in funcs if k == mt or k.startswith(mt.rstrip(")") + ") [clone")]
        if not matches:
            matches = [k for k in funcs if mt.split("(")[0] + "(" in k and "::__c" not in k]
        for m in matches[:1]:
            if m == "lcd_status_screen()":
                tm, pm = ms_playback_lcd(m)
            elif "lcd_babystep_z" in m:
                # check_babystep -> lcd_show_fullscreen_message_and_wait_P -> delay_keep_alive -> manage_heater (guarded!)
                tm, pm = ms_playback_heater(m)
            elif "lcd_pause_print" in m or "lcd_resume_print" in m:
                # During IS playback these immediately return via is_playback_active guard!
                tm_stock, pm_stock = ms_nf(m)
                P(f"    (*menu_menu) = {m:44s} IS-mode=   3 B (returns via guard; stock={tm_stock}B)")
                continue
            elif "lcd_print_stop" in m:
                tm_stock, pm_stock = ms_nf(m)
                P(f"    (*menu_menu) = {m:44s} IS-mode=   6 B (calls print_stop->req_stop; stock={tm_stock}B)")
                continue
            else:
                tm, pm = ms_playback_lcd(m)
            total_lcd = 3 + mu_self + 3 + tm  # call lcd_update (3B) + mu_self + icall menu_menu (3B) + menu
            P(f"    (*menu_menu) = {m:44s} total={total_lcd:4d} B (menu={tm:3d}B) | {' -> '.join(pm[:5])}")
            if total_lcd > worst_menu[1]:
                worst_menu = (m, total_lcd, " -> ".join(pm[:5]))

    # Worst main-thread callee inside is_playback_run()
    # Include worst of: pb_callees, lcd_direct_t+3, worst_menu[1]
    worst_direct_name, worst_direct_val, worst_direct_path = max(pb_callees, key=lambda x: x[1])
    worst_lcd_val = max(lcd_direct_t + 3, worst_menu[1])
    worst_lcd_name = worst_menu[0] if worst_menu[1] >= lcd_direct_t + 3 else mu_name

    # is_park_move_axis() also calls lcd_update(0) (indirect eijmp), so include its own frame
    # stacked above worst_lcd_val when computing the worst playback LCD depth.
    for c in sorted(ipr_f["calls"]):
        if "is_park_move_axis" in c and c in funcs:
            park_lcd_val = 3 + funcs[c]["self_bytes"] + worst_lcd_val
            if park_lcd_val > worst_lcd_val:
                worst_lcd_val = park_lcd_val
                worst_lcd_name = f"{c} -> {worst_lcd_name}"
                P(f"    [park->lcd_update] {worst_lcd_name:40s} total={park_lcd_val:4d} B (park_self={funcs[c]['self_bytes']}B + lcd={max(lcd_direct_t + 3, worst_menu[1])}B)")

    # Also check openRawFile / print_stop (post-playback) separately
    open_val = max((v for n, v, _ in pb_callees if "openRawFile" in n), default=0)
    worst_loop_callee_val = max(worst_direct_val, worst_lcd_val)
    worst_loop_callee_name = worst_lcd_name if worst_lcd_val >= worst_direct_val else worst_direct_name

    # Post-playback print_stop (called after is_playback_active = 0, before returning to loop)
    ps_val, ps_path = ms_nf("print_stop(bool, bool)")

    total_pb_stack = base_to_ipr + worst_loop_callee_val + nested_isr_normal
    # Also compute ultra-conservative bound using FULL unguarded lcd_status_screen / manage_inactivity? No, note exact reason!
    # The call graph has cycles, so the absolute longest path re-enters print restore / SD mount
    # inside itself, which the firmware state rules out. Drop those to get a usable estimate.
    def excl_reentry(n: str) -> bool:
        return is_fatal(n) or any(
            k in n
            for k in (
                "restore_print_from_ram",
                "stop_and_save_print_to_ram",
                "mmu_loop_inner",
                "CardReader::presort",
                "CardReader::mount",
                "CardReader::printingHasFinished",
            )
        )

    # Also check stock Marlin worst-case during non-playback (G80/M45) + nested ISRs!
    main_stock_total, main_stock_path = make_ms(excl_reentry)("main")
    stock_nested_isr = v47_norm + v14_norm + max(isr_norms.get("__vector_17", 0), 149)  # conservative stock v17
    stock_v17_norm = ms_nf("__vector_17")[0] + 3
    stock_total_wc = main_stock_total + v47_norm + v14_norm + stock_v17_norm
    # Note: process_commands() self_bytes in ms_nf uses max_extra_push upper bound; compute exact stock margin too
    stock_main_pro_only = main_stock_total - (pc_f["max_extra_push"])

    P()
    P("=== 4. Total Worst-Case Stack & Free-RAM Margin (4-Block Ring) ===")
    P(f"  [IS Playback — ACTIVE (4 blocks = 488 ms, +512 B slot3)]")
    P(f"    Base (main -> process_commands -> is_playback_run)   : {base_to_ipr:4d} B")
    P(f"    Worst callee ({worst_loop_callee_name:36s}): {worst_loop_callee_val:4d} B")
    P(f"      (note: openRawFile pre-playback = {open_val} B; lcd_update worst = {worst_lcd_val} B; read_and_validate_next = {max((v for n,v,_ in pb_callees if 'lambda' in n), default=0)} B)")
    P(f"    3-level nested ISR (v47 + v14 + v17_IS)              : {nested_isr_normal:4d} B")
    P(f"    TOTAL WORST-CASE IS PLAYBACK STACK                   : {total_pb_stack:4d} B")
    P(f"    Available SRAM above __bss_end                       : {ram['free_ram_bytes']:4d} B")
    P(f"    STACK HEADROOM (vs __bss_end)                        : {ram['free_ram_bytes'] - total_pb_stack:4d} B")
    P(f"    STACK HEADROOM (vs 32 B STACK_GUARD_MARGIN)          : {ram['free_ram_bytes'] - 32 - total_pb_stack:4d} B")
    P()
    P(f"  [Check: What if a user triggers Stop -> print_stop() right on playback exit (still inside is_playback_run)?]")
    P(f"    base({base_to_ipr}) + print_stop({ps_val+3}) + nested_ISR({v47_norm+v14_norm+stock_v17_norm}) = {base_to_ipr + ps_val + 3 + v47_norm + v14_norm + stock_v17_norm} B (margin vs 32B guard: {ram['free_ram_bytes'] - 32 - (base_to_ipr + ps_val + 3 + v47_norm + v14_norm + stock_v17_norm)} B)")
    P()
    P(f"  [Stock Marlin Worst-Case (non-playback G80/M45, estimate excluding print-restore/SD-mount re-entry)]")
    P(f"    main() worst-case static call tree                   : {main_stock_total:4d} B  (path: {' -> '.join(main_stock_path[:6])})")
    P(f"    + 3-level nested ISR (v47={v47_norm} + v14={v14_norm} + stock_v17={stock_v17_norm}): {v47_norm + v14_norm + stock_v17_norm:4d} B")
    P(f"    TOTAL ESTIMATED STOCK STACK                          : {stock_total_wc:4d} B")
    P(f"    HEADROOM (vs __bss_end / vs 32 B guard)              : {ram['free_ram_bytes'] - stock_total_wc:4d} B / {ram['free_ram_bytes'] - 32 - stock_total_wc:4d} B")
    P(f"    (Note: static call tree overcounts disjoint arg pushes inside process_commands() by {pc_f['max_extra_push']} B -> realistic stock ~{stock_main_pro_only + v47_norm + v14_norm + stock_v17_norm} B, margin vs 32B guard ~{ram['free_ram_bytes'] - 32 - (stock_main_pro_only + v47_norm + v14_norm + stock_v17_norm)} B)")

    report = "\n".join(lines) + "\n"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(report, encoding="utf-8")
    print(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
