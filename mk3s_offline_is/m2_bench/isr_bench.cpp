/*
 * isr_bench.cpp - Cycle-accurate ATmega2560 simavr benchmark for is_playback.cpp (M2 v3)
 *
 * Updated for Q8 200 ms velocity-linear ramp (rate_scale_q8, kVelRampScaleQ8[40]),
 * SAFE_PAUSE_END aborted flag, and live world2machine/MBL tracking fields.
 */
#define IS_OFFLINE_PLAYBACK
#define IS_BENCH_STANDALONE
#define TMC2130_DEDGE_STEPPING

#include <avr/io.h>
#include <avr/interrupt.h>
#include <avr/pgmspace.h>
#include <avr/sleep.h>
#include <stdio.h>
#include <string.h>

#include "is_playback.h"
#include "test_ist_blocks.h"

volatile int babystepsTodo[3] = {0, 0, 0};

// Include is_playback.cpp directly with identical compiler flags (pass -I<Prusa-Firmware/Firmware>)
#include "is_playback.cpp"

static void uart0_init(void) {
    UBRR0H = 0;
    UBRR0L = 8;
    UCSR0B = _BV(TXEN0);
    UCSR0C = _BV(UCSZ01) | _BV(UCSZ00);
}
static int uart0_putchar(char c, FILE *) {
    while (!(UCSR0A & _BV(UDRE0))) {}
    UDR0 = (uint8_t)c;
    return 0;
}
static FILE uart_out;

static uint8_t test_buf[512];
static IstDataBlock test_ring[IST_RING_BLOCKS];

static void setup_timers(void) {
    TCCR3A = 0;
    TCCR3B = _BV(CS30);
    TCNT3 = 0;
    TCCR1A = 0;
    TCCR1B = _BV(WGM12) | _BV(CS11);
    OCR1A = 2000;
    TCNT1 = 0;
}

static uint16_t measure_call_cycles(void) {
    TCNT3 = 0;
    is_playback_isr_step();
    return TCNT3;
}

static void init_ring_for_load_test(int8_t dx, int8_t dy, int8_t de, int8_t dz) {
    memset(&is_state, 0, sizeof(is_state));
    memset(test_ring, 0, sizeof(test_ring));
    is_state.ring = test_ring;
    is_state.rate_scale_q8 = IST_SCALE_Q8_ONE;
    is_state.slot_ticks = 2000;
    is_state.rd_blk = 0;
    is_state.wr_blk = 2;
    is_state.blk_count = 2;
    test_ring[0].record_count = 1;
    test_ring[0].flags = 0;
    test_ring[1].record_count = 122;
    test_ring[1].flags = 0;
    test_ring[1].records[0][0] = dx;
    test_ring[1].records[0][1] = dy;
    test_ring[1].records[0][2] = de;
    test_ring[1].records[0][3] = dz;
    is_state.last_dir_mask = 0x00;
    is_state.w2m_x_target = 10;
    is_state.w2m_x_applied = 0;
    is_state.w2m_y_target = 10;
    is_state.w2m_y_applied = 0;
    is_state.mbl_z_target = 10;
    is_state.mbl_z_applied = 0;
    babystepsTodo[Z_AXIS] = 5;
}

static void verify_slot_sum(uint8_t m) {
    memset(&is_state, 0, sizeof(is_state));
    memset(test_ring, 0, sizeof(test_ring));
    is_state.ring = test_ring;
    is_state.rate_scale_q8 = IST_SCALE_Q8_ONE;
    is_state.blk_count = 1;
    test_ring[0].record_count = 2;
    test_ring[0].records[0][0] = (int8_t)m;
    test_ring[0].records[1][0] = 0;

    is_load_next_record();
    uint32_t ticks_sum = 0;
    uint16_t calls = 0;
    uint16_t min_cyc = 0xFFFF, max_cyc = 0;
    uint32_t tot_cyc = 0;
    uint8_t n_expected = (m == 0) ? 1 : (m <= 20 ? m : (uint8_t)((m + 1) >> 1));
    for (uint8_t i = 0; i < n_expected; ++i) {
        uint16_t t = is_state.slot_ticks;
        if (is_state.slot_rem > 0) t++;
        uint16_t c = measure_call_cycles();
        if (i < n_expected - 1) ticks_sum += OCR1A;
        else ticks_sum += t;
        tot_cyc += c;
        if (c < min_cyc) min_cyc = c;
        if (c > max_cyc) max_cyc = c;
        calls++;
    }
    printf("SLOT M=%2u: n_isrs=%2u (exp=%2u) sum_ticks=%4lu (exp=2000) body_cyc[min=%u max=%u tot=%lu]\n",
           m, calls, n_expected, (unsigned long)ticks_sum, min_cyc, max_cyc, (unsigned long)tot_cyc);
}

