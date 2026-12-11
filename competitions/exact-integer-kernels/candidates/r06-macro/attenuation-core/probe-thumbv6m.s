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
	.globl	ac_tanh
	.p2align	2
	.type	ac_tanh,%function
	.code	16
	.thumb_func
ac_tanh:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	ldr	r2, .LCPI0_0
	mov	r4, r0
	ands	r4, r2
	ldr	r2, .LCPI0_1
	adds	r5, r4, r2
	movs	r2, #0
	ldr	r6, .LCPI0_2
	cmp	r5, r6
	bls	.LBB0_6
	lsls	r5, r0, #9
	lsrs	r5, r5, #17
	ldr	r6, .LCPI0_3
	adds	r5, r5, r6
	adds	r5, r5, #1
	lsrs	r6, r1, #16
	mov	r7, r6
	muls	r7, r5, r7
	uxtb	r3, r0
	muls	r3, r6, r3
	lsrs	r3, r3, #8
	adds	r3, r7, r3
	uxth	r1, r1
	muls	r1, r5, r1
	lsrs	r1, r1, #16
	adds	r5, r3, r1
	lsrs	r1, r4, #23
	cmp	r1, #128
	beq	.LBB0_3
	mvns	r3, r5
	lsrs	r4, r3, #31
	b	.LBB0_4
.LBB0_3:
	movs	r4, #2
.LBB0_4:
	movs	r3, #8
	subs	r6, r3, r4
	movs	r3, #1
	lsls	r3, r6
	lsrs	r7, r3, #1
	adds	r5, r7, r5
	subs	r7, r3, #1
	ands	r7, r5
	subs	r3, r3, #3
	cmp	r7, r3
	bhs	.LBB0_6
	lsrs	r5, r6
	mvns	r2, r4
	adds	r1, r1, r2
	lsls	r1, r1, #23
	adds	r1, r5, r1
	ldr	r2, .LCPI0_0
	adds	r2, r2, #1
	ands	r0, r2
	orrs	r0, r1
	mov	r2, r0
.LBB0_6:
	mov	r0, r2
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI0_0:
	.long	2147483647
.LCPI0_1:
	.long	3212836864
.LCPI0_2:
	.long	4236247039
.LCPI0_3:
	.long	32767
.Lfunc_end0:
	.size	ac_tanh, .Lfunc_end0-ac_tanh
	.cantunwind
	.fnend

	.globl	ac_sigmoid
	.p2align	2
	.type	ac_sigmoid,%function
	.code	16
	.thumb_func
ac_sigmoid:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	mov	r2, r0
	ldr	r0, .LCPI1_0
	mov	r6, r2
	ands	r6, r0
	movs	r0, #191
	lsls	r0, r0, #24
	adds	r0, r6, r0
	lsrs	r4, r0, #26
	movs	r0, #0
	cmp	r4, #62
	bhi	.LBB1_2
.LBB1_1:
	pop	{r4, r5, r6, r7, pc}
.LBB1_2:
	lsls	r4, r2, #9
	lsrs	r4, r4, #17
	ldr	r5, .LCPI1_1
	adds	r4, r4, r5
	adds	r4, r4, #1
	lsrs	r5, r1, #16
	mov	r7, r5
	muls	r7, r4, r7
	uxtb	r3, r2
	muls	r3, r5, r3
	lsrs	r3, r3, #8
	adds	r3, r7, r3
	uxth	r1, r1
	muls	r1, r4, r1
	lsrs	r1, r1, #16
	adds	r4, r3, r1
	ldr	r5, .LCPI1_2
	adds	r7, r6, r5
	lsrs	r1, r7, #23
	movs	r3, #63
	lsls	r6, r3, #24
	cmp	r2, #0
	bpl	.LBB1_10
	cmp	r7, r6
	blo	.LBB1_10
	movs	r0, #0
	cmp	r1, #126
	mov	r2, r0
	beq	.LBB1_6
	adds	r2, r1, #1
	movs	r3, #31
	ands	r3, r2
	ldr	r2, .LCPI1_0
	adds	r2, r2, #1
	lsrs	r2, r3
.LBB1_6:
	subs	r3, r2, r4
	lsrs	r2, r3, #26
	beq	.LBB1_1
	ldr	r4, .LCPI1_3
	ldrb	r2, [r4, r2]
	lsls	r5, r2
	adds	r4, r5, r3
	cmp	r4, #4
	blo	.LBB1_1
	movs	r4, #1
	lsls	r4, r2
	subs	r5, r4, #1
	lsrs	r6, r4, #1
	adds	r3, r3, r6
	subs	r3, r3, #4
	ands	r5, r3
	subs	r4, r4, #3
	cmp	r5, r4
	bhs	.LBB1_1
	lsrs	r3, r2
	adds	r0, r1, r2
	lsls	r0, r0, #23
	adds	r0, r0, r3
	movs	r1, #251
	lsls	r1, r1, #24
	adds	r0, r0, r1
	pop	{r4, r5, r6, r7, pc}
