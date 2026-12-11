eik_exp:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	mov	r1, r0
	movs	r0, #129
	lsls	r0, r0, #23
	adds	r2, r1, r0
	movs	r0, #0
	lsrs	r3, r2, #23
	bne	.LBB0_3
	lsrs	r2, r2, #13
	lsls	r2, r2, #3
	ldr	r3, .LCPI0_0
	ldr	r5, [r3, r2]
	lsrs	r4, r1, #1
	adds	r4, r4, r1
	lsls	r6, r4, #20
	adds	r6, r5, r6
	lsls	r7, r1, #19
	lsrs	r7, r7, #23
	ldr	r3, .LCPI0_1
	ldrb	r3, [r3, r7]
	lsls	r1, r1, #5
	subs	r1, r3, r1
	uxth	r3, r5
	muls	r3, r1, r3
	adds	r1, r6, r3
	lsls	r3, r1, #12
	movs	r5, #55
	lsls	r5, r5, #26
	adds	r3, r3, r5
	lsrs	r3, r3, #27
	cmp	r3, #23
	bhs	.LBB0_3
	lsrs	r0, r1, #20
	subs	r0, r0, r4
	ldr	r1, .LCPI0_0
	adds	r1, r1, r2
	ldr	r1, [r1, #4]
	adds	r0, r0, r1
.LBB0_3:
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI0_0:
	.long	pp_row
.LCPI0_1:
	.long	pp_warp
