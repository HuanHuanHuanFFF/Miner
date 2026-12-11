	.attribute	4, 16
	.attribute	5, "rv32i2p1_m2p0_zmmul1p0"
	.file	"<string>"
	.text
	.globl	probe_cut
	.p2align	2
	.type	probe_cut,@function
probe_cut:
	mv	a3, a0
	lui	a0, 782336
	add	a0, a3, a0
	srli	a4, a0, 23
	li	a5, 507
	li	a0, 3
	bltu	a4, a5, .LBB0_27
	li	a4, 3
	bgeu	a2, a4, .LBB0_27
	slli	a0, a3, 9
	lui	a4, 2048
	srli	a3, a3, 23
	slli	a5, a2, 6
	srli	a0, a0, 9
	or	a0, a0, a4
	lui	a4, %hi(bracket)
	addi	a4, a4, %lo(bracket)
	addi	a3, a3, -121
	sll	a3, a0, a3
	srli	a0, a3, 29
	slli	a0, a0, 3
	or	a0, a5, a0
	add	a0, a4, a0
	lw	a4, 0(a0)
	lw	a0, 4(a0)
	sub	a5, a1, a4
	sub	a4, a0, a4
	li	a0, 3
	bgeu	a5, a4, .LBB0_27
	srli	a4, a1, 23
	li	a5, 151
	slli	a1, a1, 9
	lui	a6, 4096
	li	a0, 16
	srli	a1, a1, 8
	addi	a6, a6, 1
	or	a1, a1, a6
	lui	a7, 8176
	li	a6, 8
	bgeu	a7, a1, .LBB0_10
	sub	a5, a5, a4
	bgeu	a7, a1, .LBB0_11
.LBB0_5:
	li	a7, 32
	bltu	a7, a5, .LBB0_12
.LBB0_6:
	addi	a7, a4, 9
	sll	a7, a1, a7
	li	t0, 126
	bne	a4, t0, .LBB0_13
.LBB0_7:
	lui	a7, 8192
	lui	t0, %hi(lz8)
	addi	t0, t0, %lo(lz8)
	sub	a7, a7, a1
	srl	a6, a7, a6
	add	a6, t0, a6
	lbu	a6, 0(a6)
	li	t0, 31
	add	a6, a0, a6
	sll	a0, a7, a6
	sub	a6, t0, a6
	li	a7, 2
	bne	a2, a7, .LBB0_14
.LBB0_8:
	addi	a4, a4, 8
	sll	a1, a1, a4
	lui	a4, 524288
	xor	a4, a1, a4
	li	a1, 1
	bne	a2, a1, .LBB0_15
.LBB0_9:
	addi	a6, a6, -24
	j	.LBB0_16
.LBB0_10:
	li	a6, 16
	sub	a5, a5, a4
	bltu	a7, a1, .LBB0_5
.LBB0_11:
	li	a0, 8
	li	a7, 32
	bgeu	a7, a5, .LBB0_6
.LBB0_12:
	li	a7, -1
	sll	a7, a7, a5
	not	a7, a7
	add	a7, a1, a7
	srl	a7, a7, a5
	li	t0, 126
	beq	a4, t0, .LBB0_7
.LBB0_13:
	neg	a0, a7
	li	a6, 150
	sub	a6, a6, a4
	li	a7, 2
	beq	a2, a7, .LBB0_8
.LBB0_14:
	slli	a4, a1, 7
	li	a5, 24
	li	a1, 1
	beq	a2, a1, .LBB0_9
.LBB0_15:
	sub	a6, a5, a6
