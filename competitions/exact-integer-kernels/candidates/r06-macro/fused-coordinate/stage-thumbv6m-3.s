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
	.globl	exp_p
	.p2align	2
	.type	exp_p,%function
	.code	16
	.thumb_func
exp_p:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #16
	mov	r1, r0
	movs	r0, #1
	lsls	r0, r0, #31
	mov	r2, r1
	bics	r2, r0
	movs	r0, #195
	lsls	r0, r0, #24
	adds	r2, r2, r0
	movs	r0, #0
	lsrs	r3, r2, #26
	bne	.LBB0_3
	lsrs	r2, r2, #19
	lsrs	r3, r1, #31
	lsls	r3, r3, #7
	orrs	r3, r2
	lsls	r3, r3, #3
	ldr	r4, .LCPI0_0
	ldr	r2, [r4, r3]
	str	r2, [sp]
	sxth	r5, r2
	muls	r5, r1, r5
	adds	r1, r4, r3
	ldr	r1, [r1, #4]
	adds	r3, r5, r1
	lsls	r1, r3, #6
	str	r0, [sp, #12]
	asrs	r0, r1, #16
	ldr	r5, .LCPI0_1
	eors	r5, r0
	lsrs	r3, r3, #24
	lsls	r4, r3, #2
	movs	r6, #12
	mov	r7, r4
	orrs	r7, r6
	ldr	r0, .LCPI0_2
	ldr	r7, [r0, r7]
	uxth	r2, r7
	mov	r0, r2
	muls	r0, r5, r0
	uxth	r3, r1
	muls	r2, r3, r2
	lsrs	r2, r2, #16
	adds	r2, r0, r2
	asrs	r0, r2, #16
	str	r0, [sp, #4]
	asrs	r1, r7, #16
	mov	r0, r1
	muls	r0, r5, r0
	bics	r4, r6
	str	r4, [sp, #8]
	ldr	r6, .LCPI0_2
	adds	r7, r6, r4
	ldr	r6, [r7, #8]
	adds	r0, r0, r6
	ldr	r4, [sp, #4]
	adds	r0, r0, r4
	ldr	r6, .LCPI0_3
	ands	r2, r6
	muls	r1, r3, r1
	adds	r1, r2, r1
	asrs	r1, r1, #16
	adds	r0, r0, r1
	uxth	r1, r0
	mov	r2, r5
	muls	r2, r1, r2
	muls	r1, r3, r1
	lsrs	r1, r1, #16
	adds	r1, r1, r2
	asrs	r2, r1, #16
	asrs	r0, r0, #16
	mov	r4, r5
	muls	r4, r0, r4
	ldr	r7, [r7, #4]
	adds	r4, r4, r7
	adds	r2, r4, r2
	ands	r1, r6
	muls	r0, r3, r0
	adds	r0, r1, r0
	asrs	r0, r0, #16
	adds	r0, r2, r0
	uxth	r1, r0
	mov	r2, r5
	muls	r2, r1, r2
	muls	r1, r3, r1
	lsrs	r1, r1, #16
	adds	r1, r1, r2
	asrs	r2, r1, #16
	asrs	r0, r0, #16
	muls	r5, r0, r5
	ldr	r4, .LCPI0_2
	ldr	r7, [sp, #8]
	ldr	r4, [r4, r7]
	adds	r4, r5, r4
	adds	r2, r4, r2
	ands	r1, r6
	muls	r3, r0, r3
	adds	r0, r1, r3
	asrs	r0, r0, #16
	adds	r1, r2, r0
	mov	r0, r1
	adds	r0, #136
	lsls	r0, r0, #24
	lsrs	r0, r0, #28
	ldr	r0, [sp, #12]
	beq	.LBB0_3
	ldr	r0, .LCPI0_4
	ldr	r2, [sp]
	ands	r2, r0
	lsrs	r0, r1, #7
	adds	r0, r0, #1
	lsrs	r0, r0, #1
	adds	r0, r0, r2
.LBB0_3:
	add	sp, #16
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI0_0:
	.long	he
.LCPI0_1:
	.long	4294934528
.LCPI0_2:
	.long	je
.LCPI0_3:
	.long	65472
.LCPI0_4:
	.long	4294901760
.Lfunc_end0:
	.size	exp_p, .Lfunc_end0-exp_p
	.cantunwind
	.fnend

	.globl	sigmoid_p
	.p2align	2
	.type	sigmoid_p,%function
	.code	16
	.thumb_func
sigmoid_p:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #28
	movs	r4, #1
	lsls	r1, r4, #31
	mov	r2, r0
	bics	r2, r1
	movs	r1, #195
	lsls	r1, r1, #24
	adds	r3, r2, r1
	movs	r1, #0
	lsrs	r3, r3, #26
	beq	.LBB1_1
	b	.LBB1_26
.LBB1_1:
	movs	r3, #255
	str	r3, [sp, #20]
	lsls	r3, r3, #3
	lsrs	r6, r0, #20
	ands	r6, r3
	ldr	r3, .LCPI1_0
	adds	r3, r3, r6
	ldr	r6, .LCPI1_1
	ldr	r6, [r3, r6]
	ldr	r7, .LCPI1_2
	ldr	r3, [r3, r7]
	muls	r2, r3, r2
	adds	r3, r6, r2
	lsrs	r5, r3, #24
	ldr	r2, .LCPI1_3
	ldrb	r2, [r2, r5]
	cmp	r2, #0
	bne	.LBB1_2
	b	.LBB1_26
.LBB1_2:
	str	r4, [sp, #24]
	str	r2, [sp, #8]
	str	r0, [sp, #16]
	str	r3, [sp, #12]
	lsls	r6, r3, #8
	asrs	r2, r6, #16
	ldr	r4, .LCPI1_4
	eors	r4, r2
	str	r5, [sp, #4]
	lsls	r0, r5, #4
	str	r0, [sp]
	ldr	r1, .LCPI1_5
	adds	r2, r1, r0
	ldr	r5, [r2, #12]
	asrs	r7, r5, #16
	mov	r1, r4
	muls	r1, r7, r1
	ldr	r3, [r2, #8]
	adds	r1, r1, r3
	uxth	r3, r5
	mov	r5, r4
	muls	r5, r3, r5
	uxth	r6, r6
	muls	r3, r6, r3
	lsrs	r3, r3, #16
	adds	r3, r3, r5
	asrs	r5, r3, #16
	adds	r1, r1, r5
	ldr	r0, [sp, #20]
	lsls	r5, r0, #8
	ands	r3, r5
	muls	r7, r6, r7
	adds	r3, r3, r7
	asrs	r3, r3, #16
	adds	r1, r1, r3
	uxth	r3, r1
	mov	r7, r4
	muls	r7, r3, r7
	muls	r3, r6, r3
	lsrs	r3, r3, #16
	adds	r3, r3, r7
	asrs	r7, r3, #16
	asrs	r1, r1, #16
	mov	r0, r4
	muls	r0, r1, r0
	ldr	r2, [r2, #4]
	adds	r0, r0, r2
	adds	r0, r0, r7
	ands	r3, r5
	muls	r1, r6, r1
	adds	r1, r3, r1
	asrs	r1, r1, #16
	adds	r0, r0, r1
	uxth	r1, r0
	mov	r2, r4
	muls	r2, r1, r2
	muls	r1, r6, r1
	lsrs	r1, r1, #16
	adds	r1, r1, r2
	asrs	r2, r1, #16
	asrs	r0, r0, #16
	muls	r4, r0, r4
	ldr	r3, .LCPI1_5
	ldr	r7, [sp]
	ldr	r3, [r3, r7]
	adds	r3, r4, r3
	adds	r2, r3, r2
	ands	r1, r5
	muls	r6, r0, r6
	adds	r0, r1, r6
	asrs	r0, r0, #16
	movs	r6, #7
	adds	r5, r2, r0
	cmp	r5, #0
	mov	r7, r6
	bge	.LBB1_4
	movs	r7, #8
.LBB1_4:
	movs	r1, #0
	ldr	r4, [sp, #16]
	cmp	r4, #0
	ldr	r3, [sp, #24]
	bmi	.LBB1_6
	mov	r3, r1
.LBB1_6:
	ldr	r0, [sp, #12]
	lsrs	r0, r0, #26
	cmp	r0, #8
	ldr	r2, [sp, #24]
	bhi	.LBB1_8
	mov	r2, r1
.LBB1_8:
	ands	r3, r2
	ldr	r0, [sp, #4]
	cmp	r0, #35
	bhs	.LBB1_10
	asrs	r6, r4, #31
	adds	r6, #8
.LBB1_10:
	ldr	r4, [sp, #8]
	cmp	r3, #0
	bne	.LBB1_12
	adds	r7, r6, r4
.LBB1_12:
	ldr	r2, [sp, #24]
	lsls	r2, r7
	lsrs	r0, r2, #1
	adds	r0, r5, r0
	adds	r0, #8
	subs	r2, r2, #1
	ands	r2, r0
	cmp	r2, #15
	bls	.LBB1_26
	movs	r0, #35
	lsls	r1, r0, #24
	cmp	r5, #0
	blt	.LBB1_15
	adds	r4, r4, #1
.LBB1_15:
	ldr	r6, [sp, #12]
	movs	r0, #63
	lsls	r2, r0, #24
	cmp	r6, r1
	mov	r1, r2
	blo	.LBB1_17
	movs	r0, #127
	lsls	r1, r0, #23
.LBB1_17:
	cmp	r3, #0
	beq	.LBB1_19
	lsls	r0, r4, #23
	subs	r1, r2, r0
.LBB1_19:
	ldr	r4, .LCPI1_6
	movs	r2, #1
	movs	r3, #0
	ldr	r0, [sp, #16]
	cmp	r0, #0
	mov	r0, r2
	bmi	.LBB1_21
	mov	r0, r3
.LBB1_21:
	cmp	r6, r4
	bhi	.LBB1_23
	mov	r2, r3
.LBB1_23:
	eors	r0, r2
	subs	r2, r7, #1
	lsrs	r5, r2
	adds	r2, r5, #1
	lsrs	r2, r2, #1
	cmp	r0, #0
	beq	.LBB1_25
	rsbs	r2, r2, #0
.LBB1_25:
	adds	r1, r2, r1
.LBB1_26:
	mov	r0, r1
	add	sp, #28
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI1_0:
	.long	ha
.LCPI1_1:
	.long	4294966324
.LCPI1_2:
	.long	4294966320
.LCPI1_3:
	.long	m
.LCPI1_4:
	.long	4294934528
.LCPI1_5:
	.long	ja
.LCPI1_6:
	.long	603979775
.Lfunc_end1:
	.size	sigmoid_p, .Lfunc_end1-sigmoid_p
	.cantunwind
	.fnend

	.globl	tanh_p
	.p2align	2
	.type	tanh_p,%function
	.code	16
	.thumb_func
tanh_p:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #28
	ldr	r1, .LCPI2_0
	mov	r2, r0
	ands	r2, r1
	movs	r1, #195
	lsls	r1, r1, #24
	adds	r1, r2, r1
	lsrs	r1, r1, #23
	movs	r4, #0
	cmp	r1, #6
	bls	.LBB2_1
	b	.LBB2_15
.LBB2_1:
	movs	r5, #1
	lsls	r1, r5, #23
	adds	r3, r2, r1
	lsrs	r1, r3, #23
	lsls	r1, r1, #3
	ldr	r2, .LCPI2_1
	adds	r1, r2, r1
	ldr	r2, .LCPI2_2
	ldr	r2, [r1, r2]
	muls	r2, r3, r2
	ldr	r3, .LCPI2_3
	ldr	r1, [r1, r3]
	adds	r2, r1, r2
	lsrs	r6, r2, #24
	ldr	r1, .LCPI2_4
	ldrb	r1, [r1, r6]
	cmp	r1, #0
	beq	.LBB2_15
	str	r5, [sp, #16]
	str	r1, [sp, #20]
	str	r4, [sp, #24]
	str	r0, [sp, #4]
	str	r2, [sp]
	lsls	r3, r2, #8
	asrs	r1, r3, #16
	ldr	r5, .LCPI2_5
	eors	r5, r1
	str	r6, [sp, #12]
	lsls	r0, r6, #4
	str	r0, [sp, #8]
	ldr	r1, .LCPI2_6
	adds	r1, r1, r0
	ldr	r4, [r1, #12]
	asrs	r6, r4, #16
	mov	r7, r5
	muls	r7, r6, r7
	ldr	r2, [r1, #8]
	adds	r2, r7, r2
	uxth	r4, r4
	mov	r7, r5
	muls	r7, r4, r7
	uxth	r3, r3
	muls	r4, r3, r4
	lsrs	r4, r4, #16
	adds	r7, r4, r7
	asrs	r4, r7, #16
	adds	r2, r2, r4
	movs	r4, #255
	lsls	r4, r4, #8
	ands	r7, r4
	muls	r6, r3, r6
	adds	r6, r7, r6
	asrs	r6, r6, #16
	adds	r2, r2, r6
	uxth	r6, r2
	mov	r7, r5
	muls	r7, r6, r7
	muls	r6, r3, r6
	lsrs	r6, r6, #16
	adds	r6, r6, r7
	asrs	r7, r6, #16
	asrs	r2, r2, #16
	mov	r0, r5
	muls	r0, r2, r0
	ldr	r1, [r1, #4]
	adds	r0, r0, r1
	adds	r0, r0, r7
	ands	r6, r4
	muls	r2, r3, r2
	adds	r1, r6, r2
	asrs	r1, r1, #16
	adds	r0, r0, r1
	uxth	r1, r0
	mov	r2, r5
	muls	r2, r1, r2
	muls	r1, r3, r1
	lsrs	r1, r1, #16
	adds	r1, r1, r2
	asrs	r2, r1, #16
	asrs	r0, r0, #16
	muls	r5, r0, r5
	ldr	r6, .LCPI2_6
	ldr	r7, [sp, #8]
	ldr	r6, [r6, r7]
	adds	r5, r5, r6
	adds	r2, r5, r2
	ands	r1, r4
	muls	r3, r0, r3
	adds	r0, r1, r3
	asrs	r0, r0, #16
	adds	r2, r2, r0
	cmp	r2, #0
	bge	.LBB2_4
	movs	r3, #8
	b	.LBB2_5
.LBB2_4:
	movs	r3, #7
.LBB2_5:
	ldr	r0, [sp, #12]
	cmp	r0, #35
	ldr	r4, [sp, #24]
	ldr	r5, [sp, #20]
	blo	.LBB2_7
	adds	r3, r5, #6
.LBB2_7:
	ldr	r1, [sp, #16]
	lsls	r1, r3
	lsrs	r0, r1, #1
	adds	r0, r2, r0
	adds	r0, #8
	subs	r1, r1, #1
	ands	r1, r0
	cmp	r1, #15
	bls	.LBB2_15
	movs	r0, #35
	lsls	r4, r0, #24
	cmp	r2, #0
	blt	.LBB2_10
	adds	r5, r5, #1
.LBB2_10:
	lsls	r0, r5, #23
	movs	r1, #63
	lsls	r1, r1, #24
	subs	r1, r1, r0
	subs	r0, r3, #1
	lsrs	r2, r0
	adds	r0, r2, #1
	lsrs	r0, r0, #1
	rsbs	r3, r0, #0
	movs	r2, #127
	lsls	r2, r2, #23
	ldr	r5, [sp]
	cmp	r5, r4
	blo	.LBB2_12
	mov	r0, r3
.LBB2_12:
	ldr	r3, .LCPI2_0
	blo	.LBB2_14
	mov	r1, r2
.LBB2_14:
	adds	r2, r3, #1
	ldr	r3, [sp, #4]
	ands	r3, r2
	orrs	r3, r1
	adds	r4, r0, r3
.LBB2_15:
	mov	r0, r4
	add	sp, #28
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI2_0:
	.long	2147483647
.LCPI2_1:
	.long	ha
.LCPI2_2:
	.long	4294966320
.LCPI2_3:
	.long	4294966324
.LCPI2_4:
	.long	m
.LCPI2_5:
	.long	4294934528
.LCPI2_6:
	.long	ja
.Lfunc_end2:
	.size	tanh_p, .Lfunc_end2-tanh_p
	.cantunwind
	.fnend

	.type	he,%object
	.section	.rodata,"a",%progbits
	.p2align	2, 0x0
he:
	.long	1056964620
	.long	2852126720
	.long	1056964620
	.long	2852126720
	.long	1056964620
	.long	2852126720
	.long	1056964620
	.long	2852126720
	.long	1056964620
	.long	2852126720
	.long	1056964620
	.long	2852126720
	.long	1056964620
	.long	2852126720
	.long	1056964620
	.long	2852126720
	.long	1056964620
	.long	2852126720
	.long	1056964620
	.long	2852126720
	.long	1056964620
	.long	2852126720
	.long	1056964620
	.long	2852126720
	.long	1056964620
	.long	2852126720
	.long	1056964620
	.long	2852126720
	.long	1056964620
	.long	2852126720
	.long	1056964620
	.long	2852126720
	.long	1056964632
	.long	3355443200
	.long	1056964632
	.long	3355443200
	.long	1056964632
	.long	3355443200
	.long	1056964632
	.long	3355443200
	.long	1056964632
	.long	3355443200
	.long	1056964632
	.long	3355443200
	.long	1056964632
	.long	3355443200
	.long	1056964632
	.long	3355443200
	.long	1056964632
	.long	3355443200
	.long	1056964632
	.long	3355443200
	.long	1056964632
	.long	3355443200
	.long	1056964632
	.long	3355443200
	.long	1056964632
	.long	3355443200
	.long	1056964632
	.long	3355443200
	.long	1056964632
	.long	3355443200
	.long	1056964632
	.long	3355443200
	.long	1056964656
	.long	4160749568
	.long	1056964656
	.long	4160749568
	.long	1056964656
	.long	4160749568
	.long	1056964656
	.long	4160749568
	.long	1056964656
	.long	4160749568
	.long	1056964656
	.long	4160749568
	.long	1056964656
	.long	4160749568
	.long	1056964656
	.long	4160749568
	.long	1056964656
	.long	4160749568
	.long	1056964656
	.long	4160749568
	.long	1056964656
	.long	4160749568
	.long	1056964656
	.long	4160749568
	.long	1056964656
	.long	4160749568
	.long	1056964656
	.long	4160749568
	.long	1056964656
	.long	4160749568
	.long	1056964656
	.long	4160749568
	.long	1056964704
	.long	1073741824
	.long	1056964704
	.long	1073741824
	.long	1056964704
	.long	1073741824
	.long	1056964704
	.long	1073741824
	.long	1056964704
	.long	1073741824
	.long	1056964704
	.long	1073741824
	.long	1065353312
	.long	3135925766
	.long	1065353312
	.long	3135925766
	.long	1065353312
	.long	3135925766
	.long	1065353312
	.long	3135925766
	.long	1065353312
	.long	3135925766
	.long	1065353312
	.long	3135925766
	.long	1065353312
	.long	3135925766
	.long	1065353312
	.long	3135925766
	.long	1065353312
	.long	3135925766
	.long	1065353312
	.long	3135925766
	.long	1065353408
	.long	451571206
	.long	1065353408
	.long	451571206
	.long	1065353408
	.long	451571206
	.long	1065353408
	.long	451571206
	.long	1065353408
	.long	451571206
	.long	1065353408
	.long	451571206
	.long	1065353408
	.long	451571206
	.long	1065353408
	.long	451571206
	.long	1065353408
	.long	451571206
	.long	1065353408
	.long	451571206
	.long	1065353408
	.long	451571206
	.long	1065353408
	.long	451571206
	.long	1065353408
	.long	451571206
	.long	1065353408
	.long	451571206
	.long	1065353408
	.long	451571206
	.long	1065353408
	.long	451571206
	.long	1065353600
	.long	2062183942
	.long	1073742208
	.long	4124367884
	.long	1073742208
	.long	4124367884
	.long	1073742208
	.long	4124367884
	.long	1073742208
	.long	4124367884
	.long	1073742208
	.long	4124367884
	.long	1073742208
	.long	4124367884
	.long	1073742208
	.long	4124367884
	.long	1073742208
	.long	4124367884
	.long	1073742208
	.long	4124367884
	.long	1073742208
	.long	4124367884
	.long	1073742208
	.long	4124367884
	.long	1082130816
	.long	1891584530
	.long	1082130816
	.long	1891584530
	.long	1082130816
	.long	1891584530
	.long	1082130816
	.long	1891584530
	.long	1082131200
	.long	1891584530
	.long	1082131200
	.long	1891584530
	.long	1082131200
	.long	1891584530
	.long	1090519808
	.long	3953768473
	.long	1090519808
	.long	3953768473
	.long	1090519808
	.long	3953768473
	.long	1090519808
	.long	3953768473
	.long	1090519808
	.long	3953768473
	.long	1090519808
	.long	3953768473
	.long	1098908416
	.long	1720985119
	.long	1098908416
	.long	1720985119
	.long	1098908416
	.long	1720985119
	.long	1098908416
	.long	1720985119
	.long	1098908416
	.long	1720985119
	.long	1107297024
	.long	3783169061
	.long	1107297024
	.long	3783169061
	.long	1107297792
	.long	1635685413
	.long	1107297792
	.long	1635685413
	.long	1115686400
	.long	3697869355
	.long	1115686400
	.long	3697869355
	.long	1115686400
	.long	3697869355
	.long	1124075008
	.long	1465086001
	.long	1124075008
	.long	1465086001
	.long	1124075008
	.long	1465086001
	.long	1132463616
	.long	3527269943
	.long	1132463616
	.long	3527269943
	.long	1140852224
	.long	1294486589
	.long	1140852224
	.long	1294486589
	.long	1140852224
	.long	1294486589
	.long	1149240832
	.long	3356670531
	.long	1149240832
	.long	3356670531
	.long	1149240832
	.long	3356670531
	.long	1057030132
	.long	1442840576
	.long	1057030132
	.long	1442840576
	.long	1057030132
	.long	1442840576
	.long	1057030132
	.long	1442840576
	.long	1057030132
	.long	1442840576
	.long	1057030132
	.long	1442840576
	.long	1057030132
	.long	1442840576
	.long	1057030132
	.long	1442840576
	.long	1057030132
	.long	1442840576
	.long	1057030132
	.long	1442840576
	.long	1057030132
	.long	1442840576
	.long	1057030132
	.long	1442840576
	.long	1057030132
	.long	1442840576
	.long	1057030132
	.long	1442840576
	.long	1057030132
	.long	1442840576
	.long	1057030132
	.long	1442840576
	.long	1057030120
	.long	939524096
	.long	1057030120
	.long	939524096
	.long	1057030120
	.long	939524096
	.long	1057030120
	.long	939524096
	.long	1057030120
	.long	939524096
	.long	1057030120
	.long	939524096
	.long	1057030120
	.long	939524096
	.long	1057030120
	.long	939524096
	.long	1057030120
	.long	939524096
	.long	1057030120
	.long	939524096
	.long	1057030120
	.long	939524096
	.long	1057030120
	.long	939524096
	.long	1057030120
	.long	939524096
	.long	1057030120
	.long	939524096
	.long	1057030120
	.long	939524096
	.long	1057030120
	.long	939524096
	.long	1057030096
	.long	134217728
	.long	1057030096
	.long	134217728
	.long	1057030096
	.long	134217728
	.long	1057030096
	.long	134217728
	.long	1057030096
	.long	134217728
	.long	1057030096
	.long	134217728
	.long	1057030096
	.long	134217728
	.long	1057030096
	.long	134217728
	.long	1057030096
	.long	134217728
	.long	1057030096
	.long	134217728
	.long	1057030096
	.long	134217728
	.long	1057030096
	.long	134217728
	.long	1057030096
	.long	134217728
	.long	1057030096
	.long	134217728
	.long	1057030096
	.long	134217728
	.long	1057030096
	.long	134217728
	.long	1057030048
	.long	3221225472
	.long	1057030048
	.long	3221225472
	.long	1057030048
	.long	3221225472
	.long	1057030048
	.long	3221225472
	.long	1057030048
	.long	3221225472
	.long	1057030048
	.long	3221225472
	.long	1048641440
	.long	1159041530
	.long	1048641440
	.long	1159041530
	.long	1048641440
	.long	1159041530
	.long	1048641440
	.long	1159041530
	.long	1048641440
	.long	1159041530
	.long	1048641440
	.long	1159041530
	.long	1048641440
	.long	1159041530
	.long	1048641440
	.long	1159041530
	.long	1048641440
	.long	1159041530
	.long	1048641440
	.long	1159041530
	.long	1048641344
	.long	3843396090
	.long	1048641344
	.long	3843396090
	.long	1048641344
	.long	3843396090
	.long	1048641344
	.long	3843396090
	.long	1048641344
	.long	3843396090
	.long	1048641344
	.long	3843396090
	.long	1048641344
	.long	3843396090
	.long	1048641344
	.long	3843396090
	.long	1048641344
	.long	3843396090
	.long	1048641344
	.long	3843396090
	.long	1048641344
	.long	3843396090
	.long	1048641344
	.long	3843396090
	.long	1048641344
	.long	3843396090
	.long	1048641344
	.long	3843396090
	.long	1048641344
	.long	3843396090
	.long	1048641344
	.long	3843396090
	.long	1048641152
	.long	2232783354
	.long	1040252544
	.long	170599412
	.long	1040252544
	.long	170599412
	.long	1040252544
	.long	170599412
	.long	1040252544
	.long	170599412
	.long	1040252544
	.long	170599412
	.long	1040252544
	.long	170599412
	.long	1040252544
	.long	170599412
	.long	1040252544
	.long	170599412
	.long	1040252544
	.long	170599412
	.long	1040252544
	.long	170599412
	.long	1040252544
	.long	170599412
	.long	1031863936
	.long	2403382766
	.long	1031863936
	.long	2403382766
	.long	1031863936
	.long	2403382766
	.long	1031863936
	.long	2403382766
	.long	1031863552
	.long	2403382766
	.long	1031863552
	.long	2403382766
	.long	1031863552
	.long	2403382766
	.long	1023474944
	.long	341198823
	.long	1023474944
	.long	341198823
	.long	1023474944
	.long	341198823
	.long	1023474944
	.long	341198823
	.long	1023474944
	.long	341198823
	.long	1023474944
	.long	341198823
	.long	1015086336
	.long	2573982177
	.long	1015086336
	.long	2573982177
	.long	1015086336
	.long	2573982177
	.long	1015086336
	.long	2573982177
	.long	1015086336
	.long	2573982177
	.long	1006697728
	.long	511798235
	.long	1006697728
	.long	511798235
	.long	1006696960
	.long	2659281883
	.long	1006696960
	.long	2659281883
	.long	998308352
	.long	597097941
	.long	998308352
	.long	597097941
	.long	998308352
	.long	597097941
	.long	989919744
	.long	2829881295
	.long	989919744
	.long	2829881295
	.long	989919744
	.long	2829881295
	.long	981531136
	.long	767697353
	.long	981531136
	.long	767697353
	.long	973142528
	.long	3000480707
	.long	973142528
	.long	3000480707
	.long	973142528
	.long	3000480707
	.long	964753920
	.long	938296765
	.long	964753920
	.long	938296765
	.long	964753920
	.long	938296765
	.size	he, 2048

	.type	ha,%object
	.section	.rodata.str4.4,"aMS",%progbits,4
	.p2align	2, 0x0
ha:
	.long	2
	.long	2264924160
	.long	4
	.long	201326592
	.long	8
	.long	335544320
	.long	16
	.long	536870912
	.long	32
	.long	805306368
	.long	64
	.long	1073741824
	.long	128
	.long	1073741824
	.long	256
	.long	0
	.size	ha, 64

	.type	je,%object
	.section	.rodata,"a",%progbits
	.p2align	2, 0x0
je:
	.long	80716032
	.long	46420827
	.long	483555
	.long	3358
	.long	127623784
	.long	47398072
	.long	493734
	.long	3429
	.long	175519032
	.long	48395889
	.long	504128
	.long	3501
	.long	224422564
	.long	49414713
	.long	514741
	.long	3575
	.long	274355607
	.long	50454984
	.long	525578
	.long	3650
	.long	325339833
	.long	51517156
	.long	536642
	.long	3727
	.long	377397372
	.long	52601688
	.long	547939
	.long	3805
	.long	430550819
	.long	53709051
	.long	559474
	.long	3885
	.long	484823246
	.long	54839727
	.long	571252
	.long	3967
	.long	540238207
	.long	55994205
	.long	583278
	.long	4051
	.long	596819757
	.long	57172988
	.long	595557
	.long	4136
	.long	654592454
	.long	58376585
	.long	608095
	.long	4223
	.long	713581374
	.long	59605521
	.long	620896
	.long	4312
	.long	773812121
	.long	60860329
	.long	633967
	.long	4403
	.long	835310836
	.long	62141552
	.long	647314
	.long	4495
	.long	898104215
	.long	63449747
	.long	660941
	.long	4590
	.long	962219511
	.long	64785482
	.long	674855
	.long	4686
	.long	1027684553
	.long	66149338
	.long	689062
	.long	4785
	.long	1094527756
	.long	67541904
	.long	703568
	.long	4886
	.long	1162778133
	.long	68963787
	.long	718379
	.long	4989
	.long	1232465308
	.long	70415603
	.long	733502
	.long	5094
	.long	1303619527
	.long	71897983
	.long	748944
	.long	5201
	.long	1376271676
	.long	73411569
	.long	764711
	.long	5310
	.long	1450453287
	.long	74957019
	.long	780809
	.long	5422
	.long	1526196559
	.long	76535004
	.long	797247
	.long	5536
	.long	1603534369
	.long	78146209
	.long	814030
	.long	5653
	.long	1682500283
	.long	79791332
	.long	831167
	.long	5772
	.long	1763128577
	.long	81471088
	.long	848665
	.long	5893
	.long	1845454246
	.long	83186206
	.long	866531
	.long	6018
	.long	1929513024
	.long	84937431
	.long	884773
	.long	6144
	.long	2015341396
	.long	86725522
	.long	903399
	.long	6274
	.long	2102976615
	.long	88551255
	.long	922417
	.long	6406
	.long	2169970183
	.long	45207712
	.long	470918
	.long	3270
	.long	2215652096
	.long	46159419
	.long	480832
	.long	3339
	.long	2262295699
	.long	47131160
	.long	490954
	.long	3409
	.long	2309921236
	.long	48123359
	.long	501290
	.long	3481
	.long	2358549380
	.long	49136445
	.long	511843
	.long	3554
	.long	2408201236
	.long	50170859
	.long	522618
	.long	3629
	.long	2458898356
	.long	51227049
	.long	533620
	.long	3706
	.long	2510662746
	.long	52305474
	.long	544854
	.long	3784
	.long	2563516872
	.long	53406601
	.long	556324
	.long	3863
	.long	2617483675
	.long	54530910
	.long	568035
	.long	3945
	.long	2672586581
	.long	55678887
	.long	579994
	.long	4028
	.long	2728849505
	.long	56851031
	.long	592204
	.long	4112
	.long	2786296869
	.long	58047851
	.long	604671
	.long	4199
	.long	2844953606
	.long	59269867
	.long	617400
	.long	4287
	.long	2904845177
	.long	60517608
	.long	630397
	.long	4378
	.long	2965997578
	.long	61791616
	.long	643668
	.long	4470
	.long	3028437350
	.long	63092445
	.long	657219
	.long	4564
	.long	3092191595
	.long	64420658
	.long	671055
	.long	4660
	.long	3157287987
	.long	65776833
	.long	685182
	.long	4758
	.long	3223754778
	.long	67161558
	.long	699606
	.long	4858
	.long	3291620819
	.long	68575434
	.long	714334
	.long	4961
	.long	3360915567
	.long	70019074
	.long	729372
	.long	5065
	.long	3431669098
	.long	71493106
	.long	744727
	.long	5172
	.long	3503912123
	.long	72998169
	.long	760404
	.long	5281
	.long	3577675998
	.long	74534917
	.long	776412
	.long	5392
	.long	3652992740
	.long	76104015
	.long	792757
	.long	5505
	.long	3729895039
	.long	77706147
	.long	809446
	.long	5621
	.long	3808416276
	.long	79342006
	.long	826487
	.long	5739
	.long	3888590530
	.long	81012303
	.long	843886
	.long	5860
	.long	3970452602
	.long	82717763
	.long	861651
	.long	5984
	.long	4054038023
	.long	84459125
	.long	879791
	.long	6110
	.long	4139383072
	.long	86237147
	.long	898312
	.long	6238
	.size	je, 1024

	.type	ja,%object
	.p2align	2, 0x0
ja:
	.long	0
	.long	0
	.long	0
	.long	0
	.long	3220635777
	.long	2146304432
	.long	4294181472
	.long	4294792917
	.long	2682990059
	.long	1072105089
	.long	4294313294
	.long	4294880447
	.long	3754354385
	.long	1070536952
	.long	4294053478
	.long	4294880956
	.long	2411945649
	.long	534225428
	.long	4294381367
	.long	4294924463
	.long	2945542390
	.long	532925424
	.long	4294253483
	.long	4294924883
	.long	3477711678
	.long	531370980
	.long	4294126977
	.long	4294925382
	.long	4008200529
	.long	529565090
	.long	4294002086
	.long	4294925959
	.long	2268379596
	.long	263755609
	.long	4294423169
	.long	4294946954
	.long	2531570803
	.long	262606640
	.long	4294362681
	.long	4294947317
	.long	2793552922
	.long	261337816
	.long	4294303335
	.long	4294947715
	.long	3054207276
	.long	259951524
	.long	4294245234
	.long	4294948147
	.long	3313417675
	.long	258450353
	.long	4294188477
	.long	4294948610
	.long	3571070614
	.long	256837084
	.long	4294133154
	.long	4294949104
	.long	3827055460
	.long	255114675
	.long	4294079355
	.long	4294949625
	.long	4081264626
	.long	253286257
	.long	4294027161
	.long	4294950173
	.long	2166796865
	.long	125677557
	.long	4294471971
	.long	4294959021
	.long	2291970877
	.long	124662339
	.long	4294447589
	.long	4294959318
	.long	2416105588
	.long	123599257
	.long	4294424113
	.long	4294959625
	.long	2539154049
	.long	122490152
	.long	4294401571
	.long	4294959941
	.long	2661071182
	.long	121336919
	.long	4294379990
	.long	4294960265
	.long	2781813824
	.long	120141500
	.long	4294359390
	.long	4294960595
	.long	2901340780
	.long	118905878
	.long	4294339790
	.long	4294960931
	.long	3019612852
	.long	117632070
	.long	4294321206
	.long	4294961272
	.long	3136592873
	.long	116322119
	.long	4294303650
	.long	4294961616
	.long	3252245731
	.long	114978091
	.long	4294287130
	.long	4294961963
	.long	3366538389
	.long	113602065
	.long	4294271653
	.long	4294962311
	.long	3479439891
	.long	112196129
	.long	4294257221
	.long	4294962660
	.long	3590921375
	.long	110762376
	.long	4294243835
	.long	4294963008
	.long	3700956066
	.long	109302892
	.long	4294231491
	.long	4294963354
	.long	3809519276
	.long	107819759
	.long	4294220183
	.long	4294963699
	.long	3916588389
	.long	106315041
	.long	4294209904
	.long	4294964040
	.long	4022142845
	.long	104790785
	.long	4294200643
	.long	4294964377
	.long	4126164121
	.long	103249014
	.long	4294192386
	.long	4294964710
	.long	4228635701
	.long	101691724
	.long	4294185119
	.long	4294965037
	.long	0
	.long	0
	.long	0
	.long	0
	.long	4161061018
	.long	4196428902
	.long	793813
	.long	1624
	.long	4063318003
	.long	4198021130
	.long	798223
	.long	1317
	.long	3967171320
	.long	4199621263
	.long	801723
	.long	1018
	.long	3872627973
	.long	4201227506
	.long	804338
	.long	727
	.long	3779693194
	.long	4202838113
	.long	806093
	.long	444
	.long	3688370496
	.long	4204451390
	.long	807013
	.long	171
	.long	3598661724
	.long	4206065696
	.long	807128
	.long	4294967203
	.long	3510567110
	.long	4207679447
	.long	806464
	.long	4294966948
	.long	3424085332
	.long	4209291117
	.long	805052
	.long	4294966703
	.long	3339213567
	.long	4210899236
	.long	802920
	.long	4294966469
	.long	3255947557
	.long	4212502395
	.long	800099
	.long	4294966244
	.long	3174281663
	.long	4214099248
	.long	796619
	.long	4294966029
	.long	3094208929
	.long	4215688506
	.long	792511
	.long	4294965825
	.long	3015721142
	.long	4217268944
	.long	787806
	.long	4294965631
	.long	2938808896
	.long	4218839398
	.long	782533
	.long	4294965447
	.long	2863461649
	.long	4220398764
	.long	776725
	.long	4294965274
	.long	2789667788
	.long	4221946001
	.long	770410
	.long	4294965110
	.long	2717414689
	.long	4223480128
	.long	763620
	.long	4294964957
	.long	2646688774
	.long	4225000222
	.long	756384
	.long	4294964813
	.long	2577475576
	.long	4226505423
	.long	748732
	.long	4294964679
	.long	2509759794
	.long	4227994924
	.long	740692
	.long	4294964554
	.long	2443525350
	.long	4229467980
	.long	732292
	.long	4294964439
	.long	2378755449
	.long	4230923899
	.long	723560
	.long	4294964333
	.long	2315432631
	.long	4232362044
	.long	714524
	.long	4294964236
	.long	2253538825
	.long	4233781831
	.long	705208
	.long	4294964147
	.long	2193055404
	.long	4235182730
	.long	695640
	.long	4294964067
	.long	2133963235
	.long	4236564257
	.long	685843
	.long	4294963995
	.long	4152485450
	.long	4180884666
	.long	1351682
	.long	4294960565
	.long	4039747748
	.long	4183567734
	.long	1331315
	.long	4294960451
	.long	3929672637
	.long	4186209741
	.long	1310630
	.long	4294960352
	.long	3822218751
	.long	4188810092
	.long	1289668
	.long	4294960267
	.long	3717344173
	.long	4191368277
	.long	1268472
	.long	4294960196
	.long	3615006515
	.long	4193883867
	.long	1247080
	.long	4294960137
	.long	3515162997
	.long	4196356506
	.long	1225530
	.long	4294960090
	.long	3417770524
	.long	4198785916
	.long	1203858
	.long	4294960055
	.long	3322785756
	.long	4201171886
	.long	1182097
	.long	4294960031
	.long	3230165176
	.long	4203514272
	.long	1160281
	.long	4294960018
	.long	3139865153
	.long	4205812994
	.long	1138439
	.long	4294960014
	.long	3051842009
	.long	4208068030
	.long	1116601
	.long	4294960020
	.long	2966052070
	.long	4210279416
	.long	1094795
	.long	4294960035
	.long	2882451729
	.long	4212447242
	.long	1073045
	.long	4294960058
	.long	2800997487
	.long	4214571644
	.long	1051377
	.long	4294960089
	.long	2721646012
	.long	4216652810
	.long	1029813
	.long	4294960128
	.long	2644354179
	.long	4218690969
	.long	1008374
	.long	4294960173
	.long	2569079112
	.long	4220686391
	.long	987080
	.long	4294960224
	.long	2495778226
	.long	4222639386
	.long	965950
	.long	4294960282
	.long	2424409264
	.long	4224550298
	.long	945001
	.long	4294960345
	.long	2354930329
	.long	4226419505
	.long	924248
	.long	4294960413
	.long	2287299916
	.long	4228247414
	.long	903706
	.long	4294960485
	.long	2221476944
	.long	4230034461
	.long	883389
	.long	4294960562
	.long	2157420780
	.long	4231781107
	.long	863308
	.long	4294960643
	.long	4190182523
	.long	4172008378
	.long	1686949
	.long	4294954158
	.long	4068897448
	.long	4175343014
	.long	1647797
	.long	4294954333
	.long	3950908035
	.long	4178599878
	.long	1609179
	.long	4294954514
	.long	3836137048
	.long	4181780051
	.long	1571110
	.long	4294954700
	.long	3724508353
	.long	4184884648
	.long	1533605
	.long	4294954890
	.long	3615946940
	.long	4187914809
	.long	1496676
	.long	4294955084
	.long	3510378954
	.long	4190871696
	.long	1460335
	.long	4294955281
	.long	3407731711
	.long	4193756495
	.long	1424589
	.long	4294955481
	.long	3307933722
	.long	4196570406
	.long	1389448
	.long	4294955684
	.long	3210914707
	.long	4199314644
	.long	1354918
	.long	4294955888
	.long	3116605604
	.long	4201990437
	.long	1321003
	.long	4294956094
	.long	3024938585
	.long	4204599019
	.long	1287708
	.long	4294956301
	.long	2935847060
	.long	4207141633
	.long	1255036
	.long	4294956509
	.long	2849265685
	.long	4209619526
	.long	1222987
	.long	4294956717
	.long	2765130362
	.long	4212033946
	.long	1191563
	.long	4294956925
	.long	2683378243
	.long	4214386143
	.long	1160764
	.long	4294957133
	.long	2603947730
	.long	4216677364
	.long	1130587
	.long	4294957341
	.long	2526778468
	.long	4218908853
	.long	1101031
	.long	4294957547
	.long	2451811347
	.long	4221081850
	.long	1072094
	.long	4294957753
	.long	2378988490
	.long	4223197588
	.long	1043771
	.long	4294957957
	.long	2308253252
	.long	4225257291
	.long	1016059
	.long	4294958160
	.long	2239550207
	.long	4227262176
	.long	988952
	.long	4294958361
	.long	2172825141
	.long	4229213449
	.long	962446
	.long	4294958560
	.long	4216050083
	.long	4167257316
	.long	1873068
	.long	4294950218
	.long	4090196166
	.long	4170952560
	.long	1822420
	.long	4294950608
	.long	3967987236
	.long	4174547676
	.long	1772936
	.long	4294950994
	.long	3849324321
	.long	4178044974
	.long	1724600
	.long	4294951374
	.long	3734110748
	.long	4181446739
	.long	1677399
	.long	4294951749
	.long	3622252113
	.long	4184755222
	.long	1631315
	.long	4294952120
	.long	3513656246
	.long	4187972644
	.long	1586335
	.long	4294952484
	.long	3408233185
	.long	4191101194
	.long	1542440
	.long	4294952844
	.long	3305895136
	.long	4194143027
	.long	1499614
	.long	4294953197
	.long	3206556448
	.long	4197100264
	.long	1457840
	.long	4294953545
	.long	3110133570
	.long	4199974992
	.long	1417101
	.long	4294953887
	.long	3016545020
	.long	4202769261
	.long	1377378
	.long	4294954223
	.long	2925711352
	.long	4205485086
	.long	1338654
	.long	4294954552
	.long	2837555114
	.long	4208124448
	.long	1300910
	.long	4294954876
	.long	2752000815
	.long	4210689287
	.long	1264128
	.long	4294955194
	.long	2668974891
	.long	4213181510
	.long	1228290
	.long	4294955505
	.long	2588405662
	.long	4215602987
	.long	1193378
	.long	4294955811
	.long	2510223302
	.long	4217955550
	.long	1159372
	.long	4294956110
	.long	2434359797
	.long	4220240993
	.long	1126255
	.long	4294956403
	.long	2360748910
	.long	4222461077
	.long	1094008
	.long	4294956690
	.long	2289326146
	.long	4224617523
	.long	1062613
	.long	4294956971
	.long	2220028713
	.long	4226712016
	.long	1032052
	.long	4294957246
	.long	2152795486
	.long	4228746207
	.long	1002307
	.long	4294957515
	.long	4175133944
	.long	4166476120
	.long	1946718
	.long	4294948260
	.long	4048570546
	.long	4170312899
	.long	1890382
	.long	4294948774
	.long	3925788103
	.long	4174038538
	.long	1835571
	.long	4294949276
	.long	3806676989
	.long	4177656052
	.long	1782250
	.long	4294949767
	.long	3691130556
	.long	4181168386
	.long	1730384
	.long	4294950246
	.long	3579045069
	.long	4184578416
	.long	1679939
	.long	4294950714
	.long	3470319633
	.long	4187888951
	.long	1630882
	.long	4294951171
	.long	3364856130
	.long	4191102733
	.long	1583179
	.long	4294951617
	.long	3262559150
	.long	4194222438
	.long	1536798
	.long	4294952053
	.long	3163335927
	.long	4197250678
	.long	1491707
	.long	4294952477
	.long	3067096274
	.long	4200189999
	.long	1447873
	.long	4294952891
	.long	2973752521
	.long	4203042886
	.long	1405266
	.long	4294953295
	.long	2883219451
	.long	4205811762
	.long	1363856
	.long	4294953689
	.long	2795414237
	.long	4208498989
	.long	1323611
	.long	4294954072
	.long	2710256388
	.long	4211106869
	.long	1284503
	.long	4294954446
	.long	2627667683
	.long	4213637647
	.long	1246503
	.long	4294954811
	.long	2547572119
	.long	4216093509
	.long	1209581
	.long	4294955166
	.long	2469895848
	.long	4218476584
	.long	1173711
	.long	4294955512
	.long	2394567126
	.long	4220788948
	.long	1138864
	.long	4294955848
	.long	2321516256
	.long	4223032621
	.long	1105014
	.long	4294956176
	.long	2250675535
	.long	4225209571
	.long	1072135
	.long	4294956495
	.long	2181979203
	.long	4227321713
	.long	1040201
	.long	4294956806
	.long	2115363388
	.long	4229370912
	.long	1009187
	.long	4294957109
	.long	4101532119
	.long	4167750669
	.long	1958136
	.long	4294947510
	.long	3976253950
	.long	4171608088
	.long	1899641
	.long	4294948083
	.long	3854775276
	.long	4175350222
	.long	1842841
	.long	4294948640
	.long	3736982489
	.long	4178980414
	.long	1787690
	.long	4294949183
	.long	3622765283
	.long	4182501918
	.long	1734144
	.long	4294949710
	.long	3512016560
	.long	4185917900
	.long	1682158
	.long	4294950223
	.long	3404632344
	.long	4189231437
	.long	1631690
	.long	4294950722
	.long	3300511692
	.long	4192445522
	.long	1582698
	.long	4294951207
	.long	3199556617
	.long	4195563067
	.long	1535141
	.long	4294951679
	.long	3101671998
	.long	4198586901
	.long	1488979
	.long	4294952137
	.long	3006765508
	.long	4201519775
	.long	1444173
	.long	4294952583
	.long	2914747528
	.long	4204364363
	.long	1400686
	.long	4294953016
	.long	2825531081
	.long	4207123266
	.long	1358480
	.long	4294953437
	.long	2739031750
	.long	4209799010
	.long	1317519
	.long	4294953846
	.long	2655167608
	.long	4212394049
	.long	1277769
	.long	4294954244
	.long	2573859152
	.long	4214910771
	.long	1239194
	.long	4294954630
	.long	2495029226
	.long	4217351493
	.long	1201762
	.long	4294955006
	.long	2418602963
	.long	4219718467
	.long	1165440
	.long	4294955370
	.long	2344507715
	.long	4222013882
	.long	1130196
	.long	4294955725
	.long	2272672991
	.long	4224239864
	.long	1096000
	.long	4294956069
	.long	2203030395
	.long	4226398477
	.long	1062822
	.long	4294956403
	.long	2135513566
	.long	4228491727
	.long	1030631
	.long	4294956728
	.long	4140116238
	.long	4166075828
	.long	1998801
	.long	4294946790
	.long	4013203181
	.long	4170012451
	.long	1938205
	.long	4294947402
	.long	3890166759
	.long	4173829702
	.long	1879418
	.long	4294947997
	.long	3770889392
	.long	4177531148
	.long	1822389
	.long	4294948574
	.long	3655257017
	.long	4181120254
	.long	1767067
	.long	4294949135
	.long	3543158984
	.long	4184600383
	.long	1713402
	.long	4294949679
	.long	3434487956
	.long	4187974802
	.long	1661346
	.long	4294950207
	.long	3329139816
	.long	4191246679
	.long	1610852
	.long	4294950720
	.long	3227013569
	.long	4194419095
	.long	1561874
	.long	4294951218
	.long	3128011256
	.long	4197495035
	.long	1514368
	.long	4294951701
	.long	3032037857
	.long	4200477401
	.long	1468291
	.long	4294952171
	.long	2939001213
	.long	4203369007
	.long	1423600
	.long	4294952626
	.long	2848811938
	.long	4206172586
	.long	1380255
	.long	4294953068
	.long	2761383335
	.long	4208890789
	.long	1338216
	.long	4294953497
	.long	2676631324
	.long	4211526190
	.long	1297445
	.long	4294953913
	.long	2594474357
	.long	4214081287
	.long	1257904
	.long	4294954317
	.long	2514833347
	.long	4216558504
	.long	1219557
	.long	4294954709
	.long	2437631597
	.long	4218960192
	.long	1182369
	.long	4294955089
	.long	2362794724
	.long	4221288634
	.long	1146304
	.long	4294955458
	.long	2290250596
	.long	4223546044
	.long	1111330
	.long	4294955816
	.long	2219929260
	.long	4225734571
	.long	1077415
	.long	4294956164
	.long	2151762881
	.long	4227856301
	.long	1044526
	.long	4294956501
	.long	4171371356
	.long	4164859215
	.long	2025266
	.long	4294946360
	.long	4043267726
	.long	4168847499
	.long	1963414
	.long	4294946995
	.long	3919091158
	.long	4172713966
	.long	1903437
	.long	4294947610
	.long	3798721692
	.long	4176462310
	.long	1845280
	.long	4294948208
	.long	3682043007
	.long	4180096115
	.long	1788887
	.long	4294948787
	.long	3568942310
	.long	4183618857
	.long	1734207
	.long	4294949349
	.long	3459310234
	.long	4187033910
	.long	1681187
	.long	4294949894
	.long	3353040733
	.long	4190344544
	.long	1629778
	.long	4294950423
	.long	3250030983
	.long	4193553933
	.long	1579932
	.long	4294950936
	.long	3150181285
	.long	4196665154
	.long	1531601
	.long	4294951434
	.long	3053394973
	.long	4199681194
	.long	1484740
	.long	4294951916
	.long	2959578320
	.long	4202604948
	.long	1439306
	.long	4294952384
	.long	2868640452
	.long	4205439224
	.long	1395254
	.long	4294952838
	.long	2780493260
	.long	4208186748
	.long	1352544
	.long	4294953279
	.long	2695051319
	.long	4210850160
	.long	1311135
	.long	4294953706
	.long	2612231806
	.long	4213432023
	.long	1270987
	.long	4294954120
	.long	2531954421
	.long	4215934823
	.long	1232063
	.long	4294954521
	.long	2454141310
	.long	4218360969
	.long	1194326
	.long	4294954911
	.long	2378716996
	.long	4220712799
	.long	1157740
	.long	4294955289
	.long	2305608301
	.long	4222992579
	.long	1122269
	.long	4294955655
	.long	2234744279
	.long	4225202507
	.long	1087881
	.long	4294956010
	.long	2166056151
	.long	4227344716
	.long	1054542
	.long	4294956355
	.long	4198954470
	.long	4163875246
	.long	2044443
	.long	4294946082
	.long	4069885771
	.long	4167901060
	.long	1981775
	.long	4294946729
	.long	3944780862
	.long	4171803464
	.long	1921021
	.long	4294947358
	.long	3823518228
	.long	4175586228
	.long	1862123
	.long	4294947967
	.long	3705980065
	.long	4179253007
	.long	1805025
	.long	4294948557
	.long	3592052171
	.long	4182807346
	.long	1749672
	.long	4294949130
	.long	3481623831
	.long	4186252681
	.long	1696011
	.long	4294949686
	.long	3374587718
	.long	4189592345
	.long	1643990
	.long	4294950224
	.long	3270839784
	.long	4192829569
	.long	1593560
	.long	4294950746
	.long	3170279164
	.long	4195967486
	.long	1544673
	.long	4294951252
	.long	3072808076
	.long	4199009134
	.long	1497281
	.long	4294951743
	.long	2978331733
	.long	4201957458
	.long	1451340
	.long	4294952219
	.long	2886758245
	.long	4204815313
	.long	1406804
	.long	4294952681
	.long	2797998535
	.long	4207585469
	.long	1363631
	.long	4294953128
	.long	2711966253
	.long	4210270609
	.long	1321780
	.long	4294953562
	.long	2628577692
	.long	4212873338
	.long	1281211
	.long	4294953982
	.long	2547751707
	.long	4215396177
	.long	1241883
	.long	4294954390
	.long	2469409640
	.long	4217841574
	.long	1203760
	.long	4294954785
	.long	2393475239
	.long	4220211900
	.long	1166805
	.long	4294955168
	.long	2319874591
	.long	4222509455
	.long	1130982
	.long	4294955540
	.long	2248536045
	.long	4224736469
	.long	1096257
	.long	4294955900
	.long	2179390145
	.long	4226895103
	.long	1062595
	.long	4294956249
	.long	4224739129
	.long	4163007609
	.long	2059931
	.long	4294945880
	.long	4094818080
	.long	4167063801
	.long	1996672
	.long	4294946536
	.long	3968890618
	.long	4170995427
	.long	1935352
	.long	4294947173
	.long	3846834094
	.long	4174806304
	.long	1875911
	.long	4294947790
	.long	3728529620
	.long	4178500135
	.long	1818293
	.long	4294948388
	.long	3613861954
	.long	4182080508
	.long	1762442
	.long	4294948968
	.long	3502719387
	.long	4185550904
	.long	1708304
	.long	4294949530
	.long	3394993635
	.long	4188914693
	.long	1655826
	.long	4294950075
	.long	3290579737
	.long	4192175148
	.long	1604958
	.long	4294950603
	.long	3189375951
	.long	4195335436
	.long	1555650
	.long	4294951115
	.long	3091283654
	.long	4198398632
	.long	1507855
	.long	4294951612
	.long	2996207252
	.long	4201367713
	.long	1461527
	.long	4294952093
	.size	ja, 4096

	.type	m,%object
m:
	.ascii	"\000\006\005\005\004\004\004\004\003\003\003\003\003\003\003\003\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\000\003\003\003\003\003\003\003\003\003\003\003\003\003\003\003\003\003\003\003\003\003\003\003\003\003\003\003\004\004\004\004\004\004\004\004\004\004\004\004\004\004\004\004\004\004\004\004\004\004\004\004\005\005\005\005\005\005\005\005\005\005\005\005\005\005\005\005\005\005\005\005\005\005\005\006\006\006\006\006\006\006\006\006\006\006\006\006\006\006\006\006\006\006\006\006\006\006\007\007\007\007\007\007\007\007\007\007\007\007\007\007\007\007\007\007\007\007\007\007\007\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\t\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\013\013\013\013\013\013\013\013\013\013\013\013\013\013\013\013\013\013\013\013\013\013\f\f\f\f\f\f\f\f\f\f\f\f"
	.size	m, 256

	.section	".note.GNU-stack","",%progbits
