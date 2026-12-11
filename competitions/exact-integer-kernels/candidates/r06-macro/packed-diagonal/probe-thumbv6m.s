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
	.globl	ordinary17
	.p2align	1
	.type	ordinary17,%function
	.code	16
	.thumb_func
ordinary17:
	.fnstart
	muls	r0, r1, r0
	lsrs	r0, r0, #15
	bx	lr
.Lfunc_end0:
	.size	ordinary17, .Lfunc_end0-ordinary17
	.cantunwind
	.fnend

	.globl	negacyclic17
	.p2align	2
	.type	negacyclic17,%function
	.code	16
	.thumb_func
negacyclic17:
	.fnstart
	push	{r4, r5, r7, lr}
	lsrs	r3, r0, #16
	uxth	r2, r1
	mov	r4, r3
	muls	r4, r2, r4
	uxth	r0, r0
	muls	r2, r0, r2
	lsrs	r5, r2, #16
	adds	r4, r5, r4
	lsrs	r5, r4, #16
	lsrs	r1, r1, #16
	muls	r3, r1, r3
	adds	r3, r5, r3
	uxth	r4, r4
	muls	r0, r1, r0
	adds	r0, r4, r0
	lsrs	r1, r0, #16
	adds	r1, r3, r1
	lsls	r3, r0, #16
	ldr	r0, .LCPI1_0
	cmp	r3, r0
	beq	.LBB1_2
	mov	r0, r1
	b	.LBB1_3
.LBB1_2:
	adds	r0, r1, #1
.LBB1_3:
	lsrs	r1, r1, #2
	uxth	r2, r2
	adds	r2, r3, r2
	movs	r3, #1
	lsls	r3, r3, #16
	adds	r2, r2, r3
	cmp	r2, r1
	bhs	.LBB1_5
	subs	r0, r0, #1
.LBB1_5:
	lsls	r0, r0, #30
	lsrs	r0, r0, #15
	subs	r1, r2, r1
	lsrs	r1, r1, #17
	adds	r0, r0, r1
	pop	{r4, r5, r7, pc}
	.p2align	2
.LCPI1_0:
	.long	4294901760
.Lfunc_end1:
	.size	negacyclic17, .Lfunc_end1-negacyclic17
	.cantunwind
	.fnend

	.globl	gift_constant_exp
	.p2align	2
	.type	gift_constant_exp,%function
	.code	16
	.thumb_func
gift_constant_exp:
	.fnstart
	push	{r4, lr}
	lsrs	r2, r0, #15
	ldr	r3, .LCPI2_0
	cmp	r2, r3
	bne	.LBB2_4
	lsls	r1, r1, #1
	uxth	r1, r1
	movs	r2, #6
	mov	r3, r2
	muls	r3, r1, r3
	ldr	r4, .LCPI2_1
	ands	r0, r4
	muls	r2, r0, r2
	adds	r2, r1, r2
	lsrs	r1, r2, #16
	adds	r3, r1, r3
	lsrs	r3, r3, #2
	lsls	r2, r2, #16
	adds	r0, r2, r0
	ldr	r2, .LCPI2_2
	adds	r0, r0, r2
	adds	r2, r0, #2
	subs	r0, r2, r3
	lsrs	r0, r0, #17
	cmp	r2, r3
	bhs	.LBB2_3
	subs	r1, r1, #1
.LBB2_3:
	lsls	r1, r1, #30
	lsrs	r1, r1, #15
	adds	r0, r0, r1
	ldr	r1, .LCPI2_3
	subs	r0, r1, r0
	pop	{r4, pc}
.LBB2_4:
	movs	r0, #0
	pop	{r4, pc}
	.p2align	2
.LCPI2_0:
	.long	98512
.LCPI2_1:
	.long	32767
.LCPI2_2:
	.long	65534
.LCPI2_3:
	.long	1020940085
.Lfunc_end2:
	.size	gift_constant_exp, .Lfunc_end2-gift_constant_exp
	.cantunwind
	.fnend

	.globl	gift_row_exp
	.p2align	2
	.type	gift_row_exp,%function
	.code	16
	.thumb_func
gift_row_exp:
	.fnstart
	push	{r4, r5, r7, lr}
	lsrs	r3, r0, #15
	ldr	r4, .LCPI3_0
	cmp	r3, r4
	bne	.LBB3_3
	uxth	r3, r2
	lsls	r1, r1, #1
	uxth	r1, r1
	mov	r4, r3
	muls	r4, r1, r4
	ldr	r5, .LCPI3_1
	ands	r0, r5
	muls	r3, r0, r3
	lsrs	r5, r3, #16
	adds	r4, r5, r4
	lsrs	r5, r4, #16
	lsrs	r2, r2, #16
	muls	r1, r2, r1
	adds	r1, r5, r1
	uxth	r4, r4
	muls	r0, r2, r0
	adds	r0, r4, r0
	lsrs	r2, r0, #16
	adds	r1, r1, r2
	lsls	r2, r0, #16
	ldr	r0, .LCPI3_2
	cmp	r2, r0
	beq	.LBB3_4
	mov	r0, r1
	b	.LBB3_5
.LBB3_3:
	movs	r0, #0
	pop	{r4, r5, r7, pc}
.LBB3_4:
	adds	r0, r1, #1
.LBB3_5:
	lsrs	r1, r1, #2
	uxth	r3, r3
	adds	r2, r2, r3
	ldr	r3, .LCPI3_3
	adds	r2, r2, r3
	adds	r2, r2, #2
	cmp	r2, r1
	bhs	.LBB3_7
	subs	r0, r0, #1
.LBB3_7:
	lsls	r0, r0, #30
	lsrs	r0, r0, #15
	subs	r1, r2, r1
	lsrs	r1, r1, #17
	adds	r0, r1, r0
	ldr	r1, .LCPI3_4
	subs	r0, r1, r0
	pop	{r4, r5, r7, pc}
	.p2align	2
.LCPI3_0:
	.long	98512
.LCPI3_1:
	.long	32767
.LCPI3_2:
	.long	4294901760
.LCPI3_3:
	.long	65534
.LCPI3_4:
	.long	1020940085
.Lfunc_end3:
	.size	gift_row_exp, .Lfunc_end3-gift_row_exp
	.cantunwind
	.fnend

	.section	".note.GNU-stack","",%progbits
