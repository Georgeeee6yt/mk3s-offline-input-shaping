/*
 * is_playback.cpp - Offline Input Shaping .ist v0.1 playback engine (M2 v4)
 *
 * Implements all M2 Round-3 review fixes on Prusa-Firmware f3e0dfd (v3.14.1, ATmega2560):
 * - Overlays 3 x 512 B sectors (1,536 B) onto planner's block_buffer (1,760 B) + 1 static slot (488 ms)
 * - Fast 8-bit Bresenham Timer1 ISR with PROGMEM timing LUT and step_loops=2 (>20 kHz)
 * - 200 ms velocity-linear decel/accel ramp (Q8 PROGMEM LUT, zero ISR division, OCR1A overflow clamp)
 * - Pause waits up to 3,000 ms for a SAFE_PAUSE_END boundary before falling back to 200 ms decel;
 *   Stop never waits and decelerates immediately
 * - 100% ISR-driven park/unpark trapezoidal accel/decel (immune to 40 ms LCD blocking; zero ISR division)
 * - Immediate controlled decel on Stop during park/unpark (~110 ms) with exact step accounting
 * - Preserves Pause requested during Unpark (smoothly aborts unpark and re-parks cleanly)
 * - Exact stock Prusa-Firmware API signatures (degTargetHotend(0), etc.)
 * - Relative user temperature offsets (delta) and fan speed scaling relative to file base value
 * - Timed controlled 200 ms deceleration on SD/CRC/seq/pos/bounds/thermal aborts
 * - Calibrated start-position check & live skew/bed tracking using world2machine() + mbl.get_z()
 * - Per-record XYZ bounds validation, lossless event queue, exact stop-position accounting
 *
 * License: GNU General Public License v3 (GPL v3), matching Prusa-Firmware.
 */
#include "is_playback.h"

#ifdef IS_OFFLINE_PLAYBACK

#include <avr/io.h>
#include <avr/pgmspace.h>
#include <avr/wdt.h>
#include <math.h>
#include <string.h>
#include <util/atomic.h>
#include <util/crc16.h>

#ifndef IS_BENCH_STANDALONE
#include "Configuration.h"
#include "Marlin.h"
#include "cardreader.h"
#include "planner.h"
#include "stepper.h"
#include "temperature.h"
#include "lcd.h"
#include "ultralcd.h"
#include "fastio.h"
#ifdef MESH_BED_LEVELING
#include "mesh_bed_leveling.h"
#include "mesh_bed_calibration.h"
#endif
#ifdef TMC2130
#include "tmc2130.h"
#endif
#ifdef UVLO_SUPPORT
#include "power_panic.h"
#endif
#else
// Standalone simavr / PC benchmark mode compiles the exact same ISR and CRC logic.
#include "is_bench_stubs.h"
#endif

// Compile-time checks for format v0.1 exact layout
static_assert(sizeof(IstDataBlock) == IST_SECTOR_SIZE, "IstDataBlock must be 512 bytes");
static_assert(sizeof(IstHeaderPrefix) == 176, "IstHeaderPrefix must be 176 bytes");
#ifndef IS_BENCH_STANDALONE
static_assert(sizeof(block_buffer) >= (3 * IST_SECTOR_SIZE),
              "block_buffer must fit 3 x 512B sectors");
// 4th ring sector (+512 B SRAM) extends playback buffer from 366 ms to 488 ms
static IstDataBlock is_ring_slot3;
#endif

// Pause retract & park parameters (safe MK3S defaults; overrideable at compile time)
#ifndef IS_PAUSE_RETRACT_MM
#define IS_PAUSE_RETRACT_MM 2.0f
#endif
#ifndef IS_PAUSE_LIFT_Z_MM
#define IS_PAUSE_LIFT_Z_MM  10.0f
#endif
#ifndef IS_PAUSE_PARK_X_MM
#define IS_PAUSE_PARK_X_MM  10.0f
#endif
#ifndef IS_PAUSE_PARK_Y_MM
#define IS_PAUSE_PARK_Y_MM  200.0f
#endif

// Wait up to 3,000 ms for a SAFE_PAUSE_END block on Pause before falling back to 200 ms decel
#ifndef IST_PAUSE_SAFE_WAIT_MS
#define IST_PAUSE_SAFE_WAIT_MS 3000UL
#endif

// ISR-driven park/unpark ramp length (256 steps = 2.56 mm on X/Y, 0.64 mm on Z, 0.91 mm on E)
#define IST_PARK_RAMP_STEPS 256UL

#ifdef HEATER_0_MAXTEMP
#define IS_HOTEND_SAFE_MAX ((float)(HEATER_0_MAXTEMP - 15))
#else
#define IS_HOTEND_SAFE_MAX 290.0f
#endif

#ifdef BED_MAXTEMP
#define IS_BED_SAFE_MAX    ((float)(BED_MAXTEMP - 15))
#else
#define IS_BED_SAFE_MAX    110.0f
#endif

// Step pin edge macro matching Firmware/stepper.cpp:L73-L92
#ifdef TMC2130_DEDGE_STEPPING
#define IS_STEP_HI(pin, inv) TOGGLE(pin)
#define IS_STEP_LO(pin, inv)
#else
#define IS_STEP_HI(pin, inv) WRITE_NC(pin, !(inv))
#define IS_STEP_LO(pin, inv) WRITE_NC(pin, (inv))
#endif

// PROGMEM timing LUT for 1 ms slot (2,000 Timer1 ticks @ 16 MHz / prescaler 8).
// For M <= 20: step_loops = 1, n_isrs = M.
// For 21 <= M <= 40: step_loops = 2, n_isrs = (M + 1) >> 1 (max ISR rate = 20 kHz).
typedef struct {
    uint16_t ticks;   // floor(2000 / n_isrs)
    uint8_t  rem;     // 2000 % n_isrs (spread +1 tick across first rem ISRs)
    uint8_t  n_isrs;  // number of ISRs in this 1 ms slot
} IstSlotTiming;

static const IstSlotTiming kSlotTimingLut[41] PROGMEM = {
    { 2000,  0,  1 }, // 0 (idle slot = 1 ms)
    { 2000,  0,  1 }, // 1
    { 1000,  0,  2 }, // 2
    {  666,  2,  3 }, // 3
    {  500,  0,  4 }, // 4
    {  400,  0,  5 }, // 5
    {  333,  2,  6 }, // 6
    {  285,  5,  7 }, // 7
    {  250,  0,  8 }, // 8
    {  222,  2,  9 }, // 9
    {  200,  0, 10 }, // 10
    {  181,  9, 11 }, // 11
    {  166,  8, 12 }, // 12
    {  153, 11, 13 }, // 13
    {  142, 12, 14 }, // 14
    {  133,  5, 15 }, // 15
    {  125,  0, 16 }, // 16
    {  117, 11, 17 }, // 17
    {  111,  2, 18 }, // 18
    {  105,  5, 19 }, // 19
    {  100,  0, 20 }, // 20
    // M = 21..40: step_loops = 2 => n_isrs = (M + 1) >> 1 (11..20 ISRs/ms, <= 20 kHz)
    {  181,  9, 11 }, // 21 (n=11)
    {  181,  9, 11 }, // 22 (n=11)
    {  166,  8, 12 }, // 23 (n=12)
    {  166,  8, 12 }, // 24 (n=12)
    {  153, 11, 13 }, // 25 (n=13)
    {  153, 11, 13 }, // 26 (n=13)
    {  142, 12, 14 }, // 27 (n=14)
    {  142, 12, 14 }, // 28 (n=14)
    {  133,  5, 15 }, // 29 (n=15)
    {  133,  5, 15 }, // 30 (n=15)
    {  125,  0, 16 }, // 31 (n=16)
    {  125,  0, 16 }, // 32 (n=16)
    {  117, 11, 17 }, // 33 (n=17)
    {  117, 11, 17 }, // 34 (n=17)
    {  111,  2, 18 }, // 35 (n=18)
    {  111,  2, 18 }, // 36 (n=18)
    {  105,  5, 19 }, // 37 (n=19)
    {  105,  5, 19 }, // 38 (n=19)
    {  100,  0, 20 }, // 39 (n=20)
    {  100,  0, 20 }, // 40 (n=20)
};

// 200 ms velocity-linear ramp LUT: 40 steps x 5 ms = 200 ms.
// Entry k gives Q8 period multiplier round(256 * 40 / (40 - k)) so speed
// v(k) = v0 * (40 - k) / 40 drops linearly by 2.5% per 5 ms down to 2.5% before stop.
#define IST_RAMP_STEPS    40U
#define IST_RAMP_TICK_MS  5UL
#define IST_SCALE_Q8_ONE  256U

