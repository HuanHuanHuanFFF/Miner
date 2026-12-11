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
	push	{r4, r5, r7, lr}
	mov	r1, r0
	movs	r0, #129
	lsls	r0, r0, #23
	adds	r2, r1, r0
	movs	r0, #0
	lsrs	r3, r2, #23
	bne	.LBB0_4
	lsrs	r2, r2, #16
	lsls	r2, r2, #2
	ldr	r3, .LCPI0_0
	ldr	r2, [r3, r2]
	cmp	r2, #0
	beq	.LBB0_4
	movs	r3, #1
	lsls	r4, r3, #8
	lsrs	r5, r2, #23
	orrs	r5, r4
	uxth	r1, r1
	lsls	r3, r3, #15
	subs	r3, r3, r1
	muls	r3, r5, r3
	adds	r4, r3, r2
	lsls	r5, r5, #5
	lsls	r2, r2, #9
	lsrs	r2, r2, #8
	adds	r2, r5, r2
	adds	r2, r2, r3
	asrs	r2, r2, #10
	ldr	r3, .LCPI0_1
	adds	r1, r1, r3
	muls	r1, r2, r1
	asrs	r1, r1, #14
	subs	r1, r4, r1
	lsls	r2, r1, #24
	lsrs	r2, r2, #29
	beq	.LBB0_4
	movs	r0, #31
	lsls	r0, r0, #25
	lsrs	r1, r1, #8
	adds	r0, r1, r0
.LBB0_4:
	pop	{r4, r5, r7, pc}
	.p2align	2
.LCPI0_0:
	.long	bank
.LCPI0_1:
	.long	4294934528
.Lfunc_end0:
	.size	probe, .Lfunc_end0-probe
	.cantunwind
	.fnend

	.type	bank,%object
	.section	.rodata,"a",%progbits
	.p2align	2, 0x0
bank:
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	3003595045
	.long	0
	.long	0
	.long	0
	.long	2911184145
	.long	0
	.long	0
	.long	2843746640
	.long	0
	.long	0
	.long	0
	.long	0
	.long	2734804423
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	2609568617
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	2357548794
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	2232082343
	.long	2214712142
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	2013575258
	.long	0
	.long	0
	.long	0
	.long	0
	.long	1854167601
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	1275310070
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	873121223
	.long	0
	.long	0
	.long	0
	.long	780186986
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	646119193
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	260752551
	.long	0
	.long	0
	.long	0
	.long	0
	.size	bank, 512

	.section	".note.GNU-stack","",%progbits
