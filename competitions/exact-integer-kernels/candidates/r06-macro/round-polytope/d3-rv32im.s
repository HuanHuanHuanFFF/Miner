	.attribute	4, 16
	.attribute	5, "rv32i2p1_m2p0_zmmul1p0"
	.file	"<string>"
	.text
	.globl	rp_sigmoid
	.p2align	2
	.type	rp_sigmoid,@function
rp_sigmoid:
	slli	a1, a0, 1
	srli	a1, a1, 24
	addi	a2, a1, -125
	li	a3, 4
	li	a1, 0
	bltu	a3, a2, .LBB0_4
	andi	a3, a2, 1
	bnez	a3, .LBB0_4
	slli	a1, a0, 9
	srli	a1, a1, 9
	lui	a3, 1048240
	add	a1, a1, a3
	srli	a3, a1, 15
	beqz	a3, .LBB0_5
	li	a1, 0
.LBB0_4:
	mv	a0, a1
	ret
.LBB0_5:
	slli	a2, a2, 1
	srli	a3, a1, 13
	lui	a4, 2
	srai	a1, a0, 31
	lui	a5, %hi(rows)
	addi	a5, a5, %lo(rows)
	li	a6, 1
	addi	a4, a4, -1
	andi	a7, a1, 12
	and	t0, a0, a4
	or	a3, a3, a7
	add	a2, a3, a2
	slli	a3, a2, 3
	slli	a2, a2, 5
	sub	a2, a2, a3
	add	a2, a5, a2
	lw	a3, 0(a2)
	lw	a5, 4(a2)
	lw	a7, 16(a2)
	lw	t1, 20(a2)
	lw	t2, 8(a2)
	lw	a2, 12(a2)
	srli	t3, a5, 16
	slli	a5, a5, 16
	mul	t1, t1, t0
	srli	a5, a5, 16
	srai	t1, t1, 13
	add	a7, t1, a7
	addi	t1, t3, -1
	sll	a6, a6, t1
	addi	t1, t3, -8
	mul	a5, a5, t0
	add	a6, a6, t2
	andi	t2, a5, 255
	sll	t1, t2, t1
	srai	t2, a7, 13
	mul	t2, t2, t0
	add	a2, t2, a2
	srli	a0, a0, 31
	and	a7, a7, a4
	srli	a5, a5, 8
	mul	a7, a7, t0
	srli	a7, a7, 13
	add	a6, a6, t1
	add	a2, a2, a7
	srai	a7, a2, 13
	and	a2, a2, a4
	mul	a4, a7, t0
	mul	a2, a2, t0
	srli	a2, a2, 13
	add	a4, a6, a4
	add	a2, a4, a2
	sra	a2, a2, t3
	add	a2, a2, a5
	xor	a1, a2, a1
	add	a0, a3, a0
	add	a0, a0, a1
	ret
.Lfunc_end0:
	.size	rp_sigmoid, .Lfunc_end0-rp_sigmoid

	.globl	rp_tanh
	.p2align	2
	.type	rp_tanh,@function
rp_tanh:
	slli	a1, a0, 1
	srli	a1, a1, 24
	addi	a2, a1, -125
	li	a3, 4
	li	a1, 0
	bltu	a3, a2, .LBB1_4
	andi	a3, a2, 1
	bnez	a3, .LBB1_4
	slli	a1, a0, 9
	srli	a1, a1, 9
	lui	a3, 1048240
	add	a1, a1, a3
	srli	a3, a1, 15
	beqz	a3, .LBB1_5
	li	a1, 0
.LBB1_4:
	mv	a0, a1
	ret