static const uint16_t kVelRampScaleQ8[IST_RAMP_STEPS] PROGMEM = {
      256,   263,   269,   277,   284,   293,   301,   310,
      320,   330,   341,   353,   366,   379,   394,   410,
      427,   445,   465,   488,   512,   539,   569,   602,
      640,   683,   731,   788,   853,   931,  1024,  1138,
     1280,  1463,  1707,  2048,  2560,  3413,  5120, 10240
};

// Event ring (ISR -> main loop); 16 slots (15 usable) with ISR backpressure to prevent drops
#define IST_EVT_QUEUE_SIZE 16 // power of 2
typedef struct {
    uint8_t  code;
    uint16_t param16;
} IstQueuedEvent;

// Compact runtime playback state
volatile uint8_t is_playback_active = 0;

typedef struct {
    IstDataBlock *ring;          // points to block_buffer (slots 0..2; slot 3 is is_ring_slot3)
    volatile uint8_t rd_blk;     // 0..3
    volatile uint8_t wr_blk;     // 0..3
    volatile uint8_t blk_count;  // 0..4 queued blocks
    uint8_t rec_idx;             // 0..record_count within current block

    // 8-bit Bresenham state for active 1 ms record
    uint8_t abs_d[4];            // X, Y, Z, E absolute steps in this slot
    uint8_t acc[4];              // Bresenham accumulators (max < 2*M <= 254)
    uint8_t major_m;             // max(abs_d[0..3])
    uint8_t steps_left;          // remaining sub-steps in this slot
    uint8_t step_loops;          // 1 (M<=20), 2 (21..40), 4 (>40)
    uint16_t slot_ticks;         // Timer1 ticks per ISR call
    uint8_t slot_rem;            // remainder ticks spread across first rem ISRs
    uint8_t last_dir_mask;       // cached DIR pin sign bits (bit0=X,1=Y,2=Z,3=E)

    // In-flight slot deltas (committed to pos_steps only upon slot completion)
    uint8_t slot_active;
    int8_t  cur_d[4];            // file (dx, dy, dz, de) for active slot
    int8_t  cur_w2m_dx;          // world2machine skew delta folded into active slot X
    int8_t  cur_w2m_dy;          // world2machine skew delta folded into active slot Y
    int8_t  cur_mbl_dz;          // MBL delta folded into active slot Z
    int8_t  cur_live_dz;         // Live Z babystep delta folded into active slot Z
    int8_t  cur_dx_eff;          // signed effective physical X steps for active slot
    int8_t  cur_dy_eff;          // signed effective physical Y steps for active slot
    int8_t  cur_dz_eff;          // signed effective physical Z steps for active slot

    // Clock scaling (Q8: 256 = 1.0x nominal, 10240 = 40.0x slower = 2.5% speed)
    volatile uint16_t rate_scale_q8;
    volatile uint8_t req_pause;
    volatile uint8_t paused;
    volatile uint8_t req_resume;
    volatile uint8_t req_stop;
    volatile uint8_t aborted;    // set when ISR stops early on req_stop at SAFE_PAUSE_END
    volatile uint8_t done;

    // 100% ISR-driven pause retract/park micro-stepper (inactive during normal 40 kHz playback)
    volatile uint8_t  park_active;
    uint8_t           park_axis;
    uint8_t           park_abort_on_pause;
    volatile uint32_t park_steps_done;
    volatile uint32_t park_steps_left;
    uint16_t          park_cruise_ticks;
    uint16_t          park_start_ticks;
    uint8_t           parked;
    int32_t           park_delta[4]; // cumulative physical steps displaced during pause park (X,Y,Z,E)

    // Running ideal world file position in steps (committed when each 1 ms slot finishes)
    int32_t pos_steps[4];        // X, Y, Z, E

    // Calibrated world2machine XY offset & MBL Z offset tracking (seeded to start values so never doubled)
    volatile int16_t w2m_x_target;
    int16_t w2m_x_applied;
    volatile int16_t w2m_y_target;
    int16_t w2m_y_applied;
    volatile int16_t mbl_z_target;
    int16_t mbl_z_applied;
    int16_t live_z_applied;

    // User Tune relative overrides: temperature delta (deg C) and fan speed ratio vs file base (Q8)
    float    last_hotend_applied;
    float    hotend_user_offset;
    float    last_bed_applied;
    float    bed_user_offset;
    uint8_t  last_fan_base;      // original non-zero fan target from .ist file
    uint8_t  last_fan_applied;   // actual fanSpeed last written
    uint16_t fan_scale_q8;

    // Event ring (ISR producer, main loop consumer)
    IstQueuedEvent evt_q[IST_EVT_QUEUE_SIZE];
    volatile uint8_t evt_head;
    volatile uint8_t evt_tail;
} IstState;

IstState is_state;

static inline IstDataBlock *is_ring_block(uint8_t idx) {
#ifndef IS_BENCH_STANDALONE
    return (idx == 3) ? &is_ring_slot3 : &is_state.ring[idx];
#else
    return &is_state.ring[idx];
#endif
}

static inline void is_set_ramp_idx(uint8_t idx) {
    if (idx >= IST_RAMP_STEPS) idx = (uint8_t)(IST_RAMP_STEPS - 1);
    uint16_t s = pgm_read_word(&kVelRampScaleQ8[idx]);
    ATOMIC_BLOCK(ATOMIC_RESTORESTATE) {
        is_state.rate_scale_q8 = s;
    }
}

void is_playback_request_pause(void) {
    ATOMIC_BLOCK(ATOMIC_RESTORESTATE) {
        if (!is_state.req_stop) {
            is_state.req_pause = 1;
            is_state.req_resume = 0;
        }
    }
}

void is_playback_request_resume(void) {
    ATOMIC_BLOCK(ATOMIC_RESTORESTATE) {
#ifdef IS_BENCH_STANDALONE
        is_state.req_pause = 0;
        is_state.paused = 0;
        is_state.req_resume = 0;
#else
        is_state.req_pause = 0;
        if (is_state.paused) {
            // Defer clearing paused until main loop unparks (Y -> X -> Z -> prime E)
            is_state.req_resume = 1;
        }
#endif
    }
}

void is_playback_request_stop(void) {
    ATOMIC_BLOCK(ATOMIC_RESTORESTATE) {
        is_state.req_stop = 1;
        is_state.req_pause = 0;
        is_state.req_resume = 0;
    }
}

uint8_t is_playback_is_paused(void) {
    return is_state.paused;
}

uint16_t is_crc16_ccitt(const uint8_t *buf, uint16_t len, uint16_t zero_off) {
    uint16_t crc = 0xFFFF;
    for (uint16_t i = 0; i < len; ++i) {
        uint8_t b = (i == zero_off || i == (uint16_t)(zero_off + 1)) ? 0 : buf[i];
        crc = _crc_xmodem_update(crc, b);
    }
    return crc;
}

static inline bool is_push_event(uint8_t code, uint16_t param16) {
    uint8_t next = (uint8_t)((is_state.evt_head + 1) & (IST_EVT_QUEUE_SIZE - 1));
    if (next == is_state.evt_tail) {
        return false;
    }
    is_state.evt_q[is_state.evt_head].code = code;
    is_state.evt_q[is_state.evt_head].param16 = param16;
    is_state.evt_head = next;
    return true;
}

static inline void is_commit_completed_slot(void) {
    if (!is_state.slot_active) return;
    is_state.pos_steps[0] += is_state.cur_d[0];
    is_state.pos_steps[1] += is_state.cur_d[1];
    is_state.pos_steps[2] += is_state.cur_d[2];
    is_state.pos_steps[3] += is_state.cur_d[3];
    is_state.w2m_x_applied += is_state.cur_w2m_dx;
    is_state.w2m_y_applied += is_state.cur_w2m_dy;
    is_state.mbl_z_applied += is_state.cur_mbl_dz;
    is_state.live_z_applied += is_state.cur_live_dz;
    is_state.slot_active = 0;
}

static inline void is_emit_axis_step(uint8_t axis) {
    switch (axis) {
        case 0: IS_STEP_HI(X_STEP_PIN, 0); IS_STEP_LO(X_STEP_PIN, 0); break;
        case 1: IS_STEP_HI(Y_STEP_PIN, 0); IS_STEP_LO(Y_STEP_PIN, 0); break;
        case 2: IS_STEP_HI(Z_STEP_PIN, 0); IS_STEP_LO(Z_STEP_PIN, 0); break;
        default: IS_STEP_HI(E0_STEP_PIN, 0); IS_STEP_LO(E0_STEP_PIN, 0); break;
    }
}

