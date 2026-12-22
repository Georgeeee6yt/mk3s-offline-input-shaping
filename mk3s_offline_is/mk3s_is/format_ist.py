"""Binary timetable format v0.1 writer, independent reader, and validator (.ist).

All multi-byte fields are little-endian. Every block is exactly 512 bytes (1 SD sector).
See FORMAT_v0.1.md for full specification and rationale vs draft v0.
"""

from __future__ import annotations

import binascii
import struct
from dataclasses import dataclass
from enum import IntEnum
from pathlib import Path
from typing import List, Optional, Sequence, Tuple, Union

import numpy as np

SECTOR_SIZE = 512
HEADER_MAGIC = b"MKIS"
DATA_MAGIC = b"DB"
VERSION_MAJOR = 0
VERSION_MINOR = 1
DATA_HEADER_SIZE = 24
RECORDS_PER_BLOCK = (SECTOR_SIZE - DATA_HEADER_SIZE) // 4  # 122

FLAG_SAFE_PAUSE_END = 0x0001
FLAG_LAST_BLOCK = 0x0002

EVENT_MARKER_DZ = -128

HEADER_STRUCT = struct.Struct("<4sHH16s4fHBBffffffB3s4i4iII32s4f4f334sH")
DATA_HEADER_STRUCT = struct.Struct("<2sIHHBBiii")
assert HEADER_STRUCT.size == SECTOR_SIZE, f"Header size {HEADER_STRUCT.size} != {SECTOR_SIZE}"
assert DATA_HEADER_STRUCT.size == DATA_HEADER_SIZE, (
    f"Data header size {DATA_HEADER_STRUCT.size} != {DATA_HEADER_SIZE}"
)


class ShaperTypeCode(IntEnum):
    NONE = 0
    ZV = 1
    MZV = 2
    EI = 3


class EAlignModeCode(IntEnum):
    CENTROID = 0
    NONE = 1
    SAME_SHAPER = 2


class EventCode(IntEnum):
    SET_HOTEND_TEMP = 0x01   # uint16 tenths of deg C
    SET_BED_TEMP = 0x02      # uint16 tenths of deg C
    SET_FAN_SPEED = 0x03     # p0 = 0..255, p1 = 0
    PROGRESS_PCT = 0x04      # p0 = 0..100, p1 = 0
    PROGRESS_REM_MIN = 0x05  # uint16 minutes
    DWELL_MS = 0x06          # uint16 ms
    END_OF_STREAM = 0xFF     # 0


SHAPER_NAME_TO_CODE = {
    "none": ShaperTypeCode.NONE,
    "zv": ShaperTypeCode.ZV,
    "mzv": ShaperTypeCode.MZV,
    "ei": ShaperTypeCode.EI,
}
SHAPER_CODE_TO_NAME = {v: k for k, v in SHAPER_NAME_TO_CODE.items()}

E_ALIGN_NAME_TO_CODE = {
    "centroid": EAlignModeCode.CENTROID,
    "none": EAlignModeCode.NONE,
    "same_shaper": EAlignModeCode.SAME_SHAPER,
}
E_ALIGN_CODE_TO_NAME = {v: k for k, v in E_ALIGN_NAME_TO_CODE.items()}


class IstFormatError(ValueError):
    """Raised on corrupt, truncated, mismatched, or invalid .ist files."""


def crc16_ccitt(data: Union[bytes, bytearray, memoryview]) -> int:
    """Compute CRC-16-CCITT (poly 0x1021, init 0xFFFF) using fast C binascii.crc_hqx."""
    return binascii.crc_hqx(data, 0xFFFF)


def crc16_ccitt_reference(data: Union[bytes, bytearray]) -> int:
    """Reference bitwise CRC-16-CCITT for unit test cross-verification."""
    crc = 0xFFFF
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return crc


@dataclass(frozen=True)
class EventRecord:
    """Zero-time event encoded with dZ = -128."""

    code: EventCode
    param16: int = 0

    def __post_init__(self) -> None:
        if not (0 <= self.param16 <= 0xFFFF):
            raise ValueError(f"Event param16 out of uint16 range: {self.param16}")

    def pack(self) -> bytes:
        p0 = self.param16 & 0xFF
        p1 = (self.param16 >> 8) & 0xFF
        return struct.pack("<BBBb", int(self.code), p0, p1, EVENT_MARKER_DZ)

    @classmethod
    def unpack(cls, rec: bytes) -> "EventRecord":
        code_u8, p0, p1, dz = struct.unpack("<BBBb", rec)
        if dz != EVENT_MARKER_DZ:
            raise IstFormatError(f"Not an event record (dZ={dz})")
        return cls(code=EventCode(code_u8), param16=p0 | (p1 << 8))


