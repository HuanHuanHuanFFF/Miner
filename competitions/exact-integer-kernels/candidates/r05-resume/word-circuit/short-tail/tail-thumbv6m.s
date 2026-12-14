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
	.globl	st_base
	.p2align	2
	.type	st_base,%function
	.code	16
	.thumb_func
st_base:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #16
	ldr	r1, .LCPI0_0
	ands	r1, r0
	lsrs	r2, r1, #4
	lsrs	r3, r0, #19
	movs	r4, #48
	ands	r4, r3
	ldr	r3, .LCPI0_1
	adds	r3, r3, r4
	ldrh	r4, [r3, #2]
	muls	r4, r2, r4
	lsrs	r2, r4, #12
	ldr	r4, [r3, #4]
	ldr	r3, [r3, #8]
	adds	r2, r2, r4
	lsrs	r2, r2, #6
	muls	r2, r1, r2
	lsrs	r1, r2, #10
	adds	r1, r1, r3
	lsrs	r1, r1, #6
	ldr	r2, .LCPI0_2
	mov	r3, r0
	ands	r3, r2
	adds	r2, r3, r2
	adds	r3, r2, #1
	lsls	r2, r3, #8
	adds	r2, #200
	subs	r1, r2, r1
	lsrs	r1, r1, #7
	str	r1, [sp, #8]
	lsls	r1, r1, #1
	lsls	r2, r3, #2
	adds	r2, r2, #1
	subs	r1, r2, r1
	movs	r2, #3
	muls	r2, r1, r2
	movs	r4, #10
	muls	r4, r3, r4
	str	r2, [sp]
	subs	r6, r4, r2
	lsrs	r4, r3, #8
	mov	r5, r4
	muls	r5, r4, r5
	uxtb	r7, r0
	muls	r7, r4, r7
	lsrs	r4, r7, #7
	adds	r7, r4, r5
	lsrs	r2, r7, #16
	str	r6, [sp, #4]
	muls	r2, r6, r2
	ldr	r6, .LCPI0_3
	muls	r6, r1, r6
	str	r0, [sp, #12]
	lsrs	r4, r0, #22
	movs	r5, #30
	ands	r4, r5
	eors	r5, r4
	lsls	r6, r5
	adds	r6, r2, r6
	uxth	r1, r7
	cmp	r5, #13
	blo	.LBB0_2
	ldr	r0, [sp, #4]
	lsrs	r0, r0, #12
	muls	r1, r0, r1
	lsrs	r0, r1, #4
	adds	r0, r6, r0
	adds	r0, #255
	b	.LBB0_6
.LBB0_2:
	lsls	r2, r7, #16
	muls	r3, r3, r3
	subs	r2, r3, r2
	ldr	r0, [sp, #4]
	lsrs	r3, r0, #14
	muls	r3, r2, r3
	lsrs	r2, r3, #18
	adds	r3, r2, r6
	beq	.LBB0_8
	lsrs	r2, r0, #16
	muls	r2, r1, r2
	uxth	r0, r0
	muls	r0, r1, r0
	lsrs	r0, r0, #16
	adds	r0, r0, r2
	adds	r3, r0, r3
	lsrs	r1, r7, #17
	mov	r0, r1
	muls	r0, r1, r0
	lsrs	r0, r0, #14
	ldr	r2, .LCPI0_4
	muls	r2, r0, r2
	lsrs	r0, r2, #16
	ldr	r2, [sp]
	lsrs	r2, r2, #4
	muls	r2, r0, r2
	lsrs	r2, r5
	cmp	r4, #22
	bne	.LBB0_5
	lsrs	r0, r2, #8
	muls	r1, r0, r1
	lsrs	r0, r1, #13
	ldr	r1, .LCPI0_5
	muls	r1, r0, r1
	lsrs	r0, r1, #16
	subs	r2, r2, r0
	adds	r3, #106
.LBB0_5:
	adds	r0, r2, r3
.LBB0_6:
	lsrs	r1, r0, #31
.LBB0_7:
	ldr	r0, .LCPI0_6
	ldr	r2, [sp, #12]
	ands	r2, r0
	ldr	r0, [sp, #8]
	adds	r0, r2, r0
	adds	r0, r0, r1
	ldr	r1, .LCPI0_7
	adds	r0, r0, r1
	add	sp, #16
	pop	{r4, r5, r6, r7, pc}
.LBB0_8:
	movs	r1, #0
	b	.LBB0_7
	.p2align	2
.LCPI0_0:
	.long	16383
.LCPI0_1:
	.long	rr
.LCPI0_2:
	.long	8388607
.LCPI0_3:
	.long	4294844416
.LCPI0_4:
	.long	19971
.LCPI0_5:
	.long	2353
.LCPI0_6:
	.long	4286578688
.LCPI0_7:
	.long	4278190079
.Lfunc_end0:
	.size	st_base, .Lfunc_end0-st_base
	.cantunwind
	.fnend

	.globl	st_pure
	.p2align	2
	.type	st_pure,%function
	.code	16
	.thumb_func
st_pure:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #16
	ldr	r1, .LCPI1_0
	ands	r1, r0
	lsrs	r2, r1, #4
	lsrs	r3, r0, #19
	movs	r4, #48
	ands	r4, r3
	ldr	r3, .LCPI1_1
	adds	r3, r3, r4
	ldrh	r4, [r3, #2]
	muls	r4, r2, r4
	lsrs	r2, r4, #12
	ldr	r4, [r3, #4]
	ldr	r3, [r3, #8]
	adds	r2, r2, r4
	lsrs	r2, r2, #6
	muls	r2, r1, r2
	lsrs	r1, r2, #10
	adds	r1, r1, r3
	lsrs	r1, r1, #6
	ldr	r2, .LCPI1_2
	mov	r3, r0
	ands	r3, r2
	adds	r2, r3, r2
	adds	r6, r2, #1
	lsls	r2, r6, #8
	adds	r2, #199
	subs	r2, r2, r1
	movs	r3, #126
	ands	r3, r2
	ldr	r1, .LCPI1_3
	ands	r1, r0
	ldr	r4, .LCPI1_4
	cmp	r3, #5
	bls	.LBB1_2
	adds	r0, r4, r1
	lsrs	r1, r2, #7
	adds	r0, r0, r1
	adds	r0, r0, #1
	add	sp, #16
	pop	{r4, r5, r6, r7, pc}
.LBB1_2:
	lsrs	r3, r0, #22
	movs	r5, #30
	ands	r3, r5
	str	r3, [sp, #8]
	eors	r5, r3
	lsls	r3, r6, #2
	adds	r3, r3, #1
	adds	r2, r2, #1
	lsrs	r2, r2, #7
	str	r2, [sp, #12]
	lsls	r2, r2, #1
	subs	r2, r3, r2
	ldr	r3, .LCPI1_5
	muls	r3, r2, r3
	lsls	r3, r5
	movs	r4, #10
	muls	r4, r6, r4
	movs	r7, #3
	muls	r7, r2, r7
	subs	r2, r4, r7
	uxtb	r0, r0
	lsrs	r4, r6, #8
	muls	r0, r4, r0
	lsrs	r0, r0, #7
	muls	r4, r4, r4
	adds	r0, r0, r4
	lsrs	r4, r0, #16
	muls	r4, r2, r4
	adds	r4, r4, r3
	uxth	r3, r0
	cmp	r5, #13
	blo	.LBB1_4
	lsrs	r0, r2, #12
	muls	r3, r0, r3
	lsrs	r0, r3, #4
	adds	r0, r4, r0
	adds	r0, #255
	lsrs	r0, r0, #31
	b	.LBB1_9
.LBB1_4:
	str	r4, [sp]
	lsls	r4, r0, #16
	str	r4, [sp, #4]
	muls	r6, r6, r6
	ldr	r4, [sp, #4]
	subs	r4, r6, r4
	lsrs	r6, r2, #14
	muls	r6, r4, r6
	lsrs	r6, r6, #18
	ldr	r4, [sp]
	adds	r4, r6, r4
	beq	.LBB1_8
	lsrs	r6, r2, #16
	muls	r6, r3, r6
	uxth	r2, r2
	muls	r2, r3, r2
	lsrs	r2, r2, #16
	adds	r2, r2, r6
	adds	r2, r2, r4
	lsrs	r3, r0, #17
	mov	r0, r3
	muls	r0, r3, r0
	lsrs	r0, r0, #14
	ldr	r4, .LCPI1_6
	muls	r4, r0, r4
	lsrs	r4, r4, #16
	lsrs	r0, r7, #4
	muls	r0, r4, r0
	lsrs	r0, r5
	ldr	r4, [sp, #8]
	cmp	r4, #22
	bne	.LBB1_7
	lsrs	r4, r0, #8
	muls	r3, r4, r3
	lsrs	r3, r3, #13
	ldr	r4, .LCPI1_7
	muls	r4, r3, r4
	lsrs	r3, r4, #16
	subs	r0, r0, r3
	adds	r2, #106
.LBB1_7:
	ldr	r3, .LCPI1_4
	adds	r0, r0, r2
	lsrs	r0, r0, #31
	b	.LBB1_10
.LBB1_8:
	movs	r0, #0
.LBB1_9:
	ldr	r3, .LCPI1_4
.LBB1_10:
	adds	r1, r1, r3
	ldr	r2, [sp, #12]
	adds	r1, r1, r2
	adds	r0, r1, r0
	add	sp, #16
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI1_0:
	.long	16383
.LCPI1_1:
	.long	rr
.LCPI1_2:
	.long	8388607
.LCPI1_3:
	.long	4286578688
.LCPI1_4:
	.long	4278190079
.LCPI1_5:
	.long	4294844416
.LCPI1_6:
	.long	19971
.LCPI1_7:
	.long	2353
.Lfunc_end1:
	.size	st_pure, .Lfunc_end1-st_pure
	.cantunwind
	.fnend

	.type	rr,%object
	.section	.rodata,"a",%progbits
	.p2align	2, 0x0
rr:
	.long	34032641
	.long	65510
	.long	2804515
	.long	171
	.long	134649861
	.long	262080
	.long	11192071
	.long	683
	.long	536594965
	.long	1047864
	.long	44730183
	.long	2733
	.long	2136263508
	.long	4183408
	.long	178686381
	.long	10949
	.size	rr, 64

	.section	".note.GNU-stack","",%progbits
