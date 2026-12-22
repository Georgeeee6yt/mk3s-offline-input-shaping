"""Tests for .ist v0.1 binary format encoding, CRC-16, events, and corruption detection."""

from pathlib import Path
import hashlib
import struct

import numpy as np
import pytest

from mk3s_is.format_ist import (
    DATA_HEADER_SIZE,
    FLAG_LAST_BLOCK,
    FLAG_SAFE_PAUSE_END,
    HEADER_STRUCT,
    RECORDS_PER_BLOCK,
    SECTOR_SIZE,
    EventCode,
    EventRecord,
    IstFormatError,
    IstHeader,
    crc16_ccitt,
    crc16_ccitt_reference,
    read_ist_file,
    write_ist_file,
)


def _sample_header(start_steps=(1000, 2000, 84000, 0)) -> IstHeader:
    return IstHeader(
        machine_model="MK3S",
        steps_per_mm=(100.0, 100.0, 400.0, 280.0),
        slot_us=1000,
        shaper_type_x="zv",
        shaper_type_y="zv",
        shaper_freq_x=40.0,
        shaper_freq_y=42.0,
        shaper_zeta_x=0.1,
        shaper_zeta_y=0.1,
        pa_k=0.04,
        pa_smooth_time=0.02,
        e_align_mode="centroid",
        start_steps=start_steps,
        end_steps=start_steps,
        total_data_blocks=0,
        total_time_slots=0,
        source_sha256=hashlib.sha256(b"test").digest(),
        max_vel_mm_s=(200.0, 200.0, 12.0, 120.0),
        max_accel_mm_s2=(1800.0, 1200.0, 200.0, 5000.0),
    )


def test_crc16_matches_bitwise_reference():
    vectors = [b"", b"123456789", bytes(range(256)), b"MKIS" + b"\x00" * 506]
    for v in vectors:
        assert crc16_ccitt(v) == crc16_ccitt_reference(v)
    # Standard CRC-16/CCITT-FALSE check value for "123456789" is 0x29B1
    assert crc16_ccitt(b"123456789") == 0x29B1


def test_roundtrip_int32_coords_and_events(tmp_path: Path):
    # Z=84000 and X=51000 both exceed int16 (±32767), verifying v0.1 int32 block headers.
    deltas = np.zeros((250, 4), dtype=np.int64)
    deltas[:100, 0] = 5    # dX
    deltas[50:150, 1] = -3 # dY
    deltas[:200, 2] = 2    # dE
    deltas[200:250, 3] = 4 # dZ
    events = [
        (0, EventRecord(EventCode.SET_HOTEND_TEMP, 2100)),
        (121, EventRecord(EventCode.SET_FAN_SPEED, 128)),
        (122, EventRecord(EventCode.PROGRESS_PCT, 50)),
        (249, EventRecord(EventCode.SET_BED_TEMP, 600)),
    ]
    safe = np.zeros(250, dtype=bool)
    safe[249] = True

    out = tmp_path / "test.ist"
    hdr = _sample_header(start_steps=(51000, 40000, 84000, -100))
    written = write_ist_file(out, hdr, deltas, events_by_slot=events, safe_pause_slot_flags=safe)
    assert out.stat().st_size == (1 + written.total_data_blocks) * SECTOR_SIZE
    assert RECORDS_PER_BLOCK == 122
    assert DATA_HEADER_SIZE == 24

    dec = read_ist_file(out, expected_model="MK3S", expected_steps_per_mm=(100.0, 100.0, 400.0, 280.0))
    assert np.array_equal(dec.motion_deltas.astype(np.int64), deltas)
    assert dec.overflow_count == 0
    assert dec.block_start_mismatch_count == 0
    assert dec.header.end_steps == (51500, 39700, 84200, 300)
    # 4 user events + END_OF_STREAM
    assert len(dec.events) == 5
    assert dec.events[-1][1].code == EventCode.END_OF_STREAM
    assert dec.events[0] == (0, EventRecord(EventCode.SET_HOTEND_TEMP, 2100))
    assert dec.events[1] == (121, EventRecord(EventCode.SET_FAN_SPEED, 128))


def test_writer_rejects_delta_overflow(tmp_path: Path):
    deltas = np.zeros((5, 4), dtype=np.int64)
    deltas[2, 3] = -128  # reserved event marker
    with pytest.raises(OverflowError):
        write_ist_file(tmp_path / "ovf.ist", _sample_header(), deltas)

    deltas[2, 3] = 0
    deltas[1, 0] = 128
    with pytest.raises(OverflowError):
        write_ist_file(tmp_path / "ovf2.ist", _sample_header(), deltas)


def test_reader_detects_corruption_and_mismatches(tmp_path: Path):
    deltas = np.ones((130, 4), dtype=np.int64)
    out = tmp_path / "good.ist"
    write_ist_file(out, _sample_header(), deltas)
    raw = bytearray(out.read_bytes())

    # 1. Machine model mismatch
    with pytest.raises(IstFormatError, match="Machine model mismatch"):
        read_ist_file(out, expected_model="MK4")

    # 2. steps_per_mm mismatch
    with pytest.raises(IstFormatError, match="steps_per_mm mismatch"):
        read_ist_file(out, expected_steps_per_mm=(200.0, 100.0, 400.0, 280.0))

    # 3. Version mismatch
    with pytest.raises(IstFormatError, match="Version mismatch"):
        read_ist_file(out, expected_version=(9, 9))

    # 4. Data block CRC corruption
    corrupt_crc = bytearray(raw)
    corrupt_crc[SECTOR_SIZE + 30] ^= 0x01
    p_crc = tmp_path / "bad_crc.ist"
    p_crc.write_bytes(corrupt_crc)
    with pytest.raises(IstFormatError, match="CRC mismatch"):
        read_ist_file(p_crc)

    # 5. Sequence gap (with recomputed CRC)
    corrupt_seq = bytearray(raw)
    struct.pack_into("<I", corrupt_seq, 2 * SECTOR_SIZE + 2, 99)
    struct.pack_into("<H", corrupt_seq, 2 * SECTOR_SIZE + 6, 0)
    c = crc16_ccitt(corrupt_seq[2 * SECTOR_SIZE : 3 * SECTOR_SIZE])
    struct.pack_into("<H", corrupt_seq, 2 * SECTOR_SIZE + 6, c)
    p_seq = tmp_path / "bad_seq.ist"
    p_seq.write_bytes(corrupt_seq)
    with pytest.raises(IstFormatError, match="sequence gap"):
        read_ist_file(p_seq)

    # 6. Truncation
    p_trunc = tmp_path / "trunc.ist"
    p_trunc.write_bytes(raw[:-10])
    with pytest.raises(IstFormatError, match="not a multiple of 512"):
        read_ist_file(p_trunc)