.LBB0_16:
	slli	a6, a6, 2
	lui	a5, %hi(ln2)
	addi	a5, a5, %lo(ln2)
	srli	a7, a4, 23
	lui	t0, %hi(logs)
	addi	t0, t0, %lo(logs)
	lui	t1, %hi(recs)
	addi	t1, t1, %lo(recs)
	srli	t2, a0, 23
	add	a5, a5, a6
	slli	a7, a7, 2
	slli	t2, t2, 2
	addi	a6, a7, -1024
	addi	a7, t2, -1024
	add	t2, t0, a6
	add	a6, t1, a6
	add	t0, t0, a7
	add	a7, t1, a7
	lw	a6, 0(a6)
	slli	t1, a4, 9
	andi	a4, a4, 2047
	srli	t1, t1, 20
	mul	t1, a6, t1
	mul	a4, a6, a4
	slli	a6, a0, 9
	andi	a0, a0, 2047
	srli	t3, a6, 20
	lw	a7, 0(a7)
	lw	a6, 0(a5)
	lw	t2, 0(t2)
	lw	t0, 0(t0)
	mul	a5, t3, a7
	mul	a0, a0, a7
	srli	a4, a4, 11
	srli	a0, a0, 11
	add	a7, a4, t1
	add	a5, a5, a0
	srli	a0, a7, 11
	srli	a4, a7, 16
	srli	t1, a5, 11
	add	a0, a0, t2
	srli	t2, a5, 16
	mul	a4, a4, a4
	mul	t2, t2, t2
	add	t3, t1, t0
	srli	t1, a4, 20
	srli	t0, t2, 20
	sub	a0, a0, t1
	sub	a4, t3, t0
	beq	a2, a1, .LBB0_18
	sub	t2, a4, a0
	j	.LBB0_19
.LBB0_18:
	sub	t2, a0, a4
.LBB0_19:
	sub	a1, a3, a6
	add	t2, a1, t2
	addi	a3, t2, -17
	li	a6, -33
	bgeu	a3, a6, .LBB0_21
	not	a0, t2
	srli	a0, a0, 31
	ret
.LBB0_21:
	srli	a3, a7, 14
	mul	a3, t1, a3
	li	a6, 11
	srli	a5, a5, 14
	mul	a5, t0, a5
	li	a7, 1
	srli	a3, a3, 25
	srli	a5, a5, 25
	mul	a3, a3, a6
	mul	a5, a5, a6
	srli	a3, a3, 5
	srli	a5, a5, 5
	add	a0, a3, a0
	add	a4, a5, a4
	beq	a2, a7, .LBB0_23
	sub	a0, a4, a0
	j	.LBB0_24
.LBB0_23:
	sub	a0, a0, a4
.LBB0_24:
	add	a0, a1, a0
	addi	a1, a0, 7
	li	a2, 15
	bgeu	a1, a2, .LBB0_26
	li	a0, 2
	ret
.LBB0_26:
	not	a0, a0
	srli	a0, a0, 31
	addi	a0, a0, 4
.LBB0_27:
	ret
.Lfunc_end0:
	.size	probe_cut, .Lfunc_end0-probe_cut

	.globl	solve_atlas
	.p2align	2
	.type	solve_atlas,@function
solve_atlas:
	mv	a2, a0
	li	a3, 1
	li	a0, 0
	bltu	a3, a1, .LBB1_34
	slli	a3, a2, 1
	slli	a4, a1, 23
	lui	a5, 782336
	srli	a3, a3, 1
	add	a3, a4, a3
	add	a5, a3, a5
	srli	a5, a5, 23
	li	a4, 506
	bgeu	a4, a5, .LBB1_34
	addi	sp, sp, -64
	sw	ra, 60(sp)
	sw	s0, 56(sp)
	sw	s1, 52(sp)
	sw	s2, 48(sp)
	sw	s3, 44(sp)
	sw	s4, 40(sp)
	sw	s5, 36(sp)
	sw	s6, 32(sp)
	sw	s7, 28(sp)
	sw	s8, 24(sp)
	sw	s9, 20(sp)
	sw	s10, 16(sp)
	sw	s11, 12(sp)
	srli	a4, a2, 31
	sw	a4, 8(sp)
	beqz	a1, .LBB1_4
	li	a4, 2
.LBB1_4:
	slli	a2, a2, 9
	lui	a0, 2048
	srli	a3, a3, 23
	srli	a2, a2, 9
	or	a0, a2, a0
	slli	a5, a4, 6
	addi	a2, a3, -121
	sll	a2, a0, a2
	srli	a0, a2, 29
	slli	a0, a0, 3
	or	a0, a5, a0
	lui	a3, %hi(bracket)
	addi	a3, a3, %lo(bracket)
	add	a0, a3, a0
	lw	a5, 0(a0)
	lw	a6, 4(a0)
	bgeu	a5, a6, .LBB1_32
	lui	s8, 1
	li	a7, 151
	lui	s9, 4096
	lui	t1, 8176
	li	t4, 32
	li	t5, 126
	li	s2, 1
	lui	s3, %hi(ln2)
	addi	s3, s3, %lo(ln2)
	lui	s4, %hi(logs)
	addi	s4, s4, %lo(logs)
	lui	s5, %hi(recs)
	addi	s5, s5, %lo(recs)
	li	s6, -33
	li	s7, 11
	addi	s8, s8, -1
	addi	s9, s9, 1
	li	s10, 15
	j	.LBB1_7
