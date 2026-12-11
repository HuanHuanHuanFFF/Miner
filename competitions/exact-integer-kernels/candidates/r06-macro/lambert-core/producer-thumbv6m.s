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
	.globl	pair_tanh
	.p2align	2
	.type	pair_tanh,%function
	.code	16
	.thumb_func
pair_tanh:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #8
	movs	r4, #1
	lsls	r1, r4, #31
	mov	r2, r0
	bics	r2, r1
	ldr	r1, .LCPI0_0
	adds	r3, r2, r1
	lsrs	r1, r3, #26
	movs	r2, #0
	cmp	r1, #0
	mov	r5, r2
	beq	.LBB0_1
	b	.LBB0_2
.LBB0_1:
	ldr	r1, .LCPI0_1
	ands	r0, r1
	adds	r0, r0, r1
	adds	r0, r0, #1
	lsrs	r1, r3, #23
	adds	r1, r1, #1
	lsls	r0, r1
	ldr	r2, .LCPI0_2
	ands	r2, r0
	lsrs	r0, r0, #16
	str	r0, [sp, #4]
	mov	r1, r2
	muls	r1, r0, r1
	lsrs	r3, r1, #15
	str	r4, [sp]
	ldr	r4, .LCPI0_3
	adds	r6, r4, #2
	ands	r6, r3
	mov	r3, r0
	muls	r3, r0, r3
	adds	r3, r6, r3
	lsls	r1, r1, #1
	ands	r1, r4
	mov	r4, r2
	muls	r4, r2, r4
	lsrs	r4, r4, #16
	adds	r1, r1, r4
	lsrs	r1, r1, #16
	adds	r1, r3, r1
	uxth	r3, r1
	movs	r6, #5
	mov	r4, r6
	muls	r4, r3, r4
	ldr	r5, .LCPI0_4
	mov	r7, r5
	muls	r7, r3, r7
	lsrs	r7, r7, #16
	adds	r7, r7, r4
	lsrs	r0, r7, #16
	lsrs	r4, r1, #16
	muls	r6, r4, r6
	adds	r0, r6, r0
	uxth	r1, r7
	muls	r5, r4, r5
	adds	r1, r1, r5
	lsrs	r1, r1, #16
	adds	r0, r0, r1
	ldr	r1, .LCPI0_5
	adds	r0, r0, r1
	lsrs	r1, r0, #16
	mov	r5, r3
	muls	r5, r1, r5
	uxth	r0, r0
	mov	r6, r3
	muls	r6, r0, r6
	lsrs	r6, r6, #16
	adds	r5, r6, r5
	lsrs	r6, r5, #16
	muls	r1, r4, r1
	adds	r1, r1, r6
	uxth	r5, r5
	muls	r0, r4, r0
	adds	r0, r5, r0
	lsrs	r0, r0, #16
	adds	r0, r1, r0
	ldr	r1, .LCPI0_6
	adds	r0, r0, r1
	lsrs	r1, r0, #16
	mov	r5, r3
	muls	r5, r1, r5
	uxth	r0, r0
	mov	r6, r3
	muls	r6, r0, r6
	lsrs	r6, r6, #16
	adds	r5, r6, r5
	lsrs	r6, r5, #16
	muls	r1, r4, r1
	adds	r1, r1, r6
	uxth	r5, r5
	muls	r0, r4, r0
	adds	r0, r5, r0
	lsrs	r0, r0, #16
	adds	r0, r1, r0
	ldr	r1, .LCPI0_7
	adds	r0, r0, r1
	lsrs	r1, r0, #16
	mov	r5, r3
	muls	r5, r1, r5
	uxth	r0, r0
	mov	r6, r3
	muls	r6, r0, r6
	lsrs	r6, r6, #16
	adds	r5, r6, r5
	lsrs	r6, r5, #16
	muls	r1, r4, r1
	adds	r1, r1, r6
	uxth	r5, r5
	muls	r0, r4, r0
	adds	r0, r5, r0
	lsrs	r0, r0, #16
	adds	r0, r1, r0
	ldr	r1, [sp]
	lsls	r1, r1, #30
	str	r1, [sp]
	adds	r5, r0, r1
	ldr	r0, .LCPI0_8
	mov	r6, r0
	muls	r6, r4, r6
	mov	r7, r0
	muls	r7, r3, r7
	lsrs	r7, r7, #16
	adds	r6, r7, r6
	lsrs	r6, r6, #16
	adds	r0, r6, r0
	adds	r0, #215
	mov	r6, r4
	muls	r6, r0, r6
	muls	r0, r3, r0
	lsrs	r1, r0, #16
	movs	r0, #30
	mov	r7, r0
	muls	r7, r3, r7
	adds	r1, r1, r7
	uxth	r7, r1
	adds	r6, r7, r6
	lsrs	r6, r6, #16
	lsrs	r1, r1, #16
	muls	r0, r4, r0
	adds	r0, r0, r1
	adds	r0, r0, r6
	ldr	r1, .LCPI0_9
	adds	r0, r0, r1
	lsrs	r1, r0, #16
	mov	r6, r3
	muls	r6, r1, r6
	uxth	r0, r0
	mov	r7, r3
	muls	r7, r0, r7
	lsrs	r7, r7, #16
	adds	r6, r7, r6
	lsrs	r7, r6, #16
	muls	r1, r4, r1
	adds	r1, r1, r7
	uxth	r6, r6
	muls	r0, r4, r0
	adds	r0, r6, r0
	lsrs	r0, r0, #16
	adds	r0, r1, r0
	ldr	r1, .LCPI0_10
	adds	r0, r0, r1
	lsrs	r1, r0, #16
	mov	r6, r3
	muls	r6, r1, r6
	uxth	r0, r0
	muls	r3, r0, r3
	lsrs	r3, r3, #16
	adds	r3, r3, r6
	lsrs	r6, r3, #16
	muls	r1, r4, r1
	adds	r1, r6, r1
	uxth	r3, r3
	muls	r4, r0, r4
	adds	r0, r3, r4
	lsrs	r0, r0, #16
	adds	r0, r1, r0
	ldr	r1, [sp]
	adds	r1, r0, r1
	lsrs	r1, r1, #16
	mov	r3, r2
	muls	r3, r1, r3
	uxth	r0, r0
	muls	r2, r0, r2
	lsrs	r2, r2, #16
	adds	r2, r3, r2
	lsrs	r3, r2, #16
	ldr	r4, [sp, #4]
	muls	r1, r4, r1
	adds	r1, r3, r1
	uxth	r2, r2
	muls	r4, r0, r4
	adds	r0, r2, r4
	lsrs	r0, r0, #16
	adds	r0, r1, r0
	lsls	r2, r0, #1
.LBB0_2:
	mov	r0, r2
	mov	r1, r5
	add	sp, #8
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI0_0:
	.long	3279945728
.LCPI0_1:
	.long	8388607
.LCPI0_2:
	.long	65534
.LCPI0_3:
	.long	131068
.LCPI0_4:
	.long	31279
.LCPI0_5:
	.long	27639810
.LCPI0_6:
	.long	471604252
.LCPI0_7:
	.long	2021161080
.LCPI0_8:
	.long	7977
.LCPI0_9:
	.long	67372036
.LCPI0_10:
	.long	589505315
.Lfunc_end0:
	.size	pair_tanh, .Lfunc_end0-pair_tanh
	.cantunwind
	.fnend

	.globl	pair_sigmoid
	.p2align	2
	.type	pair_sigmoid,%function
	.code	16
	.thumb_func
pair_sigmoid:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #8
	movs	r4, #1
	lsls	r1, r4, #31
	mov	r2, r0
	bics	r2, r1
	movs	r1, #195
	lsls	r1, r1, #24
	adds	r3, r2, r1
	lsrs	r1, r3, #26
	movs	r2, #0
	cmp	r1, #0
	mov	r5, r2
	beq	.LBB1_1
	b	.LBB1_2
.LBB1_1:
	ldr	r1, .LCPI1_0
	ands	r0, r1
	adds	r0, r0, r1
	adds	r0, r0, #1
	lsrs	r1, r3, #23
	adds	r1, r1, #1
	lsls	r0, r1
	ldr	r2, .LCPI1_1
	ands	r2, r0
	lsrs	r0, r0, #16
	str	r0, [sp, #4]
	mov	r1, r2
	muls	r1, r0, r1
	lsrs	r3, r1, #15
	str	r4, [sp]
	ldr	r4, .LCPI1_2
	adds	r6, r4, #2
	ands	r6, r3
	mov	r3, r0
	muls	r3, r0, r3
	adds	r3, r6, r3
	lsls	r1, r1, #1
	ands	r1, r4
	mov	r4, r2
	muls	r4, r2, r4
	lsrs	r4, r4, #16
	adds	r1, r1, r4
	lsrs	r1, r1, #16
	adds	r1, r3, r1
	uxth	r3, r1
	movs	r6, #5
	mov	r4, r6
	muls	r4, r3, r4
	ldr	r5, .LCPI1_3
	mov	r7, r5
	muls	r7, r3, r7
	lsrs	r7, r7, #16
	adds	r7, r7, r4
	lsrs	r0, r7, #16
	lsrs	r4, r1, #16
	muls	r6, r4, r6
	adds	r0, r6, r0
	uxth	r1, r7
	muls	r5, r4, r5
	adds	r1, r1, r5
	lsrs	r1, r1, #16
	adds	r0, r0, r1
	ldr	r1, .LCPI1_4
	adds	r0, r0, r1
	lsrs	r1, r0, #16
	mov	r5, r3
	muls	r5, r1, r5
	uxth	r0, r0
	mov	r6, r3
	muls	r6, r0, r6
	lsrs	r6, r6, #16
	adds	r5, r6, r5
	lsrs	r6, r5, #16
	muls	r1, r4, r1
	adds	r1, r1, r6
	uxth	r5, r5
	muls	r0, r4, r0
	adds	r0, r5, r0
	lsrs	r0, r0, #16
	adds	r0, r1, r0
	ldr	r1, .LCPI1_5
	adds	r0, r0, r1
	lsrs	r1, r0, #16
	mov	r5, r3
	muls	r5, r1, r5
	uxth	r0, r0
	mov	r6, r3
	muls	r6, r0, r6
	lsrs	r6, r6, #16
	adds	r5, r6, r5
	lsrs	r6, r5, #16
	muls	r1, r4, r1
	adds	r1, r1, r6
	uxth	r5, r5
	muls	r0, r4, r0
	adds	r0, r5, r0
	lsrs	r0, r0, #16
	adds	r0, r1, r0
	ldr	r1, .LCPI1_6
	adds	r0, r0, r1
	lsrs	r1, r0, #16
	mov	r5, r3
	muls	r5, r1, r5
	uxth	r0, r0
	mov	r6, r3
	muls	r6, r0, r6
	lsrs	r6, r6, #16
	adds	r5, r6, r5
	lsrs	r6, r5, #16
	muls	r1, r4, r1
	adds	r1, r1, r6
	uxth	r5, r5
	muls	r0, r4, r0
	adds	r0, r5, r0
	lsrs	r0, r0, #16
	adds	r0, r1, r0
	ldr	r1, [sp]
	lsls	r1, r1, #30
	str	r1, [sp]
	adds	r5, r0, r1
	ldr	r0, .LCPI1_7
	mov	r6, r0
	muls	r6, r4, r6
	mov	r7, r0
	muls	r7, r3, r7
	lsrs	r7, r7, #16
	adds	r6, r7, r6
	lsrs	r6, r6, #16
	adds	r0, r6, r0
	adds	r0, #215
	mov	r6, r4
	muls	r6, r0, r6
	muls	r0, r3, r0
	lsrs	r1, r0, #16
	movs	r0, #30
	mov	r7, r0
	muls	r7, r3, r7
	adds	r1, r1, r7
	uxth	r7, r1
	adds	r6, r7, r6
	lsrs	r6, r6, #16
	lsrs	r1, r1, #16
	muls	r0, r4, r0
	adds	r0, r0, r1
	adds	r0, r0, r6
	ldr	r1, .LCPI1_8
	adds	r0, r0, r1
	lsrs	r1, r0, #16
	mov	r6, r3
	muls	r6, r1, r6
	uxth	r0, r0
	mov	r7, r3
	muls	r7, r0, r7
	lsrs	r7, r7, #16
	adds	r6, r7, r6
	lsrs	r7, r6, #16
	muls	r1, r4, r1
	adds	r1, r1, r7
	uxth	r6, r6
	muls	r0, r4, r0
	adds	r0, r6, r0
	lsrs	r0, r0, #16
	adds	r0, r1, r0
	ldr	r1, .LCPI1_9
	adds	r0, r0, r1
	lsrs	r1, r0, #16
	mov	r6, r3
	muls	r6, r1, r6
	uxth	r0, r0
	muls	r3, r0, r3
	lsrs	r3, r3, #16
	adds	r3, r3, r6
	lsrs	r6, r3, #16
	muls	r1, r4, r1
	adds	r1, r6, r1
	uxth	r3, r3
	muls	r4, r0, r4
	adds	r0, r3, r4
	lsrs	r0, r0, #16
	adds	r0, r1, r0
	ldr	r1, [sp]
	adds	r1, r0, r1
	lsrs	r1, r1, #16
	mov	r3, r2
	muls	r3, r1, r3
	uxth	r0, r0
	muls	r2, r0, r2
	lsrs	r2, r2, #16
	adds	r2, r3, r2
	lsrs	r3, r2, #16
	ldr	r4, [sp, #4]
	muls	r1, r4, r1
	adds	r1, r3, r1
	uxth	r2, r2
	muls	r4, r0, r4
	adds	r0, r2, r4
	lsrs	r0, r0, #16
	adds	r0, r1, r0
	lsls	r2, r0, #1
.LBB1_2:
	mov	r0, r2
	mov	r1, r5
	add	sp, #8
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI1_0:
	.long	8388607
.LCPI1_1:
	.long	65534
.LCPI1_2:
	.long	131068
.LCPI1_3:
	.long	31279
.LCPI1_4:
	.long	27639810
.LCPI1_5:
	.long	471604252
.LCPI1_6:
	.long	2021161080
.LCPI1_7:
	.long	7977
.LCPI1_8:
	.long	67372036
.LCPI1_9:
	.long	589505315
.Lfunc_end1:
	.size	pair_sigmoid, .Lfunc_end1-pair_sigmoid
	.cantunwind
	.fnend

	.section	".note.GNU-stack","",%progbits
