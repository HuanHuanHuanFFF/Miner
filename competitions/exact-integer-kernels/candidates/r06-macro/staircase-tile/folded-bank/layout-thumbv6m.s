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
	.globl	flat_sigmoid
	.p2align	2
	.type	flat_sigmoid,%function
	.code	16
	.thumb_func
flat_sigmoid:
	.fnstart
	ldr	r1, .LCPI0_0
	adds	r0, r0, r1
	lsrs	r1, r0, #13
	beq	.LBB0_2
	movs	r0, #0
	bx	lr
.LBB0_2:
	ldr	r1, .LCPI0_1
	muls	r1, r0, r1
	ldr	r2, .LCPI0_2
	adds	r1, r1, r2
	asrs	r1, r1, #25
	ldr	r2, .LCPI0_3
	adds	r1, r1, r2
	muls	r1, r0, r1
	ldr	r0, .LCPI0_4
	adds	r0, r1, r0
	lsrs	r0, r0, #21
	ldr	r1, .LCPI0_5
	adds	r0, r0, r1
	bx	lr
	.p2align	2
.LCPI0_0:
	.long	3236626432
.LCPI0_1:
	.long	4294830871
.LCPI0_2:
	.long	8982952
.LCPI0_3:
	.long	482278
.LCPI0_4:
	.long	232183
.LCPI0_5:
	.long	1059339166
.Lfunc_end0:
	.size	flat_sigmoid, .Lfunc_end0-flat_sigmoid
	.cantunwind
	.fnend

	.globl	bank_sigmoid
	.p2align	2
	.type	bank_sigmoid,%function
	.code	16
	.thumb_func
bank_sigmoid:
	.fnstart
	push	{r4, r5, r6, lr}
	ldr	r1, .LCPI1_0
	adds	r3, r0, r1
	lsrs	r2, r3, #23
	movs	r0, #0
	cmp	r2, #2
	bhi	.LBB1_4
	ldr	r4, .LCPI1_1
	mov	r1, r3
	ands	r1, r4
	lsrs	r5, r1, #13
	bne	.LBB1_4
	cmp	r3, r4
	bls	.LBB1_5
	cmp	r2, #5
	beq	.LBB1_5
.LBB1_4:
	pop	{r4, r5, r6, pc}