.LBB1_6:
	mv	a6, s11
	bgeu	a5, s11, .LBB1_32
.LBB1_7:
	sub	a0, a6, a5
	srli	a0, a0, 1
	add	s11, a0, a5
	slli	a0, s11, 9
	srli	a0, a0, 8
	or	a0, a0, s9
	li	t2, 16
	li	t3, 8
	bltu	t1, a0, .LBB1_9
	li	t3, 16
.LBB1_9:
	bltu	t1, a0, .LBB1_11
	li	t2, 8
.LBB1_11:
	srli	t0, s11, 23
	sub	a3, a7, t0
	bltu	t4, a3, .LBB1_18
	addi	t6, t0, 9
	sll	t6, a0, t6
	beq	t0, t5, .LBB1_19
.LBB1_13:
	neg	ra, t6
	li	t2, 150
	sub	t2, t2, t0
	bnez	a1, .LBB1_15
.LBB1_14:
	li	a3, 24
.LBB1_15:
	beqz	a1, .LBB1_20
	addi	t0, t0, 8
	sll	a0, a0, t0
	lui	t0, 524288
	xor	t0, a0, t0
	beq	a4, s2, .LBB1_21
.LBB1_17:
	sub	a0, a3, t2
	j	.LBB1_22
.LBB1_18:
	li	t6, -1
	sll	t6, t6, a3
	not	t6, t6
	add	t6, a0, t6
	srl	t6, t6, a3
	bne	t0, t5, .LBB1_13
.LBB1_19:
	lui	t6, 8192
	sub	t6, t6, a0
	srl	t3, t6, t3
	lui	s0, %hi(lz8)
	addi	s0, s0, %lo(lz8)
	add	t3, s0, t3
	lbu	t3, 0(t3)
	add	t2, t2, t3
	sll	ra, t6, t2
	li	t3, 31
	sub	t2, t3, t2
	beqz	a1, .LBB1_14
	j	.LBB1_15
.LBB1_20:
	slli	t0, a0, 7
	bne	a4, s2, .LBB1_17
.LBB1_21:
	addi	a0, t2, -24
.LBB1_22:
	srli	a3, t0, 23
	srli	t2, t0, 11
	andi	t0, t0, 2047
	srli	t3, ra, 23
	srli	t6, ra, 11
	andi	s0, ra, 2047
	slli	a3, a3, 2
	and	t2, t2, s8
	slli	t3, t3, 2
	addi	a3, a3, -1024
	add	s1, s5, a3
	lw	s1, 0(s1)
	and	t6, t6, s8
	addi	t3, t3, -1024
	add	a3, s4, a3
	mul	t2, s1, t2
	mul	t0, s1, t0
	add	s1, s5, t3
	lw	s1, 0(s1)
	add	t3, s4, t3
	lw	a3, 0(a3)
	lw	t3, 0(t3)
	mul	ra, t6, s1
	mul	t6, s0, s1
	srli	t0, t0, 11
	srli	s0, t6, 11
	add	t6, t0, t2
	add	ra, ra, s0
	srli	t0, t6, 11
	srli	t2, t6, 16
	srli	s0, ra, 11
	add	a3, t0, a3
	srli	t0, ra, 16
	mul	t2, t2, t2
	mul	t0, t0, t0
	add	s1, s0, t3
	srli	s0, t2, 20
	srli	t3, t0, 20
	sub	a3, a3, s0
	sub	t0, s1, t3
	beq	a4, s2, .LBB1_24
	sub	t2, t0, a3
	j	.LBB1_25
.LBB1_24:
	sub	t2, a3, t0
.LBB1_25:
	slli	a0, a0, 2
	add	a0, s3, a0
	lw	a0, 0(a0)
	sub	s1, a2, a0
	add	t2, s1, t2
	addi	a0, t2, -17
	bltu	a0, s6, .LBB1_30
	srli	a0, t6, 14
	srli	t2, ra, 14
	mul	t6, s0, a0
	li	a0, 1
	mul	t2, t3, t2
	srli	t3, t6, 25
	srli	t2, t2, 25
	mul	t3, t3, s7
	mul	t2, t2, s7
	srli	t3, t3, 5
	srli	t2, t2, 5
	add	a3, t3, a3
	add	t0, t2, t0
	beq	a4, a0, .LBB1_28
	sub	t2, t0, a3
	j	.LBB1_29
