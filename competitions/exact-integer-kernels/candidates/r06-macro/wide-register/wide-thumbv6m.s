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
	.globl	wr_exp
	.p2align	2
	.type	wr_exp,%function
	.code	16
	.thumb_func
wr_exp:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #32
	lsls	r2, r0, #1
	lsrs	r3, r2, #25
	cmp	r3, #61
	blo	.LBB0_2
.LBB0_1:
	movs	r0, #0
	add	sp, #32
	pop	{r4, r5, r6, r7, pc}
.LBB0_2:
	mov	r4, r0
	lsrs	r7, r2, #24
	movs	r0, #127
	subs	r6, r0, r7
	lsrs	r1, r4, #31
	subs	r5, r6, r1
	lsls	r0, r0, #23
	cmp	r5, #24
	bls	.LBB0_4
	add	sp, #32
	pop	{r4, r5, r6, r7, pc}
.LBB0_4:
	str	r6, [sp, #24]
	str	r5, [sp, #28]
	str	r1, [sp, #20]
	asrs	r1, r4, #31
	str	r1, [sp, #16]
	ldr	r5, .LCPI0_0
	mov	r1, r4
	ands	r1, r5
	adds	r5, r1, r5
	adds	r6, r5, #1
	cmp	r3, #56
	bhi	.LBB0_10
	subs	r7, #102
	movs	r2, #1
	mov	r1, r2
	lsls	r1, r7
	adds	r3, r5, r1
	subs	r1, r6, r1
	cmp	r4, #0
	bge	.LBB0_7
	mov	r3, r5
.LBB0_7:
	bge	.LBB0_9
	mov	r6, r1
.LBB0_9:
	ldr	r4, [sp, #28]
	subs	r1, r4, #1
	lsls	r2, r1
	adds	r1, r6, r2
	lsrs	r1, r4
	adds	r2, r3, r2
	b	.LBB0_20
.LBB0_10:
	movs	r1, #135
	subs	r1, r1, r7
	str	r6, [sp, #12]
	lsrs	r5, r6, #8
	str	r5, [sp, #8]
	muls	r5, r5, r5
	mov	r3, r5
	lsrs	r3, r1
	movs	r6, #31
	lsrs	r5, r5, #16
	lsrs	r1, r2, #27
	cmp	r1, #14
	str	r5, [sp, #4]
	str	r6, [sp]
	bhi	.LBB0_13
	ldr	r6, [sp, #24]
	ldr	r5, .LCPI0_1
	cmp	r7, #114
	bls	.LBB0_14
.LBB0_12:
	lsls	r1, r6, #1
	adds	r1, r1, #7
	ldr	r2, [sp]
	ands	r1, r2
	ldr	r2, [sp, #8]
	mov	r7, r5
	ldr	r5, [sp, #4]
	muls	r2, r5, r2
	lsrs	r2, r1
	muls	r7, r2, r7
	lsrs	r1, r7, #15
	ldr	r5, [sp, #12]
	adds	r5, r5, r1
	b	.LBB0_15
.LBB0_13:
	movs	r1, #3
	ldr	r2, [sp, #24]
	muls	r1, r2, r1
	adds	r1, #8
	ands	r1, r6
	mov	r6, r2
	mov	r2, r5
	muls	r2, r5, r2
	lsrs	r2, r1
	ldr	r5, .LCPI0_1
	muls	r2, r5, r2
	lsrs	r1, r2, #15
	adds	r3, r3, r1
	cmp	r7, #114
	bhi	.LBB0_12
.LBB0_14:
	ldr	r5, [sp, #12]
.LBB0_15:
	subs	r1, r5, r3
	movs	r2, #1
	mov	r6, r5
	lsls	r7, r2, #9
	ldr	r5, [sp, #24]
	lsrs	r7, r5
	subs	r5, r1, r7
	subs	r5, r5, #4
	str	r5, [sp, #24]
	adds	r1, r1, #3
	adds	r5, r6, r3
	adds	r3, r7, r5
	adds	r3, r3, #7
	cmp	r4, #0
	bge	.LBB0_17
	mov	r3, r1
.LBB0_17:
	bge	.LBB0_19
	ldr	r5, [sp, #24]
.LBB0_19:
	ldr	r4, [sp, #28]
	subs	r1, r4, #1
	lsls	r2, r1
	adds	r1, r5, r2
	lsrs	r1, r4
	adds	r2, r2, r3
	subs	r2, r2, #1
.LBB0_20:
	lsrs	r2, r4
	cmp	r1, r2
	bne	.LBB0_1
	ldr	r2, [sp, #16]
	eors	r1, r2
	ldr	r2, [sp, #20]
	orrs	r2, r0
	adds	r0, r2, r1
	add	sp, #32
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI0_0:
	.long	8388607
.LCPI0_1:
	.long	10923
.Lfunc_end0:
	.size	wr_exp, .Lfunc_end0-wr_exp
	.cantunwind
	.fnend

	.globl	wr_sigmoid
	.p2align	2
	.type	wr_sigmoid,%function
	.code	16
	.thumb_func
wr_sigmoid:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #8
	mov	r1, r0
	lsls	r6, r0, #1
	lsrs	r0, r6, #25
	cmp	r0, #61
	blo	.LBB1_2
.LBB1_1:
	movs	r0, #0
	add	sp, #8
	pop	{r4, r5, r6, r7, pc}
.LBB1_2:
	lsrs	r2, r1, #31
	lsrs	r7, r6, #24
	adds	r5, r7, r2
	movs	r0, #63
	lsls	r0, r0, #24
	cmp	r5, #104
	bhs	.LBB1_4
	add	sp, #8
	pop	{r4, r5, r6, r7, pc}
.LBB1_4:
	movs	r3, #128
	subs	r3, r3, r5
	str	r3, [sp, #4]
	asrs	r4, r1, #31
	ldr	r3, .LCPI1_0
	ands	r1, r3
	adds	r1, r1, r3
	adds	r1, r1, #1
	lsrs	r3, r6, #26
	cmp	r3, #28
	bhi	.LBB1_6
	orrs	r2, r0
	movs	r0, #127
	subs	r0, r0, r5
	movs	r3, #0
	mvns	r3, r3
	lsls	r3, r0
	mvns	r0, r3
	adds	r0, r1, r0
	ldr	r1, [sp, #4]
	lsrs	r0, r1
	eors	r0, r4
	adds	r0, r2, r0
	add	sp, #8
	pop	{r4, r5, r6, r7, pc}
.LBB1_6:
	str	r4, [sp]
	lsls	r3, r7, #1
	movs	r6, #6
	subs	r3, r6, r3
	movs	r6, #30
	ands	r6, r3
	lsrs	r3, r1, #8
	mov	r7, r3
	muls	r7, r3, r7
	lsrs	r7, r7, #16
	muls	r7, r3, r7
	lsrs	r7, r6
	ldr	r3, .LCPI1_1
	muls	r3, r7, r3
	lsrs	r3, r3, #15
	subs	r1, r1, r3
	movs	r3, #127
	subs	r3, r3, r5
	movs	r5, #1
	lsls	r5, r3
	adds	r3, r1, r5
	subs	r1, r3, #2
	ldr	r4, [sp, #4]
	lsrs	r1, r4
	lsrs	r3, r4
	cmp	r1, r3
	bne	.LBB1_1
	ldr	r3, [sp]
	eors	r1, r3
	orrs	r2, r0
	adds	r0, r2, r1
	add	sp, #8
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI1_0:
	.long	8388607
.LCPI1_1:
	.long	10923
.Lfunc_end1:
	.size	wr_sigmoid, .Lfunc_end1-wr_sigmoid
	.cantunwind
	.fnend

	.globl	wr_tanh
	.p2align	2
	.type	wr_tanh,%function
	.code	16
	.thumb_func
wr_tanh:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #8
	lsls	r1, r0, #1
	lsrs	r2, r1, #25
	cmp	r2, #61
	blo	.LBB2_2
	movs	r0, #0
	add	sp, #8
	pop	{r4, r5, r6, r7, pc}
.LBB2_2:
	lsrs	r2, r1, #24
	cmp	r2, #115
	bhs	.LBB2_4
	add	sp, #8
	pop	{r4, r5, r6, r7, pc}
.LBB2_4:
	lsls	r1, r0, #9
	str	r1, [sp, #4]
	lsrs	r3, r1, #17
	ldr	r4, .LCPI2_0
	adds	r3, r3, r4
	adds	r4, r3, #1
	mov	r3, r4
	muls	r3, r4, r3
	lsrs	r1, r3, #16
	mov	r6, r4
	str	r1, [sp]
	muls	r6, r1, r6
	movs	r7, #127
	subs	r2, r7, r2
	lsls	r3, r2, #1
	adds	r1, r3, #1
	lsrs	r6, r1
	lsrs	r1, r6, #7
	ldr	r5, .LCPI2_1
	muls	r1, r5, r1
	ands	r6, r7
	muls	r6, r5, r6
	lsrs	r6, r6, #7
	adds	r1, r6, r1
	lsrs	r6, r1, #13
	lsls	r1, r2, #2
	subs	r7, r1, #2
	movs	r2, #0
	cmp	r7, #32
	blo	.LBB2_6
	mov	r4, r2
	b	.LBB2_7
.LBB2_6:
	ldr	r1, [sp]
	muls	r1, r1, r1
	lsrs	r1, r1, #16
	muls	r4, r1, r4
	movs	r1, #30
	ands	r7, r1
	lsrs	r4, r7
	ldr	r1, .LCPI2_2
	muls	r1, r4, r1
	lsrs	r4, r1, #15
.LBB2_7:
	subs	r1, r4, r6
	ldr	r4, [sp, #4]
	lsrs	r4, r4, #4
	adds	r4, r1, r4
	subs	r3, #12
	movs	r1, #11
	lsrs	r1, r3
	subs	r1, r4, r1
	subs	r1, r1, #3
	lsrs	r3, r1, #31
	lsls	r1, r3
	ldr	r3, .LCPI2_3
	adds	r1, r1, r3
	lsrs	r1, r1, #5
	adds	r4, r4, #2
	lsrs	r5, r4, #31
	lsls	r4, r5
	adds	r3, r4, r3
	lsrs	r3, r3, #5
	cmp	r1, r3
	beq	.LBB2_9
	mov	r0, r2
	add	sp, #8
	pop	{r4, r5, r6, r7, pc}
.LBB2_9:
	ldr	r2, .LCPI2_4
	ands	r0, r2
	adds	r0, r0, r1
	movs	r1, #63
	lsls	r1, r1, #26
	adds	r0, r0, r1
	add	sp, #8
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI2_0:
	.long	32767
.LCPI2_1:
	.long	349526
.LCPI2_2:
	.long	2185
.LCPI2_3:
	.long	2147483664
.LCPI2_4:
	.long	4286578688
.Lfunc_end2:
	.size	wr_tanh, .Lfunc_end2-wr_tanh
	.cantunwind
	.fnend

	.section	".note.GNU-stack","",%progbits