.LBB1_10:
	asrs	r3, r2, #31
	subs	r1, r3, r1
	adds	r1, #135
	movs	r5, #1
	lsls	r5, r1
	lsrs	r7, r5, #1
	adds	r4, r4, r7
	subs	r7, r5, #1
	ands	r7, r4
	subs	r5, r5, #3
	cmp	r7, r5
	bhs	.LBB1_1
	lsrs	r4, r1
	eors	r4, r3
	lsrs	r0, r2, #31
	orrs	r0, r6
	adds	r0, r0, r4
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI1_0:
	.long	2147483647
.LCPI1_1:
	.long	32767
.LCPI1_2:
	.long	4286578688
.LCPI1_3:
	.long	pitch
.Lfunc_end1:
	.size	ac_sigmoid, .Lfunc_end1-ac_sigmoid
	.cantunwind
	.fnend

	.globl	av_tanh
	.p2align	2
	.type	av_tanh,%function
	.code	16
	.thumb_func
av_tanh:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	ldr	r2, .LCPI2_0
	mov	r4, r0
	ands	r4, r2
	ldr	r2, .LCPI2_1
	adds	r5, r4, r2
	movs	r2, #0
	ldr	r6, .LCPI2_2
	cmp	r5, r6
	bls	.LBB2_6
	lsrs	r4, r4, #23
	cmp	r4, #128
	beq	.LBB2_3
	mvns	r5, r1
	lsrs	r5, r5, #31
	b	.LBB2_4
.LBB2_3:
	movs	r5, #2
.LBB2_4:
	movs	r6, #8
	subs	r6, r6, r5
	movs	r7, #1
	lsls	r7, r6
	lsrs	r3, r7, #1
	adds	r1, r3, r1
	rsbs	r3, r7, #0
	orrs	r3, r1
	adds	r3, r3, #1
	beq	.LBB2_6
	lsrs	r1, r6
	mvns	r2, r5
	adds	r2, r4, r2
	lsls	r2, r2, #23
	adds	r1, r1, r2
	ldr	r2, .LCPI2_0
	adds	r2, r2, #1
	ands	r0, r2
	orrs	r0, r1
	mov	r2, r0
.LBB2_6:
	mov	r0, r2
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI2_0:
	.long	2147483647
.LCPI2_1:
	.long	3212836864
.LCPI2_2:
	.long	4236247039
.Lfunc_end2:
	.size	av_tanh, .Lfunc_end2-av_tanh
	.cantunwind
	.fnend

	.globl	av_sigmoid
	.p2align	2
	.type	av_sigmoid,%function
	.code	16
	.thumb_func
av_sigmoid:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	mov	r2, r0
	ldr	r5, .LCPI3_0
	mov	r3, r0
	ands	r3, r5
	movs	r0, #191
	lsls	r0, r0, #24
	adds	r0, r3, r0
	lsrs	r4, r0, #26
	movs	r0, #0
	cmp	r4, #62
	bls	.LBB3_12
	ldr	r4, .LCPI3_1
	adds	r7, r3, r4
	lsrs	r3, r7, #23
	movs	r6, #63
	lsls	r6, r6, #24
	cmp	r2, #0
	bpl	.LBB3_9
	cmp	r7, r6
	blo	.LBB3_9
	movs	r0, #0
	cmp	r3, #126
	mov	r2, r0
	beq	.LBB3_5
	adds	r2, r3, #1
	movs	r6, #31
	ands	r6, r2
	adds	r2, r5, #1
	lsrs	r2, r6
.LBB3_5:
	subs	r2, r2, r1
	lsrs	r1, r2, #26
	beq	.LBB3_12
	ldr	r5, .LCPI3_2
	ldrb	r1, [r5, r1]
	lsls	r4, r1
	adds	r4, r4, r2
	cmp	r4, #2
	blo	.LBB3_12
	movs	r4, #1
	lsls	r4, r1
	rsbs	r5, r4, #0
	lsrs	r4, r4, #1
	adds	r2, r2, r4
	subs	r2, r2, #2
	orrs	r5, r2
	adds	r4, r5, #1
	beq	.LBB3_12
	lsrs	r2, r1
	adds	r0, r3, r1
	lsls	r0, r0, #23
	adds	r0, r0, r2
	movs	r1, #251
	lsls	r1, r1, #24
	b	.LBB3_11
.LBB3_9:
	asrs	r4, r2, #31
	subs	r3, r4, r3
	adds	r3, #135
	movs	r5, #1
	lsls	r5, r3
	lsrs	r7, r5, #1
	adds	r1, r7, r1
	rsbs	r5, r5, #0
	orrs	r5, r1
	adds	r5, r5, #1
	beq	.LBB3_12
	lsrs	r1, r3
	eors	r1, r4
	lsrs	r0, r2, #31
	orrs	r0, r6
.LBB3_11:
	adds	r0, r0, r1
.LBB3_12:
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI3_0:
	.long	2147483647
.LCPI3_1:
	.long	4286578688
.LCPI3_2:
	.long	pitch
.Lfunc_end3:
	.size	av_sigmoid, .Lfunc_end3-av_sigmoid
	.cantunwind
	.fnend

	.type	pitch,%object
	.section	.rodata,"a",%progbits
pitch:
	.ascii	"\000\003\004\004\005\005\005\005\006\006\006\006\006\006\006\006\007\007\007\007\007\007\007\007\007\007\007\007\007\007\007\007\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b"
	.size	pitch, 64

	.section	".note.GNU-stack","",%progbits
