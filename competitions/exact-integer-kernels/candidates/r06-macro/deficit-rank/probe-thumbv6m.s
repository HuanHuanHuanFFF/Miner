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
	.globl	dr_sigmoid
	.p2align	2
	.type	dr_sigmoid,%function
	.code	16
	.thumb_func
dr_sigmoid:
	.fnstart
	push	{r4, r5, r6, lr}
	movs	r1, #1
	lsls	r2, r1, #31
	mov	r3, r0
	bics	r3, r2
	ldr	r2, .LCPI0_0
	adds	r2, r3, r2
	lsrs	r3, r2, #20
	bne	.LBB0_4
	lsrs	r2, r2, #12
	lsls	r2, r2, #2
	ldr	r3, .LCPI0_3
	ldr	r3, [r3, r2]
	lsrs	r2, r0, #31
	lsls	r4, r2, #1
	movs	r2, #7
	eors	r2, r4
	lsls	r1, r2
	lsrs	r4, r1, #1
	adds	r4, r4, r3
	lsrs	r5, r3, #9
	lsrs	r3, r3, #13
	muls	r3, r3, r3
	lsrs	r3, r3, #14
	subs	r3, r5, r3
	ldr	r5, .LCPI0_4
	ands	r5, r0
	ldr	r6, .LCPI0_5
	adds	r5, r5, r6
	muls	r5, r3, r5
	asrs	r3, r5, #14
	subs	r3, r4, r3
	subs	r3, r3, #3
	subs	r4, r1, #1
	ands	r4, r3
	subs	r1, #11
	cmp	r4, r1
	bhs	.LBB0_7
	lsrs	r3, r2
	cmp	r0, #0
	bmi	.LBB0_8
	movs	r0, #127
	lsls	r0, r0, #23
	subs	r0, r0, r3
	pop	{r4, r5, r6, pc}
.LBB0_4:
	ldr	r1, .LCPI0_1
	adds	r1, r0, r1
	lsrs	r2, r1, #22
	bne	.LBB0_7
	lsrs	r1, r1, #14
	lsls	r1, r1, #1
	ldr	r2, .LCPI0_2
	ldrh	r1, [r2, r1]
	movs	r2, #129
	lsls	r2, r2, #11
	lsls	r0, r0, #18
	lsrs	r0, r0, #20
	subs	r0, r2, r0
	muls	r0, r1, r0
	movs	r1, #63
	lsls	r2, r1, #18
	adds	r0, r0, r2
	lsls	r1, r1, #19
	mov	r2, r0
	ands	r2, r1
	cmp	r2, r1
	beq	.LBB0_7
	lsrs	r0, r0, #25
	movs	r1, #127
	lsls	r1, r1, #23
	subs	r0, r1, r0
	pop	{r4, r5, r6, pc}
.LBB0_7:
	movs	r0, #0
	pop	{r4, r5, r6, pc}
.LBB0_8:
	movs	r0, #123
	lsls	r0, r0, #23
	adds	r0, r3, r0
	pop	{r4, r5, r6, pc}
	.p2align	2
.LCPI0_0:
	.long	3228565504
.LCPI0_1:
	.long	3200253952
.LCPI0_2:
	.long	a16
.LCPI0_3:
	.long	a32
.LCPI0_4:
	.long	4095
.LCPI0_5:
	.long	4294965248
.Lfunc_end0:
	.size	dr_sigmoid, .Lfunc_end0-dr_sigmoid
	.cantunwind
	.fnend

	.globl	dr_tanh
	.p2align	2
	.type	dr_tanh,%function
	.code	16
	.thumb_func
dr_tanh:
	.fnstart
	push	{r4, lr}
	ldr	r2, .LCPI1_0
	adds	r1, r2, #1
	ands	r1, r0
	ands	r2, r0
	ldr	r3, .LCPI1_1
	adds	r3, r2, r3
	lsrs	r4, r3, #20
	bne	.LBB1_3
	lsrs	r2, r3, #12
	lsls	r2, r2, #2
	ldr	r3, .LCPI1_4
	ldr	r2, [r3, r2]
	lsrs	r3, r2, #9
	lsrs	r4, r2, #13
	muls	r4, r4, r4
	lsrs	r4, r4, #14
	subs	r3, r3, r4
	ldr	r4, .LCPI1_5
	ands	r0, r4
	ldr	r4, .LCPI1_6
	adds	r0, r0, r4
	muls	r0, r3, r0
	asrs	r0, r0, #14
	subs	r0, r2, r0
	adds	r0, #29
	movs	r2, #63
	ands	r2, r0
	cmp	r2, #52
	bhi	.LBB1_7
	lsrs	r0, r0, #6
	b	.LBB1_6
