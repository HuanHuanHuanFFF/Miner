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
	.globl	probe
	.p2align	2
	.type	probe,%function
	.code	16
	.thumb_func
probe:
	.fnstart
	push	{r4, lr}
	movs	r1, #1
	lsls	r2, r1, #31
	mov	r3, r0
	bics	r3, r2
	ldr	r2, .LCPI0_0
	adds	r2, r3, r2
	lsrs	r2, r2, #23
	cmp	r2, #5
	bhs	.LBB0_2
	ldr	r3, .LCPI0_1
	mov	r4, r0
	ands	r4, r3
	adds	r3, r4, r3
	adds	r3, r3, #1
	lsls	r3, r2
	lsrs	r2, r3, #12
	ldr	r4, .LCPI0_2
	muls	r4, r2, r4
	lsls	r1, r1, #25
	adds	r1, r4, r1
	lsrs	r1, r1, #26
	ldr	r2, .LCPI0_3
	muls	r2, r1, r2
	adds	r2, r2, r3
	asrs	r0, r0, #31
	eors	r2, r0
	eors	r1, r0
	subs	r0, r1, r0
	lsls	r0, r0, #23
	adds	r0, r0, r2
	movs	r1, #127
	lsls	r1, r1, #23
	adds	r0, r0, r1
	pop	{r4, pc}
.LBB0_2:
	movs	r0, #0
	pop	{r4, pc}
	.p2align	2
.LCPI0_0:
	.long	3229614080
.LCPI0_1:
	.long	8388607
.LCPI0_2:
	.long	47274
.LCPI0_3:
	.long	4289152756
.Lfunc_end0:
	.size	probe, .Lfunc_end0-probe
	.cantunwind
	.fnend

	.section	".note.GNU-stack","",%progbits