.LBB1_5:
	slli	a2, a2, 1
	srli	a1, a1, 13
	lui	a3, 2
	lui	a4, %hi(rows)
	addi	a4, a4, %lo(rows)
	li	a5, 1
	addi	a3, a3, -1
	add	a1, a2, a1
	and	a2, a0, a3
	slli	a6, a1, 3
	slli	a1, a1, 5
	sub	a1, a1, a6
	add	a1, a1, a4
	lw	a4, 576(a1)
	lw	a6, 580(a1)
	lw	a7, 592(a1)
	lw	t0, 596(a1)
	lw	t1, 584(a1)
	lw	a1, 588(a1)
	srli	t2, a6, 16
	slli	a6, a6, 16
	mul	t0, t0, a2
	srli	a6, a6, 16
	srai	t0, t0, 13
	add	a7, t0, a7
	addi	t0, t2, -1
	sll	a5, a5, t0
	addi	t0, t2, -8
	mul	a6, a6, a2
	add	a5, a5, t1
	andi	t1, a6, 255
	sll	t0, t1, t0
	srli	a6, a6, 8
	add	a4, a6, a4
	srai	a6, a7, 13
	mul	a6, a6, a2
	add	a1, a6, a1
	lui	a6, 524288
	and	a7, a7, a3
	mul	a7, a7, a2
	srli	a7, a7, 13
	add	a5, a5, t0
	add	a1, a1, a7
	srai	a7, a1, 13
	and	a1, a1, a3
	mul	a3, a7, a2
	mul	a1, a1, a2
	srli	a1, a1, 13
	add	a3, a5, a3
	add	a1, a3, a1
	sra	a1, a1, t2
	add	a1, a4, a1
	and	a0, a0, a6
	or	a0, a1, a0
	ret
.Lfunc_end1:
	.size	rp_tanh, .Lfunc_end1-rp_tanh

	.globl	rp_exp
	.p2align	2
	.type	rp_exp,@function
rp_exp:
	slli	a1, a0, 1
	srli	a1, a1, 24
	addi	a2, a1, -125
	li	a3, 4
	li	a1, 0
	bltu	a3, a2, .LBB2_4
	andi	a3, a2, 1
	bnez	a3, .LBB2_4
	slli	a1, a0, 9
	srli	a1, a1, 9
	lui	a3, 1048240
	add	a1, a1, a3
	srli	a3, a1, 15
	beqz	a3, .LBB2_5
	li	a1, 0
.LBB2_4:
	mv	a0, a1
	ret
.LBB2_5:
	slli	a2, a2, 1
	srli	a3, a1, 13
	lui	a4, 2
	srai	a1, a0, 31
	lui	a5, %hi(rows)
	addi	a5, a5, %lo(rows)
	li	a6, 1
	addi	a4, a4, -1
	andi	a7, a1, 12
	and	t0, a0, a4
	add	a3, a7, a3
	add	a2, a3, a2
	addi	a2, a2, 36
	slli	a3, a2, 3
	slli	a2, a2, 5
	sub	a2, a2, a3
	add	a2, a5, a2
	lw	a3, 0(a2)
	lw	a5, 4(a2)
	lw	a7, 16(a2)
	lw	t1, 20(a2)
	lw	t2, 8(a2)
	lw	a2, 12(a2)
	srli	t3, a5, 16
	slli	a5, a5, 16
	mul	t1, t1, t0
	srli	a5, a5, 16
	srai	t1, t1, 13
	add	a7, t1, a7
	addi	t1, t3, -1
	sll	a6, a6, t1
	addi	t1, t3, -8
	mul	a5, a5, t0
	add	a6, a6, t2
	andi	t2, a5, 255
	sll	t1, t2, t1
	srai	t2, a7, 13
	mul	t2, t2, t0
	add	a2, t2, a2
	srli	a0, a0, 31
	and	a7, a7, a4
	srli	a5, a5, 8
	mul	a7, a7, t0
	srli	a7, a7, 13
	add	a6, a6, t1
	add	a2, a2, a7
	srai	a7, a2, 13
	and	a2, a2, a4
	mul	a4, a7, t0
	mul	a2, a2, t0
	srli	a2, a2, 13
	add	a4, a6, a4
	add	a2, a4, a2
	sra	a2, a2, t3
	add	a2, a2, a5
	xor	a1, a2, a1
	add	a0, a3, a0
	add	a0, a0, a1
	ret