.LBB1_3:
	ldr	r3, .LCPI1_2
	adds	r2, r2, r3
	lsrs	r3, r2, #22
	bne	.LBB1_7
	lsrs	r2, r2, #14
	lsls	r2, r2, #1
	ldr	r3, .LCPI1_3
	ldrh	r2, [r3, r2]
	movs	r3, #129
	lsls	r3, r3, #11
	lsls	r0, r0, #18
	lsrs	r0, r0, #20
	subs	r0, r3, r0
	muls	r0, r2, r0
	movs	r2, #31
	lsls	r3, r2, #18
	adds	r0, r0, r3
	lsls	r2, r2, #19
	mov	r3, r0
	ands	r3, r2
	cmp	r3, r2
	beq	.LBB1_7
	lsrs	r0, r0, #24
.LBB1_6:
	subs	r0, r1, r0
	movs	r1, #127
	lsls	r1, r1, #23
	adds	r0, r0, r1
	pop	{r4, pc}
.LBB1_7:
	movs	r0, #0
	pop	{r4, pc}
	.p2align	2
.LCPI1_0:
	.long	2147483647
.LCPI1_1:
	.long	3236954112
.LCPI1_2:
	.long	3208642560
.LCPI1_3:
	.long	a16
.LCPI1_4:
	.long	a32
.LCPI1_5:
	.long	4095
.LCPI1_6:
	.long	4294965248
.Lfunc_end1:
	.size	dr_tanh, .Lfunc_end1-dr_tanh
	.cantunwind
	.fnend

	.globl	dr_sigmoid_hi
	.p2align	2
	.type	dr_sigmoid_hi,%function
	.code	16
	.thumb_func
dr_sigmoid_hi:
	.fnstart
	ldr	r1, .LCPI2_0
	adds	r1, r0, r1
	lsrs	r2, r1, #22
	bne	.LBB2_3
	lsrs	r1, r1, #14
	lsls	r1, r1, #1
	ldr	r2, .LCPI2_1
	ldrh	r1, [r2, r1]
	movs	r2, #129
	lsls	r2, r2, #11
	lsls	r0, r0, #18
	lsrs	r0, r0, #20
	subs	r0, r2, r0
	muls	r0, r1, r0
	movs	r1, #63
	lsls	r2, r1, #18
	adds	r0, r0, r2
	lsls	r1, r1, #19
	mov	r2, r0
	ands	r2, r1
	cmp	r2, r1
	beq	.LBB2_3
	lsrs	r0, r0, #25
	movs	r1, #127
	lsls	r1, r1, #23
	subs	r0, r1, r0
	bx	lr
.LBB2_3:
	movs	r0, #0
	bx	lr
	.p2align	2
.LCPI2_0:
	.long	3200253952
.LCPI2_1:
	.long	a16
.Lfunc_end2:
	.size	dr_sigmoid_hi, .Lfunc_end2-dr_sigmoid_hi
	.cantunwind
	.fnend

	.globl	dr_tanh_hi
	.p2align	2
	.type	dr_tanh_hi,%function
	.code	16
	.thumb_func
dr_tanh_hi:
	.fnstart
	push	{r4, lr}
	ldr	r1, .LCPI3_0
	mov	r2, r0
	ands	r2, r1
	ldr	r3, .LCPI3_1
	adds	r2, r2, r3
	lsrs	r3, r2, #22
	bne	.LBB3_3
	lsrs	r2, r2, #14
	lsls	r2, r2, #1
	ldr	r3, .LCPI3_2
	ldrh	r2, [r3, r2]
	movs	r3, #129
	lsls	r3, r3, #11
	lsls	r4, r0, #18
	lsrs	r4, r4, #20
	subs	r3, r3, r4
	muls	r3, r2, r3
	movs	r4, #31
	lsls	r2, r4, #18
	adds	r2, r3, r2
	lsls	r3, r4, #19
	mov	r4, r2
	ands	r4, r3
	cmp	r4, r3
	beq	.LBB3_3
	lsrs	r2, r2, #24
	adds	r1, r1, #1
	ands	r0, r1
	subs	r0, r0, r2
	movs	r1, #127
	lsls	r1, r1, #23
	adds	r0, r0, r1
	pop	{r4, pc}
.LBB3_3:
	movs	r0, #0
	pop	{r4, pc}
	.p2align	2
.LCPI3_0:
	.long	2147483647
.LCPI3_1:
	.long	3208642560
.LCPI3_2:
	.long	a16
.Lfunc_end3:
	.size	dr_tanh_hi, .Lfunc_end3-dr_tanh_hi
	.cantunwind
	.fnend

	.type	a32,%object
	.section	.rodata,"a",%progbits
	.p2align	2, 0x0
