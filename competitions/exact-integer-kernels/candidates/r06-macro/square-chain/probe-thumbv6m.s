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
	.globl	sq3_exp
	.p2align	2
	.type	sq3_exp,%function
	.code	16
	.thumb_func
sq3_exp:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #36
	mov	r1, r0
	ldr	r0, .LCPI0_0
	mov	r3, r1
	ands	r3, r0
	movs	r2, #195
	lsls	r2, r2, #24
	adds	r2, r3, r2
	movs	r0, #0
	lsrs	r2, r2, #26
	beq	.LBB0_1
	b	.LBB0_3
.LBB0_1:
	lsrs	r2, r3, #23
	movs	r3, #134
	subs	r5, r3, r2
	str	r0, [sp, #28]
	ldr	r3, .LCPI0_1
	mov	r4, r1
	ands	r4, r3
	adds	r3, r4, r3
	adds	r3, r3, #1
	mov	r4, r3
	lsrs	r4, r5
	ldr	r0, .LCPI0_2
	muls	r4, r0, r4
	movs	r5, #1
	lsls	r5, r5, #27
	adds	r4, r4, r5
	lsrs	r0, r4, #28
	ldr	r4, .LCPI0_3
	str	r0, [sp, #4]
	muls	r4, r0, r4
	subs	r2, #119
	lsls	r3, r2
	adds	r2, r4, r3
	asrs	r0, r1, #31
	eors	r2, r0
	str	r0, [sp]
	subs	r1, r2, r0
	str	r1, [sp, #32]
	asrs	r5, r1, #31
	eors	r1, r5
	subs	r0, r1, r5
	str	r0, [sp, #24]
	ldr	r3, .LCPI0_4
	mov	r1, r0
	ands	r1, r3
	lsrs	r2, r0, #15
	muls	r1, r2, r1
	lsrs	r1, r1, #14
	muls	r2, r2, r2
	adds	r1, r1, r2
	lsrs	r6, r1, #1
	str	r6, [sp, #16]
	ands	r6, r3
	lsrs	r4, r1, #16
	mov	r2, r4
	muls	r2, r6, r2
	lsrs	r2, r2, #14
	mov	r7, r4
	muls	r7, r4, r7
	adds	r2, r2, r7
	lsrs	r7, r2, #16
	str	r7, [sp, #20]
	ldr	r0, .LCPI0_2
	adds	r0, #244
	muls	r0, r7, r0
	str	r0, [sp, #12]
	lsls	r2, r2, #16
	lsrs	r2, r2, #17
	str	r2, [sp, #8]
	ldr	r1, .LCPI0_5
	mov	r0, r1
	muls	r0, r2, r0
	ldr	r2, [sp, #12]
	adds	r0, r0, r2
	lsrs	r0, r0, #15
	muls	r1, r7, r1
	adds	r0, r0, r1
	lsrs	r7, r0, #1
	ldr	r1, .LCPI0_6
	muls	r1, r4, r1
	ldr	r0, .LCPI0_7
	muls	r6, r0, r6
	adds	r1, r6, r1
	lsrs	r1, r1, #15
	muls	r0, r4, r0
	adds	r0, r1, r0
	lsrs	r0, r0, #1
	ldr	r1, [sp, #32]
	adds	r0, r0, r1
	adds	r0, r0, r7
	eors	r0, r5
	subs	r0, r0, r5
	lsrs	r1, r0, #15
	ands	r0, r3
	muls	r0, r1, r0
	lsrs	r0, r0, #14
	muls	r1, r1, r1
	adds	r0, r0, r1
	lsrs	r1, r0, #1
	ldr	r4, [sp, #16]
	subs	r1, r1, r4
	eors	r1, r5
	subs	r1, r1, r5
	ands	r3, r1
	movs	r4, #222
	muls	r3, r4, r3
	lsrs	r1, r1, #15
	ldr	r6, .LCPI0_8
	muls	r6, r1, r6
	adds	r3, r6, r3
	lsrs	r3, r3, #15
	muls	r4, r1, r4
	adds	r1, r3, r4
	lsrs	r1, r1, #1
	ldr	r3, [sp, #24]
	lsrs	r3, r3, #5
	movs	r4, #82
	muls	r4, r3, r4
	lsrs	r3, r4, #26
	adds	r1, r1, r3
	eors	r1, r5
	lsrs	r0, r0, #2
	ldr	r3, .LCPI0_9
	ldr	r5, [sp, #20]
	muls	r3, r5, r3
	ldr	r4, .LCPI0_10
	ldr	r2, [sp, #8]
	muls	r2, r4, r2
	adds	r2, r2, r3
	lsrs	r2, r2, #15
	muls	r4, r5, r4
	adds	r2, r2, r4
	lsrs	r2, r2, #1
	ldr	r3, .LCPI0_0
	adds	r3, r3, #1
	ldr	r4, [sp, #32]
	eors	r3, r4
	lsrs	r4, r4, #31
	adds	r3, r3, r4
	adds	r2, r3, r2
	adds	r0, r2, r0
	adds	r1, r0, r1
	lsrs	r5, r1, #31
	movs	r2, #64
	lsls	r2, r5
	adds	r1, r2, r1
	mov	r2, r1
	subs	r2, #15
	movs	r3, #128
	lsls	r3, r5
	subs	r4, r3, #1
	ands	r4, r2
	subs	r3, #30
	cmp	r4, r3
	ldr	r0, [sp, #28]
	bhs	.LBB0_3
	movs	r2, #24
	subs	r2, r2, r5
	movs	r3, #0
	mvns	r3, r3
	lsls	r3, r2
	ldr	r0, [sp, #4]
	ldr	r2, [sp]
	eors	r0, r2
	subs	r2, r0, r2
	lsls	r2, r2, #23
	adds	r2, r2, r3
	adds	r0, r5, #7
	lsrs	r1, r0
	adds	r0, r2, r1
	movs	r1, #127
	lsls	r1, r1, #23
	adds	r0, r0, r1
.LBB0_3:
	add	sp, #36
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI0_0:
	.long	2147483647
.LCPI0_1:
	.long	8388607
.LCPI0_2:
	.long	5909
.LCPI0_3:
	.long	2806445060
.LCPI0_4:
	.long	32767
.LCPI0_5:
	.long	545
.LCPI0_6:
	.long	31256
.LCPI0_7:
	.long	10848
.LCPI0_8:
	.long	4552
.LCPI0_9:
	.long	20085
.LCPI0_10:
	.long	1826
.Lfunc_end0:
	.size	sq3_exp, .Lfunc_end0-sq3_exp
	.cantunwind
	.fnend

	.globl	sq3_reduced
	.p2align	2
	.type	sq3_reduced,%function
	.code	16
	.thumb_func
sq3_reduced:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #20
	str	r0, [sp]
	asrs	r1, r0, #31
	str	r1, [sp, #4]
	mov	r2, r0
	eors	r2, r1
	subs	r0, r2, r1
	str	r0, [sp, #16]
	ldr	r4, .LCPI1_0
	mov	r2, r0
	ands	r2, r4
	lsrs	r3, r0, #15
	muls	r2, r3, r2
	lsrs	r2, r2, #14
	muls	r3, r3, r3
	adds	r3, r2, r3
	lsrs	r6, r3, #1
	str	r6, [sp, #8]
	ands	r6, r4
	lsrs	r7, r3, #16
	mov	r3, r7
	muls	r3, r6, r3
	lsrs	r3, r3, #14
	mov	r5, r7
	muls	r5, r7, r5
	adds	r5, r3, r5
	lsrs	r3, r5, #16
	str	r3, [sp, #12]
	ldr	r2, .LCPI1_1
	muls	r2, r3, r2
	lsls	r5, r5, #16
	lsrs	r5, r5, #17
	ldr	r1, .LCPI1_2
	mov	r0, r1
	muls	r0, r5, r0
	adds	r0, r0, r2
	lsrs	r0, r0, #15
	muls	r1, r3, r1
	adds	r0, r0, r1
	lsrs	r0, r0, #1
	ldr	r1, .LCPI1_3
	muls	r1, r7, r1
	ldr	r2, .LCPI1_4
	muls	r6, r2, r6
	adds	r1, r6, r1
	lsrs	r1, r1, #15
	muls	r2, r7, r2
	adds	r1, r1, r2
	lsrs	r1, r1, #1
	ldr	r7, [sp]
	adds	r1, r1, r7
	adds	r0, r1, r0
	ldr	r3, [sp, #4]
	eors	r0, r3
	subs	r0, r0, r3
	lsrs	r1, r0, #15
	ands	r0, r4
	muls	r0, r1, r0
	lsrs	r0, r0, #14
	muls	r1, r1, r1
	adds	r6, r0, r1
	lsrs	r0, r6, #1
	ldr	r1, [sp, #8]
	subs	r0, r0, r1
	eors	r0, r3
	subs	r0, r0, r3
	ands	r4, r0
	movs	r1, #222
	muls	r4, r1, r4
	lsrs	r0, r0, #15
	ldr	r2, .LCPI1_5
	muls	r2, r0, r2
	adds	r2, r2, r4
	lsrs	r2, r2, #15
	muls	r1, r0, r1
	adds	r0, r2, r1
	lsrs	r0, r0, #1
	ldr	r1, [sp, #16]
	lsrs	r1, r1, #5
	movs	r2, #82
	muls	r2, r1, r2
	lsrs	r1, r2, #26
	adds	r2, r0, r1
	eors	r2, r3
	lsrs	r0, r6, #2
	ldr	r1, .LCPI1_6
	ldr	r3, [sp, #12]
	muls	r1, r3, r1
	ldr	r4, .LCPI1_7
	muls	r5, r4, r5
	adds	r1, r5, r1
	lsrs	r1, r1, #15
	muls	r4, r3, r4
	adds	r1, r1, r4
	lsrs	r1, r1, #1
	lsrs	r3, r7, #31
	adds	r3, r3, r7
	adds	r1, r3, r1
	adds	r0, r1, r0
	adds	r0, r0, r2
	movs	r1, #1
	lsls	r1, r1, #31
	adds	r0, r0, r1
	add	sp, #20
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI1_0:
	.long	32767
.LCPI1_1:
	.long	6153
.LCPI1_2:
	.long	545
.LCPI1_3:
	.long	31256
.LCPI1_4:
	.long	10848
.LCPI1_5:
	.long	4552
.LCPI1_6:
	.long	20085
.LCPI1_7:
	.long	1826
.Lfunc_end1:
	.size	sq3_reduced, .Lfunc_end1-sq3_reduced
	.cantunwind
	.fnend

	.section	".note.GNU-stack","",%progbits
