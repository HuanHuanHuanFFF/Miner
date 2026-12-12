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
	sub	sp, #20
	mov	r1, r0
	movs	r0, #1
	lsls	r0, r0, #31
	mov	r2, r1
	bics	r2, r0
	ldr	r0, .LCPI0_0
	adds	r5, r2, r0
	movs	r0, #0
	lsrs	r2, r5, #25
	beq	.LBB0_1
	b	.LBB0_3
.LBB0_1:
	lsls	r2, r1, #13
	asrs	r4, r2, #16
	str	r0, [sp, #16]
	ldr	r3, .LCPI0_1
	eors	r3, r4
	lsrs	r0, r5, #19
	lsrs	r1, r1, #31
	lsls	r1, r1, #6
	orrs	r1, r0
	movs	r0, #20
	muls	r0, r1, r0
	ldr	r1, .LCPI0_2
	adds	r0, r1, r0
	str	r0, [sp, #12]
	ldr	r4, [r0, #16]
	asrs	r1, r4, #16
	mov	r5, r3
	muls	r5, r1, r5
	ldr	r6, [r0, #12]
	adds	r5, r5, r6
	uxth	r4, r4
	mov	r6, r3
	muls	r6, r4, r6
	uxth	r0, r2
	muls	r4, r0, r4
	lsrs	r4, r4, #16
	adds	r6, r4, r6
	asrs	r4, r6, #16
	adds	r5, r5, r4
	movs	r4, #7
	lsls	r2, r4, #13
	ands	r6, r2
	str	r2, [sp, #4]
	mov	r4, r0
	muls	r1, r0, r1
	adds	r1, r6, r1
	asrs	r1, r1, #16
	adds	r1, r5, r1
	uxth	r5, r1
	mov	r6, r3
	muls	r6, r5, r6
	muls	r5, r0, r5
	lsrs	r5, r5, #16
	adds	r5, r5, r6
	asrs	r6, r5, #16
	asrs	r1, r1, #16
	mov	r7, r3
	muls	r7, r1, r7
	adds	r6, r6, r7
	ands	r5, r2
	muls	r1, r0, r1
	adds	r1, r5, r1
	asrs	r1, r1, #16
	adds	r5, r6, r1
	uxth	r1, r5
	asrs	r2, r5, #16
	str	r2, [sp]
	mov	r6, r1
	muls	r6, r2, r6
	mov	r7, r1
	muls	r7, r1, r7
	lsrs	r7, r7, #16
	adds	r7, r7, r6
	uxth	r0, r7
	adds	r0, r0, r6
	asrs	r0, r0, #16
	asrs	r6, r7, #16
	mov	r7, r2
	muls	r7, r2, r7
	adds	r6, r6, r7
	adds	r0, r6, r0
	str	r0, [sp, #8]
	uxth	r7, r0
	ldr	r6, [sp, #12]
	ldr	r0, [r6, #8]
	asrs	r5, r0, #16
	mov	r2, r3
	muls	r2, r5, r2
	uxth	r0, r0
	muls	r3, r0, r3
	muls	r0, r4, r0
	lsrs	r0, r0, #16
	adds	r0, r0, r3
	asrs	r3, r0, #16
	adds	r2, r3, r2
	ldr	r3, [sp, #4]
	ands	r0, r3
	muls	r4, r5, r4
	adds	r0, r0, r4
	asrs	r0, r0, #16
	adds	r0, r2, r0
	asrs	r2, r0, #16
	mov	r3, r2
	muls	r3, r1, r3
	uxth	r4, r0
	muls	r1, r4, r1
	lsrs	r1, r1, #16
	adds	r1, r1, r3
	asrs	r3, r1, #16
	ldr	r5, [sp]
	muls	r2, r5, r2
	adds	r0, r2, r0
	adds	r0, r0, r3
	uxth	r1, r1
	muls	r4, r5, r4
	adds	r1, r1, r4
	asrs	r1, r1, #16
	adds	r0, r0, r1
	asrs	r1, r0, #16
	mov	r2, r7
	muls	r2, r1, r2
	uxth	r3, r0
	muls	r7, r3, r7
	lsrs	r4, r7, #16
	mov	r7, r6
	adds	r2, r4, r2
	asrs	r4, r2, #16
	ldr	r5, [sp, #8]
	asrs	r5, r5, #16
	muls	r1, r5, r1
	ldr	r6, [r6, #4]
	adds	r0, r0, r6
	adds	r0, r0, r1
	adds	r4, r0, r4
	uxth	r1, r2
	muls	r5, r3, r5
	ldr	r0, [sp, #16]
	adds	r1, r1, r5
	asrs	r1, r1, #16
	adds	r1, r4, r1
	lsls	r2, r1, #24
	lsrs	r2, r2, #29
	beq	.LBB0_3
	lsrs	r0, r1, #8
	ldr	r1, [r7]
	adds	r0, r1, r0
.LBB0_3:
	add	sp, #20
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI0_0:
	.long	3246391296
.LCPI0_1:
	.long	4294934528
.LCPI0_2:
	.long	bank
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
	sub	sp, #20
	mov	r1, r0
	movs	r0, #1
	lsls	r0, r0, #31
	mov	r2, r1
	bics	r2, r0
	ldr	r0, .LCPI1_0
	adds	r5, r2, r0
	movs	r0, #0
	lsrs	r2, r5, #25
	beq	.LBB1_1
	b	.LBB1_3
.LBB1_1:
	lsls	r2, r1, #13
	asrs	r4, r2, #16
	str	r0, [sp, #16]
	ldr	r3, .LCPI1_1
	eors	r3, r4
	lsrs	r0, r5, #19
	lsrs	r1, r1, #31
	lsls	r1, r1, #6
	orrs	r1, r0
	movs	r0, #20
	muls	r0, r1, r0
	ldr	r1, .LCPI1_2
	adds	r0, r1, r0
	str	r0, [sp, #12]
	movs	r1, #161
	lsls	r1, r1, #4
	ldr	r4, [r0, r1]
	asrs	r1, r4, #16
	mov	r5, r3
	muls	r5, r1, r5
	ldr	r6, .LCPI1_3
	ldr	r6, [r0, r6]
	adds	r5, r5, r6
	uxth	r4, r4
	mov	r6, r3
	muls	r6, r4, r6
	uxth	r0, r2
	muls	r4, r0, r4
	lsrs	r4, r4, #16
	adds	r6, r4, r6
	asrs	r4, r6, #16
	adds	r5, r5, r4
	movs	r4, #7
	lsls	r2, r4, #13
	ands	r6, r2
	str	r2, [sp, #4]
	mov	r4, r0
	muls	r1, r0, r1
	adds	r1, r6, r1
	asrs	r1, r1, #16
	adds	r1, r5, r1
	uxth	r5, r1
	mov	r6, r3
	muls	r6, r5, r6
	muls	r5, r0, r5
	lsrs	r5, r5, #16
	adds	r5, r5, r6
	asrs	r6, r5, #16
	asrs	r1, r1, #16
	mov	r7, r3
	muls	r7, r1, r7
	adds	r6, r6, r7
	ands	r5, r2
	muls	r1, r0, r1
	adds	r1, r5, r1
	asrs	r1, r1, #16
	adds	r5, r6, r1
	uxth	r1, r5
	asrs	r2, r5, #16
	str	r2, [sp]
	mov	r6, r1
	muls	r6, r2, r6
	mov	r7, r1
	muls	r7, r1, r7
	lsrs	r7, r7, #16
	adds	r7, r7, r6
	uxth	r0, r7
	adds	r0, r0, r6
	asrs	r0, r0, #16
	asrs	r6, r7, #16
	mov	r7, r2
	muls	r7, r2, r7
	adds	r6, r6, r7
	adds	r0, r6, r0
	str	r0, [sp, #8]
	uxth	r7, r0
	ldr	r0, .LCPI1_4
	ldr	r6, [sp, #12]
	ldr	r0, [r6, r0]
	asrs	r5, r0, #16
	mov	r2, r3
	muls	r2, r5, r2
	uxth	r0, r0
	muls	r3, r0, r3
	muls	r0, r4, r0
	lsrs	r0, r0, #16
	adds	r0, r0, r3
	asrs	r3, r0, #16
	adds	r2, r3, r2
	ldr	r3, [sp, #4]
	ands	r0, r3
	muls	r4, r5, r4
	adds	r0, r0, r4
	asrs	r0, r0, #16
	adds	r0, r2, r0
	asrs	r2, r0, #16
	mov	r3, r2
	muls	r3, r1, r3
	uxth	r4, r0
	muls	r1, r4, r1
	lsrs	r1, r1, #16
	adds	r1, r1, r3
	asrs	r3, r1, #16
	ldr	r5, [sp]
	muls	r2, r5, r2
	adds	r0, r2, r0
	adds	r0, r0, r3
	uxth	r1, r1
	muls	r4, r5, r4
	adds	r1, r1, r4
	asrs	r1, r1, #16
	adds	r0, r0, r1
	asrs	r1, r0, #16
	mov	r2, r7
	muls	r2, r1, r2
	uxth	r3, r0
	muls	r7, r3, r7
	lsrs	r4, r7, #16
	mov	r7, r6
	adds	r2, r4, r2
	asrs	r4, r2, #16
	ldr	r5, [sp, #8]
	asrs	r5, r5, #16
	muls	r1, r5, r1
	ldr	r6, .LCPI1_5
	ldr	r6, [r7, r6]
	adds	r0, r0, r6
	adds	r0, r0, r1
	adds	r4, r0, r4
	uxth	r1, r2
	muls	r5, r3, r5
	ldr	r0, [sp, #16]
	adds	r1, r1, r5
	asrs	r1, r1, #16
	adds	r1, r4, r1
	lsls	r2, r1, #24
	lsrs	r2, r2, #29
	beq	.LBB1_3
	movs	r0, #5
	lsls	r0, r0, #9
	ldr	r0, [r7, r0]
	lsrs	r1, r1, #8
	adds	r0, r0, r1
.LBB1_3:
	add	sp, #20
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI1_0:
	.long	3246391296
.LCPI1_1:
	.long	4294934528
.LCPI1_2:
	.long	bank
.LCPI1_3:
	.long	2572
.LCPI1_4:
	.long	2568
.LCPI1_5:
	.long	2564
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
	sub	sp, #20
	ldr	r2, .LCPI2_0
	mov	r1, r0
	ands	r1, r2
	ldr	r2, .LCPI2_1
	adds	r2, r1, r2
	movs	r3, #0
	lsrs	r1, r2, #25
	beq	.LBB2_1
	b	.LBB2_3
.LBB2_1:
	str	r0, [sp]
	lsls	r1, r0, #13
	str	r3, [sp, #16]
	asrs	r3, r1, #16
	ldr	r0, .LCPI2_2
	eors	r0, r3
	lsrs	r2, r2, #19
	movs	r3, #20
	muls	r3, r2, r3
	ldr	r2, .LCPI2_3
	adds	r4, r2, r3
	ldr	r2, .LCPI2_4
	ldr	r3, [r4, r2]
	asrs	r2, r3, #16
	mov	r5, r0
	muls	r5, r2, r5
	ldr	r6, .LCPI2_5
	ldr	r6, [r4, r6]
	str	r4, [sp, #4]
	adds	r6, r5, r6
	uxth	r3, r3
	mov	r7, r0
	muls	r7, r3, r7
	uxth	r5, r1
	muls	r3, r5, r3
	lsrs	r1, r3, #16
	adds	r1, r1, r7
	asrs	r3, r1, #16
	adds	r3, r6, r3
	movs	r6, #7
	lsls	r6, r6, #13
	ands	r1, r6
	str	r6, [sp, #8]
	muls	r2, r5, r2
	adds	r1, r1, r2
	asrs	r1, r1, #16
	adds	r1, r3, r1
	uxth	r2, r1
	mov	r3, r0
	muls	r3, r2, r3
	muls	r2, r5, r2
	lsrs	r2, r2, #16
	adds	r2, r2, r3
	asrs	r3, r2, #16
	asrs	r1, r1, #16
	mov	r7, r0
	muls	r7, r1, r7
	adds	r3, r3, r7
	ands	r2, r6
	muls	r1, r5, r1
	adds	r1, r2, r1
	asrs	r1, r1, #16
	adds	r1, r3, r1
	uxth	r3, r1
	asrs	r7, r1, #16
	mov	r1, r3
	muls	r1, r7, r1
	mov	r2, r3
	muls	r2, r3, r2
	lsrs	r2, r2, #16
	adds	r2, r2, r1
	uxth	r6, r2
	adds	r1, r6, r1
	asrs	r1, r1, #16
	asrs	r2, r2, #16
	mov	r6, r7
	muls	r6, r7, r6
	adds	r2, r2, r6
	adds	r1, r2, r1
	str	r1, [sp, #12]
	uxth	r2, r1
	ldr	r6, .LCPI2_6
	ldr	r6, [r4, r6]
	asrs	r1, r6, #16
	mov	r4, r0
	muls	r4, r1, r4
	uxth	r6, r6
	muls	r0, r6, r0
	muls	r6, r5, r6
	lsrs	r6, r6, #16
	adds	r0, r6, r0
	asrs	r6, r0, #16
	adds	r4, r6, r4
	ldr	r6, [sp, #8]
	ands	r0, r6
	muls	r5, r1, r5
	adds	r0, r0, r5
	asrs	r0, r0, #16
	adds	r0, r4, r0
	asrs	r1, r0, #16
	mov	r4, r1
	muls	r4, r3, r4
	uxth	r5, r0
	muls	r3, r5, r3
	lsrs	r3, r3, #16
	adds	r3, r3, r4
	asrs	r4, r3, #16
	muls	r1, r7, r1
	adds	r0, r1, r0
	adds	r0, r0, r4
	uxth	r1, r3
	muls	r5, r7, r5
	ldr	r7, [sp, #4]
	adds	r1, r1, r5
	asrs	r1, r1, #16
	adds	r0, r0, r1
	asrs	r1, r0, #16
	mov	r3, r2
	muls	r3, r1, r3
	uxth	r4, r0
	muls	r2, r4, r2
	lsrs	r2, r2, #16
	adds	r2, r2, r3
	asrs	r3, r2, #16
	ldr	r5, [sp, #12]
	asrs	r5, r5, #16
	muls	r1, r5, r1
	ldr	r6, .LCPI2_7
	ldr	r6, [r7, r6]
	adds	r0, r0, r6
	adds	r0, r0, r1
	adds	r0, r0, r3
	ldr	r3, [sp, #16]
	uxth	r1, r2
	muls	r5, r4, r5
	adds	r1, r1, r5
	asrs	r1, r1, #16
	adds	r1, r0, r1
	lsls	r0, r1, #24
	lsrs	r0, r0, #29
	beq	.LBB2_3
	ldr	r0, .LCPI2_0
	adds	r0, r0, #1
	ldr	r2, [sp]
	ands	r2, r0
	movs	r0, #5
	lsls	r0, r0, #10
	ldr	r0, [r7, r0]
	lsrs	r1, r1, #8
	adds	r3, r0, r1
	orrs	r3, r2
.LBB2_3:
	mov	r0, r3
	add	sp, #20
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI2_0:
	.long	2147483647
.LCPI2_1:
	.long	3246391296
.LCPI2_2:
	.long	4294934528
.LCPI2_3:
	.long	bank
.LCPI2_4:
	.long	5136
.LCPI2_5:
	.long	5132
.LCPI2_6:
	.long	5128
.LCPI2_7:
	.long	5124
.Lfunc_end2:
	.size	tanh_p, .Lfunc_end2-tanh_p
	.cantunwind
	.fnend

	.type	bank,%object
	.section	.rodata,"a",%progbits
	.p2align	2, 0x0
bank:
	.long	1059431665
	.long	2147483879
	.long	43422661
	.long	33554432
	.long	4294879920
	.long	1059602617
	.long	2147483842
	.long	44106469
	.long	33554432
	.long	4294879920
	.long	1059776261
	.long	2147483830
	.long	44801045
	.long	33554432
	.long	4294879920
	.long	1059952640
	.long	2147483689
	.long	45506558
	.long	33554432
	.long	4294879920
	.long	1060131796
	.long	2147483690
	.long	46223182
	.long	33554432
	.long	4294879920
	.long	1060313773
	.long	2147483768
	.long	46951092
	.long	33554432
	.long	4294879920
	.long	1060498616
	.long	2147483775
	.long	47690464
	.long	33554432
	.long	4294879920
	.long	1060686370
	.long	2147483744
	.long	48441479
	.long	33554432
	.long	4294879920
	.long	1060877080
	.long	2147483891
	.long	49204322
	.long	33554432
	.long	4294879920
	.long	1061070794
	.long	2147483848
	.long	49979177
	.long	33554432
	.long	4294879920
	.long	1061267559
	.long	2147483688
	.long	50766234
	.long	33554432
	.long	4294879920
	.long	1061467422
	.long	2147483680
	.long	51565686
	.long	33554432
	.long	4294879920
	.long	1061670432
	.long	2147483769
	.long	52377728
	.long	33554432
	.long	4294879920
	.long	1061876639
	.long	2147483846
	.long	53202557
	.long	33554432
	.long	4294879920
	.long	1062086094
	.long	2147483741
	.long	54040375
	.long	33554432
	.long	4294879920
	.long	1062298847
	.long	2147483746
	.long	54891387
	.long	33554432
	.long	4294879920
	.long	1062624275
	.long	2147483729
	.long	112386198
	.long	67108864
	.long	4294617852
	.long	1063070215
	.long	2147483757
	.long	115953719
	.long	67108864
	.long	4294617852
	.long	1063530311
	.long	2147483698
	.long	119634485
	.long	67108864
	.long	4294617852
	.long	1064005011
	.long	2147483897
	.long	123432091
	.long	67108864
	.long	4294617852
	.long	1064494781
	.long	2147483742
	.long	127350246
	.long	67108864
	.long	4294617852
	.long	1065000097
	.long	2147483831
	.long	131392777
	.long	67108864
	.long	4294617852
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	1065706288
	.long	2147483845
	.long	69933442
	.long	67108864
	.long	4294617852
	.long	1065983779
	.long	2147483772
	.long	72153367
	.long	67108864
	.long	4294617852
	.long	1066270078
	.long	2147483828
	.long	74443761
	.long	67108864
	.long	4294617852
	.long	1066565465
	.long	2147483913
	.long	76806860
	.long	67108864
	.long	4294617852
	.long	1066870229
	.long	2147483895
	.long	79244971
	.long	67108864
	.long	4294617852
	.long	1067184668
	.long	2147483684
	.long	81760477
	.long	67108864
	.long	4294617852
	.long	1067509087
	.long	2147483816
	.long	84355833
	.long	67108864
	.long	4294617852
	.long	1067843805
	.long	2147483739
	.long	87033574
	.long	67108864
	.long	4294617852
	.long	1068189148
	.long	2147483681
	.long	89796316
	.long	67108864
	.long	4294617852
	.long	1068727824
	.long	2147483912
	.long	188211460
	.long	134217731
	.long	4293570503
	.long	1069486487
	.long	2147483728
	.long	200350056
	.long	134217731
	.long	4293570503
	.long	1070294079
	.long	2147483676
	.long	213271525
	.long	134217731
	.long	4293570503
	.long	1071153756
	.long	2147483673
	.long	227026356
	.long	134217731
	.long	4293570503
	.long	1072068877
	.long	2147483774
	.long	241668298
	.long	134217731
	.long	4293570503
	.long	1073043019
	.long	2147483685
	.long	257254564
	.long	134217731
	.long	4293570503
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	1074462829
	.long	2147483802
	.long	145753806
	.long	134217731
	.long	4293570503
	.long	1075050349
	.long	2147483690
	.long	155154119
	.long	134217731
	.long	4293570503
	.long	1075675760
	.long	2147483772
	.long	165160700
	.long	134217731
	.long	4293570503
	.long	1076341507
	.long	2147483743
	.long	175812650
	.long	134217731
	.long	4293570503
	.long	1077050191
	.long	2147483709
	.long	187151591
	.long	134217731
	.long	4293570503
	.long	1077804581
	.long	2147483723
	.long	199221832
	.long	134217731
	.long	4293570503
	.long	1078607625
	.long	2147483731
	.long	212070536
	.long	134217731
	.long	4293570503
	.long	1079462461
	.long	2147483711
	.long	225747911
	.long	134217731
	.long	4293570503
	.long	1080372429
	.long	2147483737
	.long	240307400
	.long	134217731
	.long	4293570503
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
	.long	0
	.long	0
	.long	0
	.long	0
	.long	1053151820
	.long	2147483713
	.long	4243109585
	.long	4261412864
	.long	4294879920
	.long	1052950825
	.long	2147483759
	.long	4243913565
	.long	4261412864
	.long	4294879920
	.long	1052752946
	.long	2147483839
	.long	4244705079
	.long	4261412864
	.long	4294879920
	.long	1052558135
	.long	2147483875
	.long	4245484323
	.long	4261412864
	.long	4294879920
	.long	1052366345
	.long	2147483722
	.long	4246251485
	.long	4261412864
	.long	4294879920
	.long	1052177528
	.long	2147483681
	.long	4247006754
	.long	4261412864
	.long	4294879920
	.long	1051991638
	.long	2147483726
	.long	4247750313
	.long	4261412864
	.long	4294879920
	.long	1051808630
	.long	2147483760
	.long	4248482345
	.long	4261412864
	.long	4294879920
	.long	1051628459
	.long	2147483864
	.long	4249203027
	.long	4261412864
	.long	4294879920
	.long	1051451082
	.long	2147483785
	.long	4249912536
	.long	4261412864
	.long	4294879920
	.long	1051276455
	.long	2147483702
	.long	4250611045
	.long	4261412864
	.long	4294879920
	.long	1051104535
	.long	2147483707
	.long	4251298725
	.long	4261412864
	.long	4294879920
	.long	1050935280
	.long	2147483807
	.long	4251975744
	.long	4261412864
	.long	4294879920
	.long	1050768649
	.long	2147483919
	.long	4252642266
	.long	4261412864
	.long	4294879920
	.long	1050604602
	.long	2147483870
	.long	4253298455
	.long	4261412864
	.long	4294879920
	.long	1050443098
	.long	2147483902
	.long	4253944470
	.long	4261412864
	.long	4294879920
	.long	1050205525
	.long	2147483855
	.long	4214822230
	.long	4227858432
	.long	4294617852
	.long	1049897300
	.long	2147483712
	.long	4217288035
	.long	4227858432
	.long	4294617852
	.long	1049598557
	.long	2147483852
	.long	4219677974
	.long	4227858432
	.long	4294617852
	.long	1049309006
	.long	2147483823
	.long	4221994383
	.long	4227858432
	.long	4294617852
	.long	1049028364
	.long	2147483679
	.long	4224239524
	.long	4227858432
	.long	4294617852
	.long	1048756355
	.long	2147483910
	.long	4226415588
	.long	4227858432
	.long	4294617852
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	1047898376
	.long	2147483899
	.long	4166170557
	.long	4227858432
	.long	4294617852
	.long	1047403044
	.long	2147483801
	.long	4170133216
	.long	4227858432
	.long	4294617852
	.long	1046922951
	.long	2147483900
	.long	4173973957
	.long	4227858432
	.long	4294617852
	.long	1046457630
	.long	2147483718
	.long	4177696530
	.long	4227858432
	.long	4294617852
	.long	1046006624
	.long	2147483905
	.long	4181304573
	.long	4227858432
	.long	4294617852
	.long	1045569495
	.long	2147483830
	.long	4184801607
	.long	4227858432
	.long	4294617852
	.long	1045145815
	.long	2147483768
	.long	4188191049
	.long	4227858432
	.long	4294617852
	.long	1044735170
	.long	2147483775
	.long	4191476209
	.long	4227858432
	.long	4294617852
	.long	1044337159
	.long	2147483839
	.long	4194660295
	.long	4227858432
	.long	4294617852
	.long	1043762985
	.long	2147483838
	.long	4103540081
	.long	4160749565
	.long	4293570503
	.long	1043038111
	.long	2147483760
	.long	4115138069
	.long	4160749565
	.long	4293570503
	.long	1042357154
	.long	2147483916
	.long	4126033371
	.long	4160749565
	.long	4293570503
	.long	1041717455
	.long	2147483831
	.long	4136268561
	.long	4160749565
	.long	4293570503
	.long	1041116513
	.long	2147483855
	.long	4145883631
	.long	4160749565
	.long	4293570503
	.long	1040551981
	.long	2147483682
	.long	4154916154
	.long	4160749565
	.long	4293570503
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	1038859514
	.long	2147483721
	.long	4047777897
	.long	4160749565
	.long	4293570503
	.long	1037923486
	.long	2147483707
	.long	4062754346
	.long	4160749565
	.long	4293570503
	.long	1037044169
	.long	2147483712
	.long	4076823417
	.long	4160749565
	.long	4293570503
	.long	1036218127
	.long	2147483748
	.long	4090040087
	.long	4160749565
	.long	4293570503
	.long	1035442132
	.long	2147483873
	.long	4102455999
	.long	4160749565
	.long	4293570503
	.long	1034713153
	.long	2147483775
	.long	4114119668
	.long	4160749565
	.long	4293570503
	.long	1034028340
	.long	2147483838
	.long	4125076672
	.long	4160749565
	.long	4293570503
	.long	1033385018
	.long	2147483827
	.long	4135369825
	.long	4160749565
	.long	4293570503
	.long	1032780673
	.long	2147483792
	.long	4145039347
	.long	4160749565
	.long	4293570503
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
	.long	0
	.long	0
	.long	0
	.long	0
	.long	1049651394
	.long	2147483803
	.long	16501492
	.long	4290665720
	.long	4294879915
	.long	1049715787
	.long	2147483842
	.long	16467483
	.long	4290408147
	.long	4294879915
	.long	1049780044
	.long	2147483736
	.long	16431575
	.long	4290151121
	.long	4294879915
	.long	1049844156
	.long	2147483901
	.long	16393786
	.long	4289894670
	.long	4294879915
	.long	1049908118
	.long	2147483744
	.long	16354133
	.long	4289638825
	.long	4294879915
	.long	1049971921
	.long	2147483713
	.long	16312635
	.long	4289383613
	.long	4294879915
	.long	1050035558
	.long	2147483765
	.long	16269311
	.long	4289129064
	.long	4294879915
	.long	1050099022
	.long	2147483876
	.long	16224181
	.long	4288875207
	.long	4294879915
	.long	1050162307
	.long	2147483788
	.long	16177267
	.long	4288622068
	.long	4294879915
	.long	1050225405
	.long	2147483774
	.long	16128590
	.long	4288369676
	.long	4294879915
	.long	1050288309
	.long	2147483875
	.long	16078172
	.long	4288118059
	.long	4294879915
	.long	1050351013
	.long	2147483897
	.long	16026037
	.long	4287867242
	.long	4294879915
	.long	1050413511
	.long	2147483672
	.long	15972209
	.long	4287617254
	.long	4294879915
	.long	1050475794
	.long	2147483823
	.long	15916711
	.long	4287368120
	.long	4294879915
	.long	1050537858
	.long	2147483715
	.long	15859570
	.long	4287119865
	.long	4294879915
	.long	1050599695
	.long	2147483767
	.long	15800811
	.long	4286872516
	.long	4294879915
	.long	1050692013
	.long	2147483680
	.long	31419389
	.long	4278039195
	.long	4294617773
	.long	1050814253
	.long	2147483743
	.long	31165585
	.long	4277061274
	.long	4294617773
	.long	1050935478
	.long	2147483821
	.long	30899814
	.long	4276091471
	.long	4294617773
	.long	1051055643
	.long	2147483697
	.long	30622538
	.long	4275130155
	.long	4294617773
	.long	1051174702
	.long	2147483876
	.long	30334230
	.long	4274177677
	.long	4294617773
	.long	1051292615
	.long	2147483808
	.long	30035375
	.long	4273234375
	.long	4294617773
	.long	1051409341
	.long	2147483691
	.long	29726470
	.long	4272300571
	.long	4294617773
	.long	1051524841
	.long	2147483709
	.long	29408018
	.long	4271376571
	.long	4294617774
	.long	1051639079
	.long	2147483786
	.long	29080530
	.long	4270462664
	.long	4294617774
	.long	1051752021
	.long	2147483849
	.long	28744523
	.long	4269559126
	.long	4294617774
	.long	1051863635
	.long	2147483829
	.long	28400516
	.long	4268666215
	.long	4294617774
	.long	1051973891
	.long	2147483669
	.long	28049032
	.long	4267784172
	.long	4294617775
	.long	1052082759
	.long	2147483832
	.long	27690594
	.long	4266913223
	.long	4294617775
	.long	1052190215
	.long	2147483769
	.long	27325723
	.long	4266053577
	.long	4294617775
	.long	1052296234
	.long	2147483707
	.long	26954940
	.long	4265205427
	.long	4294617776
	.long	1052400793
	.long	2147483881
	.long	26578760
	.long	4264368949
	.long	4294617776
	.long	1052554854
	.long	2147483720
	.long	52010982
	.long	4231305636
	.long	4293569288
	.long	1052754990
	.long	2147483786
	.long	50453936
	.long	4228103456
	.long	4293569302
	.long	1052948992
	.long	2147483869
	.long	48871691
	.long	4224999419
	.long	4293569318
	.long	1053136777
	.long	2147483813
	.long	47271782
	.long	4221994863
	.long	4293569335
	.long	1053318289
	.long	2147483911
	.long	45661387
	.long	4219090664
	.long	4293569354
	.long	1053493502
	.long	2147483755
	.long	44047279
	.long	4216287266
	.long	4293569374
	.long	1053662412
	.long	2147483860
	.long	42435793
	.long	4213584699
	.long	4293569396
	.long	1053825043
	.long	2147483682
	.long	40832802
	.long	4210982615
	.long	4293569419
	.long	1053981437
	.long	2147483699
	.long	39243697
	.long	4208480310
	.long	4293569444
	.long	1054131658
	.long	2147483905
	.long	37673381
	.long	4206076761
	.long	4293569469
	.long	1054275790
	.long	2147483832
	.long	36126267
	.long	4203770653
	.long	4293569496
	.long	1054413930
	.long	2147483854
	.long	34606280
	.long	4201560412
	.long	4293569523
	.long	1054546192
	.long	2147483678
	.long	33116872
	.long	4199444231
	.long	4293569551
	.long	1054672700
	.long	2147483672
	.long	31661032
	.long	4197420103
	.long	4293569580
	.long	1054793590
	.long	2147483900
	.long	30241311
	.long	4195485849
	.long	4293569609
	.long	1054909010
	.long	2147483689
	.long	28859838
	.long	4193639142
	.long	4293569639
	.long	1055072215
	.long	2147483819
	.long	53726063
	.long	4087088389
	.long	4289382710
	.long	1055272146
	.long	2147483679
	.long	48695327
	.long	4080690611
	.long	4289383659
	.long	1055453098
	.long	2147483889
	.long	44010656
	.long	4074900117
	.long	4289384594
	.long	1055616433
	.long	2147483891
	.long	39674833
	.long	4069673393
	.long	4289385505
	.long	1055763507
	.long	2147483788
	.long	35683602
	.long	4064967034
	.long	4289386381
	.long	1055895648
	.long	2147483735
	.long	32027240
	.long	4060738525
	.long	4289387215
	.long	1056014138
	.long	2147483798
	.long	28691948
	.long	4056946834
	.long	4289388002
	.long	1056120200
	.long	2147483819
	.long	25661061
	.long	4053552844
	.long	4289388739
	.long	1056214987
	.long	2147483891
	.long	22916056
	.long	4050519648
	.long	4289389425
	.long	1056299579
	.long	2147483698
	.long	20437383
	.long	4047812725
	.long	4289390059
	.long	1056374975
	.long	2147483874
	.long	18205120
	.long	4045400029
	.long	4289390642
	.long	1056442101
	.long	2147483850
	.long	16199481
	.long	4043251997
	.long	4289391176
	.long	1056501804
	.long	2147483731
	.long	14401201
	.long	4041341514
	.long	4289391662
	.long	1056554857
	.long	2147483675
	.long	12791807
	.long	4039643823
	.long	4289392103
	.long	1056601963
	.long	2147483765
	.long	11353802
	.long	4038136418
	.long	4289392502
	.long	1056643760
	.long	2147483768
	.long	10070787
	.long	4036798912
	.long	4289392862
	.long	1046425212
	.long	2147483769
	.long	4261964313
	.long	4290665720
	.long	4294879915
	.long	1046296426
	.long	2147483693
	.long	4262032330
	.long	4290408147
	.long	4294879915
	.long	1046167912
	.long	2147483903
	.long	4262104145
	.long	4290151121
	.long	4294879915
	.long	1046039687
	.long	2147483830
	.long	4262179723
	.long	4289894670
	.long	4294879915
	.long	1045911764
	.long	2147483889
	.long	4262259030
	.long	4289638825
	.long	4294879915
	.long	1045784159
	.long	2147483695
	.long	4262342026
	.long	4289383613
	.long	4294879915
	.long	1045656884
	.long	2147483847
	.long	4262428675
	.long	4289129064
	.long	4294879915
	.long	1045529955
	.long	2147483880
	.long	4262518934
	.long	4288875207
	.long	4294879915
	.long	1045403386
	.long	2147483801
	.long	4262612763
	.long	4288622068
	.long	4294879915
	.long	1045277190
	.long	2147483828
	.long	4262710117
	.long	4288369676
	.long	4294879915
	.long	1045151381
	.long	2147483883
	.long	4262810952
	.long	4288118059
	.long	4294879915
	.long	1045025973
	.long	2147483837
	.long	4262915222
	.long	4287867242
	.long	4294879915
	.long	1044900979
	.long	2147483775
	.long	4263022878
	.long	4287617254
	.long	4294879915
	.long	1044776412
	.long	2147483731
	.long	4263133873
	.long	4287368120
	.long	4294879915
	.long	1044652285
	.long	2147483690
	.long	4263248156
	.long	4287119865
	.long	4294879915
	.long	1044528610
	.long	2147483841
	.long	4263365675
	.long	4286872516
	.long	4294879915
	.long	1044343975
	.long	2147483759
	.long	4232128518
	.long	4278039195
	.long	4294617773
	.long	1044099494
	.long	2147483889
	.long	4232636126
	.long	4277061274
	.long	4294617773
	.long	1043857044
	.long	2147483734
	.long	4233167668
	.long	4276091471
	.long	4294617773
	.long	1043616715
	.long	2147483727
	.long	4233722220
	.long	4275130155
	.long	4294617773
	.long	1043378595
	.long	2147483881
	.long	4234298837
	.long	4274177677
	.long	4294617773
	.long	1043142770
	.long	2147483760
	.long	4234896546
	.long	4273234375
	.long	4294617773
	.long	1042909319
	.long	2147483738
	.long	4235514357
	.long	4272300571
	.long	4294617773
	.long	1042678319
	.long	2147483702
	.long	4236151261
	.long	4271376571
	.long	4294617774
	.long	1042449842
	.long	2147483803
	.long	4236806236
	.long	4270462664
	.long	4294617774
	.long	1042223958
	.long	2147483678
	.long	4237478251
	.long	4269559126
	.long	4294617774
	.long	1042000730
	.long	2147483717
	.long	4238166264
	.long	4268666215
	.long	4294617774
	.long	1041780219
	.long	2147483782
	.long	4238869231
	.long	4267784172
	.long	4294617775
	.long	1041562482
	.long	2147483712
	.long	4239586108
	.long	4266913223
	.long	4294617775
	.long	1041347570
	.long	2147483839
	.long	4240315850
	.long	4266053577
	.long	4294617775
	.long	1041135533
	.long	2147483706
	.long	4241057417
	.long	4265205427
	.long	4294617776
	.long	1040926413
	.long	2147483869
	.long	4241809776
	.long	4264368949
	.long	4294617776
	.long	1040618293
	.long	2147483679
	.long	4190945333
	.long	4231305636
	.long	4293569288
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	1039472639
	.long	2147483740
	.long	4099480531
	.long	4224999419
	.long	4293569318
	.long	1038721500
	.long	2147483709
	.long	4105880166
	.long	4221994863
	.long	4293569335
	.long	1037995450
	.long	2147483828
	.long	4112321747
	.long	4219090664
	.long	4293569354
	.long	1037294601
	.long	2147483686
	.long	4118778180
	.long	4216287266
	.long	4293569374
	.long	1036618959
	.long	2147483775
	.long	4125224123
	.long	4213584699
	.long	4293569396
	.long	1035968438
	.long	2147483720
	.long	4131636088
	.long	4210982615
	.long	4293569419
	.long	1035342861
	.long	2147483909
	.long	4137992508
	.long	4208480310
	.long	4293569444
	.long	1034741974
	.long	2147483853
	.long	4144273771
	.long	4206076761
	.long	4293569469
	.long	1034165447
	.long	2147483886
	.long	4150462229
	.long	4203770653
	.long	4293569496
	.long	1033612887
	.long	2147483799
	.long	4156542177
	.long	4201560412
	.long	4293569523
	.long	1033083842
	.long	2147483734
	.long	4162499810
	.long	4199444231
	.long	4293569551
	.long	1032577810
	.long	2147483758
	.long	4168323166
	.long	4197420103
	.long	4293569580
	.long	1032094246
	.long	2147483873
	.long	4174002050
	.long	4195485849
	.long	4293569609
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	1030160711
	.long	2147483833
	.long	3865158790
	.long	4087088389
	.long	4289382710
	.long	1028561268
	.long	2147483676
	.long	3905404680
	.long	4080690611
	.long	4289383659
	.long	1027113645
	.long	2147483781
	.long	3942882048
	.long	4074900117
	.long	4289384594
	.long	1025806965
	.long	2147483765
	.long	3977568635
	.long	4069673393
	.long	4289385505
	.long	1024630376
	.long	2147483826
	.long	4009498479
	.long	4064967034
	.long	4289386381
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
	.long	0
	.long	0
	.long	0
	.long	1040751795
	.long	2147483854
	.long	124662339
	.long	4277061274
	.long	4294617773
	.long	1041236696
	.long	2147483909
	.long	123599257
	.long	4276091471
	.long	4294617773
	.long	1041717355
	.long	2147483666
	.long	122490152
	.long	4275130155
	.long	4294617773
	.long	1042193593
	.long	2147483870
	.long	121336919
	.long	4274177677
	.long	4294617773
	.long	1042665244
	.long	2147483857
	.long	120141500
	.long	4273234375
	.long	4294617773
	.long	1043132146
	.long	2147483901
	.long	118905878
	.long	4272300571
	.long	4294617773
	.long	1043594147
	.long	2147483717
	.long	117632070
	.long	4271376571
	.long	4294617774
	.long	1044051100
	.long	2147483770
	.long	116322119
	.long	4270462664
	.long	4294617774
	.long	1044502869
	.long	2147483764
	.long	114978091
	.long	4269559126
	.long	4294617774
	.long	1044949325
	.long	2147483686
	.long	113602065
	.long	4268666215
	.long	4294617774
	.long	1045390346
	.long	2147483812
	.long	112196129
	.long	4267784172
	.long	4294617775
	.long	1045825821
	.long	2147483695
	.long	110762376
	.long	4266913223
	.long	4294617775
	.long	1046255644
	.long	2147483699
	.long	109302892
	.long	4266053577
	.long	4294617775
	.long	1046679719
	.long	2147483709
	.long	107819759
	.long	4265205427
	.long	4294617776
	.long	1047097957
	.long	2147483893
	.long	106315041
	.long	4264368949
	.long	4294617776
	.long	1047714199
	.long	2147483762
	.long	208043927
	.long	4231305636
	.long	4293569288
	.long	0
	.long	0
	.long	0
	.long	0
	.long	0
	.long	1048933377
	.long	2147483690
	.long	97743382
	.long	4224999419
	.long	4293569318
	.long	1049308946
	.long	2147483834
	.long	94543565
	.long	4221994863
	.long	4293569335
	.long	1049671971
	.long	2147483774
	.long	91322774
	.long	4219090664
	.long	4293569354
	.long	1050022396
	.long	2147483717
	.long	88094558
	.long	4216287266
	.long	4293569374
	.long	1050360217
	.long	2147483673
	.long	84871586
	.long	4213584699
	.long	4293569396
	.long	1050685477
	.long	2147483828
	.long	81665604
	.long	4210982615
	.long	4293569419
	.long	1050998265
	.long	2147483861
	.long	78487394
	.long	4208480310
	.long	4293569444
	.long	1051298709
	.long	2147483762
	.long	75346762
	.long	4206076761
	.long	4293569469
	.long	1051586972
	.long	2147483873
	.long	72252533
	.long	4203770653
	.long	4293569496
	.long	1051863252
	.long	2147483917
	.long	69212560
	.long	4201560412
	.long	4293569523
	.long	1052127775
	.long	2147483821
	.long	66233743
	.long	4199444231
	.long	4293569551
	.long	1052380791
	.long	2147483809
	.long	63322065
	.long	4197420103
	.long	4293569580
	.long	1052622573
	.long	2147483752
	.long	60482623
	.long	4195485849
	.long	4293569609
	.long	1052853411
	.long	2147483842
	.long	57719676
	.long	4193639142
	.long	4293569639
	.long	1053179822
	.long	2147483846
	.long	107452127
	.long	4087088389
	.long	4289382710
	.long	1053579683
	.long	2147483821
	.long	97390654
	.long	4080690611
	.long	4289383659
	.long	1053941589
	.long	2147483731
	.long	88021312
	.long	4074900117
	.long	4289384594
	.long	1054268259
	.long	2147483735
	.long	79349665
	.long	4069673393
	.long	4289385505
	.long	1054562406
	.long	2147483783
	.long	71367204
	.long	4064967034
	.long	4289386381
	.long	1054826688
	.long	2147483679
	.long	64054480
	.long	4060738525
	.long	4289387215
	.long	1055063668
	.long	2147483804
	.long	57383896
	.long	4056946834
	.long	4289388002
	.long	1055275792
	.long	2147483846
	.long	51322122
	.long	4053552844
	.long	4289388739
	.long	1055465367
	.long	2147483735
	.long	45832113
	.long	4050519648
	.long	4289389425
	.long	1055634549
	.long	2147483861
	.long	40874767
	.long	4047812725
	.long	4289390059
	.long	1055785343
	.long	2147483700
	.long	36410240
	.long	4045400029
	.long	4289390642
	.long	1055919594
	.long	2147483909
	.long	32398963
	.long	4043251997
	.long	4289391176
	.long	1056039000
	.long	2147483670
	.long	28802403
	.long	4041341514
	.long	4289391662
	.long	1056145105
	.long	2147483814
	.long	25583613
	.long	4039643823
	.long	4289392103
	.long	1056239318
	.long	2147483737
	.long	22707605
	.long	4038136418
	.long	4289392502
	.long	1056322912
	.long	2147483743
	.long	20141575
	.long	4036798912
	.long	4289392862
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
	.long	1056844027
	.long	2147483717
	.long	7689434
	.long	3761952460
	.long	4272922899
	.long	1056870624
	.long	2147483917
	.long	5998069
	.long	3761101311
	.long	4272924934
	.long	1056891368
	.long	2147483841
	.long	4677094
	.long	3760437497
	.long	4272926528
	.long	1056907541
	.long	2147483850
	.long	3646045
	.long	3759919947
	.long	4272927774
	.long	1056920148
	.long	2147483696
	.long	2841680
	.long	3759516533
	.long	4272928748
	.long	1056929972
	.long	2147483811
	.long	2214400
	.long	3759202143
	.long	4272929509
	.long	1056937627
	.long	2147483882
	.long	1725365
	.long	3758957168
	.long	4272930103
	.long	1056943592
	.long	2147483719
	.long	1344193
	.long	3758766304
	.long	4272930566
	.long	1056948238
	.long	2147483851
	.long	1047149
	.long	3758617612
	.long	4272930927
	.long	1056951858
	.long	2147483750
	.long	815696
	.long	3758501782
	.long	4272931209
	.size	bank, 6400

	.section	".note.GNU-stack","",%progbits