static inline void is_emit_one_substep(uint8_t m) {
    uint8_t ax_acc;

    ax_acc = (uint8_t)(is_state.acc[0] + is_state.abs_d[0]);
    if (ax_acc >= m) {
        ax_acc -= m;
        IS_STEP_HI(X_STEP_PIN, 0);
        IS_STEP_LO(X_STEP_PIN, 0);
    }
    is_state.acc[0] = ax_acc;

    ax_acc = (uint8_t)(is_state.acc[1] + is_state.abs_d[1]);
    if (ax_acc >= m) {
        ax_acc -= m;
        IS_STEP_HI(Y_STEP_PIN, 0);
        IS_STEP_LO(Y_STEP_PIN, 0);
    }
    is_state.acc[1] = ax_acc;

    ax_acc = (uint8_t)(is_state.acc[2] + is_state.abs_d[2]);
    if (ax_acc >= m) {
        ax_acc -= m;
        IS_STEP_HI(Z_STEP_PIN, 0);
        IS_STEP_LO(Z_STEP_PIN, 0);
    }
    is_state.acc[2] = ax_acc;

    ax_acc = (uint8_t)(is_state.acc[3] + is_state.abs_d[3]);
    if (ax_acc >= m) {
        ax_acc -= m;
        IS_STEP_HI(E0_STEP_PIN, 0);
        IS_STEP_LO(E0_STEP_PIN, 0);
    }
    is_state.acc[3] = ax_acc;
}

static inline void is_load_next_record(void) {
    for (;;) {
        if (is_state.paused || is_state.done || is_state.blk_count == 0) {
            // Paused, finished, or buffer empty: hold position cleanly at 1 kHz
            is_state.major_m = 0;
            is_state.steps_left = 0;
            is_state.slot_active = 0;
            is_state.slot_ticks = 2000;
            is_state.slot_rem = 0;
            return;
        }

        IstDataBlock *blk = is_ring_block(is_state.rd_blk);
        if (is_state.rec_idx >= blk->record_count) {
            uint8_t flags = (uint8_t)blk->flags;
            is_state.rd_blk = (uint8_t)((is_state.rd_blk + 1) & (IST_RING_BLOCKS - 1));
            is_state.blk_count--;
            is_state.rec_idx = 0;
            if (flags & IST_FLAG_SAFE_PAUSE_END) {
                if (is_state.req_stop) {
                    is_state.aborted = 1;
                    is_state.done = 1;
                    is_state.major_m = 0;
                    is_state.steps_left = 0;
                    is_state.slot_active = 0;
                    is_state.slot_ticks = 2000;
                    is_state.slot_rem = 0;
                    return;
                }
                if (is_state.req_pause) {
                    is_state.paused = 1;
                    is_state.req_pause = 0;
                    is_state.major_m = 0;
                    is_state.steps_left = 0;
                    is_state.slot_active = 0;
                    is_state.slot_ticks = 2000;
                    is_state.slot_rem = 0;
                    return;
                }
            }
            if (flags & IST_FLAG_LAST_BLOCK) {
                is_state.done = 1;
                is_state.major_m = 0;
                is_state.steps_left = 0;
                is_state.slot_active = 0;
                is_state.slot_ticks = 2000;
                is_state.slot_rem = 0;
                return;
            }
            continue;
        }

        const int8_t *rec = blk->records[is_state.rec_idx];
        int8_t dz = rec[3];
        if (dz == IST_EVENT_MARKER_DZ) {
            uint8_t code = (uint8_t)rec[0];
            uint16_t p16 = (uint16_t)((uint8_t)rec[1] | ((uint16_t)(uint8_t)rec[2] << 8));
            if (!is_push_event(code, p16)) {
                // Event ring temporarily full: retry in 100 us without dropping or advancing rec_idx
                is_state.major_m = 0;
                is_state.steps_left = 0;
                is_state.slot_active = 0;
                is_state.slot_ticks = 200;
                is_state.slot_rem = 0;
                return;
            }
            is_state.rec_idx++;
            if (code == IST_EVT_END_OF_STREAM) {
                is_state.done = 1;
                is_state.major_m = 0;
                is_state.steps_left = 0;
                is_state.slot_active = 0;
                is_state.slot_ticks = 2000;
                is_state.slot_rem = 0;
                return;
            }
            continue; // events take zero motion time
        }

        is_state.rec_idx++;
        int8_t dx = rec[0];
        int8_t dy = rec[1];
        int8_t de = rec[2];

        // Smoothly absorb at most +/-1 world2machine skew step on X/Y per 1 ms slot
        int8_t w2m_dx = 0;
        int16_t w2m_xdiff = is_state.w2m_x_target - is_state.w2m_x_applied;
        if (w2m_xdiff > 0) w2m_dx = 1;
        else if (w2m_xdiff < 0) w2m_dx = -1;

        int16_t dx_eff = (int16_t)dx + w2m_dx;
        if (dx_eff > 127) { w2m_dx = (int8_t)(w2m_dx - (dx_eff - 127)); dx_eff = 127; }
        else if (dx_eff < -127) { w2m_dx = (int8_t)(w2m_dx + (-127 - dx_eff)); dx_eff = -127; }

        int8_t w2m_dy = 0;
        int16_t w2m_ydiff = is_state.w2m_y_target - is_state.w2m_y_applied;
        if (w2m_ydiff > 0) w2m_dy = 1;
        else if (w2m_ydiff < 0) w2m_dy = -1;

        int16_t dy_eff = (int16_t)dy + w2m_dy;
        if (dy_eff > 127) { w2m_dy = (int8_t)(w2m_dy - (dy_eff - 127)); dy_eff = 127; }
        else if (dy_eff < -127) { w2m_dy = (int8_t)(w2m_dy + (-127 - dy_eff)); dy_eff = -127; }

        // Smoothly absorb at most +/-1 MBL step and +/-1 Live Z babystep per 1 ms slot
        int8_t mbl_dz = 0;
        int16_t mbl_diff = is_state.mbl_z_target - is_state.mbl_z_applied;
        if (mbl_diff > 0) mbl_dz = 1;
        else if (mbl_diff < 0) mbl_dz = -1;

        int8_t live_dz = 0;
        int live_todo = babystepsTodo[Z_AXIS];
        if (live_todo > 0) {
            live_dz = 1;
            babystepsTodo[Z_AXIS] = live_todo - 1;
        } else if (live_todo < 0) {
            live_dz = -1;
            babystepsTodo[Z_AXIS] = live_todo + 1;
        }

        int16_t dz_eff = (int16_t)dz + mbl_dz + live_dz;
        if (dz_eff > 127) {
            mbl_dz = (int8_t)(mbl_dz - (dz_eff - 127));
            dz_eff = 127;
        } else if (dz_eff < -127) {
            mbl_dz = (int8_t)(mbl_dz + (-127 - dz_eff));
            dz_eff = -127;
        }

        // Compute direction mask and update DIR pins ONLY on changes
        uint8_t dir_mask = 0;
        if (dx_eff < 0) dir_mask |= 0x01;
        if (dy_eff < 0) dir_mask |= 0x02;
        if (dz_eff < 0) dir_mask |= 0x04;
        if (de < 0) dir_mask |= 0x08;
        uint8_t changed = dir_mask ^ is_state.last_dir_mask;
        if (changed) {
            if (changed & 0x01) WRITE_NC(X_DIR_PIN, (dir_mask & 0x01) ? INVERT_X_DIR : !INVERT_X_DIR);
            if (changed & 0x02) WRITE_NC(Y_DIR_PIN, (dir_mask & 0x02) ? INVERT_Y_DIR : !INVERT_Y_DIR);
            if (changed & 0x04) WRITE_NC(Z_DIR_PIN, (dir_mask & 0x04) ? INVERT_Z_DIR : !INVERT_Z_DIR);
            if (changed & 0x08) WRITE_NC(E0_DIR_PIN, (dir_mask & 0x08) ? INVERT_E0_DIR : !INVERT_E0_DIR);
            is_state.last_dir_mask = dir_mask;
        }

        uint8_t adx = (dx_eff < 0) ? (uint8_t)(-dx_eff) : (uint8_t)dx_eff;
        uint8_t ady = (dy_eff < 0) ? (uint8_t)(-dy_eff) : (uint8_t)dy_eff;
        uint8_t adz = (dz_eff < 0) ? (uint8_t)(-dz_eff) : (uint8_t)dz_eff;
        uint8_t ade = (de < 0) ? (uint8_t)(-de) : (uint8_t)de;

        uint8_t m = adx;
        if (ady > m) m = ady;
        if (adz > m) m = adz;
        if (ade > m) m = ade;

        if (m == 0) {
            // Zero physical pulses (e.g. idle/dwell slot or delta canceled by skew/MBL): commit immediately
            is_state.pos_steps[0] += dx;
            is_state.pos_steps[1] += dy;
            is_state.pos_steps[2] += dz;
            is_state.pos_steps[3] += de;
            is_state.w2m_x_applied += w2m_dx;
            is_state.w2m_y_applied += w2m_dy;
            is_state.mbl_z_applied += mbl_dz;
            is_state.live_z_applied += live_dz;
            is_state.major_m = 0;
            is_state.steps_left = 0;
            is_state.slot_active = 0;
            is_state.slot_ticks = 2000;
            is_state.slot_rem = 0;
            return;
        }

        is_state.cur_d[0] = dx;
        is_state.cur_d[1] = dy;
        is_state.cur_d[2] = dz;
        is_state.cur_d[3] = de;
        is_state.cur_w2m_dx = w2m_dx;
        is_state.cur_w2m_dy = w2m_dy;
        is_state.cur_mbl_dz = mbl_dz;
        is_state.cur_live_dz = live_dz;
        is_state.cur_dx_eff = (int8_t)dx_eff;
        is_state.cur_dy_eff = (int8_t)dy_eff;
        is_state.cur_dz_eff = (int8_t)dz_eff;
        is_state.slot_active = 1;

        is_state.abs_d[0] = adx;
        is_state.abs_d[1] = ady;
        is_state.abs_d[2] = adz;
        is_state.abs_d[3] = ade;
        is_state.major_m = m;
        is_state.steps_left = m;

        uint8_t half_m = (uint8_t)(m >> 1);
        is_state.acc[0] = half_m;
        is_state.acc[1] = half_m;
        is_state.acc[2] = half_m;
        is_state.acc[3] = half_m;

        if (m <= 40) {
            is_state.step_loops = (m > 20) ? 2 : 1;
            is_state.slot_ticks = pgm_read_word(&kSlotTimingLut[m].ticks);
            is_state.slot_rem = pgm_read_byte(&kSlotTimingLut[m].rem);
        } else {
            // Rare fallback for M=41..127 (exceeds MK3S spec 40 kHz)
            uint8_t n_isrs = (uint8_t)((m + 3) >> 2);
            is_state.step_loops = 4;
            is_state.slot_ticks = (uint16_t)(2000U / n_isrs);
            is_state.slot_rem = (uint8_t)(2000U % n_isrs);
        }
        return;
    }
}