.LBB1_28:
	sub	t2, a3, t0
.LBB1_29:
	add	t2, s1, t2
	addi	a3, t2, 7
	bltu	a3, s10, .LBB1_33
.LBB1_30:
	addi	a0, a4, -1
	slti	a3, t2, 0
	seqz	a0, a0
	xori	a3, a3, 1
	beq	a0, a3, .LBB1_6
	addi	a5, s11, 1
	bltu	a5, a6, .LBB1_7
.LBB1_32:
	lw	a0, 8(sp)
	and	a0, a1, a0
	slli	a0, a0, 31
	or	a0, a5, a0
.LBB1_33:
	lw	ra, 60(sp)
	lw	s0, 56(sp)
	lw	s1, 52(sp)
	lw	s2, 48(sp)
	lw	s3, 44(sp)
	lw	s4, 40(sp)
	lw	s5, 36(sp)
	lw	s6, 32(sp)
	lw	s7, 28(sp)
	lw	s8, 24(sp)
	lw	s9, 20(sp)
	lw	s10, 16(sp)
	lw	s11, 12(sp)
	addi	sp, sp, 64
.LBB1_34:
	ret
.Lfunc_end1:
	.size	solve_atlas, .Lfunc_end1-solve_atlas

	.type	logs,@object
	.section	.rodata,"a",@progbits
	.p2align	2, 0x0
logs:
	.word	0
	.word	2093067
	.word	4178005
	.word	6254877
	.word	8323747
	.word	10384674
	.word	12437720
	.word	14482945
	.word	16520408
	.word	18550169
	.word	20572284
	.word	22586811
	.word	24593807
	.word	26593329
	.word	28585431
	.word	30570169
	.word	32547596
	.word	34517767
	.word	36480734
	.word	38436550
	.word	40385267
	.word	42326936
	.word	44261608
	.word	46189333
	.word	48110161
	.word	50024142
	.word	51931323
	.word	53831753
	.word	55725479
	.word	57612549
	.word	59493010
	.word	61366907
	.word	63234286
	.word	65095192
	.word	66949670
	.word	68797765
	.word	70639519
	.word	72474977
	.word	74304181
	.word	76127174
	.word	77943998
	.word	79754694
	.word	81559304
	.word	83357868
	.word	85150427
	.word	86937021
	.word	88717689
	.word	90492470
	.word	92261404
	.word	94024529
	.word	95781882
	.word	97533501
	.word	99279425
	.word	101019688
	.word	102754329
	.word	104483384
	.word	106206887
	.word	107924876
	.word	109637384
	.word	111344447
	.word	113046100
	.word	114742376
	.word	116433309
	.word	118118933
	.word	119799282
	.word	121474388
	.word	123144283
	.word	124809000
	.word	126468572
	.word	128123029
	.word	129772403
	.word	131416726
	.word	133056027
	.word	134690339
	.word	136319690
	.word	137944112
	.word	139563633
	.word	141178284
	.word	142788093
	.word	144393089
	.word	145993302
	.word	147588759
	.word	149179489
	.word	150765519
	.word	152346878
	.word	153923592
	.word	155495690
	.word	157063197
	.word	158626141
	.word	160184549
	.word	161738445
	.word	163287857
	.word	164832811
	.word	166373331
	.word	167909443
	.word	169441173
	.word	170968545
	.word	172491584
	.word	174010315
	.word	175524761
	.word	177034948
	.word	178540898
	.word	180042636
	.word	181540184
	.word	183033568
	.word	184522808
	.word	186007929
	.word	187488954
	.word	188965903
	.word	190438801
	.word	191907669
	.word	193372529
	.word	194833403
	.word	196290313
	.word	197743280
	.word	199192325
	.word	200637470
	.word	202078735
	.word	203516141
	.word	204949709
	.word	206379459
	.word	207805412
	.word	209227588
	.word	210646006
	.word	212060686
	.word	213471649
	.word	214878913
	.word	216282497
	.word	217682422
	.word	219078706
	.word	220471368
	.word	221860427
	.word	223245901
	.word	224627809
	.word	226006169
	.word	227380999
	.word	228752318
	.word	230120143
	.word	231484491
	.word	232845382
	.word	234202831
	.word	235556857
	.word	236907476
	.word	238254706
	.word	239598564
	.word	240939066
	.word	242276230
	.word	243610071
	.word	244940607
	.word	246267853
	.word	247591827
	.word	248912543
	.word	250230018
	.word	251544269
	.word	252855309
	.word	254163156
	.word	255467825
	.word	256769331
	.word	258067689
	.word	259362915
	.word	260655024
	.word	261944030
	.word	263229949
	.word	264512795
	.word	265792584
	.word	267069328
	.word	268343044
	.word	269613745
	.word	270881446
	.word	272146160
	.word	273407902
	.word	274666685
	.word	275922524
	.word	277175432
	.word	278425423
	.word	279672511
	.word	280916708
	.word	282158029
	.word	283396486
	.word	284632093
	.word	285864862
	.word	287094808
	.word	288321942
	.word	289546277
	.word	290767827
	.word	291986604
	.word	293202620
	.word	294415888
	.word	295626420
	.word	296834229
	.word	298039327
	.word	299241726
	.word	300441438
	.word	301638476
	.word	302832850
	.word	304024572
	.word	305213656
	.word	306400111
	.word	307583951
	.word	308765185
	.word	309943827
	.word	311119886
	.word	312293375
	.word	313464304
	.word	314632685
	.word	315798529
	.word	316961847
	.word	318122649
	.word	319280947
	.word	320436752
	.word	321590073
	.word	322740922
	.word	323889310
	.word	325035246
	.word	326178741
	.word	327319806
	.word	328458451
	.word	329594686
	.word	330728522
	.word	331859968
	.word	332989034
	.word	334115731
	.word	335240069
	.word	336362057
	.word	337481704
	.word	338599022
	.word	339714019
	.word	340826705
	.word	341937090
	.word	343045183
	.word	344150994
	.word	345254532
	.word	346355806
	.word	347454825
	.word	348551600
	.word	349646138
	.word	350738450
	.word	351828543
	.word	352916428
	.word	354002113
	.word	355085606
	.word	356166918
	.word	357246056
	.word	358323029
	.word	359397846
	.word	360470515
	.word	361541046
	.word	362609446
	.word	363675724
	.word	364739889
	.word	365801948
	.word	366861911
	.word	367919785
	.word	368975579
	.word	370029300
	.word	371080958
	.size	logs, 1024

	.type	recs,@object
	.p2align	2, 0x0