@dataclass
class IstHeader:
    machine_model: str
    steps_per_mm: Tuple[float, float, float, float]
    slot_us: int
    shaper_type_x: str
    shaper_type_y: str
    shaper_freq_x: float
    shaper_freq_y: float
    shaper_zeta_x: float
    shaper_zeta_y: float
    pa_k: float
    pa_smooth_time: float
    e_align_mode: str
    start_steps: Tuple[int, int, int, int]
    end_steps: Tuple[int, int, int, int]
    total_data_blocks: int
    total_time_slots: int
    source_sha256: bytes
    max_vel_mm_s: Tuple[float, float, float, float]
    max_accel_mm_s2: Tuple[float, float, float, float]
    version_major: int = VERSION_MAJOR
    version_minor: int = VERSION_MINOR

    def pack(self) -> bytes:
        model_bytes = self.machine_model.encode("ascii")[:16].ljust(16, b"\x00")
        if len(self.source_sha256) != 32:
            raise ValueError(f"source_sha256 must be 32 bytes, got {len(self.source_sha256)}")
        raw_no_crc = HEADER_STRUCT.pack(
            HEADER_MAGIC,
            self.version_major,
            self.version_minor,
            model_bytes,
            *self.steps_per_mm,
            self.slot_us,
            int(SHAPER_NAME_TO_CODE[self.shaper_type_x]),
            int(SHAPER_NAME_TO_CODE[self.shaper_type_y]),
            self.shaper_freq_x,
            self.shaper_freq_y,
            self.shaper_zeta_x,
            self.shaper_zeta_y,
            self.pa_k,
            self.pa_smooth_time,
            int(E_ALIGN_NAME_TO_CODE[self.e_align_mode]),
            b"\x00\x00\x00",
            *self.start_steps,
            *self.end_steps,
            self.total_data_blocks,
            self.total_time_slots,
            self.source_sha256,
            *self.max_vel_mm_s,
            *self.max_accel_mm_s2,
            b"\x00" * 334,
            0,
        )
        crc = crc16_ccitt(raw_no_crc)
        return raw_no_crc[:-2] + struct.pack("<H", crc)

    @classmethod
    def unpack(cls, block: bytes) -> "IstHeader":
        if len(block) != SECTOR_SIZE:
            raise IstFormatError(f"Header block must be {SECTOR_SIZE} bytes, got {len(block)}")
        fields = HEADER_STRUCT.unpack(block)
        magic = fields[0]
        if magic != HEADER_MAGIC:
            raise IstFormatError(f"Invalid header magic: {magic!r}")
        stored_crc = fields[-1]
        computed_crc = crc16_ccitt(block[:-2] + b"\x00\x00")
        if stored_crc != computed_crc:
            raise IstFormatError(
                f"Header CRC mismatch: stored=0x{stored_crc:04X}, computed=0x{computed_crc:04X}"
            )
        ver_maj, ver_min = fields[1], fields[2]
        model = fields[3].rstrip(b"\x00").decode("ascii", errors="strict")
        steps_per_mm = tuple(float(x) for x in fields[4:8])
        slot_us = int(fields[8])
        sx_code, sy_code = int(fields[9]), int(fields[10])
        if ShaperTypeCode(sx_code) not in SHAPER_CODE_TO_NAME:
            raise IstFormatError(f"Unknown shaper_type_x: {sx_code}")
        if ShaperTypeCode(sy_code) not in SHAPER_CODE_TO_NAME:
            raise IstFormatError(f"Unknown shaper_type_y: {sy_code}")
        fx, fy, zx, zy, pa_k, pa_smooth = (float(x) for x in fields[11:17])
        e_align_code = int(fields[17])
        start_steps = tuple(int(x) for x in fields[19:23])
        end_steps = tuple(int(x) for x in fields[23:27])
        total_blocks, total_slots = int(fields[27]), int(fields[28])
        sha256 = fields[29]
        max_vel = tuple(float(x) for x in fields[30:34])
        max_accel = tuple(float(x) for x in fields[34:38])
        return cls(
            version_major=ver_maj,
            version_minor=ver_min,
            machine_model=model,
            steps_per_mm=steps_per_mm,  # type: ignore[arg-type]
            slot_us=slot_us,
            shaper_type_x=SHAPER_CODE_TO_NAME[ShaperTypeCode(sx_code)],
            shaper_type_y=SHAPER_CODE_TO_NAME[ShaperTypeCode(sy_code)],
            shaper_freq_x=fx,
            shaper_freq_y=fy,
            shaper_zeta_x=zx,
            shaper_zeta_y=zy,
            pa_k=pa_k,
            pa_smooth_time=pa_smooth,
            e_align_mode=E_ALIGN_CODE_TO_NAME[EAlignModeCode(e_align_code)],
            start_steps=start_steps,  # type: ignore[arg-type]
            end_steps=end_steps,      # type: ignore[arg-type]
            total_data_blocks=total_blocks,
            total_time_slots=total_slots,
            source_sha256=sha256,
            max_vel_mm_s=max_vel,     # type: ignore[arg-type]
            max_accel_mm_s2=max_accel,  # type: ignore[arg-type]
        )