.Lfunc_end2:
	.size	rp_exp, .Lfunc_end2-rp_exp

	.type	rows,@object
	.section	.rodata,"a",@progbits
	.p2align	2, 0x0
rows:
	.word	1058176674
	.word	917535
	.word	4294965405
	.word	174086
	.word	4294966975
	.word	4294967270
	.word	1058177676
	.word	983071
	.word	16037
	.word	346854
	.word	4294966738
	.word	32
	.word	1058178679
	.word	983071
	.word	1889
	.word	346020
	.word	4294965867
	.word	643
	.word	1058179682
	.word	1048607
	.word	4294940538
	.word	688818
	.word	4294966923
	.word	4294966743
	.word	1061361415
	.word	983133
	.word	4294961233
	.word	4294794815
	.word	4294942490
	.word	4294967115
	.word	1061364385
	.word	917597
	.word	4294963877
	.word	4294855962
	.word	4294955115
	.word	4294967154
	.word	1061367353
	.word	983133
	.word	7978
	.word	4294695060
	.word	4294942437
	.word	4294967260
	.word	1061370320
	.word	1048669
	.word	11464
	.word	4294323361
	.word	4294917636
	.word	4294966924
	.word	1065195299
	.word	983059
	.word	4294965701
	.word	100194
	.word	4294928835
	.word	157
	.word	1065195909
	.word	1048595
	.word	4294956724
	.word	47437
	.word	4294890120
	.word	586
	.word	1065196516
	.word	1048595
	.word	25817
	.word	4294861845
	.word	4294890413
	.word	961
	.word	1065197122
	.word	1048595
	.word	4294942642
	.word	4294709849
	.word	4294890766
	.word	733
	.word	1054540476
	.word	1048639
	.word	4294952206
	.word	4294262791
	.word	4294964114
	.word	547
	.word	1054538471
	.word	1114175
	.word	4294964589
	.word	4293547781
	.word	4294963424
	.word	4294966796
	.word	1054536466
	.word	983103
	.word	3787
	.word	4294610421
	.word	4294965469
	.word	535
	.word	1054534461
	.word	983103
	.word	6046
	.word	4294607422
	.word	4294967036
	.word	4294966751
	.word	1047765989
	.word	983411
	.word	8595
	.word	358504
	.word	4294867519
	.word	64
	.word	1047754109
	.word	983411
	.word	5252
	.word	159158
	.word	4294867395
	.word	225
	.word	1047742235
	.word	917875
	.word	4294966873
	.word	4294947164
	.word	4294917434
	.word	28
	.word	1047730367
	.word	1048947
	.word	4294947905
	.word	4294487883
	.word	4294768489
	.word	4294966751
	.word	1008351043
	.word	984262
	.word	4294963634
	.word	119922
	.word	4292511298
	.word	3325
	.word	1008312010
	.word	918721
	.word	4294962335
	.word	230302
	.word	4293743827
	.word	1700
	.word	1008273127
	.word	984253
	.word	5892
	.word	4294738337
	.word	4292529610
	.word	3200
	.word	1008234392
	.word	918712
	.word	4294965627
	.word	73994
	.word	4293753382
	.word	1383
	.word	1049685622
	.word	983275
	.word	14540
	.word	510595
	.word	4294950739
	.word	4294966991
	.word	1049693158
	.word	917739
	.word	4294959299
	.word	238263
	.word	4294958885
	.word	4294967260
	.word	1049700692
	.word	983275
	.word	4294952164
	.word	442263
	.word	4294950857
	.word	4294966866
	.word	1049708225
	.word	917739
	.word	4294959449
	.word	204128
	.word	4294958887
	.word	4294967199
	.word	1062372902
	.word	1048742
	.word	4294937032
	.word	4294437696
	.word	4294686759
	.word	977
	.word	1062378201
	.word	983205
	.word	6260
	.word	504583
	.word	4294827649
	.word	246
	.word	1062383492
	.word	917669
	.word	5464
	.word	113131
	.word	4294897188
	.word	383
	.word	1062388775
	.word	983205
	.word	4294966652
	.word	4294914894
	.word	4294828296
	.word	4294967249
	.word	1065350187
	.word	917505
	.word	4294962277
	.word	4294830567
	.word	4294966212
	.word	4294966991
	.word	1065350210
	.word	1114113
	.word	34718
	.word	4293850834
	.word	4294954449
	.word	659
	.word	1065350234
	.word	983041
	.word	4294955912
	.word	4294682391
	.word	4294963777
	.word	339
	.word	1065350257
	.word	983041
	.word	4294962694
	.word	4294676447
	.word	4294963827
	.word	303
	.word	1068186766
	.word	917590
	.word	582
	.word	4294767304
	.word	5162
	.word	195
	.word	1068189506
	.word	1048662
	.word	10147
	.word	4294210638
	.word	22183
	.word	4294966914
	.word	1068192247
	.word	983126
	.word	4294965436
	.word	4294610956
	.word	10766
	.word	124
	.word	1068194988
	.word	983126
	.word	13145
	.word	4294632533
	.word	11564
	.word	4294966951
	.word	1078787231
	.word	1048986
	.word	4294959306
	.word	4294911870
	.word	420049
	.word	4294967257
	.word	1078800356
	.word	983450
	.word	14466
	.word	392289
	.word	210313
	.word	4294967187
	.word	1078813495
	.word	1114523
	.word	4294944854
	.word	4294024160
	.word	840412
	.word	1102
	.word	1078826646
	.word	983451
	.word	1712
	.word	185173
	.word	210172
	.word	268
	.word	1121090364
	.word	919188
	.word	4294959851
	.word	4294889277
	.word	1724049
	.word	2373
	.word	1121144352
	.word	1050266
	.word	10237
	.word	925735
	.word	6924091
	.word	8993
	.word	1121198552
	.word	984737
	.word	2390
	.word	60229
	.word	3476002
	.word	4272
	.word	1121252964
	.word	1115816
	.word	15883
	.word	4293707593
	.word	13956907
	.word	18218
	.word	1061117036
	.word	983136
	.word	4294966025
	.word	4294632447
	.word	4294954665
	.word	243
	.word	1061113975
	.word	917600
	.word	5962
	.word	4294787639
	.word	4294960985
	.word	101
	.word	1061110914
	.word	983136
	.word	602
	.word	4294583632
	.word	4294954414
	.word	374
	.word	1061107854
	.word	983136
	.word	4294964900
	.word	4294558974
	.word	4294954949
	.word	4294967273
	.word	1050663597
	.word	1048896
	.word	26744
	.word	4294355785
	.word	4294639884
	.word	101
	.word	1050653371
	.word	983359
	.word	2691
	.word	415634
	.word	4294804068
	.word	4294966919
	.word	1050643155
	.word	917823
	.word	4294963641
	.word	44284
	.word	4294885700
	.word	4294967288
	.word	1050632950
	.word	983359
	.word	16291
	.word	4294729577
	.word	4294803891
	.word	107
	.word	1008447077
	.word	1180893
	.word	4294920871
	.word	3773553
	.word	4274561902
	.word	26562
	.word	1008407301
	.word	984281
	.word	15701
	.word	4294541854
	.word	4292426514
	.word	3391
	.word	1008367679
	.word	918740
	.word	922
	.word	4294840661
	.word	4293701111
	.word	2081
	.word	1008328212
	.word	984271
	.word	5581
	.word	4294904313
	.word	4292446552
	.word	3086
	.size	rows, 1440

	.section	".note.GNU-stack","",@progbits
