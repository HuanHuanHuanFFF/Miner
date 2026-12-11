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
	.globl	mb_sigmoid
	.p2align	2
	.type	mb_sigmoid,%function
	.code	16
	.thumb_func
mb_sigmoid:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #28
	lsrs	r1, r0, #23
	uxtb	r3, r1
	mov	r1, r3
	subs	r1, #125
	cmp	r1, #4
	bls	.LBB0_1
	b	.LBB0_25
.LBB0_1:
	ldr	r1, .LCPI0_0
	mov	r2, r0
	ands	r2, r1
	adds	r1, r2, r1
	adds	r1, r1, #1
	subs	r3, #122
	lsls	r1, r3
	ldr	r2, .LCPI0_1
	cmp	r1, r2
	str	r0, [sp, #20]
	bhi	.LBB0_3
	movs	r0, #0
	b	.LBB0_4
.LBB0_3:
	movs	r0, #1
.LBB0_4:
	lsls	r3, r0, #3
	adds	r2, r3, #4
	lsls	r4, r2, #2
	ldr	r0, .LCPI0_2
	ldr	r4, [r0, r4]
	cmp	r4, r1
	blo	.LBB0_6
	mov	r2, r3
.LBB0_6:
	adds	r3, r2, #2
	lsls	r4, r3, #2
	ldr	r4, [r0, r4]
	cmp	r4, r1
	blo	.LBB0_8
	mov	r3, r2
.LBB0_8:
	adds	r4, r3, #1
	lsls	r2, r4, #2
	ldr	r0, [r0, r2]
	cmp	r0, r1
	blo	.LBB0_10
	mov	r4, r3
.LBB0_10:
	str	r4, [sp, #24]
	lsls	r0, r4, #2
	ldr	r2, .LCPI0_3
	ldr	r0, [r2, r0]
	lsls	r1, r1, #3
	subs	r1, r1, r0
	str	r1, [sp, #12]
	asrs	r0, r1, #31
	eors	r1, r0
	subs	r0, r1, r0
	str	r0, [sp, #8]
	uxth	r4, r0
	lsrs	r6, r0, #16
	mov	r2, r4
	muls	r2, r6, r2
	mov	r3, r4
	muls	r3, r4, r3
	lsrs	r3, r3, #16
	adds	r3, r3, r2
	uxth	r5, r3
	adds	r2, r5, r2
	lsrs	r2, r2, #16
	lsrs	r3, r3, #16
	mov	r5, r6
	muls	r5, r6, r5
	adds	r3, r3, r5
	adds	r0, r3, r2
	lsrs	r5, r0, #15
	mov	r1, r4
	muls	r1, r5, r1
	str	r0, [sp, #16]
	lsls	r2, r0, #1
	ldr	r0, .LCPI0_4
	adds	r7, r0, #2
	mov	r3, r2
	ands	r3, r7
	muls	r4, r3, r4
	lsrs	r4, r4, #16
	adds	r1, r4, r1
	lsrs	r4, r1, #16
	mov	r0, r6
	muls	r0, r5, r0
	adds	r0, r4, r0
	ands	r1, r7
	muls	r6, r3, r6
	adds	r1, r1, r6
	lsrs	r1, r1, #16
	adds	r0, r0, r1
	movs	r1, #5
	muls	r1, r0, r1
	lsrs	r1, r1, #8
	ldr	r6, [sp, #8]
	lsrs	r4, r6, #8
	movs	r0, #105
	muls	r4, r0, r4
	uxtb	r6, r6
	muls	r6, r0, r6
	lsrs	r6, r6, #8
	adds	r4, r6, r4
	adds	r1, r4, r1
	ldr	r4, [sp, #12]
	cmp	r4, #0
	bpl	.LBB0_12
	rsbs	r1, r1, #0
.LBB0_12:
	mov	r4, r5
	muls	r4, r3, r4
	muls	r3, r3, r3
	lsrs	r3, r3, #16
	adds	r3, r3, r4
	ands	r7, r3
	adds	r4, r7, r4
	lsrs	r4, r4, #16
	lsrs	r3, r3, #16
	muls	r5, r5, r5
	adds	r3, r3, r5
	adds	r3, r3, r4
	lsrs	r3, r3, #10
	ldr	r4, [sp, #16]
	lsrs	r4, r4, #8
	movs	r5, #45
	muls	r4, r5, r4
	movs	r6, #255
	lsls	r6, r6, #1
	ands	r2, r6
	muls	r2, r5, r2
	lsrs	r2, r2, #9
	adds	r2, r4, r2
	adds	r2, r2, r3
	lsls	r0, r0, #24
	adds	r0, r2, r0
	adds	r5, r1, r0
	subs	r4, r0, r1
	mov	r0, r4
	ldr	r1, [sp, #24]
	lsrs	r0, r1
	adds	r3, r0, r5
	movs	r0, #127
	subs	r2, r0, r1
	ldr	r1, [sp, #20]
	cmp	r1, #0
	bmi	.LBB0_14
	mov	r4, r5
.LBB0_14:
	bmi	.LBB0_16
	mov	r2, r0
.LBB0_16:
	cmp	r4, r3
	bhs	.LBB0_21
	lsls	r0, r4, #1
	cmp	r4, #0
	bmi	.LBB0_20
	cmp	r0, r3
	bhs	.LBB0_20
	subs	r2, r2, #2
	lsls	r4, r4, #2
	cmp	r0, #0
	bpl	.LBB0_16
	b	.LBB0_21
.LBB0_20:
	subs	r2, r2, #1
	mov	r4, r0
.LBB0_21:
	mvns	r0, r3
	lsrs	r1, r0, #31
	str	r1, [sp, #12]
	mov	r0, r3
	lsls	r0, r1
	lsrs	r6, r0, #16
	lsrs	r1, r0, #23
	lsls	r1, r1, #2
	ldr	r5, .LCPI0_5
	adds	r1, r1, r5
	ldr	r5, .LCPI0_6
	ldr	r5, [r1, r5]
	uxth	r7, r5
	str	r7, [sp, #4]
	mov	r1, r6
	str	r6, [sp, #16]
	muls	r6, r7, r6
	uxth	r0, r0
	str	r0, [sp, #24]
	muls	r0, r7, r0
	lsrs	r0, r0, #16
	adds	r6, r0, r6
	lsrs	r7, r6, #16
	lsrs	r0, r5, #16
	mov	r5, r1
	muls	r5, r0, r5
	adds	r5, r5, r7
	uxth	r6, r6
	ldr	r7, [sp, #24]
	muls	r7, r0, r7
	adds	r6, r6, r7
	lsrs	r6, r6, #16
	adds	r6, r5, r6
	movs	r5, #1
	lsls	r1, r5, #31
	str	r1, [sp, #8]
	subs	r6, r1, r6
	uxth	r7, r6
	mov	r1, r0
	muls	r1, r7, r1
	ldr	r5, [sp, #4]
	muls	r7, r5, r7
	lsrs	r7, r7, #16
	adds	r1, r7, r1
	lsrs	r7, r1, #16
	lsrs	r6, r6, #16
	muls	r0, r6, r0
	adds	r0, r7, r0
	uxth	r1, r1
	muls	r5, r6, r5
	adds	r1, r1, r5
	lsrs	r1, r1, #16
	adds	r0, r0, r1
	lsls	r1, r0, #2
	lsrs	r0, r1, #16
	ldr	r5, .LCPI0_4
	ands	r1, r5
	ldr	r6, [sp, #16]
	muls	r6, r1, r6
	ldr	r7, [sp, #24]
	muls	r7, r1, r7
	lsrs	r7, r7, #16
	adds	r6, r7, r6
	str	r6, [sp]
	lsrs	r7, r6, #16
	str	r7, [sp, #4]
	ldr	r7, [sp, #16]
	muls	r7, r0, r7
	ldr	r6, [sp, #4]
	adds	r7, r7, r6
	str	r7, [sp, #16]
	ldr	r6, [sp]
	uxth	r6, r6
	ldr	r7, [sp, #24]
	muls	r7, r0, r7
	adds	r6, r6, r7
	lsrs	r6, r6, #16
	ldr	r7, [sp, #16]
	adds	r6, r7, r6
	ldr	r7, [sp, #8]
	subs	r6, r7, r6
	str	r6, [sp, #24]
	uxth	r6, r6
	mov	r7, r0
	muls	r7, r6, r7
	muls	r6, r1, r6
	lsrs	r6, r6, #16
	adds	r6, r6, r7
	lsrs	r7, r6, #16
	str	r7, [sp, #16]
	ldr	r7, [sp, #24]
	lsrs	r7, r7, #16
	str	r7, [sp, #24]
	muls	r0, r7, r0
	ldr	r7, [sp, #16]
	adds	r0, r7, r0
	ands	r6, r5
	ldr	r7, [sp, #24]
	muls	r1, r7, r1
	adds	r1, r6, r1
	lsrs	r1, r1, #16
	adds	r0, r0, r1
	lsls	r0, r0, #2
	ands	r5, r0
	subs	r1, r4, r3
	ldr	r3, [sp, #12]
	lsls	r1, r3
	lsrs	r3, r1, #16
	mov	r4, r3
	muls	r4, r5, r4
	uxth	r1, r1
	muls	r5, r1, r5
	lsrs	r5, r5, #16
	adds	r4, r5, r4
	lsrs	r5, r4, #16
	lsrs	r0, r0, #16
	muls	r3, r0, r3
	adds	r3, r5, r3
	uxth	r4, r4
	muls	r1, r0, r1
	adds	r0, r4, r1
	lsrs	r0, r0, #16
	adds	r4, r3, r0
	ldr	r1, .LCPI0_7
	adds	r3, r4, r1
	subs	r3, #24
	cmp	r3, r1
	bhs	.LBB0_23
	ldr	r0, [sp, #20]
	add	sp, #28
	pop	{r4, r5, r6, r7, pc}
.LBB0_23:
	mov	r1, r4
	adds	r1, #40
	movs	r3, #127
	ands	r3, r1
	cmp	r3, #81
	ldr	r0, [sp, #20]
	bhs	.LBB0_25
	ldr	r1, .LCPI0_8
	adds	r0, r4, r1
	lsrs	r0, r0, #7
	lsls	r1, r2, #23
	adds	r0, r1, r0
	ldr	r1, .LCPI0_9
	adds	r0, r0, r1
.LBB0_25:
	add	sp, #28
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI0_0:
	.long	8388607
.LCPI0_1:
	.long	1395489596
.LCPI0_2:
	.long	mb_cut
.LCPI0_3:
	.long	mb_log
.LCPI0_4:
	.long	65532
.LCPI0_5:
	.long	mb_recip
.LCPI0_6:
	.long	4294966272
.LCPI0_7:
	.long	3221225520
.LCPI0_8:
	.long	1073741888
.LCPI0_9:
	.long	4286578688
.Lfunc_end0:
	.size	mb_sigmoid, .Lfunc_end0-mb_sigmoid
	.cantunwind
	.fnend

	.globl	mb_tanh
	.p2align	2
	.type	mb_tanh,%function
	.code	16
	.thumb_func
mb_tanh:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #20
	lsrs	r1, r0, #23
	uxtb	r3, r1
	mov	r1, r3
	subs	r1, #125
	cmp	r1, #4
	bls	.LBB1_1
	b	.LBB1_23
.LBB1_1:
	ldr	r1, .LCPI1_0
	str	r0, [sp, #8]
	mov	r2, r0
	ands	r2, r1
	adds	r1, r2, r1
	adds	r1, r1, #1
	subs	r3, #121
	lsls	r1, r3
	ldr	r0, .LCPI1_1
	cmp	r1, r0
	bhi	.LBB1_3
	movs	r0, #0
	b	.LBB1_4
.LBB1_3:
	movs	r0, #1
.LBB1_4:
	lsls	r3, r0, #4
	mov	r2, r3
	adds	r2, #8
	lsls	r4, r2, #2
	ldr	r0, .LCPI1_2
	ldr	r4, [r0, r4]
	cmp	r4, r1
	blo	.LBB1_6
	mov	r2, r3
.LBB1_6:
	adds	r3, r2, #4
	lsls	r4, r3, #2
	ldr	r4, [r0, r4]
	cmp	r4, r1
	blo	.LBB1_8
	mov	r3, r2
.LBB1_8:
	adds	r2, r3, #2
	lsls	r4, r2, #2
	ldr	r4, [r0, r4]
	cmp	r4, r1
	blo	.LBB1_10
	mov	r2, r3
.LBB1_10:
	adds	r4, r2, #1
	lsls	r3, r4, #2
	ldr	r0, [r0, r3]
	cmp	r0, r1
	blo	.LBB1_12
	mov	r4, r2
.LBB1_12:
	str	r4, [sp, #16]
	lsls	r0, r4, #2
	ldr	r2, .LCPI1_3
	ldr	r0, [r2, r0]
	lsls	r1, r1, #3
	subs	r1, r1, r0
	str	r1, [sp, #4]
	asrs	r0, r1, #31
	eors	r1, r0
	subs	r0, r1, r0
	str	r0, [sp]
	uxth	r4, r0
	lsrs	r6, r0, #16
	mov	r0, r4
	muls	r0, r6, r0
	mov	r1, r4
	muls	r1, r4, r1
	lsrs	r1, r1, #16
	adds	r1, r1, r0
	uxth	r3, r1
	adds	r0, r3, r0
	lsrs	r0, r0, #16
	lsrs	r1, r1, #16
	mov	r3, r6
	muls	r3, r6, r3
	adds	r1, r1, r3
	adds	r0, r1, r0
	lsrs	r5, r0, #15
	mov	r1, r4
	muls	r1, r5, r1
	str	r0, [sp, #12]
	lsls	r7, r0, #1
	ldr	r0, .LCPI1_4
	adds	r0, r0, #2
	mov	r3, r7
	ands	r3, r0
	muls	r4, r3, r4
	lsrs	r4, r4, #16
	adds	r1, r4, r1
	lsrs	r4, r1, #16
	mov	r2, r6
	muls	r2, r5, r2
	adds	r2, r4, r2
	ands	r1, r0
	muls	r6, r3, r6
	adds	r1, r1, r6
	lsrs	r1, r1, #16
	adds	r1, r2, r1
	movs	r2, #5
	muls	r2, r1, r2
	lsrs	r1, r2, #8
	ldr	r6, [sp]
	lsrs	r4, r6, #8
	movs	r2, #105
	muls	r4, r2, r4
	uxtb	r6, r6
	muls	r6, r2, r6
	lsrs	r6, r6, #8
	adds	r4, r6, r4
	adds	r1, r4, r1
	ldr	r4, [sp, #4]
	cmp	r4, #0
	bpl	.LBB1_14
	rsbs	r1, r1, #0
.LBB1_14:
	mov	r4, r5
	muls	r4, r3, r4
	muls	r3, r3, r3
	lsrs	r3, r3, #16
	adds	r3, r3, r4
	ands	r0, r3
	adds	r0, r0, r4
	lsrs	r0, r0, #16
	lsrs	r3, r3, #16
	muls	r5, r5, r5
	adds	r3, r3, r5
	adds	r0, r3, r0
	lsrs	r0, r0, #10
	ldr	r3, [sp, #12]
	lsrs	r3, r3, #8
	movs	r4, #45
	muls	r3, r4, r3
	movs	r5, #255
	lsls	r5, r5, #1
	ands	r7, r5
	muls	r7, r4, r7
	lsrs	r4, r7, #9
	adds	r3, r3, r4
	adds	r0, r3, r0
	lsls	r2, r2, #24
	adds	r0, r0, r2
	adds	r2, r1, r0
	subs	r0, r0, r1
	ldr	r1, [sp, #16]
	lsrs	r0, r1
	subs	r4, r2, r0
	adds	r3, r0, r2
	movs	r2, #127
.LBB1_15:
	cmp	r4, r3
	bhs	.LBB1_20
	lsls	r0, r4, #1
	cmp	r4, #0
	bmi	.LBB1_19
	cmp	r0, r3
	bhs	.LBB1_19
	subs	r2, r2, #2
	lsls	r4, r4, #2
	cmp	r0, #0
	bpl	.LBB1_15
	b	.LBB1_20
.LBB1_19:
	subs	r2, r2, #1
	mov	r4, r0
.LBB1_20:
	mvns	r0, r3
	lsrs	r1, r0, #31
	str	r1, [sp, #4]
	mov	r0, r3
	lsls	r0, r1
	lsrs	r7, r0, #16
	lsrs	r1, r0, #23
	lsls	r1, r1, #2
	ldr	r5, .LCPI1_5
	adds	r1, r1, r5
	ldr	r5, .LCPI1_6
	ldr	r6, [r1, r5]
	uxth	r1, r6
	mov	r5, r7
	str	r7, [sp]
	muls	r7, r1, r7
	uxth	r0, r0
	str	r0, [sp, #16]
	muls	r0, r1, r0
	lsrs	r0, r0, #16
	adds	r7, r0, r7
	lsrs	r0, r7, #16
	str	r0, [sp, #12]
	lsrs	r0, r6, #16
	mov	r6, r5
	muls	r6, r0, r6
	ldr	r5, [sp, #12]
	adds	r6, r6, r5
	uxth	r7, r7
	ldr	r5, [sp, #16]
	muls	r5, r0, r5
	adds	r5, r7, r5
	lsrs	r5, r5, #16
	adds	r5, r6, r5
	movs	r6, #1
	lsls	r6, r6, #31
	str	r6, [sp, #12]
	subs	r5, r6, r5
	uxth	r7, r5
	mov	r6, r0
	muls	r6, r7, r6
	muls	r7, r1, r7
	lsrs	r7, r7, #16
	adds	r6, r7, r6
	lsrs	r7, r6, #16
	lsrs	r5, r5, #16
	muls	r0, r5, r0
	adds	r0, r7, r0
	uxth	r6, r6
	muls	r1, r5, r1
	adds	r1, r6, r1
	lsrs	r1, r1, #16
	adds	r0, r0, r1
	lsls	r1, r0, #2
	lsrs	r0, r1, #16
	ldr	r5, .LCPI1_4
	ands	r1, r5
	ldr	r7, [sp]
	mov	r5, r7
	muls	r5, r1, r5
	ldr	r6, [sp, #16]
	muls	r6, r1, r6
	lsrs	r6, r6, #16
	adds	r5, r6, r5
	lsrs	r6, r5, #16
	muls	r7, r0, r7
	adds	r6, r7, r6
	uxth	r5, r5
	ldr	r7, [sp, #16]
	muls	r7, r0, r7
	adds	r5, r5, r7
	lsrs	r5, r5, #16
	adds	r5, r6, r5
	ldr	r6, [sp, #12]
	subs	r5, r6, r5
	uxth	r6, r5
	mov	r7, r0
	muls	r7, r6, r7
	muls	r6, r1, r6
	lsrs	r6, r6, #16
	adds	r6, r6, r7
	lsrs	r7, r6, #16
	lsrs	r5, r5, #16
	muls	r0, r5, r0
	adds	r0, r7, r0
	ldr	r7, .LCPI1_4
	ands	r6, r7
	muls	r1, r5, r1
	adds	r1, r6, r1
	lsrs	r1, r1, #16
	adds	r0, r0, r1
	lsls	r0, r0, #2
	ands	r7, r0
	subs	r1, r4, r3
	ldr	r3, [sp, #4]
	lsls	r1, r3
	lsrs	r3, r1, #16
	mov	r4, r3
	muls	r4, r7, r4
	uxth	r1, r1
	muls	r7, r1, r7
	lsrs	r5, r7, #16
	adds	r4, r5, r4
	lsrs	r5, r4, #16
	lsrs	r0, r0, #16
	muls	r3, r0, r3
	adds	r3, r5, r3
	uxth	r4, r4
	muls	r1, r0, r1
	adds	r0, r4, r1
	lsrs	r0, r0, #16
	adds	r0, r3, r0
	ldr	r1, .LCPI1_7
	adds	r3, r0, r1
	subs	r3, #40
	cmp	r3, r1
	blo	.LBB1_22
	mov	r1, r0
	adds	r1, #24
	movs	r3, #127
	ands	r3, r1
	cmp	r3, #49
	blo	.LBB1_24
.LBB1_22:
	ldr	r0, [sp, #8]
.LBB1_23:
	add	sp, #20
	pop	{r4, r5, r6, r7, pc}
.LBB1_24:
	ldr	r3, [sp, #8]
	ldr	r1, [sp, #12]
	ands	r3, r1
	ldr	r1, .LCPI1_8
	adds	r0, r0, r1
	lsrs	r0, r0, #7
	lsls	r1, r2, #23
	adds	r0, r1, r0
	ldr	r1, .LCPI1_9
	adds	r0, r0, r1
	orrs	r0, r3
	add	sp, #20
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI1_0:
	.long	8388607
.LCPI1_1:
	.long	2884011832
.LCPI1_2:
	.long	mb_cut
.LCPI1_3:
	.long	mb_log
.LCPI1_4:
	.long	65532
.LCPI1_5:
	.long	mb_recip
.LCPI1_6:
	.long	4294966272
.LCPI1_7:
	.long	3221225552
.LCPI1_8:
	.long	1073741888
.LCPI1_9:
	.long	4286578688
.Lfunc_end1:
	.size	mb_tanh, .Lfunc_end1-mb_tanh
	.cantunwind
	.fnend

	.globl	mb_exp
	.p2align	2
	.type	mb_exp,%function
	.code	16
	.thumb_func
mb_exp:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #28
	lsrs	r1, r0, #23
	uxtb	r3, r1
	mov	r1, r3
	subs	r1, #125
	cmp	r1, #4
	bls	.LBB2_1
	b	.LBB2_28
.LBB2_1:
	ldr	r1, .LCPI2_0
	mov	r2, r0
	ands	r2, r1
	adds	r1, r2, r1
	adds	r1, r1, #1
	subs	r3, #122
	lsls	r1, r3
	ldr	r2, .LCPI2_1
	cmp	r1, r2
	str	r0, [sp, #20]
	bhi	.LBB2_3
	movs	r0, #0
	b	.LBB2_4
.LBB2_3:
	movs	r0, #1
.LBB2_4:
	lsls	r3, r0, #3
	adds	r2, r3, #4
	lsls	r4, r2, #2
	ldr	r0, .LCPI2_2
	ldr	r4, [r0, r4]
	cmp	r4, r1
	blo	.LBB2_6
	mov	r2, r3
.LBB2_6:
	adds	r3, r2, #2
	lsls	r4, r3, #2
	ldr	r4, [r0, r4]
	cmp	r4, r1
	blo	.LBB2_8
	mov	r3, r2
.LBB2_8:
	adds	r4, r3, #1
	lsls	r2, r4, #2
	ldr	r0, [r0, r2]
	cmp	r0, r1
	blo	.LBB2_10
	mov	r4, r3
.LBB2_10:
	str	r4, [sp, #24]
	lsls	r0, r4, #2
	ldr	r2, .LCPI2_3
	ldr	r0, [r2, r0]
	lsls	r1, r1, #3
	subs	r1, r1, r0
	str	r1, [sp, #12]
	asrs	r0, r1, #31
	eors	r1, r0
	subs	r0, r1, r0
	str	r0, [sp, #8]
	uxth	r3, r0
	lsrs	r5, r0, #16
	mov	r1, r3
	muls	r1, r5, r1
	mov	r2, r3
	muls	r2, r3, r2
	lsrs	r2, r2, #16
	adds	r2, r2, r1
	uxth	r4, r2
	adds	r1, r4, r1
	lsrs	r1, r1, #16
	lsrs	r2, r2, #16
	mov	r4, r5
	muls	r4, r5, r4
	adds	r2, r2, r4
	adds	r0, r2, r1
	lsrs	r4, r0, #15
	mov	r1, r3
	muls	r1, r4, r1
	str	r0, [sp, #16]
	lsls	r6, r0, #1
	ldr	r0, .LCPI2_4
	adds	r7, r0, #2
	mov	r2, r6
	ands	r2, r7
	muls	r3, r2, r3
	lsrs	r3, r3, #16
	adds	r1, r3, r1
	lsrs	r3, r1, #16
	mov	r0, r5
	muls	r0, r4, r0
	adds	r0, r3, r0
	ands	r1, r7
	muls	r5, r2, r5
	adds	r1, r1, r5
	lsrs	r1, r1, #16
	adds	r0, r0, r1
	movs	r1, #5
	muls	r1, r0, r1
	lsrs	r1, r1, #8
	ldr	r5, [sp, #8]
	lsrs	r3, r5, #8
	movs	r0, #105
	muls	r3, r0, r3
	uxtb	r5, r5
	muls	r5, r0, r5
	lsrs	r5, r5, #8
	adds	r3, r5, r3
	adds	r5, r3, r1
	ldr	r1, [sp, #12]
	cmp	r1, #0
	bpl	.LBB2_12
	rsbs	r5, r5, #0
.LBB2_12:
	mov	r1, r4
	muls	r1, r2, r1
	muls	r2, r2, r2
	lsrs	r2, r2, #16
	adds	r2, r2, r1
	ands	r7, r2
	adds	r1, r7, r1
	lsrs	r1, r1, #16
	lsrs	r2, r2, #16
	muls	r4, r4, r4
	adds	r2, r2, r4
	adds	r1, r2, r1
	lsrs	r1, r1, #10
	ldr	r2, [sp, #16]
	lsrs	r2, r2, #8
	movs	r3, #45
	muls	r2, r3, r2
	movs	r4, #255
	lsls	r4, r4, #1
	ands	r6, r4
	muls	r6, r3, r6
	lsrs	r3, r6, #9
	adds	r2, r2, r3
	adds	r1, r2, r1
	lsls	r0, r0, #24
	adds	r1, r1, r0
	adds	r0, r5, r1
	subs	r3, r1, r5
	ldr	r5, [sp, #24]
	rsbs	r2, r5, #0
	ldr	r1, [sp, #20]
	cmp	r1, #0
	mov	r4, r0
	bpl	.LBB2_21
	bpl	.LBB2_22
.LBB2_14:
	bmi	.LBB2_16
.LBB2_15:
	mov	r2, r5
.LBB2_16:
	adds	r2, #127
.LBB2_17:
	cmp	r3, r4
	bhs	.LBB2_24
	lsls	r0, r3, #1
	cmp	r3, #0
	bmi	.LBB2_23
	cmp	r0, r4
	bhs	.LBB2_23
	subs	r2, r2, #2
	lsls	r3, r3, #2
	cmp	r0, #0
	bpl	.LBB2_17
	b	.LBB2_24
.LBB2_21:
	mov	r4, r3
	bmi	.LBB2_14
.LBB2_22:
	mov	r3, r0
	bpl	.LBB2_15
	b	.LBB2_16
.LBB2_23:
	subs	r2, r2, #1
	mov	r3, r0
.LBB2_24:
	mvns	r0, r4
	lsrs	r1, r0, #31
	str	r1, [sp, #12]
	mov	r0, r4
	lsls	r0, r1
	lsrs	r6, r0, #16
	lsrs	r1, r0, #23
	lsls	r1, r1, #2
	ldr	r5, .LCPI2_5
	adds	r1, r1, r5
	ldr	r5, .LCPI2_6
	ldr	r5, [r1, r5]
	uxth	r7, r5
	str	r7, [sp, #4]
	mov	r1, r6
	str	r6, [sp, #16]
	muls	r6, r7, r6
	uxth	r0, r0
	str	r0, [sp, #24]
	muls	r0, r7, r0
	lsrs	r0, r0, #16
	adds	r6, r0, r6
	lsrs	r7, r6, #16
	lsrs	r0, r5, #16
	mov	r5, r1
	muls	r5, r0, r5
	adds	r5, r5, r7
	uxth	r6, r6
	ldr	r7, [sp, #24]
	muls	r7, r0, r7
	adds	r6, r6, r7
	lsrs	r6, r6, #16
	adds	r6, r5, r6
	movs	r5, #1
	lsls	r1, r5, #31
	str	r1, [sp, #8]
	subs	r6, r1, r6
	uxth	r7, r6
	mov	r1, r0
	muls	r1, r7, r1
	ldr	r5, [sp, #4]
	muls	r7, r5, r7
	lsrs	r7, r7, #16
	adds	r1, r7, r1
	lsrs	r7, r1, #16
	lsrs	r6, r6, #16
	muls	r0, r6, r0
	adds	r0, r7, r0
	uxth	r1, r1
	muls	r5, r6, r5
	adds	r1, r1, r5
	lsrs	r1, r1, #16
	adds	r0, r0, r1
	lsls	r1, r0, #2
	lsrs	r0, r1, #16
	ldr	r5, .LCPI2_4
	ands	r1, r5
	ldr	r6, [sp, #16]
	muls	r6, r1, r6
	ldr	r7, [sp, #24]
	muls	r7, r1, r7
	lsrs	r7, r7, #16
	adds	r6, r7, r6
	str	r6, [sp]
	lsrs	r7, r6, #16
	str	r7, [sp, #4]
	ldr	r7, [sp, #16]
	muls	r7, r0, r7
	ldr	r6, [sp, #4]
	adds	r7, r7, r6
	str	r7, [sp, #16]
	ldr	r6, [sp]
	uxth	r6, r6
	ldr	r7, [sp, #24]
	muls	r7, r0, r7
	adds	r6, r6, r7
	lsrs	r6, r6, #16
	ldr	r7, [sp, #16]
	adds	r6, r7, r6
	ldr	r7, [sp, #8]
	subs	r6, r7, r6
	str	r6, [sp, #24]
	uxth	r6, r6
	mov	r7, r0
	muls	r7, r6, r7
	muls	r6, r1, r6
	lsrs	r6, r6, #16
	adds	r6, r6, r7
	lsrs	r7, r6, #16
	str	r7, [sp, #16]
	ldr	r7, [sp, #24]
	lsrs	r7, r7, #16
	str	r7, [sp, #24]
	muls	r0, r7, r0
	ldr	r7, [sp, #16]
	adds	r0, r7, r0
	ands	r6, r5
	ldr	r7, [sp, #24]
	muls	r1, r7, r1
	adds	r1, r6, r1
	lsrs	r1, r1, #16
	adds	r0, r0, r1
	lsls	r0, r0, #2
	ands	r5, r0
	subs	r1, r3, r4
	ldr	r3, [sp, #12]
	lsls	r1, r3
	lsrs	r3, r1, #16
	mov	r4, r3
	muls	r4, r5, r4
	uxth	r1, r1
	muls	r5, r1, r5
	lsrs	r5, r5, #16
	adds	r4, r5, r4
	lsrs	r5, r4, #16
	lsrs	r0, r0, #16
	muls	r3, r0, r3
	adds	r3, r5, r3
	uxth	r4, r4
	muls	r1, r0, r1
	adds	r0, r4, r1
	lsrs	r0, r0, #16
	adds	r4, r3, r0
	ldr	r1, .LCPI2_7
	adds	r3, r4, r1
	subs	r3, #24
	cmp	r3, r1
	bhs	.LBB2_26
	ldr	r0, [sp, #20]
	add	sp, #28
	pop	{r4, r5, r6, r7, pc}
.LBB2_26:
	mov	r1, r4
	adds	r1, #40
	movs	r3, #127
	ands	r3, r1
	cmp	r3, #81
	ldr	r0, [sp, #20]
	bhs	.LBB2_28
	ldr	r1, .LCPI2_8
	adds	r0, r4, r1
	lsrs	r0, r0, #7
	lsls	r1, r2, #23
	adds	r0, r1, r0
	ldr	r1, .LCPI2_9
	adds	r0, r0, r1
.LBB2_28:
	add	sp, #28
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI2_0:
	.long	8388607
.LCPI2_1:
	.long	1395489596
.LCPI2_2:
	.long	mb_cut
.LCPI2_3:
	.long	mb_log
.LCPI2_4:
	.long	65532
.LCPI2_5:
	.long	mb_recip
.LCPI2_6:
	.long	4294966272
.LCPI2_7:
	.long	3221225520
.LCPI2_8:
	.long	1073741888
.LCPI2_9:
	.long	4286578688
.Lfunc_end2:
	.size	mb_exp, .Lfunc_end2-mb_exp
	.cantunwind
	.fnend

	.type	mb_cut,%object
	.section	.rodata.mb_cut,"a",%progbits
	.p2align	2, 0x0
mb_cut:
	.long	0
	.long	93032639
	.long	279097919
	.long	465163198
	.long	651228478
	.long	837293757
	.long	1023359037
	.long	1209424316
	.long	1395489596
	.long	1581554875
	.long	1767620155
	.long	1953685434
	.long	2139750714
	.long	2325815993
	.long	2511881273
	.long	2697946552
	.long	2884011832
	.long	3070077111
	.long	3256142391
	.long	3442207670
	.long	3628272950
	.long	3814338229
	.long	4000403509
	.long	4186468788
	.long	4294967295
	.long	4294967295
	.long	4294967295
	.long	4294967295
	.long	4294967295
	.long	4294967295
	.long	4294967295
	.long	4294967295
	.size	mb_cut, 128

	.type	mb_log,%object
	.section	.rodata.mb_log,"a",%progbits
	.p2align	2, 0x0
mb_log:
	.long	0
	.long	1488522236
	.long	2977044472
	.long	170599412
	.long	1659121648
	.long	3147643884
	.long	341198823
	.long	1829721059
	.long	3318243295
	.long	511798235
	.long	2000320471
	.long	3488842707
	.long	682397647
	.long	2170919883
	.long	3659442119
	.long	852997059
	.long	2341519295
	.long	3830041530
	.long	1023596470
	.long	2512118706
	.long	4000640942
	.long	1194195882
	.long	2682718118
	.long	4171240354
	.size	mb_log, 96

	.type	mb_recip,%object
	.section	.rodata.mb_recip,"a",%progbits
	.p2align	2, 0x0
mb_recip:
	.long	2143297520
	.long	2134974035
	.long	2126714947
	.long	2118519514
	.long	2110387001
	.long	2102316688
	.long	2094307862
	.long	2086359825
	.long	2078471886
	.long	2070643367
	.long	2062873598
	.long	2055161921
	.long	2047507687
	.long	2039910256
	.long	2032368998
	.long	2024883292
	.long	2017452528
	.long	2010076102
	.long	2002753420
	.long	1995483898
	.long	1988266958
	.long	1981102032
	.long	1973988560
	.long	1966925989
	.long	1959913775
	.long	1952951381
	.long	1946038279
	.long	1939173947
	.long	1932357870
	.long	1925589541
	.long	1918868460
	.long	1912194135
	.long	1905566079
	.long	1898983813
	.long	1892446864
	.long	1885954765
	.long	1879507056
	.long	1873103284
	.long	1866743001
	.long	1860425766
	.long	1854151143
	.long	1847918702
	.long	1841728020
	.long	1835578677
	.long	1829470263
	.long	1823402368
	.long	1817374591
	.long	1811386537
	.long	1805437812
	.long	1799528032
	.long	1793656815
	.long	1787823785
	.long	1782028570
	.long	1776270804
	.long	1770550125
	.long	1764866176
	.long	1759218604
	.long	1753607062
	.long	1748031205
	.long	1742490694
	.long	1736985194
	.long	1731514374
	.long	1726077909
	.long	1720675474
	.long	1715306752
	.long	1709971427
	.long	1704669190
	.long	1699399734
	.long	1694162755
	.long	1688957954
	.long	1683785035
	.long	1678643707
	.long	1673533680
	.long	1668454670
	.long	1663406396
	.long	1658388579
	.long	1653400944
	.long	1648443220
	.long	1643515139
	.long	1638616435
	.long	1633746847
	.long	1628906115
	.long	1624093985
	.long	1619310203
	.long	1614554519
	.long	1609826688
	.long	1605126464
	.long	1600453607
	.long	1595807878
	.long	1591189042
	.long	1586596865
	.long	1582031119
	.long	1577491575
	.long	1572978008
	.long	1568490197
	.long	1564027920
	.long	1559590961
	.long	1555179106
	.long	1550792141
	.long	1546429856
	.long	1542092045
	.long	1537778500
	.long	1533489021
	.long	1529223404
	.long	1524981453
	.long	1520762971
	.long	1516567762
	.long	1512395637
	.long	1508246403
	.long	1504119874
	.long	1500015863
	.long	1495934187
	.long	1491874665
	.long	1487837115
	.long	1483821360
	.long	1479827224
	.long	1475854534
	.long	1471903116
	.long	1467972801
	.long	1464063419
	.long	1460174804
	.long	1456306792
	.long	1452459218
	.long	1448631921
	.long	1444824741
	.long	1441037520
	.long	1437270102
	.long	1433522331
	.long	1429794054
	.long	1426085120
	.long	1422395379
	.long	1418724681
	.long	1415072880
	.long	1411439830
	.long	1407825388
	.long	1404229410
	.long	1400651755
	.long	1397092284
	.long	1393550859
	.long	1390027342
	.long	1386521599
	.long	1383033494
	.long	1379562896
	.long	1376109672
	.long	1372673693
	.long	1369254829
	.long	1365852954
	.long	1362467940
	.long	1359099664
	.long	1355748000
	.long	1352412826
	.long	1349094022
	.long	1345791466
	.long	1342505040
	.long	1339234626
	.long	1335980107
	.long	1332741367
	.long	1329518292
	.long	1326310769
	.long	1323118686
	.long	1319941930
	.long	1316780393
	.long	1313633964
	.long	1310502536
	.long	1307386002
	.long	1304284256
	.long	1301197193
	.long	1298124708
	.long	1295066699
	.long	1292023064
	.long	1288993702
	.long	1285978512
	.long	1282977395
	.long	1279990254
	.long	1277016989
	.long	1274057506
	.long	1271111708
	.long	1268179501
	.long	1265260791
	.long	1262355485
	.long	1259463491
	.long	1256584717
	.long	1253719074
	.long	1250866471
	.long	1248026819
	.long	1245200031
	.long	1242386020
	.long	1239584699
	.long	1236795982
	.long	1234019784
	.long	1231256022
	.long	1228504612
	.long	1225765471
	.long	1223038518
	.long	1220323671
	.long	1217620850
	.long	1214929975
	.long	1212250968
	.long	1209583749
	.long	1206928241
	.long	1204284368
	.long	1201652052
	.long	1199031219
	.long	1196421793
	.long	1193823700
	.long	1191236866
	.long	1188661219
	.long	1186096686
	.long	1183543195
	.long	1181000674
	.long	1178469054
	.long	1175948265
	.long	1173438237
	.long	1170938901
	.long	1168450189
	.long	1165972034
	.long	1163504368
	.long	1161047125
	.long	1158600240
	.long	1156163646
	.long	1153737280
	.long	1151321076
	.long	1148914972
	.long	1146518903
	.long	1144132807
	.long	1141756623
	.long	1139390288
	.long	1137033741
	.long	1134686922
	.long	1132349771
	.long	1130022228
	.long	1127704234
	.long	1125395730
	.long	1123096658
	.long	1120806960
	.long	1118526580
	.long	1116255460
	.long	1113993544
	.long	1111740776
	.long	1109497102
	.long	1107262465
	.long	1105036812
	.long	1102820088
	.long	1100612240
	.long	1098413215
	.long	1096222959
	.long	1094041421
	.long	1091868548
	.long	1089704289
	.long	1087548593
	.long	1085401409
	.long	1083262687
	.long	1081132377
	.long	1079010430
	.long	1076896795
	.long	1074791425
	.size	mb_recip, 1024

	.section	".note.GNU-stack","",%progbits
