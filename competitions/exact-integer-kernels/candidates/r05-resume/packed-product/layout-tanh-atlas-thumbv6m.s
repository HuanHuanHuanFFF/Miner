eik_tanh:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	mov	r1, r0
	movs	r0, #193
	lsls	r0, r0, #24
	adds	r2, r1, r0
	movs	r0, #0
	lsrs	r3, r2, #23
	bne	.LBB0_3
	lsrs	r2, r2, #12
	lsls	r2, r2, #3
	ldr	r3, .LCPI0_0
	ldr	r4, [r3, r2]
	lsls	r5, r1, #5
	adds	r5, r4, r5
	lsrs	r6, r4, #6
	movs	r7, #3
	lsls	r7, r7, #8
	ands	r7, r6
	lsrs	r6, r1, #4
	uxtb	r6, r6
	adds	r6, r7, r6
	lsls	r6, r6, #3
	adds	r6, r3, r6
	ldrb	r6, [r6, #7]
	subs	r5, r5, r6
	asrs	r4, r4, #16
	muls	r4, r5, r4
	lsls	r5, r4, #12
	movs	r6, #59
	lsls	r6, r6, #26
	adds	r5, r5, r6
	lsrs	r5, r5, #27
	cmp	r5, #27
	bhs	.LBB0_3
	lsrs	r0, r4, #20
	adds	r0, r0, r1
	adds	r1, r3, r2
	ldr	r1, [r1, #4]
	movs	r2, #255
	lsls	r2, r2, #24
	orrs	r2, r1
	adds	r0, r0, r2
.LBB0_3:
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI0_0:
	.long	tanh_atlas
