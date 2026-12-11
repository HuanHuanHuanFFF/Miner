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
	.globl	rp_sigmoid
	.p2align	2
	.type	rp_sigmoid,%function
	.code	16
	.thumb_func
rp_sigmoid:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #8
	mov	r7, r0
	lsrs	r0, r0, #23
	uxtb	r4, r0
	subs	r4, #125
	movs	r1, #0
	cmp	r4, #4
	bhi	.LBB0_4
	movs	r6, #1
	mov	r0, r4
	ands	r0, r6
	bne	.LBB0_4
	ldr	r0, .LCPI0_0
	ands	r0, r7
	ldr	r3, .LCPI0_1
	adds	r0, r0, r3
	lsrs	r3, r0, #15
	bne	.LBB0_4
	ldr	r3, .LCPI0_2
	mov	r1, r7
	ands	r1, r3
	asrs	r5, r7, #31
	str	r5, [sp, #4]
	movs	r3, #12
	ands	r3, r5
	lsrs	r0, r0, #13
	orrs	r0, r3
	lsls	r3, r4, #1
	adds	r0, r0, r3
	movs	r2, #24
	muls	r2, r0, r2
	str	r2, [sp]
	ldr	r0, .LCPI0_3
	adds	r0, r0, r2
	ldr	r5, [r0, #4]
	uxth	r4, r5
	muls	r4, r1, r4
	uxtb	r3, r4
	lsrs	r2, r5, #16
	mov	r5, r2
	subs	r5, #8
	lsls	r3, r5
	subs	r5, r2, #1
	lsls	r6, r5
	ldr	r5, [r0, #8]
	adds	r5, r6, r5
	adds	r6, r5, r3
	ldr	r3, [r0, #20]
	muls	r3, r1, r3
	asrs	r3, r3, #13
	ldr	r5, [r0, #16]
	adds	r3, r3, r5
	asrs	r5, r3, #13
	muls	r5, r1, r5
	ldr	r0, [r0, #12]
	adds	r0, r5, r0
	ldr	r5, .LCPI0_2
	ands	r3, r5
	muls	r3, r1, r3
	lsrs	r3, r3, #13
	adds	r0, r0, r3
	asrs	r3, r0, #13
	muls	r3, r1, r3
	adds	r3, r6, r3
	ands	r0, r5
	muls	r0, r1, r0
	lsrs	r0, r0, #13
	adds	r0, r3, r0
	asrs	r0, r2
	lsrs	r1, r4, #8
	adds	r0, r0, r1
	ldr	r1, [sp, #4]
	eors	r0, r1
	ldr	r1, .LCPI0_3
	ldr	r2, [sp]
	ldr	r1, [r1, r2]
	lsrs	r2, r7, #31
	adds	r1, r1, r2
	adds	r1, r1, r0
.LBB0_4:
	mov	r0, r1
	add	sp, #8
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI0_0:
	.long	8388607
.LCPI0_1:
	.long	4293591040
.LCPI0_2:
	.long	8191
.LCPI0_3:
	.long	rows
.Lfunc_end0:
	.size	rp_sigmoid, .Lfunc_end0-rp_sigmoid
	.cantunwind
	.fnend

	.globl	rp_tanh
	.p2align	2
	.type	rp_tanh,%function
	.code	16
	.thumb_func
rp_tanh:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #8
	lsrs	r1, r0, #23
	uxtb	r4, r1
	subs	r4, #125
	movs	r1, #0
	cmp	r4, #4
	bhi	.LBB1_4
	movs	r6, #1
	mov	r2, r4
	ands	r2, r6
	bne	.LBB1_4
	ldr	r2, .LCPI1_0
	ands	r2, r0
	ldr	r3, .LCPI1_1
	adds	r2, r2, r3
	lsrs	r3, r2, #15
	bne	.LBB1_4
	ldr	r3, .LCPI1_2
	mov	r1, r0
	ands	r1, r3
	lsrs	r2, r2, #13
	lsls	r3, r4, #1
	adds	r2, r3, r2
	adds	r2, #24
	movs	r3, #24
	muls	r3, r2, r3
	str	r3, [sp, #4]
	ldr	r2, .LCPI1_3
	adds	r2, r2, r3
	ldr	r3, [r2, #4]
	uxth	r4, r3
	muls	r4, r1, r4
	uxtb	r5, r4
	lsrs	r7, r3, #16
	str	r7, [sp]
	mov	r3, r7
	subs	r3, #8
	lsls	r5, r3
	subs	r3, r7, #1
	mov	r7, r6
	lsls	r7, r3
	ldr	r3, [r2, #8]
	adds	r3, r7, r3
	adds	r5, r3, r5
	ldr	r3, [r2, #20]
	muls	r3, r1, r3
	asrs	r3, r3, #13
	ldr	r7, [r2, #16]
	adds	r3, r3, r7
	asrs	r7, r3, #13
	muls	r7, r1, r7
	ldr	r2, [r2, #12]
	adds	r2, r7, r2
	ldr	r7, .LCPI1_2
	ands	r3, r7
	muls	r3, r1, r3
	lsrs	r3, r3, #13
	adds	r2, r2, r3
	asrs	r3, r2, #13
	muls	r3, r1, r3
	adds	r3, r5, r3
	ands	r2, r7
	muls	r2, r1, r2
	lsrs	r1, r2, #13
	adds	r1, r3, r1
	ldr	r2, [sp]
	asrs	r1, r2
	lsrs	r2, r4, #8
	ldr	r3, .LCPI1_3
	ldr	r4, [sp, #4]
	ldr	r3, [r3, r4]
	adds	r2, r2, r3
	adds	r2, r2, r1
	lsls	r1, r6, #31
	ands	r1, r0
	orrs	r1, r2
.LBB1_4:
	mov	r0, r1
	add	sp, #8
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI1_0:
	.long	8388607
.LCPI1_1:
	.long	4293591040
.LCPI1_2:
	.long	8191
.LCPI1_3:
	.long	rows
.Lfunc_end1:
	.size	rp_tanh, .Lfunc_end1-rp_tanh
	.cantunwind
	.fnend

	.globl	rp_exp
	.p2align	2
	.type	rp_exp,%function
	.code	16
	.thumb_func
rp_exp:
	.fnstart
	push	{r4, r5, r6, r7, lr}
	sub	sp, #4
	lsrs	r1, r0, #23
	uxtb	r2, r1
	subs	r2, #125
	movs	r1, #0
	cmp	r2, #4
	bhi	.LBB2_7
	movs	r7, #1
	mov	r4, r2
	ands	r4, r7
	bne	.LBB2_7
	ldr	r4, .LCPI2_0
	ands	r4, r0
	ldr	r5, .LCPI2_1
	adds	r4, r4, r5
	lsrs	r5, r4, #15
	bne	.LBB2_7
	cmp	r0, #0
	bmi	.LBB2_5
	movs	r1, #36
	b	.LBB2_6
.LBB2_5:
	movs	r1, #48
.LBB2_6:
	lsrs	r4, r4, #13
	orrs	r4, r1
	lsls	r1, r2, #1
	adds	r1, r4, r1
	movs	r2, #24
	muls	r2, r1, r2
	str	r2, [sp]
	ldr	r1, .LCPI2_2
	adds	r1, r1, r2
	ldr	r5, [r1, #4]
	lsrs	r2, r5, #16
	mov	r4, r2
	subs	r4, #8
	uxth	r5, r5
	ldr	r3, .LCPI2_3
	mov	r6, r0
	ands	r6, r3
	muls	r5, r6, r5
	uxtb	r3, r5
	lsls	r3, r4
	subs	r4, r2, #1
	lsls	r7, r4
	ldr	r4, [r1, #8]
	adds	r4, r7, r4
	adds	r3, r4, r3
	ldr	r4, [r1, #16]
	ldr	r7, [r1, #20]
	muls	r7, r6, r7
	asrs	r7, r7, #13
	adds	r4, r7, r4
	asrs	r7, r4, #13
	muls	r7, r6, r7
	ldr	r1, [r1, #12]
	adds	r1, r7, r1
	ldr	r7, .LCPI2_3
	ands	r4, r7
	muls	r4, r6, r4
	lsrs	r4, r4, #13
	adds	r1, r1, r4
	asrs	r4, r1, #13
	muls	r4, r6, r4
	adds	r3, r3, r4
	ands	r1, r7
	muls	r1, r6, r1
	lsrs	r1, r1, #13
	adds	r1, r3, r1
	asrs	r1, r2
	lsrs	r3, r5, #8
	adds	r1, r1, r3
	asrs	r3, r0, #31
	eors	r3, r1
	ldr	r1, .LCPI2_2
	ldr	r2, [sp]
	ldr	r1, [r1, r2]
	lsrs	r0, r0, #31
	adds	r0, r1, r0
	adds	r1, r0, r3
.LBB2_7:
	mov	r0, r1
	add	sp, #4
	pop	{r4, r5, r6, r7, pc}
	.p2align	2
.LCPI2_0:
	.long	8388607
.LCPI2_1:
	.long	4293591040
.LCPI2_2:
	.long	rows
.LCPI2_3:
	.long	8191
.Lfunc_end2:
	.size	rp_exp, .Lfunc_end2-rp_exp
	.cantunwind
	.fnend

	.type	rows,%object
	.section	.rodata,"a",%progbits
	.p2align	2, 0x0
rows:
	.long	1058176674
	.long	917535
	.long	4294965405
	.long	174086
	.long	4294966975
	.long	4294967270
	.long	1058177676
	.long	983071
	.long	16037
	.long	346854
	.long	4294966738
	.long	32
	.long	1058178679
	.long	983071
	.long	1889
	.long	346020
	.long	4294965867
	.long	643
	.long	1058179682
	.long	1048607
	.long	4294940538
	.long	688818
	.long	4294966923
	.long	4294966743
	.long	1061361415
	.long	983133
	.long	4294961233
	.long	4294794815
	.long	4294942490
	.long	4294967115
	.long	1061364385
	.long	917597
	.long	4294963877
	.long	4294855962
	.long	4294955115
	.long	4294967154
	.long	1061367353
	.long	983133
	.long	7978
	.long	4294695060
	.long	4294942437
	.long	4294967260
	.long	1061370320
	.long	1048669
	.long	11464
	.long	4294323361
	.long	4294917636
	.long	4294966924
	.long	1065195299
	.long	983059
	.long	4294965701
	.long	100194
	.long	4294928835
	.long	157
	.long	1065195909
	.long	1048595
	.long	4294956724
	.long	47437
	.long	4294890120
	.long	586
	.long	1065196516
	.long	1048595
	.long	25817
	.long	4294861845
	.long	4294890413
	.long	961
	.long	1065197122
	.long	1048595
	.long	4294942642
	.long	4294709849
	.long	4294890766
	.long	733
	.long	1054540476
	.long	1048639
	.long	4294952206
	.long	4294262791
	.long	4294964114
	.long	547
	.long	1054538471
	.long	1114175
	.long	4294964589
	.long	4293547781
	.long	4294963424
	.long	4294966796
	.long	1054536466
	.long	983103
	.long	3787
	.long	4294610421
	.long	4294965469
	.long	535
	.long	1054534461
	.long	983103
	.long	6046
	.long	4294607422
	.long	4294967036
	.long	4294966751
	.long	1047765989
	.long	983411
	.long	8595
	.long	358504
	.long	4294867519
	.long	64
	.long	1047754109
	.long	983411
	.long	5252
	.long	159158
	.long	4294867395
	.long	225
	.long	1047742235
	.long	917875
	.long	4294966873
	.long	4294947164
	.long	4294917434
	.long	28
	.long	1047730367
	.long	1048947
	.long	4294947905
	.long	4294487883
	.long	4294768489
	.long	4294966751
	.long	1008351043
	.long	984262
	.long	4294963634
	.long	119922
	.long	4292511298
	.long	3325
	.long	1008312010
	.long	918721
	.long	4294962335
	.long	230302
	.long	4293743827
	.long	1700
	.long	1008273127
	.long	984253
	.long	5892
	.long	4294738337
	.long	4292529610
	.long	3200
	.long	1008234392
	.long	918712
	.long	4294965627
	.long	73994
	.long	4293753382
	.long	1383
	.long	1049685622
	.long	983275
	.long	14540
	.long	510595
	.long	4294950739
	.long	4294966991
	.long	1049693158
	.long	917739
	.long	4294959299
	.long	238263
	.long	4294958885
	.long	4294967260
	.long	1049700692
	.long	983275
	.long	4294952164
	.long	442263
	.long	4294950857
	.long	4294966866
	.long	1049708225
	.long	917739
	.long	4294959449
	.long	204128
	.long	4294958887
	.long	4294967199
	.long	1062372902
	.long	1048742
	.long	4294937032
	.long	4294437696
	.long	4294686759
	.long	977
	.long	1062378201
	.long	983205
	.long	6260
	.long	504583
	.long	4294827649
	.long	246
	.long	1062383492
	.long	917669
	.long	5464
	.long	113131
	.long	4294897188
	.long	383
	.long	1062388775
	.long	983205
	.long	4294966652
	.long	4294914894
	.long	4294828296
	.long	4294967249
	.long	1065350187
	.long	917505
	.long	4294962277
	.long	4294830567
	.long	4294966212
	.long	4294966991
	.long	1065350210
	.long	1114113
	.long	34718
	.long	4293850834
	.long	4294954449
	.long	659
	.long	1065350234
	.long	983041
	.long	4294955912
	.long	4294682391
	.long	4294963777
	.long	339
	.long	1065350257
	.long	983041
	.long	4294962694
	.long	4294676447
	.long	4294963827
	.long	303
	.long	1068186766
	.long	917590
	.long	582
	.long	4294767304
	.long	5162
	.long	195
	.long	1068189506
	.long	1048662
	.long	10147
	.long	4294210638
	.long	22183
	.long	4294966914
	.long	1068192247
	.long	983126
	.long	4294965436
	.long	4294610956
	.long	10766
	.long	124
	.long	1068194988
	.long	983126
	.long	13145
	.long	4294632533
	.long	11564
	.long	4294966951
	.long	1078787231
	.long	1048986
	.long	4294959306
	.long	4294911870
	.long	420049
	.long	4294967257
	.long	1078800356
	.long	983450
	.long	14466
	.long	392289
	.long	210313
	.long	4294967187
	.long	1078813495
	.long	1114523
	.long	4294944854
	.long	4294024160
	.long	840412
	.long	1102
	.long	1078826646
	.long	983451
	.long	1712
	.long	185173
	.long	210172
	.long	268
	.long	1121090364
	.long	919188
	.long	4294959851
	.long	4294889277
	.long	1724049
	.long	2373
	.long	1121144352
	.long	1050266
	.long	10237
	.long	925735
	.long	6924091
	.long	8993
	.long	1121198552
	.long	984737
	.long	2390
	.long	60229
	.long	3476002
	.long	4272
	.long	1121252964
	.long	1115816
	.long	15883
	.long	4293707593
	.long	13956907
	.long	18218
	.long	1061117036
	.long	983136
	.long	4294966025
	.long	4294632447
	.long	4294954665
	.long	243
	.long	1061113975
	.long	917600
	.long	5962
	.long	4294787639
	.long	4294960985
	.long	101
	.long	1061110914
	.long	983136
	.long	602
	.long	4294583632
	.long	4294954414
	.long	374
	.long	1061107854
	.long	983136
	.long	4294964900
	.long	4294558974
	.long	4294954949
	.long	4294967273
	.long	1050663597
	.long	1048896
	.long	26744
	.long	4294355785
	.long	4294639884
	.long	101
	.long	1050653371
	.long	983359
	.long	2691
	.long	415634
	.long	4294804068
	.long	4294966919
	.long	1050643155
	.long	917823
	.long	4294963641
	.long	44284
	.long	4294885700
	.long	4294967288
	.long	1050632950
	.long	983359
	.long	16291
	.long	4294729577
	.long	4294803891
	.long	107
	.long	1008447077
	.long	1180893
	.long	4294920871
	.long	3773553
	.long	4274561902
	.long	26562
	.long	1008407301
	.long	984281
	.long	15701
	.long	4294541854
	.long	4292426514
	.long	3391
	.long	1008367679
	.long	918740
	.long	922
	.long	4294840661
	.long	4293701111
	.long	2081
	.long	1008328212
	.long	984271
	.long	5581
	.long	4294904313
	.long	4292446552
	.long	3086
	.size	rows, 1440

	.section	".note.GNU-stack","",%progbits
