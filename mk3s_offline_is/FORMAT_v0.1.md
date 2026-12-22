# MK3S Offline Input Shaping Timetable Format — v0.1

This document specifies the little-endian, 512-byte SD-sector-aligned binary timetable format (`.ist`) for offline Input Shaping playback on a stock Prusa i3 MK3S (ATmega2560 / Einsy RAMBo).

## Changes from Draft v0
- **Block start coordinates widened to `int32` for X, Y, and Z** (approved by project owner for v0.1).
  - Rationale: Original `int16` X/Y (`±32,767`) overflows if steps/mm is raised (e.g., 200 steps/mm × 255 mm = 51,000 steps) and cannot hold Z (`400 steps/mm × 210 mm = 84,000 steps`). Adding `int32` X, Y, Z enables overflow-free range checks and cross-block sync verification across all three linear axes.
  - Overhead calculation:
    - Draft v0: 16-byte block header → 124 records/block (124 ms/block at 1 ms slot). 1 hour = `3,600,000 / 124 = 29,032.3` blocks = **14.86 MB** (decimal) = **4,129 B/s**.
    - Format v0.1: 24-byte block header → **122 records/block** (122 ms/block at 1 ms slot). 1 hour = `3,600,000 / 122 = 29,508.2` blocks = **15.11 MB** (decimal) = **4,197 B/s**.
    - Net size increase: **+1.64%** (events add negligible overhead).
- Defined explicit Header Block (Block 0) byte layout, CRC-16-CCITT parameters, and event record encodings.
- Defined `SAFE_PAUSE_END` (`0x0001`) and `LAST_BLOCK` (`0x0002`) flags.
- Added `record_count` (`1..122`) so final partial blocks and event-containing blocks are unambiguous.

## File Structure
- Little-endian byte order throughout.
- Total file size is an exact multiple of 512 bytes: `(1 + total_data_blocks) × 512`.
- Block 0 is the Header Block; Blocks `1 .. N` are Data Blocks with sequential `seq = 0 .. N-1`.
- Recommended filename extension: `.ist` (does not start with `G`, so stock Prusa-Firmware `CardReader` at `Firmware/cardreader.cpp:L124` hides it from the SD menu). Use 8.3 filenames (`SdFatConfig.h:L117`).
- CRC algorithm: **CRC-16-CCITT** (poly `0x1021`, init `0xFFFF`, no reflection, no final XOR; matches Python `binascii.crc_hqx(data, 0xFFFF)`).

## Header Block (Block 0, 512 bytes)
| Offset | Size | Type | Field | Description |
|---:|---:|---|---|---|
| 0 | 4 | `char[4]` | `magic` | ASCII `"MKIS"` |
| 4 | 2 | `uint16` | `version_major` | `0` |
| 6 | 2 | `uint16` | `version_minor` | `1` |
| 8 | 16 | `char[16]` | `machine_model` | NUL-padded ASCII (e.g. `"MK3S"`) |
| 24 | 16 | `float32[4]` | `steps_per_mm` | `(X, Y, Z, E)` |
| 40 | 2 | `uint16` | `slot_us` | Slot period in µs (`1000` default; `500` for ablation) |
| 42 | 1 | `uint8` | `shaper_type_x` | `0=NONE, 1=ZV, 2=MZV, 3=EI` |
| 43 | 1 | `uint8` | `shaper_type_y` | `0=NONE, 1=ZV, 2=MZV, 3=EI` |
| 44 | 4 | `float32` | `shaper_freq_x` | Hz |
| 48 | 4 | `float32` | `shaper_freq_y` | Hz |
| 52 | 4 | `float32` | `shaper_zeta_x` | Damping ratio |
| 56 | 4 | `float32` | `shaper_zeta_y` | Damping ratio |
| 60 | 4 | `float32` | `pa_k` | Pressure advance `K` (s, initial/primary value) |
| 64 | 4 | `float32` | `pa_smooth_time` | Unified PA Hann smoothing window (s) |
| 68 | 1 | `uint8` | `e_align_mode` | `0=centroid, 1=none, 2=same_shaper` |
| 69 | 3 | `uint8[3]` | `reserved0` | Zeroes |
| 72 | 16 | `int32[4]` | `start_steps` | `(X, Y, Z, E)` start position in steps |
| 88 | 16 | `int32[4]` | `end_steps` | `(X, Y, Z, E)` expected end position in steps |
| 104 | 4 | `uint32` | `total_data_blocks` | Number of Data Blocks (`N`) |
| 108 | 4 | `uint32` | `total_time_slots` | Number of motion time slots (excludes zero-time events) |
| 112 | 32 | `uint8[32]` | `source_sha256` | SHA-256 digest of source G-code bytes |
| 144 | 16 | `float32[4]` | `max_vel_mm_s` | Configured peak `(X, Y, Z, E)` velocity limit (mm/s) |
| 160 | 16 | `float32[4]` | `max_accel_mm_s2` | Configured peak `(X, Y, Z, E)` accel limit (mm/s²) |
| 176 | 334 | `uint8[334]` | `reserved1` | Zeroes |
| 510 | 2 | `uint16` | `crc16` | CRC-16-CCITT over bytes `0..511` with `510..511` set to `0` |