void is_playback_isr_step(void) {
    // 100% ISR-driven pause retract/park/unpark micro-stepper (immune to main-loop LCD stalls)
    if (is_state.park_active) {
        // Immediate controlled deceleration if Stop (or Pause during Unpark) is requested
        if (is_state.req_stop || (is_state.park_abort_on_pause && is_state.req_pause)) {
            uint32_t decel_lim = is_state.park_steps_done;
            if (decel_lim > IST_PARK_RAMP_STEPS) decel_lim = IST_PARK_RAMP_STEPS;
            if (is_state.park_steps_left > decel_lim) {
                is_state.park_steps_left = decel_lim;
            }
        }

        if (is_state.park_steps_left > 0) {
            is_emit_axis_step(is_state.park_axis);
            is_state.park_steps_done++;
            is_state.park_steps_left--;
        }

        if (is_state.park_steps_left == 0) {
            is_state.park_active = 0;
            OCR1A = 2000;
        } else {
            uint32_t done_s = is_state.park_steps_done;
            uint32_t rem_s = is_state.park_steps_left;
            uint32_t edge = (done_s < rem_s) ? done_s : rem_s;
            uint16_t next_ticks = is_state.park_cruise_ticks;
            if (edge < IST_PARK_RAMP_STEPS) {
                // Zero-division Q8 PROGMEM LUT velocity-linear ramp (5..60 mm/s on XY)
                uint8_t k = (uint8_t)(((uint16_t)edge * (uint16_t)(IST_RAMP_STEPS - 1U)) >> 8);
                uint16_t scale = pgm_read_word(&kVelRampScaleQ8[(IST_RAMP_STEPS - 1U) - k]);
                uint32_t scaled = ((uint32_t)is_state.park_cruise_ticks * scale) >> 8;
                next_ticks = (scaled > (uint32_t)is_state.park_start_ticks)
                                 ? is_state.park_start_ticks
                                 : (uint16_t)scaled;
            }
            OCR1A = next_ticks;
        }
        return;
    }

    // Emit sub-steps for the active slot (1 step normally, 2 steps when M > 20)
    if (is_state.steps_left > 0) {
        uint8_t m = is_state.major_m;
        uint8_t loops = is_state.step_loops;
        if (loops > is_state.steps_left) loops = is_state.steps_left;
        is_state.steps_left = (uint8_t)(is_state.steps_left - loops);
        for (uint8_t i = 0; i < loops; ++i) {
            is_emit_one_substep(m);
        }
    }

    // If current 1 ms slot finished, commit exact slot deltas and load the next record
    if (is_state.steps_left == 0) {
        is_commit_completed_slot();
        is_load_next_record();
    }

    // Schedule next Timer1 compare match with exact remainder spreading (2000 ticks/ms)
    uint16_t ticks = is_state.slot_ticks;
    if (is_state.slot_rem > 0) {
        ticks++;
        is_state.slot_rem--;
    }
    // Velocity-linear scaling (Q8: 256 = 1.0x). Normal playback skips multiply completely.
    uint16_t scale = is_state.rate_scale_q8;
    if (scale > IST_SCALE_Q8_ONE) {
        uint32_t scaled = ((uint32_t)ticks * scale) >> 8;
        ticks = (scaled > 60000UL) ? 60000U : (uint16_t)scaled;
    }
    OCR1A = ticks;
}

#ifndef IS_BENCH_STANDALONE

typedef struct {
    int32_t  start_steps[4];
    uint32_t total_data_blocks;
} IstHdrSummary;

static bool is_validate_header(const uint8_t *buf, IstHdrSummary *out_hdr) {
    uint16_t stored_crc;
    memcpy(&stored_crc, buf + 510, sizeof(stored_crc));
    uint16_t calc_crc = is_crc16_ccitt(buf, IST_SECTOR_SIZE, 510);
    if (stored_crc != calc_crc) return false;

    if (memcmp(buf, "MKIS", 4) != 0) return false;
    uint16_t ver_maj, ver_min, slot_us;
    memcpy(&ver_maj, buf + 4, 2);
    memcpy(&ver_min, buf + 6, 2);
    if (ver_maj != IST_VERSION_MAJOR || ver_min != IST_VERSION_MINOR) return false;
    if (strncmp(reinterpret_cast<const char *>(buf + 8), "MK3S", 16) != 0) return false;
    memcpy(&slot_us, buf + 40, 2);
    if (slot_us != 1000) return false;

    for (uint8_t i = 0; i < 4; ++i) {
        float spmm;
        memcpy(&spmm, buf + 24 + i * 4, 4);
        if (fabsf(spmm - cs.axis_steps_per_mm[i]) > 0.05f) return false;
    }
    memcpy(out_hdr->start_steps, buf + 72, sizeof(out_hdr->start_steps));
    memcpy(&out_hdr->total_data_blocks, buf + 104, sizeof(out_hdr->total_data_blocks));
    return true;
}

// Detect user LCD Tune adjustments: temperature tracked as delta (deg C),
// fan tracked as ratio relative to the .ist file's original base fan value (Q8).
static void is_sync_user_temp_fan_overrides(void) {
    float cur_he = degTargetHotend(0);
    if (fabsf(cur_he - is_state.last_hotend_applied) > 0.05f) {
        is_state.hotend_user_offset += (cur_he - is_state.last_hotend_applied);
        is_state.last_hotend_applied = cur_he;
    }

    float cur_bed = degTargetBed();
    if (fabsf(cur_bed - is_state.last_bed_applied) > 0.05f) {
        is_state.bed_user_offset += (cur_bed - is_state.last_bed_applied);
        is_state.last_bed_applied = cur_bed;
    }

    uint8_t cur_fan = fanSpeed;
    if (cur_fan != is_state.last_fan_applied) {
        if (is_state.last_fan_base > 0) {
            uint32_t ratio_q8 = ((uint32_t)cur_fan * 256UL + (uint32_t)(is_state.last_fan_base >> 1))
                                / (uint32_t)is_state.last_fan_base;
            is_state.fan_scale_q8 = (ratio_q8 > 1024UL) ? 1024U : (uint16_t)ratio_q8;
        }
        is_state.last_fan_applied = cur_fan;
    }
}

