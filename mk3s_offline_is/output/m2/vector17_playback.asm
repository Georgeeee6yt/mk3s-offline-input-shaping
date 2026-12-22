00027ae2 <__vector_17>:
//  step_events_completed reaches block->decelerate_after after which it decelerates until the trapezoid generator is reset.
//  The slope of acceleration is calculated using v = u + at where t is the accumulated timer values of the steps so far.

// "The Stepper Driver Interrupt" - This timer interrupt is the workhorse.
// It pops blocks from the block_buffer and executes them by pulsing the stepper pins appropriately.
ISR(TIMER1_COMPA_vect) {
   27ae2:	1f 92       	push	r1
   27ae4:	0f 92       	push	r0
   27ae6:	0f b6       	in	r0, 0x3f	; 63
   27ae8:	0f 92       	push	r0
   27aea:	11 24       	eor	r1, r1
   27aec:	0b b6       	in	r0, 0x3b	; 59
   27aee:	0f 92       	push	r0
   27af0:	6f 92       	push	r6
   27af2:	7f 92       	push	r7
   27af4:	8f 92       	push	r8
   27af6:	cf 92       	push	r12
   27af8:	df 92       	push	r13
   27afa:	ef 92       	push	r14
   27afc:	ff 92       	push	r15
   27afe:	0f 93       	push	r16
   27b00:	1f 93       	push	r17
   27b02:	2f 93       	push	r18
   27b04:	3f 93       	push	r19
   27b06:	4f 93       	push	r20
   27b08:	5f 93       	push	r21
   27b0a:	6f 93       	push	r22
   27b0c:	7f 93       	push	r23
   27b0e:	8f 93       	push	r24
   27b10:	9f 93       	push	r25
   27b12:	af 93       	push	r26
   27b14:	bf 93       	push	r27
   27b16:	cf 93       	push	r28
   27b18:	df 93       	push	r29
   27b1a:	ef 93       	push	r30
   27b1c:	ff 93       	push	r31
	uint16_t sp = SPL + 256 * SPH;
	if (sp < SP_min) SP_min = sp;
#endif //DEBUG_STACK_MONITOR

#ifdef IS_OFFLINE_PLAYBACK
    if (is_playback_active) {
   27b1e:	80 91 46 06 	lds	r24, 0x0646	; 0x800646 <is_playback_active>
   27b22:	88 23       	and	r24, r24
   27b24:	09 f4       	brne	.+2      	; 0x27b28 <__vector_17+0x46>
   27b26:	a9 c2       	rjmp	.+1362   	; 0x2807a <__vector_17+0x598>
    }
}

