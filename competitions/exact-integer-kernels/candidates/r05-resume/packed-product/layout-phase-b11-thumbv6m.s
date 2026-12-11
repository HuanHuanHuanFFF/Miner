eik_exp:
	.fnstart
	push	{r4, r5, r7, lr}
	mov	r1, r0
	movs	r0, #129
	lsls	r0, r0, #23
	adds	r2, r1, r0
	movs	r0, #0
	lsrs	r3, r2, #23
	bne	.LBB0_3
	lsrs	r2, r2, #11
	lsls	r3, r1, #21
	lsrs	r3, r3, #25
	ldr	r4, .LCPI0_0
	ldrb	r4, [r4, r3]
	lsls	r2, r2, #3
	ldr	r3, .LCPI0_1
	ldr	r5, [r3, r2]
	lsls	r1, r1, #5
	subs	r1, r5, r1
	adds	r4, r1, r4
	lsrs	r1, r5, #16
	muls	r1, r4, r1
	lsls	r4, r1, #12
	movs	r5, #59
	lsls	r5, r5, #26
	adds	r4, r4, r5
	lsrs	r4, r4, #27
	cmp	r4, #27
	bhs	.LBB0_3
	adds	r0, r3, r2
	ldr	r0, [r0, #4]
	lsrs	r1, r1, #20
	adds	r0, r0, r1
.LBB0_3:
	pop	{r4, r5, r7, pc}
	.p2align	2
.LCPI0_0:
	.long	pp_warp
.LCPI0_1:
	.long	pp_row