static void is_drain_events(void) {
    is_sync_user_temp_fan_overrides();
    while (is_state.evt_tail != is_state.evt_head) {
        IstQueuedEvent ev = is_state.evt_q[is_state.evt_tail];
        is_state.evt_tail = (uint8_t)((is_state.evt_tail + 1) & (IST_EVT_QUEUE_SIZE - 1));
        switch (ev.code) {
            case IST_EVT_SET_HOTEND_TEMP: {
                float base_t = (float)ev.param16 * 0.1f;
                float target = 0.0f;
                if (base_t > 0.0f) {
                    target = base_t + is_state.hotend_user_offset;
                    if (target < 0.0f) target = 0.0f;
                    if (target > IS_HOTEND_SAFE_MAX) target = IS_HOTEND_SAFE_MAX;
                }
                setTargetHotend(target);
                is_state.last_hotend_applied = target;
                break;
            }
            case IST_EVT_SET_BED_TEMP: {
                float base_t = (float)ev.param16 * 0.1f;
                float target = 0.0f;
                if (base_t > 0.0f) {
                    target = base_t + is_state.bed_user_offset;
                    if (target < 0.0f) target = 0.0f;
                    if (target > IS_BED_SAFE_MAX) target = IS_BED_SAFE_MAX;
                }
                setTargetBed(target);
                is_state.last_bed_applied = target;
                break;
            }
            case IST_EVT_SET_FAN_SPEED: {
                uint8_t base_f = (uint8_t)ev.param16;
                uint8_t nf = 0;
                if (base_f > 0) {
                    is_state.last_fan_base = base_f;
                    uint32_t scaled = ((uint32_t)base_f * (uint32_t)is_state.fan_scale_q8 + 128UL) >> 8;
                    nf = (scaled > 255UL) ? 255U : (uint8_t)scaled;
                }
                fanSpeed = nf;
                is_state.last_fan_applied = nf;
                break;
            }
            case IST_EVT_PROGRESS_PCT:
                print_percent_done_normal = (uint8_t)ev.param16;
                break;
            case IST_EVT_PROGRESS_REM_MIN:
                print_time_remaining_normal = ev.param16;
                break;
            case IST_EVT_DWELL_MS:
                // G4 dwells are pre-expanded into exact 1 ms zero-delta motion slots by planner.py
                break;
            default:
                break;
        }
    }
}

static void is_restore_dir_pins(uint8_t dir_mask) {
    WRITE_NC(X_DIR_PIN, (dir_mask & 0x01) ? INVERT_X_DIR : !INVERT_X_DIR);
    WRITE_NC(Y_DIR_PIN, (dir_mask & 0x02) ? INVERT_Y_DIR : !INVERT_Y_DIR);
    WRITE_NC(Z_DIR_PIN, (dir_mask & 0x04) ? INVERT_Z_DIR : !INVERT_Z_DIR);
    WRITE_NC(E0_DIR_PIN, (dir_mask & 0x08) ? INVERT_E0_DIR : !INVERT_E0_DIR);
}

static void is_set_single_axis_dir(uint8_t axis, bool neg) {
    switch (axis) {
        case 0: WRITE_NC(X_DIR_PIN, neg ? INVERT_X_DIR : !INVERT_X_DIR); break;
        case 1: WRITE_NC(Y_DIR_PIN, neg ? INVERT_Y_DIR : !INVERT_Y_DIR); break;
        case 2: WRITE_NC(Z_DIR_PIN, neg ? INVERT_Z_DIR : !INVERT_Z_DIR); break;
        default: WRITE_NC(E0_DIR_PIN, neg ? INVERT_E0_DIR : !INVERT_E0_DIR); break;
    }
}

// Execute a single-axis park/unpark move with 100% ISR-driven accel/decel.
// Immediately decelerates to a smooth stop if Stop (or Pause during Unpark) is requested.
// Returns exact signed physical steps executed.
static int32_t is_park_move_axis(uint8_t axis, int32_t delta_steps,
                                 uint16_t cruise_ticks, uint16_t start_ticks,
                                 uint8_t saved_int4, bool abort_on_pause,
                                 IstError *err_out) {
    if (delta_steps == 0) return 0;
    bool neg = (delta_steps < 0);
    uint32_t total = neg ? (uint32_t)(-delta_steps) : (uint32_t)delta_steps;
    if (start_ticks < cruise_ticks) start_ticks = cruise_ticks;

    is_set_single_axis_dir(axis, neg);
    ATOMIC_BLOCK(ATOMIC_RESTORESTATE) {
        is_state.park_axis = axis;
        is_state.park_abort_on_pause = abort_on_pause ? 1 : 0;
        is_state.park_steps_done = 0;
        is_state.park_steps_left = total;
        is_state.park_cruise_ticks = cruise_ticks;
        is_state.park_start_ticks = start_ticks;
        is_state.park_active = 1;
        OCR1A = start_ticks;
    }

    while (true) {
        manage_heater();
        manage_inactivity(true);
        lcd_update(0);
        wdt_reset();
        is_sync_user_temp_fan_overrides();

#ifdef UVLO_SUPPORT
        if (saved_int4 && ((EIFR & _BV(INTF4)) || !(PINE & _BV(4)))) {
            ATOMIC_BLOCK(ATOMIC_RESTORESTATE) { is_state.park_active = 0; }
            disable_heater();
            disable_x();
            disable_y();
            disable_e0();
            if (err_out) *err_out = IST_ERR_POWER_LOSS;
            break;
        }
#endif
        if (Stopped || get_temp_error()) {
            ATOMIC_BLOCK(ATOMIC_RESTORESTATE) { is_state.park_active = 0; }
            disable_heater();
            if (err_out) *err_out = IST_ERR_THERMAL;
            break;
        }

        uint8_t active;
        ATOMIC_BLOCK(ATOMIC_RESTORESTATE) {
            active = is_state.park_active;
        }
        if (!active) break;
    }

    uint32_t moved;
    ATOMIC_BLOCK(ATOMIC_RESTORESTATE) {
        is_state.park_active = 0;
        moved = is_state.park_steps_done;
    }
    return neg ? -(int32_t)moved : (int32_t)moved;
}

// Reconcile exact emitted physical steps if playback stopped mid-slot (called with ISR playback disabled)
static void is_commit_partial_slot_on_exit(void) {
    if (!is_state.slot_active || is_state.major_m == 0) return;
    uint8_t m = is_state.major_m;
    uint8_t k = (uint8_t)(m - is_state.steps_left);
    if (k == m) {
        is_commit_completed_slot();
        return;
    }
    uint16_t half_m = (uint16_t)(m >> 1);
    uint8_t emit[4];
    for (uint8_t i = 0; i < 4; ++i) {
        uint16_t num = (uint16_t)(half_m + (uint16_t)k * (uint16_t)is_state.abs_d[i] - (uint16_t)is_state.acc[i]);
        emit[i] = (uint8_t)(num / m);
    }
    // Adding actual physical emitted pulses directly to pos_steps[i] while keeping
    // w2m_*_applied / mbl_z_applied unchanged preserves exact (pos_steps + applied) == hw_steps.
    is_state.pos_steps[0] += (is_state.cur_dx_eff < 0) ? -(int32_t)emit[0] : (int32_t)emit[0];
    is_state.pos_steps[1] += (is_state.cur_dy_eff < 0) ? -(int32_t)emit[1] : (int32_t)emit[1];
    is_state.pos_steps[2] += (is_state.cur_dz_eff < 0) ? -(int32_t)emit[2] : (int32_t)emit[2];
    is_state.pos_steps[3] += (is_state.cur_d[3]   < 0) ? -(int32_t)emit[3] : (int32_t)emit[3];
    is_state.slot_active = 0;
}

