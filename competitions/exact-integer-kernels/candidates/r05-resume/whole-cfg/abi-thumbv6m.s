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
	.globl	before
	.p2align	2
	.type	before,%function
	.code	16
	.thumb_func
before:
	.fnstart
	push	{r4, lr}
	mov	r4, r2
	lsls	r2, r1, #24
	lsrs	r2, r2, #25
	beq	.LBB0_2
	mov	r0, r4
	pop	{r4, pc}
.LBB0_2:
	lsls	r2, r0, #9
	lsrs	r0, r0, #23
	uxtb	r3, r0
	subs	r3, #118
	ldr	r0, .LCPI0_0
	bl	cold_mt
	adds	r4, r0, r4
	mov	r0, r4
	pop	{r4, pc}
	.p2align	2
.LCPI0_0:
	.long	row
.Lfunc_end0:
	.size	before, .Lfunc_end0-before
	.cantunwind
	.fnend

	.globl	after
	.p2align	1
	.type	after,%function
	.code	16
	.thumb_func
after:
	.fnstart
	push	{r7, lr}
	lsls	r3, r1, #24
	lsrs	r3, r3, #25
	beq	.LBB1_2
	mov	r0, r2
	pop	{r7, pc}
.LBB1_2:
	movs	r3, #0
	bl	cold_finish
	mov	r2, r0
	mov	r0, r2
	pop	{r7, pc}
.Lfunc_end1:
	.size	after, .Lfunc_end1-after
	.cantunwind
	.fnend

	.section	".note.GNU-stack","",%progbits
