	.syntax unified
	.eabi_attribute	67, "2.09"
	.cpu	cortex-m0plus
	.eabi_attribute	6, 12
	.eabi_attribute	7, 77
	.eabi_attribute	8, 0
	.eabi_attribute	9, 1
	.eabi_attribute	34, 0
	.eabi_attribute	17, 1
	.eabi_attribute	20, 1
	.eabi_attribute	21, 0
	.eabi_attribute	23, 3
	.eabi_attribute	24, 1
	.eabi_attribute	25, 1
	.eabi_attribute	38, 1
	.eabi_attribute	14, 0
	.file	"<string>"
	.text
	.globl	phase_exp
	.p2align	2
	.type	phase_exp,%function
	.code	16
	.thumb_func
phase_exp:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #20
	mov	r1, r0
	movs	r0, #1
	lsls	r0, r0, #31
	mov	r6, r1
	bics	r6, r0
	movs	r0, #195
	lsls	r0, r0, #24
	adds	r0, r6, r0
	lsrs	r2, r0, #26
	movs	r0, #0
	mvns	r0, r0
	cmp	r2, #0
	beq	.LBB0_1
	b	.LBB0_14
.LBB0_1:
	ldr	r4, .LCPI0_0
	cmp	r6, r4
	str	r0, [sp, #8]
	blo	.LBB0_3
	mov	r2, r0
	b	.LBB0_4
.LBB0_3:
	subs	r2, r0, #1
.LBB0_4:
	ldr	r3, .LCPI0_1
	ands	r1, r3
	adds	r1, r1, r3
	adds	r7, r1, #1
	lsrs	r0, r6, #23
	subs	r0, #122
	str	r0, [sp, #4]
	lsls	r7, r0
	lsrs	r1, r7, #22
	adds	r1, r2, r1
	movs	r0, #12
	muls	r0, r1, r0
	ldr	r1, .LCPI0_2
	str	r0, [sp, #16]
	adds	r1, r1, r0
	ldr	r5, [r1, #4]
	movs	r2, #15
	lsls	r2, r2, #28
	str	r5, [sp]
	bics	r5, r2
	cmp	r6, r4
	blo	.LBB0_6
	rsbs	r5, r5, #0
.LBB0_6:
	ldr	r0, [r1, #8]
	str	r0, [sp, #12]
	lsls	r1, r0, #18
	asrs	r2, r1, #31
	uxth	r0, r7
	mov	r6, r0
	muls	r6, r2, r6
	asrs	r1, r1, #18
	uxth	r1, r1
	mov	r3, r0
	muls	r3, r1, r3
	lsrs	r3, r3, #16
	adds	r3, r3, r6
	asrs	r6, r3, #16
	movs	r4, #63
	lsls	r4, r4, #16
	ands	r4, r7
	ldr	r7, .LCPI0_3
	adds	r4, r4, r7
	asrs	r7, r4, #16
	muls	r2, r7, r2
	adds	r2, r6, r2
	uxth	r3, r3
	muls	r1, r7, r1
	adds	r1, r3, r1
	asrs	r3, r1, #16
	adds	r2, r2, r3
	lsls	r2, r2, #11
	lsls	r1, r1, #16
	lsrs	r1, r1, #21
	adds	r1, r1, r2
	ldr	r2, [sp, #12]
	asrs	r2, r2, #14
	adds	r1, r2, r1
	uxth	r2, r1
	asrs	r1, r1, #16
	mov	r3, r0
	muls	r3, r1, r3
	mov	r4, r0
	muls	r4, r2, r4
	lsrs	r4, r4, #16
	adds	r3, r4, r3
	uxth	r4, r3
	asrs	r3, r3, #16
	muls	r1, r7, r1
	adds	r1, r3, r1
	muls	r2, r7, r2
	adds	r2, r4, r2
	asrs	r3, r2, #16
	adds	r1, r1, r3
	lsls	r1, r1, #11
	lsls	r2, r2, #16
	lsrs	r2, r2, #21
	adds	r1, r2, r1
	adds	r1, r5, r1
	asrs	r2, r1, #16
	mov	r3, r0
	muls	r3, r2, r3
	uxth	r1, r1
	muls	r0, r1, r0
	lsrs	r0, r0, #16
	adds	r0, r0, r3
	asrs	r3, r0, #16
	muls	r2, r7, r2
	adds	r2, r3, r2
	uxth	r0, r0
	muls	r7, r1, r7
	adds	r0, r0, r7
	asrs	r1, r0, #16
	adds	r1, r2, r1
	lsls	r1, r1, #11
	lsls	r0, r0, #16
	lsrs	r0, r0, #21
	adds	r0, r0, r1
	ldr	r1, [sp, #16]
	ldr	r2, .LCPI0_2
	ldr	r1, [r2, r1]
	adds	r1, r1, r0
	subs	r4, r1, #6
	lsrs	r3, r4, #31
	lsrs	r0, r4, #30
	bne	.LBB0_8
	subs	r3, r3, #1
.LBB0_8:
	adds	r2, r1, #6
	lsrs	r1, r2, #31
	lsrs	r0, r2, #30
	bne	.LBB0_10
	subs	r1, r1, #1
.LBB0_10:
	cmp	r3, r1
	bne	.LBB0_13
	adds	r0, r3, #6
	lsrs	r4, r0
	lsrs	r2, r0
	cmp	r4, r2
	bne	.LBB0_13
	ldr	r0, [sp]
	lsrs	r0, r0, #28
	movs	r1, #7
	lsls	r1, r1, #29
	lsls	r2, r4, #5
	adds	r1, r2, r1
	ldr	r2, [sp, #4]
	lsls	r2, r2, #2
	ldr	r4, .LCPI0_4
	lsrs	r4, r2
	subs	r0, r0, r4
	adds	r0, r0, r3
	lsls	r0, r0, #29
	orrs	r0, r1
	add	sp, #20
	pop	{r4, r5, r6, r7, pc}
.LBB0_13:
	ldr	r0, [sp, #8]
.LBB0_14:
	add	sp, #20
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI0_0:
	.long	1063362996
.LCPI0_1:
	.long	8388607
.LCPI0_2:
	.long	rows
.LCPI0_3:
	.long	4292870144
.LCPI0_4:
	.long	110724965
.Lfunc_end0:
	.size	phase_exp, .Lfunc_end0-phase_exp
	.cantunwind
	.fnend

	.globl	affine_exp
	.p2align	2
	.type	affine_exp,%function
	.code	16
	.thumb_func
affine_exp:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #32
	mov	r4, r0
	movs	r3, #1
	lsls	r1, r3, #31
	mov	r2, r0
	bics	r2, r1
	movs	r1, #195
	lsls	r1, r1, #24
	adds	r1, r2, r1
	movs	r0, #0
	lsrs	r1, r1, #26
	beq	.LBB1_1
	b	.LBB1_14
.LBB1_1:
	str	r0, [sp, #28]
	mvns	r3, r3
	ldr	r6, .LCPI1_0
	cmp	r2, r6
	blo	.LBB1_3
	adds	r3, r3, #1
.LBB1_3:
	ldr	r0, .LCPI1_1
	mov	r1, r4
	ands	r1, r0
	adds	r0, r1, r0
	adds	r5, r0, #1
	lsrs	r0, r2, #23
	subs	r0, #122
	str	r0, [sp, #8]
	lsls	r5, r0
	lsrs	r0, r5, #22
	adds	r0, r3, r0
	movs	r1, #12
	muls	r1, r0, r1
	ldr	r0, .LCPI1_2
	str	r1, [sp, #24]
	adds	r0, r0, r1
	ldr	r3, [r0, #4]
	movs	r1, #15
	str	r1, [sp, #4]
	lsls	r1, r1, #28
	str	r3, [sp]
	bics	r3, r1
	cmp	r2, r6
	str	r4, [sp, #12]
	blo	.LBB1_5
	rsbs	r3, r3, #0
.LBB1_5:
	str	r3, [sp, #20]
	ldr	r0, [r0, #8]
	str	r0, [sp, #16]
	lsls	r1, r0, #18
	asrs	r0, r1, #31
	uxth	r6, r5
	mov	r4, r6
	muls	r4, r0, r4
	asrs	r1, r1, #18
	uxth	r1, r1
	mov	r7, r6
	muls	r7, r1, r7
	lsrs	r7, r7, #16
	adds	r4, r7, r4
	asrs	r7, r4, #16
	movs	r3, #63
	lsls	r3, r3, #16
	ands	r3, r5
	ldr	r5, .LCPI1_3
	adds	r3, r3, r5
	asrs	r5, r3, #16
	muls	r0, r5, r0
	adds	r0, r7, r0
	uxth	r3, r4
	muls	r1, r5, r1
	adds	r1, r3, r1
	asrs	r3, r1, #16
	adds	r0, r0, r3
	lsls	r0, r0, #11
	lsls	r1, r1, #16
	lsrs	r1, r1, #21
	adds	r0, r1, r0
	ldr	r1, [sp, #16]
	asrs	r1, r1, #14
	adds	r0, r1, r0
	uxth	r1, r0
	asrs	r0, r0, #16
	mov	r3, r6
	muls	r3, r0, r3
	mov	r4, r6
	muls	r4, r1, r4
	lsrs	r4, r4, #16
	adds	r3, r4, r3
	uxth	r4, r3
	asrs	r3, r3, #16
	muls	r0, r5, r0
	adds	r0, r3, r0
	muls	r1, r5, r1
	adds	r1, r4, r1
	asrs	r3, r1, #16
	adds	r0, r0, r3
	lsls	r0, r0, #11
	lsls	r1, r1, #16
	lsrs	r1, r1, #21
	adds	r0, r1, r0
	ldr	r1, [sp, #20]
	adds	r0, r1, r0
	asrs	r1, r0, #16
	mov	r3, r6
	muls	r3, r1, r3
	uxth	r0, r0
	muls	r6, r0, r6
	lsrs	r4, r6, #16
	adds	r3, r4, r3
	asrs	r4, r3, #16
	muls	r1, r5, r1
	adds	r1, r4, r1
	uxth	r3, r3
	muls	r5, r0, r5
	adds	r0, r3, r5
	asrs	r3, r0, #16
	adds	r1, r1, r3
	lsls	r1, r1, #11
	lsls	r0, r0, #16
	lsrs	r0, r0, #21
	adds	r0, r0, r1
	ldr	r1, [sp, #24]
	ldr	r3, .LCPI1_2
	ldr	r1, [r3, r1]
	adds	r0, r1, r0
	subs	r6, r0, #6
	lsrs	r4, r6, #31
	lsrs	r1, r6, #30
	bne	.LBB1_7
	subs	r4, r4, #1
.LBB1_7:
	adds	r3, r0, #6
	lsrs	r0, r3, #31
	lsrs	r1, r3, #30
	bne	.LBB1_9
	subs	r0, r0, #1
.LBB1_9:
	cmp	r4, r0
	bne	.LBB1_15
	ldr	r0, .LCPI1_0
	cmp	r2, r0
	blo	.LBB1_15
	ldr	r0, [sp, #12]
	cmp	r0, #0
	bpl	.LBB1_15
	adds	r0, r4, #6
	lsrs	r3, r0
	lsrs	r6, r0
	cmp	r6, r3
	ldr	r0, [sp, #28]
	bne	.LBB1_14
	ldr	r0, [sp]
	lsrs	r0, r0, #28
	movs	r1, #7
	lsls	r1, r1, #29
	lsls	r2, r6, #5
	adds	r1, r2, r1
	ldr	r2, [sp, #8]
	lsls	r2, r2, #2
	ldr	r3, .LCPI1_4
	lsrs	r3, r2
	subs	r0, r0, r3
	adds	r0, r0, r4
	lsls	r0, r0, #29
	orrs	r0, r1
	lsrs	r0, r0, #29
	ldr	r1, [sp, #4]
	ands	r3, r1
	adds	r0, r0, r3
	lsls	r0, r0, #23
	ldr	r1, .LCPI1_5
	ands	r6, r1
	adds	r1, r6, r1
	adds	r1, r1, #2
	lsrs	r1, r1, #1
	adds	r0, r1, r0
	movs	r1, #57
	lsls	r1, r1, #24
	adds	r0, r0, r1
.LBB1_14:
	add	sp, #32
	pop	{r4, r5, r6, r7, pc}
.LBB1_15:
	ldr	r0, [sp, #28]
	add	sp, #32
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI1_0:
	.long	1063362996
.LCPI1_1:
	.long	8388607
.LCPI1_2:
	.long	rows
.LCPI1_3:
	.long	4292870144
.LCPI1_4:
	.long	110724965
.LCPI1_5:
	.long	16777215
.Lfunc_end1:
	.size	affine_exp, .Lfunc_end1-affine_exp
	.cantunwind
	.fnend

	.globl	nonlinear_exp
	.p2align	2
	.type	nonlinear_exp,%function
	.code	16
	.thumb_func
nonlinear_exp:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #48
	mov	r4, r0
	movs	r1, #1
	lsls	r2, r1, #31
	subs	r6, r2, #1
	ands	r6, r0
	movs	r0, #195
	lsls	r0, r0, #24
	adds	r0, r6, r0
	movs	r3, #0
	lsrs	r0, r0, #26
	beq	.LBB2_1
	b	.LBB2_30
.LBB2_1:
	movs	r0, #127
	mvns	r0, r0
	ldr	r7, .LCPI2_0
	cmp	r6, r7
	str	r0, [sp, #8]
	str	r2, [sp, #24]
	blo	.LBB2_3
	adds	r0, #127
	b	.LBB2_4
.LBB2_3:
	adds	r0, #126
.LBB2_4:
	str	r1, [sp, #28]
	lsls	r2, r1, #23
	subs	r1, r2, #1
	ands	r1, r4
	str	r2, [sp, #4]
	adds	r5, r1, r2
	lsrs	r1, r6, #23
	subs	r1, #122
	str	r1, [sp, #16]
	lsls	r5, r1
	lsrs	r1, r5, #22
	adds	r0, r0, r1
	movs	r1, #12
	muls	r1, r0, r1
	ldr	r0, .LCPI2_1
	str	r1, [sp, #40]
	adds	r0, r0, r1
	ldr	r2, [r0, #4]
	movs	r1, #15
	str	r1, [sp, #12]
	lsls	r1, r1, #28
	str	r2, [sp]
	bics	r2, r1
	cmp	r6, r7
	str	r3, [sp, #44]
	str	r4, [sp, #20]
	blo	.LBB2_6
	rsbs	r2, r2, #0
.LBB2_6:
	str	r2, [sp, #36]
	ldr	r0, [r0, #8]
	str	r0, [sp, #32]
	lsls	r1, r0, #18
	asrs	r0, r1, #31
	uxth	r3, r5
	mov	r7, r3
	muls	r7, r0, r7
	asrs	r1, r1, #18
	uxth	r1, r1
	mov	r2, r3
	muls	r2, r1, r2
	lsrs	r2, r2, #16
	adds	r2, r2, r7
	asrs	r7, r2, #16
	movs	r4, #63
	lsls	r4, r4, #16
	ands	r4, r5
	ldr	r5, .LCPI2_2
	adds	r4, r4, r5
	asrs	r5, r4, #16
	muls	r0, r5, r0
	adds	r0, r7, r0
	uxth	r2, r2
	muls	r1, r5, r1
	adds	r1, r2, r1
	asrs	r2, r1, #16
	adds	r0, r0, r2
	lsls	r0, r0, #11
	lsls	r1, r1, #16
	lsrs	r1, r1, #21
	adds	r0, r1, r0
	ldr	r1, [sp, #32]
	asrs	r1, r1, #14
	adds	r0, r1, r0
	uxth	r1, r0
	asrs	r0, r0, #16
	mov	r2, r3
	muls	r2, r0, r2
	mov	r4, r3
	muls	r4, r1, r4
	lsrs	r4, r4, #16
	adds	r2, r4, r2
	uxth	r4, r2
	asrs	r2, r2, #16
	muls	r0, r5, r0
	adds	r0, r2, r0
	muls	r1, r5, r1
	adds	r1, r4, r1
	asrs	r2, r1, #16
	adds	r0, r0, r2
	lsls	r0, r0, #11
	lsls	r1, r1, #16
	lsrs	r1, r1, #21
	adds	r0, r1, r0
	ldr	r1, [sp, #36]
	adds	r0, r1, r0
	asrs	r1, r0, #16
	mov	r2, r3
	muls	r2, r1, r2
	uxth	r0, r0
	muls	r3, r0, r3
	lsrs	r3, r3, #16
	adds	r2, r3, r2
	asrs	r3, r2, #16
	muls	r1, r5, r1
	adds	r1, r3, r1
	uxth	r2, r2
	muls	r5, r0, r5
	adds	r0, r2, r5
	asrs	r2, r0, #16
	adds	r1, r1, r2
	lsls	r1, r1, #11
	lsls	r0, r0, #16
	lsrs	r0, r0, #21
	adds	r0, r0, r1
	ldr	r1, [sp, #40]
	ldr	r2, .LCPI2_1
	ldr	r1, [r2, r1]
	adds	r0, r1, r0
	subs	r4, r0, #6
	lsrs	r2, r4, #31
	lsrs	r1, r4, #30
	bne	.LBB2_8
	subs	r2, r2, #1
.LBB2_8:
	ldr	r3, [sp, #44]
	adds	r5, r0, #6
	lsrs	r0, r5, #31
	lsrs	r1, r5, #30
	ldr	r1, .LCPI2_0
	bne	.LBB2_10
	subs	r0, r0, #1
.LBB2_10:
	cmp	r2, r0
	beq	.LBB2_11
	b	.LBB2_30
.LBB2_11:
	cmp	r6, r1
	bhs	.LBB2_12
	b	.LBB2_30
.LBB2_12:
	ldr	r0, [sp, #20]
	cmp	r0, #0
	bpl	.LBB2_13
	b	.LBB2_30
.LBB2_13:
	adds	r0, r2, #6
	mov	r1, r5
	lsrs	r1, r0
	mov	r6, r4
	lsrs	r6, r0
	cmp	r6, r1
	beq	.LBB2_14
	b	.LBB2_30
.LBB2_14:
	str	r5, [sp, #20]
	str	r4, [sp, #32]
	ldr	r0, [sp]
	lsrs	r0, r0, #28
	str	r0, [sp, #36]
	ldr	r1, .LCPI2_3
	adds	r0, r1, #1
	ands	r0, r6
	adds	r0, r0, r1
	adds	r4, r0, #2
	str	r4, [sp, #40]
	lsrs	r3, r4, #16
	str	r3, [sp, #44]
	movs	r0, #255
	lsls	r1, r0, #1
	ands	r1, r3
	ldr	r3, .LCPI2_4
	adds	r1, r1, r3
	mvns	r0, r0
	ldrh	r0, [r1, r0]
	lsrs	r3, r4, #9
	mov	r1, r0
	muls	r1, r3, r1
	lsls	r4, r6, #23
	str	r6, [sp]
	lsrs	r6, r4, #16
	mov	r4, r0
	muls	r4, r6, r4
	lsrs	r4, r4, #16
	adds	r1, r1, r4
	ldr	r4, [sp, #24]
	subs	r1, r4, r1
	lsrs	r4, r1, #16
	muls	r4, r0, r4
	uxth	r1, r1
	muls	r1, r0, r1
	lsrs	r0, r1, #16
	adds	r0, r0, r4
	lsls	r0, r0, #2
	lsls	r1, r1, #16
	lsrs	r1, r1, #30
	adds	r1, r1, r0
	uxth	r1, r1
	mov	r4, r3
	muls	r4, r1, r4
	mov	r5, r6
	muls	r5, r1, r5
	lsrs	r5, r5, #16
	adds	r5, r5, r4
	lsrs	r7, r5, #16
	lsrs	r4, r0, #16
	muls	r3, r4, r3
	adds	r0, r3, r7
	ldr	r7, .LCPI2_5
	ands	r5, r7
	muls	r6, r4, r6
	adds	r5, r5, r6
	lsrs	r5, r5, #16
	adds	r0, r0, r5
	ldr	r3, [sp, #24]
	subs	r0, r3, r0
	uxth	r5, r0
	mov	r6, r4
	muls	r6, r5, r6
	muls	r5, r1, r5
	lsrs	r5, r5, #16
	adds	r5, r5, r6
	lsrs	r6, r5, #16
	lsrs	r0, r0, #16
	muls	r4, r0, r4
	adds	r4, r6, r4
	uxth	r5, r5
	muls	r1, r0, r1
	adds	r1, r5, r1
	lsrs	r0, r1, #16
	adds	r0, r4, r0
	lsls	r0, r0, #2
	lsls	r1, r1, #16
	lsrs	r1, r1, #30
	adds	r1, r1, r0
	uxth	r1, r1
	ldr	r6, [sp, #8]
	ldr	r4, [sp, #40]
	muls	r6, r4, r6
	lsrs	r4, r6, #16
	mov	r5, r4
	muls	r5, r1, r5
	ands	r6, r7
	muls	r1, r6, r1
	lsrs	r1, r1, #16
	adds	r1, r1, r5
	lsrs	r5, r1, #16
	lsrs	r0, r0, #16
	muls	r4, r0, r4
	adds	r4, r5, r4
	ands	r1, r7
	muls	r6, r0, r6
	adds	r0, r1, r6
	lsrs	r0, r0, #16
	adds	r0, r4, r0
	adds	r0, #64
	lsrs	r0, r0, #7
	ldr	r1, [sp, #4]
	adds	r3, r0, r1
	lsls	r0, r3, #1
	str	r3, [sp, #8]
	adds	r7, #126
	str	r7, [sp, #24]
	ands	r0, r7
	ldr	r1, [sp, #44]
	mov	r7, r1
	muls	r7, r0, r7
	ldr	r4, [sp]
	uxth	r5, r4
	muls	r0, r5, r0
	lsrs	r6, r0, #16
	str	r2, [sp, #4]
	adds	r2, r6, r7
	lsrs	r6, r2, #16
	lsrs	r7, r3, #15
	muls	r1, r7, r1
	adds	r6, r6, r1
	uxth	r1, r2
	muls	r5, r7, r5
	adds	r5, r1, r5
	lsrs	r1, r5, #16
	lsls	r5, r5, #16
	ldr	r2, [sp, #24]
	ands	r0, r2
	adds	r3, r5, r0
	ldr	r0, [sp, #40]
	adds	r0, r3, r0
	str	r6, [sp, #24]
	mov	r5, r6
	adcs	r5, r1
	movs	r0, #7
	lsls	r0, r0, #29
	lsls	r6, r4, #5
	adds	r0, r6, r0
	ldr	r6, [sp, #16]
	lsls	r6, r6, #2
	ldr	r7, .LCPI2_6
	lsrs	r7, r6
	ldr	r6, [sp, #36]
	subs	r6, r6, r7
	ldr	r2, [sp, #4]
	adds	r2, r6, r2
	lsls	r2, r2, #29
	orrs	r2, r0
	lsrs	r0, r2, #29
	ldr	r2, [sp, #12]
	ands	r7, r2
	adds	r0, r0, r7
	lsls	r0, r0, #23
	ldr	r2, [sp, #8]
	subs	r0, r2, r0
	movs	r6, #0
	mvns	r2, r6
	ldr	r4, .LCPI2_7
	adds	r2, r2, #1
	adcs	r4, r6
	cmp	r5, r4
	bhs	.LBB2_16
	adds	r0, r0, #1
.LBB2_16:
	ldr	r2, [sp, #24]
	adds	r1, r2, r1
	ldr	r2, [sp, #40]
	subs	r2, r3, r2
	sbcs	r1, r6
	lsrs	r1, r1, #17
	ldr	r5, [sp, #20]
	str	r6, [sp, #44]
	beq	.LBB2_18
	subs	r0, r0, #1
.LBB2_18:
	ldr	r1, .LCPI2_8
	adds	r2, r0, r1
	lsls	r0, r2, #9
	lsrs	r0, r0, #8
	ldr	r1, .LCPI2_3
	adds	r0, r0, r1
	adds	r0, r0, #3
	uxth	r3, r0
	lsrs	r1, r5, #16
	mov	r4, r1
	muls	r4, r3, r4
	uxth	r5, r5
	mov	r6, r5
	muls	r6, r3, r6
	str	r6, [sp, #24]
	lsrs	r6, r6, #16
	adds	r4, r6, r4
	lsrs	r6, r4, #16
	lsrs	r7, r0, #16
	muls	r1, r7, r1
	adds	r0, r6, r1
	uxth	r1, r4
	muls	r5, r7, r5
	adds	r1, r1, r5
	str	r1, [sp, #20]
	lsrs	r1, r1, #16
	adds	r4, r0, r1
	str	r2, [sp, #16]
	lsrs	r0, r2, #23
	ldr	r1, [sp, #36]
	adds	r0, r1, r0
	movs	r1, #161
	subs	r0, r1, r0
	ldr	r1, [sp, #28]
	mov	r5, r1
	lsls	r5, r0
	cmp	r4, r5
	bhs	.LBB2_20
	ldr	r1, [sp, #44]
.LBB2_20:
	str	r1, [sp, #40]
	ldr	r1, [sp, #32]
	lsrs	r0, r1, #16
	mov	r6, r0
	muls	r6, r3, r6
	uxth	r1, r1
	muls	r3, r1, r3
	lsrs	r2, r3, #16
	adds	r2, r2, r6
	lsrs	r6, r2, #16
	muls	r0, r7, r0
	adds	r0, r6, r0
	uxth	r2, r2
	muls	r1, r7, r1
	adds	r7, r2, r1
	lsrs	r1, r7, #16
	adds	r0, r0, r1
	cmp	r0, r5
	ldr	r1, [sp, #28]
	blo	.LBB2_22
	ldr	r1, [sp, #44]
.LBB2_22:
	ldr	r2, [sp, #40]
	cmp	r1, r2
	beq	.LBB2_27
	lsls	r1, r7, #16
	uxth	r2, r3
	adds	r1, r1, r2
	mov	r2, r0
	eors	r2, r5
	orrs	r2, r1
	beq	.LBB2_27
	ldr	r1, [sp, #20]
	lsls	r1, r1, #16
	ldr	r2, [sp, #24]
	uxth	r2, r2
	adds	r1, r1, r2
	eors	r4, r5
	orrs	r4, r1
	ldr	r3, [sp, #44]
	beq	.LBB2_30
	cmp	r0, r5
	bhs	.LBB2_28
	ldr	r0, [sp, #16]
	b	.LBB2_29
.LBB2_27:
	ldr	r3, [sp, #44]
	b	.LBB2_30
.LBB2_28:
	ldr	r0, [sp, #16]
	subs	r0, r0, #1
.LBB2_29:
	adds	r3, r0, #1
.LBB2_30:
	mov	r0, r3
	add	sp, #48
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI2_0:
	.long	1063362996
.LCPI2_1:
	.long	rows
.LCPI2_2:
	.long	4292870144
.LCPI2_3:
	.long	16777214
.LCPI2_4:
	.long	seeds
.LCPI2_5:
	.long	65408
.LCPI2_6:
	.long	110724965
.LCPI2_7:
	.long	131071
.LCPI2_8:
	.long	1149239295
.Lfunc_end2:
	.size	nonlinear_exp, .Lfunc_end2-nonlinear_exp
	.cantunwind
	.fnend

	.globl	phase_sigmoid
	.p2align	2
	.type	phase_sigmoid,%function
	.code	16
	.thumb_func
phase_sigmoid:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #20
	mov	r1, r0
	movs	r0, #1
	lsls	r0, r0, #31
	mov	r6, r1
	bics	r6, r0
	movs	r0, #195
	lsls	r0, r0, #24
	adds	r0, r6, r0
	lsrs	r2, r0, #26
	movs	r0, #0
	mvns	r0, r0
	cmp	r2, #0
	beq	.LBB3_1
	b	.LBB3_14
.LBB3_1:
	ldr	r4, .LCPI3_0
	cmp	r6, r4
	str	r0, [sp, #8]
	blo	.LBB3_3
	mov	r2, r0
	b	.LBB3_4
.LBB3_3:
	subs	r2, r0, #1
.LBB3_4:
	ldr	r3, .LCPI3_1
	ands	r1, r3
	adds	r1, r1, r3
	adds	r7, r1, #1
	lsrs	r0, r6, #23
	subs	r0, #122
	str	r0, [sp, #4]
	lsls	r7, r0
	lsrs	r1, r7, #22
	adds	r1, r2, r1
	movs	r0, #12
	muls	r0, r1, r0
	ldr	r1, .LCPI3_2
	str	r0, [sp, #16]
	adds	r1, r1, r0
	ldr	r5, [r1, #4]
	movs	r2, #15
	lsls	r2, r2, #28
	str	r5, [sp]
	bics	r5, r2
	cmp	r6, r4
	blo	.LBB3_6
	rsbs	r5, r5, #0
.LBB3_6:
	ldr	r0, [r1, #8]
	str	r0, [sp, #12]
	lsls	r1, r0, #18
	asrs	r2, r1, #31
	uxth	r0, r7
	mov	r6, r0
	muls	r6, r2, r6
	asrs	r1, r1, #18
	uxth	r1, r1
	mov	r3, r0
	muls	r3, r1, r3
	lsrs	r3, r3, #16
	adds	r3, r3, r6
	asrs	r6, r3, #16
	movs	r4, #63
	lsls	r4, r4, #16
	ands	r4, r7
	ldr	r7, .LCPI3_3
	adds	r4, r4, r7
	asrs	r7, r4, #16
	muls	r2, r7, r2
	adds	r2, r6, r2
	uxth	r3, r3
	muls	r1, r7, r1
	adds	r1, r3, r1
	asrs	r3, r1, #16
	adds	r2, r2, r3
	lsls	r2, r2, #11
	lsls	r1, r1, #16
	lsrs	r1, r1, #21
	adds	r1, r1, r2
	ldr	r2, [sp, #12]
	asrs	r2, r2, #14
	adds	r1, r2, r1
	uxth	r2, r1
	asrs	r1, r1, #16
	mov	r3, r0
	muls	r3, r1, r3
	mov	r4, r0
	muls	r4, r2, r4
	lsrs	r4, r4, #16
	adds	r3, r4, r3
	uxth	r4, r3
	asrs	r3, r3, #16
	muls	r1, r7, r1
	adds	r1, r3, r1
	muls	r2, r7, r2
	adds	r2, r4, r2
	asrs	r3, r2, #16
	adds	r1, r1, r3
	lsls	r1, r1, #11
	lsls	r2, r2, #16
	lsrs	r2, r2, #21
	adds	r1, r2, r1
	adds	r1, r5, r1
	asrs	r2, r1, #16
	mov	r3, r0
	muls	r3, r2, r3
	uxth	r1, r1
	muls	r0, r1, r0
	lsrs	r0, r0, #16
	adds	r0, r0, r3
	asrs	r3, r0, #16
	muls	r2, r7, r2
	adds	r2, r3, r2
	uxth	r0, r0
	muls	r7, r1, r7
	adds	r0, r0, r7
	asrs	r1, r0, #16
	adds	r1, r2, r1
	lsls	r1, r1, #11
	lsls	r0, r0, #16
	lsrs	r0, r0, #21
	adds	r0, r0, r1
	ldr	r1, [sp, #16]
	ldr	r2, .LCPI3_2
	ldr	r1, [r2, r1]
	adds	r1, r1, r0
	subs	r4, r1, #6
	lsrs	r3, r4, #31
	lsrs	r0, r4, #30
	bne	.LBB3_8
	subs	r3, r3, #1
.LBB3_8:
	adds	r2, r1, #6
	lsrs	r1, r2, #31
	lsrs	r0, r2, #30
	bne	.LBB3_10
	subs	r1, r1, #1
.LBB3_10:
	cmp	r3, r1
	bne	.LBB3_13
	adds	r0, r3, #6
	lsrs	r4, r0
	lsrs	r2, r0
	cmp	r4, r2
	bne	.LBB3_13
	ldr	r0, [sp]
	lsrs	r0, r0, #28
	movs	r1, #7
	lsls	r1, r1, #29
	lsls	r2, r4, #5
	adds	r1, r2, r1
	ldr	r2, [sp, #4]
	lsls	r2, r2, #2
	ldr	r4, .LCPI3_4
	lsrs	r4, r2
	subs	r0, r0, r4
	adds	r0, r0, r3
	lsls	r0, r0, #29
	orrs	r0, r1
	add	sp, #20
	pop	{r4, r5, r6, r7, pc}
.LBB3_13:
	ldr	r0, [sp, #8]
.LBB3_14:
	add	sp, #20
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI3_0:
	.long	1063362996
.LCPI3_1:
	.long	8388607
.LCPI3_2:
	.long	rows
.LCPI3_3:
	.long	4292870144
.LCPI3_4:
	.long	110724965
.Lfunc_end3:
	.size	phase_sigmoid, .Lfunc_end3-phase_sigmoid
	.cantunwind
	.fnend

	.globl	affine_sigmoid
	.p2align	2
	.type	affine_sigmoid,%function
	.code	16
	.thumb_func
affine_sigmoid:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #44
	movs	r2, #1
	lsls	r1, r2, #31
	mov	r4, r0
	bics	r4, r1
	movs	r1, #195
	lsls	r1, r1, #24
	adds	r1, r4, r1
	movs	r5, #0
	lsrs	r1, r1, #26
	beq	.LBB4_1
	b	.LBB4_16
.LBB4_1:
	mvns	r3, r2
	ldr	r6, .LCPI4_0
	cmp	r4, r6
	str	r2, [sp, #20]
	blo	.LBB4_3
	adds	r3, r3, #1
.LBB4_3:
	ldr	r2, .LCPI4_1
	str	r0, [sp, #24]
	mov	r1, r0
	ands	r1, r2
	adds	r0, r1, r2
	adds	r1, r0, #1
	lsrs	r0, r4, #23
	subs	r0, #122
	str	r0, [sp, #12]
	lsls	r1, r0
	lsrs	r0, r1, #22
	adds	r2, r3, r0
	movs	r0, #12
	str	r0, [sp, #16]
	muls	r2, r0, r2
	ldr	r0, .LCPI4_2
	str	r2, [sp, #36]
	adds	r0, r0, r2
	ldr	r3, [r0, #4]
	movs	r2, #15
	str	r2, [sp, #8]
	lsls	r2, r2, #28
	str	r3, [sp]
	bics	r3, r2
	cmp	r4, r6
	str	r5, [sp, #40]
	blo	.LBB4_5
	rsbs	r3, r3, #0
.LBB4_5:
	str	r3, [sp, #32]
	ldr	r0, [r0, #8]
	str	r0, [sp, #28]
	lsls	r2, r0, #18
	asrs	r0, r2, #31
	uxth	r3, r1
	mov	r7, r3
	muls	r7, r0, r7
	asrs	r2, r2, #18
	uxth	r2, r2
	mov	r6, r3
	muls	r6, r2, r6
	lsrs	r6, r6, #16
	adds	r6, r6, r7
	asrs	r7, r6, #16
	movs	r5, #63
	str	r5, [sp, #4]
	lsls	r5, r5, #16
	ands	r5, r1
	ldr	r1, .LCPI4_3
	adds	r1, r5, r1
	asrs	r1, r1, #16
	muls	r0, r1, r0
	adds	r0, r7, r0
	uxth	r5, r6
	muls	r2, r1, r2
	adds	r2, r5, r2
	asrs	r5, r2, #16
	adds	r0, r0, r5
	lsls	r0, r0, #11
	lsls	r2, r2, #16
	lsrs	r2, r2, #21
	adds	r0, r2, r0
	ldr	r2, [sp, #28]
	asrs	r2, r2, #14
	adds	r0, r2, r0
	uxth	r2, r0
	asrs	r0, r0, #16
	mov	r5, r3
	muls	r5, r0, r5
	mov	r6, r3
	muls	r6, r2, r6
	lsrs	r6, r6, #16
	adds	r5, r6, r5
	uxth	r6, r5
	asrs	r5, r5, #16
	muls	r0, r1, r0
	adds	r0, r5, r0
	muls	r2, r1, r2
	adds	r2, r6, r2
	asrs	r5, r2, #16
	adds	r0, r0, r5
	lsls	r0, r0, #11
	lsls	r2, r2, #16
	lsrs	r2, r2, #21
	adds	r0, r2, r0
	ldr	r2, [sp, #32]
	adds	r0, r2, r0
	asrs	r2, r0, #16
	mov	r5, r3
	muls	r5, r2, r5
	uxth	r0, r0
	muls	r3, r0, r3
	lsrs	r3, r3, #16
	adds	r3, r3, r5
	asrs	r5, r3, #16
	muls	r2, r1, r2
	adds	r2, r5, r2
	uxth	r3, r3
	muls	r1, r0, r1
	adds	r0, r3, r1
	asrs	r1, r0, #16
	adds	r1, r2, r1
	lsls	r1, r1, #11
	lsls	r0, r0, #16
	lsrs	r0, r0, #21
	adds	r0, r0, r1
	ldr	r1, [sp, #36]
	ldr	r2, .LCPI4_2
	ldr	r1, [r2, r1]
	adds	r0, r1, r0
	subs	r3, r0, #6
	lsrs	r1, r3, #31
	lsrs	r2, r3, #30
	bne	.LBB4_7
	subs	r1, r1, #1
.LBB4_7:
	adds	r5, r0, #6
	lsrs	r0, r5, #31
	lsrs	r2, r5, #30
	ldr	r2, .LCPI4_0
	bne	.LBB4_9
	subs	r0, r0, #1
.LBB4_9:
	cmp	r1, r0
	bne	.LBB4_15
	cmp	r4, r2
	bhs	.LBB4_15
	adds	r0, r1, #6
	lsrs	r5, r0
	lsrs	r3, r0
	cmp	r3, r5
	ldr	r5, [sp, #40]
	bne	.LBB4_16
	ldr	r0, [sp]
	lsrs	r0, r0, #28
	movs	r2, #7
	lsls	r2, r2, #29
	lsls	r4, r3, #5
	adds	r2, r4, r2
	ldr	r4, [sp, #12]
	lsls	r4, r4, #2
	ldr	r5, .LCPI4_4
	lsrs	r5, r4
	subs	r0, r0, r5
	adds	r0, r0, r1
	lsls	r0, r0, #29
	orrs	r0, r2
	lsrs	r0, r0, #29
	ldr	r1, [sp, #8]
	ands	r5, r1
	ldr	r4, [sp, #24]
	lsrs	r1, r4, #31
	adds	r1, r5, r1
	adds	r0, r1, r0
	movs	r1, #13
	subs	r1, r1, r0
	ldr	r2, [sp, #16]
	subs	r0, r2, r0
	ldr	r2, [sp, #20]
	lsls	r2, r0
	ldr	r0, .LCPI4_5
	ands	r3, r0
	adds	r2, r3, r2
	adds	r0, r2, r0
	adds	r0, r0, #1
	lsrs	r0, r1
	cmp	r4, #0
	bpl	.LBB4_14
	rsbs	r0, r0, #0
.LBB4_14:
	ldr	r1, [sp, #4]
	lsls	r1, r1, #24
	adds	r5, r0, r1
	b	.LBB4_16
.LBB4_15:
	ldr	r5, [sp, #40]
.LBB4_16:
	mov	r0, r5
	add	sp, #44
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI4_0:
	.long	1063362996
.LCPI4_1:
	.long	8388607
.LCPI4_2:
	.long	rows
.LCPI4_3:
	.long	4292870144
.LCPI4_4:
	.long	110724965
.LCPI4_5:
	.long	16777215
.Lfunc_end4:
	.size	affine_sigmoid, .Lfunc_end4-affine_sigmoid
	.cantunwind
	.fnend

	.globl	phase_tanh
	.p2align	2
	.type	phase_tanh,%function
	.code	16
	.thumb_func
phase_tanh:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #20
	mov	r1, r0
	movs	r2, #1
	lsls	r0, r2, #31
	mov	r6, r1
	bics	r6, r0
	ldr	r0, .LCPI5_0
	adds	r0, r6, r0
	lsrs	r3, r0, #26
	movs	r0, #0
	mvns	r0, r0
	cmp	r3, #0
	beq	.LBB5_1
	b	.LBB5_13
.LBB5_1:
	lsls	r2, r2, #23
	subs	r3, r2, #1
	ands	r1, r3
	adds	r7, r1, r2
	adds	r1, r6, r2
	lsrs	r1, r1, #23
	subs	r1, #122
	str	r1, [sp, #4]
	lsls	r7, r1
	lsrs	r1, r7, #22
	ldr	r4, .LCPI5_1
	cmp	r6, r4
	str	r0, [sp, #16]
	blo	.LBB5_3
	mov	r2, r0
	b	.LBB5_4
.LBB5_3:
	subs	r2, r0, #1
.LBB5_4:
	adds	r1, r2, r1
	movs	r0, #12
	muls	r0, r1, r0
	ldr	r1, .LCPI5_2
	str	r0, [sp, #12]
	adds	r1, r1, r0
	ldr	r5, [r1, #4]
	movs	r2, #15
	lsls	r2, r2, #28
	str	r5, [sp]
	bics	r5, r2
	cmp	r6, r4
	blo	.LBB5_6
	rsbs	r5, r5, #0
.LBB5_6:
	uxth	r0, r7
	ldr	r4, [r1, #8]
	lsls	r1, r4, #18
	asrs	r2, r1, #31
	mov	r6, r0
	muls	r6, r2, r6
	asrs	r1, r1, #18
	uxth	r1, r1
	mov	r3, r0
	muls	r3, r1, r3
	lsrs	r3, r3, #16
	adds	r3, r3, r6
	uxth	r6, r3
	str	r6, [sp, #8]
	asrs	r3, r3, #16
	movs	r6, #63
	lsls	r6, r6, #16
	ands	r6, r7
	ldr	r7, .LCPI5_3
	adds	r6, r6, r7
	asrs	r7, r6, #16
	muls	r2, r7, r2
	adds	r2, r3, r2
	muls	r1, r7, r1
	ldr	r3, [sp, #8]
	adds	r1, r3, r1
	asrs	r3, r1, #16
	adds	r2, r2, r3
	lsls	r2, r2, #11
	lsls	r1, r1, #16
	lsrs	r1, r1, #21
	adds	r1, r1, r2
	asrs	r2, r4, #14
	adds	r1, r2, r1
	uxth	r2, r1
	asrs	r1, r1, #16
	mov	r3, r0
	muls	r3, r1, r3
	mov	r4, r0
	muls	r4, r2, r4
	lsrs	r4, r4, #16
	adds	r3, r4, r3
	uxth	r4, r3
	asrs	r3, r3, #16
	muls	r1, r7, r1
	adds	r1, r3, r1
	muls	r2, r7, r2
	adds	r2, r4, r2
	asrs	r3, r2, #16
	adds	r1, r1, r3
	lsls	r1, r1, #11
	lsls	r2, r2, #16
	lsrs	r2, r2, #21
	adds	r1, r2, r1
	adds	r1, r5, r1
	asrs	r2, r1, #16
	mov	r3, r0
	muls	r3, r2, r3
	uxth	r1, r1
	muls	r0, r1, r0
	lsrs	r0, r0, #16
	adds	r0, r0, r3
	asrs	r3, r0, #16
	muls	r2, r7, r2
	adds	r2, r3, r2
	uxth	r0, r0
	muls	r7, r1, r7
	adds	r0, r0, r7
	asrs	r1, r0, #16
	adds	r1, r2, r1
	lsls	r1, r1, #11
	lsls	r0, r0, #16
	lsrs	r0, r0, #21
	adds	r0, r0, r1
	ldr	r1, [sp, #12]
	ldr	r2, .LCPI5_2
	ldr	r1, [r2, r1]
	adds	r1, r1, r0
	subs	r4, r1, #6
	lsrs	r3, r4, #31
	lsrs	r0, r4, #30
	bne	.LBB5_8
	subs	r3, r3, #1
.LBB5_8:
	ldr	r0, [sp, #16]
	adds	r2, r1, #6
	lsrs	r1, r2, #31
	lsrs	r5, r2, #30
	bne	.LBB5_10
	subs	r1, r1, #1
.LBB5_10:
	cmp	r3, r1
	bne	.LBB5_13
	adds	r1, r3, #6
	lsrs	r4, r1
	lsrs	r2, r1
	cmp	r4, r2
	bne	.LBB5_13
	ldr	r0, [sp]
	lsrs	r0, r0, #28
	movs	r1, #7
	lsls	r1, r1, #29
	lsls	r2, r4, #5
	adds	r1, r2, r1
	ldr	r2, [sp, #4]
	lsls	r2, r2, #2
	ldr	r4, .LCPI5_4
	lsrs	r4, r2
	subs	r0, r0, r4
	adds	r0, r0, r3
	lsls	r0, r0, #29
	orrs	r0, r1
.LBB5_13:
	add	sp, #20
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI5_0:
	.long	3279945728
.LCPI5_1:
	.long	1054974388
.LCPI5_2:
	.long	rows
.LCPI5_3:
	.long	4292870144
.LCPI5_4:
	.long	110724965
.Lfunc_end5:
	.size	phase_tanh, .Lfunc_end5-phase_tanh
	.cantunwind
	.fnend

	.globl	affine_tanh
	.p2align	2
	.type	affine_tanh,%function
	.code	16
	.thumb_func
affine_tanh:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #32
	ldr	r1, .LCPI6_0
	mov	r4, r0
	ands	r4, r1
	ldr	r1, .LCPI6_1
	adds	r1, r4, r1
	movs	r3, #0
	lsrs	r1, r1, #26
	beq	.LBB6_1
	b	.LBB6_13
.LBB6_1:
	str	r3, [sp, #28]
	movs	r1, #1
	lsls	r3, r1, #23
	subs	r2, r3, #1
	str	r0, [sp, #12]
	ands	r2, r0
	adds	r5, r2, r3
	adds	r0, r4, r3
	lsrs	r0, r0, #23
	subs	r0, #122
	str	r0, [sp, #8]
	lsls	r5, r0
	lsrs	r0, r5, #22
	mvns	r1, r1
	ldr	r3, .LCPI6_2
	cmp	r4, r3
	blo	.LBB6_3
	adds	r1, r1, #1
.LBB6_3:
	adds	r1, r1, r0
	movs	r0, #12
	muls	r0, r1, r0
	ldr	r1, .LCPI6_3
	str	r0, [sp, #24]
	adds	r1, r1, r0
	ldr	r6, [r1, #4]
	movs	r0, #15
	str	r0, [sp, #4]
	lsls	r2, r0, #28
	str	r6, [sp]
	bics	r6, r2
	cmp	r4, r3
	blo	.LBB6_5
	rsbs	r6, r6, #0
.LBB6_5:
	str	r6, [sp, #20]
	uxth	r7, r5
	ldr	r1, [r1, #8]
	lsls	r2, r1, #18
	asrs	r3, r2, #31
	mov	r6, r7
	muls	r6, r3, r6
	asrs	r2, r2, #18
	uxth	r2, r2
	mov	r0, r7
	muls	r0, r2, r0
	lsrs	r0, r0, #16
	adds	r0, r0, r6
	uxth	r6, r0
	str	r6, [sp, #16]
	asrs	r0, r0, #16
	movs	r6, #63
	lsls	r6, r6, #16
	ands	r6, r5
	ldr	r5, .LCPI6_4
	adds	r5, r6, r5
	asrs	r5, r5, #16
	muls	r3, r5, r3
	adds	r0, r0, r3
	muls	r2, r5, r2
	ldr	r3, [sp, #16]
	adds	r2, r3, r2
	asrs	r3, r2, #16
	adds	r0, r0, r3
	lsls	r0, r0, #11
	lsls	r2, r2, #16
	lsrs	r2, r2, #21
	adds	r0, r2, r0
	asrs	r1, r1, #14
	adds	r0, r1, r0
	uxth	r1, r0
	asrs	r0, r0, #16
	mov	r2, r7
	muls	r2, r0, r2
	mov	r3, r7
	muls	r3, r1, r3
	lsrs	r3, r3, #16
	adds	r2, r3, r2
	uxth	r3, r2
	asrs	r2, r2, #16
	muls	r0, r5, r0
	adds	r0, r2, r0
	muls	r1, r5, r1
	adds	r1, r3, r1
	asrs	r2, r1, #16
	adds	r0, r0, r2
	lsls	r0, r0, #11
	lsls	r1, r1, #16
	lsrs	r1, r1, #21
	adds	r0, r1, r0
	ldr	r1, [sp, #20]
	adds	r0, r1, r0
	asrs	r1, r0, #16
	mov	r2, r7
	muls	r2, r1, r2
	uxth	r0, r0
	muls	r7, r0, r7
	lsrs	r3, r7, #16
	adds	r2, r3, r2
	asrs	r3, r2, #16
	muls	r1, r5, r1
	adds	r1, r3, r1
	uxth	r2, r2
	muls	r5, r0, r5
	adds	r0, r2, r5
	asrs	r2, r0, #16
	adds	r1, r1, r2
	lsls	r1, r1, #11
	lsls	r0, r0, #16
	lsrs	r0, r0, #21
	adds	r0, r0, r1
	ldr	r1, [sp, #24]
	ldr	r2, .LCPI6_3
	ldr	r1, [r2, r1]
	adds	r0, r1, r0
	subs	r5, r0, #6
	lsrs	r2, r5, #31
	lsrs	r1, r5, #30
	bne	.LBB6_7
	subs	r2, r2, #1
.LBB6_7:
	adds	r1, r0, #6
	lsrs	r0, r1, #31
	lsrs	r3, r1, #30
	bne	.LBB6_9
	subs	r0, r0, #1
.LBB6_9:
	ldr	r3, [sp, #28]
	cmp	r2, r0
	bne	.LBB6_13
	ldr	r0, .LCPI6_2
	cmp	r4, r0
	bhs	.LBB6_13
	adds	r0, r2, #6
	lsrs	r1, r0
	lsrs	r5, r0
	cmp	r5, r1
	bne	.LBB6_13
	ldr	r0, [sp]
	lsrs	r1, r0, #28
	ldr	r0, .LCPI6_0
	adds	r0, r0, #1
	ldr	r4, [sp, #12]
	ands	r4, r0
	ldr	r0, .LCPI6_5
	lsls	r3, r5, #5
	ands	r5, r0
	adds	r0, r5, r0
	adds	r0, r0, #2
	lsrs	r0, r0, #1
	adds	r0, r0, r4
	movs	r4, #7
	lsls	r4, r4, #29
	adds	r3, r3, r4
	ldr	r4, [sp, #8]
	lsls	r4, r4, #2
	ldr	r5, .LCPI6_6
	lsrs	r5, r4
	subs	r1, r1, r5
	adds	r1, r1, r2
	lsls	r1, r1, #29
	orrs	r1, r3
	lsrs	r1, r1, #29
	ldr	r2, [sp, #4]
	ands	r5, r2
	adds	r1, r1, r5
	lsls	r1, r1, #23
	adds	r0, r0, r1
	movs	r1, #57
	lsls	r1, r1, #24
	adds	r3, r0, r1
.LBB6_13:
	mov	r0, r3
	add	sp, #32
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI6_0:
	.long	2147483647
.LCPI6_1:
	.long	3279945728
.LCPI6_2:
	.long	1054974388
.LCPI6_3:
	.long	rows
.LCPI6_4:
	.long	4292870144
.LCPI6_5:
	.long	16777215
.LCPI6_6:
	.long	110724965
.Lfunc_end6:
	.size	affine_tanh, .Lfunc_end6-affine_tanh
	.cantunwind
	.fnend

	.type	rows,%object
	.section	.rodata,"a",%progbits
	.p2align	2, 0x0
rows:
	.long	1342006639
	.long	1878945818
	.long	3959601837
	.long	1878580023
	.long	1878847588
	.long	3825695407
	.long	1207462134
	.long	2013100169
	.long	3993484633
	.long	1475487049
	.long	2013018417
	.long	3926785370
	.long	1743332191
	.long	2012920402
	.long	3860266332
	.long	2010965080
	.long	2012806173
	.long	3793960287
	.long	1139176670
	.long	2214297444
	.long	4011441841
	.long	1272732358
	.long	2214224201
	.long	3978542770
	.long	1406133541
	.long	2214142946
	.long	3945807540
	.long	1539364235
	.long	2214053718
	.long	3913236150
	.long	1672408533
	.long	2213956559
	.long	3880844984
	.long	1805250624
	.long	2213851517
	.long	3848650426
	.long	1937874788
	.long	2213738642
	.long	3816685244
	.long	2070265415
	.long	2213617989
	.long	3784933054
	.long	1101203502
	.long	2448922087
	.long	4024205152
	.long	1167142086
	.long	2448854070
	.long	4008591202
	.long	1232940833
	.long	2448782255
	.long	3993091939
	.long	1298592181
	.long	2448706677
	.long	3977756517
	.long	1364088638
	.long	2448627370
	.long	3962568550
	.long	1429422786
	.long	2448544374
	.long	3947528040
	.long	1494587283
	.long	2448457725
	.long	3932651370
	.long	1559574864
	.long	2448367466
	.long	3917938539
	.long	1624378351
	.long	2448273637
	.long	3903405933
	.long	1688990647
	.long	2448176283
	.long	3889053551
	.long	1753404746
	.long	2448075448
	.long	3874897777
	.long	1817613733
	.long	2447971178
	.long	3860922227
	.long	1881610785
	.long	2447863522
	.long	3847159669
	.long	1945389178
	.long	2447752527
	.long	3833577335
	.long	2008942285
	.long	2447638244
	.long	3820224377
	.long	2072263582
	.long	2447520725
	.long	3807068027
	.long	2135346647
	.long	2447400022
	.long	3794141054
	.long	1099092584
	.long	2700033102
	.long	4038197184
	.long	1130386468
	.long	2699969648
	.long	4031954881
	.long	1161551928
	.long	2699904683
	.long	4025827266
	.long	1192585972
	.long	2699838237
	.long	4019830723
	.long	1223485667
	.long	2699770338
	.long	4013932485
	.long	1254248134
	.long	2699701015
	.long	4008165318
	.long	1284870557
	.long	2699630298
	.long	4002512839
	.long	1315350177
	.long	2699558217
	.long	3996991432
	.long	1345684297
	.long	2699484803
	.long	3991584714
	.long	1375870280
	.long	2699410085
	.long	3986309067
	.long	1405905550
	.long	2699334096
	.long	3981164492
	.long	1435787595
	.long	2699256865
	.long	3976150990
	.long	1465513965
	.long	2699178426
	.long	3971268559
	.long	1495082274
	.long	2699098809
	.long	3966500816
	.long	1524490197
	.long	2699018046
	.long	3961880530
	.long	1553735477
	.long	2698936170
	.long	3957391315
	.long	1582815918
	.long	2698853213
	.long	3953016788
	.long	1611729391
	.long	2698769207
	.long	3948789718
	.long	1640473830
	.long	2698684185
	.long	3944693719
	.long	1669047236
	.long	2698598180
	.long	3940728792
	.long	1697447675
	.long	2698511223
	.long	3936911322
	.long	1725673276
	.long	2698423348
	.long	3933208539
	.long	1753722236
	.long	2698334587
	.long	3929653212
	.long	1781592816
	.long	2698244973
	.long	3926228958
	.long	1776475670
	.long	2698233276
	.long	888258419
	.long	1748933968
	.long	2698018107
	.long	874479477
	.long	1721819260
	.long	2697806273
	.long	860929911
	.long	1695124926
	.long	2697597723
	.long	847576953
	.long	1668844450
	.long	2697392407
	.long	834436987
	.long	1642971415
	.long	2697190274
	.long	821510013
	.long	1617499504
	.long	2696991275
	.long	808763263
	.long	1592422499
	.long	2696795361
	.long	796229505
	.long	1567734276
	.long	2696602484
	.long	783875971
	.long	1543428809
	.long	2696412598
	.long	771735429
	.long	1519500163
	.long	2696225655
	.long	759758727
	.long	1495942497
	.long	2696041611
	.long	747995017
	.long	1472750058
	.long	2695860420
	.long	736395147
	.long	1449917185
	.long	2695682038
	.long	724975501
	.long	1427438303
	.long	2695506422
	.long	713736079
	.long	1405307923
	.long	2695333528
	.long	702676880
	.long	1383520643
	.long	2695163315
	.long	691781522
	.long	1362071144
	.long	2694995741
	.long	681050004
	.long	1340954188
	.long	2694830765
	.long	670498709
	.long	1320164620
	.long	2694668346
	.long	660094871
	.long	1299697365
	.long	2694508446
	.long	649871257
	.long	1279547425
	.long	2694351024
	.long	639795098
	.long	1259709881
	.long	2694196043
	.long	629866396
	.long	1240179889
	.long	2694043465
	.long	620101533
	.long	1220952682
	.long	2693893253
	.long	610500511
	.long	1202023565
	.long	2693745369
	.long	601030560
	.long	1183387917
	.long	2693599778
	.long	591708066
	.long	1165041188
	.long	2693456444
	.long	582533027
	.long	1146978899
	.long	2693315333
	.long	573505445
	.long	1129196639
	.long	2693176409
	.long	564608934
	.long	1111690068
	.long	2693039639
	.long	555859880
	.long	1094454911
	.long	2692904989
	.long	547241897
	.long	1077486960
	.long	2692772427
	.long	538754986
	.long	2121564146
	.long	2432493824
	.long	1060798295
	.long	2088672343
	.long	2432236857
	.long	1044348762
	.long	2056290480
	.long	2431983873
	.long	1028161373
	.long	2024410651
	.long	2431734812
	.long	1012219743
	.long	1993025073
	.long	2431489612
	.long	996523874
	.long	1962126083
	.long	2431248214
	.long	981073764
	.long	1931706138
	.long	2431010558
	.long	965869414
	.long	1901757810
	.long	2430776587
	.long	950894441
	.long	1872273788
	.long	2430546243
	.long	936148843
	.long	1843246873
	.long	2430319470
	.long	921632622
	.long	1814669979
	.long	2430096213
	.long	907345776
	.long	1786536129
	.long	2429876418
	.long	893288306
	.long	1758838453
	.long	2429660029
	.long	879427444
	.long	1731570191
	.long	2429446996
	.long	865795958
	.long	1704724683
	.long	2429237266
	.long	852377465
	.long	1678295377
	.long	2429030787
	.long	839171963
	.long	1652275819
	.long	2428827509
	.long	826146685
	.long	1626659656
	.long	2428627383
	.long	813350783
	.long	1601440636
	.long	2428430359
	.long	800735105
	.long	1576612600
	.long	2428236390
	.long	788316035
	.long	1552169487
	.long	2428045428
	.long	776093573
	.long	1528105330
	.long	2427857427
	.long	764067719
	.long	1504414253
	.long	2427672340
	.long	752222088
	.long	1481090471
	.long	2427490123
	.long	740556682
	.long	1458128292
	.long	2427310731
	.long	729087884
	.long	1435522108
	.long	2427134120
	.long	717782926
	.long	1413266401
	.long	2426960248
	.long	706641808
	.long	1391355736
	.long	2426789071
	.long	695697297
	.long	1369784765
	.long	2426620547
	.long	684916627
	.long	1348548220
	.long	2426454637
	.long	674283413
	.long	1327640918
	.long	2426291299
	.long	663830422
	.long	1307057754
	.long	2426130493
	.long	653541272
	.long	1286793701
	.long	2425972180
	.long	643415962
	.long	1266843814
	.long	2425816321
	.long	633438107
	.long	1247203221
	.long	2425662879
	.long	623624093
	.long	1227867128
	.long	2425511816
	.long	613957534
	.long	1208830812
	.long	2425363095
	.long	604438432
	.long	1190089628
	.long	2425216679
	.long	595066785
	.long	1171638998
	.long	2425072534
	.long	585842595
	.long	1153474419
	.long	2424930623
	.long	576749476
	.long	1135591456
	.long	2424790912
	.long	567820198
	.long	1117985742
	.long	2424653368
	.long	559005607
	.long	1100652980
	.long	2424517955
	.long	550338473
	.long	1083588937
	.long	2424384643
	.long	541818794
	.long	2133578895
	.long	2164152233
	.long	1066811222
	.long	2100500820
	.long	2163893811
	.long	1050263385
	.long	2067935573
	.long	2163639395
	.long	1033977692
	.long	2035875204
	.long	2163388923
	.long	1017954142
	.long	2004311884
	.long	2163142335
	.long	1002176353
	.long	1973237909
	.long	2162899569
	.long	986627939
	.long	1942645691
	.long	2162660567
	.long	971341670
	.long	1912527761
	.long	2162425271
	.long	956284776
	.long	1882876766
	.long	2162193623
	.long	941457258
	.long	1853685468
	.long	2161965566
	.long	926859117
	.long	1824946738
	.long	2161741044
	.long	912490351
	.long	1796653562
	.long	2161520004
	.long	898350961
	.long	1768799030
	.long	2161302390
	.long	884408179
	.long	1741376343
	.long	2161088151
	.long	870711158
	.long	1714378805
	.long	2160877232
	.long	857210744
	.long	1687799825
	.long	2160669584
	.long	843923322
	.long	1661632914
	.long	2160465155
	.long	830832508
	.long	1635871684
	.long	2160263896
	.long	817954686
	.long	1610509844
	.long	2160065756
	.long	805273472
	.long	1585541203
	.long	2159870689
	.long	792788866
	.long	1560959665
	.long	2159678645
	.long	780500868
	.long	1536759229
	.long	2159489579
	.long	768393094
	.long	1512933985
	.long	2159303445
	.long	756481928
	.long	1489478118
	.long	2159120196
	.long	744750986
	.long	1466385900
	.long	2158939788
	.long	733216651
	.long	1443651694
	.long	2158762177
	.long	721846157
	.long	1421269949
	.long	2158587319
	.long	710655887
	.long	1399235201
	.long	2158415173
	.long	699629457
	.long	1377542070
	.long	2158245695
	.long	688783251
	.long	1356185259
	.long	2158078845
	.long	678100884
	.long	1335159556
	.long	2157914582
	.long	667598742
	.long	1314459825
	.long	2157752865
	.long	657244056
	.long	1294081015
	.long	2157593656
	.long	647053209
	.long	1274018148
	.long	2157436915
	.long	637026203
	.long	1254266328
	.long	2157282604
	.long	627146652
	.long	1234820731
	.long	2157130685
	.long	617430942
	.long	1215676610
	.long	2156981122
	.long	607862687
	.long	1196829291
	.long	2156833877
	.long	598425505
	.long	1178274172
	.long	2156688915
	.long	589152162
	.long	1160006725
	.long	2156546201
	.long	580026276
	.long	1142022487
	.long	2156405699
	.long	571031461
	.long	1124317070
	.long	2156267375
	.long	562167719
	.long	1106886149
	.long	2156131196
	.long	553451432
	.long	1089725470
	.long	2155997128
	.long	544882601
	.long	2145661685
	.long	1895811174
	.long	1072840533
	.long	2112396284
	.long	1895551288
	.long	1056210776
	.long	2079646615
	.long	1895295431
	.long	1039843163
	.long	2047404683
	.long	1895043541
	.long	1023721309
	.long	2015662615
	.long	1894795556
	.long	1007845216
	.long	1984412663
	.long	1894551416
	.long	992214882
	.long	1953647196
	.long	1894311061
	.long	976846693
	.long	1923358704
	.long	1894074432
	.long	961691495
	.long	1893539791
	.long	1893841472
	.long	946782058
	.long	1864183178
	.long	1893612123
	.long	932101996
	.long	1835281696
	.long	1893386330
	.long	917651310
	.long	1806828291
	.long	1893164038
	.long	903430000
	.long	1778816015
	.long	1892945192
	.long	889421683
	.long	1751238028
	.long	1892729739
	.long	875642741
	.long	1724087599
	.long	1892517626
	.long	862060407
	.long	1697358099
	.long	1892308802
	.long	848691065
	.long	1671043000
	.long	1892103215
	.long	835534715
	.long	1645135880
	.long	1891900816
	.long	822591357
	.long	1619630412
	.long	1891701555
	.long	809828223
	.long	1594520370
	.long	1891505382
	.long	797278081
	.long	1569799623
	.long	1891312252
	.long	784908163
	.long	1545462136
	.long	1891122115
	.long	772751237
	.long	1521501966
	.long	1890934926
	.long	760774535
	.long	1497913265
	.long	1890750639
	.long	748978057
	.long	1474690272
	.long	1890569210
	.long	737361803
	.long	1451827318
	.long	1890390593
	.long	725925773
	.long	1429318822
	.long	1890214745
	.long	714669966
	.long	1407159288
	.long	1890041624
	.long	703594384
	.long	1385343305
	.long	1889871187
	.long	692682642
	.long	1363865548
	.long	1889703392
	.long	681951124
	.long	1342720772
	.long	1889538198
	.long	671383445
	.long	1321903816
	.long	1889375566
	.long	660963223
	.long	1301409597
	.long	1889215454
	.long	650723225
	.long	1281233112
	.long	1889057826
	.long	640630682
	.long	1261369433
	.long	1888902641
	.long	630701980
	.long	1241813713
	.long	1888749862
	.long	620920733
	.long	1222561176
	.long	1888599451
	.long	611303327
	.long	1203607122
	.long	1888451373
	.long	601816992
	.long	1184946923
	.long	1888305590
	.long	592494498
	.long	1166576023
	.long	1888162067
	.long	583303075
	.long	1148489939
	.long	1888020770
	.long	574259109
	.long	1130684253
	.long	1887881663
	.long	565362598
	.long	1113154618
	.long	1887744712
	.long	556597160
	.long	1095896755
	.long	1887609885
	.long	547962793
	.long	1078906451
	.long	1887477149
	.long	539475882
	.long	2124359113
	.long	1627209292
	.long	1062190935
	.long	2091423978
	.long	1626951986
	.long	1045725018
	.long	2058999455
	.long	1626698669
	.long	1029521244
	.long	2027077627
	.long	1626449280
	.long	1013546847
	.long	1995650701
	.long	1626203757
	.long	997834593
	.long	1964711005
	.long	1625962041
	.long	982368100
	.long	1934250984
	.long	1625724072
	.long	967147366
	.long	1904263202
	.long	1625489792
	.long	952156009
	.long	1874740338
	.long	1625259145
	.long	937394027
	.long	1845675183
	.long	1625032073
	.long	922861421
	.long	1817060641
	.long	1624808522
	.long	908541808
	.long	1788889727
	.long	1624588437
	.long	894467954
	.long	1761155563
	.long	1624371764
	.long	880590708
	.long	1733851376
	.long	1624158450
	.long	866942838
	.long	1706970502
	.long	1623948443
	.long	853507960
	.long	1680506378
	.long	1623741692
	.long	840269690
	.long	1654452541
	.long	1623538146
	.long	827244413
	.long	1628802632
	.long	1623337757
	.long	814415743
	.long	1603550388
	.long	1623140473
	.long	801783681
	.long	1578689643
	.long	1622946249
	.long	789364611
	.long	1554214329
	.long	1622755035
	.long	777125764
	.long	1530118469
	.long	1622566787
	.long	765083526
	.long	1506396181
	.long	1622381456
	.long	753221512
	.long	1483041673
	.long	1622198999
	.long	741539722
	.long	1460049243
	.long	1622019371
	.long	730038156
	.long	1437413278
	.long	1621842527
	.long	718716814
	.long	1415128250
	.long	1621668425
	.long	707575696
	.long	1393188720
	.long	1621497023
	.long	696614801
	.long	1371589331
	.long	1621328278
	.long	685817747
	.long	1350324810
	.long	1621162149
	.long	675184533
	.long	1329389964
	.long	1620998595
	.long	664715158
	.long	1308779683
	.long	1620837577
	.long	654409624
	.long	1288488935
	.long	1620679056
	.long	644267930
	.long	1268512765
	.long	1620522992
	.long	634273691
	.long	1248846298
	.long	1620369348
	.long	624443293
	.long	1229484730
	.long	1620218085
	.long	614760350
	.long	1210423336
	.long	1620069168
	.long	605224864
	.long	1191657462
	.long	1619922560
	.long	595836833
	.long	1173182525
	.long	1619778224
	.long	586612643
	.long	1154994016
	.long	1619636127
	.long	577519524
	.long	1137087494
	.long	1619496232
	.long	568557478
	.long	1119458586
	.long	1619358506
	.long	559742887
	.long	1102102989
	.long	1619222916
	.long	551075752
	.long	1085016466
	.long	1619089427
	.long	542523306
	.long	2136389690
	.long	1358867824
	.long	1068203862
	.long	2103268038
	.long	1358609062
	.long	1051656025
	.long	2070659890
	.long	1358354310
	.long	1035353947
	.long	2038557284
	.long	1358103509
	.long	1019297630
	.long	2006952382
	.long	1357856595
	.long	1003487073
	.long	1975837470
	.long	1357613510
	.long	987938659
	.long	1945204949
	.long	1357374194
	.long	972619621
	.long	1915047342
	.long	1357138587
	.long	957546344
	.long	1885357284
	.long	1356906634
	.long	942702442
	.long	1856127529
	.long	1356678276
	.long	928087916
	.long	1827350939
	.long	1356453459
	.long	913686383
	.long	1799020489
	.long	1356232128
	.long	899530609
	.long	1771129261
	.long	1356014227
	.long	885587827
	.long	1743670447
	.long	1355799705
	.long	871858037
	.long	1716637342
	.long	1355588509
	.long	858341240
	.long	1690023347
	.long	1355380587
	.long	845021050
	.long	1663821964
	.long	1355175889
	.long	831930236
	.long	1638026795
	.long	1354974364
	.long	819036030
	.long	1612631544
	.long	1354775964
	.long	806338432
	.long	1587630009
	.long	1354580639
	.long	793837442
	.long	1563016087
	.long	1354388343
	.long	781516676
	.long	1538783769
	.long	1354199028
	.long	769408902
	.long	1514927138
	.long	1354012648
	.long	757481352
	.long	1491440369
	.long	1353829158
	.long	745734025
	.long	1468317730
	.long	1353648512
	.long	734183307
	.long	1445553573
	.long	1353470667
	.long	722796429
	.long	1423142342
	.long	1353295580
	.long	711589775
	.long	1401078565
	.long	1353123206
	.long	700563345
	.long	1379356855
	.long	1352953505
	.long	689700754
	.long	1357971910
	.long	1352786436
	.long	679002004
	.long	1336918507
	.long	1352621956
	.long	668483478
	.long	1316191506
	.long	1352460026
	.long	658112407
	.long	1295785848
	.long	1352300607
	.long	647905177
	.long	1275696551
	.long	1352143659
	.long	637861787
	.long	1255918709
	.long	1351989145
	.long	627982236
	.long	1236447494
	.long	1351837026
	.long	618233758
	.long	1217278153
	.long	1351687266
	.long	608649119
	.long	1198406004
	.long	1351539827
	.long	599211937
	.long	1179826441
	.long	1351394674
	.long	589922210
	.long	1161534927
	.long	1351251772
	.long	580779940
	.long	1143526998
	.long	1351111085
	.long	571785125
	.long	1125798255
	.long	1350972579
	.long	562921383
	.long	1108344371
	.long	1350836220
	.long	554188712
	.long	1091161084
	.long	1350701976
	.long	545603497
	.long	1074244199
	.long	1350569813
	.long	537132971
	.long	2115179173
	.long	1090266661
	.long	1057603416
	.long	2082386360
	.long	1090010467
	.long	1041203035
	.long	2050101951
	.long	1089758245
	.long	1025064797
	.long	2018318067
	.long	1089509934
	.long	1009172320
	.long	1987026945
	.long	1089265472
	.long	993525602
	.long	1956220948
	.long	1089024800
	.long	978124645
	.long	1925892553
	.long	1088787860
	.long	962969447
	.long	1896034357
	.long	1088554592
	.long	948027241
	.long	1866639069
	.long	1088324942
	.long	933330796
	.long	1837699512
	.long	1088098851
	.long	918863726
	.long	1809208622
	.long	1087876266
	.long	904626032
	.long	1781159442
	.long	1087657132
	.long	890601330
	.long	1753545125
	.long	1087441395
	.long	876789621
	.long	1726358927
	.long	1087229003
	.long	863190903
	.long	1699594213
	.long	1087019904
	.long	849805177
	.long	1673244447
	.long	1086814046
	.long	836632443
	.long	1647303196
	.long	1086611380
	.long	823672701
	.long	1621764127
	.long	1086411856
	.long	810893183
	.long	1596621005
	.long	1086215426
	.long	798326657
	.long	1571867691
	.long	1086022040
	.long	785956739
	.long	1547498141
	.long	1085831653
	.long	773767045
	.long	1523506406
	.long	1085644218
	.long	761773959
	.long	1499886629
	.long	1085459688
	.long	749961097
	.long	1476633042
	.long	1085278020
	.long	738328459
	.long	1453739968
	.long	1085099168
	.long	726892428
	.long	1431201819
	.long	1084923088
	.long	715620238
	.long	1409013092
	.long	1084749739
	.long	704528272
	.long	1387168368
	.long	1084579077
	.long	693600146
	.long	1365662316
	.long	1084411061
	.long	682852243
	.long	1344489685
	.long	1084245650
	.long	672268181
	.long	1323645304
	.long	1084082803
	.long	661831575
	.long	1303124086
	.long	1083922481
	.long	651575192
	.long	1282921019
	.long	1083764644
	.long	641482650
	.long	1263031172
	.long	1083609255
	.long	631537564
	.long	1243449689
	.long	1083456275
	.long	621739933
	.long	1224171789
	.long	1083305666
	.long	612106143
	.long	1205192764
	.long	1083157392
	.long	602619808
	.long	1186507982
	.long	1083011418
	.long	593264546
	.long	1168112881
	.long	1082867706
	.long	584073123
	.long	1150002969
	.long	1082726222
	.long	575012773
	.long	1132173826
	.long	1082586932
	.long	566099878
	.long	1114621098
	.long	1082449801
	.long	557334439
	.long	1097340499
	.long	1082314797
	.long	548683689
	.long	1080327812
	.long	1082181885
	.long	540180394
	.long	2127157763
	.long	821924788
	.long	1063599959
	.long	2094179238
	.long	821667143
	.long	1047101274
	.long	2061711999
	.long	821413493
	.long	1030864732
	.long	2029748117
	.long	821163775
	.long	1014890335
	.long	1998279789
	.long	820917929
	.long	999161697
	.long	1967299332
	.long	820675894
	.long	983662436
	.long	1936799183
	.long	820437612
	.long	968408934
	.long	1906771895
	.long	820203023
	.long	953401192
	.long	1877210137
	.long	819972072
	.long	938622827
	.long	1848106691
	.long	819744702
	.long	924073837
	.long	1819454453
	.long	819520856
	.long	909737839
	.long	1791246426
	.long	819300481
	.long	895647602
	.long	1763475724
	.long	819083522
	.long	881753972
	.long	1736135567
	.long	818869927
	.long	868089718
	.long	1709219280
	.long	818659644
	.long	854622072
	.long	1682720291
	.long	818452620
	.long	841383802
	.long	1656632131
	.long	818248807
	.long	828325756
	.long	1630948431
	.long	818048153
	.long	815497086
	.long	1605662919
	.long	817850610
	.long	802848640
	.long	1580769423
	.long	817656129
	.long	790396802
	.long	1556261864
	.long	817464664
	.long	778141572
	.long	1532134261
	.long	817276167
	.long	766082950
	.long	1508380720
	.long	817090592
	.long	754204552
	.long	1484995445
	.long	816907895
	.long	742506378
	.long	1461972725
	.long	816728030
	.long	731004812
	.long	1439306938
	.long	816550953
	.long	719667086
	.long	1416992553
	.long	816376622
	.long	708509583
	.long	1395024119
	.long	816204994
	.long	697532305
	.long	1373396275
	.long	816036026
	.long	686718867
	.long	1352103739
	.long	815869678
	.long	676069269
	.long	1331141314
	.long	815705910
	.long	665583510
	.long	1310503881
	.long	815544680
	.long	655261592
	.long	1290186401
	.long	815385949
	.long	645103513
	.long	1270183915
	.long	815229680
	.long	635109275
	.long	1250491539
	.long	815075833
	.long	625262493
	.long	1231104464
	.long	814924372
	.long	615563166
	.long	1212017959
	.long	814775258
	.long	606027680
	.long	1193227362
	.long	814628457
	.long	596623265
	.long	1174728086
	.long	814483931
	.long	587382691
	.long	1156515615
	.long	814341646
	.long	578273188
	.long	1138585503
	.long	814201567
	.long	569311142
	.long	1120933371
	.long	814063660
	.long	560480167
	.long	1103554910
	.long	813927891
	.long	551796648
	.long	1086445876
	.long	813794226
	.long	543244202
	.long	2139204189
	.long	553583445
	.long	1069612886
	.long	2106038902
	.long	553324341
	.long	1053032281
	.long	2073387795
	.long	553069254
	.long	1036713819
	.long	2041242897
	.long	552818122
	.long	1020641118
	.long	2009596359
	.long	552570884
	.long	1004814176
	.long	1978440455
	.long	552327478
	.long	989232995
	.long	1947767579
	.long	552087846
	.long	973897573
	.long	1917570242
	.long	551851930
	.long	958807912
	.long	1887841071
	.long	551619670
	.long	943931242
	.long	1858572808
	.long	551391012
	.long	929300332
	.long	1829758307
	.long	551165899
	.long	914898799
	.long	1801390534
	.long	550944276
	.long	900710257
	.long	1773462562
	.long	550726088
	.long	886751091
	.long	1745967574
	.long	550511284
	.long	873004917
	.long	1718898855
	.long	550299809
	.long	859471735
	.long	1692249799
	.long	550091614
	.long	846135162
	.long	1666013897
	.long	549886646
	.long	833027964
	.long	1640184746
	.long	549684855
	.long	820100990
	.long	1614756038
	.long	549486194
	.long	807387008
	.long	1589721566
	.long	549290612
	.long	794869634
	.long	1565075218
	.long	549098062
	.long	782548868
	.long	1540810976
	.long	548908498
	.long	770424710
	.long	1516922916
	.long	548721872
	.long	758480775
	.long	1493405206
	.long	548538140
	.long	746717065
	.long	1470252104
	.long	548357257
	.long	735149963
	.long	1447457958
	.long	548179177
	.long	723746701
	.long	1425017202
	.long	548003859
	.long	712523663
	.long	1402924358
	.long	547831259
	.long	701480849
	.long	1381174032
	.long	547661334
	.long	690601874
	.long	1359760914
	.long	547494044
	.long	679903124
	.long	1338679775
	.long	547329348
	.long	669351830
	.long	1317925468
	.long	547167205
	.long	658980759
	.long	1297492928
	.long	547007575
	.long	648757145
	.long	1277377165
	.long	546850421
	.long	638697370
	.long	1257573267
	.long	546695703
	.long	628801436
	.long	1238076401
	.long	546543384
	.long	619052958
	.long	1218881805
	.long	546393426
	.long	609451935
	.long	1199984794
	.long	546245793
	.long	600014753
	.long	1181380755
	.long	546100449
	.long	590708642
	.long	1163065144
	.long	545957358
	.long	581549988
	.long	1145033490
	.long	545816486
	.long	572538789
	.long	1127281391
	.long	545677798
	.long	563658662
	.long	1109804513
	.long	545541260
	.long	554925992
	.long	1092598589
	.long	545406838
	.long	546308009
	.long	1075659418
	.long	545274501
	.long	537853867
	.long	2117965729
	.long	284982063
	.long	1058996056
	.long	2085129713
	.long	284725532
	.long	1042579290
	.long	2052802774
	.long	284472978
	.long	1026424669
	.long	2020977016
	.long	284224339
	.long	1010499423
	.long	1989644672
	.long	283979555
	.long	994836322
	.long	1958798090
	.long	283738566
	.long	979418980
	.long	1928429741
	.long	283501313
	.long	964231015
	.long	1898532209
	.long	283267739
	.long	949288809
	.long	1869098195
	.long	283037786
	.long	934559595
	.long	1840120514
	.long	282811398
	.long	920076142
	.long	1811592089
	.long	282588519
	.long	905805680
	.long	1783505957
	.long	282369096
	.long	891764594
	.long	1755855260
	.long	282153075
	.long	877936500
	.long	1728633248
	.long	281940403
	.long	864337783
	.long	1701833273
	.long	281731028
	.long	850935673
	.long	1675448794
	.long	281524900
	.long	837746555
	.long	1649473368
	.long	281321967
	.long	824754045
	.long	1623900654
	.long	281122180
	.long	811974527
	.long	1598724408
	.long	280925490
	.long	799375233
	.long	1573938483
	.long	280731850
	.long	786988931
	.long	1549536829
	.long	280541212
	.long	774782853
	.long	1525513487
	.long	280353530
	.long	762773383
	.long	1501862592
	.long	280168758
	.long	750944137
	.long	1478578371
	.long	279986850
	.long	739311498
	.long	1455655138
	.long	279807762
	.long	727842700
	.long	1433087297
	.long	279631451
	.long	716554126
	.long	1410869338
	.long	279457873
	.long	705445776
	.long	1388995836
	.long	279286986
	.long	694517650
	.long	1367461452
	.long	279118749
	.long	683753363
	.long	1346260927
	.long	278953119
	.long	673152917
	.long	1325389086
	.long	278790058
	.long	662716311
	.long	1304840833
	.long	278629525
	.long	652443544
	.long	1284611151
	.long	278471481
	.long	642318234
	.long	1264695101
	.long	278315886
	.long	632356763
	.long	1245087821
	.long	278162705
	.long	622559133
	.long	1225784523
	.long	278011898
	.long	612908959
	.long	1206780496
	.long	277863429
	.long	603406240
	.long	1188071098
	.long	277717261
	.long	594050978
	.long	1169651763
	.long	277573360
	.long	584843171
	.long	1151517993
	.long	277431690
	.long	575782820
	.long	1133665361
	.long	277292217
	.long	566853542
	.long	1116089509
	.long	277154905
	.long	558055335
	.long	1098786145
	.long	277019723
	.long	549404585
	.long	1081751045
	.long	276886636
	.long	540884906
	.long	2129960099
	.long	16640313
	.long	1064992599
	.long	2096938128
	.long	16382329
	.long	1048477529
	.long	2064428116
	.long	16128345
	.long	1032224604
	.long	2032422124
	.long	15878298
	.long	1016233822
	.long	2000912340
	.long	15632128
	.long	1000472417
	.long	1969891070
	.long	15389774
	.long	984956771
	.long	1939350739
	.long	15151178
	.long	969686886
	.long	1909283893
	.long	14916280
	.long	954662760
	.long	1879683190
	.long	14685025
	.long	939851627
	.long	1850541403
	.long	14457355
	.long	925286253
	.long	1821851418
	.long	14233214
	.long	910933871
	.long	1793606230
	.long	14012549
	.long	896827249
	.long	1765798942
	.long	13795304
	.long	882917236
	.long	1738422767
	.long	13581428
	.long	869220214
	.long	1711471020
	.long	13370867
	.long	855752568
	.long	1684937122
	.long	13163571
	.long	842481530
	.long	1658814593
	.long	12959489
	.long	829423484
	.long	1633097056
	.long	12758571
	.long	816562046
	.long	1607778233
	.long	12560767
	.long	803897216
	.long	1582851942
	.long	12366031
	.long	791445378
	.long	1558312097
	.long	12174313
	.long	779173764
	.long	1534152708
	.long	11985568
	.long	767098758
	.long	1510367874
	.long	11799749
	.long	755203976
	.long	1486951791
	.long	11616811
	.long	743489418
	.size	rows, 6132

	.type	seeds,%object
	.p2align	1, 0x0
seeds:
	.short	32640
	.short	32388
	.short	32140
	.short	31896
	.short	31655
	.short	31418
	.short	31184
	.short	30954
	.short	30728
	.short	30504
	.short	30284
	.short	30067
	.short	29853
	.short	29642
	.short	29434
	.short	29229
	.short	29026
	.short	28827
	.short	28630
	.short	28436
	.short	28244
	.short	28056
	.short	27869
	.short	27685
	.short	27504
	.short	27324
	.short	27148
	.short	26973
	.short	26801
	.short	26631
	.short	26462
	.short	26297
	.short	26133
	.short	25971
	.short	25811
	.short	25653
	.short	25497
	.short	25343
	.short	25191
	.short	25041
	.short	24892
	.short	24745
	.short	24600
	.short	24457
	.short	24315
	.short	24175
	.short	24036
	.short	23899
	.short	23764
	.short	23630
	.short	23498
	.short	23367
	.short	23237
	.short	23109
	.short	22982
	.short	22857
	.short	22733
	.short	22611
	.short	22490
	.short	22370
	.short	22251
	.short	22134
	.short	22017
	.short	21902
	.short	21789
	.short	21676
	.short	21565
	.short	21454
	.short	21345
	.short	21237
	.short	21130
	.short	21024
	.short	20919
	.short	20815
	.short	20713
	.short	20611
	.short	20510
	.short	20410
	.short	20311
	.short	20214
	.short	20117
	.short	20021
	.short	19925
	.short	19831
	.short	19738
	.short	19645
	.short	19554
	.short	19463
	.short	19373
	.short	19284
	.short	19196
	.short	19108
	.short	19022
	.short	18936
	.short	18851
	.short	18766
	.short	18683
	.short	18600
	.short	18518
	.short	18437
	.short	18356
	.short	18276
	.short	18197
	.short	18118
	.short	18040
	.short	17963
	.short	17886
	.short	17810
	.short	17735
	.short	17660
	.short	17586
	.short	17513
	.short	17440
	.short	17368
	.short	17296
	.short	17225
	.short	17155
	.short	17085
	.short	17015
	.short	16947
	.short	16878
	.short	16811
	.short	16744
	.short	16677
	.short	16611
	.short	16546
	.short	16481
	.short	16416
	.size	seeds, 256

	.section	".note.GNU-stack","",%progbits