__attribute__((noinline))
IstError is_playback_run(const char *filename) {
    // Safety Requirement #2: refuse if not homed
    if (!axis_known_position[X_AXIS] || !axis_known_position[Y_AXIS] || !axis_known_position[Z_AXIS]) {
        lcd_setstatuspgm(PSTR("IS Err: Not homed"));
        return IST_ERR_NOT_HOMED;
    }

    st_synchronize();

    SdFile istFile;
    if (!card.openRawFile(istFile, filename)) {
        lcd_setstatuspgm(PSTR("IS Err: Open fail"));
        return IST_ERR_OPEN_FAIL;
    }

    // Reuse slot 0 of block_buffer temporarily to read Header Block 0
    uint8_t *ring_raw = reinterpret_cast<uint8_t *>(block_buffer);
    if (istFile.readRaw(ring_raw, IST_SECTOR_SIZE) != IST_SECTOR_SIZE) {
        istFile.close();
        lcd_setstatuspgm(PSTR("IS Err: Header rd"));
        return IST_ERR_BAD_HEADER;
    }

    IstHdrSummary hdr;
    if (!is_validate_header(ring_raw, &hdr)) {
        istFile.close();
        lcd_setstatuspgm(PSTR("IS Err: Bad hdr"));
        return IST_ERR_BAD_HEADER;
    }

    // Safety Requirement #2: verify start XYZ matches current machine position (+/-2 steps),
    // accounting for world2machine() skew/offset and active MBL height matching planner.cpp.
    float sx = (float)hdr.start_steps[X_AXIS] / cs.axis_steps_per_mm[X_AXIS];
    float sy = (float)hdr.start_steps[Y_AXIS] / cs.axis_steps_per_mm[Y_AXIS];
    int32_t exp_start[3];
    int16_t start_w2m_x = 0;
    int16_t start_w2m_y = 0;
    int16_t start_mbl_z = 0;
#ifdef MESH_BED_LEVELING
    world2machine(sx, sy);
    exp_start[X_AXIS] = lroundf(sx * cs.axis_steps_per_mm[X_AXIS]);
    exp_start[Y_AXIS] = lroundf(sy * cs.axis_steps_per_mm[Y_AXIS]);
    start_w2m_x = (int16_t)(exp_start[X_AXIS] - hdr.start_steps[X_AXIS]);
    start_w2m_y = (int16_t)(exp_start[Y_AXIS] - hdr.start_steps[Y_AXIS]);
    if (mbl.active) {
        start_mbl_z = (int16_t)lroundf(mbl.get_z(sx, sy) * cs.axis_steps_per_mm[Z_AXIS]);
    }
    exp_start[Z_AXIS] = hdr.start_steps[Z_AXIS] + (int32_t)start_mbl_z;
#else
    exp_start[X_AXIS] = hdr.start_steps[X_AXIS];
    exp_start[Y_AXIS] = hdr.start_steps[Y_AXIS];
    exp_start[Z_AXIS] = hdr.start_steps[Z_AXIS];
#endif

    for (uint8_t a = 0; a < 3; ++a) {
        int32_t cur = st_get_position(a);
        int32_t diff = cur - exp_start[a];
        if (diff > 2 || diff < -2) {
            istFile.close();
            lcd_setstatuspgm(PSTR("IS Err: Start pos"));
            return IST_ERR_BAD_POS;
        }
    }

    // Precompute software XYZ step limits once for fast per-record bounds checks
    const int32_t xmin = lroundf((float)X_MIN_POS * cs.axis_steps_per_mm[X_AXIS]);
    const int32_t xmax = lroundf((float)X_MAX_POS * cs.axis_steps_per_mm[X_AXIS]);
    const int32_t ymin = lroundf((float)Y_MIN_POS * cs.axis_steps_per_mm[Y_AXIS]);
    const int32_t ymax = lroundf((float)Y_MAX_POS * cs.axis_steps_per_mm[Y_AXIS]);
    const int32_t zmin = lroundf(0.0f * cs.axis_steps_per_mm[Z_AXIS]);
    const int32_t zmax = lroundf((float)Z_MAX_POS * cs.axis_steps_per_mm[Z_AXIS]);

    auto in_xyz_bounds = [&](int32_t x, int32_t y, int32_t z) -> bool {
        return (x >= xmin && x <= xmax && y >= ymin && y <= ymax && z >= zmin && z <= zmax);
    };

    // Initialize runtime state overlaying slots 0..2 on block_buffer + slot 3 on is_ring_slot3
    memset(&is_state, 0, sizeof(is_state));
    is_state.ring = reinterpret_cast<IstDataBlock *>(block_buffer);
    is_state.rate_scale_q8 = IST_SCALE_Q8_ONE; // 1.0x nominal
    for (uint8_t i = 0; i < 4; ++i) is_state.pos_steps[i] = hdr.start_steps[i];
    is_state.slot_ticks = 2000;
    // Seed world2machine XY and MBL Z offsets to current physical machine offsets so never double-applied
    is_state.w2m_x_target  = start_w2m_x;
    is_state.w2m_x_applied = start_w2m_x;
    is_state.w2m_y_target  = start_w2m_y;
    is_state.w2m_y_applied = start_w2m_y;
    is_state.mbl_z_target  = start_mbl_z;
    is_state.mbl_z_applied = start_mbl_z;
    // Seed relative temp/fan baseline from active Marlin state
    is_state.last_hotend_applied = degTargetHotend(0);
    is_state.hotend_user_offset = 0.0f;
    is_state.last_bed_applied = degTargetBed();
    is_state.bed_user_offset = 0.0f;
    is_state.last_fan_base = fanSpeed;
    is_state.last_fan_applied = fanSpeed;
    is_state.fan_scale_q8 = 256U; // 1.0x

    // Seed initial DIR pin states to match last_dir_mask = 0 (+dir on all axes)
    is_restore_dir_pins(0);

    uint32_t next_seq = 0;
    int32_t exp_x = hdr.start_steps[0];
    int32_t exp_y = hdr.start_steps[1];
    int32_t exp_z = hdr.start_steps[2];
    IstError err = IST_OK;

    auto read_and_validate_next = [&]() -> bool {
        if (next_seq >= hdr.total_data_blocks) return false;
        IstDataBlock *dst = is_ring_block(is_state.wr_blk);
        int16_t n = istFile.readRaw(dst, IST_SECTOR_SIZE);
        if (n != IST_SECTOR_SIZE) {
            err = IST_ERR_READ_FAIL;
            return false;
        }
        uint16_t calc_crc = is_crc16_ccitt(reinterpret_cast<const uint8_t *>(dst), IST_SECTOR_SIZE, 6);
        if (dst->magic[0] != 'D' || dst->magic[1] != 'B' || dst->crc16 != calc_crc) {
            err = IST_ERR_BAD_CRC;
            return false;
        }
        if (dst->seq != next_seq || dst->record_count == 0 || dst->record_count > IST_RECORDS_PER_BLOCK) {
            err = IST_ERR_BAD_SEQ;
            return false;
        }
        if (dst->start_x != exp_x || dst->start_y != exp_y || dst->start_z != exp_z) {
            err = IST_ERR_BAD_POS;
            return false;
        }
        // Safety Requirement #3: per-record software XYZ bounds check
        if (!in_xyz_bounds(dst->start_x, dst->start_y, dst->start_z)) {
            disable_heater();
            err = IST_ERR_OUT_OF_BOUNDS;
            return false;
        }
        for (uint8_t r = 0; r < dst->record_count; ++r) {
            if (dst->records[r][3] != IST_EVENT_MARKER_DZ) {
                exp_x += dst->records[r][0];
                exp_y += dst->records[r][1];
                exp_z += dst->records[r][3];
                if (!in_xyz_bounds(exp_x, exp_y, exp_z)) {
                    disable_heater();
                    err = IST_ERR_OUT_OF_BOUNDS;
                    return false;
                }
            }
        }
        is_state.wr_blk = (uint8_t)((is_state.wr_blk + 1) & (IST_RING_BLOCKS - 1));
        ATOMIC_BLOCK(ATOMIC_RESTORESTATE) {
            is_state.blk_count++;
        }
        next_seq++;
        return true;
    };

    // Pre-fill ring buffer (up to 4 sectors = 488 ms)
    while (is_state.blk_count < IST_RING_BLOCKS && next_seq < hdr.total_data_blocks) {
        if (!read_and_validate_next()) {
            istFile.close();
            lcd_setstatuspgm(PSTR("IS Err: Prefill"));
            return err;
        }
    }

    // Start on status screen so menu navigation is bounded to the IS playback subset
    lcd_return_to_status();

    uint8_t saved_int4 = 0;
#ifdef UVLO_SUPPORT
    // Suspend INT4 Power Panic IRQ so uvlo_() cannot overwrite EEPROM_UVLO with overlaid planner state
    ATOMIC_BLOCK(ATOMIC_RESTORESTATE) {
        saved_int4 = (uint8_t)(EIMSK & _BV(INT4));
        EIMSK &= (uint8_t)~_BV(INT4);
        EIFR = _BV(INTF4); // write 1 to clear latched interrupt flag on AVR
    }
#endif

#ifdef TMC2130
    // Disable TMC2130 StallGuard crash detection while stock stepper ISR is bypassed
    tmc2130_sg_stop_on_crash = false;
    tmc2130_sg_crash = 0;
#endif

    // Activate Timer1 playback mode
    ATOMIC_BLOCK(ATOMIC_RESTORESTATE) {
        TCNT1 = 0;
        OCR1A = 200;
        is_playback_active = 1;
    }

    unsigned long last_ramp_ms = _millis();
    uint8_t ramp_idx = 0; // 0 = 100% speed .. (IST_RAMP_STEPS - 1) = 2.5% speed
    bool user_stopped = false;
    bool pause_status_shown = false;
    bool pause_waiting_safe = false;
    unsigned long pause_wait_start_ms = 0;

    // Main refill, world2machine/MBL, event, thermal, power-loss, pause/park/stop & watchdog loop
    while (!is_state.done && err == IST_OK) {
        manage_heater();
        manage_inactivity(true);
        lcd_update(0);
        wdt_reset();

#ifdef UVLO_SUPPORT
        if (saved_int4 && ((EIFR & _BV(INTF4)) || !(PINE & _BV(4)))) {
            disable_heater();
            disable_x();
            disable_y();
            disable_e0();
            err = IST_ERR_POWER_LOSS;
            break;
        }
#endif

        if (Stopped || get_temp_error()) {
            err = IST_ERR_THERMAL;
            break;
        }

        // Drain queued events (and sync user Tune temp/fan overrides) before SD refill
        is_drain_events();

        // Refill ring buffer whenever a 512 B slot is free
        uint8_t qcount;
        ATOMIC_BLOCK(ATOMIC_RESTORESTATE) { qcount = is_state.blk_count; }
        if (qcount < IST_RING_BLOCKS && next_seq < hdr.total_data_blocks) {
            if (!read_and_validate_next()) {
                // Exit to timed 200 ms error decel using remaining valid blocks
                break;
            }
            ATOMIC_BLOCK(ATOMIC_RESTORESTATE) { qcount = is_state.blk_count; }
        }

        is_drain_events();

        // 200 ms velocity-linear ramp, 3s SAFE_PAUSE_END wait, & ISR-driven pause-park state machine
        unsigned long now_ms = _millis();
        if (is_state.req_stop) {
            pause_waiting_safe = false;
            if (is_state.paused) {
                user_stopped = true;
                err = IST_ERR_ABORTED;
                break;
            }
            if ((now_ms - last_ramp_ms) >= IST_RAMP_TICK_MS) {
                last_ramp_ms = now_ms;
                if (ramp_idx < (IST_RAMP_STEPS - 1)) {
                    ramp_idx++;
                    is_set_ramp_idx(ramp_idx);
                } else {
                    user_stopped = true;
                    err = IST_ERR_ABORTED;
                    break;
                }
            }
        } else if (is_state.paused) {
            pause_waiting_safe = false;
            // Wait for any in-flight 1 ms slot to finish completely before parking
            uint8_t sleft;
            ATOMIC_BLOCK(ATOMIC_RESTORESTATE) { sleft = is_state.steps_left; }
            if (sleft == 0 && !is_state.parked && !is_state.req_resume) {
                lcd_setstatuspgm(PSTR("IS Parking..."));
                // Target displacements are computed relative to current (pos_steps + park_delta)
                // so re-parking after an aborted unpark moves cleanly to the exact park position.

                // 1. Retract E to -IS_PAUSE_RETRACT_MM (~25 mm/s -> 286 ticks @ 280 spmm)
                int32_t want_e = -lroundf(IS_PAUSE_RETRACT_MM * cs.axis_steps_per_mm[E_AXIS]);
                int32_t de_move = want_e - is_state.park_delta[E_AXIS];
                is_state.park_delta[E_AXIS] += is_park_move_axis(E_AXIS, de_move, 286, 1500, saved_int4, false, &err);
                if (err != IST_OK || is_state.req_stop) break;

                // 2. Lift Z to +IS_PAUSE_LIFT_Z_MM (clamped to Z_MAX_POS, ~6 mm/s -> 833 ticks @ 400 spmm)
                int32_t base_phys_z = is_state.pos_steps[Z_AXIS] + is_state.mbl_z_applied;
                int32_t want_lift = lroundf(IS_PAUSE_LIFT_Z_MM * cs.axis_steps_per_mm[Z_AXIS]);
                int32_t max_lift = (zmax > base_phys_z) ? (zmax - base_phys_z) : 0;
                int32_t target_z_delta = (want_lift < max_lift) ? want_lift : max_lift;
                int32_t dz_move = target_z_delta - is_state.park_delta[Z_AXIS];
                is_state.park_delta[Z_AXIS] += is_park_move_axis(Z_AXIS, dz_move, 833, 2500, saved_int4, false, &err);
                if (err != IST_OK || is_state.req_stop) break;

                // 3. Park X & Y (~60 mm/s -> 333 ticks @ 100 spmm, start/stop 5 mm/s -> 4000 ticks)
                int32_t cur_phys_x = is_state.pos_steps[X_AXIS] + is_state.w2m_x_applied + is_state.park_delta[X_AXIS];
                int32_t park_x = lroundf(IS_PAUSE_PARK_X_MM * cs.axis_steps_per_mm[X_AXIS]);
                if (park_x < xmin) park_x = xmin;
                if (park_x > xmax) park_x = xmax;
                int32_t dx_park = park_x - cur_phys_x;
                is_state.park_delta[X_AXIS] += is_park_move_axis(X_AXIS, dx_park, 333, 4000, saved_int4, false, &err);
                if (err != IST_OK || is_state.req_stop) break;

                int32_t cur_phys_y = is_state.pos_steps[Y_AXIS] + is_state.w2m_y_applied + is_state.park_delta[Y_AXIS];
                int32_t park_y = lroundf(IS_PAUSE_PARK_Y_MM * cs.axis_steps_per_mm[Y_AXIS]);
                if (park_y < ymin) park_y = ymin;
                if (park_y > ymax) park_y = ymax;
                int32_t dy_park = park_y - cur_phys_y;
                is_state.park_delta[Y_AXIS] += is_park_move_axis(Y_AXIS, dy_park, 333, 4000, saved_int4, false, &err);
                if (err != IST_OK || is_state.req_stop) break;

                is_state.parked = 1;
                lcd_setstatuspgm(PSTR("IS Paused"));
                pause_status_shown = true;
            }

            if (!pause_status_shown && is_state.parked) {
                lcd_setstatuspgm(PSTR("IS Paused"));
                pause_status_shown = true;
            }

            // Hold ramp at lowest speed so Resume accelerates smoothly over 200 ms
            if (ramp_idx != (IST_RAMP_STEPS - 1)) {
                ramp_idx = (uint8_t)(IST_RAMP_STEPS - 1);
                is_set_ramp_idx(ramp_idx);
            }

            // Handle Resume request: unpark in exact reverse order (Y -> X -> Z -> prime E).
            // If Pause is requested mid-unpark, immediately decel, keep paused=1, and re-park cleanly!
            if (is_state.req_resume && !is_state.req_stop) {
                bool pause_aborted_unpark = false;
                if (is_state.parked) {
                    lcd_setstatuspgm(PSTR("IS Resuming..."));
                    int32_t m_y = is_park_move_axis(Y_AXIS, -is_state.park_delta[Y_AXIS], 333, 4000, saved_int4, true, &err);
                    is_state.park_delta[Y_AXIS] += m_y;
                    if (err != IST_OK || is_state.req_stop) break;
                    if (is_state.req_pause) pause_aborted_unpark = true;

                    if (!pause_aborted_unpark) {
                        int32_t m_x = is_park_move_axis(X_AXIS, -is_state.park_delta[X_AXIS], 333, 4000, saved_int4, true, &err);
                        is_state.park_delta[X_AXIS] += m_x;
                        if (err != IST_OK || is_state.req_stop) break;
                        if (is_state.req_pause) pause_aborted_unpark = true;
                    }

                    if (!pause_aborted_unpark) {
                        int32_t m_z = is_park_move_axis(Z_AXIS, -is_state.park_delta[Z_AXIS], 833, 2500, saved_int4, true, &err);
                        is_state.park_delta[Z_AXIS] += m_z;
                        if (err != IST_OK || is_state.req_stop) break;
                        if (is_state.req_pause) pause_aborted_unpark = true;
                    }

                    if (!pause_aborted_unpark) {
                        int32_t m_e = is_park_move_axis(E_AXIS, -is_state.park_delta[E_AXIS], 286, 1500, saved_int4, true, &err);
                        is_state.park_delta[E_AXIS] += m_e;
                        if (err != IST_OK || is_state.req_stop) break;
                        if (is_state.req_pause) pause_aborted_unpark = true;
                    }

                    is_state.parked = 0;
                }

                if (pause_aborted_unpark) {
                    // Preserve pause intent: clear req_resume & req_pause, stay paused=1 so next loop re-parks
                    pause_status_shown = false;
                    ATOMIC_BLOCK(ATOMIC_RESTORESTATE) {
                        is_state.req_resume = 0;
                        is_state.req_pause = 0;
                    }
                } else {
                    is_restore_dir_pins(is_state.last_dir_mask);
                    pause_status_shown = false;
                    ATOMIC_BLOCK(ATOMIC_RESTORESTATE) {
                        is_state.paused = 0;
                        is_state.req_resume = 0;
                        // Intentionally do NOT clear is_state.req_pause so any concurrent pause request is honored
                    }
                }
            }
            last_ramp_ms = _millis();
        } else if (is_state.req_pause) {
            pause_status_shown = false;
            // Wait up to 3,000 ms for a SAFE_PAUSE_END boundary before falling back to 200 ms decel
            if (!pause_waiting_safe) {
                pause_waiting_safe = true;
                pause_wait_start_ms = now_ms;
                last_ramp_ms = now_ms;
            }
            if ((now_ms - pause_wait_start_ms) >= IST_PAUSE_SAFE_WAIT_MS) {
                if ((now_ms - last_ramp_ms) >= IST_RAMP_TICK_MS) {
                    last_ramp_ms = now_ms;
                    if (ramp_idx < (IST_RAMP_STEPS - 1)) {
                        ramp_idx++;
                        is_set_ramp_idx(ramp_idx);
                    } else {
                        ATOMIC_BLOCK(ATOMIC_RESTORESTATE) {
                            if (is_state.req_pause) {
                                is_state.paused = 1;
                                is_state.req_pause = 0;
                            }
                        }
                        pause_waiting_safe = false;
                    }
                }
            } else {
                last_ramp_ms = now_ms;
            }
        } else {
            pause_waiting_safe = false;
            pause_status_shown = false;
            if (qcount < 2 && next_seq < hdr.total_data_blocks) {
                if ((now_ms - last_ramp_ms) >= IST_RAMP_TICK_MS) {
                    last_ramp_ms = now_ms;
                    if (ramp_idx < (IST_RAMP_STEPS - 1)) {
                        ramp_idx++;
                        is_set_ramp_idx(ramp_idx);
                    }
                }
            } else if (ramp_idx > 0) {
                if ((now_ms - last_ramp_ms) >= IST_RAMP_TICK_MS) {
                    last_ramp_ms = now_ms;
                    ramp_idx--;
                    is_set_ramp_idx(ramp_idx);
                }
            } else {
                last_ramp_ms = now_ms;
            }
        }

#ifdef MESH_BED_LEVELING
        // Precompute world2machine XY skew & MBL Z compensation in main loop (float math kept out of ISR)
        if (!is_state.paused) {
            int32_t px, py;
            ATOMIC_BLOCK(ATOMIC_RESTORESTATE) {
                px = is_state.pos_steps[0];
                py = is_state.pos_steps[1];
            }
            float x_mm = (float)px / cs.axis_steps_per_mm[X_AXIS];
            float y_mm = (float)py / cs.axis_steps_per_mm[Y_AXIS];
            world2machine(x_mm, y_mm);
            int16_t wx = (int16_t)(lroundf(x_mm * cs.axis_steps_per_mm[X_AXIS]) - px);
            int16_t wy = (int16_t)(lroundf(y_mm * cs.axis_steps_per_mm[Y_AXIS]) - py);
            int16_t mz = is_state.mbl_z_target;
            if (mbl.active) {
                mz = (int16_t)lroundf(mbl.get_z(x_mm, y_mm) * cs.axis_steps_per_mm[Z_AXIS]);
            }
            ATOMIC_BLOCK(ATOMIC_RESTORESTATE) {
                is_state.w2m_x_target = wx;
                is_state.w2m_y_target = wy;
                is_state.mbl_z_target = mz;
            }
        }
#endif
    }

    // Ensure stopping at a SAFE_PAUSE_END boundary or during park/unpark is ALWAYS treated as user stop
    if (is_state.aborted || is_state.req_stop) {
        user_stopped = true;
        if (err == IST_OK) {
            err = IST_ERR_ABORTED;
        }
    }

    // Timed 200 ms velocity-linear controlled stop ramp on SD/CRC/seq/pos/bounds/thermal abort
    if (err != IST_OK && !user_stopped && is_playback_active) {
        if (err == IST_ERR_OUT_OF_BOUNDS || err == IST_ERR_THERMAL || err == IST_ERR_POWER_LOSS) {
            disable_heater();
        }
        if (err != IST_ERR_POWER_LOSS && !is_state.paused && !is_state.done) {
            unsigned long decel_ms = _millis();
            while (ramp_idx < (IST_RAMP_STEPS - 1) && !is_state.done) {
                manage_heater();
                lcd_update(0);
                wdt_reset();
                is_drain_events();

#ifdef UVLO_SUPPORT
                if (saved_int4 && ((EIFR & _BV(INTF4)) || !(PINE & _BV(4)))) {
                    disable_heater();
                    disable_x();
                    disable_y();
                    disable_e0();
                    err = IST_ERR_POWER_LOSS;
                    break;
                }
#endif
                uint8_t rem_blks, rem_steps;
                ATOMIC_BLOCK(ATOMIC_RESTORESTATE) {
                    rem_blks = is_state.blk_count;
                    rem_steps = is_state.steps_left;
                }
                if (rem_blks == 0 && rem_steps == 0) {
                    break;
                }

                unsigned long now_ms = _millis();
                if ((now_ms - decel_ms) >= IST_RAMP_TICK_MS) {
                    decel_ms = now_ms;
                    ramp_idx++;
                    is_set_ramp_idx(ramp_idx);
                }
            }
            if (err != IST_ERR_POWER_LOSS && !is_state.done) {
                unsigned long hold_start = _millis();
                while ((_millis() - hold_start) < IST_RAMP_TICK_MS && !is_state.done) {
                    manage_heater();
                    wdt_reset();
                }
            }
        }
    }

    // Exit playback cleanly and restore stock planner state
    ATOMIC_BLOCK(ATOMIC_RESTORESTATE) {
        is_playback_active = 0;
        is_state.park_active = 0;
        is_state.paused = 0;
        is_state.req_pause = 0;
        is_state.req_resume = 0;
        is_state.req_stop = 0;
        is_state.aborted = 0;
        TCNT1 = 0;
        OCR1A = 2000;
    }
    istFile.close();
    is_drain_events();

    // Account for any partially-emitted active slot so stop position is exact
    is_commit_partial_slot_on_exit();

    // Fold any active pause-park displacement into pos_steps so Marlin knows exact physical location
    for (uint8_t i = 0; i < 4; ++i) {
        is_state.pos_steps[i] += is_state.park_delta[i];
        is_state.park_delta[i] = 0;
    }
    is_state.parked = 0;

    // Reset planner ring indices before resuming normal G-code
    ATOMIC_BLOCK(ATOMIC_RESTORESTATE) {
        block_buffer_head = 0;
        block_buffer_tail = 0;
    }

    int32_t world_x_steps = is_state.pos_steps[X_AXIS];
    int32_t world_y_steps = is_state.pos_steps[Y_AXIS];
    int32_t world_z_steps = is_state.pos_steps[Z_AXIS];

#ifdef MESH_BED_LEVELING
    // Fold any tiny residual lag between applied and target world2machine/MBL offsets into world steps
    // so plan_set_position_curposXYZE() lands on exact physical stepper coordinates.
    {
        float wx_mm = (float)world_x_steps / cs.axis_steps_per_mm[X_AXIS];
        float wy_mm = (float)world_y_steps / cs.axis_steps_per_mm[Y_AXIS];
        float mx = wx_mm;
        float my = wy_mm;
        world2machine(mx, my);
        int16_t end_w2m_x = (int16_t)(lroundf(mx * cs.axis_steps_per_mm[X_AXIS]) - world_x_steps);
        int16_t end_w2m_y = (int16_t)(lroundf(my * cs.axis_steps_per_mm[Y_AXIS]) - world_y_steps);
        world_x_steps += (int32_t)(is_state.w2m_x_applied - end_w2m_x);
        world_y_steps += (int32_t)(is_state.w2m_y_applied - end_w2m_y);

        if (mbl.active) {
            mx = (float)world_x_steps / cs.axis_steps_per_mm[X_AXIS];
            my = (float)world_y_steps / cs.axis_steps_per_mm[Y_AXIS];
            world2machine(mx, my);
            int16_t end_mbl_z = (int16_t)lroundf(mbl.get_z(mx, my) * cs.axis_steps_per_mm[Z_AXIS]);
            world_z_steps += (int32_t)(is_state.mbl_z_applied - end_mbl_z);
        }
    }
#endif

    current_position[X_AXIS] = (float)world_x_steps / cs.axis_steps_per_mm[X_AXIS];
    current_position[Y_AXIS] = (float)world_y_steps / cs.axis_steps_per_mm[Y_AXIS];
    current_position[Z_AXIS] = (float)world_z_steps / cs.axis_steps_per_mm[Z_AXIS];
    current_position[E_AXIS] = (float)is_state.pos_steps[E_AXIS] / cs.axis_steps_per_mm[E_AXIS];

    // Re-sync both planner position[] and stepper count_position[] consistently (with world2machine + MBL)
    plan_set_position_curposXYZE();

#ifdef TMC2130
    // Restore TMC2130 crash detection setting from EEPROM
    crashdet_use_eeprom_setting();
#endif

#ifdef UVLO_SUPPORT
    // Restore INT4 Power Panic interrupt mask after planner state is valid again
    ATOMIC_BLOCK(ATOMIC_RESTORESTATE) {
        EIFR = _BV(INTF4);
        if (saved_int4) EIMSK |= _BV(INT4);
    }
#endif

    if (user_stopped) {
        // Hand off to stock Marlin print stop flow (close outer G-code, Z-lift, park, cooldown)
        print_stop(true, false);
    } else if (err != IST_OK) {
        disable_heater();
        lcd_setstatuspgm(PSTR("IS Playback ERR"));
    }
    return err;
}

#endif // !IS_BENCH_STANDALONE
#endif // IS_OFFLINE_PLAYBACK