@dataclass
class DecodedIst:
    """Result of reading and validating a complete .ist file."""

    header: IstHeader
    motion_deltas: np.ndarray            # shape (N_slots, 4), dtype int8, order (dX, dY, dE, dZ)
    events: List[Tuple[int, EventRecord]]  # (slot_index_before_which_event_fires, EventRecord)
    safe_pause_blocks: int
    total_blocks_read: int
    block_start_mismatch_count: int
    overflow_count: int

    @property
    def motion_deltas_xyze(self) -> np.ndarray:
        """Return motion deltas reordered to (dX, dY, dZ, dE)."""
        return self.motion_deltas[:, [0, 1, 3, 2]]


def pack_data_block(
    seq: int,
    flags: int,
    start_xyz_steps: Tuple[int, int, int],
    records_bytes: bytes,
    record_count: int,
) -> bytes:
    """Pack a single 512-byte Data Block with CRC-16-CCITT at bytes 6..7."""
    if not (1 <= record_count <= RECORDS_PER_BLOCK):
        raise ValueError(f"record_count must be 1..{RECORDS_PER_BLOCK}, got {record_count}")
    if len(records_bytes) != record_count * 4:
        raise ValueError("records_bytes length must equal record_count * 4")
    # Ensure int32 range
    sx, sy, sz = start_xyz_steps
    for name, val in (("X", sx), ("Y", sy), ("Z", sz)):
        if not (-(1 << 31) <= val <= (1 << 31) - 1):
            raise OverflowError(f"Block start {name} step overflows int32: {val}")
    pad_len = (RECORDS_PER_BLOCK - record_count) * 4
    hdr = DATA_HEADER_STRUCT.pack(DATA_MAGIC, seq, 0, flags, record_count, 0, sx, sy, sz)
    buf = bytearray(hdr)
    buf.extend(records_bytes)
    if pad_len:
        buf.extend(b"\x00" * pad_len)
    crc = crc16_ccitt(buf)
    struct.pack_into("<H", buf, 6, crc)
    return bytes(buf)