int main(void) {
    DDRC = 0x0F;
    DDRL = 0x47;
    uart0_init();
    fdev_setup_stream(&uart_out, uart0_putchar, nullptr, _FDEV_SETUP_WRITE);
    stdout = &uart_out;
    setup_timers();

    printf("=== M2 v3 simavr ATmega2560 @ 16 MHz Benchmark ===\n");

    const char *vec = "123456789";
    uint16_t c_vec = is_crc16_ccitt((const uint8_t *)vec, 9, 9);
    memcpy_P(test_buf, kRealIstHeader, 512);
    uint16_t stored_h; memcpy(&stored_h, test_buf + 510, 2);
    uint16_t calc_h = is_crc16_ccitt(test_buf, 512, 510);

    memcpy_P(test_buf, kRealIstBlock0, 512);
    uint16_t stored_b; memcpy(&stored_b, test_buf + 6, 2);
    uint16_t calc_b = is_crc16_ccitt(test_buf, 512, 6);
    printf("CRC vec=\"123456789\": 0x%04X (exp 0x29B1) %s\n", c_vec, (c_vec == 0x29B1) ? "PASS" : "FAIL");
    printf("CRC real hdr: stored=0x%04X calc=0x%04X %s\n", stored_h, calc_h, (stored_h == calc_h) ? "PASS" : "FAIL");
    printf("CRC real blk0: stored=0x%04X calc=0x%04X %s\n", stored_b, calc_b, (stored_b == calc_b) ? "PASS" : "FAIL");

    TCNT3 = 0;
    volatile uint16_t dummy_crc = is_crc16_ccitt(test_buf, 512, 6);
    uint16_t crc_cyc = TCNT3;
    (void)dummy_crc;
    printf("CRC 512B time: %u cycles (%.2f ms)\n", crc_cyc, (double)crc_cyc / 16000.0);

    const uint8_t ms[] = {0, 1, 7, 13, 20, 21, 34, 40};
    for (uint8_t i = 0; i < sizeof(ms); ++i) verify_slot_sum(ms[i]);

    memset(&is_state, 0, sizeof(is_state));
    is_state.ring = test_ring;
    is_state.rate_scale_q8 = IST_SCALE_Q8_ONE;
    is_state.major_m = 20; is_state.steps_left = 10; is_state.step_loops = 1; is_state.slot_ticks = 100;
    for (uint8_t a = 0; a < 4; ++a) { is_state.abs_d[a] = 20; is_state.acc[a] = 10; }
    uint16_t cyc_s1 = measure_call_cycles();

    init_ring_for_load_test(-20, -20, -20, -19);
    is_state.major_m = 20; is_state.steps_left = 1; is_state.step_loops = 1; is_state.rec_idx = 1;
    for (uint8_t a = 0; a < 4; ++a) { is_state.abs_d[a] = 20; is_state.acc[a] = 10; }
    uint16_t cyc_l1 = measure_call_cycles();

    memset(&is_state, 0, sizeof(is_state));
    is_state.ring = test_ring;
    is_state.rate_scale_q8 = IST_SCALE_Q8_ONE;
    is_state.major_m = 40; is_state.steps_left = 20; is_state.step_loops = 2; is_state.slot_ticks = 100;
    for (uint8_t a = 0; a < 4; ++a) { is_state.abs_d[a] = 40; is_state.acc[a] = 20; }
    uint16_t cyc_s2 = measure_call_cycles();

    init_ring_for_load_test(-40, -40, -40, -40);
    is_state.major_m = 40; is_state.steps_left = 2; is_state.step_loops = 2; is_state.rec_idx = 1;
    for (uint8_t a = 0; a < 4; ++a) { is_state.abs_d[a] = 40; is_state.acc[a] = 20; }
    uint16_t cyc_l2 = measure_call_cycles();

    printf("BODY_CYC steady_l1(M=20,4ax)=%u\n", cyc_s1);
    printf("BODY_CYC wc_load_l1(M=20,4ax,wrap,4dir,skew,mbl,lz)=%u\n", cyc_l1);
    printf("BODY_CYC steady_l2(M=40,4ax)=%u\n", cyc_s2);
    printf("BODY_CYC wc_load_l2(M=40,4ax,wrap,4dir,skew,mbl,lz)=%u\n", cyc_l2);

    // TEST_A: 4-block ring wrap
    {
        memset(&is_state, 0, sizeof(is_state));
        memset(test_ring, 0, sizeof(test_ring));
        is_state.ring = test_ring;
        is_state.rate_scale_q8 = IST_SCALE_Q8_ONE;
        uint8_t next_seq = 0;
        int32_t exp_x = 0, exp_y = 0, exp_e = 0, exp_z = 0;
        auto push_blk = [&](uint8_t seq) {
            IstDataBlock *b = is_ring_block(is_state.wr_blk);
            b->record_count = 2;
            b->flags = (seq == 5) ? IST_FLAG_LAST_BLOCK : 0;
            b->records[0][0] = 2; b->records[0][1] = 1; b->records[0][2] = 1; b->records[0][3] = 0;
            b->records[1][0] = 3; b->records[1][1] = 0; b->records[1][2] = 2; b->records[1][3] = 1;
            is_state.wr_blk = (uint8_t)((is_state.wr_blk + 1) & (IST_RING_BLOCKS - 1));
            is_state.blk_count++;
            exp_x += 5; exp_y += 1; exp_e += 3; exp_z += 1;
        };
        while (is_state.blk_count < IST_RING_BLOCKS && next_seq < 6) push_blk(next_seq++);
        uint8_t wr_after_prefill = is_state.wr_blk;
        uint16_t guard = 0;
        while (!is_state.done && guard++ < 500) {
            is_playback_isr_step();
            if (is_state.blk_count < IST_RING_BLOCKS && next_seq < 6) push_blk(next_seq++);
        }
        bool ok = is_state.done && wr_after_prefill == 0 && is_state.wr_blk == 2 && is_state.rd_blk == 2
                  && is_state.blk_count == 0
                  && is_state.pos_steps[0] == exp_x && is_state.pos_steps[1] == exp_y
                  && is_state.pos_steps[2] == exp_z && is_state.pos_steps[3] == exp_e;
        printf("TEST_A 4-block wrap (6 blocks): wr=%u rd=%u cnt=%u pos=(%ld,%ld,%ld,%ld) %s\n",
               is_state.wr_blk, is_state.rd_blk, is_state.blk_count,
               (long)is_state.pos_steps[0], (long)is_state.pos_steps[1], (long)is_state.pos_steps[2], (long)is_state.pos_steps[3],
               ok ? "PASS" : "FAIL");
    }

    // TEST_B: Safe-boundary pause & resume
    {
        memset(&is_state, 0, sizeof(is_state));
        memset(test_ring, 0, sizeof(test_ring));
        is_state.ring = test_ring;
        is_state.rate_scale_q8 = IST_SCALE_Q8_ONE;
        is_state.blk_count = 2;
        test_ring[0].record_count = 4; test_ring[0].flags = IST_FLAG_SAFE_PAUSE_END;
        for (uint8_t r = 0; r < 4; ++r) test_ring[0].records[r][0] = 5;
        test_ring[1].record_count = 4; test_ring[1].flags = IST_FLAG_LAST_BLOCK;
        for (uint8_t r = 0; r < 4; ++r) test_ring[1].records[r][0] = 3;

        is_playback_isr_step();
        is_playback_request_pause();
        uint16_t guard = 0;
        while (!is_playback_is_paused() && guard++ < 200) is_playback_isr_step();
        int32_t x_at_pause = is_state.pos_steps[0];
        bool paused_ok = (is_playback_is_paused() == 1) && (x_at_pause == 20) && (is_state.rd_blk == 1);
        bool hold_ok = true;
        for (uint8_t i = 0; i < 50; ++i) {
            is_playback_isr_step();
            if (is_state.pos_steps[0] != x_at_pause || is_state.steps_left != 0 || OCR1A != 2000) hold_ok = false;
        }
        is_playback_request_resume();
        guard = 0;
        while (!is_state.done && guard++ < 200) is_playback_isr_step();
        bool res_ok = is_state.done && (is_state.pos_steps[0] == 32);
        printf("TEST_B safe-boundary pause/resume: x_pause=%ld(exp 20) hold=%s x_end=%ld(exp 32) %s\n",
               (long)x_at_pause, hold_ok ? "OK" : "BAD", (long)is_state.pos_steps[0],
               (paused_ok && hold_ok && res_ok) ? "PASS" : "FAIL");
    }

    // TEST_C: Mid-move 200 ms velocity-linear decel pause & resume (Q8 LUT)
    {
        memset(&is_state, 0, sizeof(is_state));
        memset(test_ring, 0, sizeof(test_ring));
        is_state.ring = test_ring;
        is_state.rate_scale_q8 = IST_SCALE_Q8_ONE;
        is_state.blk_count = 1;
        test_ring[0].record_count = 6; test_ring[0].flags = IST_FLAG_LAST_BLOCK;
        for (uint8_t r = 0; r < 6; ++r) test_ring[0].records[r][0] = 20;

        is_playback_isr_step();
        uint16_t prev_ocr = OCR1A;
        bool mono_ok = (prev_ocr == 100);
        is_playback_request_pause();
        for (uint8_t idx = 1; idx < IST_RAMP_STEPS; ++idx) {
            is_set_ramp_idx(idx);
            is_playback_isr_step();
            if (is_state.steps_left > 0) {
                if (OCR1A < prev_ocr) mono_ok = false;
                prev_ocr = OCR1A;
            }
        }
        uint16_t ocr_at_min = prev_ocr;
        is_state.paused = 1; is_state.req_pause = 0;
        uint16_t guard = 0;
        while (is_state.steps_left > 0 && guard++ < 30) is_playback_isr_step();
        int32_t x_hold = is_state.pos_steps[0];
        bool hold_ok = true;
        for (uint8_t i = 0; i < 20; ++i) {
            is_playback_isr_step();
            if (is_state.pos_steps[0] != x_hold || is_state.steps_left != 0 || OCR1A != 60000) hold_ok = false;
        }
        is_playback_request_resume();
        for (int8_t idx = (int8_t)(IST_RAMP_STEPS - 2); idx >= 0 && !is_state.done; --idx) {
            is_set_ramp_idx((uint8_t)idx);
            is_playback_isr_step();
        }
        guard = 0;
        while (!is_state.done && guard++ < 400) is_playback_isr_step();
        bool ok = mono_ok && (ocr_at_min == 4000) && hold_ok && is_state.done && (is_state.pos_steps[0] == 120);
        printf("TEST_C mid-move vel-linear decel pause/resume: ocr100->%u(exp 4000) mono=%s hold=%s x_end=%ld(exp 120) %s\n",
               ocr_at_min, mono_ok ? "OK" : "BAD", hold_ok ? "OK" : "BAD", (long)is_state.pos_steps[0],
               ok ? "PASS" : "FAIL");
    }

    // TEST_D1 & D2: Safe-boundary stop (verifies aborted==1) & Mid-move velocity-linear stop
    {
        memset(&is_state, 0, sizeof(is_state));
        memset(test_ring, 0, sizeof(test_ring));
        is_state.ring = test_ring;
        is_state.rate_scale_q8 = IST_SCALE_Q8_ONE;
        is_state.blk_count = 2;
        test_ring[0].record_count = 3; test_ring[0].flags = IST_FLAG_SAFE_PAUSE_END;
        for (uint8_t r = 0; r < 3; ++r) test_ring[0].records[r][0] = 4;
        test_ring[1].record_count = 3; test_ring[1].flags = IST_FLAG_LAST_BLOCK;
        for (uint8_t r = 0; r < 3; ++r) test_ring[1].records[r][0] = 9;
        is_playback_isr_step();
        is_playback_request_stop();
        uint16_t guard = 0;
        while (!is_state.done && guard++ < 100) is_playback_isr_step();
        bool d1_ok = is_state.done && (is_state.aborted == 1) && (is_state.rd_blk == 1) && (is_state.pos_steps[0] == 12);
        printf("TEST_D1 safe-boundary stop: rd=%u(exp 1) x=%ld(exp 12) aborted=%u(exp 1) %s\n",
               is_state.rd_blk, (long)is_state.pos_steps[0], is_state.aborted, d1_ok ? "PASS" : "FAIL");

        memset(&is_state, 0, sizeof(is_state));
        memset(test_ring, 0, sizeof(test_ring));
        is_state.ring = test_ring;
        is_state.rate_scale_q8 = IST_SCALE_Q8_ONE;
        is_state.blk_count = 1;
        test_ring[0].record_count = 6; test_ring[0].flags = 0;
        for (uint8_t r = 0; r < 6; ++r) test_ring[0].records[r][0] = 20;
        is_playback_isr_step();
        uint16_t prev_ocr = OCR1A;
        bool mono_ok = (prev_ocr == 100);
        is_playback_request_stop();
        for (uint8_t idx = 1; idx < IST_RAMP_STEPS; ++idx) {
            is_set_ramp_idx(idx);
            is_playback_isr_step();
            if (OCR1A < prev_ocr) mono_ok = false;
            prev_ocr = OCR1A;
        }
        bool d2_ok = mono_ok && (prev_ocr == 4000) && (is_state.rate_scale_q8 == 10240);
        printf("TEST_D2 mid-move vel-linear stop: ocr100->%u(exp 4000) scale=%u %s\n",
               prev_ocr, is_state.rate_scale_q8, d2_ok ? "PASS" : "FAIL");
    }

    printf("DONE\n");
    cli();
    sleep_cpu();
    return 0;
}