.LBB1_5:
	movs	r0, #20
	muls	r0, r2, r0
	ldr	r2, .LCPI1_2
	adds	r3, r2, r0
	adds	r6, r3, #4
	ldm	r6, {r4, r5, r6}
	ldr	r3, [r3, #16]
	muls	r5, r1, r5
	adds	r5, r5, r6
	lsrs	r6, r4, #19
	asrs	r5, r6
	ldr	r6, .LCPI1_3
	ands	r6, r4
	adds	r4, r5, r6
	muls	r4, r1, r4
	adds	r1, r4, r3
	lsrs	r1, r1, #21
	ldr	r0, [r2, r0]
	adds	r0, r1, r0
	pop	{r4, r5, r6, pc}
	.p2align	2
.LCPI1_0:
	.long	3236626432
.LCPI1_1:
	.long	8388607
.LCPI1_2:
	.long	bank
.LCPI1_3:
	.long	524287
.Lfunc_end1:
	.size	bank_sigmoid, .Lfunc_end1-bank_sigmoid
	.cantunwind
	.fnend

	.globl	flat_tanh
	.p2align	2
	.type	flat_tanh,%function
	.code	16
	.thumb_func
flat_tanh:
	.fnstart
	ldr	r2, .LCPI2_0
	mov	r1, r0
	ands	r1, r2
	ldr	r3, .LCPI2_1
	adds	r1, r1, r3
	lsrs	r3, r1, #13
	beq	.LBB2_2
	movs	r0, #0
	bx	lr
.LBB2_2:
	adds	r2, r2, #1
	ands	r0, r2
	ldr	r2, .LCPI2_2
	muls	r2, r1, r2
	ldr	r3, .LCPI2_3
	adds	r2, r2, r3
	asrs	r2, r2, #21
	ldr	r3, .LCPI2_4
	adds	r2, r2, r3
	muls	r2, r1, r2
	ldr	r1, .LCPI2_5
	adds	r1, r2, r1
	lsrs	r1, r1, #21
	adds	r0, r1, r0
	ldr	r1, .LCPI2_6
	adds	r0, r0, r1
	bx	lr
	.p2align	2
.LCPI2_0:
	.long	2147483647
.LCPI2_1:
	.long	3219849216
.LCPI2_2:
	.long	4294814253
.LCPI2_3:
	.long	966451
.LCPI2_4:
	.long	312860
.LCPI2_5:
	.long	845346
.LCPI2_6:
	.long	1065037382
.Lfunc_end2:
	.size	flat_tanh, .Lfunc_end2-flat_tanh
	.cantunwind
	.fnend

	.globl	bank_tanh
	.p2align	2
	.type	bank_tanh,%function
	.code	16
	.thumb_func
bank_tanh:
	.fnstart
	push	{r4, r5, r7, lr}
	ldr	r3, .LCPI3_0
	mov	r1, r0
	ands	r1, r3
	ldr	r2, .LCPI3_1
	adds	r4, r1, r2
	lsrs	r2, r4, #23
	movs	r1, #0
	cmp	r2, #2
	bhi	.LBB3_4
	ldr	r2, .LCPI3_3
	ands	r2, r4
	lsrs	r5, r2, #13
	bne	.LBB3_4
	ldr	r5, .LCPI3_2
	adds	r5, r5, #1
	ands	r4, r5
	movs	r5, #1
	lsls	r5, r5, #24
	cmp	r4, r5
	bne	.LBB3_4
	adds	r1, r3, #1
	ands	r0, r1
	ldr	r1, .LCPI3_4
	muls	r1, r2, r1
	ldr	r3, .LCPI3_5
	adds	r1, r1, r3
	asrs	r1, r1, #21
	ldr	r3, .LCPI3_6
	adds	r1, r1, r3
	muls	r1, r2, r1
	ldr	r2, .LCPI3_7
	adds	r1, r1, r2
	lsrs	r1, r1, #21
	adds	r0, r1, r0
	ldr	r1, .LCPI3_8
	adds	r1, r0, r1
.LBB3_4:
	mov	r0, r1
	pop	{r4, r5, r7, pc}
	.p2align	2
.LCPI3_0:
	.long	2147483647
.LCPI3_1:
	.long	3236626432
.LCPI3_2:
	.long	25165823
.LCPI3_3:
	.long	8388607
.LCPI3_4:
	.long	4294814253
.LCPI3_5:
	.long	966451
.LCPI3_6:
	.long	312860
.LCPI3_7:
	.long	845346
.LCPI3_8:
	.long	1065037382
.Lfunc_end3:
	.size	bank_tanh, .Lfunc_end3-bank_tanh
	.cantunwind
	.fnend

	.globl	integral_2mul_unsafe
	.p2align	2
	.type	integral_2mul_unsafe,%function
	.code	16
	.thumb_func
integral_2mul_unsafe:
	.fnstart
	ldr	r1, .LCPI4_0
	adds	r1, r0, r1
	lsrs	r2, r1, #12
	beq	.LBB4_2
	movs	r0, #0
	bx	lr
.LBB4_2:
	mov	r2, r1
	adds	r2, #32
	lsrs	r2, r2, #6
	lsls	r3, r2, #5
	subs	r0, r3, r0
	ldr	r3, .LCPI4_1
	adds	r0, r0, r3
	muls	r0, r2, r0
	lsls	r0, r0, #4
	ldr	r2, .LCPI4_2
	muls	r2, r1, r2
	adds	r0, r2, r0
	ldr	r1, .LCPI4_3
	adds	r0, r0, r1
	lsrs	r0, r0, #18
	ldr	r1, .LCPI4_4
	subs	r0, r1, r0
	bx	lr
	.p2align	2
.LCPI4_0:
	.long	1067053056
.LCPI4_1:
	.long	3227914240
.LCPI4_2:
	.long	921680
.LCPI4_3:
	.long	178847
.LCPI4_4:
	.long	1021379834
.Lfunc_end4:
	.size	integral_2mul_unsafe, .Lfunc_end4-integral_2mul_unsafe
	.cantunwind
	.fnend

	.globl	integral_exact
	.p2align	2
	.type	integral_exact,%function
	.code	16
	.thumb_func
integral_exact:
	.fnstart
	push	{r4, r5, r6, lr}
	ldr	r1, .LCPI5_0
	adds	r3, r0, r1
	lsrs	r1, r3, #12
	beq	.LBB5_2
	movs	r0, #0
	pop	{r4, r5, r6, pc}
.LBB5_2:
	ldr	r2, .LCPI5_1
	muls	r2, r3, r2
	ldr	r1, .LCPI5_2
	muls	r1, r3, r1
	movs	r4, #0
	cmp	r1, r2
	bhs	.LBB5_4
	mvns	r4, r4
.LBB5_4:
	ldr	r2, .LCPI5_3
	mov	r5, r2
	adds	r5, #107
	muls	r5, r3, r5
	lsrs	r5, r5, #16
	subs	r4, r4, r5
	ldr	r5, .LCPI5_4
	cmp	r1, r5
	bls	.LBB5_6
	subs	r4, r4, #1
.LBB5_6:
	mov	r5, r3
	adds	r5, #32
	lsrs	r5, r5, #6
	lsls	r6, r5, #5
	subs	r3, r3, r6
	muls	r3, r5, r3
	lsrs	r5, r3, #16
	subs	r0, r5, r0
	movs	r6, #3
	muls	r0, r6, r0
	adds	r0, r4, r0
	muls	r5, r2, r5
	uxth	r3, r3
	muls	r6, r3, r6
	adds	r4, r6, r5
	muls	r2, r3, r2
	lsrs	r3, r2, #16
	adds	r3, r4, r3
	lsrs	r4, r3, #16
	adds	r0, r0, r4
	lsls	r3, r3, #16
	uxth	r2, r2
	adds	r2, r3, r2
	ldr	r3, .LCPI5_7
	adds	r1, r1, r3
	cmp	r1, r2
	blo	.LBB5_8
	ldr	r1, .LCPI5_6
	adds	r0, r0, r1
	pop	{r4, r5, r6, pc}
.LBB5_8:
	ldr	r1, .LCPI5_5
	adds	r0, r0, r1
	pop	{r4, r5, r6, pc}
	.p2align	2
.LCPI5_0:
	.long	1067053056
.LCPI5_1:
	.long	57573
.LCPI5_2:
	.long	2215895269
.LCPI5_3:
	.long	33704
.LCPI5_4:
	.long	1364727834
.LCPI5_5:
	.long	2115187963
.LCPI5_6:
	.long	2115187962
.LCPI5_7:
	.long	2930239461
.Lfunc_end5:
	.size	integral_exact, .Lfunc_end5-integral_exact
	.cantunwind
	.fnend

	.type	bank,%object
	.section	.rodata,"a",%progbits
	.p2align	2, 0x0
bank:
	.long	1059339166
	.long	13589478
	.long	4294830871
	.long	8982952
	.long	232183
	.zero	20
	.zero	20
	.zero	20
	.zero	20
	.long	1065037382
	.long	11322908
	.long	4294814253
	.long	966451
	.long	845346
	.size	bank, 120

	.section	".note.GNU-stack","",%progbits