def write_ist_file(
    path: Union[str, Path],
    header: IstHeader,
    motion_deltas_dx_dy_de_dz: np.ndarray,
    events_by_slot: Optional[Sequence[Tuple[int, EventRecord]]] = None,
    safe_pause_slot_flags: Optional[np.ndarray] = None,
    min_records_for_safe_flush: int = 40,
) -> IstHeader:
    """Write a complete .ist v0.1 file from motion deltas (dX, dY, dE, dZ) and events.

    Events are placed before the motion record of their slot_index. An END_OF_STREAM event
    is appended after the final motion slot.
    """
    deltas = np.asarray(motion_deltas_dx_dy_de_dz, dtype=np.int64)
    if deltas.ndim != 2 or deltas.shape[1] != 4:
        raise ValueError(f"Expected (N, 4) deltas, got {deltas.shape}")
    if np.any(deltas < -127) or np.any(deltas > 127):
        max_abs = int(np.max(np.abs(deltas)))
        raise OverflowError(f"Motion delta overflows [-127, 127]: max |d|={max_abs}")
    deltas_i8 = deltas.astype(np.int8)
    n_slots = deltas_i8.shape[0]

    # Group events by slot index (clamped into [0, n_slots]).
    evt_map: dict[int, List[EventRecord]] = {}
    if events_by_slot:
        for slot_idx, evt in events_by_slot:
            idx = max(0, min(n_slots, int(slot_idx)))
            evt_map.setdefault(idx, []).append(evt)
    evt_map.setdefault(n_slots, []).append(EventRecord(EventCode.END_OF_STREAM, 0))

    # Track running absolute steps (X, Y, Z, E).
    cur_x, cur_y, cur_z, cur_e = (int(v) for v in header.start_steps)

    # Precompute expected end_steps.
    end_x = cur_x + int(deltas[:, 0].sum()) if n_slots else cur_x
    end_y = cur_y + int(deltas[:, 1].sum()) if n_slots else cur_y
    end_e = cur_e + int(deltas[:, 2].sum()) if n_slots else cur_e
    end_z = cur_z + int(deltas[:, 3].sum()) if n_slots else cur_z

    # Build packed blocks in streaming fashion using byte buffers.
    raw_deltas_bytes = deltas_i8.tobytes()

    blocks: List[bytes] = []
    rec_buf = bytearray()
    rec_count = 0
    blk_start_xyz = (cur_x, cur_y, cur_z)
    last_motion_slot_in_block = -1

    def flush_block(is_last: bool) -> None:
        nonlocal rec_buf, rec_count, blk_start_xyz
        if rec_count == 0:
            return
        flags = 0
        if is_last:
            flags |= FLAG_LAST_BLOCK | FLAG_SAFE_PAUSE_END
        elif safe_pause_slot_flags is not None and last_motion_slot_in_block >= 0:
            if bool(safe_pause_slot_flags[last_motion_slot_in_block]):
                flags |= FLAG_SAFE_PAUSE_END
        blocks.append(
            pack_data_block(
                seq=len(blocks),
                flags=flags,
                start_xyz_steps=blk_start_xyz,
                records_bytes=bytes(rec_buf),
                record_count=rec_count,
            )
        )
        rec_buf = bytearray()
        rec_count = 0
        blk_start_xyz = (cur_x, cur_y, cur_z)

    # Precompute sorted safe-pause slot indices so we can flush blocks cleanly on safe
    # boundaries without per-slot Python loops (keeping streaming fast for millions of slots).
    safe_idx: Optional[np.ndarray] = None
    safe_ptr = 0
    if safe_pause_slot_flags is not None and min_records_for_safe_flush > 0:
        safe_idx = np.flatnonzero(safe_pause_slot_flags)

    # Efficient interleaving: walk sorted event slots and slice contiguous motion spans.
    sorted_evt_slots = sorted(evt_map.keys())
    pos = 0
    for evt_slot in sorted_evt_slots:
        # Emit motion records [pos, evt_slot) in bulk chunks up to remaining block capacity.
        while pos < evt_slot:
            space = RECORDS_PER_BLOCK - rec_count
            if space == 0:
                flush_block(is_last=False)
                space = RECORDS_PER_BLOCK
            take = min(space, evt_slot - pos)
            flush_after_take = False
            if safe_idx is not None and safe_ptr < safe_idx.size:
                need = max(1, min_records_for_safe_flush - rec_count)
                min_s = pos + need - 1
                max_s = pos + take - 1
                if min_s <= max_s:
                    while safe_ptr < safe_idx.size and int(safe_idx[safe_ptr]) < min_s:
                        safe_ptr += 1
                    if safe_ptr < safe_idx.size and int(safe_idx[safe_ptr]) <= max_s:
                        target_s = int(safe_idx[safe_ptr])
                        take = target_s - pos + 1
                        flush_after_take = True
                        safe_ptr += 1
            byte_start = pos * 4
            byte_end = (pos + take) * 4
            rec_buf.extend(raw_deltas_bytes[byte_start:byte_end])
            chunk = deltas_i8[pos : pos + take]
            cur_x += int(chunk[:, 0].sum())
            cur_y += int(chunk[:, 1].sum())
            cur_e += int(chunk[:, 2].sum())
            cur_z += int(chunk[:, 3].sum())
            rec_count += take
            pos += take
            last_motion_slot_in_block = pos - 1
            if rec_count == RECORDS_PER_BLOCK or flush_after_take:
                flush_block(is_last=False)

        # Emit events at evt_slot.
        for evt in evt_map[evt_slot]:
            if rec_count == RECORDS_PER_BLOCK:
                flush_block(is_last=False)
            rec_buf.extend(evt.pack())
            rec_count += 1
            if rec_count == RECORDS_PER_BLOCK:
                flush_block(is_last=False)

    # Emit any remaining motion records (none normally since END_OF_STREAM is at n_slots).
    if rec_count > 0:
        flush_block(is_last=True)
    elif blocks:
        # Set LAST_BLOCK | SAFE_PAUSE_END on the actual final block and recompute its CRC.
        last = bytearray(blocks[-1])
        flags = struct.unpack_from("<H", last, 8)[0] | FLAG_LAST_BLOCK | FLAG_SAFE_PAUSE_END
        struct.pack_into("<H", last, 8, flags)
        struct.pack_into("<H", last, 6, 0)
        crc = crc16_ccitt(last)
        struct.pack_into("<H", last, 6, crc)
        blocks[-1] = bytes(last)

    final_header = IstHeader(
        version_major=VERSION_MAJOR,
        version_minor=VERSION_MINOR,
        machine_model=header.machine_model,
        steps_per_mm=header.steps_per_mm,
        slot_us=header.slot_us,
        shaper_type_x=header.shaper_type_x,
        shaper_type_y=header.shaper_type_y,
        shaper_freq_x=header.shaper_freq_x,
        shaper_freq_y=header.shaper_freq_y,
        shaper_zeta_x=header.shaper_zeta_x,
        shaper_zeta_y=header.shaper_zeta_y,
        pa_k=header.pa_k,
        pa_smooth_time=header.pa_smooth_time,
        e_align_mode=header.e_align_mode,
        start_steps=header.start_steps,
        end_steps=(end_x, end_y, end_z, end_e),
        total_data_blocks=len(blocks),
        total_time_slots=n_slots,
        source_sha256=header.source_sha256,
        max_vel_mm_s=header.max_vel_mm_s,
        max_accel_mm_s2=header.max_accel_mm_s2,
    )

    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("wb") as f:
        f.write(final_header.pack())
        for blk in blocks:
            f.write(blk)
    return final_header