## Data Block (Blocks 1..N, 512 bytes)
| Offset | Size | Type | Field | Description |
|---:|---:|---|---|---|
| 0 | 2 | `char[2]` | `magic` | ASCII `"DB"` |
| 2 | 4 | `uint32` | `seq` | Zero-based sequence number (`0 .. N-1`) |
| 6 | 2 | `uint16` | `crc16` | CRC-16-CCITT over bytes `0..511` with `6..7` set to `0` |
| 8 | 2 | `uint16` | `flags` | Bit 0 (`0x0001`): `SAFE_PAUSE_END`; Bit 1 (`0x0002`): `LAST_BLOCK` |
| 10 | 1 | `uint8` | `record_count` | Valid records in this block (`1..122`) |
| 11 | 1 | `uint8` | `reserved` | `0` |
| 12 | 4 | `int32` | `start_x_steps` | Absolute X step count at block start |
| 16 | 4 | `int32` | `start_y_steps` | Absolute Y step count at block start |
| 20 | 4 | `int32` | `start_z_steps` | Absolute Z step count at block start |
| 24 | 488 | `byte[122][4]` | `records` | Up to 122 records, unused trailing slots zero-filled |

## Record Format (4 bytes)
- **Motion record** (`byte[3]` interpreted as `int8` != `-128`):
  - `(dX, dY, dE, dZ)` as signed `int8` (`-127..127` for `dZ`, `-127..127` enforced for all axes in M1).
  - Consumes 1 time slot (`slot_us` µs).
- **Event record** (`byte[3]` == `0x80`, i.e., `int8(-128)`):
  - Zero time duration (does not consume a time slot).
  - `byte[0]`: `event_code` (`uint8`)
  - `byte[1..2]`: `param16 = p0 | (p1 << 8)` (`uint16` little-endian)

| Code | Name | `param16` Encoding |
|---:|---|---|
| `0x01` | `SET_HOTEND_TEMP` | Tenths of °C (`uint16`, e.g., 210.0°C = `2100`) |
| `0x02` | `SET_BED_TEMP` | Tenths of °C (`uint16`, e.g., 65.0°C = `650`) |
| `0x03` | `SET_FAN_SPEED` | `p0 = 0..255`, `p1 = 0` |
| `0x04` | `PROGRESS_PCT` | `p0 = 0..100`, `p1 = 0` |
| `0x05` | `PROGRESS_REM_MIN` | Remaining minutes (`uint16`) |
| `0x06` | `DWELL_MS` | Dwell duration in ms (`uint16`) |
| `0xFF` | `END_OF_STREAM` | `0` |

## Firmware Integration Note (Future M2+)
- Recommended custom M-code: `M980 <FILE.IST>` (unoccupied in Prusa-Firmware `f3e0dfd` `Firmware/Marlin_main.cpp`).
- `block_buffer` on MK3S holds `16 × 110 = 1,760` bytes (`Firmware/planner.h:L67-L123`, `Configuration_adv.h:L313`), which fits 3 blocks (1,536 bytes) cleanly; 4 blocks (2,048 bytes) requires 288 B extra RAM outside `block_buffer`.