void is_playback_isr_step(void) {
    // Emit sub-steps for the active slot (1 step normally, 2 steps when M > 20)
    if (is_state.steps_left > 0) {
   27b28:	90 91 97 05 	lds	r25, 0x0597	; 0x800597 <is_state+0xf>
   27b2c:	99 23       	and	r25, r25
   27b2e:	09 f4       	brne	.+2      	; 0x27b32 <__vector_17+0x50>
   27b30:	40 c0       	rjmp	.+128    	; 0x27bb2 <__vector_17+0xd0>
        uint8_t m = is_state.major_m;
   27b32:	80 91 96 05 	lds	r24, 0x0596	; 0x800596 <is_state+0xe>
        uint8_t loops = is_state.step_loops;
   27b36:	20 91 98 05 	lds	r18, 0x0598	; 0x800598 <is_state+0x10>
   27b3a:	39 2f       	mov	r19, r25
   27b3c:	29 17       	cp	r18, r25
   27b3e:	08 f4       	brcc	.+2      	; 0x27b42 <__vector_17+0x60>
   27b40:	32 2f       	mov	r19, r18
        if (loops > is_state.steps_left) loops = is_state.steps_left;
        is_state.steps_left = (uint8_t)(is_state.steps_left - loops);
   27b42:	93 1b       	sub	r25, r19
   27b44:	90 93 97 05 	sts	0x0597, r25	; 0x800597 <is_state+0xf>
        for (uint8_t i = 0; i < loops; ++i) {
   27b48:	20 e0       	ldi	r18, 0x00	; 0
    uint8_t ax_acc;

    ax_acc = (uint8_t)(is_state.acc[0] + is_state.abs_d[0]);
    if (ax_acc >= m) {
        ax_acc -= m;
        IS_STEP_HI(X_STEP_PIN, 0);
   27b4a:	41 e0       	ldi	r20, 0x01	; 1
    is_state.acc[0] = ax_acc;

    ax_acc = (uint8_t)(is_state.acc[1] + is_state.abs_d[1]);
    if (ax_acc >= m) {
        ax_acc -= m;
        IS_STEP_HI(Y_STEP_PIN, 0);
   27b4c:	52 e0       	ldi	r21, 0x02	; 2
    is_state.acc[1] = ax_acc;

    ax_acc = (uint8_t)(is_state.acc[2] + is_state.abs_d[2]);
    if (ax_acc >= m) {
        ax_acc -= m;
        IS_STEP_HI(Z_STEP_PIN, 0);
   27b4e:	64 e0       	ldi	r22, 0x04	; 4
    is_state.acc[2] = ax_acc;

    ax_acc = (uint8_t)(is_state.acc[3] + is_state.abs_d[3]);
    if (ax_acc >= m) {
        ax_acc -= m;
        IS_STEP_HI(E0_STEP_PIN, 0);
   27b50:	78 e0       	ldi	r23, 0x08	; 8
    if (is_state.steps_left > 0) {
        uint8_t m = is_state.major_m;
        uint8_t loops = is_state.step_loops;
        if (loops > is_state.steps_left) loops = is_state.steps_left;
        is_state.steps_left = (uint8_t)(is_state.steps_left - loops);
        for (uint8_t i = 0; i < loops; ++i) {
   27b52:	23 17       	cp	r18, r19
   27b54:	71 f1       	breq	.+92     	; 0x27bb2 <__vector_17+0xd0>
}

static inline void is_emit_one_substep(uint8_t m) {
    uint8_t ax_acc;

    ax_acc = (uint8_t)(is_state.acc[0] + is_state.abs_d[0]);
   27b56:	90 91 92 05 	lds	r25, 0x0592	; 0x800592 <is_state+0xa>
   27b5a:	e0 91 8e 05 	lds	r30, 0x058E	; 0x80058e <is_state+0x6>
   27b5e:	9e 0f       	add	r25, r30
    if (ax_acc >= m) {
   27b60:	98 17       	cp	r25, r24
   27b62:	10 f0       	brcs	.+4      	; 0x27b68 <__vector_17+0x86>
        ax_acc -= m;
   27b64:	98 1b       	sub	r25, r24
        IS_STEP_HI(X_STEP_PIN, 0);
   27b66:	46 b9       	out	0x06, r20	; 6
        IS_STEP_LO(X_STEP_PIN, 0);
    }
    is_state.acc[0] = ax_acc;
   27b68:	90 93 92 05 	sts	0x0592, r25	; 0x800592 <is_state+0xa>

    ax_acc = (uint8_t)(is_state.acc[1] + is_state.abs_d[1]);
   27b6c:	90 91 93 05 	lds	r25, 0x0593	; 0x800593 <is_state+0xb>
   27b70:	e0 91 8f 05 	lds	r30, 0x058F	; 0x80058f <is_state+0x7>
   27b74:	9e 0f       	add	r25, r30
    if (ax_acc >= m) {
   27b76:	98 17       	cp	r25, r24
   27b78:	10 f0       	brcs	.+4      	; 0x27b7e <__vector_17+0x9c>
        ax_acc -= m;
   27b7a:	98 1b       	sub	r25, r24
        IS_STEP_HI(Y_STEP_PIN, 0);
   27b7c:	56 b9       	out	0x06, r21	; 6
        IS_STEP_LO(Y_STEP_PIN, 0);
    }
    is_state.acc[1] = ax_acc;
   27b7e:	90 93 93 05 	sts	0x0593, r25	; 0x800593 <is_state+0xb>

    ax_acc = (uint8_t)(is_state.acc[2] + is_state.abs_d[2]);
   27b82:	90 91 94 05 	lds	r25, 0x0594	; 0x800594 <is_state+0xc>
   27b86:	e0 91 90 05 	lds	r30, 0x0590	; 0x800590 <is_state+0x8>
   27b8a:	9e 0f       	add	r25, r30
    if (ax_acc >= m) {
   27b8c:	98 17       	cp	r25, r24
   27b8e:	10 f0       	brcs	.+4      	; 0x27b94 <__vector_17+0xb2>
        ax_acc -= m;
   27b90:	98 1b       	sub	r25, r24
        IS_STEP_HI(Z_STEP_PIN, 0);
   27b92:	66 b9       	out	0x06, r22	; 6
        IS_STEP_LO(Z_STEP_PIN, 0);
    }
    is_state.acc[2] = ax_acc;
   27b94:	90 93 94 05 	sts	0x0594, r25	; 0x800594 <is_state+0xc>

    ax_acc = (uint8_t)(is_state.acc[3] + is_state.abs_d[3]);
   27b98:	90 91 95 05 	lds	r25, 0x0595	; 0x800595 <is_state+0xd>
   27b9c:	e0 91 91 05 	lds	r30, 0x0591	; 0x800591 <is_state+0x9>
   27ba0:	9e 0f       	add	r25, r30
    if (ax_acc >= m) {
   27ba2:	98 17       	cp	r25, r24
   27ba4:	10 f0       	brcs	.+4      	; 0x27baa <__vector_17+0xc8>
        ax_acc -= m;
   27ba6:	98 1b       	sub	r25, r24
        IS_STEP_HI(E0_STEP_PIN, 0);
   27ba8:	76 b9       	out	0x06, r23	; 6
        IS_STEP_LO(E0_STEP_PIN, 0);
    }
    is_state.acc[3] = ax_acc;
   27baa:	90 93 95 05 	sts	0x0595, r25	; 0x800595 <is_state+0xd>
    if (is_state.steps_left > 0) {
        uint8_t m = is_state.major_m;
        uint8_t loops = is_state.step_loops;
        if (loops > is_state.steps_left) loops = is_state.steps_left;
        is_state.steps_left = (uint8_t)(is_state.steps_left - loops);
        for (uint8_t i = 0; i < loops; ++i) {
   27bae:	2f 5f       	subi	r18, 0xFF	; 255
   27bb0:	d0 cf       	rjmp	.-96     	; 0x27b52 <__vector_17+0x70>
            is_emit_one_substep(m);
        }
    }

    // If current 1 ms slot finished, load the next record
    if (is_state.steps_left == 0) {
   27bb2:	80 91 97 05 	lds	r24, 0x0597	; 0x800597 <is_state+0xf>
   27bb6:	81 11       	cpse	r24, r1
   27bb8:	14 c0       	rjmp	.+40     	; 0x27be2 <__vector_17+0x100>
            is_state.slot_ticks = 2000;
            is_state.slot_rem = 0;
            return;
        }

        IstDataBlock *blk = &is_state.ring[is_state.rd_blk];
   27bba:	40 91 88 05 	lds	r20, 0x0588	; 0x800588 <is_state>
   27bbe:	50 91 89 05 	lds	r21, 0x0589	; 0x800589 <is_state+0x1>
    is_state.acc[3] = ax_acc;
}

static inline void is_load_next_record(void) {
    for (;;) {
        if (is_state.blk_count == 0) {
   27bc2:	80 91 8c 05 	lds	r24, 0x058C	; 0x80058c <is_state+0x4>
   27bc6:	81 11       	cpse	r24, r1
   27bc8:	5e c0       	rjmp	.+188    	; 0x27c86 <__vector_17+0x1a4>
            // Buffer empty: wait 1 ms without losing steps
            is_state.major_m = 0;
   27bca:	10 92 96 05 	sts	0x0596, r1	; 0x800596 <is_state+0xe>
            is_state.steps_left = 0;
   27bce:	10 92 97 05 	sts	0x0597, r1	; 0x800597 <is_state+0xf>
            is_state.slot_ticks = 2000;
   27bd2:	80 ed       	ldi	r24, 0xD0	; 208
   27bd4:	97 e0       	ldi	r25, 0x07	; 7
   27bd6:	90 93 9a 05 	sts	0x059A, r25	; 0x80059a <is_state+0x12>
   27bda:	80 93 99 05 	sts	0x0599, r24	; 0x800599 <is_state+0x11>
            is_state.slot_rem = 0;
   27bde:	10 92 9b 05 	sts	0x059B, r1	; 0x80059b <is_state+0x13>
    if (is_state.steps_left == 0) {
        is_load_next_record();
    }

    // Schedule next Timer1 compare match with exact remainder spreading (2000 ticks/ms)
    uint16_t ticks = is_state.slot_ticks;
   27be2:	a0 91 99 05 	lds	r26, 0x0599	; 0x800599 <is_state+0x11>
   27be6:	b0 91 9a 05 	lds	r27, 0x059A	; 0x80059a <is_state+0x12>
    if (is_state.slot_rem > 0) {
   27bea:	80 91 9b 05 	lds	r24, 0x059B	; 0x80059b <is_state+0x13>
   27bee:	88 23       	and	r24, r24
   27bf0:	21 f0       	breq	.+8      	; 0x27bfa <__vector_17+0x118>
        ticks++;
   27bf2:	11 96       	adiw	r26, 0x01	; 1
        is_state.slot_rem--;
   27bf4:	81 50       	subi	r24, 0x01	; 1
   27bf6:	80 93 9b 05 	sts	0x059B, r24	; 0x80059b <is_state+0x13>
    }
    uint8_t scale = is_state.rate_scale_q4;
   27bfa:	20 91 9d 05 	lds	r18, 0x059D	; 0x80059d <is_state+0x15>
    if (scale != 16) {
   27bfe:	20 31       	cpi	r18, 0x10	; 16
   27c00:	59 f0       	breq	.+22     	; 0x27c18 <__vector_17+0x136>
        ticks = (uint16_t)(((uint32_t)ticks * scale) >> 4);
   27c02:	30 e0       	ldi	r19, 0x00	; 0
   27c04:	0f 94 4a c5 	call	0x38a94	; 0x38a94 <__umulhisi3>
   27c08:	04 e0       	ldi	r16, 0x04	; 4
   27c0a:	96 95       	lsr	r25
   27c0c:	87 95       	ror	r24
   27c0e:	77 95       	ror	r23
   27c10:	67 95       	ror	r22
   27c12:	0a 95       	dec	r16
   27c14:	d1 f7       	brne	.-12     	; 0x27c0a <__vector_17+0x128>
   27c16:	db 01       	movw	r26, r22
    }
    OCR1A = ticks;
   27c18:	b0 93 89 00 	sts	0x0089, r27	; 0x800089 <__TEXT_REGION_LENGTH__+0x7c2089>
   27c1c:	a0 93 88 00 	sts	0x0088, r26	; 0x800088 <__TEXT_REGION_LENGTH__+0x7c2088>
#endif
    }

  // Don't run the ISR faster than possible
  // Is there a 8us time left before the next interrupt triggers?
  if (OCR1A < TCNT1 + 16) {
   27c20:	20 91 88 00 	lds	r18, 0x0088	; 0x800088 <__TEXT_REGION_LENGTH__+0x7c2088>
   27c24:	30 91 89 00 	lds	r19, 0x0089	; 0x800089 <__TEXT_REGION_LENGTH__+0x7c2089>
   27c28:	80 91 84 00 	lds	r24, 0x0084	; 0x800084 <__TEXT_REGION_LENGTH__+0x7c2084>
   27c2c:	90 91 85 00 	lds	r25, 0x0085	; 0x800085 <__TEXT_REGION_LENGTH__+0x7c2085>
   27c30:	40 96       	adiw	r24, 0x10	; 16
   27c32:	28 17       	cp	r18, r24
   27c34:	39 07       	cpc	r19, r25
   27c36:	48 f4       	brcc	.+18     	; 0x27c4a <__vector_17+0x168>
      // Beep, the beeper will be cleared at the stepper_timer_overflow() called from the main thread.
      WRITE(BEEPER, HIGH);
    }
#endif
    // Fix the next interrupt to be executed after 8us from now.
    OCR1A = TCNT1 + 16;
   27c38:	80 91 84 00 	lds	r24, 0x0084	; 0x800084 <__TEXT_REGION_LENGTH__+0x7c2084>
   27c3c:	90 91 85 00 	lds	r25, 0x0085	; 0x800085 <__TEXT_REGION_LENGTH__+0x7c2085>
   27c40:	40 96       	adiw	r24, 0x10	; 16
   27c42:	90 93 89 00 	sts	0x0089, r25	; 0x800089 <__TEXT_REGION_LENGTH__+0x7c2089>
   27c46:	80 93 88 00 	sts	0x0088, r24	; 0x800088 <__TEXT_REGION_LENGTH__+0x7c2088>
  }
}
   27c4a:	ff 91       	pop	r31
   27c4c:	ef 91       	pop	r30
   27c4e:	df 91       	pop	r29
   27c50:	cf 91       	pop	r28
   27c52:	bf 91       	pop	r27
   27c54:	af 91       	pop	r26
   27c56:	9f 91       	pop	r25
   27c58:	8f 91       	pop	r24
   27c5a:	7f 91       	pop	r23
   27c5c:	6f 91       	pop	r22
   27c5e:	5f 91       	pop	r21
   27c60:	4f 91       	pop	r20
   27c62:	3f 91       	pop	r19
   27c64:	2f 91       	pop	r18
   27c66:	1f 91       	pop	r17
   27c68:	0f 91       	pop	r16
   27c6a:	ff 90       	pop	r15
   27c6c:	ef 90       	pop	r14
   27c6e:	df 90       	pop	r13
   27c70:	cf 90       	pop	r12
   27c72:	8f 90       	pop	r8
   27c74:	7f 90       	pop	r7
   27c76:	6f 90       	pop	r6
   27c78:	0f 90       	pop	r0
   27c7a:	0b be       	out	0x3b, r0	; 59
   27c7c:	0f 90       	pop	r0
   27c7e:	0f be       	out	0x3f, r0	; 63
   27c80:	0f 90       	pop	r0
   27c82:	1f 90       	pop	r1
   27c84:	18 95       	reti