def read_ist_file(
    path: Union[str, Path],
    expected_model: Optional[str] = None,
    expected_steps_per_mm: Optional[Tuple[float, float, float, float]] = None,
    expected_version: Optional[Tuple[int, int]] = (VERSION_MAJOR, VERSION_MINOR),
    verify_crc: bool = True,
) -> DecodedIst:
    """Independent reader and strict validator for .ist v0.1 files."""
    data = Path(path).read_bytes()
    if len(data) < SECTOR_SIZE:
        raise IstFormatError(f"File too small ({len(data)} bytes < {SECTOR_SIZE})")
    if len(data) % SECTOR_SIZE != 0:
        raise IstFormatError(f"File size {len(data)} is not a multiple of {SECTOR_SIZE}")

    header = IstHeader.unpack(data[:SECTOR_SIZE])
    if expected_version is not None and (header.version_major, header.version_minor) != expected_version:
        raise IstFormatError(
            f"Version mismatch: file={header.version_major}.{header.version_minor}, "
            f"expected={expected_version[0]}.{expected_version[1]}"
        )
    if expected_model is not None and header.machine_model != expected_model:
        raise IstFormatError(
            f"Machine model mismatch: file={header.machine_model!r}, expected={expected_model!r}"
        )
    if expected_steps_per_mm is not None:
        for axis, (a, b) in zip(("X", "Y", "Z", "E"), zip(header.steps_per_mm, expected_steps_per_mm)):
            if abs(a - b) > 1e-4:
                raise IstFormatError(
                    f"steps_per_mm mismatch on {axis}: file={a}, expected={b}"
                )

    num_data_blocks = (len(data) // SECTOR_SIZE) - 1
    if num_data_blocks != header.total_data_blocks:
        raise IstFormatError(
            f"Data block count mismatch: file has {num_data_blocks}, header claims {header.total_data_blocks}"
        )

    cur_x, cur_y, cur_z, cur_e = header.start_steps
    motion_chunks: List[np.ndarray] = []
    events: List[Tuple[int, EventRecord]] = []
    slot_cursor = 0
    safe_pause_blocks = 0
    block_start_mismatch = 0
    overflow_count = 0
    saw_end_event = False
    mv = memoryview(data)

    for expected_seq in range(num_data_blocks):
        off = (expected_seq + 1) * SECTOR_SIZE
        blk = mv[off : off + SECTOR_SIZE]
        magic, seq, stored_crc, flags, rec_count, reserved, sx, sy, sz = DATA_HEADER_STRUCT.unpack_from(blk, 0)
        if magic != DATA_MAGIC:
            raise IstFormatError(f"Block {expected_seq}: invalid magic {magic!r}")
        if seq != expected_seq:
            raise IstFormatError(f"Block sequence gap: expected {expected_seq}, got {seq}")
        if verify_crc:
            # Check CRC with bytes 6..7 zeroed without allocating full copy per record.
            blk_copy = bytearray(blk)
            blk_copy[6] = 0
            blk_copy[7] = 0
            calc_crc = crc16_ccitt(blk_copy)
            if stored_crc != calc_crc:
                raise IstFormatError(
                    f"Block {seq} CRC mismatch: stored=0x{stored_crc:04X}, computed=0x{calc_crc:04X}"
                )
        if reserved != 0:
            raise IstFormatError(f"Block {seq}: non-zero reserved byte {reserved}")
        if not (1 <= rec_count <= RECORDS_PER_BLOCK):
            raise IstFormatError(f"Block {seq}: invalid record_count {rec_count}")
        if (sx, sy, sz) != (cur_x, cur_y, cur_z):
            block_start_mismatch += 1
            raise IstFormatError(
                f"Block {seq} start position mismatch: header=({sx},{sy},{sz}) vs running=({cur_x},{cur_y},{cur_z})"
            )
        if flags & FLAG_SAFE_PAUSE_END:
            safe_pause_blocks += 1

        rec_bytes = blk[DATA_HEADER_SIZE : DATA_HEADER_SIZE + rec_count * 4]
        arr = np.frombuffer(rec_bytes, dtype=np.int8).reshape((rec_count, 4))
        is_evt = arr[:, 3] == EVENT_MARKER_DZ
        if not np.any(is_evt):
            bad = (arr < -127) | (arr > 127)
            if np.any(bad):
                overflow_count += int(np.sum(bad))
            motion_chunks.append(arr.copy())
            cur_x += int(arr[:, 0].astype(np.int64).sum())
            cur_y += int(arr[:, 1].astype(np.int64).sum())
            cur_e += int(arr[:, 2].astype(np.int64).sum())
            cur_z += int(arr[:, 3].astype(np.int64).sum())
            slot_cursor += rec_count
        else:
            for r_idx in range(rec_count):
                if is_evt[r_idx]:
                    evt = EventRecord.unpack(bytes(rec_bytes[r_idx * 4 : (r_idx + 1) * 4]))
                    events.append((slot_cursor, evt))
                    if evt.code == EventCode.END_OF_STREAM:
                        saw_end_event = True
                else:
                    row = arr[r_idx : r_idx + 1]
                    if np.any(row < -127) or np.any(row > 127):
                        overflow_count += 1
                    motion_chunks.append(row.copy())
                    cur_x += int(row[0, 0])
                    cur_y += int(row[0, 1])
                    cur_e += int(row[0, 2])
                    cur_z += int(row[0, 3])
                    slot_cursor += 1

        if expected_seq == num_data_blocks - 1 and not (flags & FLAG_LAST_BLOCK):
            raise IstFormatError(f"Final block {seq} missing FLAG_LAST_BLOCK")

    if motion_chunks:
        motion = np.vstack(motion_chunks)
    else:
        motion = np.zeros((0, 4), dtype=np.int8)

    if slot_cursor != header.total_time_slots:
        raise IstFormatError(
            f"Time slot count mismatch: decoded={slot_cursor}, header={header.total_time_slots}"
        )
    if (cur_x, cur_y, cur_z, cur_e) != header.end_steps:
        raise IstFormatError(
            f"End step mismatch: decoded={(cur_x, cur_y, cur_z, cur_e)}, header={header.end_steps}"
        )
    if not saw_end_event:
        raise IstFormatError("Missing END_OF_STREAM event record")

    return DecodedIst(
        header=header,
        motion_deltas=motion,
        events=events,
        safe_pause_blocks=safe_pause_blocks,
        total_blocks_read=num_data_blocks,
        block_start_mismatch_count=block_start_mismatch,
        overflow_count=overflow_count,
    )
