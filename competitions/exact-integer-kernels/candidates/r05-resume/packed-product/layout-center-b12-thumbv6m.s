eik_exp:
	.fnstart
	push	{r4, lr}
	mov	r1, r0
	movs	r0, #129
	lsls	r0, r0, #23
	adds	r2, r1, r0
	movs	r0, #0
	lsrs	r3, r2, #23
	bne	.LBB0_3
	ldr	r3, .LCPI0_0
	bics	r3, r1
	lsrs	r1, r3, #4
	ldr	r4, .LCPI0_1
	ldrb	r1, [r4, r1]
	lsls	r3, r3, #4
	adds	r3, r3, r1
	lsrs	r1, r2, #12
	lsls	r1, r1, #2
	ldr	r2, .LCPI0_2
	ldr	r1, [r2, r1]
	movs	r2, #1
	lsls	r2, r2, #15
	adds	r2, r1, r2
	lsrs	r2, r2, #16
	muls	r2, r3, r2
	lsls	r3, r1, #24
	lsrs	r3, r3, #13
	adds	r2, r2, r3
	lsls	r3, r2, #13
	movs	r4, #55
	lsls	r4, r4, #26
	adds	r3, r3, r4
	lsrs	r3, r3, #27
	cmp	r3, #23
	bhs	.LBB0_3
	lsls	r0, r1, #31
	eors	r0, r1
	lsrs	r0, r0, #8
	lsrs	r1, r2, #19
	adds	r0, r1, r0
	movs	r1, #31
	lsls	r1, r1, #25
	adds	r0, r0, r1
.LBB0_3:
	pop	{r4, pc}
	.p2align	2
.LCPI0_0:
	.long	4095
.LCPI0_1:
	.long	pp_warp
.LCPI0_2:
	.long	pp_center
