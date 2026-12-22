/*
 * is_playback.h - Offline Input Shaping .ist v0.1 timetable playback mode (M2 v4)
 *
 * Designed for Prusa i3 MK3S (ATmega2560 / Einsy RAMBo 1.0a) on top of
 * Prusa-Firmware f3e0dfd (v3.14.1).
 *
 * License: GNU General Public License v3 (GPL v3), matching Prusa-Firmware.
 */
#ifndef IS_PLAYBACK_H
#define IS_PLAYBACK_H

// Ensure IS_OFFLINE_PLAYBACK is enabled directly by the patch without relying on build scripts
#ifndef IS_OFFLINE_PLAYBACK
#define IS_OFFLINE_PLAYBACK 1
#endif

// Identifiable test firmware version string (displayed in LCD Support menu & M115)
#define IS_FW_VERSION_TAG "3.14.1-IST"
#ifdef FW_VERSION_FULL
#undef FW_VERSION_FULL
#define FW_VERSION_FULL IS_FW_VERSION_TAG
#endif

#include <stdint.h>
#include <stddef.h>

#ifdef __cplusplus
extern "C" {
#endif

// Format v0.1 constants (must match FORMAT_v0.1.md and mk3s_is/format_ist.py)
#define IST_SECTOR_SIZE        512
#define IST_DATA_HEADER_SIZE   24
#define IST_RECORDS_PER_BLOCK  122
#define IST_RING_BLOCKS        4      // 4 x 512 B = 2,048 B (3 overlaid on block_buffer + 1 static slot)

#define IST_VERSION_MAJOR      0
#define IST_VERSION_MINOR      1

#define IST_FLAG_SAFE_PAUSE_END 0x0001
#define IST_FLAG_LAST_BLOCK     0x0002
#define IST_EVENT_MARKER_DZ     ((int8_t)-128)

// Event codes (dZ == -128)
enum IstEventCode : uint8_t {
    IST_EVT_SET_HOTEND_TEMP  = 0x01,
    IST_EVT_SET_BED_TEMP     = 0x02,
    IST_EVT_SET_FAN_SPEED    = 0x03,
    IST_EVT_PROGRESS_PCT     = 0x04,
    IST_EVT_PROGRESS_REM_MIN = 0x05,
    IST_EVT_DWELL_MS         = 0x06,
    IST_EVT_END_OF_STREAM    = 0xFF,
};

enum IstError : uint8_t {
    IST_OK = 0,
    IST_ERR_NOT_HOMED,
    IST_ERR_OPEN_FAIL,
    IST_ERR_BAD_HEADER,
    IST_ERR_BAD_CRC,
    IST_ERR_BAD_SEQ,
    IST_ERR_BAD_POS,
    IST_ERR_OUT_OF_BOUNDS,
    IST_ERR_THERMAL,
    IST_ERR_READ_FAIL,
    IST_ERR_ABORTED,
    IST_ERR_POWER_LOSS,
};

// Packed little-endian format v0.1 data block (512 bytes)
typedef struct __attribute__((packed)) {
    char     magic[2];        // "DB"
    uint32_t seq;             // 0..total_data_blocks-1
    uint16_t crc16;           // CRC-16-CCITT (init 0xFFFF, poly 0x1021) with this field zeroed
    uint16_t flags;           // IST_FLAG_*
    uint8_t  record_count;    // 1..122
    uint8_t  reserved;        // 0
    int32_t  start_x;         // absolute X steps at block start
    int32_t  start_y;         // absolute Y steps at block start
    int32_t  start_z;         // absolute Z steps at block start
    int8_t   records[IST_RECORDS_PER_BLOCK][4]; // (dX, dY, dE, dZ)
} IstDataBlock;

// Packed little-endian format v0.1 header prefix (first 176 bytes of Block 0)
typedef struct __attribute__((packed)) {
    char     magic[4];            // "MKIS"
    uint16_t version_major;       // 0
    uint16_t version_minor;       // 1
    char     machine_model[16];   // NUL-padded ASCII, e.g. "MK3S"
    float    steps_per_mm[4];     // X, Y, Z, E
    uint16_t slot_us;             // 1000
    uint8_t  shaper_type_x;
    uint8_t  shaper_type_y;
    float    shaper_freq_x;
    float    shaper_freq_y;
    float    shaper_zeta_x;
    float    shaper_zeta_y;
    float    pa_k;
    float    pa_smooth_time;
    uint8_t  e_align_mode;
    uint8_t  reserved0[3];
    int32_t  start_steps[4];      // X, Y, Z, E
    int32_t  end_steps[4];        // X, Y, Z, E
    uint32_t total_data_blocks;
    uint32_t total_time_slots;
    uint8_t  source_sha256[32];
    float    max_vel_mm_s[4];
    float    max_accel_mm_s2[4];
} IstHeaderPrefix;

extern volatile uint8_t is_playback_active;

// Fast Timer1 ISR handler (called from ISR(TIMER1_COMPA_vect) when is_playback_active != 0)
void is_playback_isr_step(void);

// CRC-16-CCITT (poly 0x1021, init 0xFFFF) matching Python binascii.crc_hqx(..., 0xFFFF)
uint16_t is_crc16_ccitt(const uint8_t *buf, uint16_t len, uint16_t zero_off);

// Control hooks called from LCD menu callbacks during playback
void is_playback_request_pause(void);
void is_playback_request_resume(void);
void is_playback_request_stop(void);
uint8_t is_playback_is_paused(void);

// Blocking entry point invoked by M980 <filename>
IstError is_playback_run(const char *filename);

#ifdef __cplusplus
}
#endif

#endif // IS_PLAYBACK_H