recs:
	.word	1048576
	.word	1044496
	.word	1040448
	.word	1036430
	.word	1032444
	.word	1028488
	.word	1024563
	.word	1020667
	.word	1016801
	.word	1012964
	.word	1009156
	.word	1005376
	.word	1001625
	.word	997901
	.word	994205
	.word	990537
	.word	986895
	.word	983280
	.word	979691
	.word	976129
	.word	972592
	.word	969081
	.word	965595
	.word	962134
	.word	958698
	.word	955286
	.word	951899
	.word	948535
	.word	945195
	.word	941879
	.word	938586
	.word	935315
	.word	932068
	.word	928842
	.word	925640
	.word	922459
	.word	919300
	.word	916162
	.word	913046
	.word	909951
	.word	906877
	.word	903823
	.word	900790
	.word	897777
	.word	894785
	.word	891812
	.word	888859
	.word	885926
	.word	883011
	.word	880116
	.word	877240
	.word	874383
	.word	871544
	.word	868723
	.word	865921
	.word	863137
	.word	860370
	.word	857621
	.word	854890
	.word	852176
	.word	849479
	.word	846800
	.word	844137
	.word	841490
	.word	838861
	.word	836248
	.word	833650
	.word	831070
	.word	828504
	.word	825955
	.word	823422
	.word	820904
	.word	818401
	.word	815913
	.word	813441
	.word	810983
	.word	808541
	.word	806112
	.word	803699
	.word	801300
	.word	798915
	.word	796544
	.word	794188
	.word	791845
	.word	789516
	.word	787201
	.word	784899
	.word	782611
	.word	780336
	.word	778074
	.word	775825
	.word	773589
	.word	771366
	.word	769156
	.word	766958
	.word	764773
	.word	762601
	.word	760440
	.word	758292
	.word	756156
	.word	754032
	.word	751920
	.word	749820
	.word	747731
	.word	745654
	.word	743589
	.word	741534
	.word	739492
	.word	737460
	.word	735440
	.word	733430
	.word	731432
	.word	729444
	.word	727467
	.word	725501
	.word	723546
	.word	721601
	.word	719666
	.word	717742
	.word	715828
	.word	713924
	.word	712030
	.word	710147
	.word	708273
	.word	706409
	.word	704555
	.word	702711
	.word	700876
	.word	699051
	.word	697235
	.word	695429
	.word	693632
	.word	691844
	.word	690065
	.word	688296
	.word	686536
	.word	684784
	.word	683042
	.word	681308
	.word	679583
	.word	677867
	.word	676160
	.word	674461
	.word	672771
	.word	671089
	.word	669415
	.word	667750
	.word	666093
	.word	664444
	.word	662804
	.word	661171
	.word	659547
	.word	657930
	.word	656321
	.word	654721
	.word	653128
	.word	651542
	.word	649965
	.word	648395
	.word	646832
	.word	645278
	.word	643730
	.word	642190
	.word	640657
	.word	639132
	.word	637614
	.word	636103
	.word	634599
	.word	633102
	.word	631613
	.word	630130
	.word	628654
	.word	627186
	.word	625724
	.word	624269
	.word	622820
	.word	621378
	.word	619943
	.word	618515
	.word	617093
	.word	615678
	.word	614269
	.word	612866
	.word	611470
	.word	610081
	.word	608697
	.word	607320
	.word	605949
	.word	604584
	.word	603226
	.word	601873
	.word	600527
	.word	599186
	.word	597852
	.word	596523
	.word	595201
	.word	593884
	.word	592573
	.word	591268
	.word	589968
	.word	588674
	.word	587386
	.word	586104
	.word	584827
	.word	583555
	.word	582289
	.word	581029
	.word	579774
	.word	578525
	.word	577281
	.word	576042
	.word	574808
	.word	573580
	.word	572357
	.word	571139
	.word	569927
	.word	568719
	.word	567517
	.word	566320
	.word	565127
	.word	563940
	.word	562758
	.word	561580
	.word	560408
	.word	559241
	.word	558078
	.word	556920
	.word	555767
	.word	554619
	.word	553475
	.word	552336
	.word	551202
	.word	550073
	.word	548948
	.word	547827
	.word	546712
	.word	545601
	.word	544494
	.word	543392
	.word	542294
	.word	541201
	.word	540112
	.word	539027
	.word	537947
	.word	536871
	.word	535799
	.word	534732
	.word	533669
	.word	532610
	.word	531555
	.word	530505
	.word	529458
	.word	528416
	.word	527378
	.word	526344
	.word	525314
	.size	recs, 1024

	.type	ln2,@object
	.p2align	2, 0x0
