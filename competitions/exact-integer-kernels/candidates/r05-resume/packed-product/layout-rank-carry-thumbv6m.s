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
	.globl	eik_tanh
	.p2align	2
	.type	eik_tanh,%function
	.code	16
	.thumb_func
eik_tanh:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	ldr	r1, .LCPI0_0
	mov	r2, r0
	ands	r2, r1
	ldr	r3, .LCPI0_1
	adds	r2, r2, r3
	lsrs	r3, r2, #19
	cmp	r3, #7
	bhs	.LBB0_4
	lsrs	r3, r2, #12
	lsls	r3, r3, #2
	ldr	r4, .LCPI0_2
	ldr	r3, [r4, r3]
	adds	r3, r3, r2
	lsrs	r5, r3, #12
	lsls	r4, r5, #3
	ldr	r6, .LCPI0_3
	ldr	r3, [r6, r4]
	ldr	r7, .LCPI0_4
	ands	r7, r3
	subs	r2, r2, r7
	adds	r4, r6, r4
	ldr	r6, [r4, #4]
	uxth	r4, r6
	muls	r4, r2, r4
	asrs	r2, r4, #20
	lsrs	r6, r6, #16
	adds	r2, r2, r6
	adds	r5, r2, r5
	lsrs	r6, r5, #3
	lsls	r6, r6, #2
	ldr	r7, .LCPI0_5
	ldr	r6, [r7, r6]
	lsls	r5, r5, #29
	lsrs	r5, r5, #27
	lsrs	r6, r5
	movs	r5, #15
	ands	r5, r6
	ldr	r6, .LCPI0_6
	bics	r6, r4
	lsrs	r3, r3, #27
	lsrs	r6, r3
	cmp	r5, r6
	bls	.LBB0_3
	adds	r2, r2, #1
.LBB0_3:
	ldr	r3, .LCPI0_7
	adds	r2, r2, r3
	adds	r1, r1, #1
	ands	r0, r1
	orrs	r0, r2
	pop	{r4, r5, r6, r7, pc}
.LBB0_4:
	movs	r0, #0
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI0_0:
	.long	2147483647
.LCPI0_1:
	.long	3216506880
.LCPI0_2:
	.long	disp
.LCPI0_3:
	.long	rows
.LCPI0_4:
	.long	8388607
.LCPI0_5:
	.long	dig
.LCPI0_6:
	.long	1048575
.LCPI0_7:
	.long	1065288566