a32:
	.long	526219061
	.long	526025104
	.long	525831195
	.long	525637334
	.long	525443521
	.long	525249757
	.long	525056041
	.long	524862373
	.long	524668754
	.long	524475183
	.long	524281660
	.long	524088186
	.long	523894760
	.long	523701383
	.long	523508054
	.long	523314773
	.long	523121540
	.long	522928356
	.long	522735221
	.long	522542133
	.long	522349095
	.long	522156104
	.long	521963162
	.long	521770268
	.long	521577423
	.long	521384626
	.long	521191878
	.long	520999178
	.long	520806526
	.long	520613923
	.long	520421368
	.long	520228862
	.long	520036404
	.long	519843995
	.long	519651634
	.long	519459322
	.long	519267058
	.long	519074842
	.long	518882675
	.long	518690557
	.long	518498487
	.long	518306465
	.long	518114492
	.long	517922567
	.long	517730691
	.long	517538864
	.long	517347085
	.long	517155354
	.long	516963672
	.long	516772039
	.long	516580454
	.long	516388918
	.long	516197430
	.long	516005990
	.long	515814600
	.long	515623257
	.long	515431964
	.long	515240719
	.long	515049522
	.long	514858374
	.long	514667275
	.long	514476224
	.long	514285222
	.long	514094268
	.long	513903363
	.long	513712507
	.long	513521699
	.long	513330940
	.long	513140229
	.long	512949567
	.long	512758953
	.long	512568389
	.long	512377873
	.long	512187405
	.long	511996986
	.long	511806616
	.long	511616294
	.long	511426021
	.long	511235797
	.long	511045621
	.long	510855494
	.long	510665416
	.long	510475386
	.long	510285405
	.long	510095473
	.long	509905589
	.long	509715754
	.long	509525968
	.long	509336230
	.long	509146541
	.long	508956901
	.long	508767309
	.long	508577767
	.long	508388272
	.long	508198827
	.long	508009430
	.long	507820082
	.long	507630783
	.long	507441533
	.long	507252331
	.long	507063178
	.long	506874073
	.long	506685018
	.long	506496011
	.long	506307053
	.long	506118143
	.long	505929283
	.long	505740471
	.long	505551708
	.long	505362994
	.long	505174328
	.long	504985711
	.long	504797143
	.long	504608624
	.long	504420154
	.long	504231732
	.long	504043359
	.long	503855035
	.long	503666760
	.long	503478534
	.long	503290356
	.long	503102227
	.long	502914147
	.long	502726116
	.long	502538134
	.long	502350200
	.long	502162315
	.long	501974480
	.long	501786692
	.long	501598954
	.long	501411265
	.long	501223624
	.long	501036033
	.long	500848490
	.long	500660996
	.long	500473551
	.long	500286154
	.long	500098807
	.long	499911508
	.long	499724259
	.long	499537058
	.long	499349906
	.long	499162803
	.long	498975749
	.long	498788743
	.long	498601787
	.long	498414880
	.long	498228021
	.long	498041211
	.long	497854450
	.long	497667738
	.long	497481075
	.long	497294461
	.long	497107896
	.long	496921380
	.long	496734913
	.long	496548494
	.long	496362125
	.long	496175804
	.long	495989532
	.long	495803310
	.long	495617136
	.long	495431011
	.long	495244935
	.long	495058908
	.long	494872930
	.long	494687001
	.long	494501121
	.long	494315290
	.long	494129508
	.long	493943774
	.long	493758090
	.long	493572455
	.long	493386868
	.long	493201331
	.long	493015843
	.long	492830403
	.long	492645013
	.long	492459671
	.long	492274379
	.long	492089136
	.long	491903941
	.long	491718796
	.long	491533699
	.long	491348652
	.long	491163653
	.long	490978704
	.long	490793803
	.long	490608952
	.long	490424149
	.long	490239396
	.long	490054691
	.long	489870036
	.long	489685430
	.long	489500872
	.long	489316364
	.long	489131905
	.long	488947494
	.long	488763133
	.long	488578821
	.long	488394558
	.long	488210344
	.long	488026179
	.long	487842063
	.long	487657996
	.long	487473978
	.long	487290009
	.long	487106089
	.long	486922218
	.long	486738397
	.long	486554624
	.long	486370900
	.long	486187226
	.long	486003600
	.long	485820024
	.long	485636497
	.long	485453019
	.long	485269589
	.long	485086209
	.long	484902878
	.long	484719597
	.long	484536364
	.long	484353180
	.long	484170045
	.long	483986960
	.long	483803923
	.long	483620936
	.long	483437998
	.long	483255109
	.long	483072269
	.long	482889478
	.long	482706736
	.long	482524043
	.long	482341400
	.long	482158805
	.long	481976260
	.long	481793764
	.long	481611316
	.long	481428918
	.long	481246569
	.long	481064270
	.long	480882019
	.long	480699818
	.long	480517665
	.long	480335562
	.long	480153508
	.long	479971503
	.long	479789547
	.long	479607640
	.long	479425783
	.long	479243974
	.long	479062215
	.long	478880505
	.long	478698844
	.long	478517232
	.long	478335669
	.size	a32, 1024

	.type	a16,%object
	.p2align	1, 0x0
