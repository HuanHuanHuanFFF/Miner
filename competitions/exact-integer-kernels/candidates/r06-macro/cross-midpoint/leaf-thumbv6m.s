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
	.globl	cm_cell
	.p2align	1
	.type	cm_cell,%function
	.code	16
	.thumb_func
cm_cell:
	.fnstart
	push	{r4, r5, r7, lr}
	subs	r3, r2, #1
	movs	r4, #1
	uxtb	r5, r0
	muls	r5, r2, r5
	subs	r1, r1, r5
	lsrs	r2, r3, #1
	bics	r3, r4
	adds	r1, r1, r2
	cmp	r1, r3
	bls	.LBB0_2
	movs	r0, #0
.LBB0_2:
	pop	{r4, r5, r7, pc}
.Lfunc_end0:
	.size	cm_cell, .Lfunc_end0-cm_cell
	.cantunwind
	.fnend

	.globl	cm_sigmoid
	.p2align	2
	.type	cm_sigmoid,%function
	.code	16
	.thumb_func
cm_sigmoid:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #8
	mov	r7, r2
	mov	r4, r1
	mov	r2, r0
	ldr	r5, .LCPI1_0
	movs	r0, #0
	ands	r1, r5
	beq	.LBB1_5
	str	r2, [sp]
	str	r0, [sp, #4]
	movs	r5, #1
	lsls	r6, r5, #30
	cmp	r3, #32
	bhs	.LBB1_3
	mov	r2, r7
	lsrs	r2, r3
	adds	r6, r2, r6
.LBB1_3:
	ldr	r0, .LCPI1_0
	adds	r0, r0, r1
	adds	r0, r0, #1
	muls	r0, r6, r0
	lsrs	r1, r4, #23
	adds	r1, r1, r3
	movs	r2, #22
	subs	r1, r2, r1
	movs	r2, #31
	ands	r2, r1
	lsls	r7, r2
	ldr	r1, [sp]
	asrs	r1, r1, #31
	ands	r1, r7
	subs	r0, r1, r0
	asrs	r2, r0, #31
	mov	r3, r2
	eors	r3, r0
	lsrs	r1, r0, #31
	lsrs	r0, r6, #1
	subs	r0, r1, r0
	adds	r0, r0, r3
	lsls	r3, r5, #25
	adds	r3, r0, r3
	ldr	r0, .LCPI1_1
	cmp	r3, r0
	ldr	r0, [sp, #4]
	blo	.LBB1_5
	adds	r0, r1, r4
	mvns	r1, r3
	lsrs	r1, r1, #31
	eors	r2, r1
	adds	r0, r0, r2
.LBB1_5:
	add	sp, #8
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI1_0:
	.long	8388607
.LCPI1_1:
	.long	67108865
.Lfunc_end1:
	.size	cm_sigmoid, .Lfunc_end1-cm_sigmoid
	.cantunwind
	.fnend

	.globl	cm_tanh
	.p2align	2
	.type	cm_tanh,%function
	.code	16
	.thumb_func
cm_tanh:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	ldr	r4, .LCPI2_0
	movs	r0, #0
	ands	r4, r1
	beq	.LBB2_8
	lsrs	r5, r1, #23
	uxtb	r5, r5
	movs	r6, #150
	subs	r7, r6, r5
	movs	r5, #31
	subs	r6, r7, r3
	blo	.LBB2_3
	ands	r6, r5
	mov	r5, r2
	lsls	r5, r6
	b	.LBB2_4
.LBB2_3:
	subs	r6, r3, r7
	ands	r6, r5
	mov	r5, r2
	lsrs	r5, r6
.LBB2_4:
	movs	r6, #1
	lsls	r6, r6, #30
	cmp	r3, #32
	bhs	.LBB2_6
	lsrs	r2, r3
	adds	r6, r2, r6
.LBB2_6:
	ldr	r2, .LCPI2_1
	subs	r2, r2, r4
	muls	r2, r6, r2
	subs	r3, r2, r5
	asrs	r2, r3, #31
	mov	r4, r2
	eors	r4, r3
	lsrs	r3, r3, #31
	lsrs	r5, r6, #1
	subs	r5, r3, r5
	adds	r4, r5, r4
	ldr	r5, .LCPI2_2
	adds	r4, r4, r5
	ldr	r5, .LCPI2_3
	cmp	r4, r5
	blo	.LBB2_8
	adds	r0, r3, r1
	mvns	r1, r4
	lsrs	r1, r1, #31
	eors	r2, r1
	adds	r0, r0, r2
.LBB2_8:
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI2_0:
	.long	8388607
.LCPI2_1:
	.long	4286578688
.LCPI2_2:
	.long	167772162
.LCPI2_3:
	.long	335544325
.Lfunc_end2:
	.size	cm_tanh, .Lfunc_end2-cm_tanh
	.cantunwind
	.fnend

	.globl	cm_exp
	.p2align	2
	.type	cm_exp,%function
	.code	16
	.thumb_func
cm_exp:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	mov	r3, r0
	ldr	r6, .LCPI3_0
	movs	r0, #0
	ands	r6, r1
	beq	.LBB3_4
	movs	r5, #1
	lsls	r4, r5, #25
	cmp	r3, #0
	bmi	.LBB3_5
	ldr	r3, .LCPI3_1
	subs	r6, r3, r6
	muls	r6, r2, r6
	asrs	r3, r6, #31
	mov	r7, r3
	eors	r7, r6
	lsrs	r6, r6, #31
	lsrs	r2, r2, #1
	subs	r2, r6, r2
	adds	r2, r2, r7
	lsls	r5, r5, #24
	adds	r2, r2, r5
	cmp	r2, r4
	bls	.LBB3_4
	adds	r0, r6, r1
	mvns	r1, r2
	lsrs	r1, r1, #31
	eors	r3, r1
	adds	r0, r0, r3
.LBB3_4:
	pop	{r4, r5, r6, r7, pc}
.LBB3_5:
	lsls	r3, r1, #30
	lsls	r2, r2, #23
	subs	r3, r2, r3
	asrs	r2, r3, #31
	mov	r5, r2
	eors	r5, r3
	lsrs	r3, r3, #31
	adds	r5, r5, r3
	movs	r6, #225
	lsls	r6, r6, #24
	adds	r5, r5, r6
	cmp	r5, r4
	bls	.LBB3_4
	adds	r0, r3, r1
	mvns	r1, r5
	lsrs	r1, r1, #31
	eors	r2, r1
	adds	r0, r0, r2
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI3_0:
	.long	8388607
.LCPI3_1:
	.long	4286578688
.Lfunc_end3:
	.size	cm_exp, .Lfunc_end3-cm_exp
	.cantunwind
	.fnend

	.section	".note.GNU-stack","",%progbits
