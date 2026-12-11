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
	.globl	rc_regs
	.p2align	1
	.type	rc_regs,%function
	.code	16
	.thumb_func
rc_regs:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	lsrs	r4, r0, #23
	subs	r5, r4, #1
	sbcs	r4, r5
	lsls	r5, r4, #23
	movs	r4, #1
	lsls	r6, r4, #23
	subs	r6, r6, #1
	ands	r6, r0
	adds	r5, r5, r6
	lsrs	r6, r5, #15
	uxth	r7, r3
	muls	r6, r7, r6
	lsls	r5, r5, #1
	adds	r5, r5, #1
	muls	r2, r5, r2
	adds	r2, r2, r6
	uxth	r5, r5
	muls	r5, r7, r5
	lsrs	r5, r5, #16
	adds	r2, r5, r2
	lsls	r1, r1, #8
	subs	r2, r1, r2
	lsrs	r3, r3, #16
	adds	r1, r2, r3
	lsrs	r1, r1, #31
	mvns	r3, r3
	adds	r2, r2, r3
	lsrs	r2, r2, #31
	cmp	r2, r1
	beq	.LBB0_2
	movs	r0, #0
	mvns	r0, r0
	pop	{r4, r5, r6, r7, pc}
.LBB0_2:
	eors	r1, r4
	adds	r0, r1, r0
	pop	{r4, r5, r6, r7, pc}
.Lfunc_end0:
	.size	rc_regs, .Lfunc_end0-rc_regs
	.cantunwind
	.fnend

	.globl	rc_entry
	.p2align	1
	.type	rc_entry,%function
	.code	16
	.thumb_func
rc_entry:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #4
	mov	r1, r0
	ldr	r2, [r0]
	ldr	r0, [r0, #16]
	lsls	r3, r0, #31
	bne	.LBB1_4
	lsrs	r3, r2, #23
	subs	r4, r3, #1
	sbcs	r3, r4
	lsls	r4, r3, #23
	movs	r3, #1
	str	r3, [sp]
	lsls	r5, r3, #23
	subs	r5, r5, #1
	ands	r5, r2
	adds	r4, r4, r5
	lsrs	r5, r4, #15
	ldr	r6, [r1, #4]
	ldr	r7, [r1, #8]
	ldr	r1, [r1, #12]
	uxth	r3, r1
	muls	r5, r3, r5
	lsls	r4, r4, #1
	adds	r4, r4, #1
	muls	r7, r4, r7
	adds	r5, r5, r7
	uxth	r4, r4
	muls	r4, r3, r4
	lsrs	r3, r4, #16
	adds	r3, r3, r5
	lsls	r4, r6, #8
	subs	r3, r4, r3
	lsrs	r4, r1, #16
	adds	r1, r3, r4
	lsrs	r1, r1, #31
	mvns	r4, r4
	adds	r3, r3, r4
	lsrs	r3, r3, #31
	cmp	r3, r1
	beq	.LBB1_3
	movs	r1, #0
	mvns	r2, r1
	b	.LBB1_4
.LBB1_3:
	ldr	r3, [sp]
	eors	r1, r3
	adds	r2, r1, r2
.LBB1_4:
	movs	r1, #1
	lsls	r1, r1, #31
	ands	r0, r1
	orrs	r0, r2
	add	sp, #4
	pop	{r4, r5, r6, r7, pc}
.Lfunc_end1:
	.size	rc_entry, .Lfunc_end1-rc_entry
	.cantunwind
	.fnend

	.section	".note.GNU-stack","",%progbits
