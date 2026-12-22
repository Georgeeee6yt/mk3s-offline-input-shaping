00027ee8 <__vector_17>:
   27ee8:	1f 92       	push	r1
   27eea:	0f 92       	push	r0
   27eec:	0f b6       	in	r0, 0x3f	; 63
   27eee:	0f 92       	push	r0
   27ef0:	11 24       	eor	r1, r1
   27ef2:	0b b6       	in	r0, 0x3b	; 59
   27ef4:	0f 92       	push	r0
   27ef6:	6f 92       	push	r6
   27ef8:	7f 92       	push	r7
   27efa:	8f 92       	push	r8
   27efc:	cf 92       	push	r12
   27efe:	df 92       	push	r13
   27f00:	ef 92       	push	r14
   27f02:	ff 92       	push	r15
   27f04:	0f 93       	push	r16
   27f06:	1f 93       	push	r17
   27f08:	2f 93       	push	r18
   27f0a:	3f 93       	push	r19
   27f0c:	4f 93       	push	r20
   27f0e:	5f 93       	push	r21
   27f10:	6f 93       	push	r22
   27f12:	7f 93       	push	r23
   27f14:	8f 93       	push	r24
   27f16:	9f 93       	push	r25
   27f18:	af 93       	push	r26
   27f1a:	bf 93       	push	r27
   27f1c:	cf 93       	push	r28
   27f1e:	df 93       	push	r29
   27f20:	ef 93       	push	r30
   27f22:	ff 93       	push	r31
   27f24:	80 91 af 10 	lds	r24, 0x10AF	; 0x8010af <is_playback_active>
   27f28:	88 23       	and	r24, r24
   27f2a:	09 f4       	brne	.+2      	; 0x27f2e <__vector_17+0x46>
   27f2c:	bb c2       	rjmp	.+1398   	; 0x284a4 <__vector_17+0x5bc>
   27f2e:	90 91 b8 03 	lds	r25, 0x03B8	; 0x8003b8 <is_state+0xf>
   27f32:	99 23       	and	r25, r25
   27f34:	09 f4       	brne	.+2      	; 0x27f38 <__vector_17+0x50>
   27f36:	40 c0       	rjmp	.+128    	; 0x27fb8 <__vector_17+0xd0>
   27f38:	80 91 b7 03 	lds	r24, 0x03B7	; 0x8003b7 <is_state+0xe>
   27f3c:	20 91 b9 03 	lds	r18, 0x03B9	; 0x8003b9 <is_state+0x10>
   27f40:	39 2f       	mov	r19, r25
   27f42:	29 17       	cp	r18, r25
   27f44:	08 f4       	brcc	.+2      	; 0x27f48 <__vector_17+0x60>
   27f46:	32 2f       	mov	r19, r18
   27f48:	93 1b       	sub	r25, r19
   27f4a:	90 93 b8 03 	sts	0x03B8, r25	; 0x8003b8 <is_state+0xf>
   27f4e:	20 e0       	ldi	r18, 0x00	; 0
   27f50:	41 e0       	ldi	r20, 0x01	; 1
   27f52:	52 e0       	ldi	r21, 0x02	; 2
   27f54:	64 e0       	ldi	r22, 0x04	; 4
   27f56:	78 e0       	ldi	r23, 0x08	; 8
   27f58:	23 17       	cp	r18, r19
   27f5a:	71 f1       	breq	.+92     	; 0x27fb8 <__vector_17+0xd0>
   27f5c:	90 91 b3 03 	lds	r25, 0x03B3	; 0x8003b3 <is_state+0xa>
   27f60:	e0 91 af 03 	lds	r30, 0x03AF	; 0x8003af <is_state+0x6>
   27f64:	9e 0f       	add	r25, r30
   27f66:	98 17       	cp	r25, r24
   27f68:	10 f0       	brcs	.+4      	; 0x27f6e <__vector_17+0x86>
   27f6a:	98 1b       	sub	r25, r24
   27f6c:	46 b9       	out	0x06, r20	; 6
   27f6e:	90 93 b3 03 	sts	0x03B3, r25	; 0x8003b3 <is_state+0xa>
   27f72:	90 91 b4 03 	lds	r25, 0x03B4	; 0x8003b4 <is_state+0xb>
   27f76:	e0 91 b0 03 	lds	r30, 0x03B0	; 0x8003b0 <is_state+0x7>
   27f7a:	9e 0f       	add	r25, r30
   27f7c:	98 17       	cp	r25, r24
   27f7e:	10 f0       	brcs	.+4      	; 0x27f84 <__vector_17+0x9c>
   27f80:	98 1b       	sub	r25, r24
   27f82:	56 b9       	out	0x06, r21	; 6
   27f84:	90 93 b4 03 	sts	0x03B4, r25	; 0x8003b4 <is_state+0xb>
   27f88:	90 91 b5 03 	lds	r25, 0x03B5	; 0x8003b5 <is_state+0xc>
   27f8c:	e0 91 b1 03 	lds	r30, 0x03B1	; 0x8003b1 <is_state+0x8>
   27f90:	9e 0f       	add	r25, r30
   27f92:	98 17       	cp	r25, r24
   27f94:	10 f0       	brcs	.+4      	; 0x27f9a <__vector_17+0xb2>
   27f96:	98 1b       	sub	r25, r24
   27f98:	66 b9       	out	0x06, r22	; 6
   27f9a:	90 93 b5 03 	sts	0x03B5, r25	; 0x8003b5 <is_state+0xc>
   27f9e:	90 91 b6 03 	lds	r25, 0x03B6	; 0x8003b6 <is_state+0xd>
   27fa2:	e0 91 b2 03 	lds	r30, 0x03B2	; 0x8003b2 <is_state+0x9>
   27fa6:	9e 0f       	add	r25, r30
   27fa8:	98 17       	cp	r25, r24
   27faa:	10 f0       	brcs	.+4      	; 0x27fb0 <__vector_17+0xc8>
   27fac:	98 1b       	sub	r25, r24
   27fae:	76 b9       	out	0x06, r23	; 6
   27fb0:	90 93 b6 03 	sts	0x03B6, r25	; 0x8003b6 <is_state+0xd>
   27fb4:	2f 5f       	subi	r18, 0xFF	; 255
   27fb6:	d0 cf       	rjmp	.-96     	; 0x27f58 <__vector_17+0x70>
   27fb8:	80 91 b8 03 	lds	r24, 0x03B8	; 0x8003b8 <is_state+0xf>
   27fbc:	81 11       	cpse	r24, r1
   27fbe:	91 c0       	rjmp	.+290    	; 0x280e2 <__vector_17+0x1fa>
   27fc0:	40 91 a9 03 	lds	r20, 0x03A9	; 0x8003a9 <is_state>
   27fc4:	50 91 aa 03 	lds	r21, 0x03AA	; 0x8003aa <is_state+0x1>
   27fc8:	80 91 c0 03 	lds	r24, 0x03C0	; 0x8003c0 <is_state+0x17>
   27fcc:	81 11       	cpse	r24, r1
   27fce:	7d c0       	rjmp	.+250    	; 0x280ca <__vector_17+0x1e2>
   27fd0:	80 91 ad 03 	lds	r24, 0x03AD	; 0x8003ad <is_state+0x4>
   27fd4:	88 23       	and	r24, r24
   27fd6:	09 f4       	brne	.+2      	; 0x27fda <__vector_17+0xf2>
   27fd8:	78 c0       	rjmp	.+240    	; 0x280ca <__vector_17+0x1e2>
   27fda:	e0 91 ab 03 	lds	r30, 0x03AB	; 0x8003ab <is_state+0x2>
   27fde:	e3 30       	cpi	r30, 0x03	; 3
   27fe0:	09 f4       	brne	.+2      	; 0x27fe4 <__vector_17+0xfc>
   27fe2:	55 c0       	rjmp	.+170    	; 0x2808e <__vector_17+0x1a6>
   27fe4:	f0 e0       	ldi	r31, 0x00	; 0
   27fe6:	fe 2f       	mov	r31, r30
   27fe8:	ee 27       	eor	r30, r30
   27fea:	ff 0f       	add	r31, r31
   27fec:	e4 0f       	add	r30, r20
   27fee:	f5 1f       	adc	r31, r21
   27ff0:	80 91 ae 03 	lds	r24, 0x03AE	; 0x8003ae <is_state+0x5>
   27ff4:	92 85       	ldd	r25, Z+10	; 0x0a
   27ff6:	89 17       	cp	r24, r25
   27ff8:	08 f0       	brcs	.+2      	; 0x27ffc <__vector_17+0x114>
   27ffa:	4c c0       	rjmp	.+152    	; 0x28094 <__vector_17+0x1ac>
   27ffc:	91 e0       	ldi	r25, 0x01	; 1
   27ffe:	98 0f       	add	r25, r24
   28000:	90 93 ae 03 	sts	0x03AE, r25	; 0x8003ae <is_state+0x5>
   28004:	90 e0       	ldi	r25, 0x00	; 0
   28006:	06 96       	adiw	r24, 0x06	; 6
   28008:	88 0f       	add	r24, r24
   2800a:	99 1f       	adc	r25, r25
   2800c:	88 0f       	add	r24, r24
   2800e:	99 1f       	adc	r25, r25
   28010:	e8 0f       	add	r30, r24
   28012:	f9 1f       	adc	r31, r25
   28014:	83 81       	ldd	r24, Z+3	; 0x03
   28016:	30 81       	ld	r19, Z
   28018:	80 38       	cpi	r24, 0x80	; 128
   2801a:	09 f0       	breq	.+2      	; 0x2801e <__vector_17+0x136>
   2801c:	c1 c0       	rjmp	.+386    	; 0x281a0 <__vector_17+0x2b8>
   2801e:	80 91 f1 03 	lds	r24, 0x03F1	; 0x8003f1 <is_state+0x48>
   28022:	8f 5f       	subi	r24, 0xFF	; 255
   28024:	87 70       	andi	r24, 0x07	; 7
   28026:	90 91 f2 03 	lds	r25, 0x03F2	; 0x8003f2 <is_state+0x49>
   2802a:	89 17       	cp	r24, r25
   2802c:	f9 f0       	breq	.+62     	; 0x2806c <__vector_17+0x184>
   2802e:	21 81       	ldd	r18, Z+1	; 0x01
   28030:	92 81       	ldd	r25, Z+2	; 0x02
   28032:	e0 91 f1 03 	lds	r30, 0x03F1	; 0x8003f1 <is_state+0x48>
   28036:	6e 2f       	mov	r22, r30
   28038:	70 e0       	ldi	r23, 0x00	; 0
   2803a:	fb 01       	movw	r30, r22
   2803c:	ee 0f       	add	r30, r30
   2803e:	ff 1f       	adc	r31, r31
   28040:	e6 0f       	add	r30, r22
   28042:	f7 1f       	adc	r31, r23
   28044:	e7 55       	subi	r30, 0x57	; 87
   28046:	fc 4f       	sbci	r31, 0xFC	; 252
   28048:	30 ab       	std	Z+48, r19	; 0x30
   2804a:	e0 91 f1 03 	lds	r30, 0x03F1	; 0x8003f1 <is_state+0x48>
   2804e:	6e 2f       	mov	r22, r30
   28050:	70 e0       	ldi	r23, 0x00	; 0
   28052:	fb 01       	movw	r30, r22
   28054:	ee 0f       	add	r30, r30
   28056:	ff 1f       	adc	r31, r31
   28058:	e6 0f       	add	r30, r22
   2805a:	f7 1f       	adc	r31, r23
   2805c:	e7 55       	subi	r30, 0x57	; 87
   2805e:	fc 4f       	sbci	r31, 0xFC	; 252
   28060:	79 2f       	mov	r23, r25
   28062:	62 2f       	mov	r22, r18
   28064:	72 ab       	std	Z+50, r23	; 0x32
   28066:	61 ab       	std	Z+49, r22	; 0x31
   28068:	80 93 f1 03 	sts	0x03F1, r24	; 0x8003f1 <is_state+0x48>
   2806c:	3f 3f       	cpi	r19, 0xFF	; 255
   2806e:	09 f0       	breq	.+2      	; 0x28072 <__vector_17+0x18a>
   28070:	ab cf       	rjmp	.-170    	; 0x27fc8 <__vector_17+0xe0>
   28072:	81 e0       	ldi	r24, 0x01	; 1
   28074:	80 93 c2 03 	sts	0x03C2, r24	; 0x8003c2 <is_state+0x19>
   28078:	10 92 b7 03 	sts	0x03B7, r1	; 0x8003b7 <is_state+0xe>
   2807c:	10 92 b8 03 	sts	0x03B8, r1	; 0x8003b8 <is_state+0xf>
   28080:	80 ed       	ldi	r24, 0xD0	; 208
   28082:	97 e0       	ldi	r25, 0x07	; 7
   28084:	90 93 bb 03 	sts	0x03BB, r25	; 0x8003bb <is_state+0x12>
   28088:	80 93 ba 03 	sts	0x03BA, r24	; 0x8003ba <is_state+0x11>
   2808c:	2a c0       	rjmp	.+84     	; 0x280e2 <__vector_17+0x1fa>
   2808e:	e2 ed       	ldi	r30, 0xD2	; 210
   28090:	f5 e0       	ldi	r31, 0x05	; 5
   28092:	ae cf       	rjmp	.-164    	; 0x27ff0 <__vector_17+0x108>
   28094:	20 85       	ldd	r18, Z+8	; 0x08
   28096:	31 85       	ldd	r19, Z+9	; 0x09
   28098:	80 91 ab 03 	lds	r24, 0x03AB	; 0x8003ab <is_state+0x2>
   2809c:	8f 5f       	subi	r24, 0xFF	; 255
   2809e:	83 70       	andi	r24, 0x03	; 3
   280a0:	80 93 ab 03 	sts	0x03AB, r24	; 0x8003ab <is_state+0x2>
   280a4:	80 91 ad 03 	lds	r24, 0x03AD	; 0x8003ad <is_state+0x4>
   280a8:	81 50       	subi	r24, 0x01	; 1
   280aa:	80 93 ad 03 	sts	0x03AD, r24	; 0x8003ad <is_state+0x4>
   280ae:	10 92 ae 03 	sts	0x03AE, r1	; 0x8003ae <is_state+0x5>
   280b2:	c9 01       	movw	r24, r18
   280b4:	99 27       	eor	r25, r25
   280b6:	20 ff       	sbrs	r18, 0
   280b8:	70 c0       	rjmp	.+224    	; 0x2819a <__vector_17+0x2b2>
   280ba:	20 91 c1 03 	lds	r18, 0x03C1	; 0x8003c1 <is_state+0x18>
   280be:	22 23       	and	r18, r18
   280c0:	09 f4       	brne	.+2      	; 0x280c4 <__vector_17+0x1dc>
   280c2:	61 c0       	rjmp	.+194    	; 0x28186 <__vector_17+0x29e>
   280c4:	81 e0       	ldi	r24, 0x01	; 1
   280c6:	80 93 c2 03 	sts	0x03C2, r24	; 0x8003c2 <is_state+0x19>
   280ca:	10 92 b7 03 	sts	0x03B7, r1	; 0x8003b7 <is_state+0xe>
   280ce:	10 92 b8 03 	sts	0x03B8, r1	; 0x8003b8 <is_state+0xf>
   280d2:	80 ed       	ldi	r24, 0xD0	; 208
   280d4:	97 e0       	ldi	r25, 0x07	; 7
   280d6:	90 93 bb 03 	sts	0x03BB, r25	; 0x8003bb <is_state+0x12>
   280da:	80 93 ba 03 	sts	0x03BA, r24	; 0x8003ba <is_state+0x11>
   280de:	10 92 bc 03 	sts	0x03BC, r1	; 0x8003bc <is_state+0x13>
   280e2:	a0 91 ba 03 	lds	r26, 0x03BA	; 0x8003ba <is_state+0x11>
   280e6:	b0 91 bb 03 	lds	r27, 0x03BB	; 0x8003bb <is_state+0x12>
   280ea:	80 91 bc 03 	lds	r24, 0x03BC	; 0x8003bc <is_state+0x13>
   280ee:	88 23       	and	r24, r24
   280f0:	21 f0       	breq	.+8      	; 0x280fa <__vector_17+0x212>
   280f2:	11 96       	adiw	r26, 0x01	; 1
   280f4:	81 50       	subi	r24, 0x01	; 1
   280f6:	80 93 bc 03 	sts	0x03BC, r24	; 0x8003bc <is_state+0x13>
   280fa:	20 91 be 03 	lds	r18, 0x03BE	; 0x8003be <is_state+0x15>
   280fe:	20 31       	cpi	r18, 0x10	; 16
   28100:	59 f0       	breq	.+22     	; 0x28118 <__vector_17+0x230>
   28102:	30 e0       	ldi	r19, 0x00	; 0
   28104:	0f 94 78 c7 	call	0x38ef0	; 0x38ef0 <__umulhisi3>
   28108:	04 e0       	ldi	r16, 0x04	; 4
   2810a:	96 95       	lsr	r25
   2810c:	87 95       	ror	r24
   2810e:	77 95       	ror	r23
   28110:	67 95       	ror	r22
   28112:	0a 95       	dec	r16
   28114:	d1 f7       	brne	.-12     	; 0x2810a <__vector_17+0x222>
   28116:	db 01       	movw	r26, r22
   28118:	b0 93 89 00 	sts	0x0089, r27	; 0x800089 <__TEXT_REGION_LENGTH__+0x7c2089>
   2811c:	a0 93 88 00 	sts	0x0088, r26	; 0x800088 <__TEXT_REGION_LENGTH__+0x7c2088>
   28120:	20 91 88 00 	lds	r18, 0x0088	; 0x800088 <__TEXT_REGION_LENGTH__+0x7c2088>
   28124:	30 91 89 00 	lds	r19, 0x0089	; 0x800089 <__TEXT_REGION_LENGTH__+0x7c2089>
   28128:	80 91 84 00 	lds	r24, 0x0084	; 0x800084 <__TEXT_REGION_LENGTH__+0x7c2084>
   2812c:	90 91 85 00 	lds	r25, 0x0085	; 0x800085 <__TEXT_REGION_LENGTH__+0x7c2085>
   28130:	40 96       	adiw	r24, 0x10	; 16
   28132:	28 17       	cp	r18, r24
   28134:	39 07       	cpc	r19, r25
   28136:	48 f4       	brcc	.+18     	; 0x2814a <__vector_17+0x262>
   28138:	80 91 84 00 	lds	r24, 0x0084	; 0x800084 <__TEXT_REGION_LENGTH__+0x7c2084>
   2813c:	90 91 85 00 	lds	r25, 0x0085	; 0x800085 <__TEXT_REGION_LENGTH__+0x7c2085>
   28140:	40 96       	adiw	r24, 0x10	; 16
   28142:	90 93 89 00 	sts	0x0089, r25	; 0x800089 <__TEXT_REGION_LENGTH__+0x7c2089>
   28146:	80 93 88 00 	sts	0x0088, r24	; 0x800088 <__TEXT_REGION_LENGTH__+0x7c2088>
   2814a:	ff 91       	pop	r31
   2814c:	ef 91       	pop	r30
   2814e:	df 91       	pop	r29
   28150:	cf 91       	pop	r28
   28152:	bf 91       	pop	r27
   28154:	af 91       	pop	r26
   28156:	9f 91       	pop	r25
   28158:	8f 91       	pop	r24
   2815a:	7f 91       	pop	r23
   2815c:	6f 91       	pop	r22
   2815e:	5f 91       	pop	r21
   28160:	4f 91       	pop	r20
   28162:	3f 91       	pop	r19
   28164:	2f 91       	pop	r18
   28166:	1f 91       	pop	r17
   28168:	0f 91       	pop	r16
   2816a:	ff 90       	pop	r15
   2816c:	ef 90       	pop	r14
   2816e:	df 90       	pop	r13
   28170:	cf 90       	pop	r12
   28172:	8f 90       	pop	r8
   28174:	7f 90       	pop	r7
   28176:	6f 90       	pop	r6
   28178:	0f 90       	pop	r0
   2817a:	0b be       	out	0x3b, r0	; 59
   2817c:	0f 90       	pop	r0
   2817e:	0f be       	out	0x3f, r0	; 63
   28180:	0f 90       	pop	r0
   28182:	1f 90       	pop	r1
   28184:	18 95       	reti
   28186:	20 91 bf 03 	lds	r18, 0x03BF	; 0x8003bf <is_state+0x16>
   2818a:	22 23       	and	r18, r18
   2818c:	31 f0       	breq	.+12     	; 0x2819a <__vector_17+0x2b2>
   2818e:	81 e0       	ldi	r24, 0x01	; 1
   28190:	80 93 c0 03 	sts	0x03C0, r24	; 0x8003c0 <is_state+0x17>
   28194:	10 92 bf 03 	sts	0x03BF, r1	; 0x8003bf <is_state+0x16>
   28198:	98 cf       	rjmp	.-208    	; 0x280ca <__vector_17+0x1e2>
   2819a:	81 fd       	sbrc	r24, 1
   2819c:	93 cf       	rjmp	.-218    	; 0x280c4 <__vector_17+0x1dc>
   2819e:	14 cf       	rjmp	.-472    	; 0x27fc8 <__vector_17+0xe0>
   281a0:	a1 81       	ldd	r26, Z+1	; 0x01
   281a2:	e2 81       	ldd	r30, Z+2	; 0x02
   281a4:	40 91 c3 03 	lds	r20, 0x03C3	; 0x8003c3 <is_state+0x1a>
   281a8:	50 91 c4 03 	lds	r21, 0x03C4	; 0x8003c4 <is_state+0x1b>
   281ac:	60 91 c5 03 	lds	r22, 0x03C5	; 0x8003c5 <is_state+0x1c>
   281b0:	70 91 c6 03 	lds	r23, 0x03C6	; 0x8003c6 <is_state+0x1d>
   281b4:	c3 2e       	mov	r12, r19
   281b6:	03 2e       	mov	r0, r19
   281b8:	00 0c       	add	r0, r0
   281ba:	dd 08       	sbc	r13, r13
   281bc:	ee 08       	sbc	r14, r14
   281be:	ff 08       	sbc	r15, r15
   281c0:	4c 0d       	add	r20, r12
   281c2:	5d 1d       	adc	r21, r13
   281c4:	6e 1d       	adc	r22, r14
   281c6:	7f 1d       	adc	r23, r15
   281c8:	40 93 c3 03 	sts	0x03C3, r20	; 0x8003c3 <is_state+0x1a>
   281cc:	50 93 c4 03 	sts	0x03C4, r21	; 0x8003c4 <is_state+0x1b>
   281d0:	60 93 c5 03 	sts	0x03C5, r22	; 0x8003c5 <is_state+0x1c>
   281d4:	70 93 c6 03 	sts	0x03C6, r23	; 0x8003c6 <is_state+0x1d>
   281d8:	ca 2e       	mov	r12, r26
   281da:	0a 2e       	mov	r0, r26
   281dc:	00 0c       	add	r0, r0
   281de:	dd 08       	sbc	r13, r13
   281e0:	ee 08       	sbc	r14, r14
   281e2:	ff 08       	sbc	r15, r15
   281e4:	40 91 c7 03 	lds	r20, 0x03C7	; 0x8003c7 <is_state+0x1e>
   281e8:	50 91 c8 03 	lds	r21, 0x03C8	; 0x8003c8 <is_state+0x1f>
   281ec:	60 91 c9 03 	lds	r22, 0x03C9	; 0x8003c9 <is_state+0x20>
   281f0:	70 91 ca 03 	lds	r23, 0x03CA	; 0x8003ca <is_state+0x21>
   281f4:	4c 0d       	add	r20, r12
   281f6:	5d 1d       	adc	r21, r13
   281f8:	6e 1d       	adc	r22, r14
   281fa:	7f 1d       	adc	r23, r15
   281fc:	40 93 c7 03 	sts	0x03C7, r20	; 0x8003c7 <is_state+0x1e>
   28200:	50 93 c8 03 	sts	0x03C8, r21	; 0x8003c8 <is_state+0x1f>
   28204:	60 93 c9 03 	sts	0x03C9, r22	; 0x8003c9 <is_state+0x20>
   28208:	70 93 ca 03 	sts	0x03CA, r23	; 0x8003ca <is_state+0x21>
   2820c:	c8 2e       	mov	r12, r24
   2820e:	08 2e       	mov	r0, r24
   28210:	00 0c       	add	r0, r0
   28212:	dd 08       	sbc	r13, r13
   28214:	ee 08       	sbc	r14, r14
   28216:	ff 08       	sbc	r15, r15
   28218:	40 91 cb 03 	lds	r20, 0x03CB	; 0x8003cb <is_state+0x22>
   2821c:	50 91 cc 03 	lds	r21, 0x03CC	; 0x8003cc <is_state+0x23>
   28220:	60 91 cd 03 	lds	r22, 0x03CD	; 0x8003cd <is_state+0x24>
   28224:	70 91 ce 03 	lds	r23, 0x03CE	; 0x8003ce <is_state+0x25>
   28228:	4c 0d       	add	r20, r12
   2822a:	5d 1d       	adc	r21, r13
   2822c:	6e 1d       	adc	r22, r14
   2822e:	7f 1d       	adc	r23, r15
   28230:	40 93 cb 03 	sts	0x03CB, r20	; 0x8003cb <is_state+0x22>
   28234:	50 93 cc 03 	sts	0x03CC, r21	; 0x8003cc <is_state+0x23>
   28238:	60 93 cd 03 	sts	0x03CD, r22	; 0x8003cd <is_state+0x24>
   2823c:	70 93 ce 03 	sts	0x03CE, r23	; 0x8003ce <is_state+0x25>
   28240:	ce 2e       	mov	r12, r30
   28242:	0e 2e       	mov	r0, r30
   28244:	00 0c       	add	r0, r0
   28246:	dd 08       	sbc	r13, r13
   28248:	ee 08       	sbc	r14, r14
   2824a:	ff 08       	sbc	r15, r15
   2824c:	40 91 cf 03 	lds	r20, 0x03CF	; 0x8003cf <is_state+0x26>
   28250:	50 91 d0 03 	lds	r21, 0x03D0	; 0x8003d0 <is_state+0x27>
   28254:	60 91 d1 03 	lds	r22, 0x03D1	; 0x8003d1 <is_state+0x28>
   28258:	70 91 d2 03 	lds	r23, 0x03D2	; 0x8003d2 <is_state+0x29>
   2825c:	4c 0d       	add	r20, r12
   2825e:	5d 1d       	adc	r21, r13
   28260:	6e 1d       	adc	r22, r14
   28262:	7f 1d       	adc	r23, r15
   28264:	40 93 cf 03 	sts	0x03CF, r20	; 0x8003cf <is_state+0x26>
   28268:	50 93 d0 03 	sts	0x03D0, r21	; 0x8003d0 <is_state+0x27>
   2826c:	60 93 d1 03 	sts	0x03D1, r22	; 0x8003d1 <is_state+0x28>
   28270:	70 93 d2 03 	sts	0x03D2, r23	; 0x8003d2 <is_state+0x29>
   28274:	08 2e       	mov	r0, r24
   28276:	00 0c       	add	r0, r0
   28278:	99 0b       	sbc	r25, r25
   2827a:	60 91 d3 03 	lds	r22, 0x03D3	; 0x8003d3 <is_state+0x2a>
   2827e:	70 91 d4 03 	lds	r23, 0x03D4	; 0x8003d4 <is_state+0x2b>
   28282:	40 91 d5 03 	lds	r20, 0x03D5	; 0x8003d5 <is_state+0x2c>
   28286:	50 91 d6 03 	lds	r21, 0x03D6	; 0x8003d6 <is_state+0x2d>
   2828a:	64 1b       	sub	r22, r20
   2828c:	75 0b       	sbc	r23, r21
   2828e:	16 16       	cp	r1, r22
   28290:	17 06       	cpc	r1, r23
   28292:	0c f0       	brlt	.+2      	; 0x28296 <__vector_17+0x3ae>
   28294:	a7 c0       	rjmp	.+334    	; 0x283e4 <__vector_17+0x4fc>
   28296:	01 96       	adiw	r24, 0x01	; 1
   28298:	4f 5f       	subi	r20, 0xFF	; 255
   2829a:	5f 4f       	sbci	r21, 0xFF	; 255
   2829c:	50 93 d6 03 	sts	0x03D6, r21	; 0x8003d6 <is_state+0x2d>
   282a0:	40 93 d5 03 	sts	0x03D5, r20	; 0x8003d5 <is_state+0x2c>
   282a4:	40 91 cc 08 	lds	r20, 0x08CC	; 0x8008cc <babystepsTodo+0x4>
   282a8:	50 91 cd 08 	lds	r21, 0x08CD	; 0x8008cd <babystepsTodo+0x5>
   282ac:	14 16       	cp	r1, r20
   282ae:	15 06       	cpc	r1, r21
   282b0:	0c f0       	brlt	.+2      	; 0x282b4 <__vector_17+0x3cc>
   282b2:	9f c0       	rjmp	.+318    	; 0x283f2 <__vector_17+0x50a>
   282b4:	01 96       	adiw	r24, 0x01	; 1
   282b6:	60 91 d7 03 	lds	r22, 0x03D7	; 0x8003d7 <is_state+0x2e>
   282ba:	70 91 d8 03 	lds	r23, 0x03D8	; 0x8003d8 <is_state+0x2f>
   282be:	6f 5f       	subi	r22, 0xFF	; 255
   282c0:	7f 4f       	sbci	r23, 0xFF	; 255
   282c2:	70 93 d8 03 	sts	0x03D8, r23	; 0x8003d8 <is_state+0x2f>
   282c6:	60 93 d7 03 	sts	0x03D7, r22	; 0x8003d7 <is_state+0x2e>
   282ca:	41 50       	subi	r20, 0x01	; 1
   282cc:	51 09       	sbc	r21, r1
   282ce:	50 93 cd 08 	sts	0x08CD, r21	; 0x8008cd <babystepsTodo+0x5>
   282d2:	40 93 cc 08 	sts	0x08CC, r20	; 0x8008cc <babystepsTodo+0x4>
   282d6:	80 38       	cpi	r24, 0x80	; 128
   282d8:	91 05       	cpc	r25, r1
   282da:	0c f0       	brlt	.+2      	; 0x282de <__vector_17+0x3f6>
   282dc:	b7 c0       	rjmp	.+366    	; 0x2844c <__vector_17+0x564>
   282de:	23 2f       	mov	r18, r19
   282e0:	22 1f       	adc	r18, r18
   282e2:	22 27       	eor	r18, r18
   282e4:	22 1f       	adc	r18, r18
   282e6:	a7 fd       	sbrc	r26, 7
   282e8:	22 60       	ori	r18, 0x02	; 2
   282ea:	97 fd       	sbrc	r25, 7
   282ec:	24 60       	ori	r18, 0x04	; 4
   282ee:	e7 fd       	sbrc	r30, 7
   282f0:	28 60       	ori	r18, 0x08	; 8
   282f2:	40 91 bd 03 	lds	r20, 0x03BD	; 0x8003bd <is_state+0x14>
   282f6:	42 17       	cp	r20, r18
   282f8:	39 f1       	breq	.+78     	; 0x28348 <__vector_17+0x460>
   282fa:	42 27       	eor	r20, r18
   282fc:	40 ff       	sbrs	r20, 0
   282fe:	07 c0       	rjmp	.+14     	; 0x2830e <__vector_17+0x426>
   28300:	50 91 0b 01 	lds	r21, 0x010B	; 0x80010b <__TEXT_REGION_LENGTH__+0x7c210b>
   28304:	20 ff       	sbrs	r18, 0
   28306:	b2 c0       	rjmp	.+356    	; 0x2846c <__vector_17+0x584>
   28308:	51 60       	ori	r21, 0x01	; 1
   2830a:	50 93 0b 01 	sts	0x010B, r21	; 0x80010b <__TEXT_REGION_LENGTH__+0x7c210b>
   2830e:	41 ff       	sbrs	r20, 1
   28310:	07 c0       	rjmp	.+14     	; 0x28320 <__vector_17+0x438>
   28312:	50 91 0b 01 	lds	r21, 0x010B	; 0x80010b <__TEXT_REGION_LENGTH__+0x7c210b>
   28316:	21 fd       	sbrc	r18, 1
   28318:	ab c0       	rjmp	.+342    	; 0x28470 <__vector_17+0x588>
   2831a:	52 60       	ori	r21, 0x02	; 2
   2831c:	50 93 0b 01 	sts	0x010B, r21	; 0x80010b <__TEXT_REGION_LENGTH__+0x7c210b>
   28320:	42 ff       	sbrs	r20, 2
   28322:	07 c0       	rjmp	.+14     	; 0x28332 <__vector_17+0x44a>
   28324:	50 91 0b 01 	lds	r21, 0x010B	; 0x80010b <__TEXT_REGION_LENGTH__+0x7c210b>
   28328:	22 ff       	sbrs	r18, 2
   2832a:	a4 c0       	rjmp	.+328    	; 0x28474 <__vector_17+0x58c>
   2832c:	54 60       	ori	r21, 0x04	; 4
   2832e:	50 93 0b 01 	sts	0x010B, r21	; 0x80010b <__TEXT_REGION_LENGTH__+0x7c210b>
   28332:	43 ff       	sbrs	r20, 3
   28334:	07 c0       	rjmp	.+14     	; 0x28344 <__vector_17+0x45c>
   28336:	40 91 0b 01 	lds	r20, 0x010B	; 0x80010b <__TEXT_REGION_LENGTH__+0x7c210b>
   2833a:	23 fd       	sbrc	r18, 3
   2833c:	9d c0       	rjmp	.+314    	; 0x28478 <__vector_17+0x590>
   2833e:	40 64       	ori	r20, 0x40	; 64
   28340:	40 93 0b 01 	sts	0x010B, r20	; 0x80010b <__TEXT_REGION_LENGTH__+0x7c210b>
   28344:	20 93 bd 03 	sts	0x03BD, r18	; 0x8003bd <is_state+0x14>
   28348:	23 2f       	mov	r18, r19
   2834a:	27 fd       	sbrc	r18, 7
   2834c:	21 95       	neg	r18
   2834e:	3a 2f       	mov	r19, r26
   28350:	37 fd       	sbrc	r19, 7
   28352:	31 95       	neg	r19
   28354:	48 2f       	mov	r20, r24
   28356:	97 fd       	sbrc	r25, 7
   28358:	41 95       	neg	r20
   2835a:	8e 2f       	mov	r24, r30
   2835c:	87 fd       	sbrc	r24, 7
   2835e:	81 95       	neg	r24
   28360:	92 2f       	mov	r25, r18
   28362:	23 17       	cp	r18, r19
   28364:	08 f4       	brcc	.+2      	; 0x28368 <__vector_17+0x480>
   28366:	93 2f       	mov	r25, r19
   28368:	54 2f       	mov	r21, r20
   2836a:	49 17       	cp	r20, r25
   2836c:	08 f4       	brcc	.+2      	; 0x28370 <__vector_17+0x488>
   2836e:	59 2f       	mov	r21, r25
   28370:	98 2f       	mov	r25, r24
   28372:	85 17       	cp	r24, r21
   28374:	08 f4       	brcc	.+2      	; 0x28378 <__vector_17+0x490>
   28376:	95 2f       	mov	r25, r21
   28378:	20 93 af 03 	sts	0x03AF, r18	; 0x8003af <is_state+0x6>
   2837c:	30 93 b0 03 	sts	0x03B0, r19	; 0x8003b0 <is_state+0x7>
   28380:	40 93 b1 03 	sts	0x03B1, r20	; 0x8003b1 <is_state+0x8>
   28384:	80 93 b2 03 	sts	0x03B2, r24	; 0x8003b2 <is_state+0x9>
   28388:	90 93 b7 03 	sts	0x03B7, r25	; 0x8003b7 <is_state+0xe>
   2838c:	90 93 b8 03 	sts	0x03B8, r25	; 0x8003b8 <is_state+0xf>
   28390:	69 2f       	mov	r22, r25
   28392:	70 e0       	ldi	r23, 0x00	; 0
   28394:	9b 01       	movw	r18, r22
   28396:	35 95       	asr	r19
   28398:	27 95       	ror	r18
   2839a:	20 93 b3 03 	sts	0x03B3, r18	; 0x8003b3 <is_state+0xa>
   2839e:	20 93 b4 03 	sts	0x03B4, r18	; 0x8003b4 <is_state+0xb>
   283a2:	20 93 b5 03 	sts	0x03B5, r18	; 0x8003b5 <is_state+0xc>
   283a6:	20 93 b6 03 	sts	0x03B6, r18	; 0x8003b6 <is_state+0xd>
   283aa:	99 32       	cpi	r25, 0x29	; 41
   283ac:	08 f0       	brcs	.+2      	; 0x283b0 <__vector_17+0x4c8>
   283ae:	66 c0       	rjmp	.+204    	; 0x2847c <__vector_17+0x594>
   283b0:	82 e0       	ldi	r24, 0x02	; 2
   283b2:	95 31       	cpi	r25, 0x15	; 21
   283b4:	08 f4       	brcc	.+2      	; 0x283b8 <__vector_17+0x4d0>
   283b6:	81 e0       	ldi	r24, 0x01	; 1
   283b8:	80 93 b9 03 	sts	0x03B9, r24	; 0x8003b9 <is_state+0x10>
   283bc:	66 0f       	add	r22, r22
   283be:	77 1f       	adc	r23, r23
   283c0:	66 0f       	add	r22, r22
   283c2:	77 1f       	adc	r23, r23
   283c4:	fb 01       	movw	r30, r22
   283c6:	eb 56       	subi	r30, 0x6B	; 107
   283c8:	f1 4c       	sbci	r31, 0xC1	; 193
   283ca:	85 91       	lpm	r24, Z+
   283cc:	94 91       	lpm	r25, Z
   283ce:	90 93 bb 03 	sts	0x03BB, r25	; 0x8003bb <is_state+0x12>
   283d2:	80 93 ba 03 	sts	0x03BA, r24	; 0x8003ba <is_state+0x11>
   283d6:	69 56       	subi	r22, 0x69	; 105
   283d8:	71 4c       	sbci	r23, 0xC1	; 193
   283da:	fb 01       	movw	r30, r22
   283dc:	64 91       	lpm	r22, Z
   283de:	60 93 bc 03 	sts	0x03BC, r22	; 0x8003bc <is_state+0x13>
   283e2:	7f ce       	rjmp	.-770    	; 0x280e2 <__vector_17+0x1fa>
   283e4:	67 2b       	or	r22, r23
   283e6:	09 f4       	brne	.+2      	; 0x283ea <__vector_17+0x502>
   283e8:	5d cf       	rjmp	.-326    	; 0x282a4 <__vector_17+0x3bc>
   283ea:	01 97       	sbiw	r24, 0x01	; 1
   283ec:	41 50       	subi	r20, 0x01	; 1
   283ee:	51 09       	sbc	r21, r1
   283f0:	55 cf       	rjmp	.-342    	; 0x2829c <__vector_17+0x3b4>
   283f2:	41 15       	cp	r20, r1
   283f4:	51 05       	cpc	r21, r1
   283f6:	39 f1       	breq	.+78     	; 0x28446 <__vector_17+0x55e>
   283f8:	01 97       	sbiw	r24, 0x01	; 1
   283fa:	60 91 d7 03 	lds	r22, 0x03D7	; 0x8003d7 <is_state+0x2e>
   283fe:	70 91 d8 03 	lds	r23, 0x03D8	; 0x8003d8 <is_state+0x2f>
   28402:	61 50       	subi	r22, 0x01	; 1
   28404:	71 09       	sbc	r23, r1
   28406:	70 93 d8 03 	sts	0x03D8, r23	; 0x8003d8 <is_state+0x2f>
   2840a:	60 93 d7 03 	sts	0x03D7, r22	; 0x8003d7 <is_state+0x2e>
   2840e:	4f 5f       	subi	r20, 0xFF	; 255
   28410:	5f 4f       	sbci	r21, 0xFF	; 255
   28412:	50 93 cd 08 	sts	0x08CD, r21	; 0x8008cd <babystepsTodo+0x5>
   28416:	40 93 cc 08 	sts	0x08CC, r20	; 0x8008cc <babystepsTodo+0x4>
   2841a:	81 38       	cpi	r24, 0x81	; 129
   2841c:	2f ef       	ldi	r18, 0xFF	; 255
   2841e:	92 07       	cpc	r25, r18
   28420:	0c f0       	brlt	.+2      	; 0x28424 <__vector_17+0x53c>
   28422:	5d cf       	rjmp	.-326    	; 0x282de <__vector_17+0x3f6>
   28424:	41 e8       	ldi	r20, 0x81	; 129
   28426:	5f ef       	ldi	r21, 0xFF	; 255
   28428:	48 1b       	sub	r20, r24
   2842a:	59 0b       	sbc	r21, r25
   2842c:	80 91 d5 03 	lds	r24, 0x03D5	; 0x8003d5 <is_state+0x2c>
   28430:	90 91 d6 03 	lds	r25, 0x03D6	; 0x8003d6 <is_state+0x2d>
   28434:	84 0f       	add	r24, r20
   28436:	95 1f       	adc	r25, r21
   28438:	90 93 d6 03 	sts	0x03D6, r25	; 0x8003d6 <is_state+0x2d>
   2843c:	80 93 d5 03 	sts	0x03D5, r24	; 0x8003d5 <is_state+0x2c>
   28440:	81 e8       	ldi	r24, 0x81	; 129
   28442:	9f ef       	ldi	r25, 0xFF	; 255
   28444:	4c cf       	rjmp	.-360    	; 0x282de <__vector_17+0x3f6>
   28446:	80 38       	cpi	r24, 0x80	; 128
   28448:	91 05       	cpc	r25, r1
   2844a:	39 f7       	brne	.-50     	; 0x2841a <__vector_17+0x532>
   2844c:	ac 01       	movw	r20, r24
   2844e:	4f 57       	subi	r20, 0x7F	; 127
   28450:	51 09       	sbc	r21, r1
   28452:	80 91 d5 03 	lds	r24, 0x03D5	; 0x8003d5 <is_state+0x2c>
   28456:	90 91 d6 03 	lds	r25, 0x03D6	; 0x8003d6 <is_state+0x2d>
   2845a:	84 1b       	sub	r24, r20
   2845c:	95 0b       	sbc	r25, r21
   2845e:	90 93 d6 03 	sts	0x03D6, r25	; 0x8003d6 <is_state+0x2d>
   28462:	80 93 d5 03 	sts	0x03D5, r24	; 0x8003d5 <is_state+0x2c>
   28466:	8f e7       	ldi	r24, 0x7F	; 127
   28468:	90 e0       	ldi	r25, 0x00	; 0
   2846a:	39 cf       	rjmp	.-398    	; 0x282de <__vector_17+0x3f6>
   2846c:	5e 7f       	andi	r21, 0xFE	; 254
   2846e:	4d cf       	rjmp	.-358    	; 0x2830a <__vector_17+0x422>
   28470:	5d 7f       	andi	r21, 0xFD	; 253
   28472:	54 cf       	rjmp	.-344    	; 0x2831c <__vector_17+0x434>
   28474:	5b 7f       	andi	r21, 0xFB	; 251
   28476:	5b cf       	rjmp	.-330    	; 0x2832e <__vector_17+0x446>
   28478:	4f 7b       	andi	r20, 0xBF	; 191
   2847a:	62 cf       	rjmp	.-316    	; 0x28340 <__vector_17+0x458>
   2847c:	84 e0       	ldi	r24, 0x04	; 4
   2847e:	80 93 b9 03 	sts	0x03B9, r24	; 0x8003b9 <is_state+0x10>
   28482:	6d 5f       	subi	r22, 0xFD	; 253
   28484:	7f 4f       	sbci	r23, 0xFF	; 255
   28486:	75 95       	asr	r23
   28488:	67 95       	ror	r22
   2848a:	75 95       	asr	r23
   2848c:	67 95       	ror	r22
   2848e:	80 ed       	ldi	r24, 0xD0	; 208
   28490:	97 e0       	ldi	r25, 0x07	; 7
   28492:	0f 94 a1 c7 	call	0x38f42	; 0x38f42 <__udivmodhi4>
   28496:	70 93 bb 03 	sts	0x03BB, r23	; 0x8003bb <is_state+0x12>
   2849a:	60 93 ba 03 	sts	0x03BA, r22	; 0x8003ba <is_state+0x11>
   2849e:	80 93 bc 03 	sts	0x03BC, r24	; 0x8003bc <is_state+0x13>
   284a2:	1f ce       	rjmp	.-962    	; 0x280e2 <__vector_17+0x1fa>
   284a4:	80 91 4e 05 	lds	r24, 0x054E	; 0x80054e <_ZL14nextAdvanceISR.lto_priv.487>
   284a8:	90 91 4f 05 	lds	r25, 0x054F	; 0x80054f <_ZL14nextAdvanceISR.lto_priv.487+0x1>
   284ac:	9c 01       	movw	r18, r24
   284ae:	21 50       	subi	r18, 0x01	; 1
   284b0:	31 09       	sbc	r19, r1
   284b2:	2e 3f       	cpi	r18, 0xFE	; 254
   284b4:	3f 4f       	sbci	r19, 0xFF	; 255
   284b6:	90 f4       	brcc	.+36     	; 0x284dc <__vector_17+0x5f4>
   284b8:	20 91 88 00 	lds	r18, 0x0088	; 0x800088 <__TEXT_REGION_LENGTH__+0x7c2088>
   284bc:	30 91 89 00 	lds	r19, 0x0089	; 0x800089 <__TEXT_REGION_LENGTH__+0x7c2089>
   284c0:	28 17       	cp	r18, r24
   284c2:	39 07       	cpc	r19, r25
   284c4:	08 f0       	brcs	.+2      	; 0x284c8 <__vector_17+0x5e0>
   284c6:	f9 c0       	rjmp	.+498    	; 0x286ba <__vector_17+0x7d2>
   284c8:	20 91 88 00 	lds	r18, 0x0088	; 0x800088 <__TEXT_REGION_LENGTH__+0x7c2088>
   284cc:	30 91 89 00 	lds	r19, 0x0089	; 0x800089 <__TEXT_REGION_LENGTH__+0x7c2089>
   284d0:	82 1b       	sub	r24, r18
   284d2:	93 0b       	sbc	r25, r19
   284d4:	90 93 4f 05 	sts	0x054F, r25	; 0x80054f <_ZL14nextAdvanceISR.lto_priv.487+0x1>
   284d8:	80 93 4e 05 	sts	0x054E, r24	; 0x80054e <_ZL14nextAdvanceISR.lto_priv.487>
   284dc:	20 91 88 00 	lds	r18, 0x0088	; 0x800088 <__TEXT_REGION_LENGTH__+0x7c2088>
   284e0:	30 91 89 00 	lds	r19, 0x0089	; 0x800089 <__TEXT_REGION_LENGTH__+0x7c2089>
   284e4:	80 91 50 05 	lds	r24, 0x0550	; 0x800550 <_ZL11nextMainISR.lto_priv.486>
   284e8:	90 91 51 05 	lds	r25, 0x0551	; 0x800551 <_ZL11nextMainISR.lto_priv.486+0x1>
   284ec:	28 17       	cp	r18, r24
   284ee:	39 07       	cpc	r19, r25
   284f0:	08 f0       	brcs	.+2      	; 0x284f4 <__vector_17+0x60c>
   284f2:	e8 c0       	rjmp	.+464    	; 0x286c4 <__vector_17+0x7dc>
   284f4:	20 91 88 00 	lds	r18, 0x0088	; 0x800088 <__TEXT_REGION_LENGTH__+0x7c2088>
   284f8:	30 91 89 00 	lds	r19, 0x0089	; 0x800089 <__TEXT_REGION_LENGTH__+0x7c2089>
   284fc:	82 1b       	sub	r24, r18
   284fe:	93 0b       	sbc	r25, r19
   28500:	90 93 51 05 	sts	0x0551, r25	; 0x800551 <_ZL11nextMainISR.lto_priv.486+0x1>
   28504:	80 93 50 05 	sts	0x0550, r24	; 0x800550 <_ZL11nextMainISR.lto_priv.486>
   28508:	80 91 50 05 	lds	r24, 0x0550	; 0x800550 <_ZL11nextMainISR.lto_priv.486>
   2850c:	90 91 51 05 	lds	r25, 0x0551	; 0x800551 <_ZL11nextMainISR.lto_priv.486+0x1>
   28510:	89 2b       	or	r24, r25
   28512:	11 f0       	breq	.+4      	; 0x28518 <__vector_17+0x630>
   28514:	0d 94 84 4b 	jmp	0x29708	; 0x29708 <__vector_17+0x1820>
   28518:	e0 91 04 08 	lds	r30, 0x0804	; 0x800804 <current_block>
   2851c:	f0 91 05 08 	lds	r31, 0x0805	; 0x800805 <current_block+0x1>
   28520:	30 97       	sbiw	r30, 0x00	; 0
   28522:	09 f0       	breq	.+2      	; 0x28526 <__vector_17+0x63e>
   28524:	87 c1       	rjmp	.+782    	; 0x28834 <__vector_17+0x94c>
   28526:	90 91 a8 10 	lds	r25, 0x10A8	; 0x8010a8 <block_buffer_head>
   2852a:	80 91 a9 10 	lds	r24, 0x10A9	; 0x8010a9 <block_buffer_tail>
   2852e:	98 17       	cp	r25, r24
   28530:	09 f4       	brne	.+2      	; 0x28534 <__vector_17+0x64c>
   28532:	f9 c1       	rjmp	.+1010   	; 0x28926 <__vector_17+0xa3e>
   28534:	c0 91 a9 10 	lds	r28, 0x10A9	; 0x8010a9 <block_buffer_tail>
   28538:	2c 2f       	mov	r18, r28
   2853a:	30 e0       	ldi	r19, 0x00	; 0
   2853c:	4e e6       	ldi	r20, 0x6E	; 110
   2853e:	c4 9f       	mul	r28, r20
   28540:	e0 01       	movw	r28, r0
   28542:	11 24       	eor	r1, r1
   28544:	c8 53       	subi	r28, 0x38	; 56
   28546:	d6 4f       	sbci	r29, 0xF6	; 246
   28548:	fe 01       	movw	r30, r28
   2854a:	e9 5b       	subi	r30, 0xB9	; 185
   2854c:	ff 4f       	sbci	r31, 0xFF	; 255
   2854e:	41 e0       	ldi	r20, 0x01	; 1
   28550:	40 83       	st	Z, r20
   28552:	d0 93 05 08 	sts	0x0805, r29	; 0x800805 <current_block+0x1>
   28556:	c0 93 04 08 	sts	0x0804, r28	; 0x800804 <current_block>
   2855a:	20 97       	sbiw	r28, 0x00	; 0
   2855c:	09 f4       	brne	.+2      	; 0x28560 <__vector_17+0x678>
   2855e:	e3 c1       	rjmp	.+966    	; 0x28926 <__vector_17+0xa3e>
   28560:	10 92 00 08 	sts	0x0800, r1	; 0x800800 <deceleration_time>
   28564:	10 92 01 08 	sts	0x0801, r1	; 0x800801 <deceleration_time+0x1>
   28568:	10 92 02 08 	sts	0x0802, r1	; 0x800802 <deceleration_time+0x2>
   2856c:	10 92 03 08 	sts	0x0803, r1	; 0x800803 <deceleration_time+0x3>
   28570:	10 92 ff 07 	sts	0x07FF, r1	; 0x8007ff <step_loops_nominal>
   28574:	8a ad       	ldd	r24, Y+58	; 0x3a
   28576:	9b ad       	ldd	r25, Y+59	; 0x3b
   28578:	90 93 fe 07 	sts	0x07FE, r25	; 0x8007fe <acc_step_rate+0x1>
   2857c:	80 93 fd 07 	sts	0x07FD, r24	; 0x8007fd <acc_step_rate>
   28580:	81 34       	cpi	r24, 0x41	; 65
   28582:	5c e9       	ldi	r21, 0x9C	; 156
   28584:	95 07       	cpc	r25, r21
   28586:	08 f0       	brcs	.+2      	; 0x2858a <__vector_17+0x6a2>
   28588:	a2 c0       	rjmp	.+324    	; 0x286ce <__vector_17+0x7e6>
   2858a:	81 32       	cpi	r24, 0x21	; 33
   2858c:	ee e4       	ldi	r30, 0x4E	; 78
   2858e:	9e 07       	cpc	r25, r30
   28590:	08 f4       	brcc	.+2      	; 0x28594 <__vector_17+0x6ac>
   28592:	a0 c0       	rjmp	.+320    	; 0x286d4 <__vector_17+0x7ec>
   28594:	96 95       	lsr	r25
   28596:	87 95       	ror	r24
   28598:	96 95       	lsr	r25
   2859a:	87 95       	ror	r24
   2859c:	44 e0       	ldi	r20, 0x04	; 4
   2859e:	40 93 fc 07 	sts	0x07FC, r20	; 0x8007fc <step_loops>
   285a2:	80 97       	sbiw	r24, 0x20	; 32
   285a4:	81 15       	cp	r24, r1
   285a6:	48 e0       	ldi	r20, 0x08	; 8
   285a8:	94 07       	cpc	r25, r20
   285aa:	08 f4       	brcc	.+2      	; 0x285ae <__vector_17+0x6c6>
   285ac:	a4 c0       	rjmp	.+328    	; 0x286f6 <__vector_17+0x80e>
   285ae:	e9 2f       	mov	r30, r25
   285b0:	ff 27       	eor	r31, r31
   285b2:	ee 0f       	add	r30, r30
   285b4:	ff 1f       	adc	r31, r31
   285b6:	ee 0f       	add	r30, r30
   285b8:	ff 1f       	adc	r31, r31
   285ba:	af 01       	movw	r20, r30
   285bc:	47 5c       	subi	r20, 0xC7	; 199
   285be:	5c 4b       	sbci	r21, 0xBC	; 188
   285c0:	fa 01       	movw	r30, r20
   285c2:	32 96       	adiw	r30, 0x02	; 2
   285c4:	a5 91       	lpm	r26, Z+
   285c6:	b4 91       	lpm	r27, Z
   285c8:	fa 01       	movw	r30, r20
   285ca:	45 91       	lpm	r20, Z+
   285cc:	54 91       	lpm	r21, Z
   285ce:	b8 9f       	mul	r27, r24
   285d0:	b0 01       	movw	r22, r0
   285d2:	a8 9f       	mul	r26, r24
   285d4:	00 0c       	add	r0, r0
   285d6:	61 1d       	adc	r22, r1
   285d8:	11 24       	eor	r1, r1
   285da:	71 1d       	adc	r23, r1
   285dc:	ca 01       	movw	r24, r20
   285de:	86 1b       	sub	r24, r22
   285e0:	97 0b       	sbc	r25, r23
   285e2:	84 36       	cpi	r24, 0x64	; 100
   285e4:	91 05       	cpc	r25, r1
   285e6:	10 f4       	brcc	.+4      	; 0x285ec <__vector_17+0x704>
   285e8:	84 e6       	ldi	r24, 0x64	; 100
   285ea:	90 e0       	ldi	r25, 0x00	; 0
   285ec:	b0 e0       	ldi	r27, 0x00	; 0
   285ee:	a0 e0       	ldi	r26, 0x00	; 0
   285f0:	80 93 f8 07 	sts	0x07F8, r24	; 0x8007f8 <acceleration_time>
   285f4:	90 93 f9 07 	sts	0x07F9, r25	; 0x8007f9 <acceleration_time+0x1>
   285f8:	a0 93 fa 07 	sts	0x07FA, r26	; 0x8007fa <acceleration_time+0x2>
   285fc:	b0 93 fb 07 	sts	0x07FB, r27	; 0x8007fb <acceleration_time+0x3>
   28600:	4e e6       	ldi	r20, 0x6E	; 110
   28602:	42 9f       	mul	r20, r18
   28604:	c0 01       	movw	r24, r0
   28606:	43 9f       	mul	r20, r19
   28608:	90 0d       	add	r25, r0
   2860a:	11 24       	eor	r1, r1
   2860c:	88 53       	subi	r24, 0x38	; 56
   2860e:	96 4f       	sbci	r25, 0xF6	; 246
   28610:	fc 01       	movw	r30, r24
   28612:	e4 5b       	subi	r30, 0xB4	; 180
   28614:	ff 4f       	sbci	r31, 0xFF	; 255
   28616:	40 81       	ld	r20, Z
   28618:	44 23       	and	r20, r20
   2861a:	49 f0       	breq	.+18     	; 0x2862e <__vector_17+0x746>
   2861c:	81 5b       	subi	r24, 0xB1	; 177
   2861e:	9f 4f       	sbci	r25, 0xFF	; 255
   28620:	fc 01       	movw	r30, r24
   28622:	80 81       	ld	r24, Z
   28624:	91 81       	ldd	r25, Z+1	; 0x01
   28626:	90 93 f7 07 	sts	0x07F7, r25	; 0x8007f7 <target_adv_steps+0x1>
   2862a:	80 93 f6 07 	sts	0x07F6, r24	; 0x8007f6 <target_adv_steps>
   2862e:	10 92 f5 07 	sts	0x07F5, r1	; 0x8007f5 <e_steps>
   28632:	8f ef       	ldi	r24, 0xFF	; 255
   28634:	9f ef       	ldi	r25, 0xFF	; 255
   28636:	90 93 4f 05 	sts	0x054F, r25	; 0x80054f <_ZL14nextAdvanceISR.lto_priv.487+0x1>
   2863a:	80 93 4e 05 	sts	0x054E, r24	; 0x80054e <_ZL14nextAdvanceISR.lto_priv.487>
   2863e:	80 93 f4 07 	sts	0x07F4, r24	; 0x8007f4 <LA_phase>
   28642:	8e e6       	ldi	r24, 0x6E	; 110
   28644:	82 9f       	mul	r24, r18
   28646:	f0 01       	movw	r30, r0
   28648:	83 9f       	mul	r24, r19
   2864a:	f0 0d       	add	r31, r0
   2864c:	11 24       	eor	r1, r1
   2864e:	e8 53       	subi	r30, 0x38	; 56
   28650:	f6 4f       	sbci	r31, 0xF6	; 246
   28652:	85 a9       	ldd	r24, Z+53	; 0x35
   28654:	84 ff       	sbrs	r24, 4
   28656:	08 c0       	rjmp	.+16     	; 0x28668 <__vector_17+0x780>
   28658:	10 92 da 08 	sts	0x08DA, r1	; 0x8008da <count_position+0xc>
   2865c:	10 92 db 08 	sts	0x08DB, r1	; 0x8008db <count_position+0xd>
   28660:	10 92 dc 08 	sts	0x08DC, r1	; 0x8008dc <count_position+0xe>
   28664:	10 92 dd 08 	sts	0x08DD, r1	; 0x8008dd <count_position+0xf>
   28668:	83 ff       	sbrs	r24, 3
   2866a:	66 c0       	rjmp	.+204    	; 0x28738 <__vector_17+0x850>
   2866c:	8e e6       	ldi	r24, 0x6E	; 110
   2866e:	82 9f       	mul	r24, r18
   28670:	f0 01       	movw	r30, r0
   28672:	83 9f       	mul	r24, r19
   28674:	f0 0d       	add	r31, r0
   28676:	11 24       	eor	r1, r1
   28678:	e8 53       	subi	r30, 0x38	; 56
   2867a:	f6 4f       	sbci	r31, 0xF6	; 246
   2867c:	80 89       	ldd	r24, Z+16	; 0x10
   2867e:	91 89       	ldd	r25, Z+17	; 0x11
   28680:	96 95       	lsr	r25
   28682:	87 95       	ror	r24
   28684:	91 95       	neg	r25
   28686:	81 95       	neg	r24
   28688:	91 09       	sbc	r25, r1
   2868a:	90 93 e5 07 	sts	0x07E5, r25	; 0x8007e5 <counter+0x1>
   2868e:	80 93 e4 07 	sts	0x07E4, r24	; 0x8007e4 <counter>
   28692:	90 93 e9 07 	sts	0x07E9, r25	; 0x8007e9 <counter+0x5>
   28696:	80 93 e8 07 	sts	0x07E8, r24	; 0x8007e8 <counter+0x4>
   2869a:	90 93 ed 07 	sts	0x07ED, r25	; 0x8007ed <counter+0x9>
   2869e:	80 93 ec 07 	sts	0x07EC, r24	; 0x8007ec <counter+0x8>
   286a2:	90 93 f1 07 	sts	0x07F1, r25	; 0x8007f1 <counter+0xd>
   286a6:	80 93 f0 07 	sts	0x07F0, r24	; 0x8007f0 <counter+0xc>
   286aa:	81 e0       	ldi	r24, 0x01	; 1
   286ac:	24 85       	ldd	r18, Z+12	; 0x0c
   286ae:	35 85       	ldd	r19, Z+13	; 0x0d
   286b0:	23 2b       	or	r18, r19
   286b2:	09 f0       	breq	.+2      	; 0x286b6 <__vector_17+0x7ce>
   286b4:	82 c0       	rjmp	.+260    	; 0x287ba <__vector_17+0x8d2>
   286b6:	80 e0       	ldi	r24, 0x00	; 0
   286b8:	80 c0       	rjmp	.+256    	; 0x287ba <__vector_17+0x8d2>
   286ba:	10 92 4f 05 	sts	0x054F, r1	; 0x80054f <_ZL14nextAdvanceISR.lto_priv.487+0x1>
   286be:	10 92 4e 05 	sts	0x054E, r1	; 0x80054e <_ZL14nextAdvanceISR.lto_priv.487>
   286c2:	0c cf       	rjmp	.-488    	; 0x284dc <__vector_17+0x5f4>
   286c4:	10 92 51 05 	sts	0x0551, r1	; 0x800551 <_ZL11nextMainISR.lto_priv.486+0x1>
   286c8:	10 92 50 05 	sts	0x0550, r1	; 0x800550 <_ZL11nextMainISR.lto_priv.486>
   286cc:	1d cf       	rjmp	.-454    	; 0x28508 <__vector_17+0x620>
   286ce:	80 e4       	ldi	r24, 0x40	; 64
   286d0:	9c e9       	ldi	r25, 0x9C	; 156
   286d2:	60 cf       	rjmp	.-320    	; 0x28594 <__vector_17+0x6ac>
   286d4:	81 31       	cpi	r24, 0x11	; 17
   286d6:	f7 e2       	ldi	r31, 0x27	; 39
   286d8:	9f 07       	cpc	r25, r31
   286da:	20 f0       	brcs	.+8      	; 0x286e4 <__vector_17+0x7fc>
   286dc:	96 95       	lsr	r25
   286de:	87 95       	ror	r24
   286e0:	42 e0       	ldi	r20, 0x02	; 2
   286e2:	5d cf       	rjmp	.-326    	; 0x2859e <__vector_17+0x6b6>
   286e4:	40 93 fc 07 	sts	0x07FC, r20	; 0x8007fc <step_loops>
   286e8:	80 32       	cpi	r24, 0x20	; 32
   286ea:	91 05       	cpc	r25, r1
   286ec:	08 f0       	brcs	.+2      	; 0x286f0 <__vector_17+0x808>
   286ee:	59 cf       	rjmp	.-334    	; 0x285a2 <__vector_17+0x6ba>
   286f0:	80 e2       	ldi	r24, 0x20	; 32
   286f2:	90 e0       	ldi	r25, 0x00	; 0
   286f4:	56 cf       	rjmp	.-340    	; 0x285a2 <__vector_17+0x6ba>
   286f6:	ac 01       	movw	r20, r24
   286f8:	56 95       	lsr	r21
   286fa:	47 95       	ror	r20
   286fc:	4c 7f       	andi	r20, 0xFC	; 252
   286fe:	47 5c       	subi	r20, 0xC7	; 199
   28700:	50 4c       	sbci	r21, 0xC0	; 192
   28702:	fa 01       	movw	r30, r20
   28704:	65 91       	lpm	r22, Z+
   28706:	74 91       	lpm	r23, Z
   28708:	fa 01       	movw	r30, r20
   2870a:	32 96       	adiw	r30, 0x02	; 2
   2870c:	a5 91       	lpm	r26, Z+
   2870e:	b4 91       	lpm	r27, Z
   28710:	ac 01       	movw	r20, r24
   28712:	47 70       	andi	r20, 0x07	; 7
   28714:	55 27       	eor	r21, r21
   28716:	4a 9f       	mul	r20, r26
   28718:	c0 01       	movw	r24, r0
   2871a:	4b 9f       	mul	r20, r27
   2871c:	90 0d       	add	r25, r0
   2871e:	5a 9f       	mul	r21, r26
   28720:	90 0d       	add	r25, r0
   28722:	11 24       	eor	r1, r1
   28724:	e3 e0       	ldi	r30, 0x03	; 3
   28726:	96 95       	lsr	r25
   28728:	87 95       	ror	r24
   2872a:	ea 95       	dec	r30
   2872c:	e1 f7       	brne	.-8      	; 0x28726 <__vector_17+0x83e>
   2872e:	fb 01       	movw	r30, r22
   28730:	e8 1b       	sub	r30, r24
   28732:	f9 0b       	sbc	r31, r25
   28734:	cf 01       	movw	r24, r30
   28736:	55 cf       	rjmp	.-342    	; 0x285e2 <__vector_17+0x6fa>
   28738:	8e e6       	ldi	r24, 0x6E	; 110
   2873a:	82 9f       	mul	r24, r18
   2873c:	f0 01       	movw	r30, r0
   2873e:	83 9f       	mul	r24, r19
   28740:	f0 0d       	add	r31, r0
   28742:	11 24       	eor	r1, r1
   28744:	e8 53       	subi	r30, 0x38	; 56
   28746:	f6 4f       	sbci	r31, 0xF6	; 246
   28748:	80 89       	ldd	r24, Z+16	; 0x10
   2874a:	91 89       	ldd	r25, Z+17	; 0x11
   2874c:	a2 89       	ldd	r26, Z+18	; 0x12
   2874e:	b3 89       	ldd	r27, Z+19	; 0x13
   28750:	b6 95       	lsr	r27
   28752:	a7 95       	ror	r26
   28754:	97 95       	ror	r25
   28756:	87 95       	ror	r24
   28758:	b0 95       	com	r27
   2875a:	a0 95       	com	r26
   2875c:	90 95       	com	r25
   2875e:	81 95       	neg	r24
   28760:	9f 4f       	sbci	r25, 0xFF	; 255
   28762:	af 4f       	sbci	r26, 0xFF	; 255
   28764:	bf 4f       	sbci	r27, 0xFF	; 255
   28766:	80 93 e4 07 	sts	0x07E4, r24	; 0x8007e4 <counter>
   2876a:	90 93 e5 07 	sts	0x07E5, r25	; 0x8007e5 <counter+0x1>
   2876e:	a0 93 e6 07 	sts	0x07E6, r26	; 0x8007e6 <counter+0x2>
   28772:	b0 93 e7 07 	sts	0x07E7, r27	; 0x8007e7 <counter+0x3>
   28776:	80 93 e8 07 	sts	0x07E8, r24	; 0x8007e8 <counter+0x4>
   2877a:	90 93 e9 07 	sts	0x07E9, r25	; 0x8007e9 <counter+0x5>
   2877e:	a0 93 ea 07 	sts	0x07EA, r26	; 0x8007ea <counter+0x6>
   28782:	b0 93 eb 07 	sts	0x07EB, r27	; 0x8007eb <counter+0x7>
   28786:	80 93 ec 07 	sts	0x07EC, r24	; 0x8007ec <counter+0x8>
   2878a:	90 93 ed 07 	sts	0x07ED, r25	; 0x8007ed <counter+0x9>
   2878e:	a0 93 ee 07 	sts	0x07EE, r26	; 0x8007ee <counter+0xa>
   28792:	b0 93 ef 07 	sts	0x07EF, r27	; 0x8007ef <counter+0xb>
   28796:	80 93 f0 07 	sts	0x07F0, r24	; 0x8007f0 <counter+0xc>
   2879a:	90 93 f1 07 	sts	0x07F1, r25	; 0x8007f1 <counter+0xd>
   2879e:	a0 93 f2 07 	sts	0x07F2, r26	; 0x8007f2 <counter+0xe>
   287a2:	b0 93 f3 07 	sts	0x07F3, r27	; 0x8007f3 <counter+0xf>
   287a6:	81 e0       	ldi	r24, 0x01	; 1
   287a8:	44 85       	ldd	r20, Z+12	; 0x0c
   287aa:	55 85       	ldd	r21, Z+13	; 0x0d
   287ac:	66 85       	ldd	r22, Z+14	; 0x0e
   287ae:	77 85       	ldd	r23, Z+15	; 0x0f
   287b0:	45 2b       	or	r20, r21
   287b2:	46 2b       	or	r20, r22
   287b4:	47 2b       	or	r20, r23
   287b6:	09 f4       	brne	.+2      	; 0x287ba <__vector_17+0x8d2>
   287b8:	7e cf       	rjmp	.-260    	; 0x286b6 <__vector_17+0x7ce>
   287ba:	80 93 e3 07 	sts	0x07E3, r24	; 0x8007e3 <e_extruding>
   287be:	10 92 df 07 	sts	0x07DF, r1	; 0x8007df <step_events_completed>
   287c2:	10 92 e0 07 	sts	0x07E0, r1	; 0x8007e0 <step_events_completed+0x1>
   287c6:	10 92 e1 07 	sts	0x07E1, r1	; 0x8007e1 <step_events_completed+0x2>
   287ca:	10 92 e2 07 	sts	0x07E2, r1	; 0x8007e2 <step_events_completed+0x3>
   287ce:	88 8d       	ldd	r24, Y+24	; 0x18
   287d0:	80 93 de 07 	sts	0x07DE, r24	; 0x8007de <out_bits>
   287d4:	80 ff       	sbrs	r24, 0
   287d6:	90 c0       	rjmp	.+288    	; 0x288f8 <__vector_17+0xa10>
   287d8:	80 91 0b 01 	lds	r24, 0x010B	; 0x80010b <__TEXT_REGION_LENGTH__+0x7c210b>
   287dc:	81 60       	ori	r24, 0x01	; 1
   287de:	80 93 0b 01 	sts	0x010B, r24	; 0x80010b <__TEXT_REGION_LENGTH__+0x7c210b>
   287e2:	8f ef       	ldi	r24, 0xFF	; 255
   287e4:	80 93 6f 02 	sts	0x026F, r24	; 0x80026f <count_direction>
   287e8:	80 91 de 07 	lds	r24, 0x07DE	; 0x8007de <out_bits>
   287ec:	81 ff       	sbrs	r24, 1
   287ee:	8b c0       	rjmp	.+278    	; 0x28906 <__vector_17+0xa1e>
   287f0:	80 91 0b 01 	lds	r24, 0x010B	; 0x80010b <__TEXT_REGION_LENGTH__+0x7c210b>
   287f4:	8d 7f       	andi	r24, 0xFD	; 253
   287f6:	80 93 0b 01 	sts	0x010B, r24	; 0x80010b <__TEXT_REGION_LENGTH__+0x7c210b>
   287fa:	8f ef       	ldi	r24, 0xFF	; 255
   287fc:	80 93 70 02 	sts	0x0270, r24	; 0x800270 <count_direction+0x1>
   28800:	80 91 de 07 	lds	r24, 0x07DE	; 0x8007de <out_bits>
   28804:	82 ff       	sbrs	r24, 2
   28806:	86 c0       	rjmp	.+268    	; 0x28914 <__vector_17+0xa2c>
   28808:	80 91 0b 01 	lds	r24, 0x010B	; 0x80010b <__TEXT_REGION_LENGTH__+0x7c210b>
   2880c:	84 60       	ori	r24, 0x04	; 4
   2880e:	80 93 0b 01 	sts	0x010B, r24	; 0x80010b <__TEXT_REGION_LENGTH__+0x7c210b>
   28812:	8f ef       	ldi	r24, 0xFF	; 255
   28814:	80 93 71 02 	sts	0x0271, r24	; 0x800271 <count_direction+0x2>
   28818:	80 91 de 07 	lds	r24, 0x07DE	; 0x8007de <out_bits>
   2881c:	83 ff       	sbrs	r24, 3
   2881e:	81 c0       	rjmp	.+258    	; 0x28922 <__vector_17+0xa3a>
   28820:	8f ef       	ldi	r24, 0xFF	; 255
   28822:	80 93 72 02 	sts	0x0272, r24	; 0x800272 <count_direction+0x3>
   28826:	e0 91 04 08 	lds	r30, 0x0804	; 0x800804 <current_block>
   2882a:	f0 91 05 08 	lds	r31, 0x0805	; 0x800805 <current_block+0x1>
   2882e:	30 97       	sbiw	r30, 0x00	; 0
   28830:	09 f4       	brne	.+2      	; 0x28834 <__vector_17+0x94c>
   28832:	3d c7       	rjmp	.+3706   	; 0x296ae <__vector_17+0x17c6>
   28834:	80 91 90 02 	lds	r24, 0x0290	; 0x800290 <_ZL14check_endstops.lto_priv.391>
   28838:	50 91 db 07 	lds	r21, 0x07DB	; 0x8007db <check_z_endstop>
   2883c:	88 23       	and	r24, r24
   2883e:	09 f4       	brne	.+2      	; 0x28842 <__vector_17+0x95a>
   28840:	cb c0       	rjmp	.+406    	; 0x289d8 <__vector_17+0xaf0>
   28842:	20 91 70 05 	lds	r18, 0x0570	; 0x800570 <_ZL11endstop_hit.lto_priv.490>
   28846:	80 91 dd 07 	lds	r24, 0x07DD	; 0x8007dd <endstop>
   2884a:	90 91 dc 07 	lds	r25, 0x07DC	; 0x8007dc <old_endstop>
   2884e:	30 91 de 07 	lds	r19, 0x07DE	; 0x8007de <out_bits>
   28852:	40 91 06 01 	lds	r20, 0x0106	; 0x800106 <__TEXT_REGION_LENGTH__+0x7c2106>
   28856:	30 ff       	sbrs	r19, 0
   28858:	87 c0       	rjmp	.+270    	; 0x28968 <__vector_17+0xa80>
   2885a:	42 fd       	sbrc	r20, 2
   2885c:	83 c0       	rjmp	.+262    	; 0x28964 <__vector_17+0xa7c>
   2885e:	81 60       	ori	r24, 0x01	; 1
   28860:	49 2f       	mov	r20, r25
   28862:	41 70       	andi	r20, 0x01	; 1
   28864:	48 23       	and	r20, r24
   28866:	b1 f0       	breq	.+44     	; 0x28894 <__vector_17+0x9ac>
   28868:	c0 80       	ld	r12, Z
   2886a:	d1 80       	ldd	r13, Z+1	; 0x01
   2886c:	e2 80       	ldd	r14, Z+2	; 0x02
   2886e:	f3 80       	ldd	r15, Z+3	; 0x03
   28870:	1c 14       	cp	r1, r12
   28872:	1d 04       	cpc	r1, r13
   28874:	1e 04       	cpc	r1, r14
   28876:	1f 04       	cpc	r1, r15
   28878:	6c f4       	brge	.+26     	; 0x28894 <__vector_17+0x9ac>
   2887a:	21 60       	ori	r18, 0x01	; 1
   2887c:	c0 88       	ldd	r12, Z+16	; 0x10
   2887e:	d1 88       	ldd	r13, Z+17	; 0x11
   28880:	e2 88       	ldd	r14, Z+18	; 0x12
   28882:	f3 88       	ldd	r15, Z+19	; 0x13
   28884:	c0 92 df 07 	sts	0x07DF, r12	; 0x8007df <step_events_completed>
   28888:	d0 92 e0 07 	sts	0x07E0, r13	; 0x8007e0 <step_events_completed+0x1>
   2888c:	e0 92 e1 07 	sts	0x07E1, r14	; 0x8007e1 <step_events_completed+0x2>
   28890:	f0 92 e2 07 	sts	0x07E2, r15	; 0x8007e2 <step_events_completed+0x3>
   28894:	40 91 06 01 	lds	r20, 0x0106	; 0x800106 <__TEXT_REGION_LENGTH__+0x7c2106>
   28898:	31 ff       	sbrs	r19, 1
   2889a:	70 c0       	rjmp	.+224    	; 0x2897c <__vector_17+0xa94>
   2889c:	47 fd       	sbrc	r20, 7
   2889e:	6c c0       	rjmp	.+216    	; 0x28978 <__vector_17+0xa90>
   288a0:	82 60       	ori	r24, 0x02	; 2
   288a2:	49 2f       	mov	r20, r25
   288a4:	42 70       	andi	r20, 0x02	; 2
   288a6:	48 23       	and	r20, r24
   288a8:	b1 f0       	breq	.+44     	; 0x288d6 <__vector_17+0x9ee>
   288aa:	c4 80       	ldd	r12, Z+4	; 0x04
   288ac:	d5 80       	ldd	r13, Z+5	; 0x05
   288ae:	e6 80       	ldd	r14, Z+6	; 0x06
   288b0:	f7 80       	ldd	r15, Z+7	; 0x07
   288b2:	1c 14       	cp	r1, r12
   288b4:	1d 04       	cpc	r1, r13
   288b6:	1e 04       	cpc	r1, r14
   288b8:	1f 04       	cpc	r1, r15
   288ba:	6c f4       	brge	.+26     	; 0x288d6 <__vector_17+0x9ee>
   288bc:	22 60       	ori	r18, 0x02	; 2
   288be:	c0 88       	ldd	r12, Z+16	; 0x10
   288c0:	d1 88       	ldd	r13, Z+17	; 0x11
   288c2:	e2 88       	ldd	r14, Z+18	; 0x12
   288c4:	f3 88       	ldd	r15, Z+19	; 0x13
   288c6:	c0 92 df 07 	sts	0x07DF, r12	; 0x8007df <step_events_completed>
   288ca:	d0 92 e0 07 	sts	0x07E0, r13	; 0x8007e0 <step_events_completed+0x1>
   288ce:	e0 92 e1 07 	sts	0x07E1, r14	; 0x8007e1 <step_events_completed+0x2>
   288d2:	f0 92 e2 07 	sts	0x07E2, r15	; 0x8007e2 <step_events_completed+0x3>
   288d6:	32 ff       	sbrs	r19, 2
   288d8:	94 c0       	rjmp	.+296    	; 0x28a02 <__vector_17+0xb1a>
   288da:	51 11       	cpse	r21, r1
   288dc:	77 c0       	rjmp	.+238    	; 0x289cc <__vector_17+0xae4>
   288de:	30 91 de 08 	lds	r19, 0x08DE	; 0x8008de <tmc2130_mode>
   288e2:	31 30       	cpi	r19, 0x01	; 1
   288e4:	09 f0       	breq	.+2      	; 0x288e8 <__vector_17+0xa00>
   288e6:	52 c0       	rjmp	.+164    	; 0x2898c <__vector_17+0xaa4>
   288e8:	30 91 a2 08 	lds	r19, 0x08A2	; 0x8008a2 <tmc2130_sg_homing_axes_mask>
   288ec:	32 fd       	sbrc	r19, 2
   288ee:	4e c0       	rjmp	.+156    	; 0x2898c <__vector_17+0xaa4>
   288f0:	1c 9b       	sbis	0x03, 4	; 3
   288f2:	52 c0       	rjmp	.+164    	; 0x28998 <__vector_17+0xab0>
   288f4:	84 60       	ori	r24, 0x04	; 4
   288f6:	51 c0       	rjmp	.+162    	; 0x2899a <__vector_17+0xab2>
   288f8:	80 91 0b 01 	lds	r24, 0x010B	; 0x80010b <__TEXT_REGION_LENGTH__+0x7c210b>
   288fc:	8e 7f       	andi	r24, 0xFE	; 254
   288fe:	80 93 0b 01 	sts	0x010B, r24	; 0x80010b <__TEXT_REGION_LENGTH__+0x7c210b>
   28902:	81 e0       	ldi	r24, 0x01	; 1
   28904:	6f cf       	rjmp	.-290    	; 0x287e4 <__vector_17+0x8fc>
   28906:	80 91 0b 01 	lds	r24, 0x010B	; 0x80010b <__TEXT_REGION_LENGTH__+0x7c210b>
   2890a:	82 60       	ori	r24, 0x02	; 2
   2890c:	80 93 0b 01 	sts	0x010B, r24	; 0x80010b <__TEXT_REGION_LENGTH__+0x7c210b>
   28910:	81 e0       	ldi	r24, 0x01	; 1
   28912:	74 cf       	rjmp	.-280    	; 0x287fc <__vector_17+0x914>
   28914:	80 91 0b 01 	lds	r24, 0x010B	; 0x80010b <__TEXT_REGION_LENGTH__+0x7c210b>
   28918:	8b 7f       	andi	r24, 0xFB	; 251
   2891a:	80 93 0b 01 	sts	0x010B, r24	; 0x80010b <__TEXT_REGION_LENGTH__+0x7c210b>
   2891e:	81 e0       	ldi	r24, 0x01	; 1
   28920:	79 cf       	rjmp	.-270    	; 0x28814 <__vector_17+0x92c>
   28922:	81 e0       	ldi	r24, 0x01	; 1
   28924:	7e cf       	rjmp	.-260    	; 0x28822 <__vector_17+0x93a>
   28926:	80 ed       	ldi	r24, 0xD0	; 208
   28928:	97 e0       	ldi	r25, 0x07	; 7
   2892a:	90 93 51 05 	sts	0x0551, r25	; 0x800551 <_ZL11nextMainISR.lto_priv.486+0x1>
   2892e:	80 93 50 05 	sts	0x0550, r24	; 0x800550 <_ZL11nextMainISR.lto_priv.486>
   28932:	90 93 4d 05 	sts	0x054D, r25	; 0x80054d <_ZL9main_Rate.lto_priv.488+0x1>
   28936:	80 93 4c 05 	sts	0x054C, r24	; 0x80054c <_ZL9main_Rate.lto_priv.488>
   2893a:	8f ef       	ldi	r24, 0xFF	; 255
   2893c:	9f ef       	ldi	r25, 0xFF	; 255
   2893e:	90 93 4f 05 	sts	0x054F, r25	; 0x80054f <_ZL14nextAdvanceISR.lto_priv.487+0x1>
   28942:	80 93 4e 05 	sts	0x054E, r24	; 0x80054e <_ZL14nextAdvanceISR.lto_priv.487>
   28946:	10 92 f5 07 	sts	0x07F5, r1	; 0x8007f5 <e_steps>
   2894a:	80 91 4a 05 	lds	r24, 0x054A	; 0x80054a <_ZL17current_adv_steps.lto_priv.489>
   2894e:	90 91 4b 05 	lds	r25, 0x054B	; 0x80054b <_ZL17current_adv_steps.lto_priv.489+0x1>
   28952:	00 97       	sbiw	r24, 0x00	; 0
   28954:	09 f4       	brne	.+2      	; 0x28958 <__vector_17+0xa70>
   28956:	67 cf       	rjmp	.-306    	; 0x28826 <__vector_17+0x93e>
   28958:	01 97       	sbiw	r24, 0x01	; 1
   2895a:	90 93 4b 05 	sts	0x054B, r25	; 0x80054b <_ZL17current_adv_steps.lto_priv.489+0x1>
   2895e:	80 93 4a 05 	sts	0x054A, r24	; 0x80054a <_ZL17current_adv_steps.lto_priv.489>
   28962:	61 cf       	rjmp	.-318    	; 0x28826 <__vector_17+0x93e>
   28964:	8e 7f       	andi	r24, 0xFE	; 254
   28966:	7c cf       	rjmp	.-264    	; 0x28860 <__vector_17+0x978>
   28968:	42 fd       	sbrc	r20, 2
   2896a:	04 c0       	rjmp	.+8      	; 0x28974 <__vector_17+0xa8c>
   2896c:	80 61       	ori	r24, 0x10	; 16
   2896e:	49 2f       	mov	r20, r25
   28970:	40 71       	andi	r20, 0x10	; 16
   28972:	78 cf       	rjmp	.-272    	; 0x28864 <__vector_17+0x97c>
   28974:	8f 7e       	andi	r24, 0xEF	; 239
   28976:	fb cf       	rjmp	.-10     	; 0x2896e <__vector_17+0xa86>
   28978:	8d 7f       	andi	r24, 0xFD	; 253
   2897a:	93 cf       	rjmp	.-218    	; 0x288a2 <__vector_17+0x9ba>
   2897c:	47 fd       	sbrc	r20, 7
   2897e:	04 c0       	rjmp	.+8      	; 0x28988 <__vector_17+0xaa0>
   28980:	80 62       	ori	r24, 0x20	; 32
   28982:	49 2f       	mov	r20, r25
   28984:	40 72       	andi	r20, 0x20	; 32
   28986:	8f cf       	rjmp	.-226    	; 0x288a6 <__vector_17+0x9be>
   28988:	8f 7d       	andi	r24, 0xDF	; 223
   2898a:	fb cf       	rjmp	.-10     	; 0x28982 <__vector_17+0xa9a>
   2898c:	1c 99       	sbic	0x03, 4	; 3
   2898e:	b2 cf       	rjmp	.-156    	; 0x288f4 <__vector_17+0xa0c>
   28990:	30 91 06 01 	lds	r19, 0x0106	; 0x800106 <__TEXT_REGION_LENGTH__+0x7c2106>
   28994:	36 ff       	sbrs	r19, 6
   28996:	ae cf       	rjmp	.-164    	; 0x288f4 <__vector_17+0xa0c>
   28998:	8b 7f       	andi	r24, 0xFB	; 251
   2899a:	94 70       	andi	r25, 0x04	; 4
   2899c:	98 23       	and	r25, r24
   2899e:	b1 f0       	breq	.+44     	; 0x289cc <__vector_17+0xae4>
   289a0:	c0 84       	ldd	r12, Z+8	; 0x08
   289a2:	d1 84       	ldd	r13, Z+9	; 0x09
   289a4:	e2 84       	ldd	r14, Z+10	; 0x0a
   289a6:	f3 84       	ldd	r15, Z+11	; 0x0b
   289a8:	1c 14       	cp	r1, r12
   289aa:	1d 04       	cpc	r1, r13
   289ac:	1e 04       	cpc	r1, r14
   289ae:	1f 04       	cpc	r1, r15
   289b0:	6c f4       	brge	.+26     	; 0x289cc <__vector_17+0xae4>
   289b2:	24 60       	ori	r18, 0x04	; 4
   289b4:	c0 88       	ldd	r12, Z+16	; 0x10
   289b6:	d1 88       	ldd	r13, Z+17	; 0x11
   289b8:	e2 88       	ldd	r14, Z+18	; 0x12
   289ba:	f3 88       	ldd	r15, Z+19	; 0x13
   289bc:	c0 92 df 07 	sts	0x07DF, r12	; 0x8007df <step_events_completed>
   289c0:	d0 92 e0 07 	sts	0x07E0, r13	; 0x8007e0 <step_events_completed+0x1>
   289c4:	e0 92 e1 07 	sts	0x07E1, r14	; 0x8007e1 <step_events_completed+0x2>
   289c8:	f0 92 e2 07 	sts	0x07E2, r15	; 0x8007e2 <step_events_completed+0x3>
   289cc:	80 93 dd 07 	sts	0x07DD, r24	; 0x8007dd <endstop>
   289d0:	80 93 dc 07 	sts	0x07DC, r24	; 0x8007dc <old_endstop>
   289d4:	20 93 70 05 	sts	0x0570, r18	; 0x800570 <_ZL11endstop_hit.lto_priv.490>
   289d8:	55 23       	and	r21, r21
   289da:	09 f4       	brne	.+2      	; 0x289de <__vector_17+0xaf6>
   289dc:	40 c0       	rjmp	.+128    	; 0x28a5e <__vector_17+0xb76>
   289de:	20 91 70 05 	lds	r18, 0x0570	; 0x800570 <_ZL11endstop_hit.lto_priv.490>
   289e2:	80 91 dd 07 	lds	r24, 0x07DD	; 0x8007dd <endstop>
   289e6:	90 91 dc 07 	lds	r25, 0x07DC	; 0x8007dc <old_endstop>
   289ea:	30 91 de 08 	lds	r19, 0x08DE	; 0x8008de <tmc2130_mode>
   289ee:	31 30       	cpi	r19, 0x01	; 1
   289f0:	c9 f4       	brne	.+50     	; 0x28a24 <__vector_17+0xb3c>
   289f2:	30 91 a2 08 	lds	r19, 0x08A2	; 0x8008a2 <tmc2130_sg_homing_axes_mask>
   289f6:	32 fd       	sbrc	r19, 2
   289f8:	15 c0       	rjmp	.+42     	; 0x28a24 <__vector_17+0xb3c>
   289fa:	1c 9b       	sbis	0x03, 4	; 3
   289fc:	19 c0       	rjmp	.+50     	; 0x28a30 <__vector_17+0xb48>
   289fe:	84 60       	ori	r24, 0x04	; 4
   28a00:	18 c0       	rjmp	.+48     	; 0x28a32 <__vector_17+0xb4a>
   28a02:	30 91 de 08 	lds	r19, 0x08DE	; 0x8008de <tmc2130_mode>
   28a06:	31 30       	cpi	r19, 0x01	; 1
   28a08:	31 f4       	brne	.+12     	; 0x28a16 <__vector_17+0xb2e>
   28a0a:	30 91 a2 08 	lds	r19, 0x08A2	; 0x8008a2 <tmc2130_sg_homing_axes_mask>
   28a0e:	32 fd       	sbrc	r19, 2
   28a10:	02 c0       	rjmp	.+4      	; 0x28a16 <__vector_17+0xb2e>
   28a12:	8f 7b       	andi	r24, 0xBF	; 191
   28a14:	05 c0       	rjmp	.+10     	; 0x28a20 <__vector_17+0xb38>
   28a16:	30 91 06 01 	lds	r19, 0x0106	; 0x800106 <__TEXT_REGION_LENGTH__+0x7c2106>
   28a1a:	36 fd       	sbrc	r19, 6
   28a1c:	fa cf       	rjmp	.-12     	; 0x28a12 <__vector_17+0xb2a>
   28a1e:	80 64       	ori	r24, 0x40	; 64
   28a20:	90 74       	andi	r25, 0x40	; 64
   28a22:	bc cf       	rjmp	.-136    	; 0x2899c <__vector_17+0xab4>
   28a24:	1c 99       	sbic	0x03, 4	; 3
   28a26:	eb cf       	rjmp	.-42     	; 0x289fe <__vector_17+0xb16>
   28a28:	30 91 06 01 	lds	r19, 0x0106	; 0x800106 <__TEXT_REGION_LENGTH__+0x7c2106>
   28a2c:	36 ff       	sbrs	r19, 6
   28a2e:	e7 cf       	rjmp	.-50     	; 0x289fe <__vector_17+0xb16>
   28a30:	8b 7f       	andi	r24, 0xFB	; 251
   28a32:	94 70       	andi	r25, 0x04	; 4
   28a34:	98 23       	and	r25, r24
   28a36:	69 f0       	breq	.+26     	; 0x28a52 <__vector_17+0xb6a>
   28a38:	24 60       	ori	r18, 0x04	; 4
   28a3a:	40 89       	ldd	r20, Z+16	; 0x10
   28a3c:	51 89       	ldd	r21, Z+17	; 0x11
   28a3e:	62 89       	ldd	r22, Z+18	; 0x12
   28a40:	73 89       	ldd	r23, Z+19	; 0x13
   28a42:	40 93 df 07 	sts	0x07DF, r20	; 0x8007df <step_events_completed>
   28a46:	50 93 e0 07 	sts	0x07E0, r21	; 0x8007e0 <step_events_completed+0x1>
   28a4a:	60 93 e1 07 	sts	0x07E1, r22	; 0x8007e1 <step_events_completed+0x2>
   28a4e:	70 93 e2 07 	sts	0x07E2, r23	; 0x8007e2 <step_events_completed+0x3>
   28a52:	80 93 dd 07 	sts	0x07DD, r24	; 0x8007dd <endstop>
   28a56:	80 93 dc 07 	sts	0x07DC, r24	; 0x8007dc <old_endstop>
   28a5a:	20 93 70 05 	sts	0x0570, r18	; 0x800570 <_ZL11endstop_hit.lto_priv.490>
   28a5e:	85 a9       	ldd	r24, Z+53	; 0x35
   28a60:	c0 e0       	ldi	r28, 0x00	; 0
   28a62:	d1 e0       	ldi	r29, 0x01	; 1
   28a64:	12 e0       	ldi	r17, 0x02	; 2
   28a66:	04 e0       	ldi	r16, 0x04	; 4
   28a68:	83 ff       	sbrs	r24, 3
   28a6a:	08 c1       	rjmp	.+528    	; 0x28c7c <__vector_17+0xd94>
   28a6c:	80 91 fc 07 	lds	r24, 0x07FC	; 0x8007fc <step_loops>
   28a70:	c8 17       	cp	r28, r24
   28a72:	08 f0       	brcs	.+2      	; 0x28a76 <__vector_17+0xb8e>
   28a74:	72 c2       	rjmp	.+1252   	; 0x28f5a <__vector_17+0x1072>
   28a76:	0f 94 73 0c 	call	0x218e6	; 0x218e6 <MarlinSerial::checkRx()>
   28a7a:	e0 91 04 08 	lds	r30, 0x0804	; 0x800804 <current_block>
   28a7e:	f0 91 05 08 	lds	r31, 0x0805	; 0x800805 <current_block+0x1>
   28a82:	80 81       	ld	r24, Z
   28a84:	91 81       	ldd	r25, Z+1	; 0x01
   28a86:	20 91 e4 07 	lds	r18, 0x07E4	; 0x8007e4 <counter>
   28a8a:	30 91 e5 07 	lds	r19, 0x07E5	; 0x8007e5 <counter+0x1>
   28a8e:	82 0f       	add	r24, r18
   28a90:	93 1f       	adc	r25, r19
   28a92:	90 93 e5 07 	sts	0x07E5, r25	; 0x8007e5 <counter+0x1>
   28a96:	80 93 e4 07 	sts	0x07E4, r24	; 0x8007e4 <counter>
   28a9a:	18 16       	cp	r1, r24
   28a9c:	19 06       	cpc	r1, r25
   28a9e:	64 f5       	brge	.+88     	; 0x28af8 <__vector_17+0xc10>
   28aa0:	d6 b9       	out	0x06, r29	; 6
   28aa2:	e0 91 04 08 	lds	r30, 0x0804	; 0x800804 <current_block>
   28aa6:	f0 91 05 08 	lds	r31, 0x0805	; 0x800805 <current_block+0x1>
   28aaa:	80 91 e4 07 	lds	r24, 0x07E4	; 0x8007e4 <counter>
   28aae:	90 91 e5 07 	lds	r25, 0x07E5	; 0x8007e5 <counter+0x1>
   28ab2:	20 89       	ldd	r18, Z+16	; 0x10
   28ab4:	31 89       	ldd	r19, Z+17	; 0x11
   28ab6:	82 1b       	sub	r24, r18
   28ab8:	93 0b       	sbc	r25, r19
   28aba:	90 93 e5 07 	sts	0x07E5, r25	; 0x8007e5 <counter+0x1>
   28abe:	80 93 e4 07 	sts	0x07E4, r24	; 0x8007e4 <counter>
   28ac2:	90 91 6f 02 	lds	r25, 0x026F	; 0x80026f <count_direction>
   28ac6:	40 91 ce 08 	lds	r20, 0x08CE	; 0x8008ce <count_position>
   28aca:	50 91 cf 08 	lds	r21, 0x08CF	; 0x8008cf <count_position+0x1>
   28ace:	60 91 d0 08 	lds	r22, 0x08D0	; 0x8008d0 <count_position+0x2>
   28ad2:	70 91 d1 08 	lds	r23, 0x08D1	; 0x8008d1 <count_position+0x3>
   28ad6:	89 2f       	mov	r24, r25
   28ad8:	99 0f       	add	r25, r25
   28ada:	99 0b       	sbc	r25, r25
   28adc:	aa 0b       	sbc	r26, r26
   28ade:	bb 0b       	sbc	r27, r27
   28ae0:	84 0f       	add	r24, r20
   28ae2:	95 1f       	adc	r25, r21
   28ae4:	a6 1f       	adc	r26, r22
   28ae6:	b7 1f       	adc	r27, r23
   28ae8:	80 93 ce 08 	sts	0x08CE, r24	; 0x8008ce <count_position>
   28aec:	90 93 cf 08 	sts	0x08CF, r25	; 0x8008cf <count_position+0x1>
   28af0:	a0 93 d0 08 	sts	0x08D0, r26	; 0x8008d0 <count_position+0x2>
   28af4:	b0 93 d1 08 	sts	0x08D1, r27	; 0x8008d1 <count_position+0x3>
   28af8:	e0 91 04 08 	lds	r30, 0x0804	; 0x800804 <current_block>
   28afc:	f0 91 05 08 	lds	r31, 0x0805	; 0x800805 <current_block+0x1>
   28b00:	84 81       	ldd	r24, Z+4	; 0x04
   28b02:	95 81       	ldd	r25, Z+5	; 0x05
   28b04:	20 91 e8 07 	lds	r18, 0x07E8	; 0x8007e8 <counter+0x4>
   28b08:	30 91 e9 07 	lds	r19, 0x07E9	; 0x8007e9 <counter+0x5>
   28b0c:	82 0f       	add	r24, r18
   28b0e:	93 1f       	adc	r25, r19
   28b10:	90 93 e9 07 	sts	0x07E9, r25	; 0x8007e9 <counter+0x5>
   28b14:	80 93 e8 07 	sts	0x07E8, r24	; 0x8007e8 <counter+0x4>
   28b18:	18 16       	cp	r1, r24
   28b1a:	19 06       	cpc	r1, r25
   28b1c:	44 f5       	brge	.+80     	; 0x28b6e <__vector_17+0xc86>
   28b1e:	16 b9       	out	0x06, r17	; 6
   28b20:	e0 91 04 08 	lds	r30, 0x0804	; 0x800804 <current_block>
   28b24:	f0 91 05 08 	lds	r31, 0x0805	; 0x800805 <current_block+0x1>
   28b28:	20 89       	ldd	r18, Z+16	; 0x10
   28b2a:	31 89       	ldd	r19, Z+17	; 0x11
   28b2c:	82 1b       	sub	r24, r18
   28b2e:	93 0b       	sbc	r25, r19
   28b30:	90 93 e9 07 	sts	0x07E9, r25	; 0x8007e9 <counter+0x5>
   28b34:	80 93 e8 07 	sts	0x07E8, r24	; 0x8007e8 <counter+0x4>
   28b38:	90 91 70 02 	lds	r25, 0x0270	; 0x800270 <count_direction+0x1>
   28b3c:	40 91 d2 08 	lds	r20, 0x08D2	; 0x8008d2 <count_position+0x4>
   28b40:	50 91 d3 08 	lds	r21, 0x08D3	; 0x8008d3 <count_position+0x5>
   28b44:	60 91 d4 08 	lds	r22, 0x08D4	; 0x8008d4 <count_position+0x6>
   28b48:	70 91 d5 08 	lds	r23, 0x08D5	; 0x8008d5 <count_position+0x7>
   28b4c:	89 2f       	mov	r24, r25
   28b4e:	99 0f       	add	r25, r25
   28b50:	99 0b       	sbc	r25, r25
   28b52:	aa 0b       	sbc	r26, r26
   28b54:	bb 0b       	sbc	r27, r27
   28b56:	84 0f       	add	r24, r20
   28b58:	95 1f       	adc	r25, r21
   28b5a:	a6 1f       	adc	r26, r22
   28b5c:	b7 1f       	adc	r27, r23
   28b5e:	80 93 d2 08 	sts	0x08D2, r24	; 0x8008d2 <count_position+0x4>
   28b62:	90 93 d3 08 	sts	0x08D3, r25	; 0x8008d3 <count_position+0x5>
   28b66:	a0 93 d4 08 	sts	0x08D4, r26	; 0x8008d4 <count_position+0x6>
   28b6a:	b0 93 d5 08 	sts	0x08D5, r27	; 0x8008d5 <count_position+0x7>
   28b6e:	e0 91 04 08 	lds	r30, 0x0804	; 0x800804 <current_block>
   28b72:	f0 91 05 08 	lds	r31, 0x0805	; 0x800805 <current_block+0x1>
   28b76:	80 85       	ldd	r24, Z+8	; 0x08
   28b78:	91 85       	ldd	r25, Z+9	; 0x09
   28b7a:	20 91 ec 07 	lds	r18, 0x07EC	; 0x8007ec <counter+0x8>
   28b7e:	30 91 ed 07 	lds	r19, 0x07ED	; 0x8007ed <counter+0x9>
   28b82:	82 0f       	add	r24, r18
   28b84:	93 1f       	adc	r25, r19
   28b86:	90 93 ed 07 	sts	0x07ED, r25	; 0x8007ed <counter+0x9>
   28b8a:	80 93 ec 07 	sts	0x07EC, r24	; 0x8007ec <counter+0x8>
   28b8e:	18 16       	cp	r1, r24
   28b90:	19 06       	cpc	r1, r25
   28b92:	44 f5       	brge	.+80     	; 0x28be4 <__vector_17+0xcfc>
   28b94:	06 b9       	out	0x06, r16	; 6
   28b96:	e0 91 04 08 	lds	r30, 0x0804	; 0x800804 <current_block>
   28b9a:	f0 91 05 08 	lds	r31, 0x0805	; 0x800805 <current_block+0x1>
   28b9e:	20 89       	ldd	r18, Z+16	; 0x10
   28ba0:	31 89       	ldd	r19, Z+17	; 0x11
   28ba2:	82 1b       	sub	r24, r18
   28ba4:	93 0b       	sbc	r25, r19
   28ba6:	90 93 ed 07 	sts	0x07ED, r25	; 0x8007ed <counter+0x9>
   28baa:	80 93 ec 07 	sts	0x07EC, r24	; 0x8007ec <counter+0x8>
   28bae:	90 91 71 02 	lds	r25, 0x0271	; 0x800271 <count_direction+0x2>
   28bb2:	40 91 d6 08 	lds	r20, 0x08D6	; 0x8008d6 <count_position+0x8>
   28bb6:	50 91 d7 08 	lds	r21, 0x08D7	; 0x8008d7 <count_position+0x9>
   28bba:	60 91 d8 08 	lds	r22, 0x08D8	; 0x8008d8 <count_position+0xa>
   28bbe:	70 91 d9 08 	lds	r23, 0x08D9	; 0x8008d9 <count_position+0xb>
   28bc2:	89 2f       	mov	r24, r25
   28bc4:	99 0f       	add	r25, r25
   28bc6:	99 0b       	sbc	r25, r25
   28bc8:	aa 0b       	sbc	r26, r26
   28bca:	bb 0b       	sbc	r27, r27
   28bcc:	84 0f       	add	r24, r20
   28bce:	95 1f       	adc	r25, r21
   28bd0:	a6 1f       	adc	r26, r22
   28bd2:	b7 1f       	adc	r27, r23
   28bd4:	80 93 d6 08 	sts	0x08D6, r24	; 0x8008d6 <count_position+0x8>
   28bd8:	90 93 d7 08 	sts	0x08D7, r25	; 0x8008d7 <count_position+0x9>
   28bdc:	a0 93 d8 08 	sts	0x08D8, r26	; 0x8008d8 <count_position+0xa>
   28be0:	b0 93 d9 08 	sts	0x08D9, r27	; 0x8008d9 <count_position+0xb>
   28be4:	e0 91 04 08 	lds	r30, 0x0804	; 0x800804 <current_block>
   28be8:	f0 91 05 08 	lds	r31, 0x0805	; 0x800805 <current_block+0x1>
   28bec:	80 91 f0 07 	lds	r24, 0x07F0	; 0x8007f0 <counter+0xc>
   28bf0:	90 91 f1 07 	lds	r25, 0x07F1	; 0x8007f1 <counter+0xd>
   28bf4:	24 85       	ldd	r18, Z+12	; 0x0c
   28bf6:	35 85       	ldd	r19, Z+13	; 0x0d
   28bf8:	82 0f       	add	r24, r18
   28bfa:	93 1f       	adc	r25, r19
   28bfc:	90 93 f1 07 	sts	0x07F1, r25	; 0x8007f1 <counter+0xd>
   28c00:	80 93 f0 07 	sts	0x07F0, r24	; 0x8007f0 <counter+0xc>
   28c04:	20 89       	ldd	r18, Z+16	; 0x10
   28c06:	31 89       	ldd	r19, Z+17	; 0x11
   28c08:	18 16       	cp	r1, r24
   28c0a:	19 06       	cpc	r1, r25
   28c0c:	44 f5       	brge	.+80     	; 0x28c5e <__vector_17+0xd76>
   28c0e:	82 1b       	sub	r24, r18
   28c10:	93 0b       	sbc	r25, r19
   28c12:	90 93 f1 07 	sts	0x07F1, r25	; 0x8007f1 <counter+0xd>
   28c16:	80 93 f0 07 	sts	0x07F0, r24	; 0x8007f0 <counter+0xc>
   28c1a:	90 91 72 02 	lds	r25, 0x0272	; 0x800272 <count_direction+0x3>
   28c1e:	40 91 da 08 	lds	r20, 0x08DA	; 0x8008da <count_position+0xc>
   28c22:	50 91 db 08 	lds	r21, 0x08DB	; 0x8008db <count_position+0xd>
   28c26:	60 91 dc 08 	lds	r22, 0x08DC	; 0x8008dc <count_position+0xe>
   28c2a:	70 91 dd 08 	lds	r23, 0x08DD	; 0x8008dd <count_position+0xf>
   28c2e:	89 2f       	mov	r24, r25
   28c30:	99 0f       	add	r25, r25
   28c32:	99 0b       	sbc	r25, r25
   28c34:	aa 0b       	sbc	r26, r26
   28c36:	bb 0b       	sbc	r27, r27
   28c38:	84 0f       	add	r24, r20
   28c3a:	95 1f       	adc	r25, r21
   28c3c:	a6 1f       	adc	r26, r22
   28c3e:	b7 1f       	adc	r27, r23
   28c40:	80 93 da 08 	sts	0x08DA, r24	; 0x8008da <count_position+0xc>
   28c44:	90 93 db 08 	sts	0x08DB, r25	; 0x8008db <count_position+0xd>
   28c48:	a0 93 dc 08 	sts	0x08DC, r26	; 0x8008dc <count_position+0xe>
   28c4c:	b0 93 dd 08 	sts	0x08DD, r27	; 0x8008dd <count_position+0xf>
   28c50:	90 91 72 02 	lds	r25, 0x0272	; 0x800272 <count_direction+0x3>
   28c54:	80 91 f5 07 	lds	r24, 0x07F5	; 0x8007f5 <e_steps>
   28c58:	89 0f       	add	r24, r25
   28c5a:	80 93 f5 07 	sts	0x07F5, r24	; 0x8007f5 <e_steps>
   28c5e:	80 91 df 07 	lds	r24, 0x07DF	; 0x8007df <step_events_completed>
   28c62:	90 91 e0 07 	lds	r25, 0x07E0	; 0x8007e0 <step_events_completed+0x1>
   28c66:	01 96       	adiw	r24, 0x01	; 1
   28c68:	90 93 e0 07 	sts	0x07E0, r25	; 0x8007e0 <step_events_completed+0x1>
   28c6c:	80 93 df 07 	sts	0x07DF, r24	; 0x8007df <step_events_completed>
   28c70:	82 17       	cp	r24, r18
   28c72:	93 07       	cpc	r25, r19
   28c74:	08 f0       	brcs	.+2      	; 0x28c78 <__vector_17+0xd90>
   28c76:	71 c1       	rjmp	.+738    	; 0x28f5a <__vector_17+0x1072>
   28c78:	cf 5f       	subi	r28, 0xFF	; 255
   28c7a:	f8 ce       	rjmp	.-528    	; 0x28a6c <__vector_17+0xb84>
   28c7c:	80 91 fc 07 	lds	r24, 0x07FC	; 0x8007fc <step_loops>
   28c80:	c8 17       	cp	r28, r24
   28c82:	08 f0       	brcs	.+2      	; 0x28c86 <__vector_17+0xd9e>
   28c84:	6a c1       	rjmp	.+724    	; 0x28f5a <__vector_17+0x1072>
   28c86:	0f 94 73 0c 	call	0x218e6	; 0x218e6 <MarlinSerial::checkRx()>
   28c8a:	e0 91 04 08 	lds	r30, 0x0804	; 0x800804 <current_block>
   28c8e:	f0 91 05 08 	lds	r31, 0x0805	; 0x800805 <current_block+0x1>
   28c92:	80 81       	ld	r24, Z
   28c94:	91 81       	ldd	r25, Z+1	; 0x01
   28c96:	a2 81       	ldd	r26, Z+2	; 0x02
   28c98:	b3 81       	ldd	r27, Z+3	; 0x03
   28c9a:	40 91 e4 07 	lds	r20, 0x07E4	; 0x8007e4 <counter>
   28c9e:	50 91 e5 07 	lds	r21, 0x07E5	; 0x8007e5 <counter+0x1>
   28ca2:	60 91 e6 07 	lds	r22, 0x07E6	; 0x8007e6 <counter+0x2>
   28ca6:	70 91 e7 07 	lds	r23, 0x07E7	; 0x8007e7 <counter+0x3>
   28caa:	84 0f       	add	r24, r20
   28cac:	95 1f       	adc	r25, r21
   28cae:	a6 1f       	adc	r26, r22
   28cb0:	b7 1f       	adc	r27, r23
   28cb2:	80 93 e4 07 	sts	0x07E4, r24	; 0x8007e4 <counter>
   28cb6:	90 93 e5 07 	sts	0x07E5, r25	; 0x8007e5 <counter+0x1>
   28cba:	a0 93 e6 07 	sts	0x07E6, r26	; 0x8007e6 <counter+0x2>
   28cbe:	b0 93 e7 07 	sts	0x07E7, r27	; 0x8007e7 <counter+0x3>
   28cc2:	18 16       	cp	r1, r24
   28cc4:	19 06       	cpc	r1, r25
   28cc6:	1a 06       	cpc	r1, r26
   28cc8:	1b 06       	cpc	r1, r27
   28cca:	c4 f5       	brge	.+112    	; 0x28d3c <__vector_17+0xe54>
   28ccc:	d6 b9       	out	0x06, r29	; 6
   28cce:	e0 91 04 08 	lds	r30, 0x0804	; 0x800804 <current_block>
   28cd2:	f0 91 05 08 	lds	r31, 0x0805	; 0x800805 <current_block+0x1>
   28cd6:	80 91 e4 07 	lds	r24, 0x07E4	; 0x8007e4 <counter>
   28cda:	90 91 e5 07 	lds	r25, 0x07E5	; 0x8007e5 <counter+0x1>
   28cde:	a0 91 e6 07 	lds	r26, 0x07E6	; 0x8007e6 <counter+0x2>
   28ce2:	b0 91 e7 07 	lds	r27, 0x07E7	; 0x8007e7 <counter+0x3>
   28ce6:	40 89       	ldd	r20, Z+16	; 0x10
   28ce8:	51 89       	ldd	r21, Z+17	; 0x11
   28cea:	62 89       	ldd	r22, Z+18	; 0x12
   28cec:	73 89       	ldd	r23, Z+19	; 0x13
   28cee:	84 1b       	sub	r24, r20
   28cf0:	95 0b       	sbc	r25, r21
   28cf2:	a6 0b       	sbc	r26, r22
   28cf4:	b7 0b       	sbc	r27, r23
   28cf6:	80 93 e4 07 	sts	0x07E4, r24	; 0x8007e4 <counter>
   28cfa:	90 93 e5 07 	sts	0x07E5, r25	; 0x8007e5 <counter+0x1>
   28cfe:	a0 93 e6 07 	sts	0x07E6, r26	; 0x8007e6 <counter+0x2>
   28d02:	b0 93 e7 07 	sts	0x07E7, r27	; 0x8007e7 <counter+0x3>
   28d06:	90 91 6f 02 	lds	r25, 0x026F	; 0x80026f <count_direction>
   28d0a:	40 91 ce 08 	lds	r20, 0x08CE	; 0x8008ce <count_position>
   28d0e:	50 91 cf 08 	lds	r21, 0x08CF	; 0x8008cf <count_position+0x1>
   28d12:	60 91 d0 08 	lds	r22, 0x08D0	; 0x8008d0 <count_position+0x2>
   28d16:	70 91 d1 08 	lds	r23, 0x08D1	; 0x8008d1 <count_position+0x3>
   28d1a:	89 2f       	mov	r24, r25
   28d1c:	99 0f       	add	r25, r25
   28d1e:	99 0b       	sbc	r25, r25
   28d20:	aa 0b       	sbc	r26, r26
   28d22:	bb 0b       	sbc	r27, r27
   28d24:	84 0f       	add	r24, r20
   28d26:	95 1f       	adc	r25, r21
   28d28:	a6 1f       	adc	r26, r22
   28d2a:	b7 1f       	adc	r27, r23
   28d2c:	80 93 ce 08 	sts	0x08CE, r24	; 0x8008ce <count_position>
   28d30:	90 93 cf 08 	sts	0x08CF, r25	; 0x8008cf <count_position+0x1>
   28d34:	a0 93 d0 08 	sts	0x08D0, r26	; 0x8008d0 <count_position+0x2>
   28d38:	b0 93 d1 08 	sts	0x08D1, r27	; 0x8008d1 <count_position+0x3>
   28d3c:	e0 91 04 08 	lds	r30, 0x0804	; 0x800804 <current_block>
   28d40:	f0 91 05 08 	lds	r31, 0x0805	; 0x800805 <current_block+0x1>
   28d44:	84 81       	ldd	r24, Z+4	; 0x04
   28d46:	95 81       	ldd	r25, Z+5	; 0x05
   28d48:	a6 81       	ldd	r26, Z+6	; 0x06
   28d4a:	b7 81       	ldd	r27, Z+7	; 0x07
   28d4c:	40 91 e8 07 	lds	r20, 0x07E8	; 0x8007e8 <counter+0x4>
   28d50:	50 91 e9 07 	lds	r21, 0x07E9	; 0x8007e9 <counter+0x5>
   28d54:	60 91 ea 07 	lds	r22, 0x07EA	; 0x8007ea <counter+0x6>
   28d58:	70 91 eb 07 	lds	r23, 0x07EB	; 0x8007eb <counter+0x7>
   28d5c:	84 0f       	add	r24, r20
   28d5e:	95 1f       	adc	r25, r21
   28d60:	a6 1f       	adc	r26, r22
   28d62:	b7 1f       	adc	r27, r23
   28d64:	80 93 e8 07 	sts	0x07E8, r24	; 0x8007e8 <counter+0x4>
   28d68:	90 93 e9 07 	sts	0x07E9, r25	; 0x8007e9 <counter+0x5>
   28d6c:	a0 93 ea 07 	sts	0x07EA, r26	; 0x8007ea <counter+0x6>
   28d70:	b0 93 eb 07 	sts	0x07EB, r27	; 0x8007eb <counter+0x7>
   28d74:	18 16       	cp	r1, r24
   28d76:	19 06       	cpc	r1, r25
   28d78:	1a 06       	cpc	r1, r26
   28d7a:	1b 06       	cpc	r1, r27
   28d7c:	84 f5       	brge	.+96     	; 0x28dde <__vector_17+0xef6>
   28d7e:	16 b9       	out	0x06, r17	; 6
   28d80:	e0 91 04 08 	lds	r30, 0x0804	; 0x800804 <current_block>
   28d84:	f0 91 05 08 	lds	r31, 0x0805	; 0x800805 <current_block+0x1>
   28d88:	40 89       	ldd	r20, Z+16	; 0x10
   28d8a:	51 89       	ldd	r21, Z+17	; 0x11
   28d8c:	62 89       	ldd	r22, Z+18	; 0x12
   28d8e:	73 89       	ldd	r23, Z+19	; 0x13
   28d90:	84 1b       	sub	r24, r20
   28d92:	95 0b       	sbc	r25, r21
   28d94:	a6 0b       	sbc	r26, r22
   28d96:	b7 0b       	sbc	r27, r23
   28d98:	80 93 e8 07 	sts	0x07E8, r24	; 0x8007e8 <counter+0x4>
   28d9c:	90 93 e9 07 	sts	0x07E9, r25	; 0x8007e9 <counter+0x5>
   28da0:	a0 93 ea 07 	sts	0x07EA, r26	; 0x8007ea <counter+0x6>
   28da4:	b0 93 eb 07 	sts	0x07EB, r27	; 0x8007eb <counter+0x7>
   28da8:	90 91 70 02 	lds	r25, 0x0270	; 0x800270 <count_direction+0x1>
   28dac:	40 91 d2 08 	lds	r20, 0x08D2	; 0x8008d2 <count_position+0x4>
   28db0:	50 91 d3 08 	lds	r21, 0x08D3	; 0x8008d3 <count_position+0x5>
   28db4:	60 91 d4 08 	lds	r22, 0x08D4	; 0x8008d4 <count_position+0x6>
   28db8:	70 91 d5 08 	lds	r23, 0x08D5	; 0x8008d5 <count_position+0x7>
   28dbc:	89 2f       	mov	r24, r25
   28dbe:	99 0f       	add	r25, r25
   28dc0:	99 0b       	sbc	r25, r25
   28dc2:	aa 0b       	sbc	r26, r26
   28dc4:	bb 0b       	sbc	r27, r27
   28dc6:	84 0f       	add	r24, r20
   28dc8:	95 1f       	adc	r25, r21
   28dca:	a6 1f       	adc	r26, r22
   28dcc:	b7 1f       	adc	r27, r23
   28dce:	80 93 d2 08 	sts	0x08D2, r24	; 0x8008d2 <count_position+0x4>
   28dd2:	90 93 d3 08 	sts	0x08D3, r25	; 0x8008d3 <count_position+0x5>
   28dd6:	a0 93 d4 08 	sts	0x08D4, r26	; 0x8008d4 <count_position+0x6>
   28dda:	b0 93 d5 08 	sts	0x08D5, r27	; 0x8008d5 <count_position+0x7>
   28dde:	e0 91 04 08 	lds	r30, 0x0804	; 0x800804 <current_block>
   28de2:	f0 91 05 08 	lds	r31, 0x0805	; 0x800805 <current_block+0x1>
   28de6:	80 85       	ldd	r24, Z+8	; 0x08
   28de8:	91 85       	ldd	r25, Z+9	; 0x09
   28dea:	a2 85       	ldd	r26, Z+10	; 0x0a
   28dec:	b3 85       	ldd	r27, Z+11	; 0x0b
   28dee:	40 91 ec 07 	lds	r20, 0x07EC	; 0x8007ec <counter+0x8>
   28df2:	50 91 ed 07 	lds	r21, 0x07ED	; 0x8007ed <counter+0x9>
   28df6:	60 91 ee 07 	lds	r22, 0x07EE	; 0x8007ee <counter+0xa>
   28dfa:	70 91 ef 07 	lds	r23, 0x07EF	; 0x8007ef <counter+0xb>
   28dfe:	84 0f       	add	r24, r20
   28e00:	95 1f       	adc	r25, r21
   28e02:	a6 1f       	adc	r26, r22
   28e04:	b7 1f       	adc	r27, r23
   28e06:	80 93 ec 07 	sts	0x07EC, r24	; 0x8007ec <counter+0x8>
   28e0a:	90 93 ed 07 	sts	0x07ED, r25	; 0x8007ed <counter+0x9>
   28e0e:	a0 93 ee 07 	sts	0x07EE, r26	; 0x8007ee <counter+0xa>
   28e12:	b0 93 ef 07 	sts	0x07EF, r27	; 0x8007ef <counter+0xb>
   28e16:	18 16       	cp	r1, r24
   28e18:	19 06       	cpc	r1, r25
   28e1a:	1a 06       	cpc	r1, r26
   28e1c:	1b 06       	cpc	r1, r27
   28e1e:	84 f5       	brge	.+96     	; 0x28e80 <__vector_17+0xf98>
   28e20:	06 b9       	out	0x06, r16	; 6
   28e22:	e0 91 04 08 	lds	r30, 0x0804	; 0x800804 <current_block>
   28e26:	f0 91 05 08 	lds	r31, 0x0805	; 0x800805 <current_block+0x1>
   28e2a:	40 89       	ldd	r20, Z+16	; 0x10
   28e2c:	51 89       	ldd	r21, Z+17	; 0x11
   28e2e:	62 89       	ldd	r22, Z+18	; 0x12
   28e30:	73 89       	ldd	r23, Z+19	; 0x13
   28e32:	84 1b       	sub	r24, r20
   28e34:	95 0b       	sbc	r25, r21
   28e36:	a6 0b       	sbc	r26, r22
   28e38:	b7 0b       	sbc	r27, r23
   28e3a:	80 93 ec 07 	sts	0x07EC, r24	; 0x8007ec <counter+0x8>
   28e3e:	90 93 ed 07 	sts	0x07ED, r25	; 0x8007ed <counter+0x9>
   28e42:	a0 93 ee 07 	sts	0x07EE, r26	; 0x8007ee <counter+0xa>
   28e46:	b0 93 ef 07 	sts	0x07EF, r27	; 0x8007ef <counter+0xb>
   28e4a:	90 91 71 02 	lds	r25, 0x0271	; 0x800271 <count_direction+0x2>
   28e4e:	40 91 d6 08 	lds	r20, 0x08D6	; 0x8008d6 <count_position+0x8>
   28e52:	50 91 d7 08 	lds	r21, 0x08D7	; 0x8008d7 <count_position+0x9>
   28e56:	60 91 d8 08 	lds	r22, 0x08D8	; 0x8008d8 <count_position+0xa>
   28e5a:	70 91 d9 08 	lds	r23, 0x08D9	; 0x8008d9 <count_position+0xb>
   28e5e:	89 2f       	mov	r24, r25
   28e60:	99 0f       	add	r25, r25
   28e62:	99 0b       	sbc	r25, r25
   28e64:	aa 0b       	sbc	r26, r26
   28e66:	bb 0b       	sbc	r27, r27
   28e68:	84 0f       	add	r24, r20
   28e6a:	95 1f       	adc	r25, r21
   28e6c:	a6 1f       	adc	r26, r22
   28e6e:	b7 1f       	adc	r27, r23
   28e70:	80 93 d6 08 	sts	0x08D6, r24	; 0x8008d6 <count_position+0x8>
   28e74:	90 93 d7 08 	sts	0x08D7, r25	; 0x8008d7 <count_position+0x9>
   28e78:	a0 93 d8 08 	sts	0x08D8, r26	; 0x8008d8 <count_position+0xa>
   28e7c:	b0 93 d9 08 	sts	0x08D9, r27	; 0x8008d9 <count_position+0xb>
   28e80:	e0 91 04 08 	lds	r30, 0x0804	; 0x800804 <current_block>
   28e84:	f0 91 05 08 	lds	r31, 0x0805	; 0x800805 <current_block+0x1>
   28e88:	80 91 f0 07 	lds	r24, 0x07F0	; 0x8007f0 <counter+0xc>
   28e8c:	90 91 f1 07 	lds	r25, 0x07F1	; 0x8007f1 <counter+0xd>
   28e90:	a0 91 f2 07 	lds	r26, 0x07F2	; 0x8007f2 <counter+0xe>
   28e94:	b0 91 f3 07 	lds	r27, 0x07F3	; 0x8007f3 <counter+0xf>
   28e98:	44 85       	ldd	r20, Z+12	; 0x0c
   28e9a:	55 85       	ldd	r21, Z+13	; 0x0d
   28e9c:	66 85       	ldd	r22, Z+14	; 0x0e
   28e9e:	77 85       	ldd	r23, Z+15	; 0x0f
   28ea0:	84 0f       	add	r24, r20
   28ea2:	95 1f       	adc	r25, r21
   28ea4:	a6 1f       	adc	r26, r22
   28ea6:	b7 1f       	adc	r27, r23
   28ea8:	80 93 f0 07 	sts	0x07F0, r24	; 0x8007f0 <counter+0xc>
   28eac:	90 93 f1 07 	sts	0x07F1, r25	; 0x8007f1 <counter+0xd>
   28eb0:	a0 93 f2 07 	sts	0x07F2, r26	; 0x8007f2 <counter+0xe>
   28eb4:	b0 93 f3 07 	sts	0x07F3, r27	; 0x8007f3 <counter+0xf>
   28eb8:	40 89       	ldd	r20, Z+16	; 0x10
   28eba:	51 89       	ldd	r21, Z+17	; 0x11
   28ebc:	62 89       	ldd	r22, Z+18	; 0x12
   28ebe:	73 89       	ldd	r23, Z+19	; 0x13
   28ec0:	18 16       	cp	r1, r24
   28ec2:	19 06       	cpc	r1, r25
   28ec4:	1a 06       	cpc	r1, r26
   28ec6:	1b 06       	cpc	r1, r27
   28ec8:	74 f5       	brge	.+92     	; 0x28f26 <__vector_17+0x103e>
   28eca:	84 1b       	sub	r24, r20
   28ecc:	95 0b       	sbc	r25, r21
   28ece:	a6 0b       	sbc	r26, r22
   28ed0:	b7 0b       	sbc	r27, r23
   28ed2:	80 93 f0 07 	sts	0x07F0, r24	; 0x8007f0 <counter+0xc>
   28ed6:	90 93 f1 07 	sts	0x07F1, r25	; 0x8007f1 <counter+0xd>
   28eda:	a0 93 f2 07 	sts	0x07F2, r26	; 0x8007f2 <counter+0xe>
   28ede:	b0 93 f3 07 	sts	0x07F3, r27	; 0x8007f3 <counter+0xf>
   28ee2:	90 91 72 02 	lds	r25, 0x0272	; 0x800272 <count_direction+0x3>
   28ee6:	c0 90 da 08 	lds	r12, 0x08DA	; 0x8008da <count_position+0xc>
   28eea:	d0 90 db 08 	lds	r13, 0x08DB	; 0x8008db <count_position+0xd>
   28eee:	e0 90 dc 08 	lds	r14, 0x08DC	; 0x8008dc <count_position+0xe>
   28ef2:	f0 90 dd 08 	lds	r15, 0x08DD	; 0x8008dd <count_position+0xf>
   28ef6:	89 2f       	mov	r24, r25
   28ef8:	99 0f       	add	r25, r25
   28efa:	99 0b       	sbc	r25, r25
   28efc:	aa 0b       	sbc	r26, r26
   28efe:	bb 0b       	sbc	r27, r27
   28f00:	8c 0d       	add	r24, r12
   28f02:	9d 1d       	adc	r25, r13
   28f04:	ae 1d       	adc	r26, r14
   28f06:	bf 1d       	adc	r27, r15
   28f08:	80 93 da 08 	sts	0x08DA, r24	; 0x8008da <count_position+0xc>
   28f0c:	90 93 db 08 	sts	0x08DB, r25	; 0x8008db <count_position+0xd>
   28f10:	a0 93 dc 08 	sts	0x08DC, r26	; 0x8008dc <count_position+0xe>
   28f14:	b0 93 dd 08 	sts	0x08DD, r27	; 0x8008dd <count_position+0xf>
   28f18:	90 91 72 02 	lds	r25, 0x0272	; 0x800272 <count_direction+0x3>
   28f1c:	80 91 f5 07 	lds	r24, 0x07F5	; 0x8007f5 <e_steps>
   28f20:	89 0f       	add	r24, r25
   28f22:	80 93 f5 07 	sts	0x07F5, r24	; 0x8007f5 <e_steps>
   28f26:	80 91 df 07 	lds	r24, 0x07DF	; 0x8007df <step_events_completed>
   28f2a:	90 91 e0 07 	lds	r25, 0x07E0	; 0x8007e0 <step_events_completed+0x1>
   28f2e:	a0 91 e1 07 	lds	r26, 0x07E1	; 0x8007e1 <step_events_completed+0x2>
   28f32:	b0 91 e2 07 	lds	r27, 0x07E2	; 0x8007e2 <step_events_completed+0x3>
   28f36:	01 96       	adiw	r24, 0x01	; 1
   28f38:	a1 1d       	adc	r26, r1
   28f3a:	b1 1d       	adc	r27, r1
   28f3c:	80 93 df 07 	sts	0x07DF, r24	; 0x8007df <step_events_completed>
   28f40:	90 93 e0 07 	sts	0x07E0, r25	; 0x8007e0 <step_events_completed+0x1>
   28f44:	a0 93 e1 07 	sts	0x07E1, r26	; 0x8007e1 <step_events_completed+0x2>
   28f48:	b0 93 e2 07 	sts	0x07E2, r27	; 0x8007e2 <step_events_completed+0x3>
   28f4c:	84 17       	cp	r24, r20
   28f4e:	95 07       	cpc	r25, r21
   28f50:	a6 07       	cpc	r26, r22
   28f52:	b7 07       	cpc	r27, r23
   28f54:	10 f4       	brcc	.+4      	; 0x28f5a <__vector_17+0x1072>
   28f56:	cf 5f       	subi	r28, 0xFF	; 255
   28f58:	91 ce       	rjmp	.-734    	; 0x28c7c <__vector_17+0xd94>
   28f5a:	80 91 f5 07 	lds	r24, 0x07F5	; 0x8007f5 <e_steps>
   28f5e:	88 23       	and	r24, r24
   28f60:	39 f0       	breq	.+14     	; 0x28f70 <__vector_17+0x1088>
   28f62:	87 fd       	sbrc	r24, 7
   28f64:	ee c0       	rjmp	.+476    	; 0x29142 <__vector_17+0x125a>
   28f66:	80 91 0b 01 	lds	r24, 0x010B	; 0x80010b <__TEXT_REGION_LENGTH__+0x7c210b>
   28f6a:	80 64       	ori	r24, 0x40	; 64
   28f6c:	80 93 0b 01 	sts	0x010B, r24	; 0x80010b <__TEXT_REGION_LENGTH__+0x7c210b>
   28f70:	40 91 df 07 	lds	r20, 0x07DF	; 0x8007df <step_events_completed>
   28f74:	50 91 e0 07 	lds	r21, 0x07E0	; 0x8007e0 <step_events_completed+0x1>
   28f78:	60 91 e1 07 	lds	r22, 0x07E1	; 0x8007e1 <step_events_completed+0x2>
   28f7c:	70 91 e2 07 	lds	r23, 0x07E2	; 0x8007e2 <step_events_completed+0x3>
   28f80:	c0 91 04 08 	lds	r28, 0x0804	; 0x800804 <current_block>
   28f84:	d0 91 05 08 	lds	r29, 0x0805	; 0x800805 <current_block+0x1>
   28f88:	89 8d       	ldd	r24, Y+25	; 0x19
   28f8a:	9a 8d       	ldd	r25, Y+26	; 0x1a
   28f8c:	ab 8d       	ldd	r26, Y+27	; 0x1b
   28f8e:	bc 8d       	ldd	r27, Y+28	; 0x1c
   28f90:	84 17       	cp	r24, r20
   28f92:	95 07       	cpc	r25, r21
   28f94:	a6 07       	cpc	r26, r22
   28f96:	b7 07       	cpc	r27, r23
   28f98:	08 f4       	brcc	.+2      	; 0x28f9c <__vector_17+0x10b4>
   28f9a:	34 c1       	rjmp	.+616    	; 0x29204 <__vector_17+0x131c>
   28f9c:	40 91 f8 07 	lds	r20, 0x07F8	; 0x8007f8 <acceleration_time>
   28fa0:	50 91 f9 07 	lds	r21, 0x07F9	; 0x8007f9 <acceleration_time+0x1>
   28fa4:	60 91 fa 07 	lds	r22, 0x07FA	; 0x8007fa <acceleration_time+0x2>
   28fa8:	70 91 fb 07 	lds	r23, 0x07FB	; 0x8007fb <acceleration_time+0x3>
   28fac:	cc 88       	ldd	r12, Y+20	; 0x14
   28fae:	dd 88       	ldd	r13, Y+21	; 0x15
   28fb0:	ee 88       	ldd	r14, Y+22	; 0x16
   28fb2:	aa 27       	eor	r26, r26
   28fb4:	4d 9d       	mul	r20, r13
   28fb6:	b1 2d       	mov	r27, r1
   28fb8:	5e 9d       	mul	r21, r14
   28fba:	c0 01       	movw	r24, r0
   28fbc:	6e 9d       	mul	r22, r14
   28fbe:	90 0d       	add	r25, r0
   28fc0:	6d 9d       	mul	r22, r13
   28fc2:	80 0d       	add	r24, r0
   28fc4:	91 1d       	adc	r25, r1
   28fc6:	4e 9d       	mul	r20, r14
   28fc8:	b0 0d       	add	r27, r0
   28fca:	81 1d       	adc	r24, r1
   28fcc:	9a 1f       	adc	r25, r26
   28fce:	5d 9d       	mul	r21, r13
   28fd0:	b0 0d       	add	r27, r0
   28fd2:	81 1d       	adc	r24, r1
   28fd4:	9a 1f       	adc	r25, r26
   28fd6:	6c 9d       	mul	r22, r12
   28fd8:	b0 0d       	add	r27, r0
   28fda:	81 1d       	adc	r24, r1
   28fdc:	9a 1f       	adc	r25, r26
   28fde:	5c 9d       	mul	r21, r12
   28fe0:	b1 0d       	add	r27, r1
   28fe2:	8a 1f       	adc	r24, r26
   28fe4:	9a 1f       	adc	r25, r26
   28fe6:	bb 0f       	add	r27, r27
   28fe8:	8a 1f       	adc	r24, r26
   28fea:	9a 1f       	adc	r25, r26
   28fec:	11 24       	eor	r1, r1
   28fee:	2a ad       	ldd	r18, Y+58	; 0x3a
   28ff0:	3b ad       	ldd	r19, Y+59	; 0x3b
   28ff2:	82 0f       	add	r24, r18
   28ff4:	93 1f       	adc	r25, r19
   28ff6:	90 93 fe 07 	sts	0x07FE, r25	; 0x8007fe <acc_step_rate+0x1>
   28ffa:	80 93 fd 07 	sts	0x07FD, r24	; 0x8007fd <acc_step_rate>
   28ffe:	2e a9       	ldd	r18, Y+54	; 0x36
   29000:	3f a9       	ldd	r19, Y+55	; 0x37
   29002:	28 17       	cp	r18, r24
   29004:	39 07       	cpc	r19, r25
   29006:	20 f4       	brcc	.+8      	; 0x29010 <__vector_17+0x1128>
   29008:	30 93 fe 07 	sts	0x07FE, r19	; 0x8007fe <acc_step_rate+0x1>
   2900c:	20 93 fd 07 	sts	0x07FD, r18	; 0x8007fd <acc_step_rate>
   29010:	80 91 fd 07 	lds	r24, 0x07FD	; 0x8007fd <acc_step_rate>
   29014:	90 91 fe 07 	lds	r25, 0x07FE	; 0x8007fe <acc_step_rate+0x1>
   29018:	81 34       	cpi	r24, 0x41	; 65
   2901a:	fc e9       	ldi	r31, 0x9C	; 156
   2901c:	9f 07       	cpc	r25, r31
   2901e:	08 f0       	brcs	.+2      	; 0x29022 <__vector_17+0x113a>
   29020:	94 c0       	rjmp	.+296    	; 0x2914a <__vector_17+0x1262>
   29022:	81 32       	cpi	r24, 0x21	; 33
   29024:	2e e4       	ldi	r18, 0x4E	; 78
   29026:	92 07       	cpc	r25, r18
   29028:	08 f4       	brcc	.+2      	; 0x2902c <__vector_17+0x1144>
   2902a:	92 c0       	rjmp	.+292    	; 0x29150 <__vector_17+0x1268>
   2902c:	96 95       	lsr	r25
   2902e:	87 95       	ror	r24
   29030:	96 95       	lsr	r25
   29032:	87 95       	ror	r24
   29034:	24 e0       	ldi	r18, 0x04	; 4
   29036:	20 93 fc 07 	sts	0x07FC, r18	; 0x8007fc <step_loops>
   2903a:	80 97       	sbiw	r24, 0x20	; 32
   2903c:	81 15       	cp	r24, r1
   2903e:	f8 e0       	ldi	r31, 0x08	; 8
   29040:	9f 07       	cpc	r25, r31
   29042:	08 f4       	brcc	.+2      	; 0x29046 <__vector_17+0x115e>
   29044:	97 c0       	rjmp	.+302    	; 0x29174 <__vector_17+0x128c>
   29046:	e9 2f       	mov	r30, r25
   29048:	ff 27       	eor	r31, r31
   2904a:	ee 0f       	add	r30, r30
   2904c:	ff 1f       	adc	r31, r31
   2904e:	ee 0f       	add	r30, r30
   29050:	ff 1f       	adc	r31, r31
   29052:	9f 01       	movw	r18, r30
   29054:	27 5c       	subi	r18, 0xC7	; 199
   29056:	3c 4b       	sbci	r19, 0xBC	; 188
   29058:	f9 01       	movw	r30, r18
   2905a:	32 96       	adiw	r30, 0x02	; 2
   2905c:	a5 91       	lpm	r26, Z+
   2905e:	b4 91       	lpm	r27, Z
   29060:	f9 01       	movw	r30, r18
   29062:	25 91       	lpm	r18, Z+
   29064:	34 91       	lpm	r19, Z
   29066:	b8 9f       	mul	r27, r24
   29068:	f0 01       	movw	r30, r0
   2906a:	a8 9f       	mul	r26, r24
   2906c:	00 0c       	add	r0, r0
   2906e:	e1 1d       	adc	r30, r1
   29070:	11 24       	eor	r1, r1
   29072:	f1 1d       	adc	r31, r1
   29074:	c9 01       	movw	r24, r18
   29076:	8e 1b       	sub	r24, r30
   29078:	9f 0b       	sbc	r25, r31
   2907a:	84 36       	cpi	r24, 0x64	; 100
   2907c:	91 05       	cpc	r25, r1
   2907e:	10 f4       	brcc	.+4      	; 0x29084 <__vector_17+0x119c>
   29080:	84 e6       	ldi	r24, 0x64	; 100
   29082:	90 e0       	ldi	r25, 0x00	; 0
   29084:	90 93 51 05 	sts	0x0551, r25	; 0x800551 <_ZL11nextMainISR.lto_priv.486+0x1>
   29088:	80 93 50 05 	sts	0x0550, r24	; 0x800550 <_ZL11nextMainISR.lto_priv.486>
   2908c:	90 93 4d 05 	sts	0x054D, r25	; 0x80054d <_ZL9main_Rate.lto_priv.488+0x1>
   29090:	80 93 4c 05 	sts	0x054C, r24	; 0x80054c <_ZL9main_Rate.lto_priv.488>
   29094:	48 0f       	add	r20, r24
   29096:	59 1f       	adc	r21, r25
   29098:	61 1d       	adc	r22, r1
   2909a:	71 1d       	adc	r23, r1
   2909c:	40 93 f8 07 	sts	0x07F8, r20	; 0x8007f8 <acceleration_time>
   290a0:	50 93 f9 07 	sts	0x07F9, r21	; 0x8007f9 <acceleration_time+0x1>
   290a4:	60 93 fa 07 	sts	0x07FA, r22	; 0x8007fa <acceleration_time+0x2>
   290a8:	70 93 fb 07 	sts	0x07FB, r23	; 0x8007fb <acceleration_time+0x3>
   290ac:	fe 01       	movw	r30, r28
   290ae:	e4 5b       	subi	r30, 0xB4	; 180
   290b0:	ff 4f       	sbci	r31, 0xFF	; 255
   290b2:	80 81       	ld	r24, Z
   290b4:	81 11       	cpse	r24, r1
   290b6:	7d c0       	rjmp	.+250    	; 0x291b2 <__vector_17+0x12ca>
   290b8:	80 e0       	ldi	r24, 0x00	; 0
   290ba:	80 ff       	sbrs	r24, 0
   290bc:	16 c0       	rjmp	.+44     	; 0x290ea <__vector_17+0x1202>
   290be:	9f ef       	ldi	r25, 0xFF	; 255
   290c0:	90 93 f4 07 	sts	0x07F4, r25	; 0x8007f4 <LA_phase>
   290c4:	e0 91 4a 05 	lds	r30, 0x054A	; 0x80054a <_ZL17current_adv_steps.lto_priv.489>
   290c8:	f0 91 4b 05 	lds	r31, 0x054B	; 0x80054b <_ZL17current_adv_steps.lto_priv.489+0x1>
   290cc:	20 91 f6 07 	lds	r18, 0x07F6	; 0x8007f6 <target_adv_steps>
   290d0:	30 91 f7 07 	lds	r19, 0x07F7	; 0x8007f7 <target_adv_steps+0x1>
   290d4:	e2 17       	cp	r30, r18
   290d6:	f3 07       	cpc	r31, r19
   290d8:	09 f0       	breq	.+2      	; 0x290dc <__vector_17+0x11f4>
   290da:	24 c2       	rjmp	.+1096   	; 0x29524 <__vector_17+0x163c>
   290dc:	8f ef       	ldi	r24, 0xFF	; 255
   290de:	9f ef       	ldi	r25, 0xFF	; 255
   290e0:	90 93 4f 05 	sts	0x054F, r25	; 0x80054f <_ZL14nextAdvanceISR.lto_priv.487+0x1>
   290e4:	80 93 4e 05 	sts	0x054E, r24	; 0x80054e <_ZL14nextAdvanceISR.lto_priv.487>
   290e8:	80 e0       	ldi	r24, 0x00	; 0
   290ea:	80 fd       	sbrc	r24, 0
   290ec:	07 c0       	rjmp	.+14     	; 0x290fc <__vector_17+0x1214>
   290ee:	80 91 4e 05 	lds	r24, 0x054E	; 0x80054e <_ZL14nextAdvanceISR.lto_priv.487>
   290f2:	90 91 4f 05 	lds	r25, 0x054F	; 0x80054f <_ZL14nextAdvanceISR.lto_priv.487+0x1>
   290f6:	01 96       	adiw	r24, 0x01	; 1
   290f8:	09 f4       	brne	.+2      	; 0x290fc <__vector_17+0x1214>
   290fa:	b2 c2       	rjmp	.+1380   	; 0x29660 <__vector_17+0x1778>
   290fc:	e0 91 4c 05 	lds	r30, 0x054C	; 0x80054c <_ZL9main_Rate.lto_priv.488>
   29100:	f0 91 4d 05 	lds	r31, 0x054D	; 0x80054d <_ZL9main_Rate.lto_priv.488+0x1>
   29104:	80 91 d5 07 	lds	r24, 0x07D5	; 0x8007d5 <eISR_Err>
   29108:	90 91 d6 07 	lds	r25, 0x07D6	; 0x8007d6 <eISR_Err+0x1>
   2910c:	a0 91 d7 07 	lds	r26, 0x07D7	; 0x8007d7 <eISR_Err+0x2>
   29110:	b0 91 d8 07 	lds	r27, 0x07D8	; 0x8007d8 <eISR_Err+0x3>
   29114:	8e 0f       	add	r24, r30
   29116:	9f 1f       	adc	r25, r31
   29118:	a1 1d       	adc	r26, r1
   2911a:	b1 1d       	adc	r27, r1
   2911c:	c3 5b       	subi	r28, 0xB3	; 179
   2911e:	df 4f       	sbci	r29, 0xFF	; 255
   29120:	08 81       	ld	r16, Y
   29122:	19 81       	ldd	r17, Y+1	; 0x01
   29124:	30 e0       	ldi	r19, 0x00	; 0
   29126:	20 e0       	ldi	r18, 0x00	; 0
   29128:	60 e0       	ldi	r22, 0x00	; 0
   2912a:	80 17       	cp	r24, r16
   2912c:	91 07       	cpc	r25, r17
   2912e:	a2 07       	cpc	r26, r18
   29130:	b3 07       	cpc	r27, r19
   29132:	08 f4       	brcc	.+2      	; 0x29136 <__vector_17+0x124e>
   29134:	27 c2       	rjmp	.+1102   	; 0x29584 <__vector_17+0x169c>
   29136:	6f 5f       	subi	r22, 0xFF	; 255
   29138:	80 1b       	sub	r24, r16
   2913a:	91 0b       	sbc	r25, r17
   2913c:	a2 0b       	sbc	r26, r18
   2913e:	b3 0b       	sbc	r27, r19
   29140:	f4 cf       	rjmp	.-24     	; 0x2912a <__vector_17+0x1242>
   29142:	80 91 0b 01 	lds	r24, 0x010B	; 0x80010b <__TEXT_REGION_LENGTH__+0x7c210b>
   29146:	8f 7b       	andi	r24, 0xBF	; 191
   29148:	11 cf       	rjmp	.-478    	; 0x28f6c <__vector_17+0x1084>
   2914a:	80 e4       	ldi	r24, 0x40	; 64
   2914c:	9c e9       	ldi	r25, 0x9C	; 156
   2914e:	6e cf       	rjmp	.-292    	; 0x2902c <__vector_17+0x1144>
   29150:	81 31       	cpi	r24, 0x11	; 17
   29152:	e7 e2       	ldi	r30, 0x27	; 39
   29154:	9e 07       	cpc	r25, r30
   29156:	20 f0       	brcs	.+8      	; 0x29160 <__vector_17+0x1278>
   29158:	96 95       	lsr	r25
   2915a:	87 95       	ror	r24
   2915c:	22 e0       	ldi	r18, 0x02	; 2
   2915e:	6b cf       	rjmp	.-298    	; 0x29036 <__vector_17+0x114e>
   29160:	21 e0       	ldi	r18, 0x01	; 1
   29162:	20 93 fc 07 	sts	0x07FC, r18	; 0x8007fc <step_loops>
   29166:	80 32       	cpi	r24, 0x20	; 32
   29168:	91 05       	cpc	r25, r1
   2916a:	08 f0       	brcs	.+2      	; 0x2916e <__vector_17+0x1286>
   2916c:	66 cf       	rjmp	.-308    	; 0x2903a <__vector_17+0x1152>
   2916e:	80 e2       	ldi	r24, 0x20	; 32
   29170:	90 e0       	ldi	r25, 0x00	; 0
   29172:	63 cf       	rjmp	.-314    	; 0x2903a <__vector_17+0x1152>
   29174:	9c 01       	movw	r18, r24
   29176:	36 95       	lsr	r19
   29178:	27 95       	ror	r18
   2917a:	2c 7f       	andi	r18, 0xFC	; 252
   2917c:	27 5c       	subi	r18, 0xC7	; 199
   2917e:	30 4c       	sbci	r19, 0xC0	; 192
   29180:	f9 01       	movw	r30, r18
   29182:	a5 91       	lpm	r26, Z+
   29184:	b4 91       	lpm	r27, Z
   29186:	f9 01       	movw	r30, r18
   29188:	32 96       	adiw	r30, 0x02	; 2
   2918a:	05 91       	lpm	r16, Z+
   2918c:	14 91       	lpm	r17, Z
   2918e:	87 70       	andi	r24, 0x07	; 7
   29190:	99 27       	eor	r25, r25
   29192:	80 9f       	mul	r24, r16
   29194:	90 01       	movw	r18, r0
   29196:	81 9f       	mul	r24, r17
   29198:	30 0d       	add	r19, r0
   2919a:	90 9f       	mul	r25, r16
   2919c:	30 0d       	add	r19, r0
   2919e:	11 24       	eor	r1, r1
   291a0:	f3 e0       	ldi	r31, 0x03	; 3
   291a2:	36 95       	lsr	r19
   291a4:	27 95       	ror	r18
   291a6:	fa 95       	dec	r31
   291a8:	e1 f7       	brne	.-8      	; 0x291a2 <__vector_17+0x12ba>
   291aa:	cd 01       	movw	r24, r26
   291ac:	82 1b       	sub	r24, r18
   291ae:	93 0b       	sbc	r25, r19
   291b0:	64 cf       	rjmp	.-312    	; 0x2907a <__vector_17+0x1192>
   291b2:	40 91 df 07 	lds	r20, 0x07DF	; 0x8007df <step_events_completed>
   291b6:	50 91 e0 07 	lds	r21, 0x07E0	; 0x8007e0 <step_events_completed+0x1>
   291ba:	60 91 e1 07 	lds	r22, 0x07E1	; 0x8007e1 <step_events_completed+0x2>
   291be:	70 91 e2 07 	lds	r23, 0x07E2	; 0x8007e2 <step_events_completed+0x3>
   291c2:	80 91 fc 07 	lds	r24, 0x07FC	; 0x8007fc <step_loops>
   291c6:	90 e0       	ldi	r25, 0x00	; 0
   291c8:	b0 e0       	ldi	r27, 0x00	; 0
   291ca:	a0 e0       	ldi	r26, 0x00	; 0
   291cc:	84 17       	cp	r24, r20
   291ce:	95 07       	cpc	r25, r21
   291d0:	a6 07       	cpc	r26, r22
   291d2:	b7 07       	cpc	r27, r23
   291d4:	08 f4       	brcc	.+2      	; 0x291d8 <__vector_17+0x12f0>
   291d6:	70 cf       	rjmp	.-288    	; 0x290b8 <__vector_17+0x11d0>
   291d8:	80 91 e3 07 	lds	r24, 0x07E3	; 0x8007e3 <e_extruding>
   291dc:	81 11       	cpse	r24, r1
   291de:	02 c0       	rjmp	.+4      	; 0x291e4 <__vector_17+0x12fc>
   291e0:	83 e0       	ldi	r24, 0x03	; 3
   291e2:	6b cf       	rjmp	.-298    	; 0x290ba <__vector_17+0x11d2>
   291e4:	80 91 4a 05 	lds	r24, 0x054A	; 0x80054a <_ZL17current_adv_steps.lto_priv.489>
   291e8:	90 91 4b 05 	lds	r25, 0x054B	; 0x80054b <_ZL17current_adv_steps.lto_priv.489+0x1>
   291ec:	20 91 f6 07 	lds	r18, 0x07F6	; 0x8007f6 <target_adv_steps>
   291f0:	30 91 f7 07 	lds	r19, 0x07F7	; 0x8007f7 <target_adv_steps+0x1>
   291f4:	28 17       	cp	r18, r24
   291f6:	39 07       	cpc	r19, r25
   291f8:	98 f7       	brcc	.-26     	; 0x291e0 <__vector_17+0x12f8>
   291fa:	90 93 f7 07 	sts	0x07F7, r25	; 0x8007f7 <target_adv_steps+0x1>
   291fe:	80 93 f6 07 	sts	0x07F6, r24	; 0x8007f6 <target_adv_steps>
   29202:	ee cf       	rjmp	.-36     	; 0x291e0 <__vector_17+0x12f8>
   29204:	80 91 df 07 	lds	r24, 0x07DF	; 0x8007df <step_events_completed>
   29208:	90 91 e0 07 	lds	r25, 0x07E0	; 0x8007e0 <step_events_completed+0x1>
   2920c:	a0 91 e1 07 	lds	r26, 0x07E1	; 0x8007e1 <step_events_completed+0x2>
   29210:	b0 91 e2 07 	lds	r27, 0x07E2	; 0x8007e2 <step_events_completed+0x3>
   29214:	4d 8d       	ldd	r20, Y+29	; 0x1d
   29216:	5e 8d       	ldd	r21, Y+30	; 0x1e
   29218:	6f 8d       	ldd	r22, Y+31	; 0x1f
   2921a:	78 a1       	ldd	r23, Y+32	; 0x20
   2921c:	48 17       	cp	r20, r24
   2921e:	59 07       	cpc	r21, r25
   29220:	6a 07       	cpc	r22, r26
   29222:	7b 07       	cpc	r23, r27
   29224:	08 f0       	brcs	.+2      	; 0x29228 <__vector_17+0x1340>
   29226:	e3 c0       	rjmp	.+454    	; 0x293ee <__vector_17+0x1506>
   29228:	c0 90 00 08 	lds	r12, 0x0800	; 0x800800 <deceleration_time>
   2922c:	d0 90 01 08 	lds	r13, 0x0801	; 0x800801 <deceleration_time+0x1>
   29230:	e0 90 02 08 	lds	r14, 0x0802	; 0x800802 <deceleration_time+0x2>
   29234:	f0 90 03 08 	lds	r15, 0x0803	; 0x800803 <deceleration_time+0x3>
   29238:	6c 88       	ldd	r6, Y+20	; 0x14
   2923a:	7d 88       	ldd	r7, Y+21	; 0x15
   2923c:	8e 88       	ldd	r8, Y+22	; 0x16
   2923e:	aa 27       	eor	r26, r26
   29240:	c7 9c       	mul	r12, r7
   29242:	b1 2d       	mov	r27, r1
   29244:	d8 9c       	mul	r13, r8
   29246:	f0 01       	movw	r30, r0
   29248:	e8 9c       	mul	r14, r8
   2924a:	f0 0d       	add	r31, r0
   2924c:	e7 9c       	mul	r14, r7
   2924e:	e0 0d       	add	r30, r0
   29250:	f1 1d       	adc	r31, r1
   29252:	c8 9c       	mul	r12, r8
   29254:	b0 0d       	add	r27, r0
   29256:	e1 1d       	adc	r30, r1
   29258:	fa 1f       	adc	r31, r26
   2925a:	d7 9c       	mul	r13, r7
   2925c:	b0 0d       	add	r27, r0
   2925e:	e1 1d       	adc	r30, r1
   29260:	fa 1f       	adc	r31, r26
   29262:	e6 9c       	mul	r14, r6
   29264:	b0 0d       	add	r27, r0
   29266:	e1 1d       	adc	r30, r1
   29268:	fa 1f       	adc	r31, r26
   2926a:	d6 9c       	mul	r13, r6
   2926c:	b1 0d       	add	r27, r1
   2926e:	ea 1f       	adc	r30, r26
   29270:	fa 1f       	adc	r31, r26
   29272:	bb 0f       	add	r27, r27
   29274:	ea 1f       	adc	r30, r26
   29276:	fa 1f       	adc	r31, r26
   29278:	11 24       	eor	r1, r1
   2927a:	20 91 fd 07 	lds	r18, 0x07FD	; 0x8007fd <acc_step_rate>
   2927e:	30 91 fe 07 	lds	r19, 0x07FE	; 0x8007fe <acc_step_rate+0x1>
   29282:	8e ad       	ldd	r24, Y+62	; 0x3e
   29284:	9f ad       	ldd	r25, Y+63	; 0x3f
   29286:	2e 17       	cp	r18, r30
   29288:	3f 07       	cpc	r19, r31
   2928a:	30 f0       	brcs	.+12     	; 0x29298 <__vector_17+0x13b0>
   2928c:	2e 1b       	sub	r18, r30
   2928e:	3f 0b       	sbc	r19, r31
   29290:	82 17       	cp	r24, r18
   29292:	93 07       	cpc	r25, r19
   29294:	08 f4       	brcc	.+2      	; 0x29298 <__vector_17+0x13b0>
   29296:	c9 01       	movw	r24, r18
   29298:	81 34       	cpi	r24, 0x41	; 65
   2929a:	2c e9       	ldi	r18, 0x9C	; 156
   2929c:	92 07       	cpc	r25, r18
   2929e:	08 f0       	brcs	.+2      	; 0x292a2 <__vector_17+0x13ba>
   292a0:	75 c0       	rjmp	.+234    	; 0x2938c <__vector_17+0x14a4>
   292a2:	81 32       	cpi	r24, 0x21	; 33
   292a4:	ee e4       	ldi	r30, 0x4E	; 78
   292a6:	9e 07       	cpc	r25, r30
   292a8:	08 f4       	brcc	.+2      	; 0x292ac <__vector_17+0x13c4>
   292aa:	73 c0       	rjmp	.+230    	; 0x29392 <__vector_17+0x14aa>
   292ac:	96 95       	lsr	r25
   292ae:	87 95       	ror	r24
   292b0:	96 95       	lsr	r25
   292b2:	87 95       	ror	r24
   292b4:	24 e0       	ldi	r18, 0x04	; 4
   292b6:	20 93 fc 07 	sts	0x07FC, r18	; 0x8007fc <step_loops>
   292ba:	80 97       	sbiw	r24, 0x20	; 32
   292bc:	81 15       	cp	r24, r1
   292be:	28 e0       	ldi	r18, 0x08	; 8
   292c0:	92 07       	cpc	r25, r18
   292c2:	08 f4       	brcc	.+2      	; 0x292c6 <__vector_17+0x13de>
   292c4:	78 c0       	rjmp	.+240    	; 0x293b6 <__vector_17+0x14ce>
   292c6:	e9 2f       	mov	r30, r25
   292c8:	ff 27       	eor	r31, r31
   292ca:	ee 0f       	add	r30, r30
   292cc:	ff 1f       	adc	r31, r31
   292ce:	ee 0f       	add	r30, r30
   292d0:	ff 1f       	adc	r31, r31
   292d2:	9f 01       	movw	r18, r30
   292d4:	27 5c       	subi	r18, 0xC7	; 199
   292d6:	3c 4b       	sbci	r19, 0xBC	; 188
   292d8:	f9 01       	movw	r30, r18
   292da:	32 96       	adiw	r30, 0x02	; 2
   292dc:	a5 91       	lpm	r26, Z+
   292de:	b4 91       	lpm	r27, Z
   292e0:	f9 01       	movw	r30, r18
   292e2:	25 91       	lpm	r18, Z+
   292e4:	34 91       	lpm	r19, Z
   292e6:	b8 9f       	mul	r27, r24
   292e8:	f0 01       	movw	r30, r0
   292ea:	a8 9f       	mul	r26, r24
   292ec:	00 0c       	add	r0, r0
   292ee:	e1 1d       	adc	r30, r1
   292f0:	11 24       	eor	r1, r1
   292f2:	f1 1d       	adc	r31, r1
   292f4:	2e 1b       	sub	r18, r30
   292f6:	3f 0b       	sbc	r19, r31
   292f8:	c9 01       	movw	r24, r18
   292fa:	24 36       	cpi	r18, 0x64	; 100
   292fc:	31 05       	cpc	r19, r1
   292fe:	10 f4       	brcc	.+4      	; 0x29304 <__vector_17+0x141c>
   29300:	84 e6       	ldi	r24, 0x64	; 100
   29302:	90 e0       	ldi	r25, 0x00	; 0
   29304:	90 93 51 05 	sts	0x0551, r25	; 0x800551 <_ZL11nextMainISR.lto_priv.486+0x1>
   29308:	80 93 50 05 	sts	0x0550, r24	; 0x800550 <_ZL11nextMainISR.lto_priv.486>
   2930c:	90 93 4d 05 	sts	0x054D, r25	; 0x80054d <_ZL9main_Rate.lto_priv.488+0x1>
   29310:	80 93 4c 05 	sts	0x054C, r24	; 0x80054c <_ZL9main_Rate.lto_priv.488>
   29314:	c8 0e       	add	r12, r24
   29316:	d9 1e       	adc	r13, r25
   29318:	e1 1c       	adc	r14, r1
   2931a:	f1 1c       	adc	r15, r1
   2931c:	c0 92 00 08 	sts	0x0800, r12	; 0x800800 <deceleration_time>
   29320:	d0 92 01 08 	sts	0x0801, r13	; 0x800801 <deceleration_time+0x1>
   29324:	e0 92 02 08 	sts	0x0802, r14	; 0x800802 <deceleration_time+0x2>
   29328:	f0 92 03 08 	sts	0x0803, r15	; 0x800803 <deceleration_time+0x3>
   2932c:	fe 01       	movw	r30, r28
   2932e:	e4 5b       	subi	r30, 0xB4	; 180
   29330:	ff 4f       	sbci	r31, 0xFF	; 255
   29332:	80 81       	ld	r24, Z
   29334:	88 23       	and	r24, r24
   29336:	09 f4       	brne	.+2      	; 0x2933a <__vector_17+0x1452>
   29338:	bf ce       	rjmp	.-642    	; 0x290b8 <__vector_17+0x11d0>
   2933a:	80 91 df 07 	lds	r24, 0x07DF	; 0x8007df <step_events_completed>
   2933e:	90 91 e0 07 	lds	r25, 0x07E0	; 0x8007e0 <step_events_completed+0x1>
   29342:	a0 91 e1 07 	lds	r26, 0x07E1	; 0x8007e1 <step_events_completed+0x2>
   29346:	b0 91 e2 07 	lds	r27, 0x07E2	; 0x8007e2 <step_events_completed+0x3>
   2934a:	20 91 fc 07 	lds	r18, 0x07FC	; 0x8007fc <step_loops>
   2934e:	42 0f       	add	r20, r18
   29350:	51 1d       	adc	r21, r1
   29352:	61 1d       	adc	r22, r1
   29354:	71 1d       	adc	r23, r1
   29356:	48 17       	cp	r20, r24
   29358:	59 07       	cpc	r21, r25
   2935a:	6a 07       	cpc	r22, r26
   2935c:	7b 07       	cpc	r23, r27
   2935e:	08 f4       	brcc	.+2      	; 0x29362 <__vector_17+0x147a>
   29360:	ab ce       	rjmp	.-682    	; 0x290b8 <__vector_17+0x11d0>
   29362:	35 96       	adiw	r30, 0x05	; 5
   29364:	20 81       	ld	r18, Z
   29366:	31 81       	ldd	r19, Z+1	; 0x01
   29368:	30 93 f7 07 	sts	0x07F7, r19	; 0x8007f7 <target_adv_steps+0x1>
   2936c:	20 93 f6 07 	sts	0x07F6, r18	; 0x8007f6 <target_adv_steps>
   29370:	80 91 e3 07 	lds	r24, 0x07E3	; 0x8007e3 <e_extruding>
   29374:	88 23       	and	r24, r24
   29376:	09 f4       	brne	.+2      	; 0x2937a <__vector_17+0x1492>
   29378:	33 cf       	rjmp	.-410    	; 0x291e0 <__vector_17+0x12f8>
   2937a:	80 91 4a 05 	lds	r24, 0x054A	; 0x80054a <_ZL17current_adv_steps.lto_priv.489>
   2937e:	90 91 4b 05 	lds	r25, 0x054B	; 0x80054b <_ZL17current_adv_steps.lto_priv.489+0x1>
   29382:	82 17       	cp	r24, r18
   29384:	93 07       	cpc	r25, r19
   29386:	08 f0       	brcs	.+2      	; 0x2938a <__vector_17+0x14a2>
   29388:	2b cf       	rjmp	.-426    	; 0x291e0 <__vector_17+0x12f8>
   2938a:	37 cf       	rjmp	.-402    	; 0x291fa <__vector_17+0x1312>
   2938c:	80 e4       	ldi	r24, 0x40	; 64
   2938e:	9c e9       	ldi	r25, 0x9C	; 156
   29390:	8d cf       	rjmp	.-230    	; 0x292ac <__vector_17+0x13c4>
   29392:	81 31       	cpi	r24, 0x11	; 17
   29394:	f7 e2       	ldi	r31, 0x27	; 39
   29396:	9f 07       	cpc	r25, r31
   29398:	20 f0       	brcs	.+8      	; 0x293a2 <__vector_17+0x14ba>
   2939a:	96 95       	lsr	r25
   2939c:	87 95       	ror	r24
   2939e:	22 e0       	ldi	r18, 0x02	; 2
   293a0:	8a cf       	rjmp	.-236    	; 0x292b6 <__vector_17+0x13ce>
   293a2:	21 e0       	ldi	r18, 0x01	; 1
   293a4:	20 93 fc 07 	sts	0x07FC, r18	; 0x8007fc <step_loops>
   293a8:	80 32       	cpi	r24, 0x20	; 32
   293aa:	91 05       	cpc	r25, r1
   293ac:	08 f0       	brcs	.+2      	; 0x293b0 <__vector_17+0x14c8>
   293ae:	85 cf       	rjmp	.-246    	; 0x292ba <__vector_17+0x13d2>
   293b0:	80 e2       	ldi	r24, 0x20	; 32
   293b2:	90 e0       	ldi	r25, 0x00	; 0
   293b4:	82 cf       	rjmp	.-252    	; 0x292ba <__vector_17+0x13d2>
   293b6:	dc 01       	movw	r26, r24
   293b8:	b6 95       	lsr	r27
   293ba:	a7 95       	ror	r26
   293bc:	ac 7f       	andi	r26, 0xFC	; 252
   293be:	a7 5c       	subi	r26, 0xC7	; 199
   293c0:	b0 4c       	sbci	r27, 0xC0	; 192
   293c2:	fd 01       	movw	r30, r26
   293c4:	25 91       	lpm	r18, Z+
   293c6:	34 91       	lpm	r19, Z
   293c8:	fd 01       	movw	r30, r26
   293ca:	32 96       	adiw	r30, 0x02	; 2
   293cc:	a5 91       	lpm	r26, Z+
   293ce:	b4 91       	lpm	r27, Z
   293d0:	87 70       	andi	r24, 0x07	; 7
   293d2:	99 27       	eor	r25, r25
   293d4:	8a 9f       	mul	r24, r26
   293d6:	f0 01       	movw	r30, r0
   293d8:	8b 9f       	mul	r24, r27
   293da:	f0 0d       	add	r31, r0
   293dc:	9a 9f       	mul	r25, r26
   293de:	f0 0d       	add	r31, r0
   293e0:	11 24       	eor	r1, r1
   293e2:	a3 e0       	ldi	r26, 0x03	; 3
   293e4:	f6 95       	lsr	r31
   293e6:	e7 95       	ror	r30
   293e8:	aa 95       	dec	r26
   293ea:	e1 f7       	brne	.-8      	; 0x293e4 <__vector_17+0x14fc>
   293ec:	83 cf       	rjmp	.-250    	; 0x292f4 <__vector_17+0x140c>
   293ee:	80 91 ff 07 	lds	r24, 0x07FF	; 0x8007ff <step_loops_nominal>
   293f2:	88 23       	and	r24, r24
   293f4:	71 f0       	breq	.+28     	; 0x29412 <__vector_17+0x152a>
   293f6:	80 e0       	ldi	r24, 0x00	; 0
   293f8:	20 91 d9 07 	lds	r18, 0x07D9	; 0x8007d9 <OCR1A_nominal>
   293fc:	30 91 da 07 	lds	r19, 0x07DA	; 0x8007da <OCR1A_nominal+0x1>
   29400:	30 93 51 05 	sts	0x0551, r19	; 0x800551 <_ZL11nextMainISR.lto_priv.486+0x1>
   29404:	20 93 50 05 	sts	0x0550, r18	; 0x800550 <_ZL11nextMainISR.lto_priv.486>
   29408:	30 93 4d 05 	sts	0x054D, r19	; 0x80054d <_ZL9main_Rate.lto_priv.488+0x1>
   2940c:	20 93 4c 05 	sts	0x054C, r18	; 0x80054c <_ZL9main_Rate.lto_priv.488>
   29410:	54 ce       	rjmp	.-856    	; 0x290ba <__vector_17+0x11d2>
   29412:	8e a9       	ldd	r24, Y+54	; 0x36
   29414:	9f a9       	ldd	r25, Y+55	; 0x37
   29416:	81 34       	cpi	r24, 0x41	; 65
   29418:	4c e9       	ldi	r20, 0x9C	; 156
   2941a:	94 07       	cpc	r25, r20
   2941c:	08 f0       	brcs	.+2      	; 0x29420 <__vector_17+0x1538>
   2941e:	4e c0       	rjmp	.+156    	; 0x294bc <__vector_17+0x15d4>
   29420:	81 32       	cpi	r24, 0x21	; 33
   29422:	5e e4       	ldi	r21, 0x4E	; 78
   29424:	95 07       	cpc	r25, r21
   29426:	08 f4       	brcc	.+2      	; 0x2942a <__vector_17+0x1542>
   29428:	4c c0       	rjmp	.+152    	; 0x294c2 <__vector_17+0x15da>
   2942a:	96 95       	lsr	r25
   2942c:	87 95       	ror	r24
   2942e:	96 95       	lsr	r25
   29430:	87 95       	ror	r24
   29432:	24 e0       	ldi	r18, 0x04	; 4
   29434:	20 93 fc 07 	sts	0x07FC, r18	; 0x8007fc <step_loops>
   29438:	80 97       	sbiw	r24, 0x20	; 32
   2943a:	81 15       	cp	r24, r1
   2943c:	f8 e0       	ldi	r31, 0x08	; 8
   2943e:	9f 07       	cpc	r25, r31
   29440:	08 f4       	brcc	.+2      	; 0x29444 <__vector_17+0x155c>
   29442:	51 c0       	rjmp	.+162    	; 0x294e6 <__vector_17+0x15fe>
   29444:	e9 2f       	mov	r30, r25
   29446:	ff 27       	eor	r31, r31
   29448:	ee 0f       	add	r30, r30
   2944a:	ff 1f       	adc	r31, r31
   2944c:	ee 0f       	add	r30, r30
   2944e:	ff 1f       	adc	r31, r31
   29450:	9f 01       	movw	r18, r30
   29452:	27 5c       	subi	r18, 0xC7	; 199
   29454:	3c 4b       	sbci	r19, 0xBC	; 188
   29456:	f9 01       	movw	r30, r18
   29458:	32 96       	adiw	r30, 0x02	; 2
   2945a:	65 91       	lpm	r22, Z+
   2945c:	74 91       	lpm	r23, Z
   2945e:	f9 01       	movw	r30, r18
   29460:	25 91       	lpm	r18, Z+
   29462:	34 91       	lpm	r19, Z
   29464:	78 9f       	mul	r23, r24
   29466:	a0 01       	movw	r20, r0
   29468:	68 9f       	mul	r22, r24
   2946a:	00 0c       	add	r0, r0
   2946c:	41 1d       	adc	r20, r1
   2946e:	11 24       	eor	r1, r1
   29470:	51 1d       	adc	r21, r1
   29472:	c9 01       	movw	r24, r18
   29474:	84 1b       	sub	r24, r20
   29476:	95 0b       	sbc	r25, r21
   29478:	84 36       	cpi	r24, 0x64	; 100
   2947a:	91 05       	cpc	r25, r1
   2947c:	10 f4       	brcc	.+4      	; 0x29482 <__vector_17+0x159a>
   2947e:	84 e6       	ldi	r24, 0x64	; 100
   29480:	90 e0       	ldi	r25, 0x00	; 0
   29482:	90 93 da 07 	sts	0x07DA, r25	; 0x8007da <OCR1A_nominal+0x1>
   29486:	80 93 d9 07 	sts	0x07D9, r24	; 0x8007d9 <OCR1A_nominal>
   2948a:	80 91 fc 07 	lds	r24, 0x07FC	; 0x8007fc <step_loops>
   2948e:	80 93 ff 07 	sts	0x07FF, r24	; 0x8007ff <step_loops_nominal>
   29492:	fe 01       	movw	r30, r28
   29494:	e4 5b       	subi	r30, 0xB4	; 180
   29496:	ff 4f       	sbci	r31, 0xFF	; 255
   29498:	80 81       	ld	r24, Z
   2949a:	88 23       	and	r24, r24
   2949c:	09 f4       	brne	.+2      	; 0x294a0 <__vector_17+0x15b8>
   2949e:	ab cf       	rjmp	.-170    	; 0x293f6 <__vector_17+0x150e>
   294a0:	80 91 e3 07 	lds	r24, 0x07E3	; 0x8007e3 <e_extruding>
   294a4:	88 23       	and	r24, r24
   294a6:	41 f0       	breq	.+16     	; 0x294b8 <__vector_17+0x15d0>
   294a8:	80 91 4a 05 	lds	r24, 0x054A	; 0x80054a <_ZL17current_adv_steps.lto_priv.489>
   294ac:	90 91 4b 05 	lds	r25, 0x054B	; 0x80054b <_ZL17current_adv_steps.lto_priv.489+0x1>
   294b0:	90 93 f7 07 	sts	0x07F7, r25	; 0x8007f7 <target_adv_steps+0x1>
   294b4:	80 93 f6 07 	sts	0x07F6, r24	; 0x8007f6 <target_adv_steps>
   294b8:	81 e0       	ldi	r24, 0x01	; 1
   294ba:	9e cf       	rjmp	.-196    	; 0x293f8 <__vector_17+0x1510>
   294bc:	80 e4       	ldi	r24, 0x40	; 64
   294be:	9c e9       	ldi	r25, 0x9C	; 156
   294c0:	b4 cf       	rjmp	.-152    	; 0x2942a <__vector_17+0x1542>
   294c2:	81 31       	cpi	r24, 0x11	; 17
   294c4:	e7 e2       	ldi	r30, 0x27	; 39
   294c6:	9e 07       	cpc	r25, r30
   294c8:	20 f0       	brcs	.+8      	; 0x294d2 <__vector_17+0x15ea>
   294ca:	96 95       	lsr	r25
   294cc:	87 95       	ror	r24
   294ce:	22 e0       	ldi	r18, 0x02	; 2
   294d0:	b1 cf       	rjmp	.-158    	; 0x29434 <__vector_17+0x154c>
   294d2:	21 e0       	ldi	r18, 0x01	; 1
   294d4:	20 93 fc 07 	sts	0x07FC, r18	; 0x8007fc <step_loops>
   294d8:	80 32       	cpi	r24, 0x20	; 32
   294da:	91 05       	cpc	r25, r1
   294dc:	08 f0       	brcs	.+2      	; 0x294e0 <__vector_17+0x15f8>
   294de:	ac cf       	rjmp	.-168    	; 0x29438 <__vector_17+0x1550>
   294e0:	80 e2       	ldi	r24, 0x20	; 32
   294e2:	90 e0       	ldi	r25, 0x00	; 0
   294e4:	a9 cf       	rjmp	.-174    	; 0x29438 <__vector_17+0x1550>
   294e6:	9c 01       	movw	r18, r24
   294e8:	36 95       	lsr	r19
   294ea:	27 95       	ror	r18
   294ec:	2c 7f       	andi	r18, 0xFC	; 252
   294ee:	27 5c       	subi	r18, 0xC7	; 199
   294f0:	30 4c       	sbci	r19, 0xC0	; 192
   294f2:	f9 01       	movw	r30, r18
   294f4:	45 91       	lpm	r20, Z+
   294f6:	54 91       	lpm	r21, Z
   294f8:	f9 01       	movw	r30, r18
   294fa:	32 96       	adiw	r30, 0x02	; 2
   294fc:	65 91       	lpm	r22, Z+
   294fe:	74 91       	lpm	r23, Z
   29500:	87 70       	andi	r24, 0x07	; 7
   29502:	99 27       	eor	r25, r25
   29504:	86 9f       	mul	r24, r22
   29506:	90 01       	movw	r18, r0
   29508:	87 9f       	mul	r24, r23
   2950a:	30 0d       	add	r19, r0
   2950c:	96 9f       	mul	r25, r22
   2950e:	30 0d       	add	r19, r0
   29510:	11 24       	eor	r1, r1
   29512:	a3 e0       	ldi	r26, 0x03	; 3
   29514:	36 95       	lsr	r19
   29516:	27 95       	ror	r18
   29518:	aa 95       	dec	r26
   2951a:	e1 f7       	brne	.-8      	; 0x29514 <__vector_17+0x162c>
   2951c:	ca 01       	movw	r24, r20
   2951e:	82 1b       	sub	r24, r18
   29520:	93 0b       	sbc	r25, r19
   29522:	aa cf       	rjmp	.-172    	; 0x29478 <__vector_17+0x1590>
   29524:	de 01       	movw	r26, r28
   29526:	a3 5b       	subi	r26, 0xB3	; 179
   29528:	bf 4f       	sbci	r27, 0xFF	; 255
   2952a:	4d 91       	ld	r20, X+
   2952c:	5c 91       	ld	r21, X
   2952e:	11 97       	sbiw	r26, 0x01	; 1
   29530:	70 e0       	ldi	r23, 0x00	; 0
   29532:	60 e0       	ldi	r22, 0x00	; 0
   29534:	40 93 d5 07 	sts	0x07D5, r20	; 0x8007d5 <eISR_Err>
   29538:	50 93 d6 07 	sts	0x07D6, r21	; 0x8007d6 <eISR_Err+0x1>
   2953c:	60 93 d7 07 	sts	0x07D7, r22	; 0x8007d7 <eISR_Err+0x2>
   29540:	70 93 d8 07 	sts	0x07D8, r23	; 0x8007d8 <eISR_Err+0x3>
   29544:	16 96       	adiw	r26, 0x06	; 6
   29546:	9c 91       	ld	r25, X
   29548:	90 93 d4 07 	sts	0x07D4, r25	; 0x8007d4 <e_step_loops>
   2954c:	98 2f       	mov	r25, r24
   2954e:	92 70       	andi	r25, 0x02	; 2
   29550:	09 f4       	brne	.+2      	; 0x29554 <__vector_17+0x166c>
   29552:	cb cd       	rjmp	.-1130   	; 0x290ea <__vector_17+0x1202>
   29554:	90 91 e3 07 	lds	r25, 0x07E3	; 0x8007e3 <e_extruding>
   29558:	99 23       	and	r25, r25
   2955a:	09 f4       	brne	.+2      	; 0x2955e <__vector_17+0x1676>
   2955c:	c6 cd       	rjmp	.-1140   	; 0x290ea <__vector_17+0x1202>
   2955e:	2e 17       	cp	r18, r30
   29560:	3f 07       	cpc	r19, r31
   29562:	08 f0       	brcs	.+2      	; 0x29566 <__vector_17+0x167e>
   29564:	c2 cd       	rjmp	.-1148   	; 0x290ea <__vector_17+0x1202>
   29566:	44 0f       	add	r20, r20
   29568:	55 1f       	adc	r21, r21
   2956a:	66 1f       	adc	r22, r22
   2956c:	77 1f       	adc	r23, r23
   2956e:	40 93 d5 07 	sts	0x07D5, r20	; 0x8007d5 <eISR_Err>
   29572:	50 93 d6 07 	sts	0x07D6, r21	; 0x8007d6 <eISR_Err+0x1>
   29576:	60 93 d7 07 	sts	0x07D7, r22	; 0x8007d7 <eISR_Err+0x2>
   2957a:	70 93 d8 07 	sts	0x07D8, r23	; 0x8007d8 <eISR_Err+0x3>
   2957e:	10 92 f4 07 	sts	0x07F4, r1	; 0x8007f4 <LA_phase>
   29582:	b3 cd       	rjmp	.-1178   	; 0x290ea <__vector_17+0x1202>
   29584:	80 93 d5 07 	sts	0x07D5, r24	; 0x8007d5 <eISR_Err>
   29588:	90 93 d6 07 	sts	0x07D6, r25	; 0x8007d6 <eISR_Err+0x1>
   2958c:	a0 93 d7 07 	sts	0x07D7, r26	; 0x8007d7 <eISR_Err+0x2>
   29590:	b0 93 d8 07 	sts	0x07D8, r27	; 0x8007d8 <eISR_Err+0x3>
   29594:	61 11       	cpse	r22, r1
   29596:	1b c0       	rjmp	.+54     	; 0x295ce <__vector_17+0x16e6>
   29598:	f0 93 d3 07 	sts	0x07D3, r31	; 0x8007d3 <eISR_Rate+0x1>
   2959c:	e0 93 d2 07 	sts	0x07D2, r30	; 0x8007d2 <eISR_Rate>
   295a0:	f0 93 4f 05 	sts	0x054F, r31	; 0x80054f <_ZL14nextAdvanceISR.lto_priv.487+0x1>
   295a4:	e0 93 4e 05 	sts	0x054E, r30	; 0x80054e <_ZL14nextAdvanceISR.lto_priv.487>
   295a8:	80 91 f4 07 	lds	r24, 0x07F4	; 0x8007f4 <LA_phase>
   295ac:	87 fd       	sbrc	r24, 7
   295ae:	58 c0       	rjmp	.+176    	; 0x29660 <__vector_17+0x1778>
   295b0:	80 91 fc 07 	lds	r24, 0x07FC	; 0x8007fc <step_loops>
   295b4:	10 91 d4 07 	lds	r17, 0x07D4	; 0x8007d4 <e_step_loops>
   295b8:	28 81       	ld	r18, Y
   295ba:	39 81       	ldd	r19, Y+1	; 0x01
   295bc:	81 13       	cpse	r24, r17
   295be:	35 c0       	rjmp	.+106    	; 0x2962a <__vector_17+0x1742>
   295c0:	81 e0       	ldi	r24, 0x01	; 1
   295c2:	2e 17       	cp	r18, r30
   295c4:	3f 07       	cpc	r19, r31
   295c6:	08 f4       	brcc	.+2      	; 0x295ca <__vector_17+0x16e2>
   295c8:	49 c0       	rjmp	.+146    	; 0x2965c <__vector_17+0x1774>
   295ca:	80 e0       	ldi	r24, 0x00	; 0
   295cc:	47 c0       	rjmp	.+142    	; 0x2965c <__vector_17+0x1774>
   295ce:	64 30       	cpi	r22, 0x04	; 4
   295d0:	28 f5       	brcc	.+74     	; 0x2961c <__vector_17+0x1734>
   295d2:	6f 5f       	subi	r22, 0xFF	; 255
   295d4:	63 30       	cpi	r22, 0x03	; 3
   295d6:	a9 f0       	breq	.+42     	; 0x29602 <__vector_17+0x171a>
   295d8:	66 95       	lsr	r22
   295da:	af 01       	movw	r20, r30
   295dc:	02 c0       	rjmp	.+4      	; 0x295e2 <__vector_17+0x16fa>
   295de:	56 95       	lsr	r21
   295e0:	47 95       	ror	r20
   295e2:	6a 95       	dec	r22
   295e4:	e2 f7       	brpl	.-8      	; 0x295de <__vector_17+0x16f6>
   295e6:	ba 01       	movw	r22, r20
   295e8:	70 93 d3 07 	sts	0x07D3, r23	; 0x8007d3 <eISR_Rate+0x1>
   295ec:	60 93 d2 07 	sts	0x07D2, r22	; 0x8007d2 <eISR_Rate>
   295f0:	80 91 d2 07 	lds	r24, 0x07D2	; 0x8007d2 <eISR_Rate>
   295f4:	90 91 d3 07 	lds	r25, 0x07D3	; 0x8007d3 <eISR_Rate+0x1>
   295f8:	90 93 4f 05 	sts	0x054F, r25	; 0x80054f <_ZL14nextAdvanceISR.lto_priv.487+0x1>
   295fc:	80 93 4e 05 	sts	0x054E, r24	; 0x80054e <_ZL14nextAdvanceISR.lto_priv.487>
   29600:	d3 cf       	rjmp	.-90     	; 0x295a8 <__vector_17+0x16c0>
   29602:	9f 01       	movw	r18, r30
   29604:	ab ea       	ldi	r26, 0xAB	; 171
   29606:	ba ea       	ldi	r27, 0xAA	; 170
   29608:	0f 94 78 c7 	call	0x38ef0	; 0x38ef0 <__umulhisi3>
   2960c:	41 e1       	ldi	r20, 0x11	; 17
   2960e:	96 95       	lsr	r25
   29610:	87 95       	ror	r24
   29612:	77 95       	ror	r23
   29614:	67 95       	ror	r22
   29616:	4a 95       	dec	r20
   29618:	d1 f7       	brne	.-12     	; 0x2960e <__vector_17+0x1726>
   2961a:	e6 cf       	rjmp	.-52     	; 0x295e8 <__vector_17+0x1700>
   2961c:	70 e0       	ldi	r23, 0x00	; 0
   2961e:	6f 5f       	subi	r22, 0xFF	; 255
   29620:	7f 4f       	sbci	r23, 0xFF	; 255
   29622:	cf 01       	movw	r24, r30
   29624:	0f 94 a1 c7 	call	0x38f42	; 0x38f42 <__udivmodhi4>
   29628:	df cf       	rjmp	.-66     	; 0x295e8 <__vector_17+0x1700>
   2962a:	83 30       	cpi	r24, 0x03	; 3
   2962c:	09 f4       	brne	.+2      	; 0x29630 <__vector_17+0x1748>
   2962e:	d0 c0       	rjmp	.+416    	; 0x297d0 <__vector_17+0x18e8>
   29630:	86 95       	lsr	r24
   29632:	a9 01       	movw	r20, r18
   29634:	02 c0       	rjmp	.+4      	; 0x2963a <__vector_17+0x1752>
   29636:	56 95       	lsr	r21
   29638:	47 95       	ror	r20
   2963a:	8a 95       	dec	r24
   2963c:	e2 f7       	brpl	.-8      	; 0x29636 <__vector_17+0x174e>
   2963e:	13 30       	cpi	r17, 0x03	; 3
   29640:	09 f4       	brne	.+2      	; 0x29644 <__vector_17+0x175c>
   29642:	d4 c0       	rjmp	.+424    	; 0x297ec <__vector_17+0x1904>
   29644:	16 95       	lsr	r17
   29646:	bf 01       	movw	r22, r30
   29648:	02 c0       	rjmp	.+4      	; 0x2964e <__vector_17+0x1766>
   2964a:	76 95       	lsr	r23
   2964c:	67 95       	ror	r22
   2964e:	1a 95       	dec	r17
   29650:	e2 f7       	brpl	.-8      	; 0x2964a <__vector_17+0x1762>
   29652:	81 e0       	ldi	r24, 0x01	; 1
   29654:	46 17       	cp	r20, r22
   29656:	57 07       	cpc	r21, r23
   29658:	08 f0       	brcs	.+2      	; 0x2965c <__vector_17+0x1774>
   2965a:	b7 cf       	rjmp	.-146    	; 0x295ca <__vector_17+0x16e2>
   2965c:	80 93 f4 07 	sts	0x07F4, r24	; 0x8007f4 <LA_phase>
   29660:	0f 94 73 0c 	call	0x218e6	; 0x218e6 <MarlinSerial::checkRx()>
   29664:	40 91 df 07 	lds	r20, 0x07DF	; 0x8007df <step_events_completed>
   29668:	50 91 e0 07 	lds	r21, 0x07E0	; 0x8007e0 <step_events_completed+0x1>
   2966c:	60 91 e1 07 	lds	r22, 0x07E1	; 0x8007e1 <step_events_completed+0x2>
   29670:	70 91 e2 07 	lds	r23, 0x07E2	; 0x8007e2 <step_events_completed+0x3>
   29674:	e0 91 04 08 	lds	r30, 0x0804	; 0x800804 <current_block>
   29678:	f0 91 05 08 	lds	r31, 0x0805	; 0x800805 <current_block+0x1>
   2967c:	80 89       	ldd	r24, Z+16	; 0x10
   2967e:	91 89       	ldd	r25, Z+17	; 0x11
   29680:	a2 89       	ldd	r26, Z+18	; 0x12
   29682:	b3 89       	ldd	r27, Z+19	; 0x13
   29684:	48 17       	cp	r20, r24
   29686:	59 07       	cpc	r21, r25
   29688:	6a 07       	cpc	r22, r26
   2968a:	7b 07       	cpc	r23, r27
   2968c:	80 f0       	brcs	.+32     	; 0x296ae <__vector_17+0x17c6>
   2968e:	10 92 05 08 	sts	0x0805, r1	; 0x800805 <current_block+0x1>
   29692:	10 92 04 08 	sts	0x0804, r1	; 0x800804 <current_block>
   29696:	90 91 a8 10 	lds	r25, 0x10A8	; 0x8010a8 <block_buffer_head>
   2969a:	80 91 a9 10 	lds	r24, 0x10A9	; 0x8010a9 <block_buffer_tail>
   2969e:	98 17       	cp	r25, r24
   296a0:	31 f0       	breq	.+12     	; 0x296ae <__vector_17+0x17c6>
   296a2:	80 91 a9 10 	lds	r24, 0x10A9	; 0x8010a9 <block_buffer_tail>
   296a6:	8f 5f       	subi	r24, 0xFF	; 255
   296a8:	8f 70       	andi	r24, 0x0F	; 15
   296aa:	80 93 a9 10 	sts	0x10A9, r24	; 0x8010a9 <block_buffer_tail>
   296ae:	80 91 de 08 	lds	r24, 0x08DE	; 0x8008de <tmc2130_mode>
   296b2:	81 30       	cpi	r24, 0x01	; 1
   296b4:	49 f1       	breq	.+82     	; 0x29708 <__vector_17+0x1820>
   296b6:	80 91 5c 02 	lds	r24, 0x025C	; 0x80025c <tmc2130_sg_stop_on_crash>
   296ba:	88 23       	and	r24, r24
   296bc:	29 f1       	breq	.+74     	; 0x29708 <__vector_17+0x1820>
   296be:	80 91 a2 08 	lds	r24, 0x08A2	; 0x8008a2 <tmc2130_sg_homing_axes_mask>
   296c2:	81 11       	cpse	r24, r1
   296c4:	21 c0       	rjmp	.+66     	; 0x29708 <__vector_17+0x1820>
   296c6:	90 91 06 01 	lds	r25, 0x0106	; 0x800106 <__TEXT_REGION_LENGTH__+0x7c2106>
   296ca:	81 e0       	ldi	r24, 0x01	; 1
   296cc:	29 2f       	mov	r18, r25
   296ce:	24 70       	andi	r18, 0x04	; 4
   296d0:	92 fd       	sbrc	r25, 2
   296d2:	80 e0       	ldi	r24, 0x00	; 0
   296d4:	90 91 06 01 	lds	r25, 0x0106	; 0x800106 <__TEXT_REGION_LENGTH__+0x7c2106>
   296d8:	82 60       	ori	r24, 0x02	; 2
   296da:	97 ff       	sbrs	r25, 7
   296dc:	03 c0       	rjmp	.+6      	; 0x296e4 <__vector_17+0x17fc>
   296de:	21 11       	cpse	r18, r1
   296e0:	13 c0       	rjmp	.+38     	; 0x29708 <__vector_17+0x1820>
   296e2:	81 e0       	ldi	r24, 0x01	; 1
   296e4:	80 93 72 05 	sts	0x0572, r24	; 0x800572 <tmc2130_sg_crash>
   296e8:	10 92 5c 02 	sts	0x025C, r1	; 0x80025c <tmc2130_sg_stop_on_crash>
   296ec:	60 91 47 02 	lds	r22, 0x0247	; 0x800247 <_ZL14pause_position.lto_priv.491+0x8>
   296f0:	70 91 48 02 	lds	r23, 0x0248	; 0x800248 <_ZL14pause_position.lto_priv.491+0x9>
   296f4:	80 91 49 02 	lds	r24, 0x0249	; 0x800249 <_ZL14pause_position.lto_priv.491+0xa>
   296f8:	90 91 4a 02 	lds	r25, 0x024A	; 0x80024a <_ZL14pause_position.lto_priv.491+0xb>
   296fc:	20 e0       	ldi	r18, 0x00	; 0
   296fe:	30 e0       	ldi	r19, 0x00	; 0
   29700:	40 e8       	ldi	r20, 0x80	; 128
   29702:	5f eb       	ldi	r21, 0xBF	; 191
   29704:	0e 94 43 6f 	call	0xde86	; 0xde86 <stop_and_save_print_to_ram(float, float)>
   29708:	60 91 4e 05 	lds	r22, 0x054E	; 0x80054e <_ZL14nextAdvanceISR.lto_priv.487>
   2970c:	70 91 4f 05 	lds	r23, 0x054F	; 0x80054f <_ZL14nextAdvanceISR.lto_priv.487+0x1>
   29710:	61 15       	cp	r22, r1
   29712:	71 05       	cpc	r23, r1
   29714:	09 f0       	breq	.+2      	; 0x29718 <__vector_17+0x1830>
   29716:	46 c0       	rjmp	.+140    	; 0x297a4 <__vector_17+0x18bc>
   29718:	40 91 4a 05 	lds	r20, 0x054A	; 0x80054a <_ZL17current_adv_steps.lto_priv.489>
   2971c:	50 91 4b 05 	lds	r21, 0x054B	; 0x80054b <_ZL17current_adv_steps.lto_priv.489+0x1>
   29720:	20 91 f6 07 	lds	r18, 0x07F6	; 0x8007f6 <target_adv_steps>
   29724:	30 91 f7 07 	lds	r19, 0x07F7	; 0x8007f7 <target_adv_steps+0x1>
   29728:	80 91 f5 07 	lds	r24, 0x07F5	; 0x8007f5 <e_steps>
   2972c:	24 17       	cp	r18, r20
   2972e:	35 07       	cpc	r19, r21
   29730:	08 f0       	brcs	.+2      	; 0x29734 <__vector_17+0x184c>
   29732:	6d c0       	rjmp	.+218    	; 0x2980e <__vector_17+0x1926>
   29734:	90 91 d4 07 	lds	r25, 0x07D4	; 0x8007d4 <e_step_loops>
   29738:	91 30       	cpi	r25, 0x01	; 1
   2973a:	41 f0       	breq	.+16     	; 0x2974c <__vector_17+0x1864>
   2973c:	42 1b       	sub	r20, r18
   2973e:	53 0b       	sbc	r21, r19
   29740:	94 17       	cp	r25, r20
   29742:	15 06       	cpc	r1, r21
   29744:	19 f0       	breq	.+6      	; 0x2974c <__vector_17+0x1864>
   29746:	10 f0       	brcs	.+4      	; 0x2974c <__vector_17+0x1864>
   29748:	40 93 d4 07 	sts	0x07D4, r20	; 0x8007d4 <e_step_loops>
   2974c:	90 91 d4 07 	lds	r25, 0x07D4	; 0x8007d4 <e_step_loops>
   29750:	89 1b       	sub	r24, r25
   29752:	80 93 f5 07 	sts	0x07F5, r24	; 0x8007f5 <e_steps>
   29756:	88 23       	and	r24, r24
   29758:	39 f0       	breq	.+14     	; 0x29768 <__vector_17+0x1880>
   2975a:	87 fd       	sbrc	r24, 7
   2975c:	54 c0       	rjmp	.+168    	; 0x29806 <__vector_17+0x191e>
   2975e:	80 91 0b 01 	lds	r24, 0x010B	; 0x80010b <__TEXT_REGION_LENGTH__+0x7c210b>
   29762:	80 64       	ori	r24, 0x40	; 64
   29764:	80 93 0b 01 	sts	0x010B, r24	; 0x80010b <__TEXT_REGION_LENGTH__+0x7c210b>
   29768:	20 91 d4 07 	lds	r18, 0x07D4	; 0x8007d4 <e_step_loops>
   2976c:	80 91 4a 05 	lds	r24, 0x054A	; 0x80054a <_ZL17current_adv_steps.lto_priv.489>
   29770:	90 91 4b 05 	lds	r25, 0x054B	; 0x80054b <_ZL17current_adv_steps.lto_priv.489+0x1>
   29774:	82 1b       	sub	r24, r18
   29776:	91 09       	sbc	r25, r1
   29778:	90 93 4b 05 	sts	0x054B, r25	; 0x80054b <_ZL17current_adv_steps.lto_priv.489+0x1>
   2977c:	80 93 4a 05 	sts	0x054A, r24	; 0x80054a <_ZL17current_adv_steps.lto_priv.489>
   29780:	20 91 4a 05 	lds	r18, 0x054A	; 0x80054a <_ZL17current_adv_steps.lto_priv.489>
   29784:	30 91 4b 05 	lds	r19, 0x054B	; 0x80054b <_ZL17current_adv_steps.lto_priv.489+0x1>
   29788:	80 91 f6 07 	lds	r24, 0x07F6	; 0x8007f6 <target_adv_steps>
   2978c:	90 91 f7 07 	lds	r25, 0x07F7	; 0x8007f7 <target_adv_steps+0x1>
   29790:	28 17       	cp	r18, r24
   29792:	39 07       	cpc	r19, r25
   29794:	09 f0       	breq	.+2      	; 0x29798 <__vector_17+0x18b0>
   29796:	67 c0       	rjmp	.+206    	; 0x29866 <__vector_17+0x197e>
   29798:	8f ef       	ldi	r24, 0xFF	; 255
   2979a:	9f ef       	ldi	r25, 0xFF	; 255
   2979c:	90 93 4f 05 	sts	0x054F, r25	; 0x80054f <_ZL14nextAdvanceISR.lto_priv.487+0x1>
   297a0:	80 93 4e 05 	sts	0x054E, r24	; 0x80054e <_ZL14nextAdvanceISR.lto_priv.487>
   297a4:	40 91 f5 07 	lds	r20, 0x07F5	; 0x8007f5 <e_steps>
   297a8:	41 11       	cpse	r20, r1
   297aa:	62 c0       	rjmp	.+196    	; 0x29870 <__vector_17+0x1988>
   297ac:	80 91 4e 05 	lds	r24, 0x054E	; 0x80054e <_ZL14nextAdvanceISR.lto_priv.487>
   297b0:	90 91 4f 05 	lds	r25, 0x054F	; 0x80054f <_ZL14nextAdvanceISR.lto_priv.487+0x1>
   297b4:	20 91 50 05 	lds	r18, 0x0550	; 0x800550 <_ZL11nextMainISR.lto_priv.486>
   297b8:	30 91 51 05 	lds	r19, 0x0551	; 0x800551 <_ZL11nextMainISR.lto_priv.486+0x1>
   297bc:	8f 3f       	cpi	r24, 0xFF	; 255
   297be:	98 07       	cpc	r25, r24
   297c0:	09 f0       	breq	.+2      	; 0x297c4 <__vector_17+0x18dc>
   297c2:	89 c0       	rjmp	.+274    	; 0x298d6 <__vector_17+0x19ee>
   297c4:	30 93 89 00 	sts	0x0089, r19	; 0x800089 <__TEXT_REGION_LENGTH__+0x7c2089>
   297c8:	20 93 88 00 	sts	0x0088, r18	; 0x800088 <__TEXT_REGION_LENGTH__+0x7c2088>
   297cc:	0d 94 90 40 	jmp	0x28120	; 0x28120 <__vector_17+0x238>
   297d0:	ab ea       	ldi	r26, 0xAB	; 171
   297d2:	ba ea       	ldi	r27, 0xAA	; 170
   297d4:	0f 94 78 c7 	call	0x38ef0	; 0x38ef0 <__umulhisi3>
   297d8:	ab 01       	movw	r20, r22
   297da:	bc 01       	movw	r22, r24
   297dc:	31 e1       	ldi	r19, 0x11	; 17
   297de:	76 95       	lsr	r23
   297e0:	67 95       	ror	r22
   297e2:	57 95       	ror	r21
   297e4:	47 95       	ror	r20
   297e6:	3a 95       	dec	r19
   297e8:	d1 f7       	brne	.-12     	; 0x297de <__vector_17+0x18f6>
   297ea:	29 cf       	rjmp	.-430    	; 0x2963e <__vector_17+0x1756>
   297ec:	9f 01       	movw	r18, r30
   297ee:	ab ea       	ldi	r26, 0xAB	; 171
   297f0:	ba ea       	ldi	r27, 0xAA	; 170
   297f2:	0f 94 78 c7 	call	0x38ef0	; 0x38ef0 <__umulhisi3>
   297f6:	21 e1       	ldi	r18, 0x11	; 17
   297f8:	96 95       	lsr	r25
   297fa:	87 95       	ror	r24
   297fc:	77 95       	ror	r23
   297fe:	67 95       	ror	r22
   29800:	2a 95       	dec	r18
   29802:	d1 f7       	brne	.-12     	; 0x297f8 <__vector_17+0x1910>
   29804:	26 cf       	rjmp	.-436    	; 0x29652 <__vector_17+0x176a>
   29806:	80 91 0b 01 	lds	r24, 0x010B	; 0x80010b <__TEXT_REGION_LENGTH__+0x7c210b>
   2980a:	8f 7b       	andi	r24, 0xBF	; 191
   2980c:	ab cf       	rjmp	.-170    	; 0x29764 <__vector_17+0x187c>
   2980e:	42 17       	cp	r20, r18
   29810:	53 07       	cpc	r21, r19
   29812:	08 f0       	brcs	.+2      	; 0x29816 <__vector_17+0x192e>
   29814:	b5 cf       	rjmp	.-150    	; 0x29780 <__vector_17+0x1898>
   29816:	90 91 d4 07 	lds	r25, 0x07D4	; 0x8007d4 <e_step_loops>
   2981a:	91 30       	cpi	r25, 0x01	; 1
   2981c:	41 f0       	breq	.+16     	; 0x2982e <__vector_17+0x1946>
   2981e:	24 1b       	sub	r18, r20
   29820:	35 0b       	sbc	r19, r21
   29822:	92 17       	cp	r25, r18
   29824:	13 06       	cpc	r1, r19
   29826:	19 f0       	breq	.+6      	; 0x2982e <__vector_17+0x1946>
   29828:	10 f0       	brcs	.+4      	; 0x2982e <__vector_17+0x1946>
   2982a:	20 93 d4 07 	sts	0x07D4, r18	; 0x8007d4 <e_step_loops>
   2982e:	90 91 d4 07 	lds	r25, 0x07D4	; 0x8007d4 <e_step_loops>
   29832:	89 0f       	add	r24, r25
   29834:	80 93 f5 07 	sts	0x07F5, r24	; 0x8007f5 <e_steps>
   29838:	88 23       	and	r24, r24
   2983a:	39 f0       	breq	.+14     	; 0x2984a <__vector_17+0x1962>
   2983c:	87 fd       	sbrc	r24, 7
   2983e:	0f c0       	rjmp	.+30     	; 0x2985e <__vector_17+0x1976>
   29840:	80 91 0b 01 	lds	r24, 0x010B	; 0x80010b <__TEXT_REGION_LENGTH__+0x7c210b>
   29844:	80 64       	ori	r24, 0x40	; 64
   29846:	80 93 0b 01 	sts	0x010B, r24	; 0x80010b <__TEXT_REGION_LENGTH__+0x7c210b>
   2984a:	80 91 d4 07 	lds	r24, 0x07D4	; 0x8007d4 <e_step_loops>
   2984e:	20 91 4a 05 	lds	r18, 0x054A	; 0x80054a <_ZL17current_adv_steps.lto_priv.489>
   29852:	30 91 4b 05 	lds	r19, 0x054B	; 0x80054b <_ZL17current_adv_steps.lto_priv.489+0x1>
   29856:	82 0f       	add	r24, r18
   29858:	93 2f       	mov	r25, r19
   2985a:	91 1d       	adc	r25, r1
   2985c:	8d cf       	rjmp	.-230    	; 0x29778 <__vector_17+0x1890>
   2985e:	80 91 0b 01 	lds	r24, 0x010B	; 0x80010b <__TEXT_REGION_LENGTH__+0x7c210b>
   29862:	8f 7b       	andi	r24, 0xBF	; 191
   29864:	f0 cf       	rjmp	.-32     	; 0x29846 <__vector_17+0x195e>
   29866:	80 91 d2 07 	lds	r24, 0x07D2	; 0x8007d2 <eISR_Rate>
   2986a:	90 91 d3 07 	lds	r25, 0x07D3	; 0x8007d3 <eISR_Rate+0x1>
   2986e:	96 cf       	rjmp	.-212    	; 0x2979c <__vector_17+0x18b4>
   29870:	80 91 f4 07 	lds	r24, 0x07F4	; 0x8007f4 <LA_phase>
   29874:	87 fd       	sbrc	r24, 7
   29876:	0e c0       	rjmp	.+28     	; 0x29894 <__vector_17+0x19ac>
   29878:	08 2e       	mov	r0, r24
   2987a:	00 0c       	add	r0, r0
   2987c:	99 0b       	sbc	r25, r25
   2987e:	21 e0       	ldi	r18, 0x01	; 1
   29880:	30 e0       	ldi	r19, 0x00	; 0
   29882:	61 15       	cp	r22, r1
   29884:	71 05       	cpc	r23, r1
   29886:	11 f0       	breq	.+4      	; 0x2988c <__vector_17+0x19a4>
   29888:	30 e0       	ldi	r19, 0x00	; 0
   2988a:	20 e0       	ldi	r18, 0x00	; 0
   2988c:	82 17       	cp	r24, r18
   2988e:	93 07       	cpc	r25, r19
   29890:	09 f0       	breq	.+2      	; 0x29894 <__vector_17+0x19ac>
   29892:	8c cf       	rjmp	.-232    	; 0x297ac <__vector_17+0x18c4>
   29894:	20 91 d4 07 	lds	r18, 0x07D4	; 0x8007d4 <e_step_loops>
   29898:	67 2b       	or	r22, r23
   2989a:	11 f0       	breq	.+4      	; 0x298a0 <__vector_17+0x19b8>
   2989c:	20 91 fc 07 	lds	r18, 0x07FC	; 0x8007fc <step_loops>
   298a0:	84 2f       	mov	r24, r20
   298a2:	04 2e       	mov	r0, r20
   298a4:	00 0c       	add	r0, r0
   298a6:	99 0b       	sbc	r25, r25
   298a8:	97 ff       	sbrs	r25, 7
   298aa:	03 c0       	rjmp	.+6      	; 0x298b2 <__vector_17+0x19ca>
   298ac:	91 95       	neg	r25
   298ae:	81 95       	neg	r24
   298b0:	91 09       	sbc	r25, r1
   298b2:	30 e0       	ldi	r19, 0x00	; 0
   298b4:	28 17       	cp	r18, r24
   298b6:	39 07       	cpc	r19, r25
   298b8:	0c f4       	brge	.+2      	; 0x298bc <__vector_17+0x19d4>
   298ba:	c9 01       	movw	r24, r18
   298bc:	21 e0       	ldi	r18, 0x01	; 1
   298be:	47 ff       	sbrs	r20, 7
   298c0:	2f ef       	ldi	r18, 0xFF	; 255
   298c2:	38 e0       	ldi	r19, 0x08	; 8
   298c4:	36 b9       	out	0x06, r19	; 6
   298c6:	90 91 f5 07 	lds	r25, 0x07F5	; 0x8007f5 <e_steps>
   298ca:	92 0f       	add	r25, r18
   298cc:	90 93 f5 07 	sts	0x07F5, r25	; 0x8007f5 <e_steps>
   298d0:	81 50       	subi	r24, 0x01	; 1
   298d2:	c1 f7       	brne	.-16     	; 0x298c4 <__vector_17+0x19dc>
   298d4:	6b cf       	rjmp	.-298    	; 0x297ac <__vector_17+0x18c4>
   298d6:	ac 01       	movw	r20, r24
   298d8:	48 5d       	subi	r20, 0xD8	; 216
   298da:	5f 4f       	sbci	r21, 0xFF	; 255
   298dc:	42 17       	cp	r20, r18
   298de:	53 07       	cpc	r21, r19
   298e0:	08 f0       	brcs	.+2      	; 0x298e4 <__vector_17+0x19fc>
   298e2:	70 cf       	rjmp	.-288    	; 0x297c4 <__vector_17+0x18dc>
   298e4:	90 93 89 00 	sts	0x0089, r25	; 0x800089 <__TEXT_REGION_LENGTH__+0x7c2089>
   298e8:	80 93 88 00 	sts	0x0088, r24	; 0x800088 <__TEXT_REGION_LENGTH__+0x7c2088>
   298ec:	0d 94 90 40 	jmp	0x28120	; 0x28120 <__vector_17+0x238>