ln2:
	.word	0
	.word	372130559
	.word	744261118
	.word	1116391677
	.word	1488522236
	.word	1860652795
	.word	2232783354
	.word	2604913913
	.word	2977044472
	.word	3349175031
	.word	3721305590
	.word	4093436149
	.word	170599412
	.size	ln2, 52

	.type	lz8,@object
lz8:
	.asciz	"\b\007\006\006\005\005\005\005\004\004\004\004\004\004\004\004\003\003\003\003\003\003\003\003\003\003\003\003\003\003\003\003\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000"
	.size	lz8, 256

	.type	bracket,@object
	.p2align	2, 0x0
bracket:
	.word	1058007756
	.word	1060841129
	.word	1060841127
	.word	1063353324
	.word	1063353322
	.word	1064557543
	.word	1064557541
	.word	1065051458
	.word	1065051456
	.word	1065240930
	.word	1065240928
	.word	1065311733
	.word	1065311731
	.word	1065337932
	.word	1065337930
	.word	1065347591
	.word	1049211568
	.word	1054878312
	.word	1039409320
	.word	1049211570
	.word	1027752353
	.word	1039409322
	.word	1016289232
	.word	1027752355
	.word	1004228531
	.word	1016289234
	.word	992086971
	.word	1004228533
	.word	980341659
	.word	992086973
	.word	967823854
	.word	980341661
	.word	1040100552
	.word	1055693472
	.word	1055693470
	.word	1061353431
	.word	1061353429
	.word	1063761869
	.word	1063761867
	.word	1064749700
	.word	1064749698
	.word	1065128642
	.word	1065128640
	.word	1065270250
	.word	1065270248
	.word	1065322647
	.word	1065322645
	.word	1065341965
	.size	bracket, 192

	.section	".note.GNU-stack","",@progbits
