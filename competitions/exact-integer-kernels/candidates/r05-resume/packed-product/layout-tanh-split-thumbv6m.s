eik_tanh:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #4
	mov	r1, r0
	movs	r0, #193
	lsls	r0, r0, #24
	adds	r3, r1, r0
	movs	r0, #0
	lsrs	r2, r3, #23
	bne	.LBB0_11
	lsrs	r2, r3, #20
	bne	.LBB0_4
	lsrs	r2, r3, #11
	lsls	r2, r2, #3
	ldr	r3, .LCPI0_0
	ldr	r4, [r3, r2]
	lsls	r5, r1, #5
	adds	r5, r4, r5
	lsrs	r6, r4, #7
	movs	r7, #128
	ands	r7, r6
	lsls	r6, r1, #21
	lsrs	r6, r6, #25
	adds	r6, r7, r6
	lsls	r6, r6, #3
	adds	r6, r3, r6
	ldrb	r6, [r6, #7]
	subs	r5, r5, r6
	asrs	r4, r4, #16
	muls	r4, r5, r4
	lsls	r5, r4, #12
	movs	r6, #61
	lsls	r6, r6, #26
	adds	r5, r5, r6
	lsrs	r5, r5, #27
	cmp	r5, #29
	bhs	.LBB0_11
	lsrs	r0, r4, #20
	adds	r0, r0, r1
	adds	r1, r3, r2
	b	.LBB0_10
.LBB0_4:
	lsrs	r2, r1, #4
	movs	r5, #1
	lsls	r4, r5, #8
	lsrs	r6, r3, #21
	cmp	r6, #2
	bhi	.LBB0_7
	lsrs	r3, r3, #12
	adds	r3, r3, r4
	lsls	r4, r3, #3
	ldr	r3, .LCPI0_0
	str	r4, [sp]
	ldr	r5, [r3, r4]
	lsls	r6, r1, #5
	adds	r6, r5, r6
	lsrs	r7, r5, #6
	movs	r4, #3
	lsls	r4, r4, #8
	ands	r4, r7
	uxtb	r2, r2
	adds	r2, r4, r2
	lsls	r2, r2, #3
	adds	r2, r3, r2
	ldrb	r2, [r2, #7]
	subs	r4, r6, r2
	asrs	r2, r5, #16
	muls	r2, r4, r2
	lsls	r4, r2, #12
	movs	r5, #59
	lsls	r5, r5, #26
	adds	r4, r4, r5
	lsrs	r4, r4, #27
	cmp	r4, #26
	bhi	.LBB0_11
	lsrs	r0, r2, #20
	b	.LBB0_9
.LBB0_7:
	adds	r4, #255
	ands	r2, r4
	lsls	r6, r5, #10
	lsrs	r3, r3, #13
	orrs	r3, r6
	lsls	r4, r3, #3
	ldr	r3, .LCPI0_0
	str	r4, [sp]
	ldr	r7, [r3, r4]
	lsrs	r4, r7, #5
	lsls	r5, r5, #9
	ands	r5, r4
	orrs	r5, r2
	adds	r2, r5, r6
	lsls	r2, r2, #3
	adds	r2, r3, r2
	ldrb	r2, [r2, #7]
	lsls	r4, r1, #4
	adds	r4, r7, r4
	subs	r4, r4, r2
	asrs	r2, r7, #16
	muls	r2, r4, r2
	lsls	r4, r2, #13
	movs	r5, #7
	lsls	r5, r5, #29
	adds	r4, r4, r5
	lsrs	r4, r4, #30
	cmp	r4, #2
	bhi	.LBB0_11
	lsrs	r0, r2, #19
.LBB0_9:
	adds	r0, r0, r1
	ldr	r1, [sp]
	adds	r1, r3, r1
.LBB0_10:
	ldr	r1, [r1, #4]
	movs	r2, #255
	lsls	r2, r2, #24
	orrs	r2, r1
	adds	r0, r0, r2
.LBB0_11:
	add	sp, #4
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI0_0:
	.long	tanh_atlas