a16:
	.short	13092
	.short	12889
	.short	12689
	.short	12492
	.short	12299
	.short	12108
	.short	11920
	.short	11735
	.short	11554
	.short	11374
	.short	11198
	.short	11024
	.short	10854
	.short	10685
	.short	10520
	.short	10357
	.short	10196
	.short	10038
	.short	9882
	.short	9729
	.short	9578
	.short	9430
	.short	9284
	.short	9140
	.short	8998
	.short	8858
	.short	8721
	.short	8586
	.short	8453
	.short	8322
	.short	8193
	.short	8066
	.short	7941
	.short	7818
	.short	7696
	.short	7577
	.short	7460
	.short	7344
	.short	7230
	.short	7118
	.short	7008
	.short	6899
	.short	6792
	.short	6687
	.short	6583
	.short	6481
	.short	6380
	.short	6282
	.short	6184
	.short	6088
	.short	5994
	.short	5901
	.short	5809
	.short	5719
	.short	5631
	.short	5543
	.short	5458
	.short	5373
	.short	5290
	.short	5208
	.short	5127
	.short	5047
	.short	4969
	.short	4892
	.short	4816
	.short	4742
	.short	4668
	.short	4596
	.short	4524
	.short	4454
	.short	4385
	.short	4317
	.short	4250
	.short	4184
	.short	4120
	.short	4056
	.short	3993
	.short	3931
	.short	3870
	.short	3810
	.short	3751
	.short	3693
	.short	3635
	.short	3579
	.short	3524
	.short	3469
	.short	3415
	.short	3362
	.short	3310
	.short	3259
	.short	3208
	.short	3159
	.short	3110
	.short	3061
	.short	3014
	.short	2967
	.short	2921
	.short	2876
	.short	2831
	.short	2787
	.short	2744
	.short	2702
	.short	2660
	.short	2619
	.short	2578
	.short	2538
	.short	2499
	.short	2460
	.short	2422
	.short	2384
	.short	2347
	.short	2311
	.short	2275
	.short	2240
	.short	2205
	.short	2171
	.short	2137
	.short	2104
	.short	2071
	.short	2039
	.short	2008
	.short	1977
	.short	1946
	.short	1916
	.short	1886
	.short	1857
	.short	1828
	.short	1800
	.short	1772
	.short	1744
	.short	1717
	.short	1691
	.short	1664
	.short	1639
	.short	1613
	.short	1588
	.short	1564
	.short	1539
	.short	1515
	.short	1492
	.short	1469
	.short	1446
	.short	1424
	.short	1402
	.short	1380
	.short	1358
	.short	1337
	.short	1317
	.short	1296
	.short	1276
	.short	1256
	.short	1237
	.short	1218
	.short	1199
	.short	1180
	.short	1162
	.short	1144
	.short	1126
	.short	1109
	.short	1092
	.short	1075
	.short	1058
	.short	1042
	.short	1025
	.short	1010
	.short	994
	.short	978
	.short	963
	.short	948
	.short	934
	.short	919
	.short	905
	.short	891
	.short	877
	.short	864
	.short	850
	.short	837
	.short	824
	.short	811
	.short	799
	.short	786
	.short	774
	.short	762
	.short	750
	.short	739
	.short	727
	.short	716
	.short	705
	.short	694
	.short	683
	.short	672
	.short	662
	.short	652
	.short	642
	.short	632
	.short	622
	.short	612
	.short	603
	.short	593
	.short	584
	.short	575
	.short	566
	.short	558
	.short	549
	.short	540
	.short	532
	.short	524
	.short	516
	.short	508
	.short	500
	.short	492
	.short	484
	.short	477
	.short	469
	.short	462
	.short	455
	.short	448
	.short	441
	.short	434
	.short	427
	.short	421
	.short	414
	.short	408
	.short	402
	.short	395
	.short	389
	.short	383
	.short	377
	.short	371
	.short	366
	.short	360
	.short	354
	.short	349
	.short	343
	.short	338
	.short	333
	.short	328
	.short	323
	.short	318
	.short	313
	.short	308
	.short	303
	.short	298
	.short	294
	.short	289
	.short	285
	.short	280
	.short	276
	.short	272
	.short	268
	.short	263
	.short	259
	.short	255
	.short	251
	.short	247
	.short	244
	.size	a16, 512

	.section	".note.GNU-stack","",%progbits
