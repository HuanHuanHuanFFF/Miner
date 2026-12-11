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
	.globl	probe_cut
	.p2align	2
	.type	probe_cut,%function
	.code	16
	.thumb_func
probe_cut:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #24
	mov	r3, r0
	movs	r0, #191
	lsls	r0, r0, #24
	adds	r4, r3, r0
	movs	r0, #3
	ldr	r5, .LCPI0_0
	cmp	r4, r5
	bhs	.LBB0_1
	b	.LBB0_30
.LBB0_1:
	cmp	r2, #3
	blo	.LBB0_2
	b	.LBB0_30
.LBB0_2:
	ldr	r4, .LCPI0_1
	lsrs	r5, r3, #23
	ands	r3, r4
	adds	r3, r3, r4
	adds	r6, r3, #1
	subs	r5, #121
	lsls	r6, r5
	lsrs	r3, r6, #29
	lsls	r3, r3, #3
	lsls	r4, r2, #6
	adds	r3, r4, r3
	ldr	r4, .LCPI0_2
	ldr	r5, [r4, r3]
	adds	r3, r4, r3
	ldr	r3, [r3, #4]
	subs	r3, r3, r5
	subs	r4, r1, r5
	cmp	r4, r3
	blo	.LBB0_3
	b	.LBB0_30
.LBB0_3:
	str	r6, [sp, #12]
	lsrs	r5, r1, #23
	movs	r6, #31
	lsls	r0, r1, #9
	lsrs	r0, r0, #8
	ldr	r1, .LCPI0_3
	adds	r0, r0, r1
	adds	r7, r0, #3
	movs	r1, #151
	subs	r3, r1, r5
	movs	r1, #255
	mvns	r1, r1
	cmp	r3, #32
	str	r3, [sp, #16]
	str	r1, [sp, #8]
	bhi	.LBB0_5
	mov	r3, r5
	adds	r3, #9
	ands	r3, r6
	mov	r1, r7
	lsls	r1, r3
	b	.LBB0_6
.LBB0_5:
	ands	r3, r6
	adds	r1, #255
	lsls	r1, r3
	mvns	r1, r1
	adds	r1, r7, r1
	lsrs	r1, r3
.LBB0_6:
	rsbs	r1, r1, #0
	str	r1, [sp, #4]
	movs	r1, #16
	movs	r4, #8
	ldr	r3, .LCPI0_4
	cmp	r7, r3
	mov	r3, r1
	bhi	.LBB0_8
	mov	r3, r4
.LBB0_8:
	str	r2, [sp, #20]
	bhi	.LBB0_10
	mov	r4, r1
.LBB0_10:
	ldr	r1, .LCPI0_5
	subs	r0, r1, r0
	mov	r1, r0
	lsrs	r1, r4
	ldr	r4, .LCPI0_6
	ldrb	r1, [r4, r1]
	adds	r1, r3, r1
	subs	r2, r6, r1
	lsls	r0, r1
	mov	r3, r5
	adds	r3, #8
	ands	r3, r6
	lsls	r1, r7, #7
	lsls	r7, r3
	movs	r3, #1
	lsls	r6, r3, #31
	eors	r6, r7
	movs	r3, #24
	ldr	r4, [sp, #20]
	cmp	r4, #2
	beq	.LBB0_12
	mov	r6, r1
.LBB0_12:
	beq	.LBB0_14
	str	r3, [sp, #16]
.LBB0_14:
	movs	r1, #150
	subs	r1, r1, r5
	cmp	r5, #126
	beq	.LBB0_16
	ldr	r0, [sp, #4]
.LBB0_16:
	beq	.LBB0_18
	mov	r2, r1
.LBB0_18:
	lsrs	r1, r0, #23
	ldr	r7, [sp, #8]
	adds	r1, r1, r7
	lsls	r3, r1, #2
	ldr	r1, .LCPI0_7
	ldr	r1, [r1, r3]
	ldr	r4, .LCPI0_8
	ldr	r3, [r4, r3]
	lsls	r5, r0, #9
	lsrs	r5, r5, #20
	muls	r5, r3, r5
	ldr	r4, .LCPI0_9
	ands	r0, r4
	muls	r0, r3, r0
	lsrs	r0, r0, #11
	adds	r5, r5, r0
	lsrs	r0, r5, #11
	adds	r0, r0, r1
	lsrs	r1, r5, #16
	muls	r1, r1, r1
	lsrs	r1, r1, #20
	str	r1, [sp, #4]
	subs	r0, r0, r1
	lsrs	r1, r6, #23
	adds	r1, r1, r7
	lsls	r3, r1, #2
	ldr	r1, .LCPI0_8
	ldr	r1, [r1, r3]
	lsls	r7, r6, #9
	lsrs	r7, r7, #20
	muls	r7, r1, r7
	ands	r6, r4
	muls	r6, r1, r6
	lsrs	r1, r6, #11
	adds	r1, r1, r7
	lsrs	r6, r1, #11
	ldr	r7, .LCPI0_7
	ldr	r3, [r7, r3]
	adds	r3, r6, r3
	lsrs	r6, r1, #16
	muls	r6, r6, r6
	lsrs	r6, r6, #20
	str	r6, [sp]
	subs	r6, r3, r6
	subs	r3, r0, r6
	str	r0, [sp, #8]
	subs	r7, r6, r0
	ldr	r0, [sp, #16]
	subs	r4, r0, r2
	subs	r2, #24
	ldr	r0, [sp, #20]
	cmp	r0, #1
	beq	.LBB0_20
	mov	r7, r3
.LBB0_20:
	beq	.LBB0_22
	mov	r2, r4
.LBB0_22:
	lsls	r3, r2, #2
	ldr	r4, .LCPI0_10
	ldr	r3, [r4, r3]
	ldr	r4, [sp, #12]
	subs	r0, r4, r3
	adds	r4, r0, r7
	mov	r7, r4
	subs	r7, #17
	movs	r3, #32
	mvns	r3, r3
	cmp	r7, r3
	bhs	.LBB0_24
	mvns	r0, r4
	lsrs	r0, r0, #31
	add	sp, #24
	pop	{r4, r5, r6, r7, pc}
.LBB0_24:
	mov	r7, r0
	lsrs	r3, r5, #14
	ldr	r0, [sp, #4]
	muls	r3, r0, r3
	lsrs	r3, r3, #25
	movs	r4, #11
	muls	r3, r4, r3
	lsrs	r3, r3, #5
	ldr	r0, [sp, #8]
	adds	r0, r3, r0
	lsrs	r1, r1, #14
	ldr	r3, [sp]
	muls	r1, r3, r1
	lsrs	r1, r1, #25
	muls	r1, r4, r1
	lsrs	r1, r1, #5
	adds	r1, r1, r6
	ldr	r2, [sp, #20]
	cmp	r2, #1
	beq	.LBB0_26
	subs	r0, r0, r1
	b	.LBB0_27
.LBB0_26:
	subs	r0, r1, r0
.LBB0_27:
	adds	r0, r7, r0
	adds	r1, r0, #7
	cmp	r1, #15
	bhs	.LBB0_29
	movs	r0, #2
	add	sp, #24
	pop	{r4, r5, r6, r7, pc}
.LBB0_29:
	mvns	r0, r0
	lsrs	r0, r0, #31
	adds	r0, r0, #4
.LBB0_30:
	add	sp, #24
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI0_0:
	.long	4253024256
.LCPI0_1:
	.long	8388607
.LCPI0_2:
	.long	bracket
.LCPI0_3:
	.long	16777214
.LCPI0_4:
	.long	33488896
.LCPI0_5:
	.long	33554429
.LCPI0_6:
	.long	lz8
.LCPI0_7:
	.long	logs
.LCPI0_8:
	.long	recs
.LCPI0_9:
	.long	2047
.LCPI0_10:
	.long	ln2
.Lfunc_end0:
	.size	probe_cut, .Lfunc_end0-probe_cut
	.cantunwind
	.fnend

	.globl	solve_atlas
	.p2align	2
	.type	solve_atlas,%function
	.code	16
	.thumb_func
solve_atlas:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #48
	movs	r2, #0
	cmp	r1, #1
	bls	.LBB1_1
	b	.LBB1_40
.LBB1_1:
	ldr	r3, .LCPI1_0
	mov	r4, r0
	ands	r4, r3
	lsls	r3, r1, #23
	adds	r5, r3, r4
	movs	r3, #191
	lsls	r3, r3, #24
	adds	r3, r5, r3
	ldr	r4, .LCPI1_1
	cmp	r3, r4
	bhi	.LBB1_2
	b	.LBB1_40
.LBB1_2:
	lsrs	r4, r0, #31
	cmp	r1, #0
	str	r4, [sp]
	beq	.LBB1_4
	movs	r4, #2
.LBB1_4:
	lsls	r2, r4, #6
	ldr	r3, .LCPI1_2
	ands	r0, r3
	adds	r0, r0, r3
	adds	r3, r0, #1
	lsrs	r0, r5, #23
	subs	r0, #121
	lsls	r3, r0
	str	r3, [sp, #4]
	lsrs	r0, r3, #29
	lsls	r0, r0, #3
	adds	r0, r2, r0
	ldr	r2, .LCPI1_3
	ldr	r3, [r2, r0]
	adds	r0, r2, r0
	ldr	r2, [r0, #4]
	cmp	r3, r2
	blo	.LBB1_5
	b	.LBB1_38
.LBB1_5:
	movs	r0, #255
	mvns	r0, r0
	str	r0, [sp, #20]
	str	r4, [sp, #44]
	str	r1, [sp, #40]
	b	.LBB1_7
.LBB1_6:
	cmp	r0, r2
	mov	r3, r0
	blo	.LBB1_7
	b	.LBB1_39
.LBB1_7:
	str	r2, [sp, #32]
	subs	r0, r2, r3
	lsrs	r0, r0, #1
	str	r3, [sp, #28]
	adds	r1, r0, r3
	lsrs	r0, r1, #23
	movs	r7, #31
	str	r1, [sp, #24]
	lsls	r1, r1, #1
	ldr	r2, .LCPI1_6
	ands	r1, r2
	adds	r2, r2, r1
	adds	r1, r2, #3
	movs	r3, #151
	subs	r4, r3, r0
	cmp	r4, #32
	bhi	.LBB1_9
	mov	r5, r0
	adds	r5, #9
	ands	r5, r7
	mov	r3, r1
	lsls	r3, r5
	b	.LBB1_10
.LBB1_9:
	mov	r5, r4
	ands	r5, r7
	ldr	r3, [sp, #20]
	adds	r3, #255
	lsls	r3, r5
	mvns	r3, r3
	adds	r3, r1, r3
	lsrs	r3, r5
.LBB1_10:
	rsbs	r3, r3, #0
	str	r3, [sp, #36]
	movs	r3, #16
	movs	r6, #8
	ldr	r5, .LCPI1_7
	cmp	r1, r5
	mov	r5, r3
	bhi	.LBB1_12
	mov	r5, r6
.LBB1_12:
	bhi	.LBB1_14
	mov	r6, r3
.LBB1_14:
	ldr	r3, .LCPI1_8
	subs	r3, r3, r2
	mov	r2, r3
	lsrs	r2, r6
	ldr	r6, .LCPI1_9
	ldrb	r2, [r6, r2]
	adds	r5, r5, r2
	subs	r2, r7, r5
	lsls	r3, r5
	mov	r5, r0
	adds	r5, #8
	ands	r5, r7
	lsls	r7, r1, #7
	lsls	r1, r5
	ldr	r5, .LCPI1_0
	adds	r5, r5, #1
	eors	r5, r1
	movs	r1, #24
	ldr	r6, [sp, #40]
	cmp	r6, #0
	beq	.LBB1_16
	mov	r7, r5
.LBB1_16:
	beq	.LBB1_18
	mov	r1, r4
.LBB1_18:
	movs	r4, #150
	subs	r4, r4, r0
	cmp	r0, #126
	beq	.LBB1_20
	ldr	r3, [sp, #36]
.LBB1_20:
	str	r1, [sp, #36]
	beq	.LBB1_22
	mov	r2, r4
.LBB1_22:
	lsrs	r0, r3, #23
	ldr	r6, [sp, #20]
	adds	r0, r0, r6
	lsls	r0, r0, #2
	ldr	r1, .LCPI1_10
	ldr	r5, [r1, r0]
	ldr	r1, .LCPI1_11
	ldr	r0, [r1, r0]
	lsrs	r4, r3, #11
	ldr	r1, .LCPI1_5
	ands	r4, r1
	muls	r4, r0, r4
	ldr	r1, .LCPI1_4
	ands	r3, r1
	muls	r3, r0, r3
	lsrs	r0, r3, #11
	adds	r4, r4, r0
	lsrs	r0, r4, #11
	adds	r0, r0, r5
	lsrs	r3, r4, #16
	muls	r3, r3, r3
	lsrs	r3, r3, #20
	str	r3, [sp, #12]
	subs	r0, r0, r3
	lsrs	r3, r7, #11
	ldr	r5, .LCPI1_5
	ands	r3, r5
	lsrs	r5, r7, #23
	adds	r5, r5, r6
	lsls	r6, r5, #2
	ldr	r5, .LCPI1_11
	ldr	r5, [r5, r6]
	muls	r3, r5, r3
	ands	r7, r1
	muls	r7, r5, r7
	lsrs	r5, r7, #11
	adds	r5, r5, r3
	lsrs	r3, r5, #11
	ldr	r1, .LCPI1_10
	ldr	r6, [r1, r6]
	adds	r3, r3, r6
	lsrs	r6, r5, #16
	muls	r6, r6, r6
	lsrs	r1, r6, #20
	str	r1, [sp, #8]
	subs	r7, r3, r1
	subs	r6, r0, r7
	str	r0, [sp, #16]
	subs	r3, r7, r0
	ldr	r0, [sp, #36]
	subs	r1, r0, r2
	subs	r2, #24
	ldr	r0, [sp, #44]
	cmp	r0, #1
	beq	.LBB1_24
	mov	r3, r6
.LBB1_24:
	beq	.LBB1_26
	mov	r2, r1
.LBB1_26:
	lsls	r1, r2, #2
	ldr	r0, .LCPI1_12
	ldr	r1, [r0, r1]
	ldr	r0, [sp, #4]
	subs	r1, r0, r1
	adds	r2, r1, r3
	mov	r3, r2
	subs	r3, #17
	movs	r6, #32
	mvns	r6, r6
	cmp	r3, r6
	ldr	r6, [sp, #44]
	blo	.LBB1_31
	lsrs	r2, r4, #14
	ldr	r0, [sp, #12]
	muls	r2, r0, r2
	lsrs	r2, r2, #25
	movs	r3, #11
	muls	r2, r3, r2
	lsrs	r2, r2, #5
	ldr	r0, [sp, #16]
	adds	r0, r2, r0
	lsrs	r2, r5, #14
	ldr	r4, [sp, #8]
	muls	r2, r4, r2
	lsrs	r2, r2, #25
	muls	r2, r3, r2
	lsrs	r2, r2, #5
	adds	r2, r2, r7
	cmp	r6, #1
	beq	.LBB1_29
	subs	r0, r0, r2
	b	.LBB1_30
.LBB1_29:
	subs	r0, r2, r0
.LBB1_30:
	adds	r2, r1, r0
	adds	r0, r2, #7
	cmp	r0, #15
	blo	.LBB1_41
.LBB1_31:
	cmp	r2, #0
	bge	.LBB1_33
	movs	r0, #0
	b	.LBB1_34
.LBB1_33:
	movs	r0, #1
.LBB1_34:
	ldr	r1, [sp, #40]
	subs	r3, r6, #1
	rsbs	r2, r3, #0
	adcs	r2, r3
	eors	r2, r0
	ldr	r3, [sp, #24]
	adds	r0, r3, #1
	cmp	r2, #0
	ldr	r2, [sp, #32]
	bne	.LBB1_36
	mov	r2, r3
.LBB1_36:
	ldr	r3, [sp, #28]
	beq	.LBB1_37
	b	.LBB1_6
.LBB1_37:
	mov	r0, r3
	b	.LBB1_6
.LBB1_38:
	mov	r0, r3
.LBB1_39:
	ldr	r2, [sp]
	ands	r1, r2
	lsls	r2, r1, #31
	orrs	r2, r0
.LBB1_40:
	mov	r0, r2
	add	sp, #48
	pop	{r4, r5, r6, r7, pc}
.LBB1_41:
	movs	r2, #1
	b	.LBB1_40
	.p2align	2
.LCPI1_0:
	.long	2147483647
.LCPI1_1:
	.long	4253024255
.LCPI1_2:
	.long	8388607
.LCPI1_3:
	.long	bracket
.LCPI1_4:
	.long	2047
.LCPI1_5:
	.long	4095
.LCPI1_6:
	.long	16777214
.LCPI1_7:
	.long	33488896
.LCPI1_8:
	.long	33554429
.LCPI1_9:
	.long	lz8
.LCPI1_10:
	.long	logs
.LCPI1_11:
	.long	recs
.LCPI1_12:
	.long	ln2
.Lfunc_end1:
	.size	solve_atlas, .Lfunc_end1-solve_atlas
	.cantunwind
	.fnend

	.type	logs,%object
	.section	.rodata,"a",%progbits
	.p2align	2, 0x0
logs:
	.long	0
	.long	2093067
	.long	4178005
	.long	6254877
	.long	8323747
	.long	10384674
	.long	12437720
	.long	14482945
	.long	16520408
	.long	18550169
	.long	20572284
	.long	22586811
	.long	24593807
	.long	26593329
	.long	28585431
	.long	30570169
	.long	32547596
	.long	34517767
	.long	36480734
	.long	38436550
	.long	40385267
	.long	42326936
	.long	44261608
	.long	46189333
	.long	48110161
	.long	50024142
	.long	51931323
	.long	53831753
	.long	55725479
	.long	57612549
	.long	59493010
	.long	61366907
	.long	63234286
	.long	65095192
	.long	66949670
	.long	68797765
	.long	70639519
	.long	72474977
	.long	74304181
	.long	76127174
	.long	77943998
	.long	79754694
	.long	81559304
	.long	83357868
	.long	85150427
	.long	86937021
	.long	88717689
	.long	90492470
	.long	92261404
	.long	94024529
	.long	95781882
	.long	97533501
	.long	99279425
	.long	101019688
	.long	102754329
	.long	104483384
	.long	106206887
	.long	107924876
	.long	109637384
	.long	111344447
	.long	113046100
	.long	114742376
	.long	116433309
	.long	118118933
	.long	119799282
	.long	121474388
	.long	123144283
	.long	124809000
	.long	126468572
	.long	128123029
	.long	129772403
	.long	131416726
	.long	133056027
	.long	134690339
	.long	136319690
	.long	137944112
	.long	139563633
	.long	141178284
	.long	142788093
	.long	144393089
	.long	145993302
	.long	147588759
	.long	149179489
	.long	150765519
	.long	152346878
	.long	153923592
	.long	155495690
	.long	157063197
	.long	158626141
	.long	160184549
	.long	161738445
	.long	163287857
	.long	164832811
	.long	166373331
	.long	167909443
	.long	169441173
	.long	170968545
	.long	172491584
	.long	174010315
	.long	175524761
	.long	177034948
	.long	178540898
	.long	180042636
	.long	181540184
	.long	183033568
	.long	184522808
	.long	186007929
	.long	187488954
	.long	188965903
	.long	190438801
	.long	191907669
	.long	193372529
	.long	194833403
	.long	196290313
	.long	197743280
	.long	199192325
	.long	200637470
	.long	202078735
	.long	203516141
	.long	204949709
	.long	206379459
	.long	207805412
	.long	209227588
	.long	210646006
	.long	212060686
	.long	213471649
	.long	214878913
	.long	216282497
	.long	217682422
	.long	219078706
	.long	220471368
	.long	221860427
	.long	223245901
	.long	224627809
	.long	226006169
	.long	227380999
	.long	228752318
	.long	230120143
	.long	231484491
	.long	232845382
	.long	234202831
	.long	235556857
	.long	236907476
	.long	238254706
	.long	239598564
	.long	240939066
	.long	242276230
	.long	243610071
	.long	244940607
	.long	246267853
	.long	247591827
	.long	248912543
	.long	250230018
	.long	251544269
	.long	252855309
	.long	254163156
	.long	255467825
	.long	256769331
	.long	258067689
	.long	259362915
	.long	260655024
	.long	261944030
	.long	263229949
	.long	264512795
	.long	265792584
	.long	267069328
	.long	268343044
	.long	269613745
	.long	270881446
	.long	272146160
	.long	273407902
	.long	274666685
	.long	275922524
	.long	277175432
	.long	278425423
	.long	279672511
	.long	280916708
	.long	282158029
	.long	283396486
	.long	284632093
	.long	285864862
	.long	287094808
	.long	288321942
	.long	289546277
	.long	290767827
	.long	291986604
	.long	293202620
	.long	294415888
	.long	295626420
	.long	296834229
	.long	298039327
	.long	299241726
	.long	300441438
	.long	301638476
	.long	302832850
	.long	304024572
	.long	305213656
	.long	306400111
	.long	307583951
	.long	308765185
	.long	309943827
	.long	311119886
	.long	312293375
	.long	313464304
	.long	314632685
	.long	315798529
	.long	316961847
	.long	318122649
	.long	319280947
	.long	320436752
	.long	321590073
	.long	322740922
	.long	323889310
	.long	325035246
	.long	326178741
	.long	327319806
	.long	328458451
	.long	329594686
	.long	330728522
	.long	331859968
	.long	332989034
	.long	334115731
	.long	335240069
	.long	336362057
	.long	337481704
	.long	338599022
	.long	339714019
	.long	340826705
	.long	341937090
	.long	343045183
	.long	344150994
	.long	345254532
	.long	346355806
	.long	347454825
	.long	348551600
	.long	349646138
	.long	350738450
	.long	351828543
	.long	352916428
	.long	354002113
	.long	355085606
	.long	356166918
	.long	357246056
	.long	358323029
	.long	359397846
	.long	360470515
	.long	361541046
	.long	362609446
	.long	363675724
	.long	364739889
	.long	365801948
	.long	366861911
	.long	367919785
	.long	368975579
	.long	370029300
	.long	371080958
	.size	logs, 1024

	.type	recs,%object
	.p2align	2, 0x0
recs:
	.long	1048576
	.long	1044496
	.long	1040448
	.long	1036430
	.long	1032444
	.long	1028488
	.long	1024563
	.long	1020667
	.long	1016801
	.long	1012964
	.long	1009156
	.long	1005376
	.long	1001625
	.long	997901
	.long	994205
	.long	990537
	.long	986895
	.long	983280
	.long	979691
	.long	976129
	.long	972592
	.long	969081
	.long	965595
	.long	962134
	.long	958698
	.long	955286
	.long	951899
	.long	948535
	.long	945195
	.long	941879
	.long	938586
	.long	935315
	.long	932068
	.long	928842
	.long	925640
	.long	922459
	.long	919300
	.long	916162
	.long	913046
	.long	909951
	.long	906877
	.long	903823
	.long	900790
	.long	897777
	.long	894785
	.long	891812
	.long	888859
	.long	885926
	.long	883011
	.long	880116
	.long	877240
	.long	874383
	.long	871544
	.long	868723
	.long	865921
	.long	863137
	.long	860370
	.long	857621
	.long	854890
	.long	852176
	.long	849479
	.long	846800
	.long	844137
	.long	841490
	.long	838861
	.long	836248
	.long	833650
	.long	831070
	.long	828504
	.long	825955
	.long	823422
	.long	820904
	.long	818401
	.long	815913
	.long	813441
	.long	810983
	.long	808541
	.long	806112
	.long	803699
	.long	801300
	.long	798915
	.long	796544
	.long	794188
	.long	791845
	.long	789516
	.long	787201
	.long	784899
	.long	782611
	.long	780336
	.long	778074
	.long	775825
	.long	773589
	.long	771366
	.long	769156
	.long	766958
	.long	764773
	.long	762601
	.long	760440
	.long	758292
	.long	756156
	.long	754032
	.long	751920
	.long	749820
	.long	747731
	.long	745654
	.long	743589
	.long	741534
	.long	739492
	.long	737460
	.long	735440
	.long	733430
	.long	731432
	.long	729444
	.long	727467
	.long	725501
	.long	723546
	.long	721601
	.long	719666
	.long	717742
	.long	715828
	.long	713924
	.long	712030
	.long	710147
	.long	708273
	.long	706409
	.long	704555
	.long	702711
	.long	700876
	.long	699051
	.long	697235
	.long	695429
	.long	693632
	.long	691844
	.long	690065
	.long	688296
	.long	686536
	.long	684784
	.long	683042
	.long	681308
	.long	679583
	.long	677867
	.long	676160
	.long	674461
	.long	672771
	.long	671089
	.long	669415
	.long	667750
	.long	666093
	.long	664444
	.long	662804
	.long	661171
	.long	659547
	.long	657930
	.long	656321
	.long	654721
	.long	653128
	.long	651542
	.long	649965
	.long	648395
	.long	646832
	.long	645278
	.long	643730
	.long	642190
	.long	640657
	.long	639132
	.long	637614
	.long	636103
	.long	634599
	.long	633102
	.long	631613
	.long	630130
	.long	628654
	.long	627186
	.long	625724
	.long	624269
	.long	622820
	.long	621378
	.long	619943
	.long	618515
	.long	617093
	.long	615678
	.long	614269
	.long	612866
	.long	611470
	.long	610081
	.long	608697
	.long	607320
	.long	605949
	.long	604584
	.long	603226
	.long	601873
	.long	600527
	.long	599186
	.long	597852
	.long	596523
	.long	595201
	.long	593884
	.long	592573
	.long	591268
	.long	589968
	.long	588674
	.long	587386
	.long	586104
	.long	584827
	.long	583555
	.long	582289
	.long	581029
	.long	579774
	.long	578525
	.long	577281
	.long	576042
	.long	574808
	.long	573580
	.long	572357
	.long	571139
	.long	569927
	.long	568719
	.long	567517
	.long	566320
	.long	565127
	.long	563940
	.long	562758
	.long	561580
	.long	560408
	.long	559241
	.long	558078
	.long	556920
	.long	555767
	.long	554619
	.long	553475
	.long	552336
	.long	551202
	.long	550073
	.long	548948
	.long	547827
	.long	546712
	.long	545601
	.long	544494
	.long	543392
	.long	542294
	.long	541201
	.long	540112
	.long	539027
	.long	537947
	.long	536871
	.long	535799
	.long	534732
	.long	533669
	.long	532610
	.long	531555
	.long	530505
	.long	529458
	.long	528416
	.long	527378
	.long	526344
	.long	525314
	.size	recs, 1024

	.type	ln2,%object
	.p2align	2, 0x0
ln2:
	.long	0
	.long	372130559
	.long	744261118
	.long	1116391677
	.long	1488522236
	.long	1860652795
	.long	2232783354
	.long	2604913913
	.long	2977044472
	.long	3349175031
	.long	3721305590
	.long	4093436149
	.long	170599412
	.size	ln2, 52

	.type	lz8,%object
lz8:
	.asciz	"\b\007\006\006\005\005\005\005\004\004\004\004\004\004\004\004\003\003\003\003\003\003\003\003\003\003\003\003\003\003\003\003\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000"
	.size	lz8, 256

	.type	bracket,%object
	.p2align	2, 0x0
bracket:
	.long	1058007756
	.long	1060841129
	.long	1060841127
	.long	1063353324
	.long	1063353322
	.long	1064557543
	.long	1064557541
	.long	1065051458
	.long	1065051456
	.long	1065240930
	.long	1065240928
	.long	1065311733
	.long	1065311731
	.long	1065337932
	.long	1065337930
	.long	1065347591
	.long	1049211568
	.long	1054878312
	.long	1039409320
	.long	1049211570
	.long	1027752353
	.long	1039409322
	.long	1016289232
	.long	1027752355
	.long	1004228531
	.long	1016289234
	.long	992086971
	.long	1004228533
	.long	980341659
	.long	992086973
	.long	967823854
	.long	980341661
	.long	1040100552
	.long	1055693472
	.long	1055693470
	.long	1061353431
	.long	1061353429
	.long	1063761869
	.long	1063761867
	.long	1064749700
	.long	1064749698
	.long	1065128642
	.long	1065128640
	.long	1065270250
	.long	1065270248
	.long	1065322647
	.long	1065322645
	.long	1065341965
	.size	bracket, 192

	.section	".note.GNU-stack","",%progbits
